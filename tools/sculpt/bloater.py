"""The Bloater: full of spores and in no hurry to hold them. A big man's body blown up until the
seams went: the belly has burst its shirt and most of its skin, and what is left is stretched thin
over the light. The arms cannot reach round it any more and the head has nearly gone under."""
import math

import numpy as np

import paint as M
from anim import Clip, keys
from build import Part
from infected import SPINE, Body, Mover, cloth_detail, clumps, garment, membrane, near, sac_balls, shelf, skin_detail
from sdf import Ball, Cone, F, Union, euler, fbm, frame, norm, ridge, smooth, tube

B = Body({
    "pelvis": (0, 0.66, -0.08), "spine_01": (0, 0.80, -0.10), "spine_02": (0, 0.98, -0.12), "spine_03": (0, 1.18, -0.10), "neck_01": (0, 1.36, -0.02), "Head": (0, 1.43, 0.06),
    "clavicle": (0.08, 1.32, -0.04), "upperarm": (0.335, 1.27, -0.06), "lowerarm": (0.565, 1.05, -0.06), "hand": (0.660, 0.80, 0.08),
    "thigh": (0.17, 0.62, -0.05), "calf": (0.235, 0.36, 0.03), "foot": (0.245, 0.10, -0.06), "ball": (0.27, 0.035, 0.08),
}, right={"hand": (0.690, 0.87, 0.12)}, arm=1.55, leg=1.9, hand=1.15, claw=0.5, toes=0.95)
J = B.J
SWELL = {"belly": ((0, 0.86, 0.26), (0, 0, 1)), "belly_l": ((0.32, 0.92, 0.08), (1, 0, 0.2)), "belly_r": ((-0.32, 0.90, 0.08), (-1, 0, 0.2)), "belly_low": ((0, 0.62, 0.20), (0, -0.6, 0.7)), "belly_b": ((0, 1.02, -0.30), (0, 0.2, -1))}
SWELL = {k: (np.array(p, float), norm(d)) for k, (p, d) in SWELL.items()}
BELLY = Union([Ball((0, 0.90, 0.09), (0.405, 0.365, 0.365)), (Ball((0, 0.72, 0.16), (0.335, 0.245, 0.305)), 0.10), (Ball((0.06, 1.17, 0.02), (0.300, 0.215, 0.255)), 0.10), (Ball((-0.17, 1.04, 0.12), (0.225, 0.225, 0.235)), 0.08)], 0.08)


def skeleton():
    sk = B.skeleton()
    for k, (p, d) in SWELL.items():
        sk.add(k, "spine_01", p - d * 0.12, frame(d), tail=p + d * 0.12)
    return sk


def trunk():
    k = [BELLY, (Ball((0, 1.17, -0.08), (0.315, 0.185, 0.205)), 0.10), (Ball(J["pelvis"] + [0, -0.02, 0], (0.270, 0.145, 0.205)), 0.08)]
    for x in (1, -1):
        s = "l" if x > 0 else "r"
        k += [(Ball(J["upperarm_" + s] + [-x * 0.03, 0.01, 0.0], (0.110, 0.105, 0.110)), 0.07)]
        k += [(Ball((x * 0.15, 1.20, 0.155), (0.150, 0.100, 0.100), euler(20, x * 20)), 0.04), (Ball(J["pelvis"] + [x * 0.13, -0.04, -0.10], (0.135, 0.130, 0.115)), 0.05)]
        k += [(Ball((x * 0.17, 1.22, -0.22), (0.125, 0.110, 0.070)), 0.04)]
        for y, z in ((0.98, 0.0), (0.82, 0.02)):         # rolls that have not split yet
            k += [(tube([(x * 0.20, y + 0.02, -0.28), (x * 0.38, y, -0.14 + z), (x * 0.415, y - 0.02, 0.05 + z)], [0.045, 0.060, 0.030], n=8), 0.05)]
    k += [(Cone((0, 1.28, -0.06), J["Head"] + [0, -0.02, -0.02], 0.180, 0.125), 0.07)]
    sp = [(0, 0.70, -0.285), (0, 0.88, -0.305), (0, 1.06, -0.315), (0, 1.24, -0.270), (0, 1.38, -0.130), (0, 1.46, -0.04)]
    B.spine_line, B.back, B.up = [np.array(p) for p in sp], np.array([0, 0.1, -1.0]), np.array([0, 1.0, 0.1])
    return Union(k, 0.07).disp(lambda P: (fbm(P, 6, 3) - 0.5) * 0.030, 0.02)


