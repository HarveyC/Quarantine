"""Colonel Hale: the cordon's commander, who held the line until it held him. Still in the cap and the
long coat. The left arm went into the barrier with the Bloom behind it and came out with a length of
the barrier attached; the right one still points a rifle where he is told to."""
import math

import numpy as np

import guns
import infected as I
import paint as M
import people as H
import security as K
import sergeant as G
import soldier as S
import squad as Q
from anim import Clip, keys
from build import Part
from people import ELB, FIST, FIST_L, HEAD, HIP, KNE, SHO, WRI
from runner import garment, shelf
from sdf import Ball, Box, Cone, F, Half, Plate, Ring, Rod, Union, cells, curve, euler, fbm, frame, mix, noise, norm, ridge, smooth, tube

MUZ = FIST + [0, 0.056, 0.645]
PALM_C = WRI + [0.085, -0.010, 0.0]
CLAW = [(np.array([0.150, 0.000, z]), np.array(d, float)) for z, d in ((0.100, (1, -0.10, 0.30)), (0.028, (1, -0.04, 0.05)), (-0.052, (1, -0.10, -0.24)))]
THUMB = (np.array([0.040, -0.075, 0.105]), np.array([0.62, -0.50, 0.70]))
CHUNK = PALM_C + [0.150, -0.150, 0.01]


def skeleton():
    ex = [("rifle", "hand_r", FIST, FIST + [0, 0, 0.3]), ("muzzle", "rifle", MUZ, MUZ + [0, 0, 0.1]), ("chunk", "hand_l", CHUNK, CHUNK + [0, 0.1, 0]), ("whip0", "spine_03", G.RADIO + [-0.115, 0.21, 0], G.RADIO + [-0.13, 0.88, -0.08]), ("whip1", "spine_03", G.RADIO + [0.115, 0.17, 0], G.RADIO + [0.15, 0.70, -0.06])]
    for i, (o, d) in enumerate(CLAW):
        a = WRI + o
        b = a + norm(d) * 0.130
        ex += [("cl%d" % i, "hand_l", a, b), ("cm%d" % i, "cl%d" % i, b, b + norm(d + [0, -0.35, 0]) * 0.16)]
    a = WRI + THUMB[0]
    ex.append(("cl3", "hand_l", a, a + norm(THUMB[1]) * 0.15))
    return H.skeleton(True, extra=ex)


# --- the arm --------------------------------------------------------------------------------------------

def great_arm():
    """Ropes of tissue from the shoulder down, all of it running into the hand."""
    up = lambda t: SHO * (1 - t) + ELB * t
    lo = lambda t: ELB * (1 - t) + WRI * t
    k = [Ball(SHO + [0.01, 0.015, 0], (0.130, 0.122, 0.122)), (Cone(up(0.1), up(1.0), 0.098, 0.090), 0.05), (Ball(ELB + [0.01, -0.005, -0.01], (0.105, 0.100, 0.105)), 0.05), (Cone(lo(0.1), lo(0.75), 0.110, 0.148, (1.0, 1.05)), 0.05), (Ball(lo(0.62) + [0, -0.010, 0], (0.140, 0.140, 0.155)), 0.05), (Ball(PALM_C, (0.115, 0.082, 0.128)), 0.06)]
    for i in range(6):
        a = i * math.pi / 3 + 0.4
        g = lambda t, r, tw: SHO * (1 - t) + WRI * t + np.array([0, math.cos(a + tw * t), math.sin(a + tw * t)]) * r
        k.append((tube([g(0.02, 0.095, 1.4), g(0.28, 0.080, 1.4), g(0.52, 0.090, 1.4), g(0.80, 0.135, 1.4), g(1.02, 0.095, 1.4)], [0.030, 0.026, 0.030, 0.042, 0.034], n=26), 0.022))
    for o, d in CLAW:
        k.append((Ball(WRI + o, (0.052, 0.046, 0.044)), 0.03))
    k.append((Ball(WRI + THUMB[0], 0.048), 0.03))
    k.append((Cone(SHO + [-0.05, 0.03, 0.02], (0.075, 1.500, 0.070), 0.080, 0.045), 0.05))
    k.append((Cone(SHO + [-0.05, 0.04, -0.03], (0.060, 1.560, -0.050), 0.080, 0.045), 0.05))
    return Union(k, 0.05).disp(lambda P: (fbm(P, 12, 3) - 0.5) * 0.024 + ridge(P, 14, 3, s=(0.35, 1, 1), off=6) ** 5 * 0.010, 0.022)


def claw(i):
    """Knuckle, then concrete-coloured horn."""
    o, d = CLAW[i] if i < 3 else THUMB
    a = WRI + o
    d = norm(d)
    L = 0.130 if i < 3 else 0.10
    b = a + d * L
    e = b + norm(d + [0, -0.35, 0]) * (0.165 if i < 3 else 0.13)
    m = (b + e) / 2 + [0, 0.014, 0]
    skin = Union([tube([a - d * 0.03, a + d * L * 0.5 + [0, 0.010, 0], b, b + (e - b) * 0.25], [0.043, 0.036, 0.040, 0.026], n=12, k=0.01)]).disp(lambda P: (fbm(P, 24, 3) - 0.5) * 0.014, 0.010)
    horn = tube([b + d * 0.005 + [0, 0.008, 0], m, e], [0.036, 0.026, 0.002], n=12, flat=(1.0, 0.85)).disp(lambda P: (ridge(P, 40, 2, s=(0.3, 1, 1), off=3) ** 3 * 0.005).astype(F), 0.006)
    return skin, horn


def claw_w(i):
    n = ["hand_l", "cl%d" % i] + (["cm%d" % i] if i < 3 else [])
    return n


BC = ELB * 0.46 + WRI * 0.54 + [0.010, 0.158, 0.0]
BR = euler(0, 0, 2)


