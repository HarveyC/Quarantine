"""The hive node: a wet knot that keeps the colony coming. One great mouth lying open to the ceiling,
two small ones that never quite shut, and round the rim the arms of the last shift, still climbing."""
import math

import numpy as np

import nests as N
import paint as M
from anim import keys
from build import Part, Skeleton
from infected import membrane
from nests import V, bark, beat, hinge, polar, rope, rough
from sdf import Ball, Cone, F, Half, Union, cells, curve, euler, fbm, norm, smooth, tube

NP = 7
PET = [360 / NP * i + 8 for i in range(NP)]
VENT = [(128, 0.80, 0.30, 0.13), (246, 0.86, 0.24, 0.11)]        # bearing, radius, height, throat
ARMS = [(20, 0.74, 0.36, 24, 0.9), (72, 0.92, 0.27, 40, 0.5), (170, 0.72, 0.40, 14, 1.0), (206, 1.00, 0.22, 52, 0.3), (300, 0.80, 0.36, 30, 0.7), (334, 1.02, 0.20, 58, 0.4)]


def skeleton():
    sk = Skeleton()
    sk.add("root", None, (0, 0, 0))
    sk.add("spine_03", "root", (0, 0.10, 0), tail=(0, 0.40, 0))
    sk.add("Head", "spine_03", (0, 0.34, 0), tail=(0, 0.6, 0))
    for i, a in enumerate(PET):
        sk.add("petal%d" % i, "spine_03", polar(0.40, a, 0.36), hinge(a), tail=polar(0.62, a, 0.78))
    for i, (a, r, y, t) in enumerate(VENT):
        sk.add("vent%d" % i, "spine_03", polar(r * 0.8, a, 0.10), hinge(a), tail=polar(r, a, y + 0.16))
    for i, (a, r, y, l, c) in enumerate(ARMS):
        sk.add("arm%d" % i, "root", polar(r - 0.1, a, y - 0.22), hinge(a) @ euler(l), tail=polar(r, a, y))
    return sk


def mound():
    k = [Ball((0, 0.02, 0), (0.86, 0.36, 0.86)), (Cone((0, 0.05, 0), (0, 0.38, 0), 0.70, 0.46), 0.10)]
    for i, (a, r, y, t) in enumerate(VENT):
        k.append((Cone(polar(r * 0.80, a, 0.02), polar(r, a, y), 0.30, t + 0.045), 0.09))
    for i in range(9):          # swellings with something in them
        a = 40 * i + 14
        k.append((Ball(polar(0.66 + 0.10 * math.sin(i * 2.4), a, 0.16), (0.16, 0.13, 0.16)), 0.07))
    n = Union(k).disp(rough(0.050, 7), 0.04)
    n = n.cut(Half((0, 0.44, 0), (0, -1, 0)), 0.05).cut(Ball((0, 0.46, 0), (0.40, 0.33, 0.40)), 0.05)
    for a, r, y, t in VENT:
        n = n.cut(Cone(polar(r * 0.92, a, y - 0.16), polar(r * 1.03, a, y + 0.08), t * 0.55, t), 0.03)
    return n


def roots():
    k = []
    for i in range(12):
        a = 30 * i + 9 * math.sin(i * 2.9)
        L = 1.18 + 0.16 * math.sin(i * 2.3)
        w = 15 * (1 if i % 2 else -1)
        k.append((rope([polar(0.42, a, 0.26), polar(0.72, a + w * 0.4, 0.17), polar(0.95, a + w, 0.060), polar(L, a + w * 0.4, 0.008)], [0.10, 0.085, 0.055, 0.008], n=14, twist=1.2, off=i * 0.2, k=0.012), 0.02))
    return Union(k).disp(rough(0.014, 14), 0.012)


def throat():
    """What it is all for."""
    k = [Ball((0, 0.17, 0), (0.33, 0.12, 0.33))]
    for i in range(11):
        a, r = 137.5 * i, 0.075 * math.sqrt(i)
        k.append((Ball(polar(r, a, 0.27 - r * 0.25), (0.062, 0.075, 0.062)), 0.012))
    for a, r, y, t in VENT:
        k.append(Ball(polar(r * 0.95, a, y - 0.12), (t * 0.8, 0.05, t * 0.8)))
    return Union(k)


