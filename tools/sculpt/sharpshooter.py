"""The Sharpshooter: a colony marksman who keeps one eye, and uses it. Security plate painted out in mud
under a net of rags; a scope bolted over the good eye, the Bloom grown shut over the other."""
import math

import numpy as np

import infected as I
import paint as M
import people as H
import security as K
import soldier as S
import squad as Q
from build import Part
from people import ELB, HEAD, HIP, KNE, SHO, WRI
from runner import garment
from sdf import Ball, Box, Cone, F, Half, Plate, Ring, Rod, Union, euler, fbm, mix, noise, norm, ridge, smooth, tube

skeleton = S.skeleton
EYE = HEAD + [-0.034, 0.002, 0.0]


def cape_pt(a, y):
    """A point on the cape: a in radians round from the front, y the height."""
    t = np.clip((1.50 - y) / 0.95, 0, 1)
    r = 0.150 + 0.050 * smooth(0, 0.16, t) + 0.090 * t
    return np.array([r * 1.08 * math.sin(a), y, -0.035 - 0.02 * t + r * 0.86 * math.cos(a)])


def cape():
    """The net itself, over the back and down to the knees."""
    k = [Cone((0, 1.50, -0.035), (0, 1.36, -0.040), 0.140, 0.196, (1.08, 0.86)), (Cone((0, 1.36, -0.04), (0, 0.55, -0.055), 0.196, 0.285, (1.08, 0.86)), 0.03)]

    def folds(P):
        a = np.arctan2(P[:, 0], P[:, 2] + 0.04)
        return (np.cos(a * 8 + noise(P, 3) * 4) * 0.012 * smooth(1.35, 0.9, P[:, 1])).astype(F) + S.drape(P, 9, (1, 0.5, 1), 0.012, 2)

    def keep(P):
        a = np.abs(np.arctan2(P[:, 0], P[:, 2] + 0.04))
        front = (1.72 + 0.10 * np.sin(P[:, 1] * 30) - a) * 0.2
        hem = 0.66 + H.ragged(P, 0.30, off=6) - P[:, 1]
        return np.maximum.reduce([front, hem, P[:, 1] - 1.485, smooth(0.66, 0.73, fbm(P, 10, 3, off=13)) * 0.03 - 0.006]).astype(F)
    return garment(Union(k, 0.03).disp(folds, 0.022), keep, 0.010)


def rags(n=84, seed=5):
    """Strips tied all over it, hanging."""
    r = np.random.default_rng(seed)
    k = []
    for i in range(n):
        y = 1.46 - 0.80 * (i / n) + r.uniform(-0.03, 0.03)
        a = math.radians(r.uniform(104, 256))
        L = r.uniform(0.10, 0.20)
        p0, p2 = cape_pt(a, y), cape_pt(a + r.uniform(-0.12, 0.12), y - L)
        out = norm(p0 * [1, 0, 1] - [0, 0, -0.035])
        w = r.uniform(0.010, 0.018)
        k.append(tube([p0 + out * 0.004, (p0 + p2) / 2 + out * r.uniform(0.014, 0.032), p2 + out * r.uniform(0.004, 0.022)], [w * 0.7, w, w * 0.45], n=5, flat=(1.0, 0.28), z=out))
    return Union(k)


def hood_rags(n=46, seed=8):
    r = np.random.default_rng(seed)
    k = []
    for i in range(n):
        a = math.radians(r.uniform(62, 298))
        e = r.uniform(0.05, 1.2)
        d = np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)])
        p = HEAD + [0, 0.022, -0.022] + d * [0.124, 0.140, 0.148]
        q = p + np.array([d[0] * 0.10, -r.uniform(0.07, 0.13) * (1.15 - d[1]), d[2] * 0.10])
        w = r.uniform(0.009, 0.015)
        k.append(tube([p, (p + q) / 2 + d * 0.022, q], [w * 0.7, w, w * 0.5], n=5, flat=(1.0, 0.3), z=d))
    return Union(k)


