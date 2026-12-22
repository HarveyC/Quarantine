"""The Source: the knot everything else is tied to. A braid of root as thick as a cab comes up out of
the floor of the shaft and opens into a cage of ribs, and what hangs in the cage is lit from inside.
There are people curled against the light, arms linked, and they are not dead. The drill string that
broke through to it is still in it; it has grown round the steel. Lantern Company's helmets are in the
braid, from every time they have been here before."""
import math

import numpy as np

import paint as M
from anim import Clip, keys
from build import Part, Skeleton
from infected import membrane
from sdf import Ball, Box, Cone, F, Half, Plate, Ring, Rod, Union, cells, curve, euler, fbm, frame, mix, noise, norm, ridge, smooth, tube

_tube, _Ball = tube, Ball
NR, NL, NF = 7, 5, 13                    # ribs, lashes, roots on the floor
V = lambda *a: np.array(a, float)
CORE = V(0, 3.380, 0)
CR = 0.740


def polar(r, a, y=0.0):
    a = math.radians(a)
    return V(r * math.sin(a), y, r * math.cos(a))


RIB = [360 / NR * (i + 0.5) + 7 * math.sin(i * 4.3) for i in range(NR)]      # a gap faces front
RH = [1 + 0.07 * math.sin(i * 2.9 + 1) for i in range(NR)]
LASH = [38, 104, 180, 256, 322]


def rib_pts(i):
    a, h = RIB[i], RH[i]
    s = 9 * math.sin(i * 3.1)
    return [polar(0.42, a - s, 1.95), polar(0.98, a, 2.52), polar(1.34, a + s * 0.4, 3.18 * h), polar(1.26, a + s, 3.98 * h), polar(0.70, a + s * 1.5, 4.72 * h), polar(0.26, a + s * 2.2, 5.12 * h), polar(0.40, a + s * 2.4, 5.52 * h)]


def lash_pts(i):
    a = LASH[i]
    w = 13 * (1 if i % 2 else -1)
    h = 1 + 0.10 * math.sin(i * 2.2)
    return [polar(0.75, a, 0.30), polar(1.42, a + w * 0.3, 0.62), polar(1.86, a + w, 1.32 * h), polar(1.84, a + w * 0.6, 2.16 * h), polar(1.72, a - w * 0.2, 2.92 * h), polar(2.02, a - w * 0.7, 3.52 * h), polar(2.52, a - w * 0.5, 3.48 * h), polar(2.76, a - w * 0.1, 3.02 * h)]


def floor_pts(i):
    a = 360 / NF * i + 9 * math.sin(i * 2.7)
    L = 3.3 + 1.0 * math.sin(i * 1.9 + 0.6)
    w = 16 * (1 if i % 2 else -1)
    return [polar(0.55, a, 0.55), polar(1.05, a + w * 0.2, 0.20), polar(1.75, a + w * 0.7, 0.075), polar(L * 0.75, a + w * 0.3, 0.050), polar(L * 0.90, a - w * 0.4, 0.034), polar(L, a - w * 0.7, 0.012)]


LB = ["a", "b", "c", "d", "e", "f", "g"]


def hinge(a):
    return euler(0, a)          # +X turn tips it outward


def skeleton():
    sk = Skeleton()
    sk.add("root", None, (0, 0, 0))
    sk.add("pelvis", "root", (0, 0.35, 0), tail=(0, 1.2, 0))
    sk.add("spine_01", "pelvis", (0, 1.15, 0), tail=(0, 1.95, 0))
    sk.add("spine_03", "spine_01", (0, 1.95, 0), tail=(0, 2.6, 0))
    sk.add("Head", "spine_03", CORE - [0, 0.45, 0], tail=CORE + [0, 0.3, 0])
    sk.add("drill", "spine_03", (-0.10, 1.90, 0.12), tail=(1.02, 5.95, -1.16))
    sk.add("muzzle", "Head", CORE + [0, 0, 0.7])
    for i in range(NR):
        p, X = rib_pts(i), hinge(RIB[i])
        sk.add("rib%da" % i, "spine_03", p[0], X, tail=p[2])
        sk.add("rib%db" % i, "rib%da" % i, p[2], X, tail=p[4])
        sk.add("rib%dc" % i, "rib%db" % i, p[4], X, tail=p[6])
    for i in range(NL):
        p, X = lash_pts(i), hinge(LASH[i])
        for j, n in enumerate(LB):
            sk.add("lash%d%s" % (i, n), "pelvis" if j == 0 else "lash%d%s" % (i, LB[j - 1]), p[j], X, tail=p[j + 1])
    return sk


# --- what it is made of ------------------------------------------------------------------------------

