"""The Sapper: Harrow's demolition crew never got the all clear. Small, bent and quick, in what is
left of a blaster's vest and helmet, hung all over with satchels it cannot stop priming. The amber
lamps are the charges. The one in its right hand is for you."""
import math

import numpy as np

import paint as M
from anim import Clip, keys
from build import Part
from infected import SPINE, Body, Mover, cloth_detail, clumps, garment, near, sac_balls, shelf, skin_detail
from sdf import Ball, Box, Cone, F, Plate, Ring, Rod, Union, euler, fbm, frame, norm, ridge, smooth, tube

B = Body({
    "pelvis": (0, 0.80, -0.11), "spine_01": (0, 0.89, -0.12), "spine_02": (0, 1.02, -0.09), "spine_03": (0, 1.14, 0.01), "neck_01": (0, 1.25, 0.14), "Head": (0, 1.29, 0.25),
    "clavicle": (0.04, 1.22, 0.10), "upperarm": (0.190, 1.18, 0.08), "lowerarm": (0.265, 0.94, -0.02), "hand": (0.250, 0.72, 0.14),
    "thigh": (0.095, 0.78, -0.09), "calf": (0.140, 0.44, 0.06), "foot": (0.145, 0.10, -0.08), "ball": (0.16, 0.035, 0.05),
}, right={"hand": (0.245, 0.80, 0.24)}, arm=1.12, leg=1.15, hand=1.15, claw=0.7, toes=1.0)
J = B.J
WR = J["hand_r"]
GRIP = norm(WR - J["lowerarm_r"])
CH = WR + GRIP * 0.10 + [0, -0.125, 0.0]          # the charge in the hand


def skeleton():
    sk = B.skeleton()
    sk.add("charge", "hand_r", WR + GRIP * 0.09, frame((0, -1, 0)), tail=CH)
    sk.add("bag_l", "pelvis", (0.17, 0.86, -0.06), frame((0.2, -1, 0)), tail=(0.21, 0.66, -0.06))
    sk.add("bag_r", "pelvis", (-0.17, 0.85, -0.10), frame((-0.2, -1, 0)), tail=(-0.21, 0.66, -0.10))
    sk.add("pack", "spine_02", (0, 1.13, -0.17), frame((0, -0.4, -1)), tail=(0, 1.03, -0.36))
    return sk


TRUNK = B.trunk(chest=(0.150, 0.165, 0.118), waist=0.090, hips=0.128, g=1.08, knuckles=0.014)


def vest():
    loose = Union([TRUNK, (Cone((0, 1.16, 0.03), (0, 0.93, -0.10), 0.170, 0.150, (1.05, 0.88)), 0.05), (Cone(J["clavicle_l"], J["upperarm_l"], 0.075, 0.082), 0.05), (Cone(J["clavicle_r"], J["upperarm_r"], 0.075, 0.082), 0.05)], 0.05)

    def keep(P):
        n = fbm(P, 11, 3, off=6) - 0.5
        rag = fbm(P, 22, 3, s=(1, 0.14, 1), off=3) - 0.5
        hem = 0.845 + rag * 0.16 - P[:, 1]
        arms = np.abs(P[:, 0]) - 0.215 + n * 0.05
        neck = 0.098 - np.linalg.norm((P - F(J["neck_01"] + [0, 0.03, 0.03])), axis=1)
        gap = np.where(P[:, 2] > 0.02, 0.028 + n * 0.03 - np.abs(P[:, 0] - 0.015), -1.0)
        return np.maximum.reduce([hem, arms, neck, gap, smooth(0.65, 0.7, fbm(P, 13, 3, off=17)) * 0.03 - 0.006]).astype(F)
    return garment(loose.disp(lambda P: ridge(P, 9, 2, s=(1.3, 0.6, 1.3), off=5) ** 3 * 0.014 + 0.008, 0.022), keep, 0.014)


