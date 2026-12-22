"""A spore nest: the floor here breathes. Somebody lay down on it, and it has grown up through the
gaps: five chimneys with frilled lips that swell, hold, and let go, one after another."""
import math

import numpy as np

import nests as N
import paint as M
from anim import keys
from build import Part, Skeleton
from infected import shelf
from nests import V, bark, hinge, polar, rope, rough
from sdf import Ball, Cone, F, Ring, Union, cells, curve, euler, fbm, mix, norm, ridge, smooth, tube

# bearing, radius, height, mouth
CH = [(0, 0.03, 0.40, 0.088), (70, 0.25, 0.27, 0.066), (150, 0.27, 0.31, 0.070), (222, 0.25, 0.22, 0.060), (300, 0.27, 0.34, 0.072)]


def skeleton():
    sk = Skeleton()
    sk.add("root", None, (0, 0, 0))
    sk.add("spine_03", "root", (0, 0.05, 0), tail=(0, 0.2, 0))
    sk.add("Head", "spine_03", (0, 0.20, 0), tail=(0, 0.35, 0))
    for i, (a, r, h, m) in enumerate(CH):
        sk.add("ch%d" % i, "spine_03", polar(r, a, 0.06), hinge(a), tail=polar(r * 1.05, a, h * 0.6))
        sk.add("top%d" % i, "ch%d" % i, polar(r * 1.05, a, h * 0.62), hinge(a), tail=polar(r * 1.1, a, h))
    sk.add("hand", "root", (0.40, 0.05, 0.16), tail=(0.46, 0.16, 0.20))
    return sk


def bed():
    """The mat, and the shape under it."""
    k = [Ball((0, -0.01, 0), (0.44, 0.095, 0.44))]
    k += [(Ball((-0.04, 0.04, -0.02), (0.13, 0.085, 0.19), euler(0, 50)), 0.05), (Ball((0.17, 0.055, -0.20), (0.072, 0.080, 0.080)), 0.03)]
    for i in range(11):
        a = 360 / 11 * i + 6 * math.sin(i * 2.0)
        w = 18 * (1 if i % 2 else -1)
        k.append((rope([polar(0.25, a, 0.05), polar(0.40, a + w * 0.5, 0.035), polar(0.52 + 0.05 * math.sin(i * 1.7), a + w, 0.004)], [0.045, 0.030, 0.004], n=8, twist=0.8, off=i * 0.17, k=0.007), 0.02))
    return Union(k).disp(rough(0.018, 14), 0.014)


def chimney(i):
    a, r, h, m = CH[i]
    b, t = polar(r, a, 0.02), polar(r * 1.10, a, h)
    d = norm(t - b)
    k = [Cone(b, b + d * h * 0.35, m * 1.55, m * 1.30), (Cone(b + d * h * 0.35, t, m * 1.30, m * 0.92), 0.02)]
    k.append((Ring(t, d, m * 0.98, m * 0.27), 0.012))
    n = Union(k)
    for j in range(9):           # pleats
        T = 2 * math.pi * j / 9
        o = polar(1, math.degrees(T))
        n = n.cut(tube([b + o * m * 1.62 + [0, 0.02, 0], b + d * h * 0.5 + o * m * 1.22, t + o * m * 1.28], [0.014, 0.012, 0.010]), 0.018)
    n = n.cut(Cone(t - d * h * 0.55, t + d * 0.05, m * 0.45, m * 0.80), 0.012)
    return n.disp(lambda P: (fbm(P, 20, 3) - 0.5) * 0.014, 0.01)


def pipe(c):
    P = c.P
    n = fbm(P, 16, 4)
    top = np.zeros(len(P), F)
    inn = np.zeros(len(P), F)
    for a, r, h, m in CH:
        t = polar(r * 1.10, a, h)
        q = np.hypot(P[:, 0] - t[0], P[:, 2] - t[2])
        top = np.maximum(top, smooth(h - 0.09, h + 0.01, P[:, 1]) * (q < m * 1.7))
        inn = np.maximum(inn, (q < m * 0.92) * smooth(h * 0.35, h * 0.5, P[:, 1]) * smooth(0.1, -0.3, (c.N[:, 0] * (P[:, 0] - t[0]) + c.N[:, 2] * (P[:, 2] - t[2])) / np.maximum(q, 1e-3)))
    c.col = mix(np.tile(M.rgb("3a2d28"), (len(P), 1)).astype(F), M.rgb("9a8468"), np.clip(n + 0.3 * c.edge, 0, 1))
    c.col = mix(c.col, M.rgb("7c3f3a"), top * 0.65)
    c.col = mix(c.col, M.rgb("15100f"), np.clip(c.cavity + (1 - c.ao) * 0.6, 0, 1) * 0.9)
    d1, d2, idn = cells(P, 48)
    c.col = mix(c.col, M.rgb("9ff2df"), np.clip(inn * 0.9 + top * smooth(0.3, 0.12, d1) * 0.9, 0, 1))
    c.glow[:, 1] = np.clip(inn * 0.38 * smooth(1.05, 0.75, P[:, 1] / 0.36) + top * smooth(0.3, 0.12, d1) * 0.7, 0, 1)
    c.rough = np.clip(0.45 + 0.3 * n, 0, 1).astype(F)


