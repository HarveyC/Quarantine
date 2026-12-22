"""The Overwatcher: has not left this post since the cordon closed. A storm cape gone grey with dust,
four tubes where a face would be, and a sensor mast that never stops turning over the ground."""
import math

import numpy as np

import paint as M
import people as H
import security as K
import soldier as S
import squad as Q
from build import Part
from people import ELB, HEAD, HIP, KNE, SHO, WRI
from runner import garment
from sdf import Ball, Box, Cone, F, Half, Plate, Ring, Rod, Union, euler, fbm, mix, noise, norm, smooth, tube

skeleton = S.skeleton
MAST = np.array([-0.115, 1.780, -0.250])


def storm_cape():
    """Waxed cloth over both shoulders and down the back to the calves, pinned open in front."""
    k = [Ball((0, 1.470, -0.040), (0.235, 0.092, 0.150)), (Cone((0, 1.44, -0.045), (0, 0.45, -0.075), 0.195, 0.290, (1.06, 0.84)), 0.05)]
    for s in (1, -1):
        k.append((Ball(SHO * [s, 1, 1] + [s * 0.020, 0.0, 0], (0.128, 0.118, 0.124)), 0.04))

    def folds(P):
        a = np.arctan2(P[:, 0], P[:, 2] + 0.05)
        return (np.cos(a * 10 + noise(P, 3) * 4) * 0.015 * smooth(1.42, 0.9, P[:, 1])).astype(F) + S.drape(P, 8, (1, 0.5, 1), 0.012, 2)

    def keep(P):
        front = np.where(P[:, 2] > -0.02, 0.16 + 0.9 * np.clip(1.47 - P[:, 1], 0, 0.3) - np.abs(P[:, 0]), -1.0) * 0.5
        low = np.where((P[:, 2] > -0.01) & (P[:, 1] < 1.36), 0.2, -1.0)
        side = np.where((np.abs(P[:, 0]) > 0.190) & (P[:, 1] < 1.44) & (P[:, 1] > 1.2), 0.075 - np.abs(P[:, 2]), -1.0)
        hem = 0.52 + H.ragged(P, 0.13, off=5) - P[:, 1]
        neck = 0.098 - np.hypot(P[:, 0], P[:, 2] + 0.030) + np.where(P[:, 1] < 1.44, -1, 0)
        return np.maximum.reduce([front, low, side, hem, neck, np.abs(P[:, 0]) - 0.330, smooth(0.73, 0.79, fbm(P, 9, 3, off=17)) * 0.03 - 0.006]).astype(F)
    return garment(Union(k, 0.04).disp(folds, 0.026), keep, 0.012)


def cape_paint(c):
    """Navy where it folds, grey where years have settled."""
    P, N = c.P, c.N if hasattr(c, "N") else None
    M.cloth("222a38", var=0.45, fade="6e7683", dust=1.0, top=0.95, rough=0.75)(c)
    d = smooth(1.36, 1.52, P[:, 1] + (fbm(P, 9, 4) - 0.5) * 0.18)
    c.col = mix(c.col, M.rgb("8c8674") * (0.75 + 0.5 * fbm(P, 60, 3))[:, None], d * 0.75)
    c.col = mix(c.col, M.rgb("5a5142"), smooth(0.80, 0.50, P[:, 1] + (fbm(P, 7, 3) - 0.5) * 0.2) * 0.65)
    c.rough = mix(c.rough, 0.95, d)


def tubes():
    """A bracket of four long optics."""
    c = HEAD + [0, 0.006, 0.098]
    k = [Box(c + [0, 0.036, 0.010], (0.150, 0.026, 0.040), 0.006), Box(c + [0, 0.066, 0.016], (0.036, 0.060, 0.030), 0.005)]
    for x, a in ((0.026, 0), (-0.026, 0), (0.068, 24), (-0.068, -24)):
        d = euler(0, a) @ np.array([0, 0, 1.0])
        o = c + [x, 0, 0.0 - 0.010 * (abs(a) > 0)]
        k += [Rod(o - d * 0.02, o + d * 0.052, 0.0215, 0.003), Rod(o + d * 0.048, o + d * 0.074, 0.0250, 0.003).cut(Rod(o + d * 0.066, o + d * 0.09, 0.0205, 0.001)), Ring(o + d * 0.030, d, 0.0220, 0.0024)]
    return Union(k, 0.002)


