"""The Stalker: it only moves when no one is looking, and it has got very good at holding still. Too
tall, stone pale, no face at all, only skin drawn smooth over where one was; the fingers have grown
into blades that hang to its shins, and quills stand up out of its back when it is about to go."""
import math

import numpy as np

import paint as M
from anim import Clip, keys
from build import Part
from infected import SPINE, Body, Mover, cloth_detail, garment, near, sac_balls
from sdf import Ball, Cone, F, Union, curve, euler, fbm, frame, norm, ridge, smooth, tube

B = Body({
    "pelvis": (0, 1.14, -0.05), "spine_01": (0, 1.25, -0.06), "spine_02": (0, 1.43, -0.08), "spine_03": (0, 1.63, -0.05), "neck_01": (0, 1.80, 0.03), "Head": (0, 1.93, 0.13),
    "clavicle": (0.035, 1.76, 0.03), "upperarm": (0.200, 1.74, 0.0), "lowerarm": (0.285, 1.37, -0.09), "hand": (0.255, 0.99, 0.04),
    "thigh": (0.09, 1.12, -0.03), "calf": (0.115, 0.63, 0.09), "foot": (0.125, 0.115, -0.07), "ball": (0.14, 0.035, 0.07),
}, right={"hand": (0.265, 0.96, 0.08)}, arm=0.92, leg=0.98, hand=1.35, claw=1.15, toes=1.15, fingers=4)
J = B.J


def blade(s, i):
    """The finger's last joint, grown on into a knife."""
    r, m, t = B.finger(s, i)
    d = norm(t - m)
    L = (0.36, 0.44, 0.42, 0.33, 0.20)[i]
    return m, d, L


def skeleton():
    sk = B.skeleton()
    for i in range(QUILLS):
        p, d, L = quill(i)
        sk.add("quill%d" % i, "spine_03" if i > 4 else "spine_02" if i > 1 else "spine_01", p, frame(d), tail=p + d * L)
    return sk


TRUNK = Union([B.trunk(chest=(0.135, 0.185, 0.100), waist=0.062, hips=0.115, g=0.95, knuckles=0.017, ribs=0.013), (Ball((0, 1.735, 0.02), (0.115, 0.055, 0.060)), 0.05)], 0.05)
QUILLS = 9


def quill(i):
    p = np.array(curve(B.spine_line[1:5], QUILLS + 1)[i])
    x = (-1) ** i
    L = 0.24 + 0.22 * math.sin(math.pi * (i + 0.8) / QUILLS)
    return p + [0.018 * x, 0, 0.012], norm(B.back * 0.75 + [0.42 * x, 0, 0] + np.array([0, -0.55, 0])), L


def quills(i):
    p, d, L = quill(i)
    o = np.array([0, 0.02, 0])
    return Union([tube([p - d * 0.02, p + d * L * 0.4 + o * 1.2, p + d * L * 0.8 + o, p + d * L], [0.015, 0.0125, 0.007, 0.0010], n=9, flat=(0.7, 1.2), k=0.002)])


def head():
    """An egg. The sockets and the mouth can just be made out from inside."""
    R = euler(14)
    B.at = at = lambda *p: J["Head"] + R @ np.array(p, float)
    k = [Ball(at(0, 0.055, 0.0), (0.078, 0.105, 0.108), R), (Ball(at(0, -0.030, 0.052), (0.050, 0.058, 0.050), R), 0.045), (Cone(J["neck_01"], at(0, -0.01, -0.02), 0.042, 0.045), 0.05)]
    for x in (1, -1):
        k += [(Cone(at(x * 0.045, -0.05, -0.01), J["clavicle_l"] * [x, 1, 1], 0.013, 0.016), 0.022)]
    h = Union(k, 0.035)
    for x in (1, -1):       # hollows, not holes
        h = h.cut(Ball(at(x * 0.035, 0.050, 0.135), (0.026, 0.020, 0.030), R @ euler(0, 0, x * 12)), 0.022)
    h = h.cut(Ball(at(0, -0.045, 0.125), (0.032, 0.022, 0.026), R), 0.018)

    def strain(P):       # skin pulled into threads where the mouth would open
        q = (P - F(at(0, -0.045, 0.098))) @ F(R)
        m = smooth(0.040, 0.022, np.abs(q[:, 0])) * smooth(0.030, 0.014, np.abs(q[:, 1])) * (q[:, 2] > -0.02)
        return np.cos(q[:, 0] * 640) * 0.0022 * m
    return h.disp(strain, 0.003)


