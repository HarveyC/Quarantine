"""The Field medic: brings the cordon's dead back for one more shift. A plague-doctor's respirator, an
apron that was white, blood on a pole, and paddles used on people who were past it."""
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
BOX = np.array([0, 1.310, -0.235])
POLE = np.array([0.150, 2.000, -0.255])


def apron():
    """Butcher's length, front only, split between the legs."""
    k = [Cone((0, 1.02, -0.015), (0, 0.50, 0.010), 0.166, 0.236, (1.04, 0.92)), (Ball((0, 1.10, -0.01), (0.176, 0.12, 0.140)), 0.04)]

    def folds(P):
        a = np.arctan2(P[:, 0], P[:, 2] + 0.03)
        return (np.cos(a * 9 + noise(P, 3) * 3) * 0.010 * smooth(1.0, 0.65, P[:, 1])).astype(F) + S.drape(P, 8, (1, 0.45, 1), 0.010, 4)

    def keep(P):
        a = np.abs(np.arctan2(P[:, 0], P[:, 2] + 0.02))
        return np.maximum.reduce([0.500 + H.ragged(P, 0.06, off=2) - P[:, 1], (a - 1.25) * 0.2, P[:, 1] - 1.130, np.where(P[:, 1] < 0.80, 0.006 + 0.05 * (0.80 - P[:, 1]) - np.abs(P[:, 0]), -1.0)]).astype(F)
    return garment(Union(k, 0.04).disp(folds, 0.020), keep, 0.011)


def apron_paint(c):
    P = c.P
    M.cloth("8c8879", var=0.4, fade="b8b3a2", dust=0.5, rough=0.7)(c)
    old = smooth(0.46, 0.62, fbm(P, 7, 4, off=3) + 0.16 * smooth(1.0, 0.7, P[:, 1]))
    c.col = mix(c.col, M.rgb("3a1e18") * (0.7 + 0.6 * fbm(P, 30, 3))[:, None], old * 0.85)
    new = smooth(0.62, 0.70, fbm(P, 11, 4, off=12) + 0.06 * smooth(0.2, 0.0, np.abs(P[:, 0])))
    c.col = mix(c.col, M.rgb("4f0d0a"), new)
    c.rough = mix(c.rough, 0.35, new)


def beak():
    """A long hooked filter, stitched down the middle."""
    k = [Ball(HEAD + [0, -0.018, 0.016], (0.090, 0.112, 0.106)), (tube([HEAD + [0, -0.030, 0.085], HEAD + [0, -0.042, 0.165], HEAD + [0, -0.092, 0.235], HEAD + [0, -0.128, 0.250]], [0.054, 0.042, 0.024, 0.009], n=12, flat=(0.86, 1.0)), 0.030)]
    m = Union(k, 0.02)
    for s in (1, -1):
        a, d = HEAD + [s * 0.041, 0.012, 0.098], norm((s * 0.40, 0.05, 1))
        m = m.cut(Rod(a - d * 0.01, a + d * 0.05, 0.027, 0.001), 0.002)
        m = Union([m, (Ring(a + d * 0.006, d, 0.031, 0.008), 0.006)])
    return m


def beak_metal():
    k = []
    for s in (1, -1):
        a, d = HEAD + [s * 0.041, 0.012, 0.098], norm((s * 0.40, 0.05, 1))
        k.append(Ring(a + d * 0.013, d, 0.030, 0.0045, 1.6))
        b, e = HEAD + [s * 0.052, -0.070, 0.090], norm((s * 0.9, -0.35, 0.3))
        k += [Rod(b, b + e * 0.050, 0.030, 0.004), Ring(b + e * 0.050, e, 0.022, 0.003)]
        for i in range(6):
            t = 0.105 + 0.022 * i
            k.append(Ball(HEAD + [s * (0.034 - 0.0032 * i), -0.008 - 0.55 * max(0, t - 0.15), t], 0.0045))
    k += [Ring(HEAD + [0, -0.043, 0.150], norm((0, -0.25, 1)), 0.044, 0.0045, 2.0, (0.88, 1))]
    return Union(k)


def beak_lens():
    return Union([Rod(HEAD + [s * 0.041, 0.012, 0.098] - norm((s * 0.40, 0.05, 1)) * 0.004, HEAD + [s * 0.041, 0.012, 0.098] + norm((s * 0.40, 0.05, 1)) * 0.009, 0.028, 0.003) for s in (1, -1)])