def bark(lit=0.4, pale=0.0):
    """Root that has stopped being wood: ridged along its length, wet in the splits, lit in the deepest."""
    def f(c):
        P = c.P
        n = fbm(P, 5, 4)
        fine = fbm(P, 26, 4, off=3)
        c.col = mix(np.tile(M.rgb("1f1916"), (len(P), 1)).astype(F), M.rgb("6b5a48"), np.clip(0.15 + 0.55 * n + 0.45 * (fine - 0.5) + pale, 0, 1))
        c.col = mix(c.col, M.rgb("a4907a"), smooth(0.25, 0.85, c.edge * (0.5 + n)) * 0.6)
        c.col = mix(c.col, M.rgb("5a2a26"), smooth(0.54, 0.70, fbm(P, 3.2, 4, off=14)) * 0.38)
        c.col = mix(c.col, M.rgb("16100f"), np.clip(c.cavity * 0.9 + (1 - c.ao) * 0.55, 0, 1))
        grain = ridge(P, 34, 2, (1, 0.22, 1), off=12)       # splits, running up and down
        c.col = mix(c.col, M.rgb("120d0b"), smooth(0.80, 0.95, grain) * 0.55)
        vein = smooth(0.965, 0.990, ridge(P, 4.2, 3, off=8)) * smooth(0.42, 0.60, fbm(P, 2.4, 3, off=21))
        near = smooth(0.2, 2.6, P[:, 1]) * smooth(2.0, 0.9, np.hypot(P[:, 0], P[:, 2])) * 0.7 + 0.3
        c.col = mix(c.col, M.rgb("2f8f7e"), vein * 0.8)
        c.glow[:, 1] = np.clip(vein * lit * near * 0.8, 0, 1)
        moss = smooth(0.58, 0.70, fbm(P, 7, 4, off=31)) * smooth(0.0, 0.6, c.N[:, 1])
        c.col = mix(c.col, M.rgb("33534b"), moss * 0.7)
        c.rough = np.clip(0.50 + 0.30 * (fine - 0.3) + 0.2 * moss - 0.2 * c.cavity, 0.2, 1).astype(F)
    return f


def rough(amt, fr=6.0):
    """Long folds and knuckles."""
    return lambda P: (ridge(P, fr, 3, off=5) - 0.75) * amt + (fbm(P, fr * 2.5, 3) - 0.5) * amt * 0.6


def rope(pts, r, n=22, strands=3, twist=2.2, fill=0.62, off=0.0, k=0.022):
    """A root made of roots: `strands` of them wound round the line through `pts`, `twist` turns in all."""
    q = curve(pts, n)
    rr = np.interp(np.linspace(0, len(r) - 1, n + 1), range(len(r)), r)
    u = V(0.31, 0.12, 0.94)
    fr = []
    for i in range(n + 1):
        t = norm(q[min(i + 1, n)] - q[max(i - 1, 0)])
        u = norm(u - t * float(u @ t))
        fr.append((u, np.cross(t, u)))
    out = [tube(q, list(rr * fill))]
    for s in range(strands):
        ln, rs = [], []
        for i in range(n + 1):
            a = 2 * math.pi * (s / strands + twist * i / n + off) + 0.35 * math.sin(i * 1.3 + s * 2.1)
            e = 0.50 + 0.10 * math.sin(i * 0.9 + s * 1.7 + off * 9)
            ln.append(q[i] + (fr[i][0] * math.cos(a) + fr[i][1] * math.sin(a)) * rr[i] * e)
            rs.append(rr[i] * (0.50 + 0.12 * math.sin(i * 1.7 + s * 2.6)))
        out.append((tube(ln, rs), k))
    return Union(out)


def braid():
    """Eleven roots going up through one another."""
    k = [Cone((0, 0.0, 0), (0, 1.15, 0), 0.86, 0.46), (Cone((0, 1.10, 0), (0, 2.15, 0), 0.46, 0.50), 0.2)]
    for i in range(11):
        a = 360 / 11 * i + 8 * math.sin(i * 3.7)
        t = 95 if i % 3 else -70
        r = 0.205 - 0.05 * (i % 2)
        k.append((rope([polar(1.28, a, 0.02), polar(0.98, a + t * 0.10, 0.36), polar(0.66, a + t * 0.36, 0.92), polar(0.52, a + t * 0.66, 1.48), polar(0.56, a + t * 0.92, 1.95), polar(0.78, a + t * 1.1, 2.30)], [r * 1.05, r * 1.1, r, r * 0.86, r * 0.80, r * 0.45], n=16, twist=1.6, off=i * 0.17), 0.030))
    return Union(k).disp(rough(0.060), 0.05)


def cup():
    """Where the braid opens: a torn calyx, thin enough for the light to come through."""
    n = Ball((0, 2.72, 0), (1.10, 0.92, 1.10)).cut(Ball((0, 2.78, 0), (1.045, 0.900, 1.045)))
    n = n.cut(Half((0, 2.98, 0), (0, -1, 0)))
    for i in range(NR):
        a = (RIB[i] + RIB[(i + 1) % NR] + (360 if i == NR - 1 else 0)) / 2
        n = n.cut(Ball(polar(1.12, a, 3.02), (0.30, 0.44 + 0.10 * math.sin(i * 2.2), 0.30)), 0.03)
    return n.cut(Ball((0, 1.70, 0), (0.45, 0.35, 0.45))).disp(lambda P: (fbm(P, 7, 3) - 0.5) * 0.05, 0.03)


