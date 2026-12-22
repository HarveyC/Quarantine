"""The Hooker: a dockhand who never clocked off. The right arm is wound to the shoulder in the chain
of the crane it worked, and the crane's hook hangs where the hand was. An oilskin, a sou'wester
rotted onto the scalp, a coil of barbed line on the hip, and a jaw that has come right off its hinge."""
import math

import numpy as np

import paint as M
from anim import Clip, keys
from build import Part
from infected import SPINE, Body, Mover, cloth_detail, clumps, garment, near, sac_balls, shelf, skin_detail
from sdf import Ball, Cone, F, Ring, Rod, Union, curve, euler, fbm, frame, norm, ridge, smooth, tube

B = Body({
    "pelvis": (0, 0.98, -0.02), "spine_01": (0, 1.08, -0.03), "spine_02": (0, 1.23, -0.05), "spine_03": (0, 1.38, -0.04), "neck_01": (0, 1.52, 0.02), "Head": (0, 1.60, 0.08),
    "clavicle": (0.04, 1.49, 0.02), "upperarm": (0.205, 1.47, -0.01), "lowerarm": (0.285, 1.18, -0.05), "hand": (0.285, 0.93, 0.08),
    "thigh": (0.10, 0.96, -0.01), "calf": (0.135, 0.54, 0.05), "foot": (0.145, 0.105, -0.05), "ball": (0.165, 0.035, 0.08),
}, right={"clavicle": (0.05, 1.47, 0.02), "upperarm": (0.225, 1.42, 0.0), "lowerarm": (0.350, 1.08, -0.02), "hand": (0.345, 0.76, 0.12)}, arm=1.25, arm_r=2.0, leg=1.35, hand=1.2, hand_r=1.5, claw=0.8, toes=1.0)
J = B.J
WR, EL, SH = J["hand_r"], J["lowerarm_r"], J["upperarm_r"]
D = norm(WR - EL)
HK = WR + D * 0.13                                     # where the hook hangs from
HD = norm(np.array([0.0, -1, 0.18]))                    # and which way


def skeleton():
    sk = B.skeleton()
    sk.add("hook", "hand_r", HK, frame(HD), tail=HK + HD * 0.30)
    sk.add("jaw", "Head", J["Head"] + [0, 0.005, 0.02], frame((0, -0.7, 0.7)), tail=J["Head"] + [0, -0.10, 0.09])
    sk.add("coil", "pelvis", (0.20, 0.98, -0.02), frame((0.2, -1, 0)), tail=(0.23, 0.72, -0.02))
    for s, x in (("f", 1), ("b", -1)):
        sk.add("skirt_" + s, "pelvis", (0, 0.96, 0.10 * x), frame((0, -1, 0.1 * x)), tail=(0, 0.55, 0.16 * x))
    return sk


TRUNK = B.trunk(chest=(0.175, 0.190, 0.125), waist=0.100, hips=0.145, g=1.2)


