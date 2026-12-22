"""The Carapace: bone grew where the armour should have been. Both forearms have run together into one
curved door, ribs and knuckles and all, that it walks behind. Nothing grew on its back. There it is
raw, soft and lit, which is why it will never willingly turn round."""
import math

import numpy as np

import paint as M
from anim import Clip, keys
from build import Part
from infected import SPINE, Body, Mover, clumps, near, raw, sac_balls, skin_detail
from runner import _clip
from sdf import Ball, Cone, F, Plate, Union, curve, euler, fbm, frame, norm, ridge, smooth, tube

B = Body({
    "pelvis": (0, 0.93, -0.13), "spine_01": (0, 1.05, -0.14), "spine_02": (0, 1.21, -0.13), "spine_03": (0, 1.38, -0.07), "neck_01": (0, 1.52, 0.04), "Head": (0, 1.56, 0.15),
    "clavicle": (0.07, 1.48, 0.02), "upperarm": (0.330, 1.44, 0.0), "lowerarm": (0.420, 1.12, 0.14), "hand": (0.175, 1.10, 0.36),
    "thigh": (0.14, 0.90, -0.11), "calf": (0.22, 0.50, 0.03), "foot": (0.24, 0.115, -0.13), "ball": (0.26, 0.04, 0.03),
}, right={"hand": (0.170, 1.20, 0.36)}, arm=2.3, leg=1.75, hand=1.4, claw=0.4, toes=1.2)
J = B.J
DC, RB = np.array([0, 1.05, 0.50]), 0.52          # the door: its middle, and how tightly it curves


def door(x, y, z=0.0):
    """A point on the face of the door, x and y measured along it."""
    r = RB + z
    return DC + [r * math.sin(x / RB), y, r * math.cos(x / RB) - RB]


def skeleton():
    sk = B.skeleton()
    sk.add("door", "spine_03", DC + [0, 0, -0.10], np.eye(3), tail=DC + [0, 0.4, -0.10])
    return sk


def trunk():
    k = [Ball((0, 1.34, -0.04), (0.255, 0.215, 0.190)), (Cone((0, 0.98, -0.12), (0, 1.22, -0.08), 0.175, 0.205, (1.1, 0.85)), 0.09), (Ball(J["pelvis"], (0.205, 0.130, 0.165)), 0.08)]
    for s, x in (("l", 1), ("r", -1)):
        sh = J["upperarm_" + s]
        k += [(Ball(sh + [-x * 0.02, 0.01, 0], (0.145, 0.140, 0.140)), 0.07), (Cone(sh + [0, 0.08, -0.03], (x * 0.06, 1.57, 0.0), 0.085, 0.080), 0.07), (Cone(sh + [-x * 0.02, -0.08, -0.08], (x * 0.11, 1.05, -0.20), 0.100, 0.050), 0.06)]
        k += [(Ball((x * 0.13, 1.40, 0.095), (0.140, 0.095, 0.075), euler(22, x * 20)), 0.04), (Ball((x * 0.14, 1.42, -0.20), (0.110, 0.110, 0.060), euler(-25)), 0.035), (Ball(J["pelvis"] + [x * 0.09, -0.05, -0.07], (0.105, 0.110, 0.090)), 0.05)]
    sp = [(0, 0.93, -0.29), (0, 1.09, -0.325), (0, 1.25, -0.325), (0, 1.41, -0.260), (0, 1.54, -0.115), (0, 1.60, 0.02)]
    B.spine_line, B.back, B.up = [np.array(p) for p in sp], np.array([0, 0.2, -1.0]), np.array([0, 1, 0.2])
    for i, p in enumerate(curve(sp, 13)):
        k += [(Ball(p, (0.022, 0.024, 0.032)), 0.022)]
    return Union(k, 0.07).disp(lambda P: (fbm(P, 7, 3) - 0.5) * 0.025, 0.02)


TRUNK = trunk()