def rib(i):
    p = rib_pts(i)
    k = [rope(p, [0.250, 0.215, 0.185, 0.155, 0.122, 0.078, 0.014], n=24, strands=4, twist=1.7, off=i * 0.21)]
    q = curve(p, 22)
    a = RIB[i]
    for j in range(4, 19, 2):       # knuckles down the back, hooks on the inside
        o = norm(q[j] * [1, 0, 1])
        k.append((Ball(q[j] + o * 0.06, (0.105, 0.075, 0.105), hinge(a)), 0.05))
    for j in (6, 9, 12, 15):
        o = norm(q[j] * [1, 0, 1])
        d = norm(-o + V(0, 0.55, 0))
        k.append((tube([q[j] - o * 0.05, q[j] - o * 0.20 + [0, 0.02, 0], q[j] - o * 0.27 + [0, 0.13, 0]], [0.055, 0.032, 0.004], n=6), 0.03))
    s = polar(0.13, a + 90)
    k.append((tube([p[0] + s, p[1] + s * 1.1, p[2] + s * 0.6, p[3] - s * 0.7, p[4] - s * 0.5], [0.085, 0.075, 0.060, 0.048, 0.018], n=16), 0.022))   # a second strand, wound round it
    return Union(k).disp(rough(0.034, 8), 0.03)


def lash(i):
    p = lash_pts(i)
    return rope(p, [0.250, 0.205, 0.165, 0.135, 0.110, 0.086, 0.060, 0.012], n=34, twist=3.4, off=i * 0.27, k=0.014).disp(lambda P: (ridge(P, 9, 2, (1, 0.35, 1), off=5) - 0.75) * 0.028 + (fbm(P, 24, 2) - 0.5) * 0.012, 0.03)


def barbs(i):
    """Bone-white hooks down the outside of the last half."""
    q = curve(lash_pts(i), 40)
    k = []
    for j in range(14, 39, 2):
        t = norm(q[j + 1] - q[j - 1])
        o = norm(np.cross(t, polar(1, LASH[i] + 90)))
        o = o if (j // 2) % 2 else norm(o + 0.7 * polar(1, LASH[i] + (90 if j % 4 else -90)))
        r = 0.115 - 0.0018 * j
        L = 0.17 + 0.10 * math.sin(j)
        k.append(tube([q[j] + o * r * 0.3, q[j] + o * (r + L * 0.45) + t * L * 0.2, q[j] + o * (r + L * 0.75) + t * L * 0.85], [0.036, 0.021, 0.002], n=5))
    e, d = q[-1], norm(q[-1] - q[-4])
    k.append(Union([Cone(e - d * 0.22, e + d * 0.10, 0.060, 0.050), (Cone(e + d * 0.08, e + d * 0.62, 0.052, 0.003, (1, 0.42), polar(1, LASH[i])), 0.02)]))
    return Union(k)


def floor():
    k = [(rope(floor_pts(i), [0.240, 0.205, 0.145, 0.095, 0.056, 0.012], n=20, twist=1.8, off=i * 0.13), 0.04) for i in range(NF)]
    for i in range(NF):          # and each one forks
        p = curve(floor_pts(i), 12)
        a = 360 / NF * i
        w = -26 if i % 2 else 24
        r = float(np.hypot(p[6][0], p[6][2]))
        b = math.degrees(math.atan2(p[6][0], p[6][2]))
        k.append((tube([p[6], polar(r + 0.35, b + w * 0.45, 0.045), polar(r + 0.85, b + w * 0.75, 0.034), polar(r + 1.25, b + w * 1.25, 0.010)], [0.085, 0.060, 0.036, 0.006], n=9), 0.04))
    return Union(k).disp(rough(0.034, 7), 0.03)


def surf(u, v, h, T):
    """A point `h` above the core, `u` across and `v` up from the middle of one side of it."""
    u, v, h = u * 1.34, v * 1.34, h * 1.34
    a, b = u / CR, v / CR
    d = V(math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b))
    return CORE + T @ (d * (CR + h))


FIG = [euler(0, -6) @ euler(0, 0, 14), euler(0, 118) @ euler(0, 0, -24), euler(0, 238) @ euler(0, 0, 10)]