def coat():
    """Yellow oilskin to the knee, one sleeve torn out by the chain."""
    a = [J["upperarm_l"], J["lowerarm_l"], J["hand_l"]]
    d = norm(a[2] - a[1])
    loose = Union([TRUNK, (Cone((0, 1.44, -0.02), (0, 1.02, -0.02), 0.195, 0.180, (1.08, 0.82)), 0.05), (Cone((0, 1.06, -0.02), (0, 0.58, 0.00), 0.180, 0.265, (1.0, 0.86)), 0.05),
                   (Cone(J["clavicle_l"], a[0], 0.085, 0.100), 0.06), (Cone(a[0], a[1], 0.088, 0.075), 0.05), (Cone(a[1], a[2] - d * 0.05, 0.076, 0.082), 0.03), (Cone(J["clavicle_r"], J["upperarm_r"], 0.085, 0.125), 0.06),
                   (Ring((0, 1.525, 0.015), (0, 1, 0.25), 0.092, 0.030, 1.5), 0.02)], 0.04)

    def folds(P):
        low = smooth(1.05, 0.7, P[:, 1])
        an = np.arctan2(P[:, 0], P[:, 2])
        return ridge(P, 8, 2, s=(1.2, 0.45, 1.2), off=4) ** 3 * 0.018 + np.cos(an * 9 + fbm(P, 4, 2) * 9) * 0.020 * low + 0.006

    def keep(P):
        n = fbm(P, 9, 3, off=12) - 0.5
        rag = fbm(P, 20, 3, s=(1, 0.10, 1), off=3) - 0.5
        hem = (0.60 + rag * 0.34) - P[:, 1]
        front = 0.030 + smooth(1.30, 0.6, P[:, 1]) * 0.075 - np.abs(P[:, 0] - 0.02) + n * 0.03          # hangs open
        front = np.minimum(front, P[:, 2] - 0.02)
        neck = 0.070 - np.linalg.norm((P - F([0, 1.60, 0.05])) * F([1, 0.55, 1]), axis=1)
        q = P - F(SH)
        sleeve = np.where(P[:, 0] < 0, (q @ F(norm(EL - SH))) - 0.055 + n * 0.12, -1.0) * (P[:, 1] > 0.95) - (P[:, 1] <= 0.95) * 1.0
        cuff = np.where(P[:, 0] > 0.18, (P - F(a[1])) @ F(d) - 0.215 + n * 0.02, -1.0)
        hole = smooth(0.64, 0.70, fbm(P, 11, 3, off=31)) * 0.03 - 0.006
        return np.maximum.reduce([hem, front, neck, sleeve, cuff, hole]).astype(F)
    return garment(loose.disp(folds, 0.03), keep, 0.013)


def oilskin(c):
    """Rubberised canvas: slick where the coating holds, brown canvas where it cracked."""
    P = c.P
    n = fbm(P, 10, 4)
    c.col = (M.rgb("7a6120") * (0.55 + 0.75 * n)[:, None]).astype(F)
    bare = np.clip(smooth(0.52, 0.62, fbm(P, 13, 4, off=9)) * 0.9 + smooth(0.3, 0.8, c.edge) * 0.6, 0, 1)
    c.col = M.mix(c.col, M.rgb("4a3d2a") * (0.7 + 0.6 * n)[:, None], bare)
    c.col = M.mix(c.col, M.rgb("2b2a22"), smooth(0.45, 0.8, fbm(P, 5, 4, s=(1, 0.4, 1), off=17)) * 0.6)     # oil and tide marks
    band = smooth(0.030, 0.026, np.abs(P[:, 1] - 0.80 - (n - 0.5) * 0.02))
    c.col = M.mix(c.col, M.rgb("9a968a") * (0.5 + 0.6 * n)[:, None], band * (1 - bare * 0.7) * 0.9)           # a strip of reflective tape
    c.rough = (0.35 + 0.5 * bare + 0.1 * n).astype(F)
    M.finish(c, 0.5, top=0.9)


def head():
    c, R = J["Head"], euler(6)
    B.at = at = lambda *p: c + R @ np.array(p, float)
    k = [Ball(at(0, 0.060, 0.000), (0.078, 0.088, 0.098), R), (Ball(at(0, 0.012, 0.062), (0.054, 0.045, 0.048), R), 0.03), (Cone(J["neck_01"] - [0, 0.03, 0.02], at(0, 0.0, -0.02), 0.060, 0.054), 0.04)]
    for x in (1, -1):
        k += [(Cone(at(x * 0.062, 0.022, 0.045), at(x * 0.030, 0.010, 0.095), 0.017, 0.012), 0.012), (Cone(at(x * 0.050, 0.068, 0.082), at(x * 0.006, 0.050, 0.098), 0.013, 0.012), 0.012)]
        k += [(Cone(at(x * 0.052, -0.02, -0.01), J["clavicle_l"] * [x, 1, 1] + [0, 0, -0.01], 0.018, 0.024), 0.03)]
    h = Union(k, 0.03)
    for x in (1, -1):
        h = h.cut(Ball(at(x * 0.031, 0.038, 0.098), (0.023, 0.018, 0.028), R @ euler(0, 0, x * 16)), 0.007).cut(Ball(at(x * 0.007, 0.012, 0.114), (0.006, 0.013, 0.014)), 0.003)
    return h.cut(Ball(at(0, -0.048, 0.055), (0.042, 0.038, 0.070), R), 0.012)


