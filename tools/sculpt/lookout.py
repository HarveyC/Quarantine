"""The Lookout: paid to see you first and shout. Binoculars, a half cape, a cap pulled down over
goggles, a belt of flares, and a signal lamp on the back with its dish turned to whoever pays."""
import math

import numpy as np

import paint as M
import people as H
import soldier as S
import squad as Q
from build import Part
from people import ELB, HEAD, HIP, KNE, SHO, WRI
from runner import garment
from sdf import Ball, Box, Cone, F, Half, Plate, Ring, Rod, Union, euler, fbm, mix, noise, norm, smooth, tube

skeleton = S.skeleton
LAMP = np.array([-0.135, 1.700, -0.235])


def half_cape():
    """Oilcloth over the left shoulder, pinned at the collar."""
    k = [Ball((0.03, 1.475, -0.035), (0.215, 0.085, 0.140)), (Cone((0.050, 1.44, -0.035), (0.075, 0.86, -0.065), 0.180, 0.225, (1.05, 0.85)), 0.05), (Ball(SHO + [0.015, 0.0, 0], (0.115, 0.108, 0.115)), 0.04)]

    def folds(P):
        a = np.arctan2(P[:, 0] - 0.05, P[:, 2] + 0.04)
        return (np.cos(a * 9 + noise(P, 3) * 4) * 0.013 * smooth(1.42, 1.0, P[:, 1])).astype(F) + S.drape(P, 8, (1, 0.5, 1), 0.012, 2)

    def keep(P):
        diag = -(P[:, 0] + 0.050) * 0.8 - (1.50 - P[:, 1]) * np.where(P[:, 2] > 0, 0.42, 0.10) + H.ragged(P, 0.03)
        hem = 0.93 + 0.16 * smooth(-0.05, 0.10, P[:, 2]) + H.ragged(P, 0.12, off=5) - P[:, 1]
        arm = np.where((P[:, 0] > 0.20) & (P[:, 1] < 1.44), 0.02 - np.abs(P[:, 2]) + 0.08, -1.0)
        front = np.where((P[:, 2] > 0.02) & (P[:, 1] < 1.38), 0.22 - 0.4 * np.abs(P[:, 0]), -1.0) * 0.3
        neck = 0.088 - np.hypot(P[:, 0], P[:, 2] + 0.030) + np.where(P[:, 1] < 1.44, -1, 0)
        return np.maximum.reduce([diag, hem, arm, front, neck, P[:, 0] - 0.315, smooth(0.70, 0.76, fbm(P, 9, 3, off=17)) * 0.03 - 0.006]).astype(F)
    return garment(Union(k, 0.04).disp(folds, 0.024), keep, 0.011)


def cape_paint(c):
    M.cloth("6b3a22", var=0.5, fade="a87a55", dust=0.5, rough=0.7)(c)
    P = c.P
    e = smooth(0.52, 0.8, fbm(P, 6, 4, off=8))
    c.col = mix(c.col, M.rgb("241a14"), e * 0.6)


def quilted():
    """A padded jacket."""
    k = [Ball((0, 1.325, -0.010), (0.172, 0.205, 0.120)), (Cone((0, 1.16, -0.010), (0, 0.965, -0.015), 0.148, 0.166, (1.10, 0.84)), 0.05), (Cone((-0.155, 1.468, -0.045), (0.155, 1.468, -0.045), 0.080, 0.080), 0.05), (Cone((0, 1.48, -0.03), (0, 1.565, -0.03), 0.098, 0.100), 0.03)]

    def f(P):
        a = np.abs(np.sin(P[:, 1] * math.pi / 0.052)) ** 0.5
        return ((a - 0.7) * 0.014).astype(F) + S.drape(P, 9, (1, 0.6, 1), 0.012, 4) - (0.012 * smooth(0.008, 0.003, np.abs(P[:, 0])) * (P[:, 2] > 0)).astype(F)

    def keep(P):
        return np.maximum(0.955 + H.ragged(P, 0.03) - P[:, 1], P[:, 1] - 1.555).astype(F)
    return garment(Union(k, 0.04).disp(f, 0.018), keep, 0.014)


def binoculars():
    c = np.array([-0.030, 1.265, 0.176])
    Rr = euler(-8, 0, 6)
    k = []
    for s in (1, -1):
        o = c + Rr @ np.array([s * 0.036, 0, 0])
        up = Rr @ np.array([0, 1.0, 0])
        k += [Rod(o - up * 0.068, o - up * 0.018, 0.031, 0.004), Rod(o - up * 0.020, o + up * 0.034, 0.025, 0.004, 0.020), Rod(o + up * 0.032, o + up * 0.056, 0.0185, 0.003), Ring(o - up * 0.064, up, 0.030, 0.0035)]
    k += [Box(c + Rr @ np.array([0, 0.004, 0]), (0.040, 0.046, 0.026), 0.005, Rr), Rod(c + Rr @ np.array([0, -0.03, 0.012]), c + Rr @ np.array([0, 0.045, 0.012]), 0.009, 0.002)]
    return Union(k)