def figure(j):
    """Someone, curled on their side with their knees drawn up, holding on to the next."""
    T = FIG[j]
    G = 1.34
    tube = lambda p, r, **o: _tube(p, [x * G for x in r], **o)
    Ball = lambda c, r, *o: _Ball(c, np.array(r) * G, *o)
    s = lambda *a: surf(*a, T)
    k = [tube([s(0.10, -0.36, 0.055), s(-0.02, -0.18, 0.085), s(-0.06, 0.02, 0.095), s(-0.01, 0.20, 0.075), s(0.07, 0.33, 0.060)], [0.115, 0.095, 0.112, 0.098, 0.050], n=12)]
    k += [(Ball(s(0.135, 0.435, 0.050), (0.088, 0.108, 0.098), T @ euler(0, 0, -30)), 0.022), (Ball(s(0.195, 0.395, 0.055), (0.050, 0.050, 0.052)), 0.03)]
    for o, h in ((0.0, 0.10), (-0.075, 0.02)):
        k += [(tube([s(0.12, -0.38 + o * 0.4, h), s(0.42, -0.13 + o, h + 0.01)], [0.086, 0.062]), 0.03), (tube([s(0.42, -0.13 + o, h + 0.01), s(0.36, -0.36 + o, h), s(0.27, -0.55 + o, h - 0.01)], [0.060, 0.054, 0.034]), 0.012), (tube([s(0.27, -0.55 + o, h - 0.01), s(0.36, -0.64 + o, h - 0.02)], [0.036, 0.022], flat=(1, 0.7)), 0.015)]
    k += [(tube([s(0.02, 0.21, 0.13), s(0.24, 0.06, 0.13), s(0.52, 0.14, 0.09), s(0.70, 0.17, 0.05)], [0.052, 0.042, 0.034, 0.024]), 0.02), (tube([s(-0.06, 0.20, 0.05), s(-0.30, 0.30, 0.05), s(-0.50, 0.18, 0.05)], [0.050, 0.040, 0.026]), 0.02)]
    for a in (-0.03, 0.0, 0.03):
        k.append((tube([s(0.70, 0.17 + a, 0.05), s(0.79, 0.17 + a * 1.9, 0.03)], [0.014, 0.008]), 0.01))
    for v in np.linspace(-0.26, 0.24, 9):     # the spine shows
        k.append((Ball(s(-0.075 - 0.05 * math.cos(v * 5), v, 0.135 - 0.25 * abs(v) ** 1.6), 0.024), 0.022))
    for v in (-0.10, -0.04, 0.02, 0.08, 0.14):   # and the ribs
        k.append((tube([s(-0.10, v, 0.155), s(-0.01, v - 0.015, 0.178), s(0.05, v - 0.05, 0.150)], [0.012, 0.015, 0.008], n=5), 0.012))
    return Union(k)


def figures():
    return Union([(figure(j), 0.008) for j in range(3)]).disp(lambda P: (fbm(P, 28, 3) - 0.5) * 0.012, 0.01)


def figure_paint(c):
    """Dark against it, and lit along every edge that touches it."""
    M.flesh("6d6a5a", bruise="33403c", wet=0.6)(c)
    d = np.linalg.norm(c.P - F(CORE), axis=1) - CR
    k = smooth(0.10, 0.01, d)
    c.col = mix(c.col, M.rgb("0f1a18"), 0.35)
    c.col = mix(c.col, M.rgb("8df0da"), k * 0.8)
    v = smooth(0.94, 0.985, ridge(c.P, 13, 2, off=9)) * smooth(0.45, 0.6, fbm(c.P, 7, 2, off=5))
    c.glow[:, 1] = np.clip(k * 0.55 + v * 0.45, 0, 1)


def core():
    k = [Ball(CORE, (CR, CR * 1.06, CR))]
    k += [(Ball(CORE + norm(V(math.sin(i * 2.4), math.cos(i * 1.7), math.cos(i * 2.4))) * CR * 0.72, 0.27), 0.16) for i in range(9)]
    k += [(Cone(CORE - [0, 0.45, 0], CORE - [0, 1.10, 0], 0.36, 0.20), 0.25)]
    return Union(k).disp(lambda P: smooth(0.86, 0.98, ridge(P, 4.0, 2, off=2)) * 0.022 + (0.5 - cells(P, 13)[0]) * 0.028, 0.04)


def core_paint(c):
    P = c.P
    d1, d2, idn = cells(P, 13)
    web = np.maximum(smooth(0.88, 0.97, ridge(P, 4.0, 2, off=2)), smooth(0.90, 0.98, ridge(P, 11, 2, off=6)) * 0.7)
    seam = smooth(0.12, 0.02, d2 - d1)
    h = np.clip(0.35 + 0.65 * smooth(0.55, 0.10, d1) + (idn - 0.5) * 0.35, 0, 1) * (1 - web * 0.85) * (1 - seam * 0.5)
    c.col = mix(np.tile(M.rgb("0f3a34"), (len(P), 1)).astype(F), M.rgb("b6ffec"), h)
    c.col = mix(c.col, M.rgb("3a1712"), web * 0.7)
    c.glow[:, 1] = np.clip(0.05 + 0.62 * h ** 1.5, 0, 1)
    c.rough[:] = 0.18


def strands(end):
    """What it hangs by: from the light (0) and from the ribs (1), each reaching past the middle, so
    that they part when the cage is thrown open."""
    k = []
    for i in range(NR):
        q = curve(rib_pts(i), 22)
        for j, dy in ((9, 0.10), (13, 0.42), (6, -0.40)):
            e = q[j]
            d = norm(e - CORE + [0, dy, 0])
            m = (CORE + d * CR + e) / 2 - [0, 0.07 + 0.03 * (j % 3), 0]
            p = curve([CORE + d * (CR - 0.03), m, e], 10)
            k.append(tube(p[:7], [0.050, 0.024, 0.017, 0.013, 0.004], n=8) if end == 0 else tube(p[4:], [0.004, 0.013, 0.017, 0.024, 0.044], n=8))
    return Union(k)