def marble(c):
    """White, dry, veined in grey: more statue than skin. The hands and shins go black."""
    P = c.P
    n = fbm(P, 8, 4)
    c.col = (M.rgb("a39f93") * (0.78 + 0.34 * n)[:, None]).astype(F)
    v = smooth(0.90, 0.985, ridge(P, 8, 3, s=(1, 0.5, 1), off=3))
    c.col = M.mix(c.col, M.rgb("5e5d5f"), v * 0.75)
    c.col = M.mix(c.col, M.rgb("77706a"), smooth(0.55, 0.75, fbm(P, 5, 4, off=8)) * 0.6)
    crack = smooth(0.965, 0.992, ridge(P, 15, 2, off=12)) * smooth(0.45, 0.6, fbm(P, 4, off=5))
    c.col = M.mix(c.col, M.rgb("1c1a19"), crack)
    k = np.clip(np.maximum(smooth(1.10, 0.86, P[:, 1]) * (np.abs(P[:, 0]) > 0.19), smooth(0.46, 0.08, P[:, 1])) + (fbm(P, 20, 4, s=(1, 0.3, 1), off=7) - 0.5) * 0.8, 0, 1)
    c.col = M.mix(c.col, M.rgb("1b1a1b"), smooth(0.3, 0.7, k) * 0.95)
    c.rough = np.clip(0.62 - 0.25 * smooth(0.3, 0.7, k) + 0.2 * (n - 0.5), 0, 1).astype(F)
    M.finish(c, 0.2)


def blades(s):
    k = []
    for i in range(5):
        m, d, L = blade(s, i)
        x = 1 if s == "l" else -1
        o = norm(np.array([x * 0.4, 0, -0.6]) - d * d.dot((x * 0.4, 0, -0.6)))
        k.append(tube([m - d * 0.006, m + d * L * 0.25 + o * 0.012, m + d * L * 0.65 + o * 0.010, m + d * L - o * 0.012], [0.0135, 0.0150, 0.0110, 0.0010], n=10, flat=(0.34, 1.25), z=o, k=0.002))
    return Union(k)


def wrap():
    """A burial sheet, or a tarpaulin; it is knotted at the hip like a loincloth."""
    pe = J["pelvis"]
    loose = Union([TRUNK, (Ball(pe, (0.150, 0.110, 0.120)), 0.03), (Cone(pe, (0, 0.62, 0.02), 0.125, 0.165, (1, 0.72)), 0.04)], 0.03)

    def keep(P):
        a = np.arctan2(P[:, 0], P[:, 2] + 0.04)
        rag = fbm(P, 16, 3, s=(1, 0.10, 1), off=6) - 0.5
        low = 0.98 - 0.40 * smooth(0.6, 0.2, np.abs(a - 0.15)) - 0.44 * smooth(0.8, 0.3, np.abs(np.abs(a) - math.pi)) + rag * 0.30
        return np.maximum.reduce([low - P[:, 1], P[:, 1] - 1.235 - 0.05 * np.sin(a + 0.6), smooth(0.64, 0.7, fbm(P, 14, 3, off=3)) * 0.03 - 0.006])
    return garment(loose.disp(lambda P: ridge(P, 9, 2, s=(1.4, 0.35, 1.4), off=2) ** 3 * 0.020 + 0.006, 0.02), keep, 0.011)


