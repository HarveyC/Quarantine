"""Signed distance shapes for the sculpted characters (see README.md in this folder).

Everything is in metres in the game's axes: Y up, the character faces +Z, its left is +X.
A shape is a Node with `d(P)` (distance at points P, an N x 3 float32 array) and a bounding box
`bb` that lets unions skip the shapes a point is nowhere near.
"""
import math

import numba as nb
import numpy as np

F = np.float32
BIG = 9.0


def v(*a):
    return np.array(a, dtype=F)


def norm(a):
    a = np.asarray(a, dtype=np.float64)
    return a / max(1e-9, np.linalg.norm(a))


def euler(x=0.0, y=0.0, z=0.0):
    """Rotation matrix from degrees, applied Z, then X, then Y (yaw last)."""
    x, y, z = (math.radians(t) for t in (x, y, z))
    cx, sx, cy, sy, cz, sz = math.cos(x), math.sin(x), math.cos(y), math.sin(y), math.cos(z), math.sin(z)
    rx = np.array([[1, 0, 0], [0, cx, -sx], [0, sx, cx]])
    ry = np.array([[cy, 0, sy], [0, 1, 0], [-sy, 0, cy]])
    rz = np.array([[cz, -sz, 0], [sz, cz, 0], [0, 0, 1]])
    return ry @ rx @ rz


def frame(y, z=(0, 0, 1)):
    """Axes with +Y along `y` and +Z as near `z` as possible (columns X, Y, Z)."""
    y = norm(y)
    z = np.asarray(z, dtype=np.float64)
    z = z - y * z.dot(y)
    if np.linalg.norm(z) < 1e-4:
        z = np.array([1.0, 0, 0]) - y * y[0]
    z = norm(z)
    return np.stack([np.cross(y, z), y, z], axis=1)


# --- noise ---------------------------------------------------------------------------------

@nb.njit(fastmath=True, inline="always")
def _h(i, j, k):
    n = (i * 374761393 + j * 668265263 + k * 1274126177) & 0xFFFFFFFF
    n = ((n ^ (n >> 13)) * 1274126177) & 0xFFFFFFFF
    return ((n ^ (n >> 16)) & 0xFFFFFF) / 16777215.0


@nb.njit(fastmath=True, cache=True)
def _noise(P, out, f, sx, sy, sz):
    for n in range(P.shape[0]):
        x, y, z = P[n, 0] * f * sx + 100.0, P[n, 1] * f * sy + 100.0, P[n, 2] * f * sz + 100.0
        i, j, k = int(math.floor(x)), int(math.floor(y)), int(math.floor(z))
        u, w, t = x - i, y - j, z - k
        u, w, t = u * u * (3 - 2 * u), w * w * (3 - 2 * w), t * t * (3 - 2 * t)
        a = _h(i, j, k) * (1 - u) + _h(i + 1, j, k) * u
        b = _h(i, j + 1, k) * (1 - u) + _h(i + 1, j + 1, k) * u
        c = _h(i, j, k + 1) * (1 - u) + _h(i + 1, j, k + 1) * u
        d = _h(i, j + 1, k + 1) * (1 - u) + _h(i + 1, j + 1, k + 1) * u
        out[n] = (a * (1 - w) + b * w) * (1 - t) + (c * (1 - w) + d * w) * t


def noise(P, f, s=(1, 1, 1), off=0.0):
    """Value noise 0..1 at `f` cells per metre, stretched per axis by `s`."""
    out = np.empty(len(P), F)
    _noise(np.asarray(P + F(off), F), out, f, *s)
    return out


def fbm(P, f, oct=4, s=(1, 1, 1), off=0.0):
    a, t, w = 0.0, 0.0, 1.0
    for i in range(oct):
        a = a + noise(P, f * 2.03 ** i, s, off + i * 7.3) * w
        t += w
        w *= 0.5
    return a / t


def ridge(P, f, oct=2, s=(1, 1, 1), off=0.0):
    """Thin bright lines (veins, cracks, wrinkles): 1 on the line, 0 away from it."""
    return 1.0 - np.abs(fbm(P, f, oct, s, off) * 2.0 - 1.0)