def barrier():
    """A panel of the cordon's own barrier, through him and out the other side."""
    k = [Plate([(-0.25, -0.165), (0.18, -0.175), (0.255, -0.110), (0.262, 0.05), (0.215, 0.165), (0.02, 0.172), (-0.06, 0.150), (-0.245, 0.168)], 0.026, BC, BR @ euler(-90), e=0.004, rc=0.006)]
    for z in (-0.145, 0.142):
        k.append(Box(BC + [0.0, 0.016, z], (0.47, 0.030, 0.030), 0.006, BR @ euler(0, 2 if z > 0 else -1, 0), ch=0.005))
    for x in (-0.20, 0.02, 0.19):
        k.append(Box(BC + [x, 0.014, 0], (0.030, 0.026, 0.30), 0.005, BR))
    holes = Union([Ball(BC + [x, 0.01, z], (r, 0.05, r)) for x, z, r in ((-0.10, 0.06, 0.012), (0.10, -0.07, 0.014), (0.13, 0.03, 0.011), (-0.05, -0.09, 0.012))])
    return Union(k, 0.002).cut(holes, 0.004).disp(lambda P: ((noise(P, 7, off=2) - 0.5) * 0.016).astype(F), 0.010)


def barrier_paint(c):
    """White over red, like everything the cordon owned."""
    M.painted("a39c8c", wear=1.2, steel="6b6259", primer="5a3324", rough=0.6, dust=0.5)(c)
    q = (c.P - F(BC))
    u = (q[:, 0] + q[:, 2] * 0.8) / 0.165 % 1.0
    on = smooth(0.48, 0.50, u) * smooth(1.0, 0.98, u) * (q[:, 1] > 0.004) * smooth(0.34, 0.44, fbm(c.P, 22, 4, off=9))
    c.col = mix(c.col, M.rgb("7c221b") * (0.75 + 0.5 * fbm(c.P, 40, 3))[:, None], on * 0.95)


def barbed():
    """The wire that came with it."""
    k = []
    g = np.random.default_rng(8)
    pts = []
    for i in range(64):
        t = i / 63
        x = 0.03 + 0.27 * t
        r = 0.150 + 0.036 * math.sin(t * math.pi) + 0.006 * math.sin(i * 1.7)
        a = t * 2 * math.pi * 3.6
        pts.append(np.array([ELB[0] + x, ELB[1] + math.cos(a) * r * 1.02 + 0.012, ELB[2] + math.sin(a) * r * 1.12]))
    k.append(tube(pts, 0.0042, n=150))
    for i in range(3, 62, 3):
        d = norm(pts[i + 1] - pts[i - 1])
        o = norm(np.cross(d, g.normal(size=3)))
        w = np.cross(d, o)
        for q in (o, w):
            k.append(Rod(pts[i] - q * 0.021, pts[i] + q * 0.021, 0.0028, 0.0004, 0.0008))
    return Union(k)


def chunk():
    """Whatever wall was nearest."""
    c = CHUNK
    b = Union([Box(c, (0.30, 0.23, 0.26), 0.02, euler(14, 25, 9)), (Box(c + [0.05, 0.05, 0.04], (0.22, 0.20, 0.20), 0.02, euler(-24, 60, 30)), 0.01)]).disp(lambda P: ((fbm(P, 11, 3) - 0.5) * 0.050).astype(F), 0.034)
    return b


def rebar():
    c = CHUNK
    return Union([tube([c + a, c + (np.array(a) + b) / 2 + [0.01, 0.01, 0], c + b], 0.0085, n=8) for a, b in (([-0.05, 0.03, 0.05], [0.06, 0.05, 0.25]), ([0.05, -0.03, 0.02], [0.24, -0.09, 0.09]), ([0.02, 0.02, -0.04], [0.05, 0.12, -0.24]))])


# --- the coat -----------------------------------------------------------------------------------------------

def coat():
    """Full length, thrown open; the left shoulder went when the arm did."""
    k = [Ball((0, 1.32, -0.020), (0.205, 0.225, 0.158)), (Cone((0, 1.16, -0.016), (0, 1.00, -0.022), 0.172, 0.182, (1.10, 0.86)), 0.05), (Cone((0, 1.00, -0.02), (0, 0.22, -0.070), 0.180, 0.350, (1.04, 0.94)), 0.05), (Ball((0, 0.925, -0.055), (0.222, 0.155, 0.165)), 0.05)]
    k += [(Cone((-0.17, 1.480, -0.045), (0.17, 1.480, -0.045), 0.094, 0.094, (1, 0.95)), 0.05), (Cone((0, 1.50, -0.035), (0, 1.690, -0.070), 0.104, 0.160, (1.10, 1.0)), 0.03)]
    k += [(Cone(SHO * [-1, 1, 1] + [0.04, 0, 0], ELB * [-1, 1, 1] + [0.0, 0, 0], 0.104, 0.092), 0.04)]

    def folds(P):
        a = np.arctan2(P[:, 0], P[:, 2] + 0.03)
        return (np.cos(a * 9 + noise(P, 2.6) * 4) * 0.020 * smooth(1.05, 0.6, P[:, 1])).astype(F) + S.drape(P, 7, (1, 0.4, 1), 0.016, 4) + S.creases(P, (0, 1.05, 0), 0.10, 1.6, 0.006, off=6)

    def keep(P):
        hem = 0.235 + H.ragged(P, 0.15 + 0.0, off=4) + 0.10 * smooth(0.05, 0.25, P[:, 0]) - P[:, 1]
        front = np.where(P[:, 2] > 0, 0.082 + 0.10 * np.clip(1.0 - P[:, 1], 0, 1) + H.ragged(P, 0.02, off=2) - np.abs(P[:, 0]), -1.0)
        vent = np.where((P[:, 2] < 0) & (P[:, 1] < 0.80), 0.010 + 0.05 * (0.80 - P[:, 1]) - np.abs(P[:, 0] + 0.01), -1.0)
        neck = np.maximum(0.090 + 0.40 * np.clip(P[:, 1] - 1.53, 0, 1) - np.hypot(P[:, 0], P[:, 2] + 0.034) + np.where(P[:, 1] < 1.44, -1, 0), P[:, 1] - (1.672 - 0.40 * np.maximum(P[:, 2], 0)))
        tear = 0.150 + 0.05 * (fbm(P, 16, 3, off=8) - 0.5) - np.linalg.norm(P - F(SHO + [0.035, 0.020, 0.0]), axis=1)
        arm = np.maximum(-P[:, 0] - 0.45, -1)
        return np.maximum.reduce([hem, front, vent, neck, tear, arm]).astype(F)
    return garment(Union(k, 0.04).disp(folds, 0.034), keep, 0.013)