def parts():
    sp = B.spine_line
    det = lambda P: ridge(P, 26, 3, off=2) ** 6 * 0.0016 + (fbm(P, 200, 2) - 0.5) * 0.0008
    w, w_in = wrap()
    out = [p for p in B.parts(TRUNK, marble, detail=det) if not p.name.startswith("claws")]
    out += [
        Part("head", head(), marble, ["neck_01", "Head"], 0.0035, 2400, detail=det, uv=1.7, soft=0.03),
        Part("wrap", w, M.cloth("4c4840", var=0.6, fade="8a8473", dust=0.4), ["pelvis", "spine_01", "thigh_l", "thigh_r", "calf_l", "calf_r"], 0.005, 2800, detail=cloth_detail, soft=0.07, hide=False, drop=w_in),
        Part("roots", sac_balls([(quill(i)[0] + quill(i)[1] * 0.004, 0.0165, quill(i)[1]) for i in range(QUILLS)]), M.growth(glow=0.9, tip=0.7), SPINE + ["neck_01"], 0.003, 1100, soft=0.02),
    ]
    out += [Part("quill%d" % i, quills(i), M.bone("5e564b", "15120f"), "quill%d" % i, 0.003, 200) for i in range(QUILLS)]
    for s in "lr":
        out.append(Part("blades_" + s, blades(s), M.bone("4a4640", "0d0c0c"), ["claw%db_%s" % (i, s) for i in range(5)], 0.0028, 1100, uv=1.1, soft=0.003))
    return out


# --- movement ------------------------------------------------------------------------------------

G = Mover(B, stance={"l": (0.0, 0, 0.05), "r": (0.0, 0, -0.06)}, elbow=(0.6, 0.1, -1), foot_yaw=8)


def fan(p, k):
    """Quills: 0 laid flat, 1 standing."""
    for i in range(QUILLS):
        p.turn("quill%d" % i, x=38 * k * (0.7 + 0.3 * math.sin(i * 2.1)), z=(-1) ** i * -10 * k)


def hang(p, d=0.0, curl=4, spread=3):
    for s in "lr":
        x = 1 if s == "l" else -1
        G.hands(p, s, G.rest_hand(p, s) + [0.03 * x + d * x, 0.02, 0.02], curl=curl, spread=spread)


def idle(t, p):
    """Nothing, then the head is at another angle. You did not see it move."""
    L = 4.4
    w = 2 * math.pi * t / L
    p.turn("pelvis", x=3)
    p.spread(SPINE, x=9 + 0.8 * math.sin(w))
    snap = keys({0: 0, 1.40: 0, 1.45: 1, 3.10: 1, 3.15: -0.8, 4.35: -0.8, 4.4: 0}, L)(t)
    p.turn("neck_01", x=8, z=10 * snap)
    p.turn("Head", x=-10, z=17 * snap, y=8 * snap)
    for s in "lr":
        G.feet(p, s)
    tw = keys({0: 0, 2.3: 0, 2.33: 1, 2.40: 0, 2.47: 0.7, 2.52: 0}, L)(t)
    hang(p, curl=4 + 7 * tw, spread=3 + 3 * tw)
    fan(p, 0.10 + 0.14 * tw)


T_RUN = 0.66


def run(t, p):
    """Long flat strides, the arms trailing behind like a coat."""
    u = G.run(t, p, T_RUN, crouch=0.17, lean=36, lift=0.24, reach=0.90, bob=0.035, twist=5, hips=9, duty=0.24)
    w = 2 * math.pi * u
    p.turn("neck_01", x=-16)
    p.turn("Head", x=-22, z=4 * math.sin(w))
    ch = p.at("spine_03")
    for s in "lr":
        x = 1 if s == "l" else -1
        G.hands(p, s, ch + [x * 0.36, 0.0 + 0.05 * math.sin(2 * w + x), -0.52 + 0.06 * math.cos(w) * x], elbow=(0.8, 0.6, -0.3), wrist=(70, 0, x * 10), curl=-6, spread=9)
    fan(p, 0.55 + 0.1 * math.sin(2 * w))