@nb.njit(fastmath=True, cache=True)
def _cells(P, f, d1, d2, idn):
    for n in range(P.shape[0]):
        x, y, z = P[n, 0] * f + 100.0, P[n, 1] * f + 100.0, P[n, 2] * f + 100.0
        i, j, k = int(math.floor(x)), int(math.floor(y)), int(math.floor(z))
        a, b, best = 9.0, 9.0, 0.0
        for di in range(-1, 2):
            for dj in range(-1, 2):
                for dk in range(-1, 2):
                    p, q, r = i + di, j + dj, k + dk
                    h = _h(p, q, r)
                    ex = p + h - x
                    ey = q + _h(p + 57, q, r) - y
                    ez = r + _h(p, q + 113, r) - z
                    d = math.sqrt(ex * ex + ey * ey + ez * ez)
                    if d < a:
                        b = a
                        a = d
                        best = h
                    elif d < b:
                        b = d
        d1[n], d2[n], idn[n] = a, b, best


def cells(P, f):
    """Voronoi: distance to the nearest and second nearest point (in cells), and a cell id."""
    a, b, c = (np.empty(len(P), F) for _ in range(3))
    _cells(np.asarray(P, F), f, a, b, c)
    return a, b, c


def smooth(a, b, x):
    t = np.clip((x - a) / (b - a), 0.0, 1.0)
    return t * t * (3.0 - 2.0 * t)


def mix(a, b, t):
    if np.ndim(a) and np.ndim(b) or np.ndim(t):
        t = np.asarray(t)
        if (np.ndim(a) == 2 or np.ndim(b) == 2 or (np.ndim(a) == 1 and len(a) == 3) or (np.ndim(b) == 1 and len(b) == 3)) and t.ndim == 1:
            t = t[:, None]
    return a * (1 - t) + b * t


# --- nodes ---------------------------------------------------------------------------------

def smin(a, b, k):
    if k <= 0:
        return np.minimum(a, b)
    h = np.maximum(k - np.abs(a - b), 0.0) / k
    return np.minimum(a, b) - h * h * k * 0.25


def box_dist(P, bb):
    q = np.maximum(np.maximum(bb[0] - P, P - bb[1]), 0.0)
    return np.sqrt(np.einsum("ij,ij->i", q, q))


class Node:
    bb = (v(-BIG, -BIG, -BIG), v(BIG, BIG, BIG))

    def d(self, P):
        raise NotImplementedError

    def __or__(self, o):
        return Union([self, o])

    def __sub__(self, o):
        return Cut(self, o)

    def __and__(self, o):
        return Both(self, o)

    def cut(self, o, k=0.0):
        return Cut(self, o, k)

    def both(self, o, k=0.0):
        return Both(self, o, k)

    def grow(self, r):
        return Offset(self, r)

    def shell(self, inner, outer):
        """A layer of material between two offsets of this surface (clothes, plates)."""
        return Shell(self, inner, outer)

    def at(self, pos=(0, 0, 0), rot=None, s=1.0):
        return Move(self, pos, rot, s)

    def mirror(self):
        """This shape and its mirror image across the body's middle."""
        return Mirror(self)

    def disp(self, fn, amt):
        return Disp(self, fn, amt)


class Union(Node):
    """Blends children together; each may be a node or (node, k) with its own blend radius."""

    def __init__(self, kids, k=0.0):
        self.kids = [(c if isinstance(c, tuple) else (c, k)) for c in kids]
        m = max(k for _, k in self.kids)
        self.bb = (np.min([c.bb[0] for c, _ in self.kids], 0) - F(m * 0.25), np.max([c.bb[1] for c, _ in self.kids], 0) + F(m * 0.25))

    def d(self, P):
        out = None
        for c, k in self.kids:
            far = box_dist(P, c.bb)
            near = far < max(k, 0.0) + 0.03
            m = int(near.sum())
            if m == len(P):
                dc = c.d(P)
            else:
                dc = far + F(0.01)
                if m:
                    dc[near] = c.d(P[near])
            out = dc if out is None else smin(out, dc, k)
        return out


class Cut(Node):
    def __init__(self, a, b, k=0.0):
        self.a, self.b, self.k, self.bb = a, b, k, a.bb

    def d(self, P):
        da = self.a.d(P)
        near = box_dist(P, self.b.bb) < self.k + 0.03
        if near.any():
            da[near] = -smin(-da[near], self.b.d(P[near]), self.k)
        return da


class Both(Node):
    def __init__(self, a, b, k=0.0):
        self.a, self.b, self.k = a, b, k
        self.bb = (np.maximum(a.bb[0], b.bb[0]), np.minimum(a.bb[1], b.bb[1]))

    def d(self, P):
        return -smin(-self.a.d(P), -self.b.d(P), self.k)


class Offset(Node):
    def __init__(self, a, r):
        self.a, self.r = a, F(r)
        self.bb = (a.bb[0] - max(0, r), a.bb[1] + max(0, r))

    def d(self, P):
        return self.a.d(P) - self.r


