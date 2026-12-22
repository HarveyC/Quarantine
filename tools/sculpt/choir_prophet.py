"""The Prophet: says the Source is a mercy, and means it. Feet off the floor, held up by what has
grown down out of the robe. One pair of arms never stops praying; the other blesses. Behind the mitre
stands a wheel of seven gilded faces, and they are the ones who sing."""
import math

import numpy as np

import choir as Q
import paint as M
from anim import Clip, keys
from build import Part
from infected import SPINE, Body, Mover, clumps, cloth_detail, garment, near, sac_balls, skin_detail
from sdf import Ball, Box, Cone, F, Half, Plate, Ring, Rod, Union, curve, euler, fbm, frame, mix, noise, norm, ridge, smooth, tube

UP = 0.44
_j = lambda x, y, z: (x, y + UP, z)
MIDS = {"pelvis": _j(0, 1.02, -0.05), "spine_01": _j(0, 1.14, -0.065), "spine_02": _j(0, 1.30, -0.080), "spine_03": _j(0, 1.48, -0.065), "neck_01": _j(0, 1.630, -0.030), "Head": _j(0, 1.750, 0.000)}
LEGS = {"thigh": _j(0.088, 1.00, -0.04), "calf": _j(0.100, 0.555, -0.010), "foot": _j(0.095, 0.115, -0.090), "ball": _j(0.095, 0.010, -0.020)}
B = Body({**MIDS, **LEGS, "clavicle": _j(0.03, 1.600, -0.02), "upperarm": _j(0.170, 1.575, -0.04), "lowerarm": _j(0.300, 1.255, -0.080), "hand": _j(0.270, 1.060, 0.190)}, arm=0.92, leg=0.8, hand=1.30, claw=0.70, fingers=4)
B2 = Body({**MIDS, **LEGS, "clavicle": _j(0.03, 1.500, 0.02), "upperarm": _j(0.120, 1.440, 0.030), "lowerarm": _j(0.215, 1.225, 0.120), "hand": _j(0.100, 1.330, 0.275)}, arm=0.72, leg=0.8, hand=1.05, claw=0.55, fingers=4)
J = B.J
HR = euler(8)
TRUNK = B.trunk(chest=(0.130, 0.170, 0.100), waist=0.072, hips=0.115, g=0.92)
SKULL = B.skull(HR, 1.05, eyes=False, mouth=False)
HEM = 0.30
HC = np.array([0, 1.800 + UP, -0.200])               # middle of the wheel
HRAD = 0.440
NF, NR = 7, 11


def face_at(i):
    """Place and facing of one of the seven."""
    a = math.radians((i - 3) * 38)
    d = np.array([math.sin(a), math.cos(a), 0])
    return HC + d * HRAD + [0, 0, 0.030], euler(0, 0, -math.degrees(a) * 0.55) @ euler(10), d


def root_pts(i):
    """One root: down out of the robe, over a knuckle, and away across the floor."""
    a = 2 * math.pi * (i + 0.35 * math.sin(i * 5.1)) / NR
    o = np.array([math.sin(a), 0, math.cos(a)])
    s = np.array([o[2], 0, -o[0]]) * (0.16 if i % 2 else -0.13)
    r = 0.66 + 0.16 * math.sin(i * 2.3)
    return [np.array(p, float) for p in (o * 0.07 + [0, 0.86, -0.03], o * 0.16 + [0, 0.52, -0.03], o * 0.27 + s * 0.4 + [0, 0.19, 0], o * r * 0.68 + s + [0, 0.045, 0], o * r + s * 0.4 + [0, 0.028, 0], o * (r + 0.13) - s * 0.5 + [0, 0.070, 0])]


def skeleton():
    sk = B.skeleton()
    Q.add_robe(sk, B, HEM, 0.34)
    sk.add("halo", "spine_03", HC, np.eye(3), tail=HC + [0, 0.3, 0])
    for i in range(NF):
        c, X, d = face_at(i)
        sk.add("face%d" % i, "halo", c, X, tail=c + X @ np.array([0, 0.1, 0]))
        sk.add("jaw%d" % i, "face%d" % i, c + X @ np.array([0, -0.018, 0.0]), X, tail=c + X @ np.array([0, -0.06, 0.03]))
    for s in "lr":
        u, e, h = (B2[n + "_" + s] for n in ("upperarm", "lowerarm", "hand"))
        sk.add("pray_u_" + s, "spine_03", u, frame(e - u), tail=e)
        sk.add("pray_f_" + s, "pray_u_" + s, e, frame(h - e), tail=h)
        sk.add("pray_h_" + s, "pray_f_" + s, h, frame(h - e), tail=h + norm(h - e) * 0.15)
    for i in range(NR):
        p = root_pts(i)
        sk.add("rt%da" % i, "root", p[1], frame(p[3] - p[1]), tail=p[3])
        sk.add("rt%db" % i, "rt%da" % i, p[3], frame(p[5] - p[3]), tail=p[5])
    for i, x in enumerate((0.26, 0.09, -0.09, -0.26)):
        a = np.array([x * 0.7, 1.40 + UP, -0.20])
        sk.add("cope%d" % i, "spine_03", a, frame((x * 0.25, -1, -0.06)), tail=(x * 1.35, 0.35, -0.42))
    return sk