def hivis(c):
    """Safety orange gone the colour of rust, two bands of dead reflector."""
    P = c.P
    M.cloth("7c3f1a", var=0.7, fade="a87a4c", dust=0.0)(c)
    t = (P - F(J["pelvis"])) @ F(norm(J["neck_01"] - J["pelvis"]))
    band = np.maximum(smooth(0.026, 0.022, np.abs(t - 0.20)), smooth(0.026, 0.022, np.abs(t - 0.33)))
    band = np.maximum(band, smooth(0.024, 0.020, np.abs(np.abs(P[:, 0]) - 0.105)) * (t > 0.33))
    n = fbm(P, 20, 4)
    c.col = M.mix(c.col, M.rgb("8d8c82") * (0.55 + 0.7 * n)[:, None], band * smooth(0.36, 0.5, n + 0.1))
    c.rough = M.mix(c.rough, 0.45, band)
    c.col = M.mix(c.col, M.rgb("1d1815"), smooth(0.55, 0.8, fbm(P, 6, 4, off=9)) * 0.75)            # scorched
    M.finish(c, 0.45, top=1.0)


HR = euler(16)


def at(*p):
    return J["Head"] + HR @ np.array(p, float)


HC = at(0, 0.062, 0.0)


def helmet():
    """A blaster's helmet with the visor frame still on it and most of the visor not."""
    dome = Ball(HC, (0.120, 0.118, 0.140), HR).shell(-0.010, 0)
    dome = dome.cut(Box(HC + HR @ np.array([0, -0.115, 0.0]), (0.5, 0.20, 0.5), 0, HR), 0.004).cut(Box(HC + HR @ np.array([0, -0.055, 0.16]), (0.17, 0.12, 0.2), 0.02, HR), 0.006)
    k = [dome, (Ring(HC + HR @ np.array([0, -0.012, 0.004]), HR @ np.array([0, 1.0, 0.02]), 0.123, 0.0085, 1.4, (0.98, 1.16)), 0.004)]
    k += [(tube([HC + HR @ np.array(p) for p in ((0, 0.045, 0.128), (0, 0.112, 0.055), (0, 0.118, -0.045), (0, 0.055, -0.122))], 0.013, n=12, flat=(1.6, 0.7)), 0.006)]
    for x in (1, -1):       # ear defenders on their brackets
        e = HC + HR @ np.array([x * 0.118, -0.045, -0.005])
        k += [Rod(e - HR @ np.array([x * 0.018, 0, 0]), e + HR @ np.array([x * 0.030, 0, 0]), 0.046, 0.012), (tube([e + HR @ np.array([x * 0.018, 0.03, 0]), e + HR @ np.array([x * 0.012, 0.085, 0])], 0.007, flat=(0.6, 1.6)), 0.003)]
        k += [(Rod(HC + HR @ np.array([x * 0.118, 0.012, 0.045]), HC + HR @ np.array([x * 0.136, 0.012, 0.045]), 0.016, 0.003), 0.002)]
    return Union(k, 0.003).cut(Ball(HC + HR @ np.array([-0.070, 0.088, 0.045]), 0.024), 0.004)


def visor():
    """Polycarbonate, starred right across, with a corner gone."""
    sh = Ball(HC + HR @ np.array([0, -0.035, 0.012]), (0.128, 0.135, 0.158), HR).shell(-0.005, 0.0)
    u = sh.both(Box(HC + HR @ np.array([0, -0.052, 0.14]), (0.20, 0.105, 0.17), 0.006, HR), 0.002)
    u = u.cut(Ball(HC + HR @ np.array([0.072, -0.108, 0.13]), (0.062, 0.058, 0.08)), 0.0).cut(tube([HC + HR @ np.array(p) for p in ((0.03, -0.06, 0.17), (-0.03, -0.035, 0.17), (-0.09, -0.02, 0.12))], [0.003, 0.0025, 0.001]), 0.0)
    return u


def glass(c):
    n = fbm(c.P, 26, 4)
    o = F(HC + HR @ np.array([0.02, -0.05, 0.165]))
    q = (c.P - o) @ F(HR)
    r, a = np.hypot(q[:, 0], q[:, 1]), np.arctan2(q[:, 0], q[:, 1])
    star = smooth(0.90, 0.995, np.abs(np.cos(a * 5.5 + r * 14))) * smooth(0.10, 0.0, r) + smooth(0.0024, 0.0, np.abs(r - 0.024 - 0.006 * np.cos(a * 11))) * 0.8
    c.col = (M.rgb("3b3a2c") * (0.5 + 0.7 * n)[:, None]).astype(F)
    c.col = M.mix(c.col, M.rgb("b9b8a6"), np.clip(star, 0, 1))
    c.rough = np.clip(0.12 + 0.5 * star + 0.3 * smooth(0.5, 0.7, n), 0, 1).astype(F)
    M.finish(c, 0.3, top=2.0)