def straps():
    a = [H.strap([(s * 0.052 - 0.03, 1.305, 0.166), (s * 0.075, 1.42, 0.118), (s * 0.090, 1.545, 0.010), (s * 0.055, 1.545, -0.105), (0, 1.520, -0.135)], 0.008, 0.45, 20) for s in (1, -1)]
    for s in (1, -1):       # the lamp pack's
        a.append(H.strap([(s * 0.105, 1.10, 0.110), (s * 0.112, 1.30, 0.128), (s * 0.115, 1.45, 0.085), (s * 0.112, 1.545, -0.030), (s * 0.105, 1.48, -0.140)], 0.0165, 0.42, 24))
    a.append(Ring((0, 1.000, -0.022), (0, 1, 0), 0.168, 0.010, 2.6, (1.14, 0.90)))
    return Union(a)


def flares():
    """Red sticks in loops round the belt, a brass-mouthed flare pistol on the thigh."""
    k = []
    for a in (-62, -46, -30, -14, 14, 30, 46):
        t = math.radians(a)
        c = np.array([0.200 * math.sin(t), 0.990, 0.165 * math.cos(t) - 0.018])
        k.append(Rod(c - [0, 0.050, 0], c + [0, 0.062, 0], 0.0135, 0.002))
    return Union(k)


def flare_caps():
    k = []
    for a in (-62, -46, -30, -14, 14, 30, 46):
        t = math.radians(a)
        c = np.array([0.200 * math.sin(t), 0.990, 0.165 * math.cos(t) - 0.018])
        k += [Rod(c + [0, 0.052, 0], c + [0, 0.068, 0], 0.0150, 0.002), Rod(c - [0, 0.054, 0], c - [0, 0.044, 0], 0.0150, 0.002)]
    c = HIP * [-1, 1, 1] + [-0.118, -0.120, 0.010]
    k += [Rod(c + [0, -0.110, 0.02], c + [0, 0.020, 0.010], 0.022, 0.003), Ring(c + [0, -0.108, 0.02], (0, 1, 0), 0.022, 0.004), tube([c + [0, 0.02, 0.0], c + [0, 0.055, -0.015], c + [0, 0.085, -0.055]], 0.0135, n=8)]
    return Union(k)


def cap():
    """A dock worker's cap with a long bill."""
    c = HEAD + [0, 0.052, -0.010]
    Rr = euler(7)
    dome = Union([Ball(c + [0, 0.018, -0.004], (0.115, 0.082, 0.130)), (Rod(c + [0, -0.022, 0], c + [0, 0.010, 0], 0.112, 0.006).disp(lambda P: P[:, 0] * 0, 0.0), 0.02)], 0.02).disp(lambda P: S.drape(P, 12, (1, 1, 1), 0.012, 3) - 0.003 * smooth(0.004, 0.002, np.abs(P[:, 0])), 0.012)
    bill = Ball(c + Rr @ np.array([0, -0.026, 0.120]), (0.092, 0.0125, 0.098), Rr).disp(lambda P: ((np.abs(P[:, 0]) / 0.09) ** 2 * -0.012).astype(F), 0.014)
    return Union([dome, (bill, 0.006)]).cut(Ball(HEAD + [0, -0.012, -0.004], (0.102, 0.104, 0.116)))


def scarf():
    k = [Ball(HEAD + [0, -0.052, 0.022], (0.094, 0.074, 0.106)), (Ring((0, 1.545, -0.018), norm((0, 1, 0.2)), 0.090, 0.030, 1.0, (1.12, 1.08)), 0.02), (Ring((0, 1.575, -0.012), norm((0.1, 1, 0.3)), 0.080, 0.024, 1.0, (1.12, 1.08)), 0.02)]
    k += [(tube([(-0.075, 1.52, 0.070), (-0.085, 1.42, 0.140), (-0.095, 1.300, 0.155)], [0.022, 0.034, 0.026], n=10, flat=(1.3, 0.35)), 0.012)]
    return Union(k, 0.02).disp(lambda P: S.drape(P, 14, (0.6, 1.2, 0.6), 0.014, 5) + S.creases(P, HEAD + [0, -0.12, 0], 0.11, 2.6, 0.004, off=7), 0.016)


def lamp_pack():
    """Battery box, a mast, and the shuttered lamp that looks over the right shoulder."""
    c = np.array([0, 1.330, -0.205])
    k = [Box(c, (0.250, 0.260, 0.110), 0.010, ch=0.012), Box(c + [0, -0.100, -0.062], (0.190, 0.040, 0.020), 0.004)]
    for x in (-0.075, 0, 0.075):
        k.append(Rod(c + [x, 0.060, -0.062], c + [x, -0.065, -0.062], 0.026, 0.004))
    k += [Rod((-0.135, 1.26, -0.235), LAMP - [0, 0.070, 0], 0.0125, 0.003), Box((-0.135, 1.42, -0.225), (0.040, 0.030, 0.050), 0.004)]
    for s in (1, -1):
        k.append(Box(LAMP + [s * 0.092, -0.010, 0], (0.010, 0.085, 0.030), 0.003))
    k += [Box(LAMP + [0, -0.075, 0], (0.194, 0.012, 0.030), 0.003)]
    k += [tube([c + [-0.09, 0.13, 0.0], (-0.045, 1.55, -0.28), LAMP + [0.03, -0.03, -0.095]], 0.0065, n=12)]
    return Union(k)