def coat_paint(inside):
    def f(c):
        M.cloth("15171d", var=0.35, fade="474a52", dust=0.45, top=0.7)(c)
        P = c.P
        i = inside(P, None).astype(F)
        c.col = mix(c.col, M.rgb("5d1815") * (0.7 + 0.6 * fbm(P, 14, 3))[:, None], i * 0.95)
        n = smooth(0.35, 0.6, fbm(P, 9, 4, off=7) + 0.5 * smooth(0.75, 0.25, P[:, 1]) - 0.15)
        c.col = mix(c.col, M.rgb("5b5040"), n * 0.45 * (1 - i))
        near = smooth(0.26, 0.10, np.linalg.norm(P - F(SHO + [0.03, 0.02, 0]), axis=1))
        c.col = mix(c.col, M.rgb("12211f"), near * smooth(0.35, 0.6, fbm(P, 20, 3)) * 0.8)
    return f


def lapels():
    """Facings turned back, in the lining's red, and two rows of buttons nobody does up."""
    k = []
    for s in (1, -1):
        if s > 0:
            continue
        k.append(tube([(s * 0.095, 1.555, 0.072), (s * 0.118, 1.46, 0.112), (s * 0.108, 1.36, 0.142), (s * 0.100, 1.24, 0.142)], [0.016, 0.040, 0.034, 0.010], n=14, flat=(1.0, 0.28), z=(s * 0.35, 0.25, 1)))
    return Union(k)


def gold():
    """The gorget, the cap badge, one shoulder board and its cord."""
    k = [Plate([(0.0, -0.022), (0.014, -0.010), (0.044, 0.014), (0.012, 0.012), (0.0, 0.030)], 0.009, HEAD + [0, 0.100, 0.120], euler(-14), e=0.001, ch=0.002, sym=True)]
    k += [Ring(HEAD + [0, 0.052, 0.004], euler(6) @ np.array([0, 1.0, 0]), 0.118, 0.0048)]
    s = -1
    c = SHO * [s, 1, 1] + [s * -0.005, 0.114, -0.010]
    X = euler(0, 0, s * -14)
    for i in range(4):
        k.append(Box(c + X @ np.array([s * (-0.046 + 0.026 * i), 0.007, 0]), (0.010, 0.008, 0.066), 0.002, X))
    for i in range(11):
        a = c + X @ np.array([s * 0.082 + s * 0.010 * math.cos((i - 5) * 0.35), -0.006, (i - 5) * 0.0088])
        k.append(Rod(a, a - [0, 0.050, 0], 0.0038, 0.001))
    for j, sag in enumerate((0.13, 0.19)):
        pts = curve([(-0.185, 1.530, 0.045), (-0.175, 1.42 - sag * 0.6, 0.150), (-0.10, 1.40 - sag, 0.165), (-0.050, 1.400 - 0.02 * j, 0.150)], 26)
        for i, q in enumerate(pts[:-1]):
            k.append(Ball((np.array(q) + pts[i + 1]) / 2, (0.0060, 0.0092, 0.0060), frame(np.array(pts[i + 1]) - q) @ euler(0, 0, 24)))
    k += [Cone((-0.050, 1.40 - 0.02 * j, 0.150), (-0.050, 1.35 - 0.02 * j, 0.156), 0.006, 0.009) for j in (0, 1)]
    for i in range(3):          # medals: he was very good at this
        c = np.array([-0.128 + 0.034 * i, 1.330 - 0.004 * i, 0.158])
        k += [Rod(c, c + [0, 0, 0.005], 0.0135, 0.002)]
    return Union(k)


def ribbons():
    return Union([Box((-0.128 + 0.034 * i, 1.360 - 0.004 * i, 0.156), (0.022, 0.044, 0.006), 0.002) for i in range(3)])


def board():
    s = -1
    c = SHO * [s, 1, 1] + [s * -0.005, 0.106, -0.010]
    return Plate([(-0.085, -0.038), (0.074, -0.044), (0.094, 0.0), (0.074, 0.044), (-0.085, 0.038)], 0.014, c, euler(0, 0, s * -14) @ euler(-90) @ np.diag([s, 1, s]), e=0.003, rc=0.004, bend_y=0.16)


def whips():
    c = G.RADIO
    a, b = c + [-0.115, 0.21, 0], c + [0.115, 0.15, 0]
    k = [tube([a, a + [-0.005, 0.40, -0.03], a + [-0.025, 0.80, -0.10]], [0.0070, 0.0052, 0.0034], n=14), Ball(a + [-0.025, 0.805, -0.101], 0.0085)]
    w = [tube([b, b + [0.010, 0.30, -0.02], b + [0.035, 0.56, -0.06]], [0.0080, 0.0056, 0.0036], n=12), Ring(b + [0.0, 0.05, 0], (0, 1, 0), 0.0115, 0.004)]
    c, X = b + [0.030, 0.50, -0.055], euler(0, 60, 0)
    fl = Box(c + X @ np.array([0.078, 0, 0]), (0.156, 0.104, 0.012), 0.002, X).cut(Box(c + X @ np.array([0.172, 0, 0]), (0.070, 0.070, 0.05), 0.001, X @ euler(0, 0, 45)))
    return Union(k), Union(w), fl


def pennant(c):
    M.cloth("a39a86", var=0.4, fade="c0b8a4", dust=0.4)(c)
    b = G.RADIO + np.array([0.115, 0.15, 0]) + [0.030, 0.50, -0.055]
    c.col = mix(c.col, M.rgb("7c221b"), smooth(0.019, 0.016, np.abs(c.P[:, 1] - b[1])))


