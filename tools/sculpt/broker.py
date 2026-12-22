"""The Broker: sold Harrow's supplies twice, and dressed for it. A very large man in a floor-length fur,
under a stovepipe hat with the prices still on it, behind a gilt mask of his own smile. He carries the
strongroom with him, chained across his shoulders: a safe with a wheel on its door. In one hand a
brass-mouthed hand cannon; the other is never far from a coin."""
import math

import numpy as np

import paint as M
import people as H
import soldier as S
import torchman as TM
from anim import Clip, keys
from build import Part
from people import ELB, FIST, FIST_L, HEAD, HIP, KNE, SHO, WRI
from runner import garment
from sdf import Ball, Box, Cone, F, Half, Plate, Ring, Rod, Union, curve, euler, fbm, frame, mix, noise, norm, ridge, smooth, tube

SAFE = np.array([0, 1.270, -0.420])
SW, SH, SD = 0.520, 0.600, 0.360                       # width, height, depth
HINGE = SAFE + [SW / 2 - 0.02, 0, -SD / 2]
POLE = [np.array(q) for q in ((-0.200, 1.50, -0.33), (-0.205, 1.93, -0.32), (-0.190, 2.13, -0.10), (-0.170, 2.12, 0.18))]
LAMP = POLE[-1] + [0, -0.20, 0.0]
COIN = np.array([0.0, 0, 0]) + FIST_L + [0.045, 0.040, 0.030]
MUZ = FIST + [0, 0.050, 0.500]


def skeleton():
    return H.skeleton(True, extra=[("cannon", "hand_r", FIST, FIST + [0, 0, 0.3]), ("muzzle", "cannon", MUZ, MUZ + [0, 0, 0.1]), ("coin", "hand_l", COIN, COIN + [0, 0.05, 0]), ("bottle", "hand_l", FIST_L, FIST_L + [0, 0, 0.1]),
                                   ("safe", "spine_03", (0, 1.40, -0.20), SAFE), ("door", "safe", HINGE, HINGE - [0.2, 0, 0]), ("lamp", "safe", POLE[-1], LAMP), ("chain", "spine_01", (0, 1.13, 0.300), (0, 1.04, 0.310)), ("belly", "spine_01", (0, 1.10, 0.02), (0, 1.09, 0.26))])


BELLY = [Ball((0, 1.105, 0.055), (0.268, 0.240, 0.228)), (Ball((0, 1.330, 0.000), (0.215, 0.205, 0.165)), 0.10), (Ball((0, 0.960, 0.020), (0.225, 0.140, 0.190)), 0.10)]


def waistcoat():
    b = Union(BELLY, 0.08)

    def folds(P):          # strained across the buttons
        q = np.abs(P[:, 0])
        s = np.cos((P[:, 1] - 1.10) * 2 * math.pi / 0.062 + q * 9) * smooth(0.20, 0.02, q) * (P[:, 2] > 0.1) * 0.0045
        return (s + (fbm(P, 9, 3) - 0.5) * 0.010).astype(F)

    def keep(P):
        v = np.where(P[:, 2] > 0, (P[:, 1] - 1.34) * 0.50 - np.abs(P[:, 0]), -1)
        return np.maximum.reduce([v, P[:, 1] - 1.50, 0.905 + 0.35 * np.abs(P[:, 0]) - P[:, 1]]).astype(F)
    return garment(b.disp(folds, 0.012), keep, 0.012)


def brocade(c):
    M.cloth("4a1518", var=0.3, fade="7a3a36", rough=0.55, dust=0.12)(c)
    P = c.P
    v = np.abs(np.sin(P[:, 0] * 62) * np.sin(P[:, 1] * 44 + np.sin(P[:, 0] * 31) * 1.2))
    c.col = mix(c.col, M.rgb("a5803a"), smooth(0.72, 0.80, v) * 0.85)
    c.col = mix(c.col, M.rgb("a5803a"), smooth(0.20, 0.14, v) * smooth(0.06, 0.12, v) * 0.6)


def buttons():
    k = []
    b = Union(BELLY, 0.08)
    for i in range(7):
        y = 1.300 - 0.058 * i
        z = 0.30
        while b.d(np.array([[0.0, y, z]], F))[0] > 0.002 and z > 0:
            z -= 0.002
        k += [Ball((0, y, z + 0.006), (0.0135, 0.0135, 0.008))]
    return Union(k)