# --- the one in the middle ----------------------------------------------------------------------------

def visage():
    """A calm mask of a face with its eyes shut."""
    at = B.at
    k = [Ball(at(0, 0.030, 0.020), (0.078, 0.108, 0.098), HR), (Ball(at(0, -0.040, 0.048), (0.050, 0.050, 0.055), HR), 0.03)]
    for x in (1, -1):
        k += [(Ball(at(x * 0.040, 0.008, 0.082), (0.026, 0.024, 0.024)), 0.02), (Cone(at(x * 0.012, 0.062, 0.112), at(x * 0.052, 0.062, 0.088), 0.010, 0.007), 0.012), (Ball(at(x * 0.031, 0.040, 0.098), (0.0185, 0.0125, 0.013)), 0.006)]
    k += [(Cone(at(0, 0.052, 0.112), at(0, 0.004, 0.134), 0.0075, 0.0115), 0.010), (Ball(at(0, 0.000, 0.130), (0.0145, 0.009, 0.010)), 0.006)]
    k += [(Ball(at(0, -0.029, 0.111), (0.021, 0.0062, 0.010)), 0.005), (Ball(at(0, -0.041, 0.109), (0.017, 0.0068, 0.010)), 0.005), (Ball(at(0, -0.072, 0.092), (0.021, 0.017, 0.017)), 0.012)]
    h = Union(k, 0.03)
    for x in (1, -1):         # lids, drawn down
        h = h.cut(tube([at(x * 0.013, 0.036, 0.110), at(x * 0.031, 0.0325, 0.113), at(x * 0.050, 0.038, 0.098)], 0.0021, n=9), 0.002)
    return h.cut(tube([at(-0.024, -0.034, 0.112), at(0, -0.0355, 0.121), at(0.024, -0.034, 0.112)], 0.0019, n=9), 0.002)


def leaf(gilt=0.7, crackle=1.0, base="b9a892", off=0.0):
    """Gold leaf over wax over whoever it was, coming off where it has been kissed."""
    def f(c):
        P = c.P
        n = fbm(P, 14, 4, off=off)
        fine = fbm(P, 60, 3, off=off + 2)
        c.col = (M.rgb(base) * (0.8 + 0.4 * n)[:, None]).astype(F)
        c.col = mix(c.col, M.rgb("5e4438"), np.clip(c.cavity * 0.8 + (1 - c.ao) * 0.5, 0, 1))
        on = smooth(0.60 - gilt * 0.40, 0.66 - gilt * 0.40, n + (fine - 0.5) * 0.22)
        ck = smooth(0.90, 0.97, ridge(P, 34, 2, off=off + 5)) * crackle
        on = on * (1 - ck)
        g = mix(np.tile(M.rgb("a87c30"), (len(P), 1)).astype(F), M.rgb("e9c87c"), smooth(0.3, 0.9, c.edge + fine * 0.4) * 0.7)
        c.col = mix(c.col, g, on)
        c.rough = mix(np.full(len(P), 0.55, F), 0.27, on)
        c.metal = (c.metal * 0 + on * 0.75).astype(F) if hasattr(c, "metal") else None
        c.col = mix(c.col, M.rgb("231812"), ck * 0.5)
        M.finish(c, 0.05)
    return f


def mitre():
    """Two tall horns of stiffened cloth, front and back, and what is growing in the split."""
    at = B.at
    k = []
    for z, r in ((0.092, -5), (-0.080, 12)):
        pts = [(-0.088, 0.0), (0.088, 0.0), (0.112, 0.120), (0.082, 0.225), (0.0, 0.335), (-0.082, 0.225), (-0.112, 0.120)]
        k.append(Plate(pts, 0.016, at(0, 0.082, z), HR @ euler(r), e=0.004, rc=0.012).disp(lambda P: (((P[:, 0] / 0.115) ** 2 * (-0.040 if z > 0 else 0.040)) * 0).astype(F), 0.0))
    b = Ring(at(0, 0.092, 0.0), HR @ np.array([0, 1.0, 0]), 0.096, 0.0135, 1.7, (0.98, 1.17))
    return Union([Union(k), (b, 0.012)]).disp(lambda P: (fbm(P, 14, 3) - 0.5) * 0.007, 0.005)