def puffs():
    """What is about to go up."""
    k = []
    for i, (a, r, h, m) in enumerate(CH):
        for j in range(5):
            o = polar(m * 0.40, 72 * j + 20 * i)
            k.append(Ball(polar(r * 1.05, a, h * 0.60) + o, (m * 0.36, m * 0.36, m * 0.36)))
    return Union(k)


def shelves():
    k = []
    for i in range(9):
        a = 40 * i + 17
        r = 0.36 + 0.05 * math.sin(i * 2.9)
        s = 0.070 + 0.022 * math.sin(i * 1.7)
        k.append((Ball(polar(r, a, 0.055 + 0.018 * (i % 3)), (s, 0.011, s * 0.8), hinge(a) @ euler(8)), 0.006))
        k.append((Ball(polar(r + 0.02, a + 7, 0.090 + 0.018 * (i % 3)), (s * 0.65, 0.009, s * 0.55), hinge(a) @ euler(5)), 0.006))
    return Union(k)


def dim(c):
    N.sacs(c)
    c.glow *= F(0.55)


def parts():
    out = [
        Part("bed", bed(), bark(0.6), "spine_03", 0.0085, 3400, uv=0.8),
        Part("shelves", shelves(), M.growth("4a4438", "a5e8d6", 0.5, 0.30), "spine_03", 0.0060, 1700, uv=0.8),
        Part("hand", N.hand(V(0.455, 0.125, 0.20), hinge(62) @ euler(48, 0, 10), 1.0, 0.9, 0.17), N.skin, "hand", 0.0050, 700, uv=0.9),
        Part("puffs", puffs(), dim, ["top%d" % i for i in range(len(CH))], 0.0070, 900, uv=0.6, hide=False, soft=0.005),
    ]
    for i in range(len(CH)):
        out.append(Part("ch%d" % i, chimney(i), pipe, ["ch%d" % i, "top%d" % i], 0.0062, 1000, uv=0.95, soft=0.07, hide=False))
    return out


def breathe(p, f):
    for i in range(len(CH)):
        k = f(i)
        p.move("ch%d" % i, (0, 0.012 * k, 0))
        p.move("top%d" % i, (0, 0.030 * k, 0))


def idle(t, p):
    L = 5.0
    w = 2 * math.pi * t / L

    def f(i):
        u = ((t / L) + i * 0.2) % 1.0
        return smooth(0.0, 0.55, u) - 1.35 * smooth(0.62, 0.68, u) + 0.35 * smooth(0.70, 0.95, u)
    breathe(p, f)
    for i in range(len(CH)):
        p.turn("ch%d" % i, x=2.5 * math.sin(w + i * 1.8), z=2.5 * math.cos(w + i * 2.3), own=True)
        p.turn("top%d" % i, x=4 * math.sin(w + i * 1.8 - 0.7), own=True)
    p.move("spine_03", (0, 0.008 * math.sin(w), 0))
    p.turn("hand", x=2 * math.sin(3 * w), z=3 * math.sin(w))


def cast(t, p):
    k = keys({0: 0, 0.40: 1, 0.48: -1.4, 0.7: -0.4, 1.1: 0})(t)
    breathe(p, lambda i: 1.6 * k)
    for i in range(len(CH)):
        p.turn("ch%d" % i, x=-6 * k * (i > 0), own=True)


def hit(t, p):
    k = keys({0: 0, 0.06: 1, 0.2: -0.4, 0.5: 0})(t)
    breathe(p, lambda i: -1.3 * k)
    for i in range(len(CH)):
        p.turn("ch%d" % i, x=-9 * k * (i > 0), own=True)


def death(t, p):
    j = keys({0: 0, 0.12: 1.8, 0.2: -1.0, 1.6: -1.0})(t)
    breathe(p, lambda i: j)
    for i in range(len(CH)):
        o = 0.15 + 0.09 * i
        k = keys({0: 0, o: 0, o + 0.45: 1, o + 0.55: 0.93, o + 0.65: 1, 1.6: 1})(t)
        p.turn("ch%d" % i, x=(34 if i else 14) * k, z=(20 if i % 2 else -20) * k, own=True)
        p.turn("top%d" % i, x=(48 if i else 60) * k, own=True)
    p.move("spine_03", (0, -0.035 * keys({0: 0, 0.3: 0, 1.0: 1, 1.6: 1})(t), 0))
    p.turn("hand", x=24 * keys({0: 0, 0.5: 0, 0.8: 1, 1.6: 1})(t))


def clips(sk):
    return N.clips("SporeNest", sk, idle, 5.0, hit, death, 1.6, Cast=(1.1, cast))