def pack():
    """Hard white trauma case, reel, pole."""
    c = BOX
    k = [Box(c, (0.340, 0.360, 0.140), 0.022, ch=0.016), Box(c + [0, 0.0, -0.072], (0.300, 0.010, 0.010), 0.002)]
    for s in (1, -1):
        k += [Box(c + [s * 0.120, 0.0, -0.074], (0.034, 0.050, 0.014), 0.003), Box(c + [s * 0.172, 0.05, 0], (0.012, 0.16, 0.08), 0.004)]
    return Union(k)


def pack_paint(c):
    K.armour(None, wear=0.7, dust=0.4, blood=0.5)(c)
    m = np.maximum(smooth(0.021, 0.019, np.abs(c.P[:, 0])) * smooth(0.077, 0.075, np.abs(c.P[:, 1] - BOX[1] - 0.075)), smooth(0.077, 0.075, np.abs(c.P[:, 0])) * smooth(0.021, 0.019, np.abs(c.P[:, 1] - BOX[1] - 0.075))) * (c.P[:, 2] < BOX[2] - 0.05)
    c.col = mix(c.col, M.rgb("22304a"), m * smooth(0.28, 0.40, fbm(c.P, 26, 3)) * 0.95)


def frame_():
    p = POLE
    k = [Rod((p[0], 1.200, p[2]), p, 0.0095, 0.002), tube([p + [-0.085, -0.010, 0], p + [-0.070, 0.012, 0], p, p + [0.070, 0.012, 0], p + [0.085, -0.010, 0]], 0.0062, n=14)]
    k += [Rod((p[0] - 0.02, 1.44, p[2]), (p[0] + 0.02, 1.44, p[2]), 0.016, 0.002)]
    a = np.array([-0.205, 1.310, -0.225])        # paddles on their cradle
    for i, z in enumerate((-0.045, 0.045)):
        k += [Rod(a + [-0.012, 0.03, z], a + [0.012, 0.03, z], 0.040, 0.005), Box(a + [-0.030, 0.03, z], (0.030, 0.090, 0.026), 0.008)]
    return Union(k)


def bags():
    """Two blood bags swinging off the pole."""
    k = []
    for s in (1, -1):
        c = POLE + [s * 0.082, -0.105, 0]
        k += [Box(c, (0.090, 0.135, 0.030), 0.014).disp(lambda P: (smooth(0.06, -0.05, P[:, 1] - POLE[1] + 0.105) * 0.007 - 0.003).astype(F), 0.006), (Rod(c + [0, 0.060, 0], c + [0, 0.085, 0], 0.012, 0.003), 0.004), (Rod(c - [0, 0.060, 0], c - [0, 0.088, 0], 0.007, 0.002), 0.004)]
    return Union(k)


def bag_paint(c):
    P = c.P
    y = P[:, 1] - POLE[1] + 0.105
    left = P[:, 0] > POLE[0]
    lvl = np.where(left, 0.030, -0.015) + 0.004 * np.sin(P[:, 0] * 60)
    full = smooth(lvl + 0.002, lvl - 0.002, y)
    c.col = mix(M.rgb("9a9484"), M.rgb("5c0f0c") * (0.8 + 0.4 * fbm(P, 20, 3))[:, None], full).astype(F)
    lab = smooth(0.026, 0.025, np.abs(P[:, 0] - POLE[0] - np.where(left, 0.082, -0.082))) * smooth(0.022, 0.021, np.abs(y - 0.005))
    c.col = mix(c.col, M.rgb("a8a28e"), lab * 0.9)
    c.rough[:] = 0.12


def lines():
    b = POLE + [0.082, -0.195, 0]
    d = POLE + [-0.082, -0.195, 0]
    a = np.array([-0.205, 1.310, -0.225])
    return Union([tube([b, (0.262, 1.62, -0.25), (0.215, 1.50, -0.245), (0.170, 1.46, -0.235)], 0.0052, n=16), tube([d, (0.04, 1.66, -0.22), (0.075, 1.575, -0.10)], 0.0052, n=14),
                  tube([a + [0, -0.02, -0.045], (-0.235, 1.17, -0.25), (-0.150, 1.12, -0.250)], 0.0075, n=12), tube([a + [0, -0.02, 0.045], (-0.245, 1.14, -0.19), (-0.150, 1.15, -0.215)], 0.0075, n=12)])