def mitre_paint(c):
    M.cloth(Q.RUST, var=0.4, fade="86543f", dust=0.25)(c)
    q = (c.P - F(B.at(0, 0.082, 0))) @ F(HR)
    x, y = np.abs(q[:, 0]), q[:, 1]
    worn = smooth(0.28, 0.42, fbm(c.P, 40, 3))
    top = 0.335 - x * (0.110 / 0.082)
    w = 0.088 + 0.2 * np.clip(y, 0, 0.12)
    rim = np.minimum(np.where(y > 0.2, (top - y) * 0.6, 1), np.where(y < 0.225, w - x, 1))
    m = np.maximum.reduce([smooth(0.0145, 0.0125, rim) * smooth(0.004, 0.006, rim), smooth(0.0085, 0.0070, x) * (y < 0.27), smooth(0.018, 0.016, np.abs(y - 0.012))])
    eye = np.abs(np.hypot(q[:, 0], (y - 0.150) * 1.5) - 0.042)
    m = np.maximum(m * (np.hypot(q[:, 0], (y - 0.150) * 1.5) > 0.045), smooth(0.0050, 0.0036, eye))
    m = np.maximum(m, smooth(0.016, 0.014, np.hypot(q[:, 0], y - 0.150)))
    for a in range(9):       # rays off the eye
        t = math.radians(-80 + 20 * a)
        d = np.abs(q[:, 0] * math.cos(t) - (y - 0.150) * math.sin(t))
        l = q[:, 0] * math.sin(t) + (y - 0.150) * math.cos(t)
        m = np.maximum(m, smooth(0.0028, 0.0018, d) * (l > 0.055) * (l < 0.085))
    c.col = mix(c.col, M.rgb("c09a4c"), m * worn * 0.95)
    c.rough = mix(c.rough, 0.38, m * worn)


def crown():
    """Caps on long stems, coming up out of the split."""
    at = B.at
    k, g = [], np.random.default_rng(12)
    for i in range(11):
        x = -0.072 + 0.0144 * i
        h = 0.21 + 0.10 * math.cos((i - 5) * 0.32) + g.uniform(-0.03, 0.03)
        b, t = at(x * 0.8, 0.10, 0.0), at(x * 1.25, 0.09 + h, g.uniform(-0.022, 0.022))
        r = g.uniform(0.012, 0.021)
        k += [tube([b, (b + t) / 2 + [g.uniform(-0.01, 0.01), 0, 0.01], t], [0.0060, 0.0050, 0.0042], n=8), (Ball(t + [0, 0.002, 0], (r, r * 0.72, r)).cut(Ball(t - [0, r * 0.75, 0], (r * 0.9, r * 0.75, r * 0.9)), 0.002), 0.003)]
    return Union(k, 0.003)


def veil():
    """Cloth from under the mitre, down the neck and over the shoulders."""
    at = B.at
    sh = Union([Ball(at(0, 0.045, -0.008), (0.094, 0.108, 0.112), HR), (Cone(at(0, 0.02, -0.040), J["neck_01"] + [0, -0.05, -0.05], 0.088, 0.125), 0.05), (Cone(J["neck_01"] + [0, -0.02, -0.04], J["neck_01"] + [0, -0.20, -0.09], 0.120, 0.185, (1.1, 0.75)), 0.05)], 0.03).disp(lambda P: ridge(P, 12, 2, s=(1.5, 0.35, 1.2), off=3) ** 2 * 0.016 - 0.004, 0.014)

    def keep(P):
        q = (P - F(J["Head"])) @ F(HR)
        face = np.where(q[:, 2] > 0.012, 0.080 + 0.35 * np.clip(-0.05 - q[:, 1], 0, 0.3) - np.abs(q[:, 0]), -1.0)
        hem = J["neck_01"][1] - 0.16 + (fbm(P, 16, 3, s=(1, 0.15, 1)) - 0.5) * 0.12 - P[:, 1]
        return np.maximum.reduce([face, hem, q[:, 1] - 0.105]).astype(F)
    return garment(sh, keep, 0.009)


# --- the wheel --------------------------------------------------------------------------------------------

def wheel():
    k = [Ring(HC, (0, 0, 1), HRAD, 0.0165, 1.0), Ring(HC, (0, 0, 1), HRAD - 0.115, 0.0105), Ring(HC + [0, 0, 0.004], (0, 0, 1), 0.135, 0.013)]
    for i in range(28):
        a = 2 * math.pi * i / 28
        d = np.array([math.sin(a), math.cos(a), 0])
        if d[1] < -0.80:
            continue
        long_ = i % 4 != 0
        k.append(Rod(HC + d * 0.14, HC + d * (HRAD - 0.01), 0.0062, 0.001))
        near_face = min(abs(((math.degrees(a) + 180) % 360) - 180 - (j - 3) * 38) for j in range(NF)) < 12
        L = 0.055 if near_face else (0.225 if long_ else 0.150)
        k.append(Cone(HC + d * (HRAD - 0.01), HC + d * (HRAD + L), 0.0125, 0.0016))
    k += [tube([J["spine_03"] + [s * 0.07, 0.02, -0.10], HC + [s * 0.10, -0.30, -0.02], HC + [s * 0.095, -0.10, 0]], [0.020, 0.015, 0.012], n=12) for s in (1, -1)]
    return Union(k, 0.003).disp(lambda P: (fbm(P, 30, 2) - 0.5) * 0.004, 0.003)