def parts():
    k = K.kit(0.62, slim=True)
    Q.split(k, "cap"), Q.split(k, "forearm"), Q.split(k, "sleeve"), Q.split(k, "glove")
    Q.drop(k, "helmet", "shield", "shield_rim", "respirator", "cap_l", "cap_r", "forearm_l", "sleeve_l", "glove_l", "thigh")
    k["sleeve_r"].node = k["sleeve_r"].node.grow(-0.012)
    k["cuirass"].mat = K.armour(lambda P: K.band(0.065, 0.0135)(P) + K.band(0.037, 0.004)(P), wear=1.0, col="a9a596", dust=0.45, blood=0.45)
    for n in ("forearm_r", "shin"):
        k[n].mat = K.armour(None, wear=1.0, col="a9a596", dust=0.5)
    co, inside = coat()
    rub, met, glass = H.gasmask(0.045, 1, x=0.038, r=0.033)
    BROKE = Ball(HEAD + [0.088, 0.010, 0.060], (0.070, 0.085, 0.085)).disp(lambda P: (fbm(P, 26, 3) - 0.5) * 0.05, 0.03)
    sk = lambda P: smooth(0.13, 0.03, np.linalg.norm(P - F(HEAD + [0.075, 0.0, 0.03]), axis=1)) + smooth(1.62, 1.56, P[:, 1])
    arm = ["spine_03", "neck_01", "clavicle_l", "upperarm_l", "lowerarm_l", "hand_l"]
    arm_n = lambda P: np.clip(0.25 + 0.6 * smooth(0.5, 0.7, fbm(P, 6, 3, off=4)), 0, 1)
    flesh = M.flesh("6f6d60", dark="1c1a1a", bloom=arm_n, wet=0.45)
    e0, w0 = SHO, WRI
    sh = lambda p, u, o, r, t=0.011: shelf(np.asarray(p, float), norm(u), norm(o), r, t)
    grow = Union([S.tumour([SHO + p for p in ([-0.11, 0.075, 0.05], [-0.05, 0.110, 0.0], [0.02, 0.105, -0.05], [0.09, 0.060, -0.08])], [0.045, 0.062, 0.058, 0.036], 3), S.tumour([HEAD + [0.050, -0.150, 0.055], HEAD + [0.078, -0.080, 0.040], HEAD + [0.096, -0.010, 0.010], HEAD + [0.092, 0.050, -0.030]], [0.034, 0.030, 0.026, 0.018], 5)]
                 + [sh(SHO + [0.055, 0.105, 0.035], (0.35, 1, 0.1), (1, 0.1, 0.35), 0.105, 0.013), sh(SHO + [0.040, 0.140, -0.050], (0.2, 1, -0.2), (0.8, 0.2, -0.8), 0.098, 0.013), sh(SHO + [-0.030, 0.150, 0.020], (0.0, 1, 0.25), (0.3, 0.2, 1), 0.074), sh(SHO + [0.105, 0.060, 0.010], (0.6, 1, 0), (1, -0.2, 0.0), 0.088, 0.012), sh(SHO + [-0.070, 0.165, -0.045], (-0.1, 1, -0.2), (-0.1, 0.4, -1), 0.070)]
                 + [sh(HEAD + [0.090, -0.020, 0.020], (0.3, 1, 0.1), (1, 0.1, 0.5), 0.052, 0.008), sh(HEAD + [0.098, 0.030, -0.020], (0.4, 1, 0), (1, 0.2, -0.1), 0.044, 0.007), sh(HEAD + [0.080, -0.075, 0.045], (0.2, 1, 0.2), (0.8, 0, 0.8), 0.046, 0.008)], 0.008)
    grow_arm = Union([sh(ELB + [0.02, -0.02, -0.085], (-0.4, 0.3, -1), (0.6, 0.5, -0.5), 0.060), sh(ELB + [0.16, -0.10, 0.110], (-0.3, -0.7, 0.8), (0.5, -0.5, 0.6), 0.070), sh(ELB + [0.09, -0.115, 0.030], (-0.5, -1, 0.1), (0.8, -0.5, 0.2), 0.062), S.tumour([ELB + [0.0, -0.09, 0.02], ELB + [0.08, -0.13, 0.03], ELB + [0.17, -0.13, 0.05]], [0.030, 0.042, 0.030], 9)], 0.008)
    sacs = I.sac_balls([(SHO + p, r) for p, r in (([0.055, 0.045, 0.095], 0.036), ([0.000, 0.060, 0.110], 0.026), ([0.105, 0.000, 0.085], 0.024), ([0.060, 0.030, -0.115], 0.034), ([0.010, 0.090, -0.115], 0.024))] + [(ELB + p, r) for p, r in (([0.12, -0.155, -0.03], 0.034), ([0.17, -0.145, -0.075], 0.026), ([0.06, -0.120, -0.055], 0.024))])
    w0_, w1_, fl = whips()
    d = guns.lmg()
    gm = {"paint": M.painted("33342f", 0.9, primer=None, dust=0.1, rough=0.45), "poly": M.rubber("1d1e20", 0.7, dust=0.1), "metal": M.metal("3a3b3e", 0.36, dust=0.05), "dark": M.painted("3a382f", 0.8, primer=None, dust=0.1), "shells": M.metal("8c6a34", rough=0.3, edge="d8b878", dust=0.1)}
    gt = {"paint": 700, "poly": 700, "metal": 1200, "dark": 360, "shells": 260}
    Q.put(k,
          Part("coat", co, coat_paint(inside), ["spine_01", "spine_02", "spine_03", "pelvis", "neck_01", "clavicle_l", "clavicle_r", "upperarm_r"] + H.TAIL_BONES, 0.0062, 6800, detail=S.weave, soft=0.055, hide=False),
          Part("lapel", lapels(), M.cloth("6b1b17", var=0.3, fade="9a4a40", dust=0.35), ["spine_02", "spine_03"], 0.0036, 420, detail=S.weave, soft=0.04, hide=False),
          Part("board", board(), M.cloth("6e1f1a", var=0.3, fade="a05a50", dust=0.3), "clavicle_r", 0.0034, 260, hide=False),
          Part("gold", gold(), M.metal("a27a34", rough=0.30, edge="ecd090", dust=0.15), ["clavicle_r", "Head", "spine_03"], 0.0022, 2600, soft=0.001, hide=False),
          Part("ribbons", ribbons(), M.cloth("6b1b17", var=0.5, fade="b0a070"), "spine_03", 0.0024, 160, hide=False),
          Part("skull", K.head().cut(Union([Half(HEAD + [-0.012, 0, 0], (-1, 0, 0)) if False else Half(HEAD + [0, 0, -0.045], (0, 0, -1)), Half(HEAD + [0, 0.080, 0], (0, 1, 0))])), M.flesh("8c8a7a", bloom=sk, wet=0.3), ["neck_01", "Head"], 0.0034, 2000, detail=I.skin_detail, uv=1.5, soft=0.02),
          Part("teeth", K.teeth(), M.bone(), "Head", 0.002, 320, uv=1.2, hide=False),
          Part("eye", K.eye(1, 0.0135), M.glowing("8ff5dc", 1, 0.95), "Head", 0.0024, 100, hide=False),
          Part("mask", rub.cut(BROKE), M.leather("1d1917", rough=0.4, dust=0.15), "Head", 0.0031, 1500, uv=1.4, hide=False),
          Part("mask_metal", met.cut(BROKE), M.metal("6b6252", rough=0.4, dust=0.2), "Head", 0.0025, 1300, hide=False),
          Part("lens", glass.cut(BROKE), M.metal("20262b", rough=0.05, edge="7a858c", m=0.7, dust=0.0), "Head", 0.0024, 160, uv=1.2),
          Part("hat", G.cap(), hat_paint, "Head", 0.0038, 1700, detail=S.weave, uv=1.3, hide=False),
          Part("peak", G.peak(), M.leather("0f1011", rough=0.18, dust=0.08), "Head", 0.0032, 420, uv=1.2, hide=False),
          Part("arm", great_arm(), flesh, arm, 0.0058, 5200, detail=I.skin_detail, soft=0.05, uv=1.1, hide=False),
          Part("growth", grow, M.growth(glow=0.45), ["spine_03", "clavicle_l", "upperarm_l", "neck_01", "Head"], 0.0044, 4600, soft=0.03, uv=1.0, hide=False),
          Part("growth_arm", grow_arm, M.growth(glow=0.45), ["lowerarm_l", "upperarm_l"], 0.0044, 1500, soft=0.03, uv=0.9, hide=False),
          Part("sacs", sacs, M.sac(), ["clavicle_l", "upperarm_l", "lowerarm_l"], 0.0040, 900, soft=0.02, uv=0.8, hide=False),
          Part("spurs", S.spikes(SHO + [0.02, 0.130, -0.02], [(0.5, 1, -0.3), (0.05, 1, -0.5), (0.9, 0.7, 0.1), (-0.25, 1, 0.1), (0.7, 0.9, -0.6)], 0.26, 0.021), M.crystal(0.75), "clavicle_l", 0.0036, 420, hide=False),
          Part("barrier", barrier(), barrier_paint, "lowerarm_l", 0.0042, 1700, uv=1.1, hide=False),
          Part("barbed", barbed(), M.metal("5a4a3c", rough=0.55, edge="a8907a", dust=0.3), "lowerarm_l", 0.0032, 2600, hide=False),
          Part("chunk", chunk(), concrete, "chunk", 0.0062, 700, hide=False), Part("rebar", rebar(), M.metal("5a3a28", rough=0.7, dust=0.3), "chunk", 0.0042, 240, hide=False),
          Part("radio", G.radio().cut(Box(G.RADIO + [-0.13, 0.62, -0.04], (0.08, 0.76, 0.20), 0.01)), M.painted("2c312b", wear=1.0, dust=0.4), "spine_03", 0.0036, 3000, hide=False),
          Part("dial", Union([Rod(G.RADIO + [x, 0.090, -0.079], G.RADIO + [x, 0.090, -0.082], 0.022, 0.001) for x in (-0.085, 0.0)]), M.glowing("d8a860", 2, 0.5), "spine_03", 0.0026, 120, hide=False),
          Part("whip0", w0_, M.metal("3a3a3a", rough=0.5), "whip0", 0.0030, 260, hide=False), Part("whip1", w1_, M.metal("3a3a3a", rough=0.5), "whip1", 0.0030, 260, hide=False),
          Part("pennant", fl, pennant, "whip1", 0.0030, 460, hide=False),
          *[Part("gun_" + n, d[n].at(FIST), gm[n], "rifle", 0.0024, gt[n], hide=False, uv=1.0) for n in gm])
    for i in range(4):
        a, b = claw(i)
        bn = claw_w(i)
        k["cs%d" % i] = Part("cs%d" % i, a, flesh, bn, 0.0042, 560, soft=0.03, detail=I.skin_detail, hide=False)
        k["ch%d" % i] = Part("ch%d" % i, b, M.bone("7d776b", "1e1a18"), bn[-1], 0.0038, 420, uv=1.2, hide=False)
    return list(k.values())