def lamp_can():
    k = [Rod(LAMP - [0, 0, 0.060], LAMP + [0, 0, 0.050], 0.082, 0.010).cut(Rod(LAMP + [0, 0, 0.010], LAMP + [0, 0, 0.08], 0.074, 0.002)), Ball(LAMP - [0, 0, 0.055], (0.070, 0.070, 0.045)), Ring(LAMP + [0, 0, 0.049], (0, 0, 1), 0.079, 0.006)]
    for i in range(5):      # shutters, half open
        y = -0.056 + 0.028 * i
        w = 2 * math.sqrt(0.074 ** 2 - y * y)
        k.append(Box(LAMP + [0, y, 0.040], (w, 0.013, 0.004), 0.001, euler(35)))
    for i in range(4):
        k.append(Ring(LAMP - [0, 0, 0.010 + 0.013 * i], (0, 0, 1), 0.083, 0.003))
    return Union(k)


def parts():
    k = H.base({"trousers": M.cloth("4c4736", var=0.6, fade="8c8468", dust=0.8), "glove": M.leather("3a2a1c", dust=0.3, top=0), "boot": M.leather("30261c", dust=0.55), "sleeve": M.cloth("555a4a", var=0.5, fade="8c8e78", dust=0.5)}, 0.68, ("trousers", "sleeve", "glove", "boot", "boot_hard"))
    qj, qj_in = quilted()
    hc, hc_in = half_cape()
    rim, glass = Q.goggles(0.031, 0.037, -0.002, 0.100)
    lt = M.leather("3a2a1b", dust=0.4)
    wool = M.cloth("857d6a", var=0.5, fade="b5ac94", dust=0.4)
    return list(k.values()) + [
        Part("jacket", qj, M.cloth("555a4a", var=0.5, fade="8c8e78", dust=0.5), H.SP + ["pelvis", "clavicle_l", "clavicle_r"], 0.0060, 3000, detail=S.weave, soft=0.045, drop=qj_in),
        Part("half_cape", hc, cape_paint, ["spine_02", "spine_03", "clavicle_l", "pelvis"], 0.0056, 2800, detail=S.weave, soft=0.06, hide=False, drop=hc_in),
        Part("straps", straps(), lt, H.SP + ["pelvis"], 0.0034, 1900, soft=0.035, hide=False),
        Part("binoculars", binoculars(), M.painted("2f322e", wear=0.9, dust=0.3), "spine_03", 0.0030, 1500, hide=False),
        Part("bino_glass", Union([Rod(np.array([-0.030 + s * 0.036, 1.196, 0.186]), np.array([-0.030 + s * 0.036, 1.200, 0.186]), 0.026, 0.001) for s in (1, -1)]), M.metal("6a7f9a", rough=0.05, m=0.7, dust=0.0), "spine_03", 0.003, 120, hide=False),
        Part("flares", flares(), M.painted("8c1f18", wear=0.4, dust=0.25), "pelvis", 0.0032, 700, hide=False),
        Part("brass", flare_caps(), M.metal("7a6238", rough=0.45, edge="cdb078", dust=0.3), ["pelvis", "thigh_r"], 0.0030, 1500, soft=0.001, hide=False),
        Part("lamp_pack", lamp_pack(), M.painted("54564a", wear=1.0, dust=0.5), "spine_03", 0.0038, 2000, hide=False),
        Part("lamp_can", lamp_can(), M.painted("7c7f72", wear=1.0, dust=0.35), "spine_03", 0.0034, 2100, hide=False, uv=1.1),
        Part("lamp", Rod(LAMP + [0, 0, 0.012], LAMP + [0, 0, 0.022], 0.0735, 0.003), M.glowing("d8bd86", 2, 0.55), "spine_03", 0.0036, 220, hide=False),
        Part("head", H.skull_cap(), M.cloth("2a2823", var=0.3), ["neck_01", "Head"], 0.005, 450, soft=0.03),
        Part("scarf", scarf(), wool, ["spine_03", "neck_01", "Head"], 0.0044, 2100, detail=S.weave, soft=0.04, uv=1.1),
        Part("cap", cap(), M.cloth("2e3b40", var=0.4, fade="74858a", dust=0.5), "Head", 0.0040, 1500, detail=S.weave, uv=1.2, hide=False),
        Part("goggle_rim", rim, M.metal("5a4a30", rough=0.45, dust=0.25), "Head", 0.0026, 900, uv=1.3, hide=False),
        Part("goggles", glass, M.metal("7a4a18", rough=0.06, edge="c08a40", m=0.6, dust=0.0), "Head", 0.0025, 260, uv=1.2, hide=False),
        Part("kneepad", S.kneepad(), lt, ["thigh_l", "calf_l"], 0.0036, 600, mirror=True, soft=0.05),
    ]