class Shell(Node):
    def __init__(self, a, inner, outer):
        self.a, self.m, self.h = a, F((inner + outer) / 2), F((outer - inner) / 2)
        self.bb = (a.bb[0] - F(max(0, outer)), a.bb[1] + F(max(0, outer)))

    def d(self, P):
        return np.abs(self.a.d(P) - self.m) - self.h


class Move(Node):
    def __init__(self, a, pos, rot=None, s=1.0):
        self.a, self.pos, self.s = a, np.asarray(pos, F), F(s)
        self.R = np.asarray(rot if rot is not None else np.eye(3), F)
        lo, hi = a.bb
        c = np.array([[(lo, hi)[i][0], (lo, hi)[j][1], (lo, hi)[k][2]] for i in (0, 1) for j in (0, 1) for k in (0, 1)], F)
        c = c * self.s @ self.R.T + self.pos
        self.bb = (c.min(0), c.max(0))

    def d(self, P):
        return self.a.d(((P - self.pos) @ self.R) / self.s) * self.s


class Mirror(Node):
    def __init__(self, a):
        self.a = a
        x = max(abs(float(a.bb[0][0])), abs(float(a.bb[1][0])))
        self.bb = (v(-x, a.bb[0][1], a.bb[0][2]), v(x, a.bb[1][1], a.bb[1][2]))

    def d(self, P):
        Q = P.copy()
        Q[:, 0] = np.abs(Q[:, 0])
        return self.a.d(Q)


class Flip(Node):
    """The mirror image alone: a shape modelled on the left, worn on the right."""

    def __init__(self, a):
        self.a = a
        lo, hi = a.bb
        self.bb = (F([-hi[0], lo[1], lo[2]]), F([-lo[0], hi[1], hi[2]]))

    def d(self, P):
        return self.a.d(P * F([-1, 1, 1]))


class Disp(Node):
    """Pushes the surface out by fn(P) metres (at most `amt`)."""

    def __init__(self, a, fn, amt):
        self.a, self.fn = a, fn
        self.bb = (a.bb[0] - F(amt), a.bb[1] + F(amt))

    def d(self, P):
        d = self.a.d(P)
        near = d < 0.06
        if near.any():
            d[near] -= self.fn(P[near]).astype(F)
        return d


class Half(Node):
    """Everything on the -n side of the plane through `p`."""

    def __init__(self, p, n):
        self.p, self.n = np.asarray(p, F), np.asarray(norm(n), F)

    def d(self, P):
        return (P - self.p) @ self.n


class Ball(Node):
    """Sphere or ellipsoid with radii `r`, turned by `rot`."""

    def __init__(self, c, r, rot=None):
        self.c = np.asarray(c, F)
        self.r = np.asarray(r if np.ndim(r) else (r, r, r), F)
        self.R = None if rot is None else np.asarray(rot, F)
        m = self.r if rot is None else np.sqrt(((self.R * self.r) ** 2).sum(1))
        self.bb = (self.c - m, self.c + m)

    def d(self, P):
        q = P - self.c
        if self.R is not None:
            q = q @ self.R
        a = q / self.r
        k0 = np.sqrt(np.einsum("ij,ij->i", a, a))
        b = a / self.r
        k1 = np.sqrt(np.einsum("ij,ij->i", b, b)) + F(1e-6)
        return np.where(k0 < 1e-3, -self.r.min(), k0 * (k0 - 1.0) / k1).astype(F)


class Box(Node):
    """Box of full size `s`, its edges rounded by `r`; `ch` cuts flat bevels instead."""

    def __init__(self, c, s, r=0.004, rot=None, ch=0.0):
        self.c, self.h, self.r, self.ch = np.asarray(c, F), np.asarray(s, F) / 2, F(r), F(ch)
        self.R = None if rot is None else np.asarray(rot, F)
        m = self.h if rot is None else np.abs(self.R) @ self.h
        self.bb = (self.c - m, self.c + m)

    def d(self, P):
        q = P - self.c
        if self.R is not None:
            q = q @ self.R
        q = np.abs(q) - (self.h - self.r)
        o = np.maximum(q, 0.0)
        d = np.sqrt(np.einsum("ij,ij->i", o, o)) + np.minimum(q.max(1), 0.0) - self.r
        if self.ch > 0:
            s = np.sort(q, 1)
            d = np.maximum(d, (s[:, 1] + s[:, 2] + self.ch) * F(0.7071) - self.r)
        return d


