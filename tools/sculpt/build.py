"""Turns sculpted parts (sdf.py) into a game model: mesh, UVs, baked textures, skin and clips.

A character is a list of Parts on a Skeleton. For each part the surface is meshed finely,
simplified, unwrapped, and every texel is then baked straight from the distance field, so
the low-poly model keeps the sculpt's bevels, folds and pores in its normal map.
"""
import json
import math
import multiprocessing as mp
import os
import struct

os.environ.setdefault("NUMBA_CACHE_DIR", "/tmp/numba")
import fast_simplification
import numba as nb
import numpy as np
from PIL import Image
from scipy import ndimage
from skimage.measure import marching_cubes

from sdf import F, box_dist

PROCS = max(1, min(4, os.cpu_count() or 1))


class Part:
    """One shell of the model.
    node    the shape; mat(ctx) paints it (see Ctx)
    bones   a bone name (rigid), or a list of bone names it bends with
    mirror  built once on the left (+X, bones *_l) and copied to the right with the same UVs
    mesh    "" for the skinned body, else a separate mesh node of that name on bone `bones`
    ao      False: casts and takes no shade from the model; "own": only from parts whose mesh name starts the
            same ("look__bone"), for a file that holds many things modelled in one place
    detail  fn(P) -> height in metres, baked to the normal map only
    drop    fn(P, N) -> True for faces nobody will see (the lining of clothes)
    res     sculpt voxel size; tris  triangle budget; uv  texel density multiplier"""

    def __init__(self, name, node, mat, bones, res=0.006, tris=800, mirror=False, mesh="", detail=None, uv=1.0,
                 soft=0.03, ao=True, hide=True, weights=None, drop=None):
        self.__dict__.update(name=name, node=node, mat=mat, bones=bones, res=res, tris=tris, mirror=mirror, mesh=mesh,
                             detail=detail, uv=uv, soft=soft, ao=ao, hide=hide, weights=weights, drop=drop)


class Skeleton:
    """Joints with a rest pose. `add` takes the joint's world position and axes; +Y should run
    along the bone, +Z to its front."""

    def __init__(self):
        self.names, self.parent, self.rest, self.tail = [], [], [], []

    def add(self, name, parent, pos, axes=None, tail=None):
        m = np.eye(4)
        m[:3, 3] = pos
        if axes is not None:
            m[:3, :3] = axes
        self.names.append(name)
        self.parent.append(self.names.index(parent) if parent else -1)
        self.rest.append(m)
        self.tail.append(None if tail is None else np.asarray(tail, float))
        return self

    def i(self, name):
        return self.names.index(name)

    def pos(self, name):
        return self.rest[self.i(name)][:3, 3].copy()

    def seg(self, name):
        """Bone as a line from its joint to its tail (or its children's average, or a stub)."""
        i = self.i(name)
        a = self.rest[i][:3, 3]
        if self.tail[i] is not None:
            return a, self.tail[i]
        kids = [self.rest[j][:3, 3] for j, p in enumerate(self.parent) if p == i]
        return a, (np.mean(kids, 0) if kids else a + self.rest[i][:3, 1] * 0.08)

    @staticmethod
    def from_glb(path, root="root"):
        """The skeleton of an existing model, so new bodies play its clips and wear its gear."""
        js, _ = read_glb(path)
        N = js["nodes"]
        sk = Skeleton()
        par = {c: i for i, n in enumerate(N) for c in n.get("children", [])}
        joints = js["skins"][0]["joints"]

        def world(i):
            m = local_matrix(N[i])
            return (world(par[i]) @ m) if i in par else m
        for j in joints:
            w = world(j)
            sk.names.append(N[j]["name"])
            sk.parent.append(joints.index(par[j]) if par.get(j) in joints else -1)
            sk.rest.append(w)
            sk.tail.append(None)
        return sk