def drill():
    """Nine kilometres of this went down. This is the end of it."""
    a, b = V(1.02, 5.95, -1.16), V(-0.10, 1.72, 0.12)
    d = norm(b - a)
    k = [Rod(a, b, 0.125, 0.006)]
    for t in (0.55, 1.95, 3.35):
        k.append(Rod(a + d * t, a + d * (t + 0.34), 0.172, 0.014, sides=0))
        k.append(Ring(a + d * (t + 0.17), d, 0.170, 0.012))
    n = Union(k)
    X = frame(d)
    n = n.cut(Rod(a - d * 0.1, a + d * 0.9, 0.088, 0.003))
    for i in range(6):           # sheared off, not cut
        t = i * 60 + 11 * i
        n = n.cut(Cone(a + X @ euler(0, t) @ V(0.13, 0, 0) - d * 0.05, a + X @ euler(0, t) @ V(0.11, 0, 0) + d * (0.12 + 0.13 * math.sin(i * 2.1) ** 2), 0.062, 0.012))
    # a stub of hose, and the cable that went with it
    k = [(n, 0.0), tube([a + d * 0.42 + [0.15, 0, 0], a + d * 0.2 + [0.33, 0.06, 0], a + d * 0.9 + [0.48, -0.10, 0], a + d * 1.5 + [0.40, 0.0, 0.05]], 0.026, n=14)]
    return Union(k)


def rusted(c):
    """Mill paint, forty years under water."""
    M.painted("6a5a2c", 1.5, primer="4a2614", steel="5c4030", rough=0.7, dust=0.4, streaks=1.0)(c)
    n = fbm(c.P, 9, 4, off=4)
    k = smooth(0.40, 0.56, n)
    c.col = mix(c.col, M.rgb("43200f") * (0.6 + 0.9 * fbm(c.P, 40, 3))[:, None], k * 0.9)
    c.rough = mix(c.rough, 0.95, k)


HELM = [(24, 0.98, 0.72, 22), (92, 1.38, 0.60, -35), (150, 0.70, 0.86, 12), (206, 1.22, 0.62, 48), (268, 0.86, 0.80, -18), (318, 1.56, 0.62, 28), (350, 0.46, 1.06, -40)]


def helm(i):
    a, y, r, roll = HELM[i]
    return polar(r + 0.04, a, y), euler(0, a) @ euler(18, 0, roll)


def helmets(visor=False):
    k = []
    for i in range(len(HELM)):
        c, T = helm(i)
        w = lambda *p: c + T @ V(*p)
        if visor:
            k.append(Ball(w(0, -0.020, 0.052), (0.104, 0.062, 0.100), T))
            continue
        n = Union([Ball(c, (0.135, 0.148, 0.158), T), (Ring(w(0, -0.035, 0), T @ V(0, 1, 0), 0.140, 0.014, 1.6, (0.95, 1.08)), 0.012), (Box(w(0, 0.105, -0.02), (0.040, 0.060, 0.200), 0.012, T), 0.012)])
        n = n.cut(Box(w(0, -0.022, 0.150), (0.200, 0.092, 0.16), 0.03, T), 0.008)
        k += [n, Rod(w(0.135, -0.03, 0.0), w(0.165, -0.03, 0.0), 0.045, 0.008), Rod(w(-0.135, -0.03, 0.0), w(-0.165, -0.03, 0.0), 0.045, 0.008), Union([Rod(w(0, -0.115, 0.130), w(0, -0.130, 0.185), 0.048, 0.010), (Ball(w(0, -0.105, 0.085), (0.080, 0.062, 0.070), T), 0.02)])]
    return Union(k)


def creepers():
    """It has them by the chin straps."""
    k = []
    for i in range(len(HELM)):
        c, T = helm(i)
        w = lambda *p: c + T @ V(*p)
        k.append(tube([w(-0.24, -0.16, -0.05), w(-0.15, 0.02, 0.10), w(-0.03, 0.125, 0.115), w(0.10, 0.125, 0.02), w(0.20, 0.02, -0.12)], [0.050, 0.030, 0.022, 0.026, 0.045], n=11))
        k.append(tube([w(0.20, -0.22, 0.02), w(0.10, -0.125, 0.165), w(-0.05, -0.150, 0.170), w(-0.20, -0.20, 0.02)], [0.045, 0.024, 0.022, 0.045], n=9))
    return Union(k).disp(rough(0.012, 16), 0.01)


