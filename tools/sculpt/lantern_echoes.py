"""The Last Echo: the Source wears the people it has lost. One Lantern Company kit with nobody in it,
standing very straight. The helmet has been opened to let the light out, and on the bough behind it
hang the others it remembers."""
import math

import numpy as np

import breacher as BR
import infected as I
import medic as MD
import paint as M
import reaper as RP
import sharpshooter as SS
import soldier as S
import squad as Q
import trooper as T
from build import Part
from runner import shelf
from sdf import Ball, Box, Cone, F, Half, Plate, Ring, Rod, Union, curve, euler, fbm, frame, mix, noise, norm, ridge, smooth, tube

skeleton = S.skeleton
HEAD, SHO, ELB, WRI, HIP, KNE = S.HEAD, S.SHO, S.ELB, S.WRI, S.HIP, S.KNE
ROOT = np.array([0, 1.300, -0.205])
# where each of the others hangs, how it lies, and how big it is up there
HUNG = [(np.array([0.405, 1.640, -0.215]), euler(12, 26, -22), 0.80), (np.array([-0.400, 1.665, -0.225]), euler(10, -24, 20), 0.80), (np.array([0.265, 1.985, -0.235]), euler(8, 14, -13), 0.82), (np.array([-0.275, 1.960, -0.240]), euler(16, -16, 16), 0.82), (np.array([0.0, 2.150, -0.260]), euler(10, 0, 4), 0.86)]
LAMP = np.array([0.335, 1.400, 0.245])


def hang(node, i):
    c, X, s = HUNG[i]
    return node.at(c - s * (X @ HEAD), X, s)


def bough():
    """Grown up from between the shoulder plates, one limb to a helmet."""
    k = [tube([ROOT - [0, 0.16, -0.03], ROOT, ROOT + [0, 0.26, -0.075], ROOT + [0, 0.52, -0.09], HUNG[4][0] - [0, 0.09, 0.0]], [0.030, 0.058, 0.050, 0.036, 0.022], n=22)]
    for i, (h, b) in enumerate(((0.10, 0.20), (0.12, 0.20), (0.33, 0.16), (0.30, 0.16))):
        c = HUNG[i][0]
        a = ROOT + [0, h, -0.05]
        k.append((tube([a, a + [c[0] * 0.45, 0.01, -0.045], c + [c[0] * 0.05, -b, -0.05], c - [0, 0.07, 0.01]], [0.036, 0.029, 0.022, 0.018], n=18), 0.022))
        for j in range(3):          # twigs that found nobody
            q = a * (0.62 - 0.2 * j) + c * (0.38 + 0.2 * j) + np.array([0, -0.06 + 0.02 * j, -0.05])
            d = norm(np.array([c[0] * (0.6 + 0.4 * j), 0.8 - 0.6 * j, -0.9 + 0.5 * j]))
            k.append((tube([q, q + d * 0.07 + [0, 0.02, 0], q + d * 0.15], [0.013, 0.009, 0.002], n=7), 0.010))
    k.append((tube([ROOT + [0.02, 0.20, -0.04], (0.215, 1.655, -0.110), (0.300, 1.700, 0.090), LAMP + [0, 0.215, 0]], [0.026, 0.020, 0.015, 0.009], n=20), 0.018))
    for s in (1, -1):           # and round under the arms, holding on
        k.append((tube([ROOT + [s * 0.04, 0.02, 0.0], (s * 0.185, 1.330, -0.120), (s * 0.215, 1.255, 0.030), (s * 0.120, 1.215, 0.150), (s * 0.030, 1.265, 0.172)], [0.034, 0.028, 0.022, 0.015, 0.005], n=20), 0.016))
        k.append((tube([ROOT + [s * 0.04, 0.16, -0.02], (s * 0.125, 1.560, -0.110), (s * 0.110, 1.545, 0.060), (s * 0.055, 1.430, 0.150)], [0.028, 0.022, 0.017, 0.004], n=16), 0.014))
    return Union(k, 0.02).disp(lambda P: (ridge(P, 17, 3, off=4) ** 3 * 0.014 + (fbm(P, 34, 3) - 0.5) * 0.008).astype(F), 0.013)


