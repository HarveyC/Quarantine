"""The Sergeant: still gives orders to a cordon that is gone. Peaked cap over a respirator, a short
officer's coat, and a field radio with nobody on the other end."""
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
GOLD = "9a7a3a"
RADIO = np.array([0, 1.300, -0.225])
HORN = np.array([0.150, 1.640, -0.175])


def coat():
    """Skirts to the knee, split behind; the breastplate goes over the top."""
    k = [Cone((0, 1.10, -0.014), (0, 1.00, -0.020), 0.152, 0.164, (1.10, 0.84)), (Cone((0, 1.00, -0.02), (0, 0.50, -0.040), 0.166, 0.262, (1.06, 0.92)), 0.04), (Ball((0, 0.925, -0.050), (0.205, 0.140, 0.150)), 0.05)]

    def folds(P):
        a = np.arctan2(P[:, 0], P[:, 2] + 0.03)
        return (np.cos(a * 10 + noise(P, 3) * 3) * 0.013 * smooth(1.0, 0.65, P[:, 1])).astype(F) + S.drape(P, 8, (1, 0.45, 1), 0.012, 4)

    def keep(P):
        hem = 0.575 + H.ragged(P, 0.035, off=4) - P[:, 1]
        gap = np.where(P[:, 2] > 0, 0.010 + 0.22 * np.clip(0.97 - P[:, 1], 0, 1) - np.abs(P[:, 0] - 0.02), -1.0)
        vent = np.where((P[:, 2] < 0) & (P[:, 1] < 0.86), 0.012 - np.abs(P[:, 0]), -1.0)
        return np.maximum.reduce([hem, gap, vent, P[:, 1] - 1.12]).astype(F)
    return garment(Union(k, 0.04).disp(folds, 0.024), keep, 0.013)


def coat_paint(c):
    K.cloth(c)
    e = smooth(0.625, 0.620, c.P[:, 1]) * smooth(0.600, 0.605, c.P[:, 1])       # one red line round the hem
    c.col = mix(c.col, M.rgb("7a2620"), e * smooth(0.3, 0.42, fbm(c.P, 30, 3)))


def epaulettes():
    k = []
    for s in (1, -1):
        c = SHO * [s, 1, 1] + [s * -0.010, 0.098, -0.008]
        k.append(Plate([(-0.075, -0.034), (0.070, -0.040), (0.088, 0.0), (0.070, 0.040), (-0.075, 0.034)], 0.013, c, euler(0, 0, s * -14) @ euler(-90) @ np.diag([s, 1, s]), e=0.003, rc=0.004, bend_y=0.16))
    return Union(k)


def braid():
    """Bars on the shoulder boards, fringe, the cap badge, the whistle on its chain."""
    k = []
    for s in (1, -1):
        c = SHO * [s, 1, 1] + [s * -0.010, 0.106, -0.008]
        X = euler(0, 0, s * -14)
        for i in range(3):
            k.append(Box(c + X @ np.array([s * (-0.030 + 0.028 * i), 0.0, 0]), (0.010, 0.008, 0.060), 0.002, X))
        for i in range(9):
            a = c + X @ np.array([s * 0.074 + s * 0.008 * math.cos((i - 4) * 0.4), -0.010, (i - 4) * 0.0088])
            k.append(Rod(a, a - [0, 0.036, 0], 0.0034, 0.001))
    b = HEAD + [0, 0.098, 0.118]
    k += [Plate([(0.0, -0.022), (0.014, -0.010), (0.034, 0.012), (0.012, 0.010), (0.0, 0.024)], 0.008, b, euler(-14), e=0.001, ch=0.002, sym=True)]
    k += [tube([(0.105, 1.395, 0.108), (0.085, 1.345, 0.142), (0.040, 1.345, 0.150)], 0.0032, n=10), Rod((0.036, 1.350, 0.150), (0.036, 1.325, 0.152), 0.0085, 0.002)]
    return Union(k)


def cap():
    """A tall-fronted peaked cap."""
    c = HEAD + [0, 0.060, -0.006]
    Rr = euler(6)
    band = Rod(c + Rr @ np.array([0, -0.022, 0]), c + Rr @ np.array([0, 0.026, 0]), 0.116, 0.004)
    crown = Ball(c + Rr @ np.array([0, 0.060, -0.004]), (0.158, 0.034, 0.170), Rr @ euler(-13))
    s = Union([band, (crown, 0.030)]).disp(lambda P: S.drape(P, 11, (1, 1, 1), 0.007, 3), 0.007)
    return s.cut(Ball(HEAD + [0, -0.006, -0.004], (0.103, 0.104, 0.116)))


def cap_paint(c):
    K.cloth(c)
    q = (c.P - F(HEAD + [0, 0.060, -0.006])) @ F(euler(6))
    b = smooth(0.024, 0.021, q[:, 1]) * smooth(-0.030, -0.026, q[:, 1])
    c.col = mix(c.col, M.rgb("6e1f1a") * (0.75 + 0.5 * fbm(c.P, 40, 3))[:, None], b * 0.95)