def singer(i, jaw=False):
    """One face, a hand's width across: brow, shut lids, and a mouth open on something lit."""
    c, X, _ = face_at(i)
    s = 0.98 + 0.10 * math.sin(i * 2.7)
    at = lambda *p: c + X @ (np.array(p, float) * s)
    if jaw:
        n = Union([Ball(at(0, -0.066, 0.030), np.array((0.031, 0.026, 0.028)) * s, X), (tube([at(0.050, -0.022, 0.010), at(0.038, -0.052, 0.026), at(0, -0.070, 0.050), at(-0.038, -0.052, 0.026), at(-0.050, -0.022, 0.010)], 0.0110 * s, n=12), 0.012)], 0.01)
        return n.cut(Ball(at(0, -0.034, 0.052), np.array((0.0235, 0.022, 0.05)) * s, X), 0.005)
    k = [Ball(at(0, 0.014, 0.008), np.array((0.062, 0.078, 0.052)) * s, X)]
    for x in (1, -1):
        k += [(Ball(at(x * 0.036, -0.008, 0.040), np.array((0.020, 0.018, 0.015)) * s), 0.014), (tube([at(x * 0.007, 0.034, 0.060), at(x * 0.026, 0.042, 0.055), at(x * 0.047, 0.026, 0.040)], np.array([0.0065, 0.0060, 0.004]) * s, n=7), 0.007), (Ball(at(x * 0.025, 0.018, 0.050), np.array((0.0145, 0.0095, 0.009)) * s), 0.004)]
    k += [(Cone(at(0, 0.032, 0.057), at(0, -0.006, 0.072), 0.0055 * s, 0.0088 * s), 0.007)]
    h = Union(k, 0.02)
    for x in (1, -1):
        h = h.cut(tube([at(x * 0.012, 0.012, 0.060), at(x * 0.025, 0.010, 0.0615), at(x * 0.039, 0.014, 0.053)], 0.0020 * s, n=7), 0.002)
    return h.cut(Ball(at(0, -0.044, 0.046), np.array((0.0225, 0.026, 0.046)) * s, X), 0.005)


def singer_paint(i, jaw):
    g = leaf(0.55 + 0.3 * math.sin(i * 1.9), 1.0, off=i * 3.0)
    c0, X, _ = face_at(i)

    def f(c):
        g(c)
        q = (c.P - F(c0)) @ F(X)
        m = smooth(0.030, 0.016, np.hypot(q[:, 0] * 1.05, q[:, 1] + 0.042)) * smooth(0.040, 0.026, q[:, 2])
        if not jaw:
            c.col = mix(c.col, M.rgb("48c4a8"), m)
            c.glow[:, 1] = np.clip(m * 0.85, 0, 1)
    return f


def tears():
    """What runs out of the seven, and hangs."""
    k = []
    for i in range(NF):
        c, X, d = face_at(i)
        for j, (x, L) in enumerate(((0.018, 0.10), (-0.010, 0.15), (0.0, 0.07))):
            a = c + X @ np.array([x, -0.080, 0.030])
            b = a + [0.004 * j, -L * (0.7 + 0.3 * math.sin(i + j)), 0]
            k += [tube([a, (a + b) / 2, b], [0.0048, 0.0024, 0.0032], n=6), Ball(b, (0.0055, 0.0085, 0.0055))]
    return Union(k, 0.003)


# --- what they wear and what they stand on -----------------------------------------------------------------

def cope():
    """The cloak: fastened at the throat, open all the way down, and longer than there was any need for."""
    k = [Cone((0, 1.640 + UP, -0.045), (0, 1.52 + UP, -0.060), 0.125, 0.268, (1.05, 0.66)), (Cone((0, 1.53 + UP, -0.060), (0, 1.36 + UP, -0.085), 0.280, 0.312, (1.02, 0.66)), 0.04), (Cone((0, 1.36 + UP, -0.085), (0, 0.10, -0.170), 0.312, 0.490, (1.02, 0.72)), 0.06)]

    def folds(P):
        a = np.arctan2(P[:, 0], -P[:, 2])
        lo = smooth(1.55 + UP, 1.1 + UP, P[:, 1])
        return (np.cos(a * 12 + noise(P, 2.5, s=(1, 0.3, 1)) * 4) * 0.026 * lo + (fbm(P, 7, 3, s=(1, 0.4, 1)) - 0.5) * 0.020).astype(F)

    def keep(P):
        y = P[:, 1]
        a = np.abs(np.arctan2(P[:, 0], P[:, 2] + 0.09))
        open_ = 0.30 + 1.05 * smooth(1.50 + UP, 1.33 + UP, y)
        front = (open_ - a) * np.hypot(P[:, 0], P[:, 2] + 0.09)
        hem = 0.150 + (fbm(P, 15, 3, s=(1, 0.12, 1), off=2) - 0.5) * 0.20 - y
        neck = np.where(y > 1.50 + UP, 0.090 - np.hypot(P[:, 0], P[:, 2] + 0.035), -1)
        return np.maximum.reduce([front, hem, neck, y - 1.622 - UP, smooth(0.74, 0.79, fbm(P, 8, 3, off=22)) * 0.03 - 0.006]).astype(F)
    return garment(Union(k, 0.05).disp(folds, 0.036), keep, 0.013)