BREAK = Union([Ball(HEAD + [0.012, 0.012, 0.150], (0.098, 0.082, 0.150), euler(0, 0, -14)), Ball(HEAD + [0.055, 0.095, 0.085], (0.055, 0.075, 0.080)), Ball(HEAD + [-0.050, -0.075, 0.140], (0.040, 0.050, 0.080))], 0.02).disp(lambda P: ((fbm(P, 22, 3) - 0.5) * 0.075).astype(F), 0.045)


def light():
    """What was left on inside."""
    c = HEAD + [0, 0.004, 0.012]
    k = [Ball(c, (0.056, 0.078, 0.060))]
    g = np.random.default_rng(6)
    for i in range(9):
        a = i * 2 * math.pi / 9
        d = norm(np.array([math.cos(a) * 0.8, math.sin(a), 0.75 + 0.3 * math.sin(i * 2.2)]))
        k.append((tube([c + d * 0.04, c + d * 0.095 + [0, 0.012, 0.01], c + d * g.uniform(0.125, 0.165) + [0, 0.035, 0.0]], [0.017, 0.010, 0.0016], n=9), 0.014))
    return Union(k, 0.012).disp(lambda P: (fbm(P, 40, 2) - 0.5) * 0.007, 0.004)


def light_paint(c):
    P = c.P
    r = np.linalg.norm(P - F(HEAD + [0, 0.004, 0.012]), axis=1)
    n = fbm(P, 28, 3)
    core = smooth(0.115, 0.060, r)
    c.col = mix(np.tile(M.rgb("1f6a5c"), (len(P), 1)).astype(F), M.rgb("d2fff2"), core * (0.55 + 0.5 * n))
    c.glow[:, 1] = np.clip(0.35 + 0.75 * core * (0.7 + 0.5 * n), 0, 1)
    c.rough[:] = 0.4


def inside():
    """The dark of an empty helmet."""
    return Ball(HEAD + [0, 0.012, -0.030], (0.098, 0.118, 0.098)).shell(-0.006, 0).cut(Half(HEAD + [0, 0, 0.035], (0, 0, 1)))


def ferns():
    """Shelves on the broken edge of the helmet and one shoulder."""
    sh = lambda p, u, o, r, t=0.009: shelf(np.asarray(p, float), norm(u), norm(o), r, t)
    k = [sh(HEAD + [0.095, 0.075, 0.050], (0.4, 1, 0.1), (1, 0.2, 0.5), 0.056), sh(HEAD + [0.060, 0.135, 0.030], (0.2, 1, 0.3), (0.5, 0.4, 0.8), 0.050), sh(HEAD + [0.112, 0.015, 0.030], (0.3, 1, 0.1), (1, 0.0, 0.4), 0.046), sh(HEAD + [-0.085, -0.060, 0.075], (-0.2, 1, 0.2), (-0.8, 0, 0.7), 0.040)]
    k += [S.tumour([HEAD + [0.040, 0.128, 0.050], HEAD + [0.085, 0.090, 0.055], HEAD + [0.108, 0.030, 0.035], HEAD + [0.100, -0.040, 0.040]], [0.018, 0.024, 0.022, 0.014], 7)]
    k += [sh(SHO + [0.02, 0.105, 0.035], (0.1, 1, 0.2), (0.5, 0.2, 0.9), 0.070), sh(SHO + [-0.045, 0.110, -0.040], (-0.1, 1, -0.1), (0.3, 0.3, -1), 0.074), sh(SHO + [0.070, 0.085, -0.010], (0.5, 1, 0), (1, 0.1, 0), 0.062)]
    return Union(k, 0.008)