def rag_paint(c):
    """Every strip a different scrap of the colony."""
    P = c.P
    M.cloth("3d3b2c", var=0.7, fade="7e7858", dust=0.7)(c)
    n = noise(P, 9, s=(1, 0.3, 1), off=3)
    for a, b, col in ((0.60, 0.64, "5a4b32"), (0.40, 0.36, "2a3230"), (0.74, 0.77, "6c6448")):
        c.col = mix(c.col, M.rgb(col) * (0.7 + 0.6 * fbm(P, 40, 3))[:, None], smooth(a, b, n))


def scope():
    """Three turrets and a long tube, held to the skull by a band."""
    a = EYE + [0, 0, 0.082]
    k = [Rod(a, a + [0, 0, 0.040], 0.036, 0.005), Rod(a + [0, 0, 0.034], a + [0, 0, 0.092], 0.027, 0.004), Rod(a + [0, 0, 0.088], a + [0, 0, 0.128], 0.033, 0.004).cut(Rod(a + [0, 0, 0.118], a + [0, 0, 0.14], 0.028, 0.001))]
    k += [Rod(a + [0, 0.02, 0.060], a + [0, 0.044, 0.060], 0.013, 0.002), Rod(a + [-0.02, 0, 0.060], a + [-0.043, 0, 0.060], 0.013, 0.002)]
    k += [Ring(a + [0, 0, z], (0, 0, 1), 0.0285, 0.0028) for z in (0.045, 0.076)]
    k += [Ring(HEAD + [0, 0.028, -0.006], norm((0, 1, 0.10)), 0.101, 0.0065, 2.2, (1.0, 1.18)), Box(a + [-0.040, 0.020, 0.012], (0.030, 0.030, 0.040), 0.005)]
    return Union(k, 0.002)


def scope_glass():
    a = EYE + [0, 0, 0.082]
    return Rod(a + [0, 0, 0.112], a + [0, 0, 0.121], 0.0275, 0.004)


def glass_paint(c):
    """A cold lens with a red coating and one lit ring."""
    q = c.P - F(EYE)
    r = np.hypot(q[:, 0], q[:, 1])
    c.col = mix(M.rgb("2a0c10"), M.rgb("a04a3a"), smooth(0.0, 0.028, r + q[:, 1] * 0.5) * 0.7).astype(F)
    c.rough[:] = 0.06
    c.glow[:, 2] = smooth(0.0030, 0.0012, np.abs(r - 0.0175)) * 0.35


def lower_mask():
    """Rags round the jaw."""
    k = [Ball(HEAD + [0, -0.062, 0.028], (0.086, 0.068, 0.098)), (Cone(HEAD + [0, -0.07, 0.0], (0, 1.525, -0.02), 0.080, 0.100, (1, 0.95)), 0.03)]
    return Union(k, 0.02).disp(lambda P: S.drape(P, 16, (0.5, 1.4, 0.5), 0.014, 5) + S.creases(P, HEAD + [0, -0.12, 0], 0.11, 3.0, 0.005, off=7), 0.016)


def rounds():
    """Long cartridges across the chest, and a rangefinder on the belt."""
    k = []
    for i in range(9):
        t = i / 8
        c = np.array([0.095 - 0.19 * t, 1.300 + 0.115 * t, 0.142 - 0.05 * (2 * t - 1) ** 2])
        d = norm((0.45, 1, 0.0))
        k += [Rod(c - d * 0.036, c + d * 0.024, 0.0078, 0.001), Rod(c + d * 0.024, c + d * 0.030, 0.0065, 0.001, 0.0045), Cone(c + d * 0.030, c + d * 0.050, 0.0042, 0.0014)]
    return Union(k)


def round_belt():
    return H.strap([(0.150, 1.245, 0.055), (0.095, 1.292, 0.128), (0.0, 1.350, 0.143), (-0.095, 1.408, 0.098), (-0.135, 1.465, 0.010)], 0.017, 0.35, 20)