def satchel(c, R, w=0.17, h=0.19, d=0.085):
    """A canvas demolition bag, over-full, its flap strapped down."""
    c = np.array(c, float)
    k = [Box(c, (w, h, d), 0.022, R).disp(lambda P: (fbm(P, 14, 3) - 0.5) * 0.020, 0.012)]
    k += [(Plate([(-w * 0.54, -h * 0.05), (w * 0.54, -h * 0.05), (w * 0.52, h * 0.50), (-w * 0.52, h * 0.50)], 0.012, c + R @ np.array([0, 0.012, d * 0.55]), R, e=0.003, rc=0.008), 0.004), (Box(c + R @ np.array([0, h * 0.49, 0.004]), (w * 1.08, 0.016, d * 1.10), 0.007, R), 0.004)]
    for x in (-0.27, 0.27):
        k.append((Box(c + R @ np.array([x * w, -0.01, d * 0.60]), (0.022, h * 0.85, 0.010), 0.003, R), 0.002))
    return Union(k, 0.003)


def rigging(c, R, w, h, d):
    """Sticks showing at the top, wire, and the box with the lamp on."""
    c, R = np.array(c, float), np.asarray(R, float)
    k, z = [], d * 0.5
    for i in range(3):
        a = c + R @ np.array([(i - 1) * w * 0.26, h * 0.40, -0.012 + 0.012 * (i % 2)])
        k.append(Rod(a, a + R @ np.array([0.006 * (i - 1), 0.085 + 0.012 * (i % 2), 0]), 0.0185, 0.003))
    k.append(Box(c + R @ np.array([w * 0.02, -h * 0.02, z + 0.026]), (w * 0.44, h * 0.32, 0.030), 0.004, R))
    for i in range(3):
        a = c + R @ np.array([(i - 1) * w * 0.26, h * 0.40 + 0.088, -0.01])
        k.append(tube([a, a + R @ np.array([0.01, 0.035, 0.02]), a + R @ np.array([0.02 - 0.01 * i, 0.0, z + 0.02]), c + R @ np.array([w * 0.02 + (i - 1) * 0.015, h * 0.12, z + 0.030])], 0.0036, n=10))
    return Union(k)


def lampat(c, R, w, h, d):
    return Ball(np.array(c) + np.asarray(R) @ np.array([w * 0.10, h * 0.03, d * 0.5 + 0.042]), 0.0125)


def sticks(c):
    """Waxed paper round the sticks, black boxes, bare wire."""
    P = c.P
    n = fbm(P, 30, 3)
    c.col = (M.rgb("6b2a1c") * (0.6 + 0.7 * n)[:, None]).astype(F)
    c.col = M.mix(c.col, M.rgb("9b8a66"), smooth(0.3, 0.8, c.edge * (0.5 + n)) * 0.7)
    c.rough = (0.5 + 0.3 * n).astype(F)
    M.finish(c, 0.3, top=2.0)


def head():
    k = [Ball(at(0, 0.055, 0.0), (0.078, 0.086, 0.098), HR), (Ball(at(0, 0.0, 0.060), (0.052, 0.050, 0.046), HR), 0.03), (Cone(J["neck_01"] - [0, 0.03, 0.03], at(0, 0.0, -0.02), 0.056, 0.052), 0.04)]
    for x in (1, -1):
        k += [(Cone(at(x * 0.058, 0.020, 0.045), at(x * 0.030, 0.006, 0.094), 0.016, 0.012), 0.012)]
    h = Union(k, 0.03)
    for x in (1, -1):
        h = h.cut(Ball(at(x * 0.031, 0.032, 0.096), (0.022, 0.018, 0.026), HR), 0.006).cut(Ball(at(x * 0.007, 0.006, 0.112), (0.006, 0.012, 0.014)), 0.003)
    return h.cut(Ball(at(0, -0.040, 0.082), (0.042, 0.022, 0.060), HR), 0.008)


def teeth():
    k = []
    for i, x in enumerate(np.linspace(-0.034, 0.034, 8)):
        z = 0.105 - abs(x) * 0.7
        k += [Cone(at(x, -0.018, z), at(x, -0.038, z + 0.003), 0.0055, 0.0032)] + ([Cone(at(x, -0.066, z - 0.004), at(x, -0.044, z), 0.0055, 0.0032)] if i != 5 else [])
    return Union(k)