def jaw():
    """Hanging by the skin of the cheeks, pulled askew."""
    at = B.at
    c = [at(0.058, -0.010, 0.010), at(0.056, -0.080, 0.045), at(0.010, -0.120, 0.095), at(-0.040, -0.098, 0.070), at(-0.058, -0.014, 0.010)]
    k = [tube(c, [0.012, 0.016, 0.019, 0.017, 0.012], n=14)]
    for x in (1, -1):
        k += [(tube([at(x * 0.056, 0.012, 0.030), at(x * 0.060, -0.045, 0.048), at(x * 0.046, -0.095, 0.066)], [0.007, 0.004, 0.007], n=8), 0.008)]
    return Union(k, 0.01)


def teeth():
    at, k = B.at, []
    for i, x in enumerate(np.linspace(-0.034, 0.034, 7)):
        z = 0.103 - abs(x) * 0.75
        if i != 2:
            k.append(Cone(at(x, -0.018, z), at(x, -0.040 - 0.006 * (i % 2), z + 0.004), 0.0062, 0.0030))
    for i, p in enumerate(curve([at(0.046, -0.082, 0.052), at(0.010, -0.106, 0.094), at(-0.034, -0.086, 0.070)], 6)):
        k.append(Cone(p, np.array(p) + [0, 0.024 + 0.005 * (i % 2), 0.002], 0.0060, 0.0028))
    return Union(k)


def hat():
    """A sou'wester, brim up at the front, long down the neck."""
    at = B.at
    crown = Ball(at(0, 0.082, -0.008), (0.094, 0.082, 0.112), euler(6)).shell(-0.008, 0)
    k = [crown.cut(Ball(at(0, -0.06, 0.02), (0.2, 0.115, 0.2)), 0.004)]
    brim = Ball(at(0, 0.054, -0.030), (0.150, 0.030, 0.185), euler(-16)).shell(-0.007, 0).cut(Ball(at(0, 0.0, -0.02), (0.22, 0.056, 0.24), euler(-16)), 0.003).cut(Ball(at(0, 0.09, -0.008), (0.086, 0.09, 0.103), euler(6)), 0.002)
    k.append((brim, 0.008))
    return Union(k, 0.006).disp(lambda P: ridge(P, 17, 2, off=5) ** 3 * 0.007 + smooth(0.62, 0.8, fbm(P, 20, 3, off=3)) * -0.005, 0.008)


def chain():
    """Wound up the arm and over the shoulder, sunk in so long that flesh has closed on it."""
    pts = []
    L1, L2 = np.linalg.norm(EL - SH), np.linalg.norm(WR - EL)
    for i in range(34):
        t = i / 33
        s = t * (L1 + L2)
        p, d, r = (SH + (EL - SH) * s / L1, norm(EL - SH), 0.100 - 0.022 * s / L1) if s < L1 else (EL + D * (s - L1), D, 0.080 - 0.012 * (s - L1) / L2)
        f = frame(d, (0, 0, 1))
        a = t * 5.0 * 2 * math.pi
        pts.append(p + (f[:, 0] * math.cos(a) + f[:, 2] * math.sin(a)) * r)
    lead = [np.array(p) for p in ((0.10, 1.35, -0.185), (0.02, 1.47, -0.150), (-0.08, 1.555, -0.06), (-0.17, 1.565, 0.03))]
    ln = curve(lead + pts, 100)
    k = []
    for i in range(0, 99, 1):
        a, b = np.array(ln[i]), np.array(ln[i + 1])
        d = norm(b - a)
        f = frame(d, (0.0, 1, 0.1))
        k.append(tube([a - d * 0.008, b + d * 0.008], 0.0085, flat=(1.9, 0.65) if i % 2 else (0.65, 1.9), z=f[:, 2]))
    return Union(k)