def lantern():
    """The company's. It was never supposed to be that colour."""
    c = LAMP
    k = [Cone(c + [0, 0.066, 0], c + [0, 0.112, 0], 0.064, 0.026), Rod(c + [0, 0.105, 0], c + [0, 0.130, 0], 0.024, 0.004), Rod(c - [0, 0.092, 0], c - [0, 0.066, 0], 0.064, 0.006), Rod(c - [0, 0.106, 0], c - [0, 0.088, 0], 0.048, 0.004), Ring(c + [0, 0.066, 0], (0, 1, 0), 0.062, 0.006)]
    k += [tube([c + [-0.060, 0.055, 0], c + [-0.052, 0.150, 0], c + [0, 0.212, 0], c + [0.052, 0.150, 0], c + [0.060, 0.055, 0]], 0.0050, n=16)]
    for i in range(4):
        a = i * math.pi / 2 + 0.785
        o = np.array([math.cos(a), 0, math.sin(a)]) * 0.057
        k.append(Rod(c + o - [0, 0.07, 0], c + o + [0, 0.07, 0], 0.0048, 0.001))
    k += [Ring(c + [0, y, 0], (0, 1, 0), 0.058, 0.0034) for y in (-0.022, 0.024)]
    return Union(k)


def tags():
    """Everybody's, on the one chain."""
    k, t = [], []
    pts = curve([(-0.070, 1.520, 0.095), (-0.045, 1.400, 0.180), (0.0, 1.335, 0.196), (0.050, 1.400, 0.180), (0.075, 1.520, 0.095)], 44)
    for i, q in enumerate(pts):
        k.append(Ball(q, 0.0050))
    g = np.random.default_rng(2)
    for i in range(13):
        q = np.asarray(pts[11 + int(i * 1.8)])
        X = euler(g.uniform(-6, 6), g.uniform(-25, 25), g.uniform(-22, 22))
        c = q + X @ np.array([0, -0.030 - 0.006 * (i % 3), 0.004 + 0.003 * (i % 2)])
        t.append(Plate([(-0.012, -0.022), (0.012, -0.022), (0.012, 0.020), (-0.012, 0.020)], 0.0036, c, X, e=0.0006, rc=0.006))
    return Union(k + t)


def ash(col, wear=0.9):
    return M.painted(col, wear, steel="8b8780", primer="33302e", dust=0.45)


def hung_glow(c):
    n = fbm(c.P, 40, 3)
    c.col = (M.rgb("7de8d0") * (0.7 + 0.5 * n)[:, None]).astype(F)
    c.glow[:, 1] = np.clip(0.55 + 0.4 * n, 0, 1)
    c.rough[:] = 0.3