def lanterns(glass=False):
    """Two of them still lit."""
    k = []
    for a, y, r in ((58, 1.62, 0.92), (232, 1.80, 0.95)):
        c = polar(r, a, y)
        if glass:
            k.append(Rod(c + [0, -0.075, 0], c + [0, 0.075, 0], 0.052, 0.010))
            continue
        k += [Rod(c + [0, 0.075, 0], c + [0, 0.115, 0], 0.068, 0.008, 0.045), Rod(c - [0, 0.115, 0], c - [0, 0.075, 0], 0.068, 0.008), tube([c + V(0.05, 0.11, 0), c + [0, 0.185, 0], c + V(-0.05, 0.11, 0)], 0.008, n=6)]
        for j in range(4):
            o = polar(0.061, 90 * j + 45)
            k.append(Rod(c + o - [0, 0.08, 0], c + o + [0, 0.08, 0], 0.007, 0.001))
        k.append(tube([c + [0, 0.18, 0], c * [0.86, 1, 0.86] + [0, 0.40, 0], polar(0.45, a, y + 0.55)], [0.014, 0.018, 0.03], n=7))
    return Union(k)


def buds():
    """Sacs, in clutches, in the crooks of the roots."""
    k = []
    for i in range(NF):
        p = curve(floor_pts(i), 12)
        for j in range(5 if i % 2 else 3):
            q = p[2 + (i + j) % 5]
            a = i * 1.9 + j * 2.2
            r = 0.055 + 0.050 * abs(math.sin(i * 3.3 + j * 1.7))
            k.append((Ball(q + V(0.17 * math.cos(a), 0.02 + r * 0.6, 0.17 * math.sin(a)), (r, r * 1.2, r)), 0.015))
    for i in range(NR):
        q = curve(rib_pts(i), 22)
        for j in (3, 7, 10):
            o = polar(1, RIB[i] + (70 if (i + j) % 2 else -70))
            r = 0.045 + 0.030 * abs(math.sin(i * 1.3 + j))
            k.append((Ball(q[j] + o * 0.16, (r, r * 1.2, r)), 0.01))
    return Union(k)


def sacs(c):
    M.sac()(c)
    c.glow *= F(0.55)


def parts():
    ribs = ["rib%d%s" % (i, n) for i in range(NR) for n in "abc"]
    dark = M.painted("2d3432", 1.1, primer="4c3320", steel="77736b", dust=0.6)
    out = [
        Part("floor", floor(), bark(0.55), "root", 0.022, 9500, uv=0.55),
        Part("braid", braid(), bark(0.6), ["pelvis", "spine_01", "spine_03"], 0.020, 9000, uv=0.75, soft=0.25),
        Part("cup", cup(), membrane("2a8f7c", "5d4638", 0.42), "spine_03", 0.018, 2600, uv=0.7, hide=False),
        Part("core", core(), core_paint, "Head", 0.020, 3200, uv=0.9, hide=False),
        Part("figures", figures(), figure_paint, "Head", 0.0095, 9000, uv=1.15),
        Part("strands0", strands(0), membrane("49b39d", "6a4a3c", 0.40), "Head", 0.011, 1100, uv=0.5, hide=False),
        Part("strands1", strands(1), membrane("49b39d", "6a4a3c", 0.40), ribs, 0.011, 1100, uv=0.5, soft=0.12, hide=False),
        Part("drill", drill(), rusted, "drill", 0.012, 2400, uv=0.6, hide=False),
        Part("helmets", helmets(), dark, ["pelvis", "spine_01", "spine_03"], 0.009, 3600, uv=0.7, soft=0.25),
        Part("visors", helmets(True), M.glowing("1c5a50", 1, 0.22), ["pelvis", "spine_01", "spine_03"], 0.010, 700, uv=0.5, soft=0.25),
        Part("creepers", creepers(), bark(0.3), ["pelvis", "spine_01", "spine_03"], 0.012, 2000, uv=0.5, soft=0.25),
        Part("lanterns", lanterns(), dark, "spine_01", 0.008, 900, uv=0.6),
        Part("lantern_glass", lanterns(True), M.glowing("8ff5dc", 1, 0.9), "spine_01", 0.010, 160, uv=0.5, hide=False),
        Part("buds", buds(), sacs, ["root"] + ["rib%da" % i for i in range(NR)] + ["rib%db" % i for i in range(NR)], 0.011, 4200, uv=0.6),
    ]
    for i in range(NR):
        out.append(Part("rib%d" % i, rib(i), bark(0.8), ["rib%d%s" % (i, n) for n in "abc"], 0.014, 2300, uv=0.7, soft=0.22))
    for i in range(NL):
        b = ["lash%d%s" % (i, n) for n in LB]
        out += [Part("lash%d" % i, lash(i), bark(0.7), b, 0.013, 2300, uv=0.65, soft=0.18), Part("barbs%d" % i, barbs(i), M.bone("a5967c", "3a2f26"), b, 0.009, 1100, uv=0.6, soft=0.10)]
    return out


# --- movement -------------------------------------------------------------------------------------------

def ribs(p, a, b=None, c=None):
    """Opens the cage: positive falls outward."""
    for i in range(NR):
        x = a(i)
        p.turn("rib%da" % i, x=x, own=True)
        p.turn("rib%db" % i, x=b(i) if b else x * 0.6, own=True)
        p.turn("rib%dc" % i, x=c(i) if c else x * 0.5, own=True)