def fall():
    """The last few links, from the fist to the hook."""
    k = []
    for i in range(4):
        a = WR + D * (0.05 + i * 0.025) if i < 2 else HK + HD * (0.0 + (i - 2) * 0.045)
        k.append(Ring(a, (1, 0, 0) if i % 2 else norm(np.cross(HD, (1, 0, 0))), 0.024, 0.0085, 1.0))
    return Union(k)


def hook():
    """A cargo hook as long as a forearm, its latch gone, its point filed."""
    t = HK + HD * 0.06
    f = frame(HD, (0, 0, 1))
    y, z = f[:, 1], f[:, 2]
    pts = [t, t + y * 0.07, t + y * 0.125 - z * 0.055, t + y * 0.215 - z * 0.060, t + y * 0.275 + z * 0.010, t + y * 0.245 + z * 0.095, t + y * 0.165 + z * 0.128, t + y * 0.105 + z * 0.118]
    k = [tube(pts, [0.024, 0.024, 0.031, 0.036, 0.037, 0.031, 0.021, 0.0015], n=26, flat=(0.72, 1.12), z=(1, 0, 0), k=0.004), Ring(t - y * 0.005, (1, 0, 0), 0.028, 0.012), (Rod(t + y * 0.022, t + y * 0.052, 0.032, 0.004), 0.004)]
    for i in range(3):       # barbs welded on afterwards
        a = t + y * (0.20 + 0.02 * i) + z * (0.118 - 0.012 * i)
        k.append((Cone(a + z * 0.01, a + z * 0.045 + y * 0.028, 0.009, 0.001), 0.003))
    return Union(k, 0.004)


def coil():
    c = np.array([0.205, 0.84, -0.01])
    k = []
    for i in range(6):
        a = np.array([0.012 * math.sin(i * 2.1), 0.010 * math.cos(i * 1.7), 0.008 * math.sin(i * 3.3)])
        k.append(Ring(c + a + [0.006 * (i - 2.5), 0, 0], norm((1, 0.10 * math.sin(i * 2), 0.12 * math.cos(i * 1.3))), 0.100 + 0.006 * math.sin(i * 5), 0.0062, 1.0, (0.88, 1.12)))
        for j in range(5):
            t = j * 1.257 + i * 0.5
            p = c + a + np.array([0.006 * (i - 2.5), 0.110 * math.cos(t), 0.088 * math.sin(t)])
            k.append(Cone(p - [0.012, 0.004, 0], p + [0.014, 0.008, 0.004], 0.0022, 0.0008))
    k.append(tube([c + [0.0, 0.10, -0.02], c + [-0.01, 0.15, 0.0], c + [-0.01, 0.10, 0.025]], 0.013, n=8, flat=(1.8, 0.5)))
    return Union(k)


def bloom():
    k = [clumps([((-0.09, 1.50, -0.10), 0.050), ((-0.17, 1.51, -0.06), 0.055), ((-0.24, 1.45, -0.05), 0.045), ((-0.02, 1.44, -0.15), 0.045), ((-0.30, 1.26, -0.05), 0.036)])]
    for c, o, r in (((-0.15, 1.53, -0.08), (-0.4, 0.4, -1), 0.080), ((-0.27, 1.45, -0.03), (-1, 0.4, -0.3), 0.070), ((-0.05, 1.42, -0.16), (0.1, 0.1, -1), 0.070), ((-0.31, 1.31, -0.05), (-1, 0.1, -0.5), 0.050)):
        k.append((shelf(c, (0, 1, 0.1), o, r, 0.010), 0.012))
    return Union(k, 0.018)