def watch_chains():
    """Four of them, and only one is his."""
    k = []
    b = Union(BELLY, 0.08)
    for j, (x, dx, sag) in enumerate(((0.012, 0.175, 0.050), (-0.012, -0.180, 0.065), (0.012, 0.150, 0.095), (-0.012, -0.140, 0.110))):
        n = 24
        for i in range(n):
            t = i / (n - 1)
            px, y = x + dx * t, 1.175 - 0.02 * (j // 2) - sag * math.sin(math.pi * t * 0.92) - 0.01 * t
            z = 0.32
            while b.d(np.array([[px, y, z]], F))[0] > 0.006 and z > 0:
                z -= 0.002
            k.append(Ring((px, y, z), (0, 0.4, 1) if i % 2 else (0.3, 1, 0), 0.0078, 0.0024))
    return Union(k)


def coat():
    """Fur outside, hanging open round the belly."""
    k = [Ball((0, 1.330, -0.020), (0.262, 0.235, 0.190)), (Ball((0, 1.080, 0.010), (0.318, 0.270, 0.262)), 0.08), (Cone((0, 1.02, -0.01), (0, 0.20, -0.050), 0.290, 0.385, (1.04, 0.92)), 0.08)]
    k += [(Cone((-0.19, 1.480, -0.040), (0.19, 1.480, -0.040), 0.105, 0.105, (1, 0.95)), 0.06)]

    def folds(P):
        a = np.arctan2(P[:, 0], P[:, 2] + 0.03)
        low = smooth(1.05, 0.6, P[:, 1])
        fur = ridge(P, 15, 3, s=(1.2, 0.35, 1.2), off=4) ** 2 * 0.026 + (np.cos(P[:, 1] * 2 * math.pi / 0.155 + noise(P, 5) * 2.0) * 0.5) * 0.013
        return (np.cos(a * 7 + noise(P, 2.4) * 4) * 0.026 * low + fur - 0.012).astype(F)

    def keep(P):
        hem = 0.260 + H.ragged(P, 0.13, off=5) - P[:, 1]
        front = np.where(P[:, 2] > 0.0, 0.115 + 0.05 * smooth(1.3, 1.1, P[:, 1]) + 0.05 * smooth(0.9, 0.3, P[:, 1]) + H.ragged(P, 0.05, off=2) - np.abs(P[:, 0]), -1.0)
        neck = 0.110 - np.hypot(P[:, 0], P[:, 2] + 0.034) + np.where(P[:, 1] < 1.46, -1, 0)
        arm = 0.112 - np.linalg.norm((np.abs(P * [1, 0, 0]) + P * [0, 1, 1] - F(SHO + [0.055, -0.02, 0])).astype(F), axis=1)
        return np.maximum.reduce([hem, front, neck, arm]).astype(F)
    return garment(Union(k, 0.05).disp(folds, 0.055), keep, 0.022)


def fur_paint(col="463326", tip="9c8260"):
    def f(c):
        P = c.P
        n = ridge(P, 60, 3, s=(1, 0.22, 1), off=5)
        big = fbm(P, 5, 3, off=3)
        c.col = (M.rgb(col) * (0.55 + 0.9 * n)[:, None]).astype(F)
        c.col = mix(c.col, M.rgb(tip), smooth(0.55, 0.95, n) * (0.25 + 0.6 * big))
        c.col = mix(c.col, M.rgb("1d1510"), np.clip(c.cavity * 0.9 + (1 - c.ao) * 0.7, 0, 1) * 0.8)
        band = smooth(0.35, 0.75, 0.5 + 0.5 * np.cos(P[:, 1] * 2 * math.pi / 0.155 + noise(P, 5) * 2.0))
        c.col = mix(c.col, c.col * F([0.62, 0.58, 0.56]), 1 - band)
        c.rough[:] = 0.93
        M.finish(c, 0.25, top=0.5)
    return f


def sleeve():
    k = [Cone(SHO + [-0.05, 0, 0], ELB, 0.128, 0.100), (Ball(SHO + [0.01, 0.0, 0], (0.130, 0.128, 0.132)), 0.04), (Cone(ELB, WRI + [-0.055, 0, 0], 0.100, 0.088), 0.03)]
    return Union(k, 0.04).disp(lambda P: (ridge(P, 15, 3, s=(0.35, 1.2, 1.2), off=7) ** 2 * 0.026 + np.cos(P[:, 0] * 2 * math.pi / 0.14 + noise(P, 5) * 2) * 0.007 - 0.010).astype(F), 0.035).cut(Cone(WRI + [-0.09, 0, 0], WRI + [0.05, 0, 0], 0.056, 0.064))


def tufts(pts, seed, n, L=(0.05, 0.10), r=0.022, down=0.6):
    """Long guard hairs in clumps, standing out from a line of points with their directions."""
    g = np.random.default_rng(seed)
    k = []
    for _ in range(n):
        c, rad, ax = pts[g.integers(len(pts))]
        a = g.uniform(0, 2 * math.pi)
        u = norm(np.cross(ax, (0.31, 0.9, 0.2)))
        w = np.cross(ax, u)
        o = u * math.cos(a) + w * math.sin(a)
        p = c + o * rad * 0.88
        q = p + (o + [0, -down * g.uniform(0.3, 1.2), 0] + ax * g.uniform(-0.5, 0.5)) * g.uniform(*L)
        k.append(tube([p, (p + q) / 2 + o * 0.012, q], [r, r * 0.8, 0.002], n=5, flat=(1.0, 0.55), z=o))
    return k


def collar():
    """A whole animal round the neck, give or take."""
    pts, k = [], []
    n = 26
    for i in range(n):
        a = math.radians(38 + (322 - 38) * i / (n - 1))
        c = np.array([0.172 * math.sin(a), 1.530 - 0.115 * smooth(-0.2, 1.0, math.cos(a)), 0.140 * math.cos(a) - 0.035])
        b = math.radians(38 + (322 - 38) * (i + 1) / (n - 1))
        ax = norm(np.array([math.sin(b) - math.sin(a), 0, math.cos(b) - math.cos(a)]))
        pts.append((c, 0.076, ax))
        k.append((Ball(c, 0.076), 0.03))
    k = [k[0][0]] + k[1:]
    body = Union(k, 0.03).disp(lambda P: ridge(P, 26, 2, off=3) ** 2 * 0.020 - 0.006, 0.02)
    return Union([body] + [(t, 0.012) for t in tufts(pts, 4, 150)], 0.012)


def cuff():
    c = WRI + [-0.075, 0, 0]
    pts = [(c + [x, 0, 0], 0.092, np.array([1.0, 0, 0])) for x in (-0.03, 0.0, 0.03)]
    b = Rod(c - [0.045, 0, 0], c + [0.045, 0, 0], 0.096, 0.030).cut(Rod(c - [0.1, 0, 0], c + [0.1, 0, 0], 0.056, 0.002))
    return Union([b.disp(lambda P: ridge(P, 26, 2, off=3) ** 2 * 0.018 - 0.004, 0.018)] + [(t, 0.012) for t in tufts(pts, 9, 40, (0.04, 0.075), 0.018, 0.3)], 0.01)


# --- the face and the hat ---------------------------------------------------------------------------

def mask():
    """His own face, better, in gilt: full cheeks, small nose, and all the teeth."""
    at = lambda *p: HEAD + np.array(p, float)
    k = [Ball(at(0, -0.006, 0.006), (0.104, 0.136, 0.116)), (Ball(at(0, -0.090, 0.040), (0.090, 0.062, 0.078)), 0.04), (Ball(at(0, -0.110, 0.092), (0.036, 0.028, 0.026)), 0.02)]
    for s in (1, -1):
        k += [(Ball(at(s * 0.056, -0.034, 0.090), (0.038, 0.033, 0.032)), 0.018), (tube([at(s * 0.012, 0.044, 0.120), at(s * 0.042, 0.060, 0.110), at(s * 0.078, 0.044, 0.078)], [0.010, 0.012, 0.007], n=10), 0.010)]
        k += [(Cone(at(s * 0.100, 0.0, 0.0), at(s * 0.112, 0.012, -0.012), 0.024, 0.016), 0.01)]
    k += [(Cone(at(0, 0.034, 0.112), at(0, -0.014, 0.136), 0.010, 0.017), 0.012), (Ball(at(0, -0.016, 0.136), (0.021, 0.014, 0.015)), 0.008)]
    h = Union(k, 0.03)
    for s in (1, -1):
        h = h.cut(tube([at(s * 0.018, 0.020, 0.124), at(s * 0.040, 0.028, 0.116), at(s * 0.066, 0.016, 0.098)], [0.0045, 0.0085, 0.003], n=10), 0.004)
    grin = tube([at(-0.074, -0.040, 0.104), at(-0.046, -0.068, 0.124), at(0, -0.078, 0.134), at(0.046, -0.068, 0.124), at(0.074, -0.040, 0.104)], [0.003, 0.013, 0.017, 0.013, 0.003], n=20)
    h = h.cut(grin, 0.004).cut(Half(HEAD + [0, 0, -0.018], (0, 0, 1)), 0.004)
    for s in (1, -1):     # the crease from nose to mouth, tooled in
        h = h.cut(tube([at(s * 0.026, -0.018, 0.132), at(s * 0.052, -0.044, 0.124), at(s * 0.082, -0.046, 0.100)], 0.0032, n=10), 0.003)
    return h


def teeth():
    k = []
    for i in range(11):
        x = (i - 5) * 0.0122
        k.append(Box(HEAD + [x, -0.075 + 0.0062 * (abs(i - 5) / 5) ** 2 * 5.2, 0.122 - 0.022 * (abs(i - 5) / 5) ** 2], (0.0112, 0.026, 0.010), 0.003, euler(0, x * 420)))
    return Union(k)


def gilt(c):
    """Leaf over brass: worn through where it has been handled, green in the corners."""
    M.metal("c9963c", rough=0.34, edge="ffe09a", m=0.65, dust=0.04)(c)
    n = fbm(c.P, 24, 3)
    c.col = mix(c.col, M.rgb("4b2c18"), np.clip(c.cavity * 0.9 + (1 - c.ao) * 0.55, 0, 1) * 0.8)
    c.col = mix(c.col, M.rgb("7a5a34"), smooth(0.60, 0.72, n) * 0.5)
    c.rough = (c.rough + smooth(0.6, 0.72, n) * 0.25).astype(F)


HATC = HEAD + [0, 0.082, -0.012]
HATR = euler(-7, 0, 5)


def hat():
    """Tall, dented once, brushed since."""
    c, Rr = HATC, HATR
    up = Rr @ np.array([0, 1.0, 0])

    def brim(P):
        q = (P - F(c)) @ F(Rr)
        return ((np.abs(q[:, 0]) / 0.17) ** 2 * 0.030 - 0.010 + (fbm(P, 7, 2) - 0.5) * 0.010).astype(F)
    b = Rod(c - up * 0.008, c + up * 0.008, 0.176, 0.005).disp(brim, 0.036)
    k = [b, (Rod(c, c + up * 0.250, 0.108, 0.010, 0.124), 0.016)]
    h = Union(k, 0.01).disp(lambda P: (noise(P, 14, off=2) - 0.5) * 0.010 - 0.010 * smooth(0.075, 0.02, np.linalg.norm(P - F(c + Rr @ np.array([0.09, 0.17, 0.08])), axis=1)), 0.014)
    return h.cut(Ball(HEAD + [0, -0.010, -0.01], (0.103, 0.130, 0.112)))


def hat_paint(c):
    M.cloth("17171a", var=0.3, fade="4c4a4c", rough=0.42, dust=0.35, top=0.8)(c)
    q = (c.P - F(HATC)) @ F(HATR)
    b = smooth(0.066, 0.063, q[:, 1]) * smooth(0.010, 0.014, q[:, 1]) * (np.hypot(q[:, 0], q[:, 2]) < 0.135)
    c.col = mix(c.col, M.rgb("5e1a1c") * (0.8 + 0.4 * fbm(c.P, 40, 2))[:, None], b)


TAGS = []


def tag(p, d, face, s=1.0):
    """A price ticket on its string."""
    p, d = np.asarray(p, float), norm(d)
    Rr = frame(-d, face)
    c = p + d * 0.052 * s
    TAGS.append((c, Rr))
    return [Plate([(-0.017 * s, -0.026 * s), (0.017 * s, -0.026 * s), (0.017 * s, 0.018 * s), (0.008 * s, 0.028 * s), (-0.008 * s, 0.028 * s), (-0.017 * s, 0.018 * s)], 0.0035, c, Rr, e=0.0005), Rod(p, c - d * 0.024 * s, 0.0016, 0.0004)]


def tickets_hat():
    k = []
    for i, a in enumerate((-35, -8, 62)):
        o = HATR @ np.array([math.sin(math.radians(a)), 0, math.cos(math.radians(a))])
        k += tag(HATC + HATR @ np.array([0, 0.066, 0]) + o * 0.120, norm(np.array([0.10 * (i - 1), -1, 0]) + o * 0.24), o, 1.1)
    return Union(k)


def tickets_safe():
    k = []
    for p, d, f in (((0.262, 1.52, -0.30), (0.12, -1, 0), (1, 0, 0)), ((-0.262, 1.42, -0.46), (-0.12, -1, 0), (-1, 0, 0)), ((-0.10, 1.36, -0.645), (0.1, -1, -0.1), (0, 0, -1)), (LAMP + [0.045, -0.10, 0.02], (0.1, -1, 0), (0, 0, 1))):
        k += tag(p, d, f, 1.7)
    return Union(k)


def paper(c):
    c.col = (M.rgb("c9bd9c") * (0.75 + 0.4 * fbm(c.P, 30, 3))[:, None]).astype(F)
    s = np.zeros(len(c.P), F)
    for p, Rr in TAGS:
        q = (c.P - F(p)) @ F(Rr)
        near = np.linalg.norm(q, axis=1) < 0.05
        s = np.maximum(s, near * smooth(0.0014, 0.0008, np.abs((q[:, 1] + 0.004) % 0.012 - 0.006)) * (np.abs(q[:, 0]) < 0.012) * (np.abs(q[:, 1]) < 0.020))
    c.col = mix(c.col, M.rgb("5a1512"), s * 0.9)
    c.rough[:] = 0.9
    M.finish(c, 0.1)


# --- the safe ----------------------------------------------------------------------------------------

def safe():
    k = [Box(SAFE, (SW, SH, SD), 0.018, ch=0.012).cut(Box(SAFE + [0, 0, -SD / 2], (SW - 0.075, SH - 0.075, 0.24), 0.004), 0.002)]
    for x in (1, -1):
        for y in (1, -1):
            k.append(Box(SAFE + [x * (SW / 2 - 0.02), y * (SH / 2 - 0.02), 0.02], (0.060, 0.060, SD - 0.02), 0.010, ch=0.010))
            k.append(Rod(SAFE + [x * 0.18, y * 0.302 if y < 0 else 0.28, 0.08], SAFE + [x * 0.18, y * 0.345 if y < 0 else 0.29, 0.08], 0.032, 0.004))
    k += [Rod(HINGE + [0.012, y, 0.004], HINGE + [0.012, y + 0.085, 0.004], 0.017, 0.002) for y in (-0.22, 0.13)]
    k += [Box(SAFE + [0, -0.02, 0.200], (0.34, 0.42, 0.06), 0.02)]         # the pad against his back
    return Union(k, 0.003)


def door():
    """A foot thick, or it looks it: wheel, dial, bolts."""
    c = SAFE + [0, 0, -SD / 2 - 0.012]
    k = [Box(c, (SW - 0.085, SH - 0.085, 0.050), 0.008, ch=0.008), Box(c + [0, 0, 0.040], (SW - 0.14, SH - 0.14, 0.060), 0.006), Box(c + [0, 0, -0.026], (SW - 0.16, SH - 0.16, 0.012), 0.004, ch=0.004)]
    return Union(k, 0.002)


def door_brass():
    c = SAFE + [-0.055, -0.02, -SD / 2 - 0.048]
    k = [Rod(c + [0, 0, 0.02], c - [0, 0, 0.030], 0.030, 0.005), Ring(c - [0, 0, 0.034], (0, 0, 1), 0.088, 0.010)]
    for i in range(5):
        a = i * 2 * math.pi / 5 + 0.3
        d = np.array([math.cos(a), math.sin(a), 0])
        k += [Rod(c - [0, 0, 0.034], c + d * 0.118 - [0, 0, 0.034], 0.0075, 0.002), Ball(c + d * 0.122 - [0, 0, 0.034], 0.0135)]
    e = SAFE + [0.105, 0.075, -SD / 2 - 0.042]
    k += [Rod(e, e - [0, 0, 0.020], 0.034, 0.003), Rod(e - [0, 0, 0.018], e - [0, 0, 0.036], 0.016, 0.003)]
    k += [Plate([(-0.06, -0.016), (0.06, -0.016), (0.06, 0.016), (-0.06, 0.016)], 0.006, SAFE + [0, 0.190, -SD / 2 - 0.044], np.eye(3), e=0.001)]
    for y in (-0.18, 0.0, 0.18):         # the bolts, when it swings
        k.append(Rod(SAFE + [-SW / 2 + 0.055, y, -SD / 2 + 0.028], SAFE + [-SW / 2 + 0.030, y, -SD / 2 + 0.028], 0.014, 0.002))
    return Union(k)


def safe_paint(c):
    """Bottle green, with a gold line, chipped to iron."""
    M.painted("20382c", wear=0.85, steel="807a70", primer="3a2a22", rough=0.36, dust=0.3)(c)
    q = np.abs(c.P - F(SAFE))
    l = lambda d: smooth(0.0050, 0.0036, np.abs(d))
    side = (q[:, 0] > SW / 2 - 0.012)
    fr = side * np.clip(l(np.maximum(q[:, 1] - (SH / 2 - 0.085), q[:, 2] - (SD / 2 - 0.085))), 0, 1)
    dr = (c.P[:, 2] < SAFE[2] - SD / 2 - 0.010) * l(np.maximum(q[:, 0] - (SW / 2 - 0.095), q[:, 1] - (SH / 2 - 0.095)))
    c.col = mix(c.col, M.rgb("b18a42"), np.clip(fr + dr, 0, 1) * smooth(0.3, 0.42, fbm(c.P, 24, 3)))


def hoard():
    """What the door is for: bars, and somebody's necklace."""
    g = np.random.default_rng(3)
    k = []
    for y in range(4):
        for x in range(4):
            c = SAFE + [(x - 1.5) * 0.105 + (y % 2) * 0.02, -0.235 + 0.045 * y, -0.095 + g.uniform(-0.015, 0.015)]
            k.append(Box(c, (0.094, 0.040, 0.150), 0.006, euler(0, g.uniform(-8, 8)), ch=0.008))
    k += [Box(SAFE + [0, -0.045, -0.06], (SW - 0.09, 0.010, 0.20), 0.002)]
    for i in range(9):
        c = SAFE + [g.uniform(-0.19, 0.19), g.uniform(-0.02, 0.0), g.uniform(-0.13, -0.05)]
        k.append(Rod(c, c + [0, g.uniform(0.05, 0.15), 0], g.uniform(0.018, 0.034), 0.004))
    return Union(k)


def chains():
    """Ship's chain over both shoulders and under the arms, meeting on a padlock."""
    k = []
    for s in (1, -1):
        pts = curve([(s * 0.150, 1.500, -0.215), (s * 0.150, 1.580, -0.060), (s * 0.150, 1.500, 0.120), (s * 0.120, 1.360, 0.205), (s * 0.045, 1.275, 0.250)], 13)
        for i, p in enumerate(pts):
            d = norm(np.array(pts[min(i + 1, 13)]) - pts[max(i - 1, 0)])
            u = norm(np.cross(d, (s, 0.4, 0)))
            n = u if i % 2 else np.cross(d, u)
            k.append(Ring(p, n, 0.0215, 0.0072, 1.0, (1.0, 1.35) if True else 1))
    return Union(k)


def padlock():
    c = np.array([0, 1.225, 0.268])
    return Union([Box(c, (0.070, 0.062, 0.030), 0.008, ch=0.006), Ring(c + [0, 0.040, 0], (0, 0, 1), 0.024, 0.0075), Rod(c + [0, -0.004, 0.012], c + [0, -0.004, 0.019], 0.010, 0.001)])


def top_load():
    """A rolled carpet on top, roped down, a kettle and a trumpet with it."""
    y = SAFE[1] + SH / 2 + 0.085
    a, b = np.array([-0.40, y, -0.40]), np.array([0.40, y + 0.02, -0.38])
    return Rod(a, b, 0.088, 0.012).disp(lambda P: (np.sin(np.hypot(P[:, 1] - y - 0.01, P[:, 2] + 0.39) * 330) * 0.004 * (np.abs(P[:, 0]) > 0.385) + (fbm(P, 9, 3) - 0.5) * 0.014).astype(F), 0.012)


def carpet(c):
    M.cloth("5a2420", var=0.35, fade="8d5a48", rough=0.95, dust=0.5)(c)
    P = c.P
    a = np.arctan2(P[:, 1] - 1.66, P[:, 2] + 0.39)
    v = np.abs(((P[:, 0] * 11) % 1) - 0.5) + np.abs(((a * 1.3) % 1) - 0.5)
    c.col = mix(c.col, M.rgb("b39455"), smooth(0.10, 0.06, np.abs(v - 0.42)) * 0.75)
    c.col = mix(c.col, M.rgb("23374a"), smooth(0.22, 0.18, v) * 0.8)
    c.col = mix(c.col, M.rgb("b39455"), smooth(0.012, 0.008, np.abs(np.abs(P[:, 0]) - 0.335)))


def ropes():
    y = SAFE[1] + SH / 2 + 0.085
    k = []
    for x in (-0.20, 0.20):
        k += [Ring((x, y, -0.39), (1, 0, 0), 0.094, 0.010), Ring((x + 0.022, y, -0.39), (1, 0, 0), 0.094, 0.010)]
    return Union(k)


def pole():
    k = [tube(POLE, [0.016, 0.015, 0.012, 0.009], n=26), Ring(POLE[-1], (1, 0, 0), 0.013, 0.004)]
    k += [Box(SAFE + [-0.20, 0.18 - 0.20 * i, 0.10], (0.050, 0.030, 0.05), 0.004) for i in range(2)]
    return Union(k)


def lantern():
    c = LAMP
    k = [Rod(c + [0, 0.055, 0], c + [0, 0.080, 0], 0.052, 0.005, 0.030), Rod(c + [0, -0.075, 0], c + [0, -0.055, 0], 0.052, 0.005), Rod(c + [0, -0.088, 0], c + [0, -0.07, 0], 0.040, 0.004), Rod(c + [0, 0.078, 0], c + [0, 0.105, 0], 0.020, 0.003)]
    k += [tube([c + [-0.050, 0.04, 0], c + [-0.045, 0.125, 0], c + [0, 0.185, 0], c + [0.045, 0.125, 0], c + [0.050, 0.04, 0]], 0.0042, n=16)]
    for i in range(6):
        a = i * math.pi / 3
        o = np.array([math.cos(a), 0, math.sin(a)]) * 0.048
        k.append(Rod(c + o - [0, 0.06, 0], c + o + [0, 0.06, 0], 0.0036, 0.001))
    return Union(k)


# --- the cannon ---------------------------------------------------------------------------------------

def cannon_wood():
    f = FIST
    k = [tube([f + [0, 0.045, 0.20], f + [0, 0.032, 0.05], f + [0, 0.010, -0.050], f + [0, -0.045, -0.120], f + [0, -0.100, -0.150]], [0.030, 0.036, 0.030, 0.027, 0.034], n=22, flat=(0.80, 1.15), z=(0, 1, 0))]
    return Union(k)


def cannon_brass():
    f = FIST
    a = f + [0, 0.066, -0.02]
    z = np.array([0, 0, 1.0])
    k = [Rod(a, a + z * 0.42, 0.034, 0.004, 0.030), (Cone(a + z * 0.38, a + z * 0.52, 0.031, 0.076), 0.02)]
    k = [Union(k, 0.01).cut(Cone(a + z * 0.385, a + z * 0.535, 0.014, 0.070), 0.002), Ring(a + z * 0.518, z, 0.073, 0.0075)]
    k += [Ring(a + z * q, z, 0.034, 0.0065) for q in (0.02, 0.15, 0.30)]
    k += [Ball(f + [0, -0.104, -0.152], (0.034, 0.026, 0.040)), Rod(a + [-0.034, 0, 0.010], a + [-0.052, 0, 0.010], 0.019, 0.003), tube([a + [-0.044, 0.004, 0.010], a + [-0.044, 0.045, -0.012], a + [-0.044, 0.058, 0.018]], [0.010, 0.009, 0.005], n=8)]
    k += [tube([f + [0, 0.020, 0.070], f + [0, -0.030, 0.060], f + [0, -0.036, 0.018], f + [0, -0.006, -0.006]], 0.0055, n=12)]
    return Union(k)


def parts():
    TAGS.clear()
    dark = M.cloth("242225", var=0.4, fade="5c5650", dust=0.6)
    k = H.base({"trousers": dark, "jacket": dark, "glove": M.leather("5d2a1c", dust=0.05, top=0, rough=0.45), "boot": M.leather("1c1614", dust=0.4, rough=0.3)}, 0.7, ("trousers", "jacket", "glove", "boot", "boot_hard"), slim=True)
    k["trousers"].node = k["trousers"].node.grow(0.022)
    co, inside = coat()
    wc, wc_in = waistcoat()
    gold = M.metal("a07830", rough=0.25, edge="e8c67c", dust=0.05)
    iron = M.metal("4b4845", rough=0.45, edge="a09a90", dust=0.2)
    fur, pale = fur_paint(), fur_paint("6e5a44", "c9b48e")
    arm = ["spine_03", "clavicle_l", "upperarm_l", "lowerarm_l"]
    g, r = TM.bottle_at(FIST_L + [0, 0, 0.0], (0, 0, 1), 1.0)

    def lined(c):
        fur(c)
        i = inside(c.P, None).astype(F)
        c.col = mix(c.col, M.rgb("511c1e") * (0.7 + 0.6 * fbm(c.P, 14, 3))[:, None], i * 0.95)

    def ring_part():
        q = []
        for n, w in ((0, 0.030), (1, 0.008), (2, -0.015)):
            q.append(Ring(WRI + [0.098, -0.012, w], (1, 0, 0), 0.0125, 0.0045, 1.4))
        return Union(q)
    return list(k.values()) + [
        Part("waistcoat", wc, brocade, ["pelvis", "spine_01", "spine_02", "spine_03", "belly"], 0.0058, 2300, detail=S.weave, soft=0.07, hide=False, drop=wc_in, uv=1.1),
        Part("buttons", buttons(), gold, ["belly", "spine_02"], 0.0030, 500, soft=0.05, hide=False),
        Part("watch", watch_chains(), gold, ["belly", "chain"], 0.0022, 2400, soft=0.03, hide=False),
        Part("coat", co, lined, ["spine_01", "spine_02", "spine_03", "pelvis", "clavicle_l", "clavicle_r"] + H.TAIL_BONES, 0.0085, 7600, soft=0.055, hide=False, uv=0.9),
        Part("sleeve_fur", sleeve(), fur, arm, 0.0075, 1500, mirror=True, soft=0.04, hide=False),
        Part("collar", collar(), pale, ["spine_03", "neck_01"], 0.0062, 4200, soft=0.05, hide=False, uv=0.9),
        Part("cuff", cuff(), pale, "lowerarm_l", 0.0052, 1300, mirror=True, hide=False, uv=0.9),
        Part("head", H.skull_cap(), M.cloth("1a1618", var=0.3), ["neck_01", "Head"], 0.005, 500, soft=0.03),
        Part("mask", mask(), gilt, "Head", 0.0028, 2800, uv=1.5, hide=False),
        Part("teeth", teeth(), M.metal("d8cba6", rough=0.2, edge="fff4d8", m=0.2, dust=0.0), "Head", 0.0022, 360, hide=False),
        Part("hat", hat(), hat_paint, "Head", 0.0042, 1900, detail=S.weave, uv=1.1, hide=False),
        Part("tickets_hat", tickets_hat(), paper, "Head", 0.0020, 420, uv=1.4, hide=False),
        Part("safe", safe(), safe_paint, "safe", 0.0058, 2600, uv=0.9, hide=False),
        Part("door", door(), safe_paint, "door", 0.0055, 900, uv=0.9, hide=False),
        Part("door_brass", door_brass(), gold, "door", 0.0040, 1700, hide=False),
        Part("hoard", hoard(), gold, "safe", 0.0050, 1700, hide=False),
        Part("chains", chains(), iron, ["spine_03", "spine_02", "belly"], 0.0036, 2800, soft=0.04, hide=False),
        Part("padlock", padlock(), gold, "belly", 0.0032, 420, hide=False),
        Part("carpet", top_load(), carpet, "safe", 0.0062, 1500, hide=False),
        Part("ropes", ropes(), M.cloth("8a7650", var=0.4), "safe", 0.0042, 700, hide=False),
        Part("pole", pole(), iron, "safe", 0.0042, 700, hide=False),
        Part("lantern", lantern(), gold, "lamp", 0.0030, 1300, hide=False),
        Part("flame", Rod(LAMP - [0, 0.052, 0], LAMP + [0, 0.052, 0], 0.040, 0.010), M.glowing("e0a050", 2, 0.75), "lamp", 0.0040, 200, hide=False),
        Part("tickets_safe", tickets_safe(), paper, ["safe", "lamp"], 0.0026, 500, soft=0.001, uv=1.2, hide=False),
        Part("cannon_wood", cannon_wood(), M.leather("4a2414", rough=0.35, dust=0.05), "cannon", 0.0032, 700, uv=1.2, hide=False),
        Part("cannon", cannon_brass(), gilt, "cannon", 0.0032, 2200, uv=1.2, hide=False),
        Part("coin", Rod(COIN - [0, 0.0016, 0], COIN + [0, 0.0016, 0], 0.0210, 0.001), gold, "coin", 0.0022, 90, hide=False),
        Part("rings", ring_part(), gold, "hand_l", 0.0022, 400, hide=False),
        Part("bottle", g, TM.glass, "bottle", 0.0030, 420, hide=False), Part("rag", r, M.cloth("9a8a6a", var=0.4), "bottle", 0.0028, 200, hide=False),
    ]


# --- movement -------------------------------------------------------------------------------------------

SPR = dict(H.TAIL_SPR)
SPR.update({"lamp": (55, 2.6, 1.0), "chain": (90, 5, 1.0), "belly": (220, 11, 0.8), "safe": (420, 16, 0.6), "tail0": (90, 8, 0.4), "tail1": (90, 8, 0.4), "tail4": (90, 8, 0.4), "tail5": (90, 8, 0.4)})
FL, FR = (0.185, 0.075), (-0.190, -0.070)
CARRY = (np.array([-0.350, -0.290, 0.150]), np.array([0.12, -0.42, 0.90]), np.array([-0.55, -0.75, -0.30]))
PALM = np.array([0.250, -0.130, 0.330])


def body(p, drop=0.060):
    p.move("pelvis", (0, -drop, 0))
    p.turn("pelvis", x=-3, y=-6)
    p.spread(H.SP, x=5, y=4)
    p.turn("Head", x=3)


def stowed(p):
    H.stow(p, "bottle", p.at("spine_02") + [0, 0.02, -0.02])


def away(p):
    H.stow(p, "coin", p.at("spine_02") + [0, 0.02, -0.02])


def lamp_down(p):
    """The lantern hangs plumb."""
    p.aim("lamp", np.eye(3))


def idle(t, p):
    """Tosses a coin, looks at which side he wants, pockets nothing."""
    L = 5.2
    w = 2 * math.pi * t / L
    b = math.sin(2 * w)
    body(p, 0.060 + 0.007 * b)
    p.move("pelvis", (0.030 * math.sin(w), 0, 0))
    p.spread(H.SP, x=1.8 * b, z=2.5 * math.sin(w))
    p.turn("belly", x=-3 * b)
    fly = np.clip((t - 1.20) / 0.70, 0, 1)
    dip = keys({0: 0, 0.95: 0, 1.12: -1, 1.22: 1.1, 1.45: 0, 1.88: 0, 1.95: -0.6, 2.15: 0}, L)(t)
    see = keys({0: 0, 2.2: 0, 2.5: 1, 3.3: 1, 3.7: 0}, L)(t)
    p.turn("Head", x=-14 * math.sin(math.pi * fly) + 14 * see, y=10 * math.sin(math.pi * fly) + 16 * see + 6 * math.sin(w), z=8 * see)
    H.feet(p, FL, FR, 22, -26)
    H.hold(p, CARRY[0] + [0, 0.006 * b, 0], CARRY[1], CARRY[2], pole=(-1, -0.2, -0.6))
    H.free(p, "l", PALM + np.array([0, 0.045 * dip + 0.06 * see + 0.006 * b, -0.02 * see]), (-0.35, 0.10 + 0.35 * see, 0.9), (0, 1, 0.1 - 0.5 * see), 30, pole=(1, -0.8, -0.4))
    if 0 < fly < 1:
        i = p.i("coin")
        p.move("coin", p.G[p.sk.parent[i]].T @ np.array([0, 0.62 * 4 * fly * (1 - fly) + 0.02, 0.0]))
        p.turn("coin", x=1440 * fly)
    H.tails(p)
    stowed(p)


T_RUN = 0.64


def run(t, p):
    """Faster than he should be, and all of it moving."""
    w, b = H.gait(t, p, T_RUN, lean=8, crouch=0.085, twist=13, high=0.80, bob=0.048, wide=0.135, head=-12, roll=9)
    sw = math.sin(w)
    H.hold(p, (-0.360, -0.220 + 0.03 * b, 0.130 - 0.12 * sw), (0.10, 0.35 + 0.1 * b, 0.93), (-0.6, -0.72, 0.2), pole=(-1, -0.3, -0.7))
    H.free(p, "l", (0.360, -0.160 + 0.03 * b, 0.110 + 0.16 * sw), (0.05, 0.1, 1.0), (-0.9, -0.4, 0), 50, pole=(1, -0.4, -0.8))
    p.turn("belly", x=9 * math.cos(2 * w + 2.4), y=7 * math.sin(w - 0.5))
    H.tails(p, 0.9)
    stowed(p)
    away(p)


AIM = (np.array([-0.130, 0.070, 0.520]), np.array([0.02, 0.0, 1.0]), np.array([-0.35, -0.93, 0.0]))


def stance(p, k=1.0, kick=0.0):
    """Side on, one arm out, the other tucked behind like a duellist."""
    p.move("pelvis", (0, -0.03 * k, -0.02 * k - 0.07 * kick))
    p.turn("pelvis", y=30 * k)
    p.spread(H.SP, y=12 * k, x=-3 * k - 12 * kick)
    p.turn("Head", y=-40 * k, x=-2 * k - 4 * kick)
    q = CARRY[0] * (1 - k) + AIM[0] * k + np.array([-0.02, 0.10, -0.15]) * kick
    H.hold(p, q, norm(CARRY[1] * (1 - k) + (AIM[1] + [0, 0.75 * kick, 0]) * k), norm(CARRY[2] * (1 - k) + (AIM[2] + [0, 0, 0.75 * kick]) * k), pole=(-1, -0.5, -0.3))
    H.free(p, "l", PALM * (1 - k) + np.array([0.270, -0.330, -0.130]) * k, norm(np.array([-0.35, 0.10, 0.9]) * (1 - k) + np.array([-0.75, -0.2, -0.5]) * k), norm(np.array([0, 1, 0.1]) * (1 - k) + np.array([0, 0, -1.0]) * k), 40, pole=(1, -0.3, -0.7))


def brace(t, p):
    b = math.sin(2 * math.pi * t / 1.2)
    body(p, 0.070)
    H.feet(p, (0.190, -0.120), (-0.150, 0.150), 60, 6)
    stance(p)
    p.move("pelvis", (0, 0.003 * b, 0))
    H.tails(p)
    stowed(p)
    away(p)


def shoot(t, p):
    k = keys({0: 0, 0.05: 1, 0.14: 0.85, 0.42: 0.12, 0.7: 0})(t)
    body(p, 0.070 + 0.03 * k)
    H.feet(p, (0.190, -0.120), (-0.150, 0.150), 60, 6)
    stance(p, 1.0, k)
    p.turn("belly", x=10 * k)
    H.tails(p)
    stowed(p)
    away(p)


def attack(t, p):
    """Takes it by the brass and brings the butt down. Lands at 0.44 s."""
    wd = keys({0: 0, 0.24: 1, 0.32: 1, 0.45: 0, 1.15: 0})(t)
    h = keys({0: 0, 0.32: 0, 0.44: 0.9, 0.54: 1, 0.74: 0.95, 1.15: 0})(t)
    body(p)
    p.move("pelvis", (0, 0.05 * wd - 0.12 * h, -0.09 * wd + 0.26 * h))
    p.turn("pelvis", y=-26 * wd + 32 * h, x=-5 * wd + 8 * h)
    p.spread(H.SP, y=-30 * wd + 34 * h, x=-20 * wd + 22 * h)
    p.turn("Head", y=44 * wd - 44 * h, x=12 * wd - 14 * h)
    go = keys({0: 0, 0.20: 0, 0.42: 1, 0.80: 1, 1.10: 0})(t)
    hop = keys({0: 0, 0.20: 0, 0.32: 1, 0.42: 0, 0.80: 0, 0.95: 0.6, 1.10: 0, 1.15: 0})(t)
    H.feet(p, (FL[0], FL[1] + 0.24 * go, 0.09 * hop), (FR[0], FR[1] + 0.05 * h, 0.02 * h), 14, -34 + 14 * h, pr=26 * h)
    r0 = CARRY[0]
    q = keys({0: r0, 0.24: [-0.340, 0.320, -0.120], 0.32: [-0.310, 0.360, -0.090], 0.38: [-0.260, 0.310, 0.260], 0.44: [-0.090, 0.010, 0.500], 0.52: [0.060, -0.280, 0.420], 0.72: [0.080, -0.300, 0.380], 1.15: r0})(t)
    pt = keys({0: CARRY[1], 0.24: [0.1, 0.75, 0.65], 0.32: [0.05, 0.95, 0.30], 0.38: [0.0, 0.9, 0.45], 0.44: [0.1, 0.55, 0.85], 0.52: [0.1, 0.15, 1.0], 0.72: [0.1, 0.10, 1.0], 1.15: CARRY[1]})(t)
    kn = keys({0: CARRY[2], 0.24: [-0.2, -0.6, 0.75], 0.32: [-0.1, -0.3, 0.95], 0.38: [0, -0.45, 0.9], 0.44: [0, -0.85, 0.55], 0.52: [0, -1, 0.15], 0.72: [0, -1, 0.1], 1.15: CARRY[2]})(t)
    H.hold(p, q, pt, kn, pole=(-1, -0.2, -0.3))
    m = max(wd, h)
    H.free(p, "l", PALM * (1 - m) + np.array([0.360, 0.02, 0.260]) * wd + np.array([0.360, -0.180, -0.100]) * h, (0.1, 0.1 + 0.5 * wd, 0.9), (-0.5, -0.7, 0.2), 34, pole=(1, -0.6, -0.5))
    p.turn("belly", x=14 * h * math.cos(t * 26) - 6 * wd)
    H.tails(p)
    stowed(p)
    away(p)


def throw(t, p):
    """From inside the coat, lit off the lantern, lobbed underarm like a tip. Lets go at 0.62 s."""
    rch = keys({0: 0, 0.16: 1, 0.24: 1, 0.36: 0, 1.3: 0})(t)
    wd = keys({0: 0, 0.24: 0, 0.44: 1, 0.62: 0, 1.3: 0})(t)
    rl = keys({0: 0, 0.46: 0, 0.62: 1, 0.86: 0.8, 1.3: 0})(t)
    body(p)
    p.move("pelvis", (0, -0.03 * wd - 0.03 * rl, -0.09 * wd + 0.16 * rl))
    p.turn("pelvis", y=26 * wd - 22 * rl)
    p.spread(H.SP, x=-4 * wd - 6 * rl, y=24 * wd - 24 * rl)
    p.turn("Head", y=-36 * wd + 30 * rl, x=8 * rch - 10 * rl)
    H.feet(p, (FL[0], FL[1]), (FR[0], FR[1] + 0.28 * keys({0: 0, 0.26: 0, 0.54: 1, 0.9: 1, 1.15: 0, 1.3: 0})(t), 0.08 * keys({0: 0, 0.26: 0, 0.40: 1, 0.54: 0, 0.9: 0, 1.02: 0.6, 1.15: 0, 1.3: 0})(t)), 22, -16)
    H.hold(p, CARRY[0] + np.array([-0.03, 0.06, -0.10]) * wd + np.array([-0.02, 0.05, -0.20]) * rl, CARRY[1], CARRY[2], pole=(-1, -0.2, -0.6))
    q = keys({0: PALM, 0.16: [0.110, -0.130, 0.215], 0.24: [0.110, -0.130, 0.225], 0.34: [0.330, -0.120, 0.260], 0.46: [0.330, -0.330, -0.220], 0.54: [0.260, -0.330, 0.180], 0.62: [0.170, 0.060, 0.520], 0.74: [0.170, 0.330, 0.430], 0.95: [0.220, 0.120, 0.400], 1.3: PALM})(t)
    f = keys({0: [-0.35, 0.1, 0.9], 0.16: [-0.9, -0.2, -0.1], 0.24: [-0.9, -0.2, -0.1], 0.34: [-0.2, 0.2, 1.0], 0.46: [0, -0.8, -0.6], 0.54: [0, -0.8, 0.6], 0.62: [0, 0.35, 0.95], 0.74: [0, 0.95, 0.3], 0.95: [-0.1, 0.8, 0.6], 1.3: [-0.35, 0.1, 0.9]})(t)
    pl = keys({0: [0, 1, 0.1], 0.16: [0.1, 0.1, -1], 0.24: [0.1, 0.1, -1], 0.34: [-0.6, 0.7, 0.0], 0.46: [0, -0.5, 0.85], 0.54: [0, 0.6, 0.8], 0.62: [0, 0.95, -0.3], 0.74: [0, 0.3, -0.95], 0.95: [0, 0.6, -0.8], 1.3: [0, 1, 0.1]})(t)
    H.free(p, "l", q, f, pl, 24 + 34 * keys({0: 0, 0.20: 0, 0.28: 1, 0.58: 1, 0.63: 0, 1.3: 0})(t), pole=(1, -0.6, -0.4))
    H.tails(p)
    if t < 0.21 or t > 0.615:
        stowed(p)
    away(p)


def hit(t, p):
    k = keys({0: 0, 0.07: 1, 0.20: 0.7, 0.42: 0.15, 0.55: 0})(t)
    late = keys({0: 0, 0.05: 0, 0.15: 1, 0.30: 0.3, 0.55: 0})(t)
    body(p)
    H.jolt(p, k * 0.7, late * 0.7)
    H.feet(p, FL, (FR[0], FR[1] - 0.12 * late, 0.04 * late), 22, -26)
    H.hold(p, CARRY[0] + np.array([-0.06, 0.08, 0]) * k, CARRY[1], CARRY[2], pole=(-1, -0.2, -0.6))
    H.free(p, "l", PALM + np.array([-0.06, 0.02, -0.06]) * late, (-0.6, 0.10, 0.7), (-0.3, -0.2, -0.9), 30, pole=(1, -0.8, -0.4))
    p.turn("belly", x=12 * math.sin(t * 30) * keys({0: 0, 0.05: 1, 0.55: 0})(t))
    H.tails(p)
    stowed(p)
    away(p)


def death(t, p):
    """The knees, then the face, then the safe; and the door falls open."""
    H.fall_front(t, p, 1, (0.46, 0.30), (-0.46, 0.20), (CARRY[1], CARRY[2]), lift=0.115)
    d = keys({0: 0, 0.80: 0, 0.92: 0.4, 1.20: 1.05, 1.32: 0.95, 1.45: 1, 1.8: 1})(t)
    p.turn("door", y=-112 * d)
    f = H.A.smooth01((t - 0.35) / 0.45)
    p.turn("belly", x=-26 * f)
    for i in range(H.TAILS):
        p.turn("tail%d" % i, x=(10 if i in (2, 3) else -4) * f)
    p.turn("Head", x=-16 * f)
    stowed(p)
    away(p)


def clips(sk):
    fall = {"chain": SPR["chain"], "lamp": (80, 9, 1.0)}
    c = lambda n, L, f, loop=False, s=SPR: Clip("Broker_" + n, sk, L, f, loop=loop, springs=s)
    return [c("Idle", 5.2, idle, True), c("Run", T_RUN, run, True), c("Brace", 1.2, brace, True), c("Shoot", 0.7, shoot), c("Attack", 1.15, attack), c("Throw", 1.3, throw), c("HitReact", 0.55, hit), c("Death", 1.8, death, False, fall)]
