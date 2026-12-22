"""An egg sac: the Brood Mother's clutch, held in a hand of roots. The big one is nearly ready, and
there is a face against the skin of it."""
import math

import numpy as np

import nests as N
import paint as M
from anim import keys
from build import Part, Skeleton
from infected import membrane
from nests import V, bark, beat, hinge, polar, rope, rough
from sdf import Ball, Box, Cone, F, Half, Union, cells, curve, euler, fbm, mix, norm, ridge, smooth, tube

EGGS = [((0.0, 0.215, -0.02), 0.190, 0, 0), ((0.215, 0.125, 0.105), 0.120, 14, -20), ((-0.215, 0.130, 0.080), 0.125, 10, 22), ((0.13, 0.115, -0.225), 0.112, -18, -12), ((-0.15, 0.110, -0.215), 0.108, -20, 14), ((0.02, 0.095, 0.245), 0.095, 24, 0)]
C, R = V(*EGGS[0][0]), EGGS[0][1]
NS = 4                      # the big one opens in four
FING = [28, 88, 150, 212, 270, 332]


def skeleton():
    sk = Skeleton()
    sk.add("root", None, (0, 0, 0))
    sk.add("spine_03", "root", (0, 0.06, 0), tail=(0, 0.2, 0))
    sk.add("Head", "spine_03", C - [0, 0.1, 0], tail=C + [0, 0.1, 0])
    for i in range(NS):
        a = 45 + 90 * i
        sk.add("leaf%d" % i, "spine_03", C + polar(R * 0.75, a, -R * 0.75), hinge(a), tail=C + polar(R * 0.4, a, R))
    for i, (c, r, x, z) in enumerate(EGGS[1:], 1):
        sk.add("egg%d" % i, "spine_03", (c[0], c[1] - r, c[2]), tail=c)
    for i, a in enumerate(FING):
        sk.add("fing%d" % i, "root", polar(0.33, a, 0.06), hinge(a), tail=polar(0.34, a, 0.30))
    return sk


def shell(i):
    """A quarter of the skin of the big one."""
    n = Ball(C, (R, R * 1.24, R)).disp(lambda P: smooth(0.88, 0.98, ridge(P, 9, 2, off=3)) * 0.008, 0.01)
    if i == 0:
        T = euler(-6)         # the face, pushing out
        f = C + V(0, 0.045, R * 0.90)
        k = [(Ball(f, (0.052, 0.068, 0.038), T), 0.03), (Cone(f + V(0, 0.020, 0.036), f + V(0, -0.006, 0.050), 0.007, 0.011), 0.012), (Ball(f + V(0, 0.032, 0.030), (0.040, 0.010, 0.014)), 0.012)]
        n = Union([n] + k)
        for x in (1, -1):
            n = n.cut(Ball(f + V(x * 0.020, 0.012, 0.044), (0.013, 0.009, 0.012)), 0.010)
        n = n.cut(Ball(f + V(0, -0.034, 0.040), (0.015, 0.012, 0.014)), 0.008)
    n = n.cut(Ball(C, (R - 0.014, R * 1.24 - 0.014, R - 0.014)))
    a = 45 + 90 * i - 45     # seams run between the leaves, 0 and 90 to either side
    # turned so that the face is whole: the first leaf spans -45..45
    lo, hi = math.radians(90 * i - 45), math.radians(90 * i + 45)
    n = n.cut(Half(C, (math.cos(lo) * -1, 0, math.sin(lo)))) if False else n
    d0, d1 = V(math.cos(lo), 0, -math.sin(lo)), V(-math.cos(hi), 0, math.sin(hi))
    return n.both(Half(C + d0 * 0.0006, -d0)).both(Half(C + d1 * 0.0006, -d1))


def infant():
    """What was looking out."""
    k = [Ball(C + V(0, 0.06, 0.03), (0.070, 0.080, 0.078)), (tube([C + V(0, 0.03, -0.02), C + V(0, -0.06, -0.05), C + V(0, -0.14, 0.0)], [0.045, 0.068, 0.050]), 0.03)]
    for x in (1, -1):
        k += [(tube([C + V(x * 0.05, -0.02, -0.02), C + V(x * 0.10, -0.08, 0.03), C + V(x * 0.03, -0.01, 0.10)], [0.024, 0.018, 0.012]), 0.012), (tube([C + V(x * 0.03, -0.13, 0.0), C + V(x * 0.09, -0.07, 0.09), C + V(x * 0.05, -0.17, 0.10)], [0.030, 0.022, 0.014]), 0.012)]
    return Union(k)


def eggs(i):
    c, r, x, z = EGGS[i]
    return Ball(c, (r, r * 1.22, r), euler(x, 0, z)).disp(lambda P: smooth(0.88, 0.98, ridge(P, 13, 2, off=3)) * 0.006 + (fbm(P, 12, 2) - 0.5) * 0.01, 0.01)