def lashes(p, f, g=lambda i, j: 0.0):
    """f(i, j) curls joint j outward and down, g sways it sideways."""
    for i in range(NL):
        for j, n in enumerate(LB):
            p.turn("lash%d%s" % (i, n), x=f(i, j), z=g(i, j), own=True)


def sway(w, a=1.0):
    return (lambda i, j: a * (3.5 + 1.4 * j) * math.sin(w + i * 1.26 * 2 - j * 0.75), lambda i, j: a * (3.0 + 1.3 * j) * math.sin(w + i * 2.1 - j * 0.6 + 1.0))


def beat(t, L=1.5):
    """A heart's double knock."""
    u = (t % L) / L
    return math.exp(-((u - 0.12) / 0.055) ** 2) + 0.6 * math.exp(-((u - 0.34) / 0.070) ** 2)


def idle(t, p):
    L = 6.0
    w = 2 * math.pi * t / L
    b = beat(t)
    p.move("spine_01", (0, 0.020 * b, 0))
    p.turn("spine_01", x=1.6 * math.sin(w), z=1.6 * math.cos(w))
    p.turn("spine_03", x=1.4 * math.sin(w - 0.8), y=3.0 * math.sin(w), z=1.4 * math.cos(w - 0.8))
    p.move("Head", (0, 0.045 * b, 0))
    p.turn("Head", y=9 * math.sin(w + 0.6), x=2 * math.cos(w))
    ribs(p, lambda i: 3.5 * b + 2.5 * math.sin(w - i * 0.9))
    f, g = sway(w)
    f2, g2 = sway(2 * w + 1.0, 0.45)
    lashes(p, lambda i, j: f(i, j) + f2(i, j), lambda i, j: g(i, j) + g2(i, j))


def rest(p, k=1.0):
    f, g = sway(0.0, k)
    f2, g2 = sway(1.0, 0.45 * k)
    lashes(p, lambda i, j: f(i, j) + f2(i, j), lambda i, j: g(i, j) + g2(i, j))


def attack(t, p):
    """The lash. Every one goes back like a fishing rod and comes over the top at 0.46 s."""
    up = keys({0: 0, 0.28: 1, 0.36: 1.05, 0.46: 0, 1.5: 0})(t)
    dn = keys({0: 0, 0.34: 0, 0.46: 1.0, 0.52: 1.06, 0.70: 0.98, 0.90: 0.85, 1.4: 0, 1.5: 0})(t)
    lag = lambda j, f: f(max(0.0, t - 0.016 * j))
    U = keys({0: 0, 0.28: 1, 0.36: 1.05, 0.46: 0, 1.5: 0})
    D = keys({0: 0, 0.32: 0, 0.44: 1.0, 0.50: 1.08, 0.70: 0.98, 0.90: 0.85, 1.38: 0, 1.5: 0})
    rest(p, 1 - 0.6 * max(up, dn))
    p.turn("spine_01", x=-5 * up + 8 * dn)
    p.turn("spine_03", x=-4 * up + 6 * dn)
    p.move("Head", (0, 0.05 * up, 0.05 * dn))
    ribs(p, lambda i: 7 * dn - 3 * up)
    for i in range(NL):
        k = 1.0 if i in (0, 4) else 0.85
        for j, n in enumerate(LB):
            u, d = lag(j, U), lag(j, D)
            p.turn("lash%d%s" % (i, n), x=k * (-(4, 10, 14, 14, 14, 12, 10)[j] * u + (14, 26, 30, 22, 4, -22, -22)[j] * d), y={0: -22, 4: 22}.get(i, 0) * d * (j < 2) * 0.5, own=True)


def cast(t, p):
    """The pull. The cage opens, it takes a breath, and everything loose comes toward it."""
    op = keys({0: 0, 0.30: 1.0, 0.75: 0.9, 0.95: -0.25, 1.15: 0.1, 1.5: 0})(t)
    gr = keys({0: 0, 0.35: 1, 0.55: 1, 0.95: -0.9, 1.2: -0.6, 1.5: 0})(t)
    rest(p)
    p.move("spine_01", (0, 0.10 * op, 0))
    p.move("Head", (0, 0.16 * op, 0))
    p.turn("Head", y=30 * keys({0: 0, 0.95: 1, 1.5: 0})(t))
    ribs(p, lambda i: 24 * op, lambda i: 20 * op, lambda i: 26 * op)
    lashes(p, lambda i, j: (9 if j < 3 else -4) * max(gr, 0) + (-5 if j < 4 else 26) * max(-gr, 0) - (6 * max(-gr, 0) if j < 3 else 0))