class Cone(Node):
    """Tapered capsule from `a` (radius ra) to `b` (rb). `flat` squashes the cross-section
    (side, front), `z` is which way its front faces."""

    def __init__(self, a, b, ra, rb=None, flat=(1.0, 1.0), z=(0, 0, 1)):
        self.a, self.ra = np.asarray(a, F), float(ra)
        self.rb = float(rb if rb is not None else ra)
        ax = np.asarray(b, np.float64) - np.asarray(a, np.float64)
        self.L = max(1e-5, float(np.linalg.norm(ax)))
        self.R = frame(ax, z).astype(F)
        self.f = np.asarray(flat, F)
        m = max(self.ra, self.rb) * max(1.0, *flat)
        b = np.asarray(b, F)
        self.bb = (np.minimum(self.a, b) - F(m), np.maximum(self.a, b) + F(m))

    def d(self, P):
        q = (P - self.a) @ self.R
        x = np.sqrt((q[:, 0] / self.f[0]) ** 2 + (q[:, 2] / self.f[1]) ** 2)
        y = q[:, 1]
        k = (self.ra - self.rb) / self.L
        k = max(-0.999, min(0.999, k))
        c = math.sqrt(1 - k * k)
        t = y * c - x * k      # which part of the cone is nearest
        d = np.where(t < 0, np.sqrt(x * x + y * y) - self.ra,
                     np.where(t > c * self.L, np.sqrt(x * x + (y - self.L) ** 2) - self.rb, x * c + y * k - self.ra))
        m = float(min(1.0, self.f.min()))
        return (d * m).astype(F)


class Rod(Node):
    """Flat-ended cylinder from `a` to `b`, edges rounded by `e`; rb tapers it."""

    def __init__(self, a, b, r, e=0.002, rb=None, sides=0):
        self.a, self.r, self.e = np.asarray(a, F), float(r), float(e)
        self.rb = float(rb if rb is not None else r)
        self.sides = sides
        ax = np.asarray(b, np.float64) - np.asarray(a, np.float64)
        self.L = float(np.linalg.norm(ax))
        self.R = frame(ax, (0.13, 0.21, 1)).astype(F) if not sides else frame(ax).astype(F)
        m, b = max(self.r, self.rb) * (1.0 if not sides else 1.16), np.asarray(b, F)
        w = np.sqrt(np.maximum(0, 1 - norm(ax) ** 2)) * m
        self.bb = (np.minimum(self.a, b) - w.astype(F), np.maximum(self.a, b) + w.astype(F))

    def d(self, P):
        q = (P - self.a) @ self.R
        if self.sides:
            n = self.sides
            an = np.arctan2(q[:, 0], q[:, 2])
            st = 2 * math.pi / n
            an = (an + st / 2) % st - st / 2
            x = np.hypot(q[:, 0], q[:, 2]) * np.cos(an)
        else:
            x = np.hypot(q[:, 0], q[:, 2])
        t = np.clip(q[:, 1] / self.L, 0, 1)
        dx = x - (self.r + (self.rb - self.r) * t) + self.e
        dy = np.abs(q[:, 1] - self.L / 2) - self.L / 2 + self.e
        return (np.minimum(np.maximum(dx, dy), 0) + np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) - self.e).astype(F)


class Ring(Node):
    """Torus round axis `n`: ring radius R, tube radius r (or a (height, width) flat band)."""

    def __init__(self, c, n, R, r, flat=1.0, squash=(1.0, 1.0)):
        self.c, self.n, self.Rr, self.r, self.flat = np.asarray(c, F), n, F(R), F(r), F(flat)
        self.M = frame(n).astype(F)
        self.sq = squash
        m = R * max(squash) + r * max(1, flat)
        self.bb = (self.c - F(m), self.c + F(m))

    def d(self, P):
        q = (P - self.c) @ self.M
        x = np.hypot(q[:, 0] / self.sq[0], q[:, 2] / self.sq[1]) - self.Rr
        y = q[:, 1] / self.flat
        return ((np.hypot(x, y) - self.r) * min(1.0, float(self.flat), *self.sq)).astype(F)


def tube(pts, r, rb=None, flat=(1, 1), z=(0, 0, 1), k=0.0, n=0):
    """A chain of tapered capsules through `pts` (a horn, tendril, hose). With n > 0 the points
    are first smoothed into a curve of n pieces. `r` may be a list, one per point."""
    pts = [np.asarray(p, np.float64) for p in pts]
    rr = list(r) if np.ndim(r) else list(np.linspace(r, rb if rb is not None else r, len(pts)))
    if n:
        pts, rr = curve(pts, n), np.interp(np.linspace(0, len(rr) - 1, n + 1), range(len(rr)), rr)
    return Union([Cone(pts[i], pts[i + 1], rr[i], rr[i + 1], flat, z) for i in range(len(pts) - 1)], k)