def slab():
    """The door itself."""
    pts = [(-0.36, -0.56), (-0.10, -0.64), (0.14, -0.60), (0.37, -0.50), (0.47, -0.20), (0.45, 0.16), (0.38, 0.44), (0.17, 0.50), (0.02, 0.43), (-0.16, 0.51), (-0.40, 0.42), (-0.48, 0.10), (-0.45, -0.26)]
    b = Plate(pts, 0.060, DC, e=0.014, rc=0.03, bend_x=RB)
    k = [b]
    k += [(tube([door(0.0, 0.42, 0.02), door(0.012, 0.1, 0.045), door(-0.008, -0.25, 0.045), door(0, -0.58, 0.02)], [0.040, 0.055, 0.050, 0.028], n=12, flat=(1.2, 0.8)), 0.03)]     # breastbone
    for i in range(7):       # ribs, fused edge to edge, some of them from somebody else
        y = 0.35 - i * 0.135
        for x in (1, -1):
            j = 0.022 * math.sin(i * 4.1 + x * 2)
            w = 0.46 - 0.05 * abs(i - 3)
            k += [(tube([door(x * 0.03, y + j, 0.035), door(x * w * 0.5, y + 0.045 + j, 0.050), door(x * w * 0.86, y + 0.010 + j, 0.034), door(x * w * 1.03, y - 0.050, 0.0)], [0.026, 0.031, 0.026, 0.012], n=10, flat=(0.8, 1.2)), 0.016)]
    for x, h in ((1, 0.47), (-1, 0.48)):      # hands opened flat along the top edge, knuckles out
        for i in range(4):
            a = x * (0.12 + i * 0.075)
            t = h - 0.02 * abs(i - 1.5)
            k += [(tube([door(a * 0.92, t - 0.16, 0.03), door(a, t - 0.02, 0.040), door(a * 1.06, t + 0.055, 0.028), door(a * 1.10, t + 0.12 - 0.015 * i, 0.012)], [0.024, 0.024, 0.019, 0.006], n=9), 0.012), (Ball(door(a, t - 0.02, 0.040), 0.029), 0.012)]
    u = Union(k, 0.02)
    for x, y, r in ((0.27, -0.10, 0.026), (-0.30, 0.18, 0.030), (-0.22, -0.36, 0.024), (0.16, 0.24, 0.018), (0.36, 0.28, 0.022)):       # rounds that did not get through
        u = u.cut(Ball(door(x, y, 0.065), r), 0.010)
    return u.disp(lambda P: (fbm(P, 16, 3) - 0.5) * 0.016 + ridge(P, 9, 2, off=4) ** 8 * -0.010, 0.012)


def old_bone(c):
    P = c.P
    n = fbm(P, 12, 4)
    c.col = M.mix(M.rgb("8f8264") * (0.75 + 0.4 * n)[:, None], M.rgb("b3a784"), smooth(0.2, 0.8, c.edge) * 0.8).astype(F)
    c.col = M.mix(c.col, M.rgb("3a2e22"), np.clip(c.cavity * 1.1 + (1 - c.ao) * 0.8, 0, 1) * 0.9)
    c.col = M.mix(c.col, M.rgb("54422e"), smooth(0.5, 0.75, fbm(P, 6, 4, off=3)) * 0.65)
    c.col = M.mix(c.col, M.rgb("241b15"), smooth(0.955, 0.988, ridge(P, 14, 3, off=6)) * 0.9)
    c.col = M.mix(c.col, M.rgb("4d211b"), smooth(0.62, 0.8, fbm(P, 9, 4, s=(1, 0.4, 1), off=15)) * 0.6)
    c.rough = (0.6 + 0.25 * n).astype(F)
    M.finish(c, 0.45, top=0.95)


def head():
    c, R = J["Head"], euler(14)
    B.at = at = lambda *p: c + R @ (np.array(p, float) * 1.06)
    k = [Ball(at(0, 0.050, 0.0), (0.082, 0.082, 0.104), R), (Ball(at(0, -0.005, 0.062), (0.062, 0.050, 0.048), R), 0.03), (Cone(J["neck_01"] - [0, 0.05, 0.03], at(0, 0.0, -0.02), 0.115, 0.080), 0.06)]
    for x in (1, -1):
        k += [(Cone(at(x * 0.056, 0.064, 0.080), at(x * 0.008, 0.044, 0.100), 0.020, 0.018), 0.012), (Ball(at(x * 0.058, 0.012, 0.062), (0.026, 0.020, 0.032)), 0.015)]
    h = Union(k, 0.035)
    for x in (1, -1):
        h = h.cut(Ball(at(x * 0.031, 0.030, 0.100), (0.020, 0.013, 0.026), R @ euler(0, 0, x * -12)), 0.006).cut(Ball(at(x * 0.008, 0.004, 0.112), (0.006, 0.009, 0.012)), 0.003)
    return h.cut(tube([at(0.044, -0.034, 0.075), at(0.02, -0.030, 0.104), at(-0.02, -0.030, 0.104), at(-0.044, -0.034, 0.075)], 0.012, n=8), 0.006)