def arms():
    out = []
    for i, (a, r, y, l, c) in enumerate(ARMS):
        out.append(N.hand(polar(r, a, y), hinge(a) @ euler(l, 40 * math.sin(i * 3.0)), 1.25, c, 0.26))
    return out


def parts():
    out = [
        Part("mound", mound(), bark(0.7), "spine_03", 0.014, 4200, uv=0.8),
        Part("roots", roots(), bark(0.5), "root", 0.010, 4200, uv=0.7),
        Part("throat", throat(), N.sacs, "Head", 0.010, 1800, uv=0.7, hide=False),
    ]
    for i, a in enumerate(PET):
        out.append(Part("petal%d" % i, N.petal(a, 0.40, 0.52 + 0.05 * math.sin(i * 2.6), 0.185, 0.35, lift=58).disp(lambda P: (fbm(P, 12, 3) - 0.5) * 0.02, 0.015), N.lip, "petal%d" % i, 0.0085, 750, uv=0.9, hide=False))
    for i, n in enumerate(arms()):
        out.append(Part("arm%d" % i, n, N.skin, "arm%d" % i, 0.0055, 620, uv=0.9))
    return out


def shut(p, f):
    for i in range(NP):
        p.turn("petal%d" % i, x=f(i), own=True)


def climb(p, t, w, a=1.0):
    for i in range(len(ARMS)):
        p.turn("arm%d" % i, x=a * 7 * math.sin(w + i * 2.0), z=a * 9 * math.sin(2 * w + i * 1.3), own=True)


def idle(t, p):
    L = 4.0
    w = 2 * math.pi * t / L
    b = 0.5 - 0.5 * math.cos(w)
    p.move("spine_03", (0, 0.022 * b, 0))
    p.move("Head", (0, 0.030 * beat(t, 1.0), 0))
    shut(p, lambda i: -9 + 11 * b + 3 * math.sin(w * 2 - i * 0.9))
    climb(p, t, w)


def cast(t, p):
    """Bringing something up."""
    k = keys({0: 0, 0.25: -0.7, 0.45: 1, 0.9: 0.8, 1.4: 0})(t)
    p.move("spine_03", (0, 0.07 * k, 0))
    p.move("Head", (0, 0.13 * max(k, 0), 0))
    shut(p, lambda i: -9 + 38 * k)
    climb(p, t, 2 * math.pi * t / 1.4, 1.8)


def hit(t, p):
    k = keys({0: 0, 0.07: 1, 0.22: 0.6, 0.5: 0})(t)
    p.move("spine_03", (0, -0.03 * k, 0))
    shut(p, lambda i: -9 - 24 * k)
    climb(p, t, 0, 1 + 2 * k)


def death(t, p):
    j = keys({0: 0, 0.08: 1, 0.2: -0.6, 0.35: 0.4, 0.6: 0, 2.2: 0})(t)
    d = lambda i: keys({0: 0, 0.35 + 0.08 * ((i * 3) % NP): 0, 0.85 + 0.08 * ((i * 3) % NP): 1, 1.0 + 0.08 * ((i * 3) % NP): 0.92, 1.12 + 0.08 * ((i * 3) % NP): 1, 2.2: 1})(t)
    s = keys({0: 0, 0.4: 0, 1.4: 1, 2.2: 1})(t)
    p.move("spine_03", (0, -0.17 * s + 0.03 * j, 0))
    p.move("Head", (0, -0.16 * s, 0))
    shut(p, lambda i: -9 - 20 * j + 66 * d(i))
    for i in range(len(ARMS)):
        p.turn("arm%d" % i, x=30 * j + 46 * d(i), own=True)


def clips(sk):
    return N.clips("HiveNode", sk, idle, 4.0, hit, death, 2.2, Cast=(1.4, cast))