BAGS = {"pack": ((0, 1.075, -0.285), frame((0, 0.93, -0.36), (0, -0.36, -0.93)), 0.26, 0.25, 0.13), "bag_l": ((0.215, 0.73, -0.06), euler(0, 80, 0) @ euler(4), 0.16, 0.19, 0.08), "bag_r": ((-0.215, 0.73, -0.10), euler(0, -78, 0) @ euler(4), 0.16, 0.18, 0.08),
        "charge": (CH, euler(0, 14, 0), 0.165, 0.185, 0.085)}


def straps():
    k = [tube([(0.10, 1.215, -0.05), (0.115, 1.255, 0.07), (0.10, 1.13, 0.185), (0.02, 0.98, 0.075), (-0.14, 0.86, 0.02), (-0.185, 0.82, -0.09)], 0.013, n=24, flat=(1.7, 0.45), z=(0, 0.2, 1)), tube([(-0.10, 1.215, -0.05), (-0.115, 1.255, 0.07), (-0.10, 1.13, 0.185), (-0.02, 0.98, 0.080), (0.14, 0.86, 0.02), (0.185, 0.82, -0.05)], 0.013, n=24, flat=(1.7, 0.45), z=(0, 0.2, 1))]
    for i in range(5):       # caps in loops across the chest
        t = i / 4
        p = np.array([0.085, 1.10, 0.180]) * (1 - t) + np.array([-0.03, 0.965, 0.075]) * t
        k.append(Rod(p + [0.010, 0.030, 0.012], p + [-0.010, -0.030, 0.010], 0.0085, 0.002))
    return Union(k)


def parts():
    skin = M.flesh("86806c", bruise="5b4650", limb=lambda P: np.maximum(smooth(0.40, 0.08, P[:, 1]), smooth(0.92, 0.78, P[:, 1]) * (np.abs(P[:, 0]) > 0.19)) * 0.9, bloom=near([(0.10, 1.24, -0.02), (0.16, 1.22, 0.02)], 0.14, 0.05), wet=0.2)
    v, v_in = vest()
    canvas = M.cloth("4d4731", var=0.6, fade="85795a", dust=0.4, top=1.0)
    out = B.parts(TRUNK, skin, M.cloth("33353a", var=0.6, fade="6d6b65", dust=0.7), hem=(0.18, 0.30), loose=1.12)
    out += [
        Part("head", head(), M.flesh("86806c", bruise="5b4650", wet=0.4), ["neck_01", "Head"], 0.0035, 1500, detail=skin_detail, uv=1.4, soft=0.03),
        Part("eyes", Union([Ball(at(x * 0.031, 0.032, 0.082), 0.0115) for x in (1, -1)]), M.glowing("8ff5dc", 1, 0.9), "Head", 0.003, 120, hide=False),
        Part("teeth", teeth(), M.bone("a8966e", "44351f"), "Head", 0.002, 420, uv=1.2),
        Part("helmet", helmet(), M.painted("6d6a58", wear=0.9, steel="96907f", rough=0.6, dust=0.4, top=1.5), "Head", 0.0035, 2200, uv=1.3, hide=False),
        Part("visor", visor(), glass, "Head", 0.0028, 600, uv=1.4, hide=False),
        Part("vest", v, hivis, ["pelvis"] + SPINE + ["neck_01", "clavicle_l", "clavicle_r", "upperarm_l", "upperarm_r"], 0.0055, 3200, detail=cloth_detail, soft=0.04, hide=False, drop=v_in),
        Part("straps", straps(), M.leather("2f2a22", dust=0.4), ["pelvis"] + SPINE, 0.0035, 1700, soft=0.03, hide=False),
        Part("fungus", Union([clumps([((0.09, 1.245, -0.01), 0.040), ((0.15, 1.235, 0.03), 0.045), ((0.20, 1.20, 0.02), 0.036)]), (shelf((0.13, 1.26, -0.01), (0, 1, 0.1), (0.4, 0.4, -1), 0.065, 0.009), 0.01), (shelf((0.21, 1.22, 0.02), (0, 1, 0.1), (1, 0.3, -0.5), 0.055, 0.009), 0.01)], 0.012), M.growth(), ["spine_03", "clavicle_l", "upperarm_l"], 0.0045, 1200, soft=0.03),
        Part("lights", sac_balls([((0.12, 1.285, 0.0), 0.018), ((0.17, 1.275, 0.035), 0.022), ((0.215, 1.235, 0.03), 0.015)]), M.sac(), ["spine_03", "clavicle_l", "upperarm_l"], 0.004, 260, uv=0.7, soft=0.02),
    ]
    for b, (c, R, w, h, d) in BAGS.items():
        out += [Part(b + "_bag", satchel(c, R, w, h, d), canvas, b, 0.0045, 900, detail=cloth_detail, hide=False), Part(b + "_rig", rigging(c, R, w, h, d), sticks, b, 0.0034, 900, hide=False, uv=0.9), Part(b + "_lamp", lampat(c, R, w, h, d), M.glowing("ffb45a", 2, 1.0), b, 0.003, 120, hide=False)]
    out.append(Part("handle", tube([CH + [0.05, 0.095, 0], WR + GRIP * 0.09 + [0.0, 0.012, 0], CH + [-0.05, 0.095, 0]], 0.0085, n=10, flat=(1.4, 0.6)), M.leather("2f2a22"), "charge", 0.003, 220, hide=False))
    return out


