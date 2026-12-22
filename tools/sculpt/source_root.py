"""A root of the Source, thick as a drill pipe. It has come up through the floor, gone over, and
gone back down, and the part that did not go back down is looking for you."""
import math

import numpy as np

import nests as N
import paint as M
from anim import keys
from build import Part, Skeleton
from nests import V, bark, beat, polar, rope, rough
from sdf import Ball, Cone, F, Union, curve, euler, fbm, norm, smooth, tube

ARCH = [V(-0.62, -0.10, -0.16), V(-0.52, 0.34, -0.14), V(-0.16, 0.68, -0.04), V(0.26, 0.58, 0.04), V(0.52, 0.22, 0.10), V(0.60, -0.12, 0.12)]
WHIP = [V(-0.20, 0.56, -0.06), V(-0.20, 0.98, -0.18), V(-0.12, 1.36, -0.22), V(0.00, 1.66, -0.10), V(0.08, 1.80, 0.18), V(0.08, 1.68, 0.44), V(0.04, 1.42, 0.56)]
B = ["whip%d" % i for i in range(6)]


def skeleton():
    sk = Skeleton()
    sk.add("root", None, (0, 0, 0))
    sk.add("spine_03", "root", (0, 0.10, 0), tail=(0, 0.6, 0))
    for i, n in enumerate(B):
        sk.add(n, "spine_03" if i == 0 else B[i - 1], WHIP[i], tail=WHIP[i + 1])
    sk.add("Head", B[2], WHIP[3], tail=WHIP[4])
    sk.add("arch", "root", (-0.60, 0.0, -0.16), tail=(0.0, 0.62, 0))
    return sk


def arch():
    k = [rope(ARCH, [0.235, 0.220, 0.205, 0.185, 0.170, 0.160], n=24, strands=4, twist=2.1)]
    k.append((rope([V(-0.56, 0.05, 0.30), V(-0.30, 0.34, 0.24), V(0.06, 0.40, 0.20), V(0.30, 0.06, 0.38), V(0.42, -0.06, 0.50)], [0.10, 0.10, 0.09, 0.07, 0.04], n=16, twist=1.6), 0.03))
    for i in range(9):
        a = 40 * i + 12
        c = V(-0.60, 0, -0.16) if i % 2 else V(0.58, 0, 0.12)
        k.append((tube([c + polar(0.10, a, 0.10), c + polar(0.28, a + 12, 0.045), c + polar(0.44 + 0.06 * math.sin(i), a - 6, 0.004)], [0.075, 0.042, 0.005], n=7), 0.03))
    return Union(k).disp(rough(0.026, 10), 0.02)


def whip():
    return rope(WHIP, [0.170, 0.135, 0.105, 0.082, 0.062, 0.040, 0.008], n=28, twist=2.6, k=0.010).disp(rough(0.012, 16), 0.012)


def barbs():
    q = curve(WHIP, 36)
    k = []
    for j in range(8, 35, 2):
        t = norm(q[j + 1] - q[j - 1])
        o = norm(np.cross(V(1, 0, 0), t)) * (-1)
        o = norm(o + V(0.8, 0, 0) * (0 if j % 4 == 0 else (1 if j % 8 == 2 else -1)))
        r, L = 0.105 - 0.0024 * j, 0.12 + 0.05 * math.sin(j)
        k.append(tube([q[j] + o * r * 0.3, q[j] + o * (r + L * 0.5) + t * L * 0.2, q[j] + o * (r + L * 0.8) + t * L * 0.8], [0.026, 0.015, 0.002], n=5))
    e, d = q[-1], norm(q[-1] - q[-4])
    k.append(Union([Cone(e - d * 0.14, e + d * 0.06, 0.040, 0.034), (Cone(e + d * 0.05, e + d * 0.38, 0.035, 0.002, (1, 0.42), V(1, 0, 0)), 0.014)]))
    return Union(k)


def buds():
    k = []
    q = curve(ARCH, 16)
    for i in range(13):
        c = q[2 + i % 12]
        a = i * 2.4
        r = 0.032 + 0.024 * abs(math.sin(i * 1.9))
        k.append((Ball(c + V(0.05 * math.sin(a * 2), 0.17 * math.cos(a) * (1 if math.cos(a) > -0.2 else -0.3), 0.18 * math.sin(a)), (r, r * 1.15, r)), 0.008))
    return Union(k)