def hat_paint(c):
    M.cloth("15171d", var=0.3, fade="4a4d55", dust=0.4, top=0.8)(c)
    q = (c.P - F(HEAD + [0, 0.060, -0.006])) @ F(euler(6))
    b = smooth(0.026, 0.023, q[:, 1]) * smooth(-0.030, -0.026, q[:, 1])
    c.col = mix(c.col, M.rgb("6e1f1a") * (0.75 + 0.5 * fbm(c.P, 40, 3))[:, None], b * 0.95)


def concrete(c):
    n = fbm(c.P, 22, 4)
    c.col = (M.rgb("77736a") * (0.55 + 0.8 * n)[:, None]).astype(F)
    c.col = mix(c.col, M.rgb("b4ada0"), smooth(0.5, 0.9, c.edge) * 0.5)
    c.rough[:] = 0.95
    M.finish(c, 0.2)


# --- movement -------------------------------------------------------------------------------------------------

SPR = dict(H.TAIL_SPR)
SPR.update({"whip0": (120, 3.0, 1.0), "whip1": (150, 3.4, 1.0)})
SPR.update({"tail%d" % i: (80, 7, 0.4) for i in (0, 1, 4, 5)})
FL, FR = (0.205, 0.060), (-0.170, -0.130)
CARRY = (np.array([-0.255, -0.270, 0.190]), np.array([0.30, -0.50, 0.82]), np.array([-0.45, -0.72, -0.35]))
HANG = np.array([0.400, -0.460, 0.060])
DOWN = (np.array([0.10, -1.0, 0.12]), np.array([-0.95, -0.05, 0.25]))


def claws(p, curl, wide=0.0):
    for i in range(3):
        p.turn("cl%d" % i, z=-curl, y=wide * (i - 1))
        p.turn("cm%d" % i, z=-curl * 0.8)
    p.turn("cl3", z=-curl * 0.4, y=curl * 0.5)


def great(p, at, to, palm, curl=20, pole=(1, -0.15, -0.75), wide=0.0, chest=True):
    H.free(p, "l", at, to, palm, 10, pole=pole, chest=chest)
    claws(p, curl, wide)


def body(p, drop=0.075):
    """He leans away from the weight."""
    p.move("pelvis", (-0.020, -drop, 0))
    p.turn("pelvis", x=3, y=-12, z=-2)
    p.spread(H.SP, x=8, y=4, z=5)
    p.turn("Head", x=-6, y=8, z=-5)


def empty(p):
    H.stow(p, "chunk", p.at("spine_02") + [0, 0.02, -0.02])