def stomp(t, p):
    """The core slam. The whole braid stretches, and comes down, at 0.55 s."""
    up = keys({0: 0, 0.12: -0.25, 0.40: 1, 0.48: 1.02, 0.55: 0, 1.6: 0})(t)
    dn = keys({0: 0, 0.48: 0, 0.55: 1, 0.62: 0.85, 0.75: 1.0, 1.05: 0.6, 1.5: 0, 1.6: 0})(t)
    rest(p, 1 - 0.5 * max(0, up, dn))
    p.move("spine_01", (0, 0.24 * up - 0.24 * dn, 0))
    p.move("spine_03", (0, 0.34 * up - 0.30 * dn, 0))
    p.move("Head", (0, 0.12 * up - 0.28 * dn, 0))
    ribs(p, lambda i: -5 * up + 19 * dn, lambda i: -5 * up + 13 * dn, lambda i: -4 * up + 20 * dn)
    lashes(p, lambda i, j: (-7 if j < 3 else -3) * up + (10, 15, 17, 14, 6, -10, -14)[j] * dn)


def brace(t, p):
    """Laid open: nothing left between it and them."""
    L = 3.0
    w = 2 * math.pi * t / L
    b = beat(t, 1.0)
    p.move("spine_01", (0, 0.05 * b, 0))
    p.turn("spine_01", x=2.4 * math.sin(w), z=2.4 * math.cos(w))
    p.move("Head", (0, 0.12 + 0.07 * b, 0))
    p.turn("Head", y=12 * math.sin(w))
    ribs(p, lambda i: 17 + 5 * b + 3 * math.sin(2 * w - i), lambda i: 14 + 4 * b, lambda i: 18 + 6 * math.sin(2 * w - i * 0.9))
    f, g = sway(w, 1.25)
    f2, g2 = sway(2 * w + 1.0, 0.8)
    lashes(p, lambda i, j: f(i, j) + f2(i, j), lambda i, j: g(i, j) + g2(i, j))


def hit(t, p):
    k = keys({0: 0, 0.07: 1, 0.20: -0.4, 0.36: 0.15, 0.6: 0})(t)
    rest(p)
    p.turn("spine_01", x=-4 * k)
    p.turn("spine_03", x=-6 * k)
    p.move("Head", (0, -0.03 * k, -0.08 * k))
    p.turn("Head", y=8 * k)
    ribs(p, lambda i: -7 * k)
    lashes(p, lambda i, j: -(3 + 1.5 * j) * k)


def death(t, p):
    """It lets go of everything it was holding."""
    j0 = keys({0: 0, 0.10: 1, 0.24: -0.8, 0.40: 0.7, 0.58: -0.5, 0.8: 0.3, 1.1: 0, 4.0: 0})(t)
    rest(p, keys({0: 1, 1.0: 0, 4.0: 0})(t))
    up = keys({0: 0, 0.7: 1, 1.0: 0.9, 1.7: 0, 4.0: 0})(t)
    f = lambda i: keys({0: 0, 0.95 + 0.13 * ((i * 3) % NR): 0, 1.55 + 0.13 * ((i * 3) % NR): 1.0, 1.70 + 0.13 * ((i * 3) % NR): 0.93, 1.85 + 0.13 * ((i * 3) % NR): 1.0, 4.0: 1.0})(t)
    d = lambda i: keys({0: 0, 0.8 + 0.17 * ((i * 2) % NL): 0, 1.45 + 0.17 * ((i * 2) % NL): 1.0, 1.58 + 0.17 * ((i * 2) % NL): 0.95, 1.70 + 0.17 * ((i * 2) % NL): 1.0, 4.0: 1.0})(t)
    s = keys({0: 0, 1.2: 0, 2.3: 1.05, 2.5: 1.0, 4.0: 1.0})(t)
    p.move("spine_01", (0, 0.14 * up - 0.42 * s, 0))
    p.move("spine_03", (0, 0.12 * up - 0.34 * s, 0))
    p.turn("spine_01", x=6 * j0 + 7 * s, z=5 * s)
    p.turn("spine_03", x=-5 * j0 + 9 * s, z=4 * s)
    p.move("Head", (0, 0.18 * up - 0.46 * s, 0.04 * s))
    p.turn("Head", x=16 * s, y=10 * j0 + 24 * s)
    p.turn("drill", x=-14 * s, z=-9 * s)
    ribs(p, lambda i: 10 * j0 * (-1) ** i + 8 * up + (52 + 9 * math.sin(i * 2.6)) * f(i), lambda i: 8 * up + 40 * f(i), lambda i: 10 * up + 34 * f(i))
    lashes(p, lambda i, j: 6 * j0 * (-1) ** (i + j) - 5 * up * (j < 4) + (12, 24, 33, 14, -14, -26, -16)[j] * d(i), lambda i, j: (8 if i % 2 else -8) * d(i) * (j > 2))


def clips(sk):
    c = lambda n, L, f, loop=False: Clip("TheSource_" + n, sk, L, f, loop=loop, springs={})
    return [c("Idle", 6.0, idle, True), c("Run", 6.0, idle, True), c("Brace", 3.0, brace, True), c("Attack", 1.5, attack), c("Cast", 1.5, cast), c("Stomp", 1.6, stomp), c("HitReact", 0.6, hit), c("Death", 4.0, death)]