def tools():
    """A bone saw on the thigh; syringes, in loops, across the chest."""
    k = []
    c = HIP * [-1, 1, 1] + [-0.140, -0.170, 0.040]
    k += [Plate([(-0.030, -0.150), (0.030, -0.150), (0.036, 0.050), (-0.022, 0.050)], 0.004, c, euler(0, 90) @ euler(0, 0, 4), e=0.0006), Box(c + [0, 0.092, -0.004], (0.022, 0.090, 0.040), 0.009)]
    for i in range(9):
        z = -0.034
        k.append(Plate([(-0.008, 0), (0.008, 0), (0.0, 0.013)], 0.003, c + [0, -0.135 + 0.020 * i, 0.034], euler(0, 90) @ euler(0, 0, -90), e=0.0004))
    for i in range(5):
        t = i / 4
        q = np.array([-0.090 + 0.150 * t, 1.310 - 0.0 * t, 0.158 - 0.03 * (2 * t - 0.6) ** 2])
        k += [Rod(q - [0, 0.034, 0], q + [0, 0.030, 0], 0.0100, 0.002), Rod(q + [0, 0.028, 0], q + [0, 0.052, 0], 0.0034, 0.001), Rod(q + [0, 0.050, 0], q + [0, 0.054, 0], 0.0095, 0.001), Rod(q - [0, 0.062, 0], q - [0, 0.030, 0], 0.0018, 0.0004)]
    return Union(k)


def parts():
    k = K.kit(0.58)
    Q.drop(k, "shield", "shield_rim", "respirator", "thigh", "collar")
    ap, ap_in = apron()
    for n, st in (("cuirass", None), ("forearm", None), ("helmet", None), ("cap", lambda P: smooth(0.012, 0.010, np.abs(np.abs(P[:, 0]) - SHO[0] - 0.088)))):
        k[n].mat = K.armour(st, wear=0.6, col="b5b1a6", dust=0.3, blood=0.35 if n != "forearm" else 0.9)
    k["glove"].mat = M.rubber("5a1512", rough=0.35, dust=0.1, top=0)
    Q.put(k,
          Part("apron", ap, apron_paint, ["pelvis", "spine_01", "thigh_l", "thigh_r"], 0.0056, 2400, detail=S.weave, soft=0.08, hide=False, drop=ap_in),
          Part("beak", beak(), M.leather("2a2019", rough=0.5, dust=0.2), "Head", 0.0031, 1900, uv=1.5),
          Part("beak_metal", beak_metal(), M.metal("6f6858", rough=0.4, dust=0.2), "Head", 0.0025, 1400, hide=False),
          Part("lens", beak_lens(), M.metal("3a0f0c", rough=0.05, edge="9a3a2a", m=0.6, dust=0.0), "Head", 0.0024, 220, uv=1.2),
          Part("cowl", Union([Cone(HEAD + [0, -0.08, -0.015], (0, 1.47, -0.03), 0.100, 0.150, (1.0, 0.9))]).disp(lambda P: S.drape(P, 11, (0.8, 1.3, 0.8), 0.016, 3) + S.creases(P, (0, 1.56, 0), 0.09, 2.2, 0.006, off=2), 0.018), M.cloth("26282c", var=0.4, dust=0.4), ["spine_03", "neck_01", "Head"], 0.0050, 1200, detail=S.weave, soft=0.04),
          Part("pack", pack(), pack_paint, "spine_03", 0.0040, 1300, hide=False, uv=1.2),
          Part("frame", frame_(), M.metal("5a5a56", rough=0.4, dust=0.3), "spine_03", 0.0032, 1500, hide=False),
          Part("blood", bags(), bag_paint, "spine_03", 0.0036, 900, hide=False, uv=1.2),
          Part("lines", lines(), M.rubber("3a1210", rough=0.35, dust=0.1), ["spine_03"], 0.0026, 1300, hide=False),
          Part("tools", tools(), M.metal("76746c", rough=0.3, edge="c4c2b8", dust=0.15), ["spine_03", "thigh_r"], 0.0022, 2300, soft=0.001, hide=False))
    return list(k.values())