def brace(t, p):
    w = 2 * math.pi * t
    p.move("pelvis", (0, -0.10, 0))
    p.turn("pelvis", x=8)
    p.spread(SPINE, x=22)
    p.turn("Head", x=-28, z=12 + 2 * math.sin(w))
    for s in "lr":
        x = 1 if s == "l" else -1
        G.feet(p, s, G.foot[s] + [0.05 * x, 0, 0.10 * x])
        G.hands(p, s, p.at("spine_03") + [x * 0.42, -0.12, 0.30], elbow=(1, 0.2, -0.6), wrist=(-60, 0, x * 16), curl=6 + 3 * math.sin(3 * w), spread=9)
    fan(p, 1.0)


def attack(t, p):
    """Arms open to their full width, then closed like shears."""
    up = keys({0: 0, 0.20: 1, 0.27: 1, 0.36: 0, 0.9: 0})(t)
    hit = keys({0: 0, 0.26: 0, 0.35: 1, 0.52: 0.95, 0.9: 0})(t)
    p.move("pelvis", (0, 0.03 * up - 0.12 * hit, -0.06 * up + 0.24 * hit))
    p.turn("pelvis", x=-6 * up + 14 * hit)
    p.spread(SPINE, x=-18 * up + 30 * hit)
    p.turn("neck_01", x=10 * up - 12 * hit)
    p.turn("Head", x=8 * up - 20 * hit, z=22 * hit)
    G.feet(p, "l", G.foot["l"] + [0, 0.10 * math.sin(math.pi * min(1, t / 0.33)) * (t < 0.33), 0.34 * hit])
    G.feet(p, "r", pitch=36 * hit, toe=-32 * hit)
    ch = p.at("spine_03")
    for s in "lr":
        x = 1 if s == "l" else -1
        r = G.rest_hand(p, s) + [0.03 * x, 0.02, 0.02]
        y = 0.10 if s == "l" else -0.04
        q = keys({0: r, 0.12: ch + [x * 0.55, 0.04, 0.05], 0.22: ch + [x * 0.66, 0.30, 0.02], 0.28: ch + [x * 0.62, 0.28, 0.20], 0.35: ch + [-x * 0.02, y - 0.10, 0.60], 0.42: ch + [-x * 0.20, y - 0.20, 0.46], 0.58: ch + [-x * 0.18, y - 0.24, 0.38], 0.9: r})(t)
        yaw = keys({0: 0, 0.22: 30, 0.28: 20, 0.35: -40, 0.44: -80, 0.6: -70, 0.9: 0})(t)
        G.hands(p, s, q, elbow=(1, 0.3, -0.5), wrist=(keys({0: 0, 0.2: -100, 0.35: -86, 0.55: -80, 0.9: 0})(t), x * yaw, 0), curl=keys({0: 4, 0.22: -14, 0.36: 6, 0.9: 4})(t), spread=keys({0: 3, 0.22: 13, 0.36: 4, 0.9: 3})(t))
    fan(p, max(up, hit))


def hit(t, p):
    k, late = G.flinch(t, p)
    for s in "lr":
        x = 1 if s == "l" else -1
        G.hands(p, s, G.rest_hand(p, s) + [0.03 * x + 0.16 * x * late, 0.02 + 0.16 * late, 0.02 + 0.12 * late], curl=4 - 14 * late, spread=3 + 7 * late)
    fan(p, late)


def death(t, p):
    """Comes down in pieces, like scaffolding: knees, hips, then all the length of it backwards."""
    d, f, s = G.collapse(t, p, {"pelvis": 0.10, "spine_02": 0.125, "spine_03": 0.13, "Head": 0.095}, twist=12, head=38, back=True)
    G.limp_arms(p, t, d, f, s, back=True, out=(0.52, 0.36), fwd=(-0.35, 0.35), grope=True)
    fan(p, 0.9 * s - 0.35 * f)


def clips(sk):
    return [Clip("Stalker_Idle", sk, 4.4, idle, loop=True), Clip("Stalker_Run", sk, T_RUN, run, loop=True), Clip("Stalker_Brace", sk, 1.0, brace, loop=True), Clip("Stalker_Attack", sk, 0.9, attack),
            Clip("Stalker_HitReact", sk, 0.5, hit), Clip("Stalker_Death", sk, 1.7, death)]