def crest():
    """Bone coming up through the brow and over the shoulders: the start of more of it."""
    k, r = [], np.random.default_rng(5)
    for i in range(5):
        a = (i - 2) * 0.34
        p = B.at(math.sin(a) * 0.075, 0.090 + 0.02 * math.cos(a), 0.075 * math.cos(a))
        k.append(tube([p - [0, 0.02, 0], p + [math.sin(a) * 0.02, 0.022, 0.012], p + [math.sin(a) * 0.05, 0.055 + 0.015 * (i % 2), -0.005]], [0.026, 0.020, 0.004], n=6))
    for s, x in (("l", 1), ("r", -1)):
        sh = J["upperarm_" + s]
        for i, (d, w) in enumerate((((0.35, 1, 0.25), 0.125), ((0.9, 0.75, 0.15), 0.120), ((1.0, 0.05, 0.15), 0.110))):
            o = norm(np.array(d) * [x, 1, 1])
            dn = norm(np.array([x * 0.4, -1, 0]) - o * np.dot([x * 0.4, -1, 0], o))
            k.append(Plate([(-w, -w * 0.8), (w, -w * 0.8), (w * 1.05, w * 0.35), (w * 0.4, w * 0.85), (-w * 0.3, w * 0.7), (-w * 1.05, w * 0.4)], 0.032, sh + o * 0.150, frame(dn, o), e=0.007, rc=0.014, bend_x=0.16, bend_y=0.26))
        for i in range(3):
            p = sh + np.array([x * (0.02 + 0.05 * i), 0.150 - 0.022 * i, -0.02])
            k.append(tube([p, p + [x * 0.03, 0.05, -0.02], p + [x * 0.07, 0.10 + r.uniform(0, 0.03), -0.05]], [0.022, 0.016, 0.003], n=6))
    return Union(k, 0.004).disp(lambda P: (fbm(P, 20, 3) - 0.5) * 0.012, 0.008)


def wound():
    """The back: no skin on it at all."""
    q = TRUNK.grow(0.010)

    def keep(P):
        a = np.abs(P[:, 0]) - 0.165 * smooth(0.92, 1.12, P[:, 1]) * smooth(1.60, 1.38, P[:, 1]) - 0.02
        return np.maximum(a + (fbm(P, 13, 3, off=4) - 0.5) * 0.12, P[:, 2] + 0.13).astype(F)
    return _clip(q.disp(lambda P: np.abs(np.cos((P[:, 0] * (1 + 0.6 * P[:, 1]) + np.sign(P[:, 0]) * P[:, 1] * 0.35) * 95)) ** 0.7 * 0.010, 0.01), keep)


def parts():
    skin = M.flesh("7d7463", bruise="58434a", limb=lambda P: smooth(0.40, 0.08, P[:, 1]) * 0.9, bloom=near(B.spine_line[1:4], 0.20, 0.10), wet=0.2)
    lit = [((0.045, 1.13, -0.335), 0.034), ((-0.050, 1.20, -0.340), 0.040), ((0.055, 1.29, -0.325), 0.044), ((-0.040, 1.35, -0.305), 0.032), ((0.10, 1.21, -0.300), 0.026), ((-0.105, 1.29, -0.285), 0.028), ((0.02, 1.42, -0.265), 0.028), ((-0.01, 1.05, -0.325), 0.024), ((0.105, 1.38, -0.265), 0.022)]
    out = [p for p in B.parts(TRUNK, skin, M.cloth("3d3d42", var=0.6, fade="77736a", dust=0.6), hem=(0.24, 0.33), loose=1.1) if not p.name.startswith("claws")]
    return out + [
        Part("head", head(), M.flesh("7d7463", bruise="58434a", wet=0.35), ["spine_03", "neck_01", "Head"], 0.004, 1900, detail=skin_detail, uv=1.5, soft=0.04),
        Part("eyes", Union([Ball(B.at(x * 0.031, 0.030, 0.085), 0.0115) for x in (1, -1)]), M.glowing("8ff5dc", 1, 0.9), "Head", 0.003, 120, hide=False),
        Part("door", slab(), old_bone, "door", 0.007, 7600, uv=1.25, hide=False, detail=lambda P: (fbm(P, 110, 3) - 0.5) * 0.003 + ridge(P, 40, 2, off=2) ** 5 * 0.0015),
        Part("webs", Union([Cone(J["hand_l"], door(0.26, 0.02, -0.055), 0.062, 0.050), Cone(J["hand_r"], door(-0.26, 0.10, -0.055), 0.062, 0.050), Cone(J["hand_l"], door(0.18, -0.24, -0.05), 0.045, 0.035), Cone(J["hand_r"], door(-0.17, 0.34, -0.05), 0.045, 0.035), Cone(J["hand_r"], door(-0.22, -0.18, -0.05), 0.040, 0.030)], 0.04).disp(lambda P: ridge(P, 20, 2, off=3) ** 3 * 0.012, 0.012), raw(), "door", 0.006, 1300, hide=False),
        Part("crest", crest(), old_bone, ["Head", "clavicle_l", "clavicle_r", "upperarm_l", "upperarm_r"], 0.0055, 3400, soft=0.02, hide=False),
        Part("wound", wound(), raw(), ["pelvis"] + SPINE + ["neck_01"], 0.006, 2200, soft=0.05, hide=False),
        Part("tissue", clumps([(np.array(p) + [0, 0, 0.018], r * 1.25) for p, r in lit]), M.growth(), ["pelvis"] + SPINE, 0.0055, 1500, soft=0.05),
        Part("sacs", sac_balls([(p, r) for p, r in lit]), M.sac(), ["pelvis"] + SPINE, 0.0045, 1100, soft=0.05, uv=0.7),
    ]