def peak():
    c = HEAD + [0, 0.036, 0.092]
    b = Ball(c, (0.098, 0.011, 0.078), euler(30)).disp(lambda P: ((np.abs(P[:, 0]) / 0.095) ** 2 * -0.012).astype(F), 0.014)
    return b.cut(Ball(HEAD + [0, 0.0, -0.004], (0.108, 0.135, 0.114)))


def radio():
    c = RADIO
    k = [Box(c, (0.290, 0.330, 0.125), 0.010, ch=0.012), Box(c + [0, 0.150, -0.010], (0.250, 0.030, 0.090), 0.005)]
    for x, y, r in ((-0.085, 0.090, 0.028), (0.0, 0.090, 0.028), (0.085, 0.095, 0.017), (0.085, 0.050, 0.017)):
        k += [Rod(c + [x, y, -0.060], c + [x, y, -0.080], r, 0.003)]
    for i in range(6):
        k.append(Box(c + [0, -0.030 - 0.020 * i, -0.064], (0.200, 0.009, 0.012), 0.002))
    k += [Rod(c + [-0.115, 0.16, 0.0], c + [-0.115, 0.215, 0.0], 0.013, 0.002), Ring(c + [-0.115, 0.205, 0], (0, 1, 0), 0.014, 0.003)]
    for i in range(5):
        k.append(Ring(c + [-0.115, 0.225 + 0.011 * i, 0], (0, 1, 0), 0.0095, 0.0034))
    k += [tube([c + [-0.115, 0.21, 0], c + [-0.118, 0.55, -0.02], c + [-0.135, 0.88, -0.085]], [0.0062, 0.0046, 0.0030], n=14), Ball(c + [-0.135, 0.885, -0.086], 0.0075)]
    k += [tube([c + [0.11, 0.15, 0.02], (0.140, 1.545, -0.190), HORN - [0, 0.055, 0]], 0.010, n=10)]
    k += [Box((-0.118, 1.415, 0.108), (0.046, 0.118, 0.036), 0.008, euler(-8, 0, 8))]
    from sdf import curve
    pts = curve([c + [-0.10, 0.13, 0.04], (-0.170, 1.565, -0.090), (-0.140, 1.545, 0.050), (-0.120, 1.475, 0.105)], 40)
    k += [Ring(q, norm(np.asarray(pts[min(i + 1, 39)]) - np.asarray(pts[max(i - 1, 0)])), 0.0095, 0.0036) for i, q in enumerate(pts)]
    return Union(k)


def horn():
    """The loudhailer on the left shoulder."""
    d = norm((0.10, 0.10, 1))
    a = HORN
    k = [Cone(a - d * 0.030, a + d * 0.125, 0.026, 0.078).cut(Cone(a + d * 0.0, a + d * 0.135, 0.018, 0.078)), Ring(a + d * 0.122, d, 0.077, 0.006), Rod(a - d * 0.085, a - d * 0.020, 0.036, 0.006), Rod(a + d * 0.02, a + d * 0.080, 0.022, 0.004, 0.012)]
    return Union(k)


def parts():
    k = K.kit(0.60, slim=True)
    Q.drop(k, "helmet", "shield", "shield_rim", "respirator", "thigh", "cap")
    co, co_in = coat()
    rub, met, glass = H.gasmask(0.040, 1, x=0.038, r=0.032)
    Q.put(k,
          Part("coat", co, coat_paint, ["pelvis", "spine_01", "thigh_l", "thigh_r"], 0.0058, 3400, detail=S.weave, soft=0.09, hide=False, drop=co_in),
          Part("boards", epaulettes(), M.cloth("6e1f1a", var=0.3, fade="a05a50", dust=0.4), ["clavicle_l", "clavicle_r"], 0.0034, 520, soft=0.001, hide=False),
          Part("braid", braid(), M.metal(GOLD, rough=0.35, edge="e2c888", dust=0.25), ["clavicle_l", "clavicle_r", "Head", "spine_03"], 0.0022, 1900, soft=0.001, hide=False),
          Part("mask", rub, M.leather("2b211a", rough=0.5, dust=0.2), "Head", 0.0031, 1500, uv=1.4),
          Part("mask_metal", met, M.metal("6b6252", rough=0.4, dust=0.2), "Head", 0.0025, 1400, hide=False),
          Part("lens", glass, M.metal("20262b", rough=0.05, edge="7a858c", m=0.7, dust=0.0), "Head", 0.0024, 220, uv=1.2),
          Part("cap", cap(), cap_paint, "Head", 0.0040, 1500, detail=S.weave, uv=1.3, hide=False),
          Part("peak", peak(), M.leather("131416", rough=0.22, dust=0.1), "Head", 0.0032, 420, uv=1.2, hide=False),
          Part("radio", radio(), M.painted("3f463c", wear=1.0, dust=0.5), "spine_03", 0.0034, 3600, hide=False),
          Part("horn", horn(), K.armour(None, wear=0.8), "spine_03", 0.0034, 1100, hide=False),
          Part("dial", Union([Rod(RADIO + [x, 0.090, -0.079], RADIO + [x, 0.090, -0.082], 0.022, 0.001) for x in (-0.085, 0.0)]), M.glowing("a89468", 2, 0.12), "spine_03", 0.0026, 120, hide=False))
    return list(k.values())
