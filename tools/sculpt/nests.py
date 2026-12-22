"""What the Bloom builds where it stands still: roots, lips, sacs, and the people it is made from.
Shared by the hive node, the egg sac, the spore nest and the Source's roots."""
import math

import numpy as np

import paint as M
from anim import Clip
from build import Skeleton  # noqa: F401
from sdf import Ball, Box, Cone, F, Union, cells, curve, euler, fbm, frame, mix, norm, ridge, smooth, tube
from the_source import V, bark, beat, polar, rope, rough, sacs  # noqa: F401


def hinge(a):
    return euler(0, a)


def hand(c, T, s=1.0, curl=0.5, L=0.30):
    """An arm to the elbow, coming up out of something: `c` the wrist, T's +Y along the hand."""
    w = lambda x, y, z: c + T @ (V(x, y, z) * s)
    k = [tube([w(0.02, -L, -0.04), w(0.01, -L * 0.5, -0.01), w(0, 0, 0)], [0.044 * s, 0.040 * s, 0.024 * s], n=5), (Ball(w(0, 0.045, 0), (0.040 * s, 0.050 * s, 0.018 * s), T), 0.018)]
    for i, x in enumerate((-0.032, -0.011, 0.011, 0.032)):
        g = curl * (0.7 + 0.25 * i)
        a = w(x, 0.082, 0)
        b = a + T @ (V(x * 0.35, 0.040 * math.cos(g), 0.040 * math.sin(g)) * s)
        d = b + T @ (V(x * 0.2, 0.036 * math.cos(g * 2.2), 0.036 * math.sin(g * 2.2)) * s)
        k.append((tube([a, b, d], [0.0115 * s, 0.0100 * s, 0.0060 * s]), 0.008))
    k.append((tube([w(0.030, 0.015, 0.004), w(0.062, 0.045, 0.022), w(0.066, 0.078, 0.040)], [0.014 * s, 0.011 * s, 0.007 * s]), 0.010))
    return Union(k)


def petal(a, r0, L, w, y0=0.0, lift=62, curl=0.35, th=0.022):
    """One lip of a mouth at bearing `a`: a thick leaf standing on a ring of radius r0, edges ragged."""
    T = hinge(a)
    e = math.radians(lift)
    p = lambda u, x: polar(r0, a, y0) + T @ V(x, L * u * math.sin(e + curl * u), L * u * math.cos(e + curl * u))
    k = []
    for u in np.linspace(0, 1, 9):
        half = w * (1 - u ** 2.6) ** 0.5 * (0.75 + 0.35 * math.sin(math.pi * u)) + 0.010
        R = T @ euler(90 - math.degrees(e + curl * u))
        k.append((Ball(p(u, 0), (half, L * 0.115, th * (1.25 - 0.7 * u)), R), L * 0.07))
    k.append((tube([p(u, 0) - T @ V(0, 0, 0.012) for u in (0, 0.3, 0.6, 0.95)], [th * 1.3, th * 1.1, th * 0.8, th * 0.3]), 0.02))     # the midrib
    n = Union(k)
    for j, s in ((3, 1), (5, -1), (6, 1), (4, -1)):       # teeth along the edge
        u = j / 7
        half = w * (1 - u ** 2.6) ** 0.5 * (0.75 + 0.35 * math.sin(math.pi * u))
        q = p(u, s * half * 0.96)
        n = Union([n, (Cone(q, q + T @ V(s * 0.02, 0.012, -0.055) * (L / 0.4), 0.013 * L / 0.4, 0.002), 0.008)])
    return n


def lip(c):
    """Outside a petal is hide, inside is wet and lit."""
    P = c.P
    r = np.hypot(P[:, 0], P[:, 2])
    inn = smooth(0.15, 0.55, -(c.N[:, 0] * P[:, 0] + c.N[:, 2] * P[:, 2]) / np.maximum(r, 1e-3) + 0.35 * c.N[:, 1])
    n = fbm(P, 14, 4)
    hide = mix(np.tile(M.rgb("2b211d"), (len(P), 1)).astype(F), M.rgb("7a6653"), np.clip(n * 1.1 + 0.4 * c.edge, 0, 1))
    wet = mix(np.tile(M.rgb("5b1f22"), (len(P), 1)).astype(F), M.rgb("a65a50"), n)
    v = smooth(0.90, 0.975, ridge(P, 13, 3, off=4))
    c.col = mix(hide, mix(wet, M.rgb("7fe6cf"), v * 0.8), inn)
    c.col = mix(c.col, M.rgb("140d0c"), np.clip(c.cavity * 0.6 + (1 - c.ao) * 0.5, 0, 1))
    c.glow[:, 1] = np.clip(v * inn * 0.5, 0, 1)
    c.rough = mix(np.full(len(P), 0.7, F), 0.25, inn)


def skin(c):
    """Somebody's, and it has been a while."""
    M.flesh("85806c", bruise="4b4a55", wet=0.5, limb=lambda P: smooth(0.30, 0.02, P[:, 1]) * 0.7)(c)


def slabs(pts, col="5d5a52"):
    """Floor that was in the way: [(bearing, radius, size, lift)]."""
    k = []
    for a, r, s, l in pts:
        k.append(Box(polar(r, a, 0.02 + s * 0.20), (s, s * 0.30, s * 0.8), 0.006, hinge(a + 20 * math.sin(a)) @ euler(-l, 0, 8 * math.sin(a * 2)), ch=0.01))
    return Union(k).disp(lambda P: (fbm(P, 18, 3) - 0.5) * 0.022, 0.015)


def concrete(c):
    n = fbm(c.P, 9, 4)
    c.col = (M.rgb("5f5a50") * (0.6 + 0.7 * n)[:, None]).astype(F)
    c.col = mix(c.col, M.rgb("948c7c"), c.edge * 0.6)
    c.rough[:] = 0.92
    M.finish(c, 0.3)


def clips(name, sk, idle, L, hit, death, DL, **more):
    c = lambda n, l, f, loop=False: Clip(name + "_" + n, sk, l, f, loop=loop, springs={})
    return [c("Idle", L, idle, True), c("Run", L, idle, True), c("HitReact", 0.5, hit), c("Death", DL, death)] + [c(n, l, f) for n, (l, f) in more.items()]