def curve(pts, n):
    """n + 1 points along the Catmull-Rom curve through `pts`."""
    p = np.array([2 * np.asarray(pts[0]) - pts[1], *pts, 2 * np.asarray(pts[-1]) - pts[-2]], np.float64)
    out = []
    for u in np.linspace(0, len(pts) - 1, n + 1):
        i = min(int(u), len(pts) - 2)
        t = u - i
        a, b, c, d = p[i], p[i + 1], p[i + 2], p[i + 3]
        out.append(0.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3))
    return out


@nb.njit(fastmath=True, cache=True)
def _poly(x, y, vx, vy, out):
    n = len(vx)
    for p in range(len(x)):
        d = (x[p] - vx[0]) ** 2 + (y[p] - vy[0]) ** 2
        s = 1.0
        j = n - 1
        for i in range(n):
            ex, ey = vx[j] - vx[i], vy[j] - vy[i]
            wx, wy = x[p] - vx[i], y[p] - vy[i]
            t = min(1.0, max(0.0, (wx * ex + wy * ey) / (ex * ex + ey * ey + 1e-12)))
            bx, by = wx - ex * t, wy - ey * t
            d = min(d, bx * bx + by * by)
            c0, c1, c2 = y[p] >= vy[i], y[p] < vy[j], ex * wy > ey * wx
            if (c0 and c1 and c2) or (not c0 and not c1 and not c2):
                s = -s
            j = i
        out[p] = s * math.sqrt(d)


class Plate(Node):
    """A flat polygon (x, y points) given thickness `t` along +-Z, corners rounded by `rc`,
    edges by `e`, or bevelled by `ch`. `bend_x` / `bend_y` curve it back (-Z) round a cylinder
    of that radius, like armour round a body. Placed by `c` and `rot`."""

    def __init__(self, poly, t, c=(0, 0, 0), rot=None, e=0.003, rc=0.0, bend_x=0.0, bend_y=0.0, ch=0.0, sym=False):
        p = np.asarray(poly, np.float64)
        if sym:
            p = np.concatenate([p, p[::-1] * [-1, 1]])
        self.vx, self.vy = p[:, 0].astype(F), p[:, 1].astype(F)
        self.t, self.e, self.rc, self.ch = t / 2, e, rc, ch
        self.bx, self.by = bend_x, bend_y
        self.c, self.R = np.asarray(c, F), np.asarray(rot if rot is not None else np.eye(3), F)
        w, h = np.abs(p).max(0) + rc
        dz = self.t + (w * w / (2 * bend_x) * 1.4 if bend_x else 0) + (h * h / (2 * bend_y) * 1.4 if bend_y else 0)
        lo, hi = p.min(0) - rc, p.max(0) + rc
        cs = np.array([[x, y, z] for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (-dz, self.t)], F) @ self.R.T + self.c
        self.bb = (cs.min(0) - F(0.002), cs.max(0) + F(0.002))

    def local(self, P):
        q = (P - self.c) @ self.R
        x, y, z = q[:, 0], q[:, 1], q[:, 2]
        if self.bx:
            r = self.bx
            x, z = r * np.arctan2(x, z + r), np.hypot(x, z + r) - r
        if self.by:
            r = self.by
            y, z = r * np.arctan2(y, z + r), np.hypot(y, z + r) - r
        return np.ascontiguousarray(x, F), np.ascontiguousarray(y, F), np.ascontiguousarray(z, F)

    def d(self, P):
        x, y, z = self.local(P)
        s = np.empty(len(P), F)
        _poly(x, y, self.vx, self.vy, s)
        dx, dy = s - self.rc + self.e, np.abs(z) - self.t + self.e
        d = np.minimum(np.maximum(dx, dy), 0) + np.hypot(np.maximum(dx, 0), np.maximum(dy, 0)) - self.e
        if self.ch:
            d = np.maximum(d, (dx + dy + self.ch) * 0.7071 - self.e)
        return d.astype(F)


def rect(w, h, c=0.0):
    """Polygon of a w x h rectangle, its corners cut by c."""
    w, h = w / 2, h / 2
    if not c:
        return [(-w, -h), (w, -h), (w, h), (-w, h)]
    return [(-w + c, -h), (w - c, -h), (w, -h + c), (w, h - c), (w - c, h), (-w + c, h), (-w, h - c), (-w, -h + c)]