def cope_paint(c):
    M.cloth(Q.RUST, var=0.45, fade="86543f", dust=0.2)(c)
    P = c.P
    y = P[:, 1]
    a = np.arctan2(P[:, 0], P[:, 2] + 0.09)
    worn = smooth(0.30, 0.45, fbm(P, 34, 3))
    op = 0.30 + 1.05 * smooth(1.50 + UP, 1.33 + UP, y)
    e = (np.abs(a) - op) * np.hypot(P[:, 0], P[:, 2] + 0.09)
    m = np.maximum(smooth(0.060, 0.057, e) * smooth(0.048, 0.051, e), smooth(0.014, 0.011, e))
    v, n = (y * 9) % 1.0, np.floor(y * 9)
    m = np.maximum(m, smooth(0.0110, 0.0090, np.hypot(e - 0.031, (v - 0.5) / 9)) * smooth(0.0040, 0.0055, np.hypot(e - 0.031, (v - 0.5) / 9)))
    back = np.arctan2(P[:, 0], -(P[:, 2] + 0.09))
    r = np.hypot(back * 0.40, y - 1.05 - 0.2)           # the wheel again, worked across the back
    m = np.maximum(m, (P[:, 2] < -0.05) * np.maximum.reduce([smooth(0.008, 0.006, np.abs(r - 0.255)), smooth(0.006, 0.004, np.abs(r - 0.165)), smooth(0.008, 0.006, np.abs(r - 0.060)), smooth(0.10, 0.05, np.abs(np.sin(np.arctan2(back * 0.40, y - 1.25) * 8))) * (r > 0.165) * (r < 0.255)]))
    for q in (0.42, 0.455):
        m = np.maximum(m, smooth(0.006, 0.004, np.abs(y - q - 0.02 * np.sin(a * 16))))
    c.col = mix(c.col, M.rgb("b08c46"), m * worn * 0.9)
    c.rough = mix(c.rough, 0.45, m * worn)
    c.col = mix(c.col, M.rgb("1d1411"), smooth(0.50, 0.10, y + (fbm(P, 7, 3) - 0.5) * 0.4) * 0.75)


def morse():
    """The clasp."""
    c = np.array([0, 1.565 + UP, 0.098])
    return Union([Rod(c - [0, 0, 0.010], c + [0, 0, 0.010], 0.036, 0.005), Ring(c + [0, 0, 0.011], (0, 0, 1), 0.031, 0.005)] + [Ball(c + [0.045 * math.sin(a), 0.045 * math.cos(a), 0.0], 0.0085) for a in np.arange(8) * math.pi / 4])


def roots():
    g = np.random.default_rng(4)
    k = []
    for i in range(NR):
        p = root_pts(i)
        w = 0.050 + 0.012 * math.sin(i * 3.7)
        k.append((tube(p, [w * 0.9, w * 1.1, w * 1.2, w * 0.85, w * 0.45, 0.006], n=30), 0.02))
        cv = curve(p, 24)
        for j in (11, 15, 18):
            d = norm(np.array([g.uniform(-1, 1), 0, g.uniform(-1, 1)]))
            a = cv[j]
            b = a + d * g.uniform(0.12, 0.20)
            k.append((tube([a, (a + b) / 2 + [0, 0.012, 0], [b[0], 0.016, b[2]]], [0.020, 0.013, 0.004], n=8), 0.014))
    k.append((Cone((0, 0.95, -0.04), (0, 0.45, -0.03), 0.10, 0.19), 0.06))
    return Union(k, 0.02).disp(lambda P: (ridge(P, 15, 3, off=4) ** 3 * 0.018 + (fbm(P, 30, 3) - 0.5) * 0.010).astype(F), 0.016)


def buds():
    pts, g = [], np.random.default_rng(9)
    for i in range(NR):
        cv = curve(root_pts(i), 24)
        for j in (12, 16):
            if g.uniform() < 0.75:
                pts.append((cv[j] + [g.uniform(-0.02, 0.02), 0.045, g.uniform(-0.02, 0.02)], g.uniform(0.018, 0.032)))
    return sac_balls(pts)


def chimes():
    k = []
    for s in (1, -1):
        for j in range(3):
            a = math.radians(s * (128 + 9 * j))
            c = HC + np.array([math.sin(a), math.cos(a), 0]) * HRAD
            k += [Rod(c, c - [0, 0.07 + 0.03 * j, 0], 0.0022, 0.0005), Q.bell(c - [0, 0.105 + 0.03 * j, 0], 0.024)]
    return Union(k)