def idle(t, p):
    """Standing his post. The arm flexes when he does not ask it to."""
    L = 4.6
    w = 2 * math.pi * t / L
    b = math.sin(2 * w)
    body(p, 0.075 + 0.008 * b)
    p.move("pelvis", (0.014 * math.sin(w), 0, 0))
    p.spread(H.SP, x=2.2 * b, z=1.6 * math.sin(w))
    look = keys({0: 0, 0.7: 0, 1.0: 1, 1.9: 1, 2.3: -0.7, 3.4: -0.7, 3.9: 0}, L)(t)
    tic = keys({0: 0, 2.55: 0, 2.62: 1, 2.72: 0.2, 2.80: 0.9, 3.05: 0}, L)(t)
    p.turn("Head", x=-1.5 * b, y=24 * look, z=5 * tic)
    p.turn("clavicle_l", z=5 * tic + 2 * b)
    H.feet(p, FL, FR, 20, -30)
    H.hold(p, CARRY[0] + [0, 0.008 * b, 0], CARRY[1], CARRY[2], pole=(-1, -0.4, -0.7))
    great(p, HANG + np.array([0.02 * tic, 0.012 * b + 0.07 * tic, 0.03 * tic]), DOWN[0] + np.array([0.25, 0, 0.3]) * tic, DOWN[1], 20 + 6 * b + 34 * tic)
    H.tails(p)
    empty(p)


T_RUN = 0.62


def run(t, p):
    """The arm hauls him along; the coat follows."""
    w, b = H.gait(t, p, T_RUN, lean=14, crouch=0.105, twist=15, high=0.85, bob=0.042, wide=0.115, head=-20, roll=7)
    sw = math.sin(w)
    H.hold(p, (-0.250, -0.230 + 0.02 * b, 0.200 - 0.07 * sw), (0.55, -0.12, 0.82), (-0.45, -0.85, 0.1), pole=(-1, -0.4, -0.7))
    great(p, (0.420, -0.300 + 0.05 * abs(sw), 0.060 + 0.26 * sw), (0.12, -0.75 + 0.1 * sw, 0.45 + 0.45 * sw), (-0.9, -0.1, 0.1), 34)
    H.tails(p, 0.95)
    empty(p)


AIM = (np.array([-0.175, 0.020, 0.460]), np.array([0.02, 0.0, 1.0]), np.array([-0.15, -0.98, 0.0]))


def stance(p, k=1.0, kick=0.0):
    """The gun over the top of the barrier, which is what a barrier is for."""
    p.turn("pelvis", y=4 * k, x=-6 * kick)
    p.move("pelvis", (0, -0.03 * k, -0.045 * kick))
    p.spread(H.SP, y=-10 * k + 4 * kick, x=-2 * k - 8 * kick, z=-3 * k)
    p.turn("Head", y=0, x=2 * k)
    H.hold(p, AIM[0] + np.array([0, 0.035, -0.075]) * kick, AIM[1] + [0, 0.13 * kick, 0], AIM[2] + [0, 0, 0.13 * kick], pole=(-1, -0.5, -0.5))
    great(p, (0.080, -0.095, 0.470), (-0.92, 0.10, 0.36), (-0.35, -0.55, -0.80), 46, pole=(1, -0.45, 0.1))


def brace(t, p):
    b = math.sin(2 * math.pi * t / 1.2)
    body(p, 0.085)
    H.feet(p, (0.185, 0.170), (-0.170, -0.200), 14, -38)
    stance(p)
    p.move("pelvis", (0, 0.004 * b, 0))
    H.tails(p)
    empty(p)


def shoot(t, p):
    k = keys({0: 0, 0.035: 1, 0.09: 0.35, 0.12: 1, 0.175: 0.35, 0.205: 1, 0.30: 0.4, 0.55: 0})(t)
    body(p, 0.085)
    H.feet(p, (0.185, 0.170), (-0.170, -0.200), 14, -38)
    stance(p, 1.0, k)
    H.tails(p)
    empty(p)


def attack(t, p):
    """The barrier goes up and comes down. Lands at 0.46 s."""
    wd = keys({0: 0, 0.26: 1, 0.35: 1.05, 0.47: 0, 1.2: 0})(t)
    h = keys({0: 0, 0.35: 0, 0.46: 0.92, 0.55: 1, 0.80: 0.95, 1.2: 0})(t)
    body(p)
    p.move("pelvis", (0.01 * wd, 0.05 * wd - 0.17 * h, -0.08 * wd + 0.26 * h))
    p.turn("pelvis", y=26 * wd - 26 * h, x=-6 * wd + 10 * h)
    p.spread(H.SP, y=28 * wd - 26 * h, x=-22 * wd + 26 * h, z=-10 * wd + 4 * h)
    p.turn("Head", y=-40 * wd + 36 * h, x=16 * wd - 22 * h)
    go = keys({0: 0, 0.22: 0, 0.45: 1, 0.84: 1, 1.12: 0})(t)
    hop = keys({0: 0, 0.22: 0, 0.34: 1, 0.45: 0, 0.84: 0, 0.98: 0.6, 1.12: 0, 1.2: 0})(t)
    H.feet(p, (FL[0], FL[1] + 0.06 * h, 0.02 * h), (FR[0], FR[1] + 0.42 * go, 0.10 * hop), 20 - 10 * h, -30 + 14 * go, pl=20 * h)
    q = keys({0: HANG, 0.16: [0.500, 0.000, -0.060], 0.26: [0.340, 0.470, -0.080], 0.35: [0.300, 0.520, -0.130], 0.41: [0.260, 0.400, 0.330], 0.46: [0.150, -0.060, 0.560], 0.54: [0.100, -0.400, 0.480], 0.80: [0.100, -0.410, 0.460], 1.0: [0.330, -0.360, 0.260], 1.2: HANG})(t)
    f = keys({0: DOWN[0], 0.16: [0.8, 0.2, -0.3], 0.26: [0.15, 0.95, -0.35], 0.35: [0.0, 0.75, -0.70], 0.41: [0, 0.75, 0.65], 0.46: [0, -0.10, 1.0], 0.54: [0, -0.70, 0.75], 0.80: [0, -0.72, 0.72], 1.2: DOWN[0]})(t)
    pl = keys({0: DOWN[1], 0.16: [-0.2, -0.3, 0.9], 0.26: [0, 0.35, 0.95], 0.35: [0, 0.70, 0.75], 0.41: [0, -0.65, 0.75], 0.46: [0, -1, -0.1], 0.54: [0, -0.75, -0.7], 0.80: [0, -0.72, -0.72], 1.2: DOWN[1]})(t)
    great(p, q, f, pl, 20 + 14 * h - 8 * wd, pole=(1, 0.1 * wd - 0.3, -0.3), wide=14 * wd)
    H.hold(p, CARRY[0] + np.array([-0.05, 0.02, -0.10]) * wd + np.array([-0.08, 0.05, -0.26]) * h, CARRY[1], CARRY[2], pole=(-1, -0.3, -0.7))
    H.tails(p)
    empty(p)