TRUNK = trunk()
SPLITS = [((0.02, 0.88, 0.45), (0.200, 0.215, 0.13)), ((-0.24, 1.06, 0.30), (0.125, 0.145, 0.13)), ((0.30, 1.00, 0.24), (0.105, 0.150, 0.14)), ((0.26, 0.66, 0.32), (0.115, 0.095, 0.12)), ((-0.33, 0.78, 0.20), (0.095, 0.130, 0.15)), ((0.10, 1.05, -0.30), (0.120, 0.140, 0.10)), ((-0.16, 0.86, -0.27), (0.090, 0.110, 0.10)), ((0.14, 1.27, 0.20), (0.085, 0.060, 0.08))]


def thin(P):
    """1 where the skin has worn through to the membrane."""
    d = np.full(len(P), 9.0, F)
    for c, r in SPLITS:
        d = np.minimum(d, np.linalg.norm((P - F(c)) / F(r), axis=1))
    return smooth(1.08, 0.90, d + (fbm(P, 11, 3, off=5) - 0.5) * 0.75)


def hide_paint():
    fl = M.flesh("8c8268", bruise="63484f", limb=lambda P: np.maximum(smooth(0.62, 0.74, np.abs(P[:, 0])) * (P[:, 1] > 0.6), smooth(0.36, 0.05, P[:, 1])) * 0.85, bloom=lambda P: smooth(0.02, 0.35, thin(P)) * 0.5, wet=0.4)
    mem = membrane("35a690", "6b4438", glow=0.5)

    def f(c):
        fl(c)
        a = [x.copy() for x in (c.col, c.rough, c.glow)]
        c.glow[:] = 0
        mem(c)
        k = thin(c.P)
        lip = smooth(0.02, 0.35, k) * smooth(0.95, 0.55, k)
        for i, (x, y) in enumerate(((a[0], c.col), (a[1], c.rough), (a[2], c.glow))):
            z = M.mix(x, y, smooth(0.35, 0.6, k))
            if i == 0:
                c.col = M.mix(z, M.rgb("3d1613"), lip * 0.75)
            elif i == 1:
                c.rough = z
            else:
                c.glow = z
    return f


def hide_detail(P):
    k = thin(P)
    veins = np.maximum(smooth(0.88, 0.97, ridge(P, 13, 3, off=8)) * k, smooth(0.93, 0.985, ridge(P, 9, 2, off=2)) * (1 - k))
    return skin_detail(P) * 1.3 * (1 - k) + veins * 0.0035 + smooth(0.1, 0.4, k) * smooth(0.8, 0.45, k) * 0.006


def head():
    """All chins; the face squeezed shut between them."""
    c, R = J["Head"], euler(-6)
    at = B.at = lambda *p: c + R @ np.array(p, float)
    k = [Ball(at(0, 0.055, 0.0), (0.092, 0.094, 0.098), R), (Ball(at(0, -0.005, 0.045), (0.105, 0.060, 0.075), R), 0.05), (tube([at(0.120, -0.035, -0.02), at(0.085, -0.055, 0.085), at(0, -0.068, 0.115), at(-0.085, -0.055, 0.085), at(-0.120, -0.035, -0.02)], 0.042, n=10), 0.03)]
    for x in (1, -1):
        k += [(Ball(at(x * 0.058, 0.012, 0.070), (0.040, 0.034, 0.032)), 0.025), (Cone(at(x * 0.055, 0.075, 0.075), at(x * 0.012, 0.060, 0.092), 0.017, 0.015), 0.018)]
    h = Union(k, 0.04)
    for x in (1, -1):
        h = h.cut(Ball(at(x * 0.036, 0.046, 0.098), (0.025, 0.014, 0.034), R @ euler(0, 0, x * -14)), 0.010).cut(Ball(at(x * 0.008, 0.024, 0.106), (0.006, 0.009, 0.014)), 0.004)
    return h.cut(tube([at(0.066, -0.034, 0.105), at(0.030, -0.020, 0.122), at(-0.034, -0.020, 0.122), at(-0.070, -0.040, 0.100)], [0.012, 0.025, 0.023, 0.010], n=10), 0.010)