def parts():
    pale = M.flesh("a59a88", bruise="58454e", limb=lambda P: smooth(0.16, 0.30, P[:, 2]) * 0.5, wet=0.1)
    ro, ro_in = Q.robe(B, TRUNK, HEM, 0.340, sleeve=0.60, drop=0.30, chest=0.150, neck=0.090, rag=0.16, tear=0.78, off=2.0)
    ve, ve_in = veil()
    co, co_in = cope()
    ps = [p for p in B.parts(TRUNK, pale, nails=("8a6a34", "3a2814")) if not p.name.startswith("leg")]
    ps[0].tris = 1200
    out = ps + [
        Part("robe", ro, Q.robe_paint(0.25, 0.30), Q.ROBE, 0.0072, 6200, detail=cloth_detail, soft=0.045, hide=False, drop=ro_in),
        Part("cope", co, cope_paint, ["spine_02", "spine_03", "clavicle_l", "clavicle_r"] + ["cope%d" % i for i in range(4)], 0.0075, 6400, detail=cloth_detail, soft=0.10, hide=False),
        Part("morse", morse(), M.metal("a27a34", rough=0.28, edge="f0d492", dust=0.05), "spine_03", 0.0026, 700, hide=False),
        Part("skull", SKULL, pale, ["neck_01", "Head"], 0.0050, 700, soft=0.02),
        Part("visage", visage(), leaf(0.62), "Head", 0.0026, 2600, uv=1.7, hide=False),
        Part("veil", ve, M.cloth("978c74", var=0.45, fade="c8bea4", dust=0.2), ["spine_03", "neck_01", "Head"], 0.0046, 1900, detail=cloth_detail, uv=1.0, soft=0.05, hide=False, drop=ve_in),
        Part("mitre", mitre(), mitre_paint, "Head", 0.0038, 1700, detail=cloth_detail, uv=1.4, hide=False),
        Part("crown", crown(), M.growth(base="5b8a7c", glow=0.85), "Head", 0.0030, 1500, uv=1.1, hide=False),
        Part("wheel", wheel(), M.metal("8a6528", rough=0.32, edge="ecca80", dust=0.10), "halo", 0.0042, 4600, uv=0.9, hide=False),
        Part("tears", tears(), M.sac(), ["face%d" % i for i in range(NF)], 0.0028, 1100, soft=0.001, uv=0.7, hide=False),
        Part("chimes", chimes(), M.metal("7d6434", rough=0.35, edge="cfae68", dust=0.1), "halo", 0.0030, 1000, hide=False),
        Part("roots", roots(), M.growth(base="43443a", rim="7fd8c0", tip=0.35, glow=0.22), ["pelvis"] + ["rt%d%s" % (i, k) for i in range(NR) for k in "ab"], 0.0085, 7200, soft=0.05, hide=False),
        Part("buds", buds(), M.sac(), ["rt%d%s" % (i, k) for i in range(NR) for k in "ab"], 0.0050, 900, soft=0.01, uv=0.8, hide=False),
    ]
    for i in range(NF):
        out += [Part("sing%d" % i, singer(i), singer_paint(i, False), "face%d" % i, 0.0027, 880, uv=1.3, hide=False), Part("sjaw%d" % i, singer(i, True), singer_paint(i, True), "jaw%d" % i, 0.0027, 380, uv=1.2, hide=False)]
    for s in "lr":
        b = ["pray_u_" + s, "pray_f_" + s, "pray_h_" + s]
        out += [Part("pray_" + s, B2.arm(s), pale, b, 0.0045, 1900, detail=skin_detail, uv=1.1, soft=0.018, hide=False), Part("nails_" + s, B2.claws(s), M.bone("8a6a34", "3a2814"), b[2], 0.0026, 420, hide=False)]
    return out


# --- movement ---------------------------------------------------------------------------------------------------

G = Mover(B, elbow=(1.0, -0.3, -0.5), foot_yaw=0)
SPR = {k: (32, 4.5, 0.9) for k in Q.SPR}
SPR.update({"sleeve_l": (60, 5, 0.8), "sleeve_r": (60, 5, 0.8), "halo": (160, 8, 0.7)})
SPR.update({"cope%d" % i: (26, 4.0, 0.9) for i in range(4)})
LOW, HIGH = np.array([0.330, -0.150, 0.330]), np.array([0.500, 0.330, 0.200])


def writhe(p, w, k=1.0, curl=0.0):
    """The roots shift their grip. `curl` draws them in."""
    for i in range(NR):
        a = 2 * math.pi * i / NR
        o = np.array([math.cos(a), 0, -math.sin(a)])            # turning about this lifts the tip
        Q.tilt(p, "rt%da" % i, o, 2.0 * k * math.sin(w + i * 1.9) - 7 * curl)
        Q.tilt(p, "rt%db" % i, (0, 1, 0), 10 * k * math.sin(w + i * 2.7))
        Q.tilt(p, "rt%db" % i, o, -max(0.0, 9 * k * math.sin(w + i * 1.1)) - 62 * curl)


def sing(p, f):
    """f(i) -> 0..1, how far each mouth is open."""
    for i in range(NF):
        v = f(i)
        p.turn("jaw%d" % i, x=30 * v - 8)
        p.turn("face%d" % i, x=-9 * v)