def parts():
    sl = [(-75, 0.52, 0.30, 30), (-120, 0.72, 0.26, 24), (-150, 0.50, 0.22, 34), (-60, 0.88, 0.20, 12), (78, 0.80, 0.24, 26), (110, 0.62, 0.20, 32), (45, 0.72, 0.18, 22), (140, 0.80, 0.14, 10), (-98, 0.96, 0.12, 6)]
    return [
        Part("arch", arch(), bark(0.7), "arch", 0.012, 4200, uv=0.9),
        Part("whip", whip(), bark(0.8), ["spine_03"] + B, 0.0085, 2600, uv=0.9, soft=0.12),
        Part("barbs", barbs(), M.bone("a5967c", "3a2f26"), B, 0.0070, 1300, uv=0.7, soft=0.06),
        Part("buds", buds(), N.sacs, "arch", 0.0080, 1100, uv=0.6),
        Part("slabs", N.slabs(sl), N.concrete, "root", 0.010, 1100, uv=0.7),
    ]


def curl(p, f, g=lambda j: 0.0):
    for j, n in enumerate(B):
        p.turn(n, x=f(j), z=g(j))


def idle(t, p):
    L = 5.0
    w = 2 * math.pi * t / L
    p.turn("arch", x=1.0 * math.sin(w))
    p.move("arch", (0, 0.012 * beat(t, 1.25), 0))
    p.move("spine_03", (0, 0.012 * beat(t, 1.25), 0))
    curl(p, lambda j: 5 * math.sin(w - j * 0.7) + 2.5 * math.sin(2 * w - j), lambda j: 6 * math.cos(w - j * 0.6))


def attack(t, p):
    """Back, and over the top, at 0.42 s."""
    U = keys({0: 0, 0.26: 1, 0.33: 1.05, 0.42: 0, 1.3: 0})
    D = keys({0: 0, 0.30: 0, 0.41: 1.0, 0.47: 1.07, 0.62: 0.97, 0.8: 0.85, 1.2: 0, 1.3: 0})
    p.turn("arch", x=-3 * U(t) + 5 * D(t))
    curl(p, lambda j: 5 * math.sin(-j * 0.7) + 2.5 * math.sin(-j) - (12, 14, 14, 12, 10, 8)[j] * U(max(0, t - 0.016 * j)) + (34, 34, 20, -6, -24, -26)[j] * D(max(0, t - 0.016 * j)), lambda j: 6 * math.cos(-j * 0.6))


def hit(t, p):
    k = keys({0: 0, 0.07: 1, 0.2: -0.4, 0.5: 0})(t)
    p.turn("arch", x=-3 * k)
    curl(p, lambda j: 5 * math.sin(-j * 0.7) + 2.5 * math.sin(-j) - 8 * k, lambda j: 6 * math.cos(-j * 0.6) + 5 * k)


def death(t, p):
    j0 = keys({0: 0, 0.08: 1, 0.2: -0.8, 0.36: 0.6, 0.6: 0, 2.0: 0})(t)
    d = keys({0: 0, 0.45: 0, 1.05: 1.0, 1.16: 0.93, 1.28: 1, 2.0: 1})(t)
    s = keys({0: 0, 0.7: 0, 1.5: 1, 2.0: 1})(t)
    r = 1 - keys({0: 0, 0.6: 1, 2.0: 1})(t)
    p.move("arch", (0, -0.14 * s, 0))
    p.move("spine_03", (0, -0.14 * s, 0))
    curl(p, lambda j: r * (5 * math.sin(-j * 0.7) + 2.5 * math.sin(-j)) + 12 * j0 * (-1) ** j + (38, 42, 22, -14, -44, -20)[j] * d, lambda j: r * 6 * math.cos(-j * 0.6) + (6, 8, 10, 10, 8, 6)[j] * d)


def clips(sk):
    return N.clips("SourceRoot", sk, idle, 5.0, hit, death, 2.0, Attack=(1.3, attack))