def vents():
    """Chimneys that have broken through the back and shoulders, breathing out."""
    k = []
    for p, d, L, r in (((0.16, 1.33, -0.17), (0.5, 1, -0.5), 0.16, 0.040), ((-0.10, 1.36, -0.18), (-0.25, 1, -0.6), 0.20, 0.046), ((0.03, 1.26, -0.27), (0.1, 0.7, -1), 0.15, 0.038), ((-0.22, 1.24, -0.22), (-0.8, 0.7, -0.7), 0.13, 0.034), ((0.20, 1.12, -0.28), (0.6, 0.35, -1), 0.11, 0.030), ((-0.05, 1.10, -0.33), (-0.2, 0.2, -1), 0.11, 0.030)):
        p, d = np.array(p), norm(d)
        body = Union([tube([p - d * 0.05, p + d * L * 0.5, p + d * L], [r * 1.25, r * 0.85, r * 1.0], n=6, k=0.01), (Ball(p, (r * 1.7, r * 1.7, r * 1.7)), 0.03)], 0.01)
        k.append(body.cut(Cone(p + d * L * 0.45, p + d * L * 1.3, r * 0.42, r * 0.85), 0.006))
    return Union(k, 0.03).disp(lambda P: ridge(P, 24, 2, s=(1.4, 0.5, 1.4), off=4) ** 3 * 0.006, 0.006)


def sacs():
    out = []
    r = np.random.default_rng(8)
    for c, q in SPLITS[:7]:
        for i in range(2):
            a = r.uniform(-0.9, 0.9, 3)
            p = np.array(c) + a * np.array(q) * 0.8
            for _ in range(3):
                g = np.array([(BELLY.d((p + e).astype(F)[None])[0] - BELLY.d((p - e).astype(F)[None])[0]) / 0.008 for e in np.eye(3) * 0.004])
                p = p - g * float(BELLY.d(p.astype(F)[None])[0])
            out.append((p + norm(g) * 0.004, r.uniform(0.020, 0.046), g))
    return sac_balls(out)


def shirt():
    """A work shirt that stopped meeting at the front a long time ago."""
    loose = Union([TRUNK] + [(Cone(J["upperarm_" + s], J["upperarm_" + s] + (J["lowerarm_" + s] - J["upperarm_" + s]) * 0.6, 0.110, 0.100), 0.05) for s in "lr"], 0.04)

    def folds(P):
        return ridge(P, 8, 2, s=(1.4, 0.6, 1.0), off=5) ** 3 * 0.014 + 0.007

    def keep(P):
        n = fbm(P, 10, 3, off=2) - 0.5
        a = np.abs(np.arctan2(P[:, 0], P[:, 2] - 0.02))
        front = 1.55 - (P[:, 1] - 1.1) * 1.9 - a + n * 0.7
        low = 0.86 - P[:, 1] + (fbm(P, 14, 3, s=(1, 0.2, 1), off=15) - 0.5) * 0.42
        neck = 0.155 - np.linalg.norm((P - F([0, 1.42, 0.0])) * F([0.8, 1, 0.8]), axis=1)
        cuff = np.abs(P[:, 0]) - 0.455 + n * 0.10
        return np.maximum.reduce([front * 0.25, low, neck, cuff, smooth(0.6, 0.68, fbm(P, 9, 3, off=33)) * 0.03 - 0.006, thin(P) * 0.03 - 0.012])
    return garment(loose.disp(folds, 0.022), keep, 0.012)


def fungus():
    k = [clumps([((0.11, 1.35, -0.13), 0.055), ((-0.12, 1.34, -0.15), 0.060), ((0.0, 1.30, -0.22), 0.055), ((0.17, 1.24, -0.22), 0.045)])]
    for c, u, o, r in (((0.20, 1.35, -0.09), (0.3, 1, -0.1), (1, 0.4, -0.5), 0.085), ((-0.23, 1.31, -0.12), (-0.3, 1, -0.1), (-1, 0.3, -0.6), 0.090), ((-0.15, 1.18, -0.29), (-0.1, 1, -0.1), (-0.4, 0, -1), 0.080), ((0.12, 1.16, -0.31), (0.1, 1, -0.1), (0.3, 0, -1), 0.075), ((0.02, 0.96, -0.33), (0, 1, 0), (0.1, 0, -1), 0.070)):
        k.append((shelf(c, u, o, r, 0.011), 0.012))
    return Union(k, 0.02)