def parts():
    limb = lambda P: np.maximum(smooth(1.0, 0.86, P[:, 1]) * (np.abs(P[:, 0]) > 0.2), smooth(0.45, 0.1, P[:, 1])) * 0.9
    skin = M.flesh("84806f", bruise="5b4650", limb=limb, bloom=near([J["upperarm_r"] + [0, 0.05, -0.03], (-0.10, 1.5, -0.08)], 0.17, 0.06), wet=0.25)
    ct, ct_in = coat()
    skirts = ["pelvis", "skirt_f", "skirt_b"]
    iron = M.metal("4b3c30", rough=0.62, edge="a08f78", heat=0.75, m=0.75)
    arm = ["clavicle_r", "upperarm_r", "lowerarm_r", "hand_r"]
    out = B.parts(TRUNK, skin, M.cloth("2f3436", var=0.6, fade="6d6d66", dust=0.6), hem=(0.16, 0.24), loose=1.1)
    return out + [
        Part("head", head(), M.flesh("84806f", bruise="5b4650", wet=0.4), ["neck_01", "Head"], 0.0035, 2000, detail=skin_detail, uv=1.6, soft=0.03),
        Part("eyes", Union([Ball(B.at(x * 0.031, 0.038, 0.082), 0.0115) for x in (1, -1)]), M.glowing("8ff5dc", 1, 0.8), "Head", 0.003, 120, hide=False),
        Part("jaw", jaw(), M.flesh("6b5648", wet=0.6), "jaw", 0.003, 600, uv=1.4, detail=skin_detail),
        Part("teeth", teeth(), M.bone("a8966e", "44351f"), ["Head", "jaw"], 0.002, 420, uv=1.2, weights=lambda P: np.stack([up := (P[:, 1] > B.at(0, -0.060, 0)[1]).astype(F), 1 - up], 1)),
        Part("hat", hat(), oilskin, "Head", 0.0035, 1500, uv=1.3, hide=False),
        Part("coat", ct, oilskin, SPINE + skirts + ["neck_01", "clavicle_l", "clavicle_r", "upperarm_l", "lowerarm_l", "upperarm_r"], 0.0065, 5000, detail=cloth_detail, soft=0.05, hide=False, drop=ct_in),
        Part("chain", chain(), iron, ["spine_03"] + arm, 0.0036, 3800, soft=0.02, uv=0.8, hide=False),
        Part("fall", fall(), iron, "hand_r", 0.0032, 600, uv=0.9, hide=False),
        Part("hook", hook(), M.metal("55483a", rough=0.5, edge="c9c0ae", heat=0.6, m=0.85), "hook", 0.0034, 1500, uv=1.4),
        Part("coil", coil(), M.metal("5a4d3e", rough=0.6, heat=0.7, m=0.6), "coil", 0.0028, 1800, uv=0.7, hide=False),
        Part("bloom", bloom(), M.growth(), ["spine_03", "clavicle_r", "upperarm_r"], 0.0045, 2200, soft=0.03),
        Part("lights", sac_balls([((-0.12, 1.555, -0.095), 0.024), ((-0.19, 1.555, -0.05), 0.018), ((-0.285, 1.475, -0.055), 0.022), ((-0.02, 1.47, -0.18), 0.020), ((-0.08, 1.50, -0.155), 0.015), ((-0.335, 1.29, -0.06), 0.014)]), M.sac(), ["spine_03", "clavicle_r", "upperarm_r"], 0.004, 500, uv=0.7, soft=0.02),
    ]


# --- movement ------------------------------------------------------------------------------------