def lenses():
    c = HEAD + [0, 0.006, 0.098]
    k = []
    for x, a in ((0.026, 0), (-0.026, 0), (0.068, 24), (-0.068, -24)):
        d = euler(0, a) @ np.array([0, 0, 1.0])
        o = c + [x, 0, 0.0 - 0.010 * (abs(a) > 0)]
        k.append(Rod(o + d * 0.058, o + d * 0.068, 0.0205, 0.003))
    return Union(k)


def lens_paint(c):
    c.col = mix(M.rgb("14080a"), M.rgb("93392c"), smooth(-0.022, 0.022, c.P[:, 1] - HEAD[1] - 0.006) * 0.8).astype(F)
    c.rough[:] = 0.06
    c.glow[:, 2] = 0.10


def sensor():
    """Pack, mast, and the pan head with its two eyes."""
    c = np.array([0, 1.300, -0.215])
    k = [Box(c, (0.260, 0.300, 0.120), 0.010, ch=0.012), Box(c + [0.0, 0.030, -0.064], (0.180, 0.150, 0.016), 0.004)]
    for i in range(5):
        k.append(Box(c + [0, -0.030 + 0.030 * i, -0.074], (0.160, 0.010, 0.012), 0.002))
    k += [Rod((MAST[0], 1.30, MAST[2]), MAST - [0, 0.050, 0], 0.0135, 0.003), Rod((MAST[0], 1.44, MAST[2]), (MAST[0], 1.58, MAST[2]), 0.0195, 0.003), Rod(MAST - [0, 0.060, 0], MAST - [0, 0.034, 0], 0.030, 0.004)]
    k += [Box(MAST, (0.150, 0.072, 0.080), 0.009, euler(0, 18), ch=0.009), Rod(MAST + [0.0, 0.036, 0], MAST + [0, 0.190, -0.02], 0.0045, 0.001), Ball(MAST + [0, 0.192, -0.02], 0.009)]
    R = euler(0, 18)
    for x, r in ((-0.036, 0.027), (0.036, 0.020)):
        a = MAST + R @ np.array([x, 0, 0.036])
        k.append(Rod(a, a + R @ np.array([0, 0, 0.034]), r, 0.003).cut(Rod(a + R @ np.array([0, 0, 0.022]), a + R @ np.array([0, 0, 0.05]), r - 0.005, 0.001)))
    k += [tube([c + [-0.08, 0.15, -0.02], (-0.06, 1.58, -0.30), MAST + [0.05, -0.03, -0.045]], 0.0060, n=12)]
    return Union(k)


def sensor_eyes():
    R = euler(0, 18)
    return Union([Rod(MAST + R @ np.array([x, 0, 0.050]), MAST + R @ np.array([x, 0, 0.060]), r - 0.005, 0.002) for x, r in ((-0.036, 0.027), (0.036, 0.020))])


def parts():
    k = K.kit(0.58)
    Q.drop(k, "shield", "shield_rim", "cap")
    for n, st in (("cuirass", lambda P: K.band(0.065, 0.0135)(P) + K.band(0.037, 0.004)(P)), ("forearm", None), ("thigh", None), ("shin", None), ("helmet", lambda P: K.band(0, 0.017)(P) * smooth(HEAD[1] + 0.04, HEAD[1] + 0.05, P[:, 1]))):
        k[n].mat = K.armour(st, wear=0.8, dust=1.0)
    sc, sc_in = storm_cape()
    Q.put(k,
          Part("cape", sc, cape_paint, ["spine_02", "spine_03", "clavicle_l", "clavicle_r", "upperarm_l", "upperarm_r", "pelvis", "thigh_l", "thigh_r"], 0.0064, 4600, detail=S.weave, soft=0.07, hide=False, drop=sc_in),
          Part("pins", Union([Rod((s * 0.150, 1.470, 0.075), (s * 0.155, 1.474, 0.100), 0.017, 0.003) for s in (1, -1)]), M.metal("7a6a48", dust=0.3), ["spine_03"], 0.003, 160, hide=False),
          Part("tubes", tubes(), M.painted("2c2f33", wear=0.9, dust=0.35), "Head", 0.0026, 2400, uv=1.2, hide=False),
          Part("lenses", lenses(), lens_paint, "Head", 0.0024, 420, uv=1.2, hide=False),
          Part("sensor", sensor(), M.painted("565a56", wear=1.0, dust=0.7), "spine_03", 0.0036, 2300, hide=False),
          Part("sensor_eyes", sensor_eyes(), lens_paint, "spine_03", 0.0026, 160, hide=False))
    return list(k.values())