def parts():
    bel = ["pelvis"] + SPINE + list(SWELL)
    sh, sh_in = shirt()
    cloth = M.cloth("4d5145", var=0.6, fade="83806a", dust=0.6)
    skin = M.flesh("8c8268", bruise="63484f", limb=lambda P: np.maximum(smooth(0.62, 0.74, np.abs(P[:, 0])) * (P[:, 1] > 0.6), smooth(0.36, 0.05, P[:, 1])) * 0.85, wet=0.3)
    out = [p for p in B.parts(TRUNK, skin, M.cloth("3b3a3d", var=0.6, fade="75706a", dust=0.7), hem=(0.24, 0.17), loose=1.12, waist=0.70, toe_len=(0.075, 0.066, 0.06, 0.055, 0.05)) if p.name != "torso"]
    return out + [
        Part("torso", TRUNK, hide_paint(), bel + ["neck_01", "clavicle_l", "clavicle_r"], 0.007, 5200, detail=hide_detail, soft=0.09, uv=1.1),
        Part("head", head(), M.flesh("8c8268", bruise="63484f", wet=0.4), ["spine_03", "neck_01", "Head"], 0.004, 2000, detail=skin_detail, uv=1.5, soft=0.04),
        Part("eyes", Union([Ball(B.at(x * 0.036, 0.046, 0.082), 0.0085) for x in (1, -1)]), M.glowing("8ff5dc", 1, 0.6), "Head", 0.003, 120, hide=False),
        Part("mouth", Ball(B.at(0.0, -0.024, 0.070), (0.058, 0.024, 0.020)), M.glowing("3fa893", 1, 0.25), "Head", 0.003, 120, hide=False),
        Part("sacs", sacs(), M.sac(), bel, 0.005, 1700, uv=0.7, soft=0.09),
        Part("vents", vents(), M.growth(glow=0.5, tip=0.7), ["spine_02", "spine_03", "neck_01"], 0.0045, 2200, soft=0.04),
        Part("breath", Union([Ball(np.array(p) + norm(d) * L * 0.62, r * 0.62) for p, d, L, r in (((0.16, 1.33, -0.17), (0.5, 1, -0.5), 0.16, 0.040), ((-0.10, 1.36, -0.18), (-0.25, 1, -0.6), 0.20, 0.046), ((0.03, 1.26, -0.27), (0.1, 0.7, -1), 0.15, 0.038), ((-0.22, 1.24, -0.22), (-0.8, 0.7, -0.7), 0.13, 0.034))]), M.glowing("a8ffe9", 1, 0.9), "spine_03", 0.004, 260, uv=0.5, hide=False),
        Part("fungus", fungus(), M.growth(), ["spine_01", "spine_02", "spine_03", "neck_01", "clavicle_l", "clavicle_r"], 0.005, 3000, soft=0.05),
        Part("shirt", sh, cloth, bel + ["clavicle_l", "clavicle_r", "upperarm_l", "upperarm_r"], 0.0055, 3600, detail=cloth_detail, soft=0.08, hide=False, drop=sh_in),
    ]


# --- movement ------------------------------------------------------------------------------------

G = Mover(B, stance={"l": (0.02, 0, 0.03), "r": (-0.02, 0, -0.02)}, elbow=(0.7, -0.6, -0.6), knee=(0.6, 0, 1), foot_yaw=22)
SPR = {k: (95 + 12 * i, 5.5, 1.0) for i, k in enumerate(SWELL)}


def puff(p, k, only=None):
    for b, (_, d) in SWELL.items():
        p.move(b, d * 0.045 * k)


def paddles(p, t, lift=0.0, flap=0.0, back=0.0):
    """Arms held off the sides by the size of it."""
    for s in "lr":
        x = 1 if s == "l" else -1
        G.hands(p, s, G.rest_hand(p, s, 0.6) + [0.02 * x, lift + flap * x, back], wrist=(-8, 0, x * 8), curl=14 + 6 * math.sin(t * 4 + x), spread=6)


def idle(t, p):
    L = 3.8
    w = 2 * math.pi * t / L
    a = G.sway(p, w, 1.5)
    br = math.sin(2 * w)
    puff(p, 0.55 * br)
    gurgle = keys({0: 0, 2.2: 0, 2.3: 1, 2.45: -0.6, 2.6: 0.8, 2.75: -0.3, 3.0: 0}, L)(t)
    p.move("belly", (0.02 * gurgle, 0.02 * gurgle, 0.03 * gurgle))
    p.move("belly_l", (0.02 * gurgle, 0, 0))
    p.turn("Head", x=-6 - 10 * max(gurgle, 0), z=5 * a, y=8 * a)
    for s in "lr":
        G.feet(p, s)
    paddles(p, t, 0.02 * br, 0.02 * a)


T_RUN = 0.6


def run(t, p):
    """Waddling as fast as it can: thrown from side to side, the load arriving late."""
    u = G.run(t, p, T_RUN, crouch=0.03, lean=-3, lift=0.11, reach=0.40, bob=0.035, twist=5, hips=16, wide=1.02, foot_pitch=34)
    w = 2 * math.pi * u
    p.turn("pelvis", z=-6 * math.sin(w))
    p.spread(SPINE, z=7 * math.sin(w))
    p.turn("Head", z=-6 * math.sin(w), x=-6 + 5 * math.sin(2 * w))
    puff(p, 0.4 * math.sin(2 * w + 1.3))
    for s in "lr":
        x = 1 if s == "l" else -1
        G.hands(p, s, G.rest_hand(p, s, 0.6) + [0.05 * x, 0.10 + 0.05 * math.sin(w) * x, 0.10 * math.cos(w) * x], wrist=(-14, 0, x * 20), curl=8)