G = Mover(B, stance={"l": (0.02, 0, 0.06), "r": (-0.03, 0, -0.06)}, elbow=(0.6, 0, -1), foot_yaw=14)
SPR = {"hook": (60, 3.2, 1.0), "jaw": (140, 7, 0.6), "coil": (90, 6, 0.6), "skirt_f": (60, 6, 0.6), "skirt_b": (60, 6, 0.6)}


def load(p, k=1.0):
    """The iron pulls the whole body down to the right."""
    p.turn("pelvis", z=-3 * k)
    p.spread(SPINE, z=-9 * k, x=9 * k, y=-6 * k)
    p.turn("neck_01", x=6 * k, z=5 * k)
    p.turn("Head", z=8 * k, x=-6 * k)


def left(p, s="l", d=(0, 0, 0), curl=16):
    G.hands(p, s, G.rest_hand(p, s) + np.array(d, float), curl=curl, spread=4)


def idle(t, p):
    L = 4.0
    w = 2 * math.pi * t / L
    a = G.sway(p, w, 0.9)
    load(p)
    p.turn("Head", y=12 * math.sin(w + 0.6), x=4 * math.sin(2 * w))
    tug = keys({0: 0, 2.2: 0, 2.45: 1, 2.7: 0.2, 2.85: 0.8, 3.2: 0}, L)(t)
    for s in "lr":
        G.feet(p, s)
    left(p, d=(0.02, 0.01 * a, 0.02))
    G.hands(p, "r", G.rest_hand(p, "r") + [-0.03, 0.09 * tug, 0.05 + 0.04 * a], curl=70)


T_RUN = 0.62


def run(t, p):
    u = G.run(t, p, T_RUN, crouch=0.06, lean=15, lift=0.17, reach=0.60, limp=0.5, bob=0.045)
    load(p, 0.7)
    w = 2 * math.pi * u
    left(p, d=(0.05, 0.06, 0.22 * math.cos(w) + 0.05), curl=22)
    G.hands(p, "r", G.rest_hand(p, "r") + [-0.08, 0.07 + 0.03 * math.sin(2 * w), -0.16 * math.cos(w) - 0.04], curl=70)


def brace(t, p):
    """The hook going round, ready to be let go."""
    w = 2 * math.pi * t / 0.55
    p.turn("pelvis", y=-22)
    p.spread(SPINE, y=-22, x=-4)
    p.turn("Head", y=34, x=2)
    G.feet(p, "l", G.foot["l"] + [0, 0, 0.12], yaw=4)
    G.feet(p, "r", G.foot["r"] + [-0.04, 0, -0.10], yaw=36)
    sh = p.at("upperarm_r")
    G.hands(p, "r", sh + [-0.22, 0.34 + 0.05 * math.cos(w), -0.10 + 0.07 * math.sin(w)], elbow=(1, 0.3, -0.4), curl=70)
    left(p, d=(0.10, 0.40, 0.36), curl=10)
    p.aim("hook", euler(math.degrees(w), 0, 0))


def swing(t, p, T=0.95, reach=0.86):
    """Overarm: the hook comes from behind the shoulder and the body follows it."""
    back = keys({0: 0, 0.22: 1, 0.29: 0.9, 0.40: 0, T: 0})(t)
    hit = keys({0: 0, 0.27: 0, 0.38: 1, 0.58: 0.85, T: 0})(t)
    p.move("pelvis", (0, -0.03 * back - 0.09 * hit, -0.07 * back + 0.20 * hit))
    p.turn("pelvis", y=-30 * back + 26 * hit, x=8 * hit)
    p.spread(SPINE, y=-34 * back + 36 * hit, x=-10 * back + 26 * hit, z=-6 * hit)
    p.turn("Head", y=50 * back - 40 * hit, x=-16 * hit)
    G.feet(p, "l", G.foot["l"] + [0, 0.06 * math.sin(math.pi * min(1, t / 0.36)) * (t < 0.36), 0.30 * hit + 0.05 * back])
    G.feet(p, "r", G.foot["r"], pitch=34 * hit, toe=-30 * hit, yaw=24)
    sh, ch = p.at("upperarm_r"), p.at("spine_03")
    r = G.rest_hand(p, "r")
    q = keys({0: r, 0.12: sh + [-0.36, 0.0, -0.36], 0.24: sh + [-0.16, 0.46, -0.32], 0.31: sh + [-0.06, 0.56, 0.12], 0.38: ch + [-0.06, -0.02, reach * 0.72], 0.46: ch + [0.10, -0.42, 0.56], 0.62: ch + [0.14, -0.50, 0.40], T: r})(t)
    G.hands(p, "r", q, elbow=(1, 0.2, -0.4), curl=70)
    left(p, d=(0.12 * back + 0.05, 0.30 * back + 0.05, 0.30 * back - 0.22 * hit), curl=10)