def bless(p, l, r, k=1.0, up=(0, 0), curl=4):
    ch = p.at("spine_03")
    for s, q, u in (("l", l, up[0]), ("r", r, up[1])):
        x = 1 if s == "l" else -1
        G.hands(p, s, G.rest_hand(p, s) * (1 - k) + (ch + np.array(q, float) * [x, 1, 1]) * k, curl=curl, spread=7, elbow=(1.0, -0.7, -0.5))
        Q.point(p, B, s, norm(np.array([0.45 * (1 - u) + 0.25 * u, 0.35 + 0.7 * u, 0.8 * (1 - u) + 0.1 * u])) * [x, 1, 1], 0.85 * k, x * 55 * k)


def pray(p, k=0.0, t=0.0):
    """The hands part (k = 1) and come together."""
    for s, x in (("l", 1), ("r", -1)):
        Q.tilt(p, "pray_u_" + s, (0, 1, 0), x * (20 * k))
        Q.tilt(p, "pray_u_" + s, (0, 0, 1), x * (18 * k))
        Q.tilt(p, "pray_h_" + s, (1, 0, 0), -10 * k + 2 * math.sin(t))


def hang(p, w):
    p.move("pelvis", (0.018 * math.sin(w), 0.035 * math.sin(2 * w), 0.012 * math.cos(w)))
    p.turn("pelvis", y=4 * math.sin(w), z=1.5 * math.sin(w))


def idle(t, p):
    """Rises and settles. The seven take the verse in turn; the hands say come here."""
    L = 6.0
    w = 2 * math.pi * t / L
    hang(p, w)
    p.spread(SPINE, x=-3 + 1.5 * math.sin(2 * w), z=2.5 * math.sin(w + 0.6))
    p.turn("Head", x=9 + 2 * math.sin(2 * w + 0.5), y=7 * math.sin(w), z=4 * math.sin(w + 0.4))
    p.turn("halo", z=5 * math.sin(w))
    sing(p, lambda i: 0.10 + 0.75 * max(0.0, math.sin(w * 1 - i * 2 * math.pi / NF)) ** 2 * (0.75 + 0.25 * math.sin(w * 9 + i * 2)))
    a, b = math.sin(2 * w), math.sin(2 * w + 1.3)
    bless(p, LOW + [0.03 * a, 0.035 * b, 0.02 * a], LOW + [0.03 * b, 0.06 - 0.035 * a, 0.0], up=(0.1, 0.25))
    pray(p, 0.10 + 0.06 * a, w)
    writhe(p, w, 1.0)


def run(t, p):
    """Not walking: being carried."""
    w = 2 * math.pi * t / 1.6
    p.move("pelvis", (0.02 * math.sin(w), 0.03 * math.sin(2 * w), 0.05))
    p.turn("pelvis", x=8, z=2 * math.sin(w))
    p.spread(SPINE, x=5)
    p.turn("Head", x=-6)
    sing(p, lambda i: 0.2 + 0.2 * math.sin(2 * w + i * 2))
    bless(p, LOW + [0.02, 0.02 * math.sin(w), -0.04], LOW + [0.02, -0.02 * math.sin(w), -0.04])
    pray(p, 0.05, w)
    writhe(p, w, 2.2)


def brace(t, p):
    """Arms up, holding the note."""
    w = 2 * math.pi * t / 1.2
    p.move("pelvis", (0, 0.09 + 0.012 * math.sin(w), 0))
    p.spread(SPINE, x=-9 + math.sin(w))
    p.turn("Head", x=-6)
    sing(p, lambda i: 0.70 + 0.20 * math.sin(2 * w + i * 1.7))
    bless(p, HIGH + [0, 0.015 * math.sin(w), 0], HIGH + [0, -0.015 * math.sin(w), 0], up=(0.9, 0.9), curl=-2)
    pray(p, 0.7 + 0.08 * math.sin(w), w)
    writhe(p, w, 1.6)


def cast(t, p):
    """Gathers it in, and gives it. The note lands at 0.5 s."""
    inn = keys({0: 0, 0.26: 1, 0.36: 1, 0.50: 0, 1.6: 0})(t)
    out = keys({0: 0, 0.34: 0, 0.50: 1.05, 0.62: 1, 1.05: 0.95, 1.6: 0})(t)
    n = keys({0: 0, 0.40: 0, 0.50: 1, 1.05: 0.85, 1.35: 0.1, 1.6: 0})(t)
    hang(p, 0)
    p.move("pelvis", (0, -0.08 * inn + 0.14 * out, -0.03 * inn + 0.04 * out))
    p.spread(SPINE, x=-3 + 14 * inn - 13 * out)
    p.turn("Head", x=9 + 14 * inn - 20 * out + 0.8 * n * math.sin(t * 55))
    p.turn("halo", z=22 * math.sin(math.pi * np.clip((t - 0.3) / 1.3, 0, 1)), x=-6 * inn + 8 * out)
    sing(p, lambda i: 0.12 + 1.05 * n * (0.9 + 0.1 * math.sin(t * 40 + i)))
    q = lambda b: b * (1 - max(inn, out)) + np.array([0.150, -0.060, 0.380]) * inn * (1 - out) + HIGH * out
    bless(p, q(LOW + [0, 0.03, 0]), q(LOW + [0, 0.06, 0]), up=(0.1 + 0.8 * out, 0.25 + 0.65 * out), curl=4 + 20 * inn - 10 * out)
    pray(p, 0.13 - 0.1 * inn + 0.85 * out, 0)
    writhe(p, t * 9, 1.0 + 1.6 * n)