# --- movement ------------------------------------------------------------------------------------

G = Mover(B, stance={"l": (0.02, 0, 0.12), "r": (-0.03, 0, -0.10)}, knee=(0.5, 0, 1), foot_yaw=18)


def carry(p, d=(0, 0, 0), x=0.0, y=0.0, z=0.0):
    """Holds the door out in front: upright in the world, whatever the back is doing."""
    i = p.i("door")
    ch = p.at("spine_03")
    want = ch + euler(0, y, 0) @ (DC + [0, 0, -0.10] - J["spine_03"] + np.array(d, float))
    par = p.i("spine_03")
    p.off[i] = np.zeros(3)
    p.fk()
    p.off[i] = p.G[par].T @ (want - p.at("door"))
    p.fk()
    p.aim("door", euler(x, y, z))
    for s in "lr":
        e = p.at("door") + p.G[i] @ (J["hand_" + s] - DC - [0, 0, -0.10])
        G.hands(p, s, e, elbow=(1, -0.5, -0.4), curl=30)


def idle(t, p):
    L = 3.6
    w = 2 * math.pi * t / L
    a = G.sway(p, w, 0.8)
    p.spread(SPINE, x=6)
    peek = keys({0: 0, 1.2: 0, 1.45: 1, 2.4: 1, 2.7: 0}, L)(t)
    p.turn("neck_01", x=4 - 6 * peek, z=-10 * peek)
    p.turn("Head", x=-4, y=-16 * peek + 6 * a, z=-8 * peek)
    for s in "lr":
        G.feet(p, s)
    carry(p, (0.0, -0.05 + 0.014 * math.sin(2 * w), 0), x=2 + 1.5 * math.sin(2 * w), y=4 * a + 5 * peek, z=2 * a)


T_RUN = 0.72


def run(t, p):
    """A heavy trudge; the door swings and it has to catch up with it."""
    u = G.run(t, p, T_RUN, crouch=0.10, lean=16, lift=0.14, reach=0.66, bob=0.045, twist=5, hips=9, wide=1.05, foot_pitch=44)
    w = 2 * math.pi * u
    p.turn("Head", x=-14)
    carry(p, (0.02 * math.sin(w), 0.02 * math.sin(2 * w), 0), x=8 + 3 * math.sin(2 * w + 0.6), y=9 * math.cos(w), z=4 * math.sin(w))


def brace(t, p):
    """Door to the ground, everything behind it."""
    w = 2 * math.pi * t
    p.move("pelvis", (0, -0.20, -0.02))
    p.turn("pelvis", x=10)
    p.spread(SPINE, x=22)
    p.turn("neck_01", x=6)
    p.turn("Head", x=-22, y=4 * math.sin(w))
    G.feet(p, "l", G.foot["l"] + [0.02, 0, 0.08])
    G.feet(p, "r", G.foot["r"] + [-0.03, 0.02, -0.16], pitch=26, toe=-24)
    carry(p, (0, -0.16 + 0.004 * math.sin(2 * w), -0.02), x=-5)