# --- movement ------------------------------------------------------------------------------------

G = Mover(B, elbow=(0.7, 0.1, -1), foot_yaw=12)
SPR = {"charge": (70, 4, 1.0), "bag_l": (110, 7, 0.7), "bag_r": (110, 7, 0.7), "pack": (170, 10, 0.4)}


def arms(p, ld=(0, 0, 0), rd=(0, 0, 0), lc=14):
    G.hands(p, "l", G.rest_hand(p, "l") + np.array(ld, float), curl=lc, spread=5)
    G.hands(p, "r", G.rest_hand(p, "r") + np.array(rd, float), curl=62)


def idle(t, p):
    """It cannot leave the thing alone: looks at it, taps it, looks round."""
    L = 3.2
    w = 2 * math.pi * t / L
    a = G.sway(p, w, 0.8)
    look = keys({0: 0, 0.7: 0, 0.95: 1, 2.0: 1, 2.2: -0.7, 2.8: -0.7, 3.2: 0}, L)(t)
    p.turn("neck_01", x=10 * max(look, 0), y=-12 * look)
    p.turn("Head", x=10 * max(look, 0) - 6, y=-22 * look, z=6 * a)
    for s in "lr":
        G.feet(p, s)
    tap = keys({0: 0, 0.8: 0, 1.05: 1, 1.9: 1, 2.15: 0}, L)(t)
    peck = max(0, math.sin(2 * math.pi * t / 0.2)) * tap
    lift = np.array([0.08, 0.14, 0.06]) * tap
    G.hands(p, "r", G.rest_hand(p, "r") + lift, curl=62)
    e = G.rest_hand(p, "l") * (1 - tap) + (p.at("hand_r") + [0.10, 0.01 + 0.030 * peck, 0.09]) * tap
    G.hands(p, "l", e, curl=20 + 10 * tap, spread=3)


T_RUN = 0.44


def run(t, p):
    """Quick short steps, bent double round the load."""
    u = G.run(t, p, T_RUN, crouch=0.09, lean=15, lift=0.17, reach=0.52, bob=0.035, twist=7, duty=0.27)
    w = 2 * math.pi * u
    p.turn("neck_01", x=-6)
    p.turn("Head", x=-12, z=4 * math.sin(w))
    arms(p, (0.04, 0.12, 0.22 * math.cos(w) + 0.06), (0.10, 0.10 + 0.03 * math.sin(2 * w), 0.10), lc=20)


def brace(t, p):
    """Pulling the pin."""
    w = 2 * math.pi * t / 0.5
    p.move("pelvis", (0, -0.10, 0))
    p.spread(SPINE, x=8)
    p.turn("Head", x=-14, y=6 * math.sin(w))
    for s in "lr":
        G.feet(p, s, G.foot[s] + [0.04 if s == "l" else -0.04, 0, 0.12 if s == "l" else -0.08])
    ch = p.at("spine_03")
    G.hands(p, "r", ch + [-0.05, -0.12, 0.40], curl=62)
    G.hands(p, "l", ch + [0.10 + 0.02 * math.sin(w), -0.08 + 0.02 * max(0, math.sin(w)), 0.44], curl=34)