def cast(t, p):
    """Ear to the radio, and the rifle shows them where. The call goes at 0.5 s."""
    e = keys({0: 0, 0.22: 1, 0.45: 1, 1.0: 1, 1.35: 0})(t)
    pt = keys({0: 0, 0.30: 0, 0.42: -0.12, 0.56: 1.05, 0.66: 1, 1.05: 1, 1.35: 0})(t)
    body(p)
    p.turn("pelvis", y=8 * pt)
    p.spread(H.SP, y=12 * pt, x=-6 * pt)
    p.turn("Head", y=-22 * pt, x=4 * e, z=-12 * e * (1 - 0.6 * pt))
    H.feet(p, FL, FR, 20, -30)
    k = pt
    H.hold(p, CARRY[0] * (1 - k) + np.array([-0.250, 0.180, 0.420]) * k, norm(CARRY[1] * (1 - k) + np.array([-0.03, 0.22, 1.0]) * k), norm(CARRY[2] * (1 - k) + np.array([-0.35, -0.93, 0.2]) * k), pole=(-1, -0.6, -0.4))
    great(p, HANG + np.array([0.03, 0.05, 0.05]) * e, DOWN[0], DOWN[1], 20 + 40 * e)
    H.tails(p)
    empty(p)


def throw(t, p):
    """Tears a piece out of the floor and lobs it over his head. Lets go at 0.78 s."""
    dig = keys({0: 0, 0.24: 1, 0.36: 1, 0.56: 0, 1.45: 0})(t)
    wd = keys({0: 0, 0.34: 0, 0.58: 1, 0.66: 1, 0.80: 0, 1.45: 0})(t)
    rl = keys({0: 0, 0.66: 0, 0.78: 0.85, 0.88: 1, 1.05: 0.9, 1.45: 0})(t)
    body(p)
    p.move("pelvis", (0.03 * dig, -0.27 * dig + 0.03 * wd - 0.09 * rl, 0.04 * dig - 0.10 * wd + 0.22 * rl))
    p.turn("pelvis", y=14 * wd - 24 * rl - 10 * dig, x=16 * dig - 6 * wd + 6 * rl)
    p.spread(H.SP, x=34 * dig - 24 * wd + 16 * rl, y=-10 * dig + 26 * wd - 24 * rl, z=-8 * dig - 4 * wd)
    p.turn("Head", x=-10 * dig + 16 * wd - 14 * rl, y=-34 * wd + 34 * rl)
    go = keys({0: 0, 0.56: 0, 0.76: 1, 1.10: 1, 1.36: 0, 1.45: 0})(t)
    hop = keys({0: 0, 0.56: 0, 0.66: 1, 0.76: 0, 1.10: 0, 1.23: 0.6, 1.36: 0, 1.45: 0})(t)
    H.feet(p, (FL[0], FL[1]), (FR[0], FR[1] + 0.40 * go, 0.09 * hop), 20, -30 + 12 * go, pl=18 * rl)
    chest = p.at("spine_03")
    low = np.array([0.300, 0.300, 0.420]) - chest
    q = keys({0: HANG, 0.24: low, 0.36: low + [0, 0.02, 0], 0.48: [0.420, -0.060, 0.200], 0.58: [0.300, 0.470, -0.060], 0.66: [0.290, 0.500, -0.120], 0.73: [0.250, 0.500, 0.200], 0.78: [0.180, 0.330, 0.460], 0.88: [0.060, -0.180, 0.520], 1.05: [0.060, -0.240, 0.480], 1.45: HANG})(t)
    f = keys({0: DOWN[0], 0.24: [0, -0.95, 0.3], 0.36: [0, -0.95, 0.3], 0.48: [0.4, -0.2, 0.9], 0.58: [0.1, 0.80, -0.60], 0.66: [0.05, 0.62, -0.78], 0.73: [0, 1, 0.1], 0.78: [0, 0.65, 0.75], 0.88: [0, -0.45, 0.9], 1.05: [0, -0.6, 0.8], 1.45: DOWN[0]})(t)
    pl = keys({0: DOWN[1], 0.24: [-0.3, 0.25, 0.95], 0.36: [-0.3, 0.25, 0.95], 0.48: [-0.4, 0.9, 0.0], 0.58: [0, 0.60, 0.80], 0.66: [0, 0.78, 0.62], 0.73: [0, -0.1, 1], 0.78: [0, -0.75, 0.65], 0.88: [0, -0.9, -0.45], 1.05: [0, -0.8, -0.6], 1.45: DOWN[1]})(t)
    grip = keys({0: 0, 0.24: 0, 0.34: 1, 0.74: 1, 0.80: 0, 1.45: 0})(t)
    great(p, q, f, pl, 20 + 26 * grip, pole=(1, 0.0, -0.3), wide=10)
    H.hold(p, CARRY[0] + np.array([-0.04, 0.06, -0.06]) * dig + np.array([-0.05, 0.02, -0.10]) * wd + np.array([-0.08, 0.05, -0.24]) * rl, CARRY[1] + np.array([0, 0.5, 0]) * dig, CARRY[2], pole=(-1, -0.3, -0.7))
    H.tails(p)
    if t < 0.32 or t > 0.775:
        empty(p)