def nest():
    k = [Ball((0, 0.0, 0), (0.36, 0.085, 0.36))]
    for i in range(10):
        a = 36 * i + 8 * math.sin(i * 2.0)
        w = 20 * (1 if i % 2 else -1)
        k.append((rope([polar(0.16, a, 0.05), polar(0.30, a + w, 0.055), polar(0.41 + 0.05 * math.sin(i * 2.7), a + w * 0.4, 0.006)], [0.050, 0.038, 0.005], n=8, twist=0.8, off=i * 0.2, k=0.008), 0.02))
    return Union(k).disp(rough(0.014, 16), 0.012)


def finger(i):
    a = FING[i]
    h = 1 + 0.18 * math.sin(i * 2.4)
    return rope([polar(0.24, a, 0.02), polar(0.355, a, 0.08), polar(0.385, a + 4, 0.20 * h), polar(0.30, a + 8, 0.32 * h), polar(0.19, a + 10, 0.37 * h)], [0.040, 0.038, 0.029, 0.019, 0.003], n=12, twist=1.4, off=i * 0.3, k=0.007).disp(rough(0.007, 24), 0.006)


def skin(seed=0.0):
    f = membrane("37a792", "7d6a55", 0.60, seams=lambda P: smooth(0.10, 0.02, P[:, 1]) * 0.8)

    def g(c):
        f(c)
        dark = smooth(0.12, 0.05, np.linalg.norm((c.P - F(C + V(0, 0.045, R))) * F([1.2, 0.9, 1]), axis=1))
        c.glow[:, 1] *= (1 - 0.75 * dark)
        c.col = mix(c.col, M.rgb("8a6f5a"), dark * 0.65)
    return g


def parts():
    out = [Part("nest", nest(), bark(0.5), "root", 0.0075, 2400, uv=0.8), Part("infant", infant(), M.flesh("8a6f64", bruise="5b3f4a", wet=1.0), "Head", 0.007, 900, uv=0.6, hide=False)]
    for i in range(NS):
        out.append(Part("leaf%d" % i, shell(i), skin(), "leaf%d" % i, 0.0052, 850, uv=1.0, hide=False))
    for i in range(1, len(EGGS)):
        out.append(Part("egg%d" % i, eggs(i), skin(), "egg%d" % i, 0.0075, 480, uv=0.8))
    for i in range(len(FING)):
        out.append(Part("fing%d" % i, finger(i), bark(0.5), "fing%d" % i, 0.0062, 520, uv=0.8))
    return out


def clutch(p, w, a=1.0):
    for i in range(1, len(EGGS)):
        p.turn("egg%d" % i, x=a * 3.5 * math.sin(2 * w + i * 1.9), z=a * 3.5 * math.sin(w + i * 2.7))


def hold(p, f):
    for i in range(len(FING)):
        p.turn("fing%d" % i, x=f(i), own=True)


def idle(t, p):
    """Something turns over in there, once a breath."""
    L = 4.0
    w = 2 * math.pi * t / L
    kick = keys({0: 0, 1.9: 0, 2.0: 1, 2.12: -0.4, 2.3: 0.6, 2.5: 0, 4.0: 0})(t)
    p.move("spine_03", (0, 0.008 * beat(t, 1.0), 0))
    for i in range(NS):
        p.turn("leaf%d" % i, x=0.7 * math.sin(w) + (1.8 if i == 0 else 0.6) * kick, own=True)
    p.turn("Head", y=9 * math.sin(w), x=5 * kick)
    clutch(p, w)
    hold(p, lambda i: 3 * math.sin(w - i))


def hit(t, p):
    k = keys({0: 0, 0.06: 1, 0.16: -0.6, 0.28: 0.3, 0.5: 0})(t)
    p.turn("spine_03", x=-5 * k)
    clutch(p, 1.0, 1 + 4 * abs(k))
    hold(p, lambda i: -8 * abs(k))


def death(t, p):
    """It opens. It was not ready."""
    j = keys({0: 0, 0.07: 1, 0.18: -0.6, 0.3: 0.4, 0.5: 0, 1.8: 0})(t)
    p.turn("spine_03", x=-4 * j)
    for i in range(NS):
        o = 0.18 + 0.06 * i
        p.turn("leaf%d" % i, x=(92 + 8 * math.sin(i * 2.0)) * keys({0: 0, o: 0, o + 0.45: 1, o + 0.56: 0.92, o + 0.70: 1, 1.8: 1})(t), own=True)
    s = keys({0: 0, 0.45: 0, 0.85: 1, 1.8: 1})(t)
    p.move("Head", (0, -0.055 * s, 0.07 * s))
    p.turn("Head", x=62 * s, z=14 * s)
    for i in range(1, len(EGGS)):
        k = keys({0: 0, 0.3 + 0.07 * i: 0, 0.8 + 0.07 * i: 1, 1.8: 1})(t)
        c = EGGS[i][0]
        p.move("egg%d" % i, (0, -0.075 * k, 0))
        p.turn("egg%d" % i, x=16 * k * np.sign(c[2]), z=-16 * k * np.sign(c[0]))
    hold(p, lambda i: 26 * keys({0: 0, 0.3 + 0.06 * i: 0, 0.9 + 0.06 * i: 1, 1.8: 1})(t))


def clips(sk):
    return N.clips("EggSac", sk, idle, 4.0, hit, death, 1.8)