def parts():
    k = K.kit(0.58)
    Q.split(k, "cap")
    Q.drop(k, "respirator", "helmet", "shield", "shield_rim", "cap_l", "collar", "thigh", "head")
    mud = lambda wear=0.9: K.armour(None, wear=wear, col="55513f", dust=0.8)
    for n in ("cuirass", "cap_r", "forearm", "shin"):
        k[n].mat = mud()
    for n in ("trousers", "jacket", "sleeve"):
        k[n].mat = M.cloth("33352f", var=0.6, fade="6d6b58", dust=0.9, top=0.8)
    cp, cp_in = cape()
    ho, ho_in = H.hood(0.006, 6.0, 0.200)
    net = M.cloth("2f3125", var=0.7, fade="6b674c", dust=0.7)
    near = lambda P: smooth(0.075, 0.03, np.linalg.norm(P - F(HEAD + [0.045, 0.010, 0.08]), axis=1))
    g, sacs = K.bloom([(HEAD + p, r) for p, r in (([0.034, 0.004, 0.092], 0.020), ([0.052, 0.022, 0.082], 0.022), ([0.062, -0.006, 0.070], 0.019), ([0.050, 0.050, 0.078], 0.018), ([0.028, 0.034, 0.100], 0.014))], 7, [(HEAD + [0.046, 0.024, 0.090], norm((0.2, 1, 0.3)), norm((0.45, 0.1, 1)), 0.030, 0.007), (HEAD + [0.056, -0.004, 0.082], norm((0.2, 1, 0.2)), norm((0.7, 0, 1)), 0.026, 0.007)], [(HEAD + [0.032, 0.014, 0.112], 0.0085), (HEAD + [0.050, 0.044, 0.096], 0.0075), (HEAD + [0.066, 0.008, 0.086], 0.007)])
    Q.put(k,
          Part("skull", K.head(), M.flesh("85836f", bloom=near, wet=0.2), ["neck_01", "Head"], 0.0036, 1500, detail=I.skin_detail, uv=1.5, soft=0.02),
          Part("bloom", g, M.growth(glow=0.5), "Head", 0.0028, 1000, uv=1.4),
          Part("sacs", sacs, M.sac(), "Head", 0.0024, 220, uv=1.0),
          Part("jaw_rag", lower_mask(), M.cloth("4a4433", var=0.6, fade="827a5e", dust=0.4), ["spine_03", "neck_01", "Head"], 0.0042, 1300, detail=S.weave, soft=0.04),
          Part("scope", scope(), M.metal("35373a", rough=0.4, dust=0.25), "Head", 0.0026, 1500, uv=1.2, hide=False),
          Part("scope_glass", scope_glass(), glass_paint, "Head", 0.0024, 160, uv=1.2, hide=False),
          Part("hood", ho, net, ["spine_03", "neck_01", "Head", "clavicle_l", "clavicle_r"], 0.0046, 2500, detail=S.weave, soft=0.04, hide=False, drop=ho_in, uv=1.1),
          Part("hood_rags", hood_rags(), rag_paint, ["neck_01", "Head"], 0.0038, 2100, detail=S.weave, soft=0.04, hide=False, ao=False),
          Part("cape", cp, net, ["pelvis", "spine_02", "spine_03", "thigh_l", "thigh_r"], 0.0066, 2600, detail=S.weave, soft=0.10, hide=False, drop=cp_in),
          Part("rags", rags(), rag_paint, ["pelvis", "spine_02", "spine_03", "thigh_l", "thigh_r"], 0.0044, 5200, detail=S.weave, soft=0.10, hide=False, ao=False),
          Part("rounds", rounds(), M.metal("8a6b34", rough=0.35, edge="d8b878", dust=0.15), ["spine_02", "spine_03"], 0.0026, 1500, soft=0.03, hide=False),
          Part("round_belt", round_belt(), M.leather("2c251b", dust=0.4), ["spine_02", "spine_03"], 0.0034, 420, soft=0.03, hide=False))
    return list(k.values())