def attack(t, p):
    """Winds the door back over its shoulder and drops the edge of it on you."""
    up = keys({0: 0, 0.26: 1, 0.33: 1, 0.43: 0, 1.1: 0})(t)
    k = keys({0: 0, 0.31: 0, 0.42: 1, 0.66: 0.95, 1.1: 0})(t)
    p.move("pelvis", (0, 0.03 * up - 0.12 * k, -0.08 * up + 0.24 * k))
    p.turn("pelvis", x=-10 * up + 14 * k, y=10 * up - 6 * k)
    p.spread(SPINE, x=-22 * up + 26 * k, y=8 * up)
    p.turn("Head", x=12 * up - 20 * k)
    G.feet(p, "l", G.foot["l"] + [0, 0.10 * math.sin(math.pi * min(1, t / 0.4)) * (t < 0.4), 0.28 * k])
    G.feet(p, "r", pitch=34 * k, toe=-30 * k)
    carry(p, (0, 0.40 * up - 0.24 * k, -0.10 * up + 0.12 * k), x=-46 * up + 34 * k, z=10 * up, y=6 * up)


def hit(t, p):
    k, late = G.flinch(t, p)
    carry(p, (0, 0.03 * late, -0.02 * k), x=-10 * k + 8 * late, y=-10 * k, z=8 * late)


def death(t, p):
    """The knees go and the door goes ahead of it; it comes down across its own shield."""
    snap = keys({0: 0, 0.08: 1, 0.35: 0.2, 0.5: 0})(t)
    kneel = keys({0: 0, 0.12: 0.05, 0.46: 1, 1.8: 1})(t)
    fall = keys({0: 0, 0.42: 0.04, 0.84: 1.02, 0.94: 0.98, 1.06: 1, 1.8: 1})(t)
    door_ = keys({0: 0, 0.30: 0.04, 0.72: 1.03, 0.80: 0.97, 0.90: 1, 1.8: 1})(t)
    p.move("pelvis", (0.02, -0.46 * kneel + 0.10 * fall, 0.05 * kneel - 0.08 * snap + 0.04 * fall))
    p.turn("pelvis", x=-12 * snap + 8 * kneel + 60 * fall, z=5 * fall)
    p.spread(SPINE, x=-18 * snap + 12 * kneel - 4 * fall, y=-10 * fall)
    p.turn("Head", x=16 * kneel - 20 * fall, y=40 * fall, z=14 * fall)
    if fall > 0:
        G.settle(p, {"spine_02": 0.27, "spine_03": 0.26, "Head": 0.16}, fall)
    h = p.at("pelvis")
    for s in "lr":
        x = 1 if s == "l" else -1
        kn = np.array([x * 0.24, 0.09, h[2] - 0.34 + 0.04 * x])
        out = np.array([x * 0.27, 0.08, h[2] - 0.62 + 0.08 * x])
        G.feet(p, s, G.foot[s] * (1 - kneel) + (kn * (1 - fall) + out * fall) * kneel, pitch=70 * kneel, yaw=18, knee=(0.6, -0.3 * kneel, 1))
    ch = p.at("spine_03")
    lie = np.array([0.03, 0.085, ch[2] + 0.02])
    stand = ch + DC + [0, 0, -0.10] - J["spine_03"]
    want = stand * (1 - door_) + lie * door_
    i = p.i("door")
    p.off[i] = p.G[p.i("spine_03")].T @ (want - p.at("door"))
    p.fk()
    p.aim("door", euler(82 * door_ - 8 * snap, 0, 0))
    for s in "lr":
        x = 1 if s == "l" else -1
        e = p.at("door") + p.G[i] @ (J["hand_" + s] - DC - [0, 0, -0.10])
        G.hands(p, s, e, elbow=(1, 0.2 * fall - 0.4, -0.4), curl=30)


def clips(sk):
    return [Clip("Carapace_Idle", sk, 3.6, idle, loop=True), Clip("Carapace_Run", sk, T_RUN, run, loop=True), Clip("Carapace_Brace", sk, 1.0, brace, loop=True), Clip("Carapace_Attack", sk, 1.1, attack),
            Clip("Carapace_HitReact", sk, 0.5, hit), Clip("Carapace_Death", sk, 1.8, death)]