def hit(t, p):
    k = keys({0: 0, 0.07: 1, 0.20: 0.6, 0.45: 0.1, 0.6: 0})(t)
    late = keys({0: 0, 0.05: 0, 0.16: 1, 0.32: 0.3, 0.6: 0})(t)
    p.move("pelvis", (0, -0.03 * k, -0.12 * k))
    p.turn("pelvis", x=-6 * k)
    p.spread(SPINE, x=-3 - 16 * k + 14 * late, y=-12 * k)
    p.turn("Head", x=9 - 14 * k + 12 * late, z=-9 * late)
    p.turn("halo", z=-14 * k + 8 * late, x=-10 * k)
    sing(p, lambda i: 0.12 + 0.9 * late * (0.5 + 0.5 * math.sin(i * 2.4)))
    bless(p, LOW + np.array([0.08, 0.10, -0.12]) * k, LOW + np.array([0.10, 0.16, -0.14]) * k + [0, 0.06, 0], up=(0.1, 0.25), curl=4 + 26 * k)
    pray(p, 0.12 + 0.3 * k)
    writhe(p, t * 20, 1.0 + k)


def death(t, p):
    """Every mouth opens. Then the breath goes, and it folds up over the stump that was holding it."""
    k = keys({0: 0, 0.09: 1, 0.35: 0.7, 0.60: 0})(t)
    d = keys({0: 0, 0.45: 0.04, 0.95: 1.06, 1.05: 0.97, 1.20: 1, 2.6: 1})(t)
    f = keys({0: 0, 0.80: 0, 1.50: 1.05, 1.64: 0.96, 1.80: 1, 2.6: 1})(t)
    p.move("pelvis", (0, 0.05 * k - 0.46 * d - 0.12 * f, -0.06 * k + 0.10 * f))
    p.turn("pelvis", x=-6 * k + 34 * f, y=8 * f)
    p.spread(SPINE, x=-20 * k + 12 * d * (1 - f) + 76 * f, z=5 * f)
    p.turn("Head", x=-18 * k + 20 * d * (1 - f) + 22 * f, y=16 * f)
    p.turn("halo", x=-8 * k + 14 * f, z=-34 * f)
    m = keys({0: 0.1, 0.10: 1.1, 0.80: 1.0, 1.4: 0.45, 2.6: 0.35})(t)
    sing(p, lambda i: m * (0.75 + 0.25 * math.sin(i * 2.1)))
    ch = p.at("spine_03")
    u = keys({0: 0, 0.12: 1, 0.60: 0.9, 1.0: 0, 2.6: 0})(t)
    for s, x in (("l", 1), ("r", -1)):
        a = ch + (LOW * (1 - u) + (HIGH + [0, 0.06, -0.10]) * u) * [x, 1, 1]
        b = np.array([ch[0] + x * 0.26, max(ch[1] - 0.52, 0.10), ch[2] + (0.16 if x > 0 else 0.02)])
        G.hands(p, s, a * (1 - f) + b * f, curl=4 + 24 * k + 12 * f, spread=7, elbow=(1.0, 0.0, -0.5))
        Q.point(p, B, s, norm(np.array([0.35 * (1 - f) + 0.1 * f, 0.35 * (1 - f) + 0.7 * u - 0.7 * f, 0.8])) * [x, 1, 1], 0.85, x * 55 * (1 - 0.2 * f))
    pray(p, 0.3 * k + 0.35 * f)
    for i in range(Q.HEMS):
        a = math.radians(30 + i * 60)
        p.aim("robe%d" % i, euler(0, 8 * f, 0))
        Q.tilt(p, "robe%d" % i, (math.cos(a), 0, -math.sin(a)), -26 * d)
    for i in range(4):
        p.aim("cope%d" % i, euler(10 * d + 34 * f))
    writhe(p, t * 8, 1.6 * k + 0.3, 0.10 * d)


def clips(sk):
    c = lambda n, L, f, loop=False, s=SPR: Clip("ChoirProphet_" + n, sk, L, f, loop=loop, springs=s)
    return [c("Idle", 6.0, idle, True), c("Run", 1.6, run, True), c("Brace", 1.2, brace, True), c("Cast", 1.6, cast), c("HitReact", 0.6, hit), c("Death", 2.6, death, False, {"halo": SPR["halo"]})]