def parts():
    k = T.kit()
    Q.drop(k, "regulator", "core", "hoses", "antenna", "radio", "holster", "visor", "neck", "pouches", "filters", "gorget")
    drab = M.cloth("2b2f2d", var=0.45, fade="6f736c", dust=0.55, top=0.7)
    near = I.near([HEAD, SHO, (0, 1.40, -0.2)], 0.22, 0.10)

    def stained(m):
        def f(c):
            m(c)
            c.col = mix(c.col, M.rgb("12302b"), np.clip(near(c.P) + (fbm(c.P, 18, 3, off=5) - 0.55) * 0.8, 0, 1) * 0.75)
        return f
    for n in ("trousers", "jacket", "sleeve"):
        k[n].mat = stained(drab)
    for n in ("kneepad", "greave", "pauldron", "pauldron_low", "bracer", "elbowpad", "plate_front", "plate_back", "glove_plates"):
        k[n].mat = ash("8c8776" if n in ("pauldron", "plate_front") else "57564e")
    for n in ("vest", "belt", "webbing"):
        k[n].mat = M.cloth("2c2e2c", var=0.35, fade="6a6c66", dust=0.5)
    k["helmet"].node = k["helmet"].node.cut(BREAK, 0.002)
    k["helmet"].mat = ash("a29c88", 1.1)
    k["helmet_fit"].node = k["helmet_fit"].node.cut(BREAK, 0.002)
    k["mask"].node = k["mask"].node.cut(BREAK.grow(0.004), 0.002)
    k["mask"].hide = k["helmet"].hide = False
    ca, ca_in = SS.cape()
    others = [(S.helmet(), S.visor(), ash("5d6348")), (MD.helmet(), S.visor(), ash("c2bcab")), (BR.helm(), BR.slit(), ash("6b6e70")), (RP.skull(), RP.eyes(), ash("a89d85")), (S.helmet(), S.visor(), ash("8a5632"))]
    Q.put(k,
          Part("inside", inside(), M.rubber("0c0f0f", dust=0.0), "Head", 0.0040, 420, hide=False),
          Part("light", light(), light_paint, "Head", 0.0030, 1500, hide=False, uv=1.2),
          Part("ferns", ferns(), M.growth(glow=0.6), ["Head", "clavicle_l", "upperarm_l", "spine_03"], 0.0034, 2900, soft=0.02, uv=1.1, hide=False),
          Part("neck_root", Union([tube([(0, 1.44, -0.06), (0.01, 1.54, -0.04), HEAD + [0, -0.06, -0.01]], [0.062, 0.052, 0.050], n=8)] + [tube([(0.05 * math.cos(a), 1.46, -0.05 + 0.05 * math.sin(a)), (0.048 * math.cos(a + 0.7), 1.54, -0.035 + 0.048 * math.sin(a + 0.7)), HEAD + [0.045 * math.cos(a + 1.4), -0.06, 0.045 * math.sin(a + 1.4)]], 0.015, n=8) for a in np.arange(7) * 0.9], 0.01), M.growth(glow=0.55), ["spine_03", "neck_01", "Head"], 0.0042, 900, soft=0.03, hide=False),
          Part("bough", bough(), M.growth(base="3d4038", rim="7fd8c0", tip=0.35, glow=0.30), "spine_03", 0.0052, 5600, hide=False),
          Part("cape", ca, cape_paint, ["spine_03", "spine_02", "pelvis", "thigh_l", "thigh_r"], 0.0070, 3600, detail=S.weave, soft=0.12, hide=False, drop=ca_in),
          Part("tags", tags(), M.metal("9a968a", rough=0.28, edge="e8e4d8", dust=0.05), "spine_03", 0.0022, 2000, hide=False),
          Part("lantern", lantern(), M.metal("7d6434", rough=0.35, edge="d9b970", dust=0.15), "spine_03", 0.0032, 1700, hide=False),
          Part("lantern_light", Rod(LAMP - [0, 0.060, 0], LAMP + [0, 0.058, 0], 0.046, 0.012), hung_glow, "spine_03", 0.0044, 260, hide=False),
          Part("sacs", I.sac_balls([(ROOT + p, r) for p, r in (([0.055, 0.12, -0.075], 0.030), ([-0.050, 0.05, -0.050], 0.034), ([-0.060, 0.22, -0.090], 0.024), ([0.040, 0.30, -0.105], 0.026), ([0.0, -0.08, -0.030], 0.028))]), M.sac(), "spine_03", 0.0042, 500, uv=0.8, hide=False))
    for i, (h, v, m) in enumerate(others):
        k["hung%d" % i] = Part("hung%d" % i, hang(h, i), m, "spine_03", 0.0038, 1150, uv=1.0, hide=False)
        if i in (0, 1, 4):
            k["face%d" % i] = Part("face%d" % i, hang(S.mask(), i), M.painted("3c4044", 0.5, primer=None), "spine_03", 0.0036, 520, uv=0.8, hide=False)
        k["lit%d" % i] = Part("lit%d" % i, hang(v, i), hung_glow, "spine_03", 0.0028, 220, uv=0.8, hide=False)
        k["dark%d" % i] = Part("dark%d" % i, hang(Ball(HEAD + [0, 0.020, -0.006], (0.096, 0.108, 0.104)), i), M.rubber("0c1211", dust=0.0), "spine_03", 0.0060, 260, uv=0.6, hide=False)
    return list(k.values())


def cape_paint(c):
    M.cloth("23302e", var=0.5, fade="5d6a64", dust=0.4)(c)
    c.col = mix(c.col, M.rgb("120f0c"), smooth(0.95, 0.45, c.P[:, 1] + (fbm(c.P, 8, 3) - 0.5) * 0.5) * 0.7)