def stomp(t, p):
    """The right knee comes up to his chest. Down at 0.50 s."""
    up = keys({0: 0, 0.28: 1, 0.38: 1.05, 0.50: 0, 1.1: 0})(t)
    h = keys({0: 0, 0.40: 0, 0.50: 1, 0.60: 0.8, 0.80: 0.7, 1.1: 0})(t)
    body(p)
    p.move("pelvis", (0.075 * up, 0.045 * up - 0.12 * h, -0.02 * up + 0.10 * h))
    p.turn("pelvis", x=-10 * up + 8 * h, z=-5 * up)
    p.spread(H.SP, x=-12 * up + 22 * h, y=-8 * up, z=8 * up)
    p.turn("Head", x=12 * up - 14 * h)
    go = keys({0: 0, 0.25: 0.7, 0.50: 1, 0.80: 1, 1.0: 0, 1.1: 0})(t)
    lift = 0.52 * up + 0.05 * keys({0: 0, 0.80: 0, 0.90: 1, 1.0: 0, 1.1: 0})(t)
    H.feet(p, FL, (FR[0], FR[1] + 0.36 * go, lift), 20, -30 + 16 * go, pr=-8 * up)
    great(p, HANG + np.array([0.12, 0.20, 0.02]) * up + np.array([0.06, 0.02, -0.12]) * h, DOWN[0] + np.array([0.6, 0.2, 0]) * up, DOWN[1], 20 + 20 * h)
    H.hold(p, CARRY[0] + np.array([-0.10, 0.12, -0.06]) * up + np.array([-0.04, 0, -0.06]) * h, CARRY[1] + np.array([0, 0.4, 0]) * up, CARRY[2], pole=(-1, -0.3, -0.7))
    H.tails(p)
    empty(p)


def hit(t, p):
    k = keys({0: 0, 0.07: 1, 0.20: 0.7, 0.42: 0.15, 0.55: 0})(t)
    late = keys({0: 0, 0.05: 0, 0.15: 1, 0.30: 0.3, 0.55: 0})(t)
    body(p)
    H.jolt(p, k * 0.65, late * 0.65)
    H.feet(p, FL, (FR[0], FR[1] - 0.10 * late, 0.04 * late), 20, -30)
    H.hold(p, CARRY[0] + np.array([-0.06, 0.08, 0]) * k, CARRY[1], CARRY[2], pole=(-1, -0.4, -0.7))
    great(p, HANG + np.array([-0.06, 0.16, 0.16]) * late, DOWN[0] + np.array([-0.3, 0.2, 0.3]) * late, DOWN[1], 20 + 40 * late)
    H.tails(p)
    empty(p)


def death(t, p):
    """Down on the barrier first. It takes the weight a moment; then it does not."""
    k = keys({0: 0, 0.08: 1, 0.24: 0.5, 0.42: 0})(t)
    kn = keys({0: 0, 0.12: 0.05, 0.44: 1, 2.4: 1})(t)
    ov = keys({0: 0, 0.95: 0, 1.10: 0.12, 1.42: 1.03, 1.52: 0.97, 1.62: 1, 2.4: 1})(t)
    sag = keys({0: 0, 0.44: 0, 0.60: 1, 0.95: 0.7, 1.2: 0, 2.4: 0})(t)
    y0 = -0.075 - 0.40 * kn - 0.315 * ov
    p.off[p.i("pelvis")] = np.array([0.02 - 0.06 * ov, y0 - 0.03 * sag, -0.08 * k + 0.10 * kn + 0.20 * ov])
    p.fk()
    p.turn("pelvis", x=-8 * k + 14 * kn * (1 - ov) + 84 * ov, y=-12 * (1 - ov) - 14 * ov, z=-4 * ov)
    p.spread(H.SP, x=20 * k + (18 + 10 * sag) * kn * (1 - ov) - 8 * ov, y=-10 * ov, z=6 * kn * (1 - ov))
    p.turn("Head", x=14 * k + (12 + 16 * sag) * kn * (1 - ov) - 10 * ov, y=-50 * ov)
    h = p.at("pelvis")
    H.A.leg(p, "l", (np.array([FL[0], 0.086, FL[1]]) * (1 - ov) + np.array([0.21, 0.075, h[2] - 0.76]) * ov), yaw=20 * (1 - ov) + 10 * ov, pitch=78 * ov, knee=(0.25 + 0.5 * ov, 0.4 * (1 - ov) - 0.4 * ov, 1 - 0.8 * ov))
    st = np.array([FR[0], 0.086, FR[1]])
    H.A.leg(p, "r", st * (1 - kn) + (np.array([-0.16, 0.10, h[2] - 0.42]) * (1 - ov) + np.array([-0.18, 0.075, h[2] - 0.80]) * ov) * kn, yaw=-30 * (1 - kn) - 12 * kn, pitch=70 * kn + 6 * ov, toe=-40 * kn * (1 - ov), knee=(-0.35 - 0.4 * ov, -0.4 * ov, 1 - 0.8 * ov))
    c = p.at("spine_03")
    a = c + HANG
    post = np.array([0.330, 0.300, 0.560])
    lie = np.array([c[0] + 0.330, 0.150, c[2] + 0.330])
    q = (a * (1 - kn) + post * kn) * (1 - ov) + lie * ov
    great(p, q, norm((DOWN[0] * (1 - kn) + np.array([0.05, -0.98, 0.15]) * kn) * (1 - ov) + np.array([0.35, -0.05, 0.95]) * ov), norm((DOWN[1] * (1 - kn) + np.array([-0.7, 0.1, 0.7]) * kn) * (1 - ov) + np.array([0, -1.0, 0]) * ov), 24 + 26 * sag - 6 * ov, pole=(1, 0.2, 0.1 - 0.4 * ov), chest=False)
    sl = max(kn * 0.9, ov)
    r0 = c + CARRY[0]
    r1 = np.array([c[0] - 0.34, 0.075, c[2] + 0.22])
    r0[1] = max(r0[1], 0.30 * (1 - ov) + 0.075 * ov)
    H.hold(p, r0 * (1 - ov) + r1 * ov, norm(CARRY[1] * (1 - sl) + np.array([-0.30, 0.0, 0.95]) * sl), norm(CARRY[2] * (1 - ov) + np.array([-0.95, 0, -0.30]) * ov), pole=(-0.9, 0.3 * ov - 0.4, -0.4), chest=False)
    for i in range(H.TAILS):
        p.turn("tail%d" % i, x=(12 if i in (2, 3) else 0) * ov)
    empty(p)


def clips(sk):
    c = lambda n, L, f, loop=False, s=SPR: Clip("ColonelHale_" + n, sk, L, f, loop=loop, springs=s)
    fall = {"whip0": SPR["whip0"], "whip1": SPR["whip1"]}
    return [c("Idle", 4.6, idle, True), c("Run", T_RUN, run, True), c("Brace", 1.2, brace, True), c("Shoot", 0.55, shoot), c("Attack", 1.2, attack), c("Cast", 1.35, cast), c("Throw", 1.45, throw), c("Stomp", 1.1, stomp), c("HitReact", 0.55, hit), c("Death", 2.4, death, False, fall)]