def cast(t, p):
    """Lets it fly on the end of the chain, then leans back on the weight."""
    back = keys({0: -0.0, 0.10: 1, 0.18: 0})(t)
    out = keys({0: 0, 0.08: 0, 0.20: 1, 0.5: 0.9, 0.9: 0})(t)
    haul = keys({0: 0, 0.32: 0, 0.55: 1, 0.75: 0.7, 1.0: 0})(t)
    p.move("pelvis", (0, -0.06 * out - 0.05 * haul, 0.12 * out - 0.24 * haul))
    p.turn("pelvis", y=-20 * back + 24 * out - 20 * haul, x=6 * out - 14 * haul)
    p.spread(SPINE, y=-24 * back + 30 * out - 26 * haul, x=14 * out - 22 * haul)
    p.turn("Head", y=30 * back - 40 * out + 30 * haul)
    G.feet(p, "l", G.foot["l"] + [0, 0, 0.18 * out + 0.06 * haul], pitch=-16 * haul)
    G.feet(p, "r", yaw=26)
    sh, r = p.at("upperarm_r"), G.rest_hand(p, "r")
    q = keys({0: r, 0.10: sh + [-0.26, 0.36, -0.28], 0.20: sh + [0.0, 0.06, 0.62], 0.36: sh + [0.02, 0.0, 0.60], 0.58: sh + [-0.02, -0.26, 0.24], 0.78: sh + [0, -0.30, 0.22], 1.0: r})(t)
    G.hands(p, "r", q, elbow=(1, -0.3, -0.5), curl=70)
    lq = G.rest_hand(p, "l") * (1 - max(out, haul)) + (p.at("hand_r") + [0.14, 0.02, 0.10]) * max(out, haul)
    G.hands(p, "l", lq, curl=50 * haul)


def hit(t, p):
    k, late = G.flinch(t, p)
    load(p, 1 - k)
    left(p, d=(0.14 * late, 0.18 * late, 0.10 * late))
    G.hands(p, "r", G.rest_hand(p, "r") + [-0.10 * late, 0.08 * late, 0.10 * k], curl=70)


def death(t, p):
    d, f, s = G.collapse(t, p, {"pelvis": 0.13, "spine_02": 0.13, "spine_03": 0.145, "Head": 0.10}, twist=-16, head=-46)
    G.limp_arms(p, t, d, f, s, out=(0.40, 0.42), fwd=(0.30, 0.42), grope=False, floor=0.07)


def clips(sk):
    return [Clip("Hooker_Idle", sk, 4.0, idle, loop=True, springs=SPR), Clip("Hooker_Run", sk, T_RUN, run, loop=True, springs=SPR), Clip("Hooker_Brace", sk, 0.55, brace, loop=True, springs={k: v for k, v in SPR.items() if k != "hook"}),
            Clip("Hooker_Attack", sk, 0.95, swing, springs=SPR), Clip("Hooker_Cast", sk, 1.0, cast, springs=SPR), Clip("Hooker_HitReact", sk, 0.5, hit, springs=SPR), Clip("Hooker_Death", sk, 1.7, death, springs=SPR)]
