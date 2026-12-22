"""What the other soldier classes share on top of the Trooper's kit (trooper.kit)."""
import numpy as np

import paint as M
import soldier as S
import trooper as T
from build import Part, flip
from sdf import Ball, Box, Cone, F, Flip, Half, Plate, Ring, Rod, Union, euler, mix, norm, smooth

HEAD, SHO, ELB, WRI, HIP, KNE, ANK = S.HEAD, S.SHO, S.ELB, S.WRI, S.HIP, S.KNE, S.ANK
PACK = S.PACK
SPINE2 = ["spine_02", "spine_03"]
ARMB = ["spine_03", "clavicle_l", "upperarm_l", "lowerarm_l", "hand_l"]
DARK = "37393b"


def drop(k, *names):
    for n in names:
        k.pop(n, None)


def put(k, *parts):
    for p in parts:
        k[p.name] = p


def split(k, name):
    """Turns a mirrored part into its left half (`name`_l) and right half (`name`_r)."""
    p = k.pop(name)
    d = dict(p.__dict__)
    d["mirror"] = False
    for a in ("name", "node", "mat", "bones", "res", "tris"):
        d.pop(a)
    left = Part(name + "_l", p.node, p.mat, p.bones, p.res, p.tris, **d)
    b = flip(p.bones) if isinstance(p.bones, str) else [flip(x) for x in p.bones]
    k[name + "_l"] = left
    k[name + "_r"] = Part(name + "_r", Flip(p.node), p.mat, b, p.res, p.tris, **d)


def cross(c, x, y, r, w, axes=(0, 1)):
    """0..1 mask of a plus sign at (x, y) of the point's `axes`, arms `r` long and `w` thick."""
    a, b = np.abs(c.P[:, axes[0]] - x), np.abs(c.P[:, axes[1]] - y)
    e = 0.0012
    return np.maximum(smooth(r + e, r - e, a) * smooth(w + e, w - e, b), smooth(w + e, w - e, a) * smooth(r + e, r - e, b))


def goggles(r=0.030, x=0.036, y=-0.002, z=0.098):
    """Two round eyepieces: the rims, and the lit glass."""
    rim, glass = [], []
    for s in (1, -1):
        a, d = HEAD + [s * x, y, z], norm((s * 0.30, 0.02, 1))
        rim += [Rod(a - d * 0.030, a + d * 0.012, r + 0.004, 0.003), Ring(a + d * 0.013, d, r, 0.0045)]
        glass.append(Rod(a + d * 0.006, a + d * 0.016, r - 0.002, 0.003))
    return Union(rim).cut(Union([Rod(HEAD + [s * x, y, z] + norm((s * 0.30, 0.02, 1)) * 0.008, HEAD + [s * x, y, z] + norm((s * 0.30, 0.02, 1)) * 0.03, r - 0.002, 0.001) for s in (1, -1)])), Union(glass)


def hazard(period=0.05, axis=0, dark="1c1c1a", lit="b38a2c"):
    """Diagonal warning stripes."""
    def f(c):
        u = (c.P[:, axis] + c.P[:, 1]) / period % 1.0
        on = smooth(0.47, 0.50, u) * smooth(1.0, 0.97, u)
        c.col = mix(np.tile(M.rgb(lit), (len(u), 1)).astype(F), M.rgb(dark), on)
        c.team[:] = 0
    return f