def brace(t, p):
    """Holding it in, and not for long."""
    w = 2 * math.pi * t / 0.8
    puff(p, 1.1 + 0.35 * math.sin(w) + 0.15 * math.sin(3 * w))
    p.spread(SPINE, x=-8)
    p.turn("Head", x=-14 + 3 * math.sin(3 * w))
    for s in "lr":
        G.feet(p, s)
    paddles(p, t, 0.10, 0, -0.06)


def attack(t, p):
    """Belly first."""
    back = keys({0: 0, 0.2: 1, 0.3: 0, 0.9: 0})(t)
    hit = keys({0: 0, 0.22: 0, 0.34: 1, 0.5: 0.8, 0.9: 0})(t)
    p.move("pelvis", (0, -0.03 * back, -0.10 * back + 0.22 * hit))
    p.turn("pelvis", x=8 * back - 16 * hit)
    p.spread(SPINE, x=10 * back - 14 * hit)
    puff(p, -0.6 * back + 1.3 * hit)
    p.turn("Head", x=-6 + 12 * hit)
    G.feet(p, "l", G.foot["l"] + [0, 0, 0.20 * hit])
    G.feet(p, "r", pitch=18 * hit)
    paddles(p, t, 0.12 * back + 0.05 * hit, 0, -0.18 * hit)


def hit(t, p):
    k, late = G.flinch(t, p)
    puff(p, 1.4 * late - 0.8 * k)
    paddles(p, t, 0.14 * late)


def death(t, p):
    """Swells, goes, and what is left of it sits down empty."""
    up = keys({0: 0, 0.16: 1, 0.24: 1.15, 0.30: -0.3, 0.6: -1.6, 1.0: -2.5, 1.5: -2.7})(t)
    burst = keys({0: 0, 0.23: 0, 0.29: 1, 0.5: 0.2, 0.8: 0})(t)
    sit = keys({0: 0, 0.25: 0, 0.62: 1.02, 0.72: 0.97, 0.85: 1, 1.5: 1})(t)
    tip = keys({0: 0, 0.55: 0, 0.95: 1.03, 1.08: 0.98, 1.2: 1, 1.5: 1})(t)
    puff(p, up * 1.6)
    p.move("pelvis", (0.02, (0.17 - 0.66) * sit, -0.10 * sit))
    p.turn("pelvis", x=-10 * burst - 62 * tip, z=8 * tip)
    p.spread(SPINE, x=-22 * burst + 16 * sit * (1 - tip) - 14 * tip, z=6 * tip)
    p.turn("Head", x=-26 * burst + 24 * sit * (1 - tip) + 10 * tip, y=26 * tip)
    if tip > 0:
        G.settle(p, {"pelvis": 0.17, "spine_02": 0.17, "spine_03": 0.18, "Head": 0.13}, min(tip, 1))
    h, ch = p.at("pelvis"), p.at("spine_03")
    for s in "lr":
        x = 1 if s == "l" else -1
        e = G.foot[s] * (1 - sit) + np.array([x * 0.34, 0.09, h[2] + 0.44 + 0.04 * x]) * sit
        G.feet(p, s, e, pitch=-30 * sit, yaw=22 + 18 * sit, knee=(0.8, 0.5 * sit, 1))
        fl = np.array([x * (0.60 + 0.05 * x), 0.06, ch[2] - 0.10 + 0.20 * (s == "r")])
        e = G.rest_hand(p, s, 0.6) + np.array([0.10 * x, 0.30, 0.0]) * burst
        e = e * (1 - tip) + fl * tip
        e[1] = max(e[1], 0.055)
        G.hands(p, s, e, wrist=(-40 * tip, 0, x * 60 * tip), curl=14)


def clips(sk):
    return [Clip("Bloater_Idle", sk, 3.8, idle, loop=True, springs=SPR), Clip("Bloater_Run", sk, T_RUN, run, loop=True, springs=SPR), Clip("Bloater_Brace", sk, 0.8, brace, loop=True, springs=SPR),
            Clip("Bloater_Attack", sk, 0.9, attack, springs=SPR), Clip("Bloater_HitReact", sk, 0.5, hit, springs=SPR), Clip("Bloater_Death", sk, 1.5, death)]