def quat_matrix(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def matrix_quat(m):
    t = np.trace(m)
    if t > 0:
        s = math.sqrt(t + 1) * 2
        q = [(m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s, s / 4]
    else:
        i = int(np.argmax(np.diag(m)))
        j, k = (i + 1) % 3, (i + 2) % 3
        s = math.sqrt(max(1e-12, 1 + m[i, i] - m[j, j] - m[k, k])) * 2
        q = [0, 0, 0, (m[k, j] - m[j, k]) / s]
        q[i], q[j], q[k] = s / 4, (m[j, i] + m[i, j]) / s, (m[k, i] + m[i, k]) / s
    q = np.array(q)
    return q / np.linalg.norm(q)


def local_matrix(n):
    if "matrix" in n:
        return np.array(n["matrix"]).reshape(4, 4).T
    m = np.eye(4)
    m[:3, :3] = quat_matrix(n.get("rotation", [0, 0, 0, 1])) * np.array(n.get("scale", [1, 1, 1]))
    m[:3, 3] = n.get("translation", [0, 0, 0])
    return m


def read_glb(path):
    b = open(path, "rb").read()
    n = struct.unpack("<I", b[12:16])[0]
    return json.loads(b[20:20 + n]), b[20 + n + 8:]


# --- meshing -------------------------------------------------------------------------------

def surface(node, res):
    """Marching cubes on the blocks of a grid that the surface passes through."""
    B = 12
    lo = node.bb[0] - F(res * 2.5)
    nblk = np.ceil((node.bb[1] - lo + res * 2.5) / (res * B)).astype(int)
    ii = np.stack(np.meshgrid(*[np.arange(n) for n in nblk], indexing="ij"), -1).reshape(-1, 3)
    cen = (lo + (ii + 0.5) * B * res).astype(F)
    dc = np.concatenate([node.d(c) for c in np.array_split(cen, max(1, len(cen) // 60000))])
    half = B * res * 0.9
    vol = np.empty(nblk * B, F)
    for (a, b, c), d in zip(ii, dc):
        vol[a * B:(a + 1) * B, b * B:(b + 1) * B, c * B:(c + 1) * B] = 0.05 if d > 0 else -0.05
    act = ii[np.abs(dc) * 0.55 < half + 2 * res]
    g = np.stack(np.meshgrid(*[np.arange(B)] * 3, indexing="ij"), -1).reshape(-1, 3)
    for chunk in np.array_split(act, max(1, len(act) // 100)):
        P = (lo + (chunk[:, None, :] * B + g[None]) * res).reshape(-1, 3).astype(F)
        d = node.d(P).reshape(len(chunk), B, B, B)
        for (a, b, c), dd in zip(chunk, d):
            vol[a * B:(a + 1) * B, b * B:(b + 1) * B, c * B:(c + 1) * B] = dd
    vv, ff, _, _ = marching_cubes(vol, 0.0)
    return vv.astype(np.float64) * res + lo, ff.astype(np.int64)


def grad(fn, P, e=0.001):
    k = np.array([[1, -1, -1], [-1, -1, 1], [-1, 1, -1], [1, 1, 1]], F)
    g = sum(k[i][None] * fn(P + k[i] * F(e))[:, None] for i in range(4))
    return g / (np.linalg.norm(g, axis=1, keepdims=True) + 1e-9)


def drop_specks(vv, ff, keep=0.02):
    """Removes loose crumbs smaller than `keep` of the biggest piece."""
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    n = len(vv)
    g = coo_matrix((np.ones(len(ff) * 2), (np.r_[ff[:, 0], ff[:, 1]], np.r_[ff[:, 1], ff[:, 2]])), (n, n))
    _, lab = connected_components(g, False)
    cnt = np.bincount(lab[ff[:, 0]])
    return ff[cnt[lab[ff[:, 0]]] > cnt.max() * keep]


_PARTS = []


def _mesh_part(i):
    p = _PARTS[i]
    vv, ff = surface(p.node, p.res)
    if len(ff) == 0:
        raise RuntimeError("part %s has no surface" % p.name)
    t = vv[ff[::max(1, len(ff) // 2000)]]
    out = np.einsum("ij,ij->i", np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0]), grad(p.node.d, t.mean(1).astype(F)))
    if (out > 0).mean() < 0.8:      # facing inwards, the front is culled and you look through it at the back
        raise RuntimeError("part %s is inside out" % p.name)
    ff = drop_specks(vv, ff)
    n0 = len(ff)
    if n0 > p.tris:
        vv, ff = fast_simplification.simplify(vv.astype(np.float32), ff.astype(np.int32), target_count=int(p.tris), agg=4)
    vv = np.asarray(vv, F)
    for _ in range(3):      # back onto the true surface
        d = p.node.d(vv)
        vv = vv - grad(p.node.d, vv) * np.clip(d, -p.res, p.res)[:, None] * F(0.9)
    used, inv = np.unique(ff, return_inverse=True)
    vv, ff = vv[used], inv.reshape(-1, 3)
    a = np.linalg.norm(np.cross(vv[ff[:, 1]] - vv[ff[:, 0]], vv[ff[:, 2]] - vv[ff[:, 0]]), axis=1)
    ff = ff[a > 1e-10]
    if p.drop is not None:
        t = vv[ff]
        fn = np.cross(t[:, 1] - t[:, 0], t[:, 2] - t[:, 0])
        ff = ff[~p.drop(t.mean(1).astype(F), fn / (np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12))]
        used, inv = np.unique(ff, return_inverse=True)
        vv, ff = vv[used], inv.reshape(-1, 3)
    if p.hide:              # drop what is buried in other parts
        mid = vv[ff].mean(1)
        pts = np.concatenate([mid, vv[ff].reshape(-1, 3)])
        deep = np.zeros(len(pts), bool)
        for j, q in enumerate(_PARTS):
            if j == i or q.mesh or not q.ao:
                continue
            for Q in ([pts, pts * F([-1, 1, 1])] if q.mirror else [pts]):
                m = box_dist(Q, q.node.bb) <= 0
                if m.any():
                    dd = np.full(len(Q), 1.0, F)
                    dd[m] = q.node.d(Q[m])
                    deep |= dd < -0.012
        k = len(ff)
        gone = deep[:k] & deep[k:].reshape(-1, 3).all(1)
        ff = ff[~gone]
        used, inv = np.unique(ff, return_inverse=True)
        vv, ff = vv[used], inv.reshape(-1, 3)
    print("  %-18s %7d -> %5d tris" % (p.name, n0, len(ff)), flush=True)
    return vv, ff.astype(np.int32)


# --- unwrap --------------------------------------------------------------------------------

def unwrap(meshes, parts, size):
    import xatlas
    at = xatlas.Atlas()
    for (vv, ff), p in zip(meshes, parts):
        at.add_mesh((vv * p.uv).astype(np.float32), ff.astype(np.uint32))
    co = xatlas.ChartOptions()
    co.max_iterations = 2
    co.normal_deviation_weight = 1.2
    co.max_cost = 3.0
    po = xatlas.PackOptions()
    po.resolution = size
    po.padding = max(2, size // 512)
    po.bilinear = True
    po.rotate_charts = True
    at.generate(co, po, verbose=False)
    out = []
    n = max(1, at.width, at.height)
    for i, (vv, ff) in enumerate(meshes):
        vm, idx, uv = at[i]
        out.append((vv[vm], idx.astype(np.int32), uv * F([at.width / n, at.height / n])))
    print("  atlas %dx%d, %.0f%% used" % (at.width, at.height, at.utilization * 100 if np.ndim(at.utilization) == 0 else at.utilization[0] * 100))
    return out


def normals_tangents(vv, ff, uv):
    a, b, c = vv[ff[:, 0]], vv[ff[:, 1]], vv[ff[:, 2]]
    fn = np.cross(b - a, c - a)
    # normals are shared across UV seams: accumulate by position
    key = np.round(vv * 1e5).astype(np.int64)
    _, inv = np.unique(key, axis=0, return_inverse=True)
    inv = inv.ravel()
    acc = np.zeros((inv.max() + 1, 3))
    for k in range(3):
        p, q, r = vv[ff[:, k]], vv[ff[:, (k + 1) % 3]], vv[ff[:, (k + 2) % 3]]
        e, f = q - p, r - p
        ang = np.arccos(np.clip(np.einsum("ij,ij->i", e, f) / (np.linalg.norm(e, axis=1) * np.linalg.norm(f, axis=1) + 1e-12), -1, 1))
        np.add.at(acc, inv[ff[:, k]], fn / (np.linalg.norm(fn, axis=1, keepdims=True) + 1e-12) * ang[:, None])
    N = acc[inv]
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-12
    d1, d2 = uv[ff[:, 1]] - uv[ff[:, 0]], uv[ff[:, 2]] - uv[ff[:, 0]]
    r = d1[:, 0] * d2[:, 1] - d2[:, 0] * d1[:, 1]
    r = np.where(np.abs(r) < 1e-14, 1e-14, r)
    T = ((b - a) * d2[:, 1:2] - (c - a) * d1[:, 1:2]) / r[:, None]
    Bt = ((c - a) * d1[:, 0:1] - (b - a) * d2[:, 0:1]) / r[:, None]
    area = np.abs(r)[:, None]
    t, bt = np.zeros_like(vv, np.float64), np.zeros_like(vv, np.float64)
    for k in range(3):
        np.add.at(t, ff[:, k], T * area)
        np.add.at(bt, ff[:, k], Bt * area)
    t -= N * np.einsum("ij,ij->i", N, t)[:, None]
    t /= np.linalg.norm(t, axis=1, keepdims=True) + 1e-12
    bad = np.linalg.norm(t, axis=1) < 0.5
    t[bad] = np.cross(N[bad], [0, 1, 0.01])
    # glTF: bitangent = cross(N, T) * w, with V pointing down the image: the baked green follows +bt * -1
    w = np.where(np.einsum("ij,ij->i", np.cross(N, t), -bt) < 0, -1.0, 1.0)
    return N.astype(F), np.c_[t, w].astype(F)


# --- baking --------------------------------------------------------------------------------

@nb.njit(cache=True, fastmath=True)
def _raster(uv, ff, tid, bary, size, base):
    for t in range(len(ff)):
        x0, y0 = uv[ff[t, 0], 0] * size - 0.5, uv[ff[t, 0], 1] * size - 0.5
        x1, y1 = uv[ff[t, 1], 0] * size - 0.5, uv[ff[t, 1], 1] * size - 0.5
        x2, y2 = uv[ff[t, 2], 0] * size - 0.5, uv[ff[t, 2], 1] * size - 0.5
        den = (y1 - y2) * (x0 - x2) + (x2 - x1) * (y0 - y2)
        if abs(den) < 1e-12:
            continue
        for y in range(max(0, int(min(y0, y1, y2)) - 1), min(size, int(max(y0, y1, y2)) + 3)):
            for x in range(max(0, int(min(x0, x1, x2)) - 1), min(size, int(max(x0, x1, x2)) + 3)):
                a = ((y1 - y2) * (x - x2) + (x2 - x1) * (y - y2)) / den
                b = ((y2 - y0) * (x - x2) + (x0 - x2) * (y - y2)) / den
                c = 1 - a - b
                m = min(a, b, c)
                if m >= -0.0001 or (tid[y, x] < 0 and m > -0.35 and abs(den) > 0.5 and
                        m * abs(den) ** 0.5 > -1.2):
                    if tid[y, x] >= 0 and m < -0.0001:
                        continue
                    tid[y, x] = base + t
                    bary[y, x, 0], bary[y, x, 1], bary[y, x, 2] = a, b, c


class Ctx:
    """What a paint function sees, one entry per texel. It fills in the outputs."""

    def __init__(self, P, N, ao, cav, part):
        n = len(P)
        self.P, self.N, self.ao, self.part = P, N, ao, part
        self.edge = np.clip(cav, 0, 1)       # convex edges
        self.cavity = np.clip(-cav, 0, 1)    # creases
        self.col = np.full((n, 3), 0.5, F)   # sRGB
        self.rough = np.full(n, 0.8, F)
        self.metal = np.zeros(n, F)
        self.team = np.zeros(n, F)           # 1 = tinted with the player's colour
        self.glow = np.zeros((n, 3), F)      # r player colour, g infection teal, b lamp amber


@nb.njit(cache=True, fastmath=True)
def _tri(vol, x, y, z):
    nx, ny, nz = vol.shape
    x, y, z = min(max(x, 0.0), nx - 1.001), min(max(y, 0.0), ny - 1.001), min(max(z, 0.0), nz - 1.001)
    i, j, k = int(x), int(y), int(z)
    u, v, w = x - i, y - j, z - k
    return ((vol[i, j, k] * (1 - u) + vol[i + 1, j, k] * u) * (1 - v) + (vol[i, j + 1, k] * (1 - u) + vol[i + 1, j + 1, k] * u) * v) * (1 - w) + \
        ((vol[i, j, k + 1] * (1 - u) + vol[i + 1, j, k + 1] * u) * (1 - v) + (vol[i, j + 1, k + 1] * (1 - u) + vol[i + 1, j + 1, k + 1] * u) * v) * w


@nb.njit(cache=True, fastmath=True)
def _occlusion(P, N, vol, lo, vx, dirs, dist, out):
    for n in range(len(P)):
        s, tot = 0.0, 0.0
        for d in range(len(dirs)):
            dx, dy, dz = dirs[d, 0], dirs[d, 1], dirs[d, 2]
            c = dx * N[n, 0] + dy * N[n, 1] + dz * N[n, 2]
            if c < 0:
                dx, dy, dz, c = -dx, -dy, -dz, -c
            # pull towards the normal so grazing rays don't hit their own surface
            dx, dy, dz = dx + N[n, 0] * 0.35, dy + N[n, 1] * 0.35, dz + N[n, 2] * 0.35
            vis = 1.0
            for q in range(len(dist)):
                t = dist[q]
                h = _tri(vol, (P[n, 0] + dx * t - lo[0]) / vx, (P[n, 1] + dy * t - lo[1]) / vx, (P[n, 2] + dz * t - lo[2]) / vx)
                vis = min(vis, max(0.0, (h + 0.004) / (t * 0.55)))
            s += min(1.0, vis) * (c + 0.2)
            tot += c + 0.2
        out[n] = s / tot


def family(p):
    return p.mesh.split("__")[0] if p.ao == "own" else ""


def field(parts, vx=0.012):
    """The whole model's distance field on a coarse grid, for ambient occlusion."""
    lo = np.min([p.node.bb[0] for p in parts], 0) - 0.1
    hi = np.max([p.node.bb[1] for p in parts], 0) + 0.1
    if any(p.mirror for p in parts):
        m = max(abs(lo[0]), abs(hi[0]))
        lo[0], hi[0] = -m, m
    vx *= max(1.0, float(np.prod((hi - lo) / vx) / 9e6) ** (1 / 3))     # something as big as a room gets a coarser grid
    n = np.ceil((hi - lo) / vx).astype(int) + 1
    P = (lo + np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing="ij"), -1).reshape(-1, 3) * vx).astype(F)
    out = np.full(len(P), 0.3, F)
    for p in parts:
        if not p.ao:
            continue
        for Q in ([P, P * F([-1, 1, 1])] if p.mirror else [P]):
            m = box_dist(Q, p.node.bb) < 0.1
            if m.any():
                out[m] = np.minimum(out[m], p.node.d(Q[m]))
    return out.reshape(n), lo.astype(F), F(vx)


_BAKE = {}


def _bake_job(job):
    pi, sel = job
    b = _BAKE
    p = _PARTS[pi]
    ff, vv, N, T = b["ff"], b["vv"], b["N"], b["T"]
    y, x = b["yx"][0][sel], b["yx"][1][sel]
    t = b["tid"][y, x]
    w = b["bary"][y, x]
    f = ff[t]
    P = (vv[f] * w[:, :, None]).sum(1).astype(F)
    n = (N[f] * w[:, :, None]).sum(1)
    n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9
    tn = (T[f][:, :, :3] * w[:, :, None]).sum(1)
    tn /= np.linalg.norm(tn, axis=1, keepdims=True) + 1e-9
    bt = np.cross(n, tn) * T[f[:, 0]][:, 3:4]
    fn = p.node.d
    for _ in range(2):
        d = fn(P)
        P = P - n.astype(F) * np.clip(d, -0.004, 0.004)[:, None]
    det = p.detail
    g = grad((lambda Q: fn(Q) - det(Q).astype(F)) if det else fn, P, 0.0009)
    flat = np.einsum("ij,ij->i", g, n)
    g = np.where((flat < 0.1)[:, None], n, g)      # reached through to the far side
    base = grad(fn, P, 0.004)
    # curvature: how fast the surface falls away either side
    e = F(0.005)
    s1 = np.cross(base, np.where(np.abs(base[:, 1:2]) < 0.9, F([[0, 1, 0]]), F([[1, 0, 0]])))
    s1 /= np.linalg.norm(s1, axis=1, keepdims=True) + 1e-9
    s2 = np.cross(base, s1)
    d0 = fn(P)
    cv = sum(fn(P + (s * e).astype(F)) for s in (s1, -s1, s2, -s2)) / 4 - d0
    ao = np.empty(len(P), F)
    _occlusion(P + base.astype(F) * F(0.006), base.astype(F), *b["fields"][family(p)], b["dirs"], F([0.02, 0.05, 0.1, 0.17]), ao)
    c = Ctx(P, g, ao, cv / (e * 0.45), p)
    p.mat(c)
    nm = np.stack([np.einsum("ij,ij->i", g, a) for a in (tn, bt, n)], 1)
    nm /= np.linalg.norm(nm, axis=1, keepdims=True) + 1e-9
    fine = np.clip(1 - c.cavity * 0.6, 0, 1)
    return (y, x, np.c_[c.col, c.team], nm, np.c_[ao * fine, c.rough, c.metal], c.glow, P)


def fill(img, mask):
    """Grows baked texels into the gutters between charts."""
    idx = ndimage.distance_transform_edt(~mask, return_distances=False, return_indices=True)
    return img[idx[0], idx[1]]


def build(name, parts, skel, out_glb, out_tex, size=2048, clips=(), empties=(), preview=1):
    """Meshes, unwraps, bakes and writes `name`.glb plus its textures. `preview` divides the
    texture size and sculpt detail for a quick look."""
    global _PARTS, _BAKE
    if not parts:           # a clip library: skeleton and animations only
        write_model(name, [], [], skel, out_glb, clips)
        return
    size //= preview
    _PARTS = parts
    if preview > 1:
        for p in parts:
            p.res *= 1.0 + 0.35 * (preview - 1)
    order = sorted(range(len(parts)), key=lambda i: -np.prod((parts[i].node.bb[1] - parts[i].node.bb[0]) / parts[i].res))
    with mp.get_context("fork").Pool(PROCS) as pool:
        res = pool.map(_mesh_part, order, chunksize=1)
    meshes = [None] * len(parts)
    for i, r in zip(order, res):
        meshes[i] = r
    seen = [i for i, m in enumerate(meshes) if len(m[1])]       # a part wholly buried in others is left out
    parts, meshes = [parts[i] for i in seen], [meshes[i] for i in seen]
    _PARTS = parts
    un = unwrap(meshes, parts, size)
    tid = np.full((size, size), -1, np.int32)
    bary = np.zeros((size, size, 3), F)
    data, vb, fb, spans = [], 0, 0, []
    for (vv, ff, uv), p in zip(un, parts):
        N, T = normals_tangents(vv.astype(np.float64), ff, uv.astype(np.float64))
        _raster(uv.astype(np.float64), ff, tid, bary, size, fb)
        data.append((vv.astype(F), ff + vb, uv, N, T))
        spans.append((fb, fb + len(ff)))
        vb += len(vv)
        fb += len(ff)
    V, FF, _, NN, TT = (np.concatenate([d[k] for d in data]) for k in range(5))
    mask = tid >= 0
    yx = np.nonzero(mask)
    t = tid[yx]
    rng = np.random.default_rng(1)
    dirs = rng.normal(size=(14, 3))
    dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
    _BAKE = dict(ff=FF, vv=V, N=NN, T=TT, yx=yx, tid=tid, bary=bary, dirs=dirs.astype(F), fields={k: field([p for p in parts if family(p) == k], 0.008 if k else 0.012) for k in {family(p) for p in parts}})
    jobs = []
    for i, (a, b) in enumerate(spans):
        sel = np.nonzero((t >= a) & (t < b))[0]
        if len(sel):
            jobs += [(i, s) for s in np.array_split(sel, max(1, len(sel) // 60000))]
    alb, nrm = np.zeros((size, size, 4), F), np.zeros((size, size, 3), F)
    orm, glow = np.zeros((size, size, 3), F), np.zeros((size, size, 3), F)
    with mp.get_context("fork").Pool(PROCS) as pool:
        for y, x, a, n, o, g, _ in pool.imap_unordered(_bake_job, jobs):
            alb[y, x], nrm[y, x], orm[y, x], glow[y, x] = a, n, o, g
    os.makedirs(out_tex, exist_ok=True)

    def u8(a):
        return (np.clip(fill(a, mask), 0, 1) * 255 + 0.5).astype(np.uint8)
    base = os.path.join(out_tex, name)
    alb[:, :, 3] = 0.15 + 0.85 * np.clip(alb[:, :, 3], 0, 1)   # never fully clear: importers repaint those texels
    Image.fromarray(u8(alb), "RGBA").save(base + "_albedo.webp", quality=92, alpha_quality=90, method=4, exact=True)
    Image.fromarray(u8(nrm * 0.5 + 0.5), "RGB").save(base + "_normal.webp", quality=95, method=4)
    Image.fromarray(u8(orm), "RGB").resize((size // 2, size // 2), Image.BOX).save(base + "_orm.webp", quality=88, method=4)
    Image.fromarray(u8(glow), "RGB").resize((size // 2, size // 2), Image.BOX).save(base + "_glow.webp", quality=88, method=4)
    write_model(name, parts, data, skel, out_glb, clips, empties)
    n = sum(len(d[1]) * (2 if p.mirror else 1) for d, p in zip(data, parts))
    print("%s: %d triangles, textures %d px" % (name, n, size))


# --- skin ----------------------------------------------------------------------------------

def seg_dist(P, a, b):
    ab = b - a
    t = np.clip(((P - a) @ ab) / max(1e-9, ab @ ab), 0, 1)
    return np.linalg.norm(P - (a + t[:, None] * ab), axis=1)


def skin(P, p, sk, ff):
    """Joint indices and weights (4 each) for a part's vertices."""
    if isinstance(p.bones, str):
        j = np.zeros((len(P), 4), np.uint8)
        w = np.zeros((len(P), 4), F)
        j[:, 0], w[:, 0] = sk.i(p.bones), 1
        return j, w
    if p.weights is not None:
        W = p.weights(P)
    else:
        D = np.stack([seg_dist(P, *sk.seg(b)) for b in p.bones], 1)
        W = np.exp(-(D - D.min(1, keepdims=True)) / p.soft)
        # relax over the surface so joints bend smoothly
        E = np.concatenate([ff[:, [0, 1]], ff[:, [1, 2]], ff[:, [2, 0]]])
        key = np.round(P * 1e5).astype(np.int64)
        _, inv = np.unique(key, axis=0, return_inverse=True)
        inv = inv.ravel()
        m = inv.max() + 1
        cnt = np.bincount(inv, minlength=m)[:, None]
        X = np.stack([np.bincount(inv, W[:, k], m) for k in range(W.shape[1])], 1) / cnt
        X /= X.sum(1, keepdims=True)
        e0, e1 = inv[E[:, 0]], inv[E[:, 1]]
        deg = np.maximum(1, np.bincount(e0, minlength=m) + np.bincount(e1, minlength=m))[:, None]
        for _ in range(4):
            S = np.stack([np.bincount(e0, X[e1, k], m) + np.bincount(e1, X[e0, k], m) for k in range(X.shape[1])], 1) / deg
            X = X * 0.5 + S * 0.5
        W = X[inv]
    W = W / W.sum(1, keepdims=True)
    idx = np.array([sk.i(b) for b in p.bones], np.uint8)
    top = np.argsort(-W, 1)[:, :4]
    w = np.take_along_axis(W, top, 1).astype(F)
    if w.shape[1] < 4:
        w = np.pad(w, ((0, 0), (0, 4 - w.shape[1])))
        top = np.pad(top, ((0, 0), (0, 4 - top.shape[1])))
    w[w < 0.02] = 0
    w /= w.sum(1, keepdims=True)
    j = idx[top]
    j[w == 0] = 0
    return j, w


def flip(name):
    return name[:-2] + "_r" if name.endswith("_l") else name


# --- glTF ----------------------------------------------------------------------------------

class Glb:
    def __init__(self):
        self.js = {"asset": {"version": "2.0", "generator": "carriers sculpt"}, "buffers": [{}], "bufferViews": [], "accessors": [],
                   "nodes": [], "meshes": [], "materials": [], "scenes": [{"nodes": []}], "scene": 0}
        self.bin = bytearray()

    def acc(self, a, ctype, kind, target=None, norm=False, mm=False):
        a = np.ascontiguousarray(a)
        while len(self.bin) % 4:
            self.bin.append(0)
        bv = {"buffer": 0, "byteOffset": len(self.bin), "byteLength": a.nbytes}
        if target:
            bv["target"] = target
        self.bin += a.tobytes()
        self.js["bufferViews"].append(bv)
        d = {"bufferView": len(self.js["bufferViews"]) - 1, "componentType": ctype, "count": len(a), "type": kind}
        if norm:
            d["normalized"] = True
        if mm:
            d["min"], d["max"] = np.atleast_1d(a.min(0)).tolist(), np.atleast_1d(a.max(0)).tolist()
        self.js["accessors"].append(d)
        return len(self.js["accessors"]) - 1

    def save(self, path):
        while len(self.bin) % 4:
            self.bin.append(0)
        self.js["buffers"][0]["byteLength"] = len(self.bin)
        for k in ("meshes", "materials"):
            if not self.js[k]:
                del self.js[k]
        s = json.dumps(self.js, separators=(",", ":")).encode()
        s += b" " * (-len(s) % 4)
        with open(path, "wb") as f:
            f.write(struct.pack("<III", 0x46546C67, 2, 28 + len(s) + len(self.bin)))
            f.write(struct.pack("<II", len(s), 0x4E4F534A) + s)
            f.write(struct.pack("<II", len(self.bin), 0x004E4942) + bytes(self.bin))


def write_skeleton(g, sk):
    """Adds the Armature node and joints; returns node index per joint."""
    J = g.js["nodes"]
    J.append({"name": "Armature", "children": []})
    g.js["scenes"][0]["nodes"] = [0]
    for i, nm in enumerate(sk.names):
        p = sk.parent[i]
        loc = sk.rest[i] if p < 0 else np.linalg.inv(sk.rest[p]) @ sk.rest[i]
        s = np.linalg.norm(loc[:3, :3], axis=0)
        n = {"name": nm, "translation": loc[:3, 3].tolist(), "rotation": matrix_quat(loc[:3, :3] / s).tolist()}
        J.append(n)
        J[0 if p < 0 else p + 1].setdefault("children", []).append(i + 1)
    g.js["skins"] = [{"joints": [i + 1 for i in range(len(sk.names))], "skeleton": 1, "name": "Armature",
                      "inverseBindMatrices": g.acc(np.stack([np.linalg.inv(m).T for m in sk.rest]).astype(F), 5126, "MAT4")}]


def write_clips(g, sk, clips):
    for cl in clips:
        ch, sa = [], []
        tm = g.acc(cl.times.astype(F), 5126, "SCALAR", mm=True)
        for i in range(len(sk.names)):
            for path, arr in (("rotation", cl.rot[:, i]), ("translation", cl.pos[:, i])):
                if path == "translation" and np.ptp(arr, axis=0).max() < 1e-5 and np.abs(arr[0] - cl.rest_pos[i]).max() < 1e-5:
                    continue
                sa.append({"input": tm, "output": g.acc(arr.astype(F), 5126, "VEC4" if path == "rotation" else "VEC3"), "interpolation": "LINEAR"})
                ch.append({"sampler": len(sa) - 1, "target": {"node": i + 1, "path": path}})
        g.js.setdefault("animations", []).append({"name": cl.name, "channels": ch, "samplers": sa})


def write_model(name, parts, data, sk, path, clips=(), empties=()):
    g = Glb()
    write_skeleton(g, sk)
    J = g.js["nodes"]
    if not parts:
        write_clips(g, sk, clips)
        g.save(path)
        return
    g.js["materials"] = [{"name": "sculpt_" + name, "pbrMetallicRoughness": {"roughnessFactor": 0.8, "metallicFactor": 0.0}}]
    groups = {}
    for p, (vv, _, uv, N, T) in zip(parts, data):
        groups.setdefault((p.mesh, p.bones if p.mesh else ""), [])
    base = 0
    for p, (vv, ff, uv, N, T) in zip(parts, data):
        f = ff - base
        base += len(vv)
        j, w = skin(vv, p, sk, f)
        groups[(p.mesh, p.bones if p.mesh else "")].append((vv, f, uv, N, T, j, w))
        if p.mirror:
            m = F([-1, 1, 1])
            import copy
            q = copy.copy(p)
            q.bones = flip(p.bones) if isinstance(p.bones, str) else [flip(b) for b in p.bones]
            q.weights = None if p.weights is None else (lambda P, fn=p.weights: fn(P * F([-1, 1, 1])))
            j2, w2 = skin(vv * m, q, sk, f)
            tan = T.copy()
            tan[:, 0] *= -1
            tan[:, 3] *= -1
            nm = p.mesh[:-2] + "_r" if p.mesh.endswith("_l") else p.mesh
            groups.setdefault((nm, q.bones if p.mesh else ""), []).append((vv * m, f[:, ::-1], uv, N * m, tan, j2, w2))
    for (mesh, bone), items in groups.items():
        off, idx = 0, []
        for it in items:
            idx.append(it[1] + off)
            off += len(it[0])
        cat = [np.concatenate([it[k] for it in items]) for k in (0, 2, 3, 4, 5, 6)]
        P, uv, N, T, jj, ww = cat
        col = np.stack([P[:, 0] / 2 + 0.5, -P[:, 2] / 2 + 0.5, P[:, 1] / 2.5, np.ones(len(P))], 1)   # rest position, for the shader's veins
        if mesh:
            M = np.linalg.inv(sk.rest[sk.i(bone)])
            P = P @ M[:3, :3].T + M[:3, 3]
            N, T = N @ M[:3, :3].T, np.c_[T[:, :3] @ M[:3, :3].T, T[:, 3]]
        T[:, :3] /= np.linalg.norm(T[:, :3], axis=1, keepdims=True) + 1e-9
        at = {"POSITION": g.acc(P.astype(F), 5126, "VEC3", 34962, mm=True), "NORMAL": g.acc(N.astype(F), 5126, "VEC3", 34962),
              "TANGENT": g.acc(T.astype(F), 5126, "VEC4", 34962), "TEXCOORD_0": g.acc(uv.astype(F), 5126, "VEC2", 34962),
              "COLOR_0": g.acc((np.clip(col, 0, 1) * 65535).astype(np.uint16), 5123, "VEC4", 34962, norm=True)}
        if not mesh:
            at["JOINTS_0"] = g.acc(jj, 5121, "VEC4", 34962)
            at["WEIGHTS_0"] = g.acc(ww.astype(F), 5126, "VEC4", 34962)
        g.js["meshes"].append({"name": mesh or name, "primitives": [{"attributes": at, "material": 0,
                              "indices": g.acc(np.concatenate(idx).astype(np.uint32).ravel(), 5125, "SCALAR", 34963)}]})
        n = {"name": mesh or name, "mesh": len(g.js["meshes"]) - 1}
        if not mesh:
            n["skin"] = 0
        J.append(n)
        J[0 if not mesh else sk.i(bone) + 1].setdefault("children", []).append(len(J) - 1)
    write_clips(g, sk, clips)
    g.save(path)