def throw(t, p):
    """Underarm, a full turn of the shoulder, with everything it weighs."""
    back = keys({0: 0, 0.26: 1, 0.36: 0.8, 0.50: 0, 1.0: 0})(t)
    out = keys({0: 0, 0.34: 0, 0.50: 1, 0.68: 0.8, 1.0: 0})(t)
    p.move("pelvis", (0, -0.09 * back - 0.02 * out, -0.06 * back + 0.18 * out))
    p.turn("pelvis", y=-34 * back + 22 * out, x=6 * back)
    p.spread(SPINE, y=-34 * back + 30 * out, x=14 * back - 22 * out)
    p.turn("Head", y=58 * back - 34 * out, x=-14 * back + 2 * out)
    G.feet(p, "l", G.foot["l"] + [0, 0.07 * math.sin(math.pi * min(1, t / 0.44)) * (t < 0.44), 0.26 * out + 0.10 * back])
    G.feet(p, "r", pitch=34 * out, toe=-30 * out, yaw=26)
    sh, r = p.at("upperarm_r"), G.rest_hand(p, "r")
    q = keys({0: r, 0.24: sh + [-0.14, -0.22, -0.42], 0.36: sh + [-0.06, -0.42, -0.10], 0.44: sh + [0.02, -0.28, 0.34], 0.50: sh + [0.06, 0.06, 0.47], 0.64: sh + [0.10, 0.34, 0.30], 1.0: r})(t)
    G.hands(p, "r", q, curl=keys({0: 62, 0.48: 62, 0.54: -6, 0.75: 0, 1.0: 62})(t))
    if 0.50 < t < 0.86:      # it has gone; the next one is still in the pack
        p.move("charge", p.G[p.i("hand_r")].T @ (p.at("pack") + [0, -0.02, 0.02] - p.at("charge")))
    G.hands(p, "l", G.rest_hand(p, "l") + [0.14 * back + 0.05 * out, 0.26 * back, 0.30 * back - 0.20 * out], curl=8, spread=6)


def attack(t, p):
    """Clubs you with the bag."""
    back = keys({0: 0, 0.18: 1, 0.26: 0.8, 0.34: 0, 0.8: 0})(t)
    k = keys({0: 0, 0.24: 0, 0.34: 1, 0.5: 0.8, 0.8: 0})(t)
    p.move("pelvis", (0, -0.04 * k, -0.05 * back + 0.18 * k))
    p.spread(SPINE, y=-40 * back + 40 * k, x=-6 * back + 12 * k)
    p.turn("Head", y=34 * back - 34 * k, x=-10)
    G.feet(p, "l", G.foot["l"] + [0, 0, 0.24 * k])
    G.feet(p, "r", pitch=28 * k, toe=-26 * k, yaw=24)
    sh, r = p.at("upperarm_r"), G.rest_hand(p, "r")
    G.hands(p, "r", keys({0: r, 0.18: sh + [-0.36, 0.22, -0.24], 0.26: sh + [-0.30, 0.28, 0.14], 0.34: sh + [0.16, 0.0, 0.46], 0.46: sh + [0.32, -0.26, 0.28], 0.8: r})(t), curl=62)
    G.hands(p, "l", G.rest_hand(p, "l") + [0.10 * back, 0.24 * back, 0.20 * back - 0.12 * k], curl=10)


def hit(t, p):
    k, late = G.flinch(t, p)
    arms(p, (0.16 * late, 0.24 * late, 0.10 * late), (0.06 * late, 0.18 * late, -0.06 * late))


def death(t, p):
    d, f, s = G.collapse(t, p, {"pelvis": 0.12, "spine_02": 0.12, "spine_03": 0.135, "Head": 0.125}, twist=16, head=36)
    G.limp_arms(p, t, d, f, s, out=(0.34, 0.24), fwd=(0.24, 0.50))


def clips(sk):
    return [Clip("Sapper_Idle", sk, 3.2, idle, loop=True, springs=SPR), Clip("Sapper_Run", sk, T_RUN, run, loop=True, springs=SPR), Clip("Sapper_Brace", sk, 0.5, brace, loop=True, springs=SPR), Clip("Sapper_Throw", sk, 1.0, throw, springs=SPR),
            Clip("Sapper_Attack", sk, 0.8, attack, springs=SPR), Clip("Sapper_HitReact", sk, 0.5, hit, springs=SPR), Clip("Sapper_Death", sk, 1.7, death, springs=SPR)]
