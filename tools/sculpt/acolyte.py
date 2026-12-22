"""The Acolyte: followed the song until there was nothing else. Barefoot, belled, hands together; and
from the collar up it is not a head any more but a bud, shut tight, waiting to be told to open."""
import math

import numpy as np

import choir as Q
import paint as M
from anim import Clip, keys
from build import Part
from infected import SPINE, Body, Mover, cloth_detail, clumps, garment, near, sac_balls, skin_detail
from runner import _clip
from sdf import Ball, Cone, F, Ring, Rod, Union, euler, fbm, frame, noise, norm, ridge, smooth, tube

B = Body({
    "pelvis": (0, 0.87, -0.05), "spine_01": (0, 0.97, -0.065), "spine_02": (0, 1.10, -0.070), "spine_03": (0, 1.24, -0.050), "neck_01": (0, 1.365, 0.000), "Head": (0, 1.435, 0.025),
    "clavicle": (0.03, 1.34, 0.0), "upperarm": (0.150, 1.315, -0.015), "lowerarm": (0.245, 1.075, -0.040), "hand": (0.215, 0.930, 0.150),
    "thigh": (0.085, 0.85, -0.04), "calf": (0.105, 0.475, 0.025), "foot": (0.110, 0.095, -0.065), "ball": (0.120, 0.03, 0.060),
}, arm=0.88, leg=0.90, hand=0.95, claw=0.45, fingers=4)
J = B.J
N = 6
C = J["Head"] + [0, 0.115, 0.012]                 # middle of the bud
BUD = np.array([0.098, 0.150, 0.098])
TRUNK = B.trunk(chest=(0.120, 0.155, 0.095), waist=0.070, hips=0.115, g=0.90, knuckles=0.012)
HEM = 0.36


def ang(i):
    return math.radians(i * 360 / N)


def out(i):
    return np.array([math.sin(ang(i)), 0, math.cos(ang(i))])


def skeleton():
    sk = B.skeleton()
    Q.add_robe(sk, B, HEM, 0.24)
    for i in range(N):
        a = C + out(i) * 0.050 + [0, -0.122, 0]
        sk.add("petal%d" % i, "Head", a, frame((0, 1, 0), out(i)), tail=C + out(i) * 0.09 + [0, 0.01, 0])
        sk.add("lip%d" % i, "petal%d" % i, C + out(i) * 0.09 + [0, 0.01, 0], frame((0, 1, 0), out(i)), tail=C + [0, 0.150, 0])
    sk.add("bells", "pelvis", (0.045, 0.96, 0.10), tail=(0.055, 0.60, 0.15))
    return sk


def level(P):
    q = (P - F(C)) / F(BUD)
    return np.linalg.norm(q, axis=1)


def petal(i):
    """One sixth of the bud's skin, ridged down the middle, crimped where it meets its neighbours."""
    def crimp(P):
        q = P - F(C)
        a = np.arctan2(q[:, 0], q[:, 2]) - ang(i)
        a = (a + math.pi) % (2 * math.pi) - math.pi
        rib = np.exp(-((a / 0.10) ** 2)) * 0.007
        edge = smooth(0.30, 0.50, np.abs(a)) * (0.006 + 0.005 * np.sin(q[:, 1] * 110 + i))
        return (rib + edge + (fbm(P, 30, 3, off=i) - 0.5) * 0.007).astype(F)

    def keep(P):
        q = P - F(C)
        a = np.arctan2(q[:, 0], q[:, 2]) - ang(i)
        a = (a + math.pi) % (2 * math.pi) - math.pi
        r = np.hypot(q[:, 0], q[:, 2])
        return np.maximum((np.abs(a) - (math.pi / N) * 0.985) * np.maximum(r, 0.02) + 0.0008, -0.128 - q[:, 1]).astype(F)
    return _clip(Ball(C, BUD).disp(crimp, 0.014).shell(-0.011, 0.0), keep)


def tips():
    """Hooks where the petals' points cross."""
    return [Union([Cone(C + out(i) * 0.018 + [0, 0.142, 0], C + out(i) * 0.004 + [0, 0.186 + 0.006 * (i % 3), 0], 0.0105, 0.0015)]) for i in range(N)]


def petal_paint(c):
    """Grey skin outside, with the pores and veins still in it; wet and lit inside."""
    P = c.P
    q = P - F(C)
    inside = smooth(0.955, 0.925, level(P))
    M.flesh("93866f", dark="2a2220", bruise="5c4248", wet=0.4, dust=0.0)(c)
    a = (np.arctan2(q[:, 0], q[:, 2]) / (2 * math.pi) * N + 0.5) % 1.0 - 0.5
    seam = smooth(0.36, 0.50, np.abs(a))
    c.col = M.mix(c.col, M.rgb("4a1f1c"), seam * 0.75)
    ve = np.maximum(smooth(0.90, 0.97, ridge(P, 16, 3, s=(1.6, 0.6, 1.6), off=3)), 0)
    c.col = M.mix(c.col, M.rgb("2f1a1c"), ve * 0.6 * (1 - inside))
    n = fbm(P, 20, 3)
    c.col = M.mix(c.col, (M.rgb("1f6c5e") * (0.6 + 0.8 * n)[:, None]).astype(F), inside)
    c.col = M.mix(c.col, M.rgb("a8ffe9"), inside * smooth(0.10, 0.02, np.abs(a)) * 0.6)
    c.glow[:, 1] = np.clip(inside * (0.30 + 0.45 * smooth(0.10, 0.02, np.abs(a)) + 0.25 * (n - 0.4)) + seam * smooth(0.46, 0.50, np.abs(a)) * 0.30 * (1 - inside), 0, 1)
    c.rough = np.clip(c.rough - 0.25 * inside, 0.15, 1).astype(F)


def core():
    """What the bud keeps: a tongue of sacs on stalks round an open throat."""
    k = [Cone(J["neck_01"] + [0, 0.02, 0.0], C + [0, -0.100, 0], 0.050, 0.060), (Ball(C + [0, -0.088, 0], (0.062, 0.030, 0.062)), 0.02)]
    k = Union(k, 0.02).cut(Ball(C + [0, -0.060, 0], (0.030, 0.045, 0.030)), 0.008)
    return k.disp(lambda P: (fbm(P, 40, 2) - 0.5) * 0.006, 0.004)


R = np.random.default_rng(6)
STALK = []
for _i in range(11):
    _a, _r = _i * 2.4, 0.016 + 0.036 * math.sqrt(R.uniform(0.1, 1))
    STALK.append((np.array([_r * math.sin(_a), 0, _r * math.cos(_a)]), R.uniform(0.045, 0.125), R.uniform(0.010, 0.018)))


def stamens():
    k, b = [], []
    for o, h, r in STALK:
        a, e = C + [0, -0.085, 0] + o * 0.8, C + [0, -0.085 + h, 0] + o * 1.05
        k.append(tube([a, (a + e) / 2 + o * 0.2, e], [0.0055, 0.0038, 0.0042], n=6))
        b.append((e, r))
    return Union(k), sac_balls(b, 0.002)


def neck():
    """The collar of roots the bud has put down into the shoulders."""
    k = []
    for i in range(11):
        a = i * 2 * math.pi / 11 + 0.2
        o = np.array([math.sin(a), 0, math.cos(a)])
        e = J["neck_01"] + o * [0.135, 0, 0.100] + [0, -0.055 - 0.05 * (i % 3), 0.0]
        k.append(tube([C + o * 0.040 + [0, -0.100, 0], J["neck_01"] + o * 0.066 + [0, 0.020, 0], J["neck_01"] + o * [0.112, 0, 0.082] + [0, -0.025, 0], e], [0.016, 0.014, 0.011, 0.004], n=10))
    return Union(k, 0.010).disp(lambda P: (fbm(P, 36, 3) - 0.5) * 0.008, 0.006)


def buds():
    """More of them, on the way."""
    at = [((0.130, 1.335, 0.045), 0.026, (0.5, 0.8, 0.4)), ((0.095, 1.350, -0.075), 0.034, (0.3, 0.9, -0.4)), ((-0.115, 1.345, -0.050), 0.022, (-0.4, 0.9, -0.3)), ((0.155, 1.300, -0.035), 0.020, (0.9, 0.4, -0.2)), ((-0.060, 1.290, 0.095), 0.018, (-0.3, 0.2, 1))]
    k = []
    for p, r, d in at:
        d = norm(d)
        p = np.array(p)
        k += [Ball(p + d * r * 0.7, (r * 0.72, r * 1.35, r * 0.72), frame(d)), Cone(p + d * r * 1.7, p + d * r * 2.4, r * 0.30, 0.0015)]
    return Union(k, 0.006).disp(lambda P: (ridge(P, 40, 2) ** 3) * 0.004, 0.004)


def bells():
    y = 0.97
    k = []
    for i in range(7):
        a = math.radians(-80 + 26 * i)
        k.append(Q.bell((0.165 * math.sin(a), y - 0.055 - 0.012 * (i % 2), 0.135 * math.cos(a) - 0.02), 0.0165))
    return Union(k)


def anklets():
    k = []
    for s in "lr":
        a = J["foot_" + s]
        k.append(Ring(a + [0, 0.065, 0.010], (0, 1, 0), 0.036, 0.0055))
        for i in range(5):
            t = i * 2 * math.pi / 5
            k.append(Ball(a + [0.043 * math.sin(t), 0.054, 0.010 + 0.043 * math.cos(t)], 0.0095))
    return Union(k)


def parts():
    pale = M.flesh("978b79", bruise="59464c", limb=lambda P: smooth(0.34, 0.10, P[:, 1]) * 0.75 + smooth(0.10, 0.18, P[:, 2]) * (P[:, 1] > 0.8) * 0.4, wet=0.1, dust=0.5)
    ro, ro_in = Q.robe(B, TRUNK, HEM, 0.255, sleeve=0.50, drop=0.10, chest=0.142, neck=0.080)
    skin = M.flesh("93866f", wet=0.4, bloom=near([J["neck_01"] + [0, 0.04, 0]], 0.13, 0.05))
    st, sa = stamens()
    lp = lambda i: ["petal%d" % i, "lip%d" % i]
    ps = B.parts(TRUNK, pale, nails=("5a4f42", "1c1714"))
    ps[0].tris = 1500
    return ps + [
        Part("robe", ro, Q.robe_paint(0.55, 0.30, collar=near([(0, 1.36, 0.0)], 0.20, 0.10)), Q.ROBE, 0.0062, 6600, detail=cloth_detail, soft=0.045, hide=False, drop=ro_in),
        Part("rope", Q.rope(B, 0.142, ((0.03, 0.26), (0.085, 0.37))), M.cloth("6e5a3a", var=0.4, dust=0.3), ["pelvis", "bells"], 0.0034, 1300, soft=0.03, hide=False),
        Part("bells", bells(), M.metal("7d6434", rough=0.35, edge="cfae68", dust=0.1), "pelvis", 0.0026, 1500, hide=False),
        Part("anklets", anklets(), M.metal("7d6434", rough=0.35, edge="cfae68", dust=0.2), ["calf_l", "calf_r"], 0.0026, 500, hide=False, soft=0.002),
        Part("core", core(), M.flesh("5a2c28", dark="180808", wet=0.9, dust=0), ["neck_01", "Head"], 0.0038, 700, uv=1.2, soft=0.02),
        Part("stamens", st, M.flesh("9c7f6a", wet=0.8, dust=0), "Head", 0.0022, 500, hide=False),
        Part("sacs", sa, M.sac(), "Head", 0.0026, 900, hide=False),
        Part("roots", neck(), skin, ["spine_03", "neck_01", "Head"], 0.0038, 1700, detail=skin_detail, uv=1.2, soft=0.03, hide=False),
        Part("buds", buds(), M.flesh("8b7a66", wet=0.5, bloom=near([(0.1, 1.42, -0.09), (0.15, 1.40, 0.07)], 0.06, 0.02)), ["spine_03", "clavicle_l", "clavicle_r"], 0.0030, 900, uv=1.2, soft=0.03, hide=False),
    ] + [Part("petal%d" % i, petal(i), petal_paint, lp(i), 0.0030, 820, detail=skin_detail, uv=1.5, soft=0.05, hide=False, ao=False) for i in range(N)] + [
        Part("tip%d" % i, q, M.bone("6b5f4c", "1d1814"), "lip%d" % i, 0.0022, 70, hide=False) for i, q in enumerate(tips())]


# --- movement ------------------------------------------------------------------------------------

G = Mover(B, elbow=(1.0, -0.4, -0.5), foot_yaw=10)
SPR = dict(Q.SPR)
SPR["bells"] = (60, 4, 1.0)


def bud(p, k, t=0.0, shiver=0.0):
    """0 shut, 1 flat open with the tips curled back."""
    for i in range(N):
        a = ang(i)
        ax = (math.cos(a), 0, -math.sin(a))
        j = shiver * math.sin(t * 46 + i * 2.1)
        Q.tilt(p, "petal%d" % i, ax, 74 * k + j)
        Q.tilt(p, "lip%d" % i, ax, 44 * k + j)


def pray(p, k=1.0, d=(0, 0, 0), w=0.0):
    """Palms together under where the chin was."""
    c = p.at("spine_03") + p.G[p.i("spine_03")] @ np.array([0, -0.045, 0.215]) + np.array(d, float)
    for s in "lr":
        x = 1 if s == "l" else -1
        G.hands(p, s, G.rest_hand(p, s) * (1 - k) + (c + [x * 0.030, 0.004 * math.sin(w), 0]) * k, curl=4, spread=-2)
        Q.point(p, B, s, (-x * 0.10, 1.0, 0.30), k, x * 28)


def spread_arms(p, k, up=0.0, back=0.0):
    ch = p.at("spine_03")
    for s in "lr":
        x = 1 if s == "l" else -1
        G.hands(p, s, G.rest_hand(p, s) * (1 - k) + (ch + [x * 0.47, 0.02 + up, 0.04 - back]) * k, curl=4 - 14 * k, spread=8 * k, elbow=(0.5, -1, -0.5))
        Q.point(p, B, s, (x * 0.9, 0.35 + up, 0.25 - back), 0.7 * k, x * 70 * k)


def idle(t, p):
    """Rocks on its feet to something nobody else hears. Now and then the bud parts, and thinks better of it."""
    L = 4.8
    w = 2 * math.pi * t / L
    a = G.sway(p, 2 * w, 0.8)
    p.move("pelvis", (0, -0.030, 0))
    p.spread(SPINE, x=8 + 4 * math.sin(4 * w), z=2 * a)
    gape = keys({0: 0, 2.3: 0, 2.8: 0.22, 3.4: 0.26, 3.6: 0.0}, L)(t)
    p.turn("Head", x=16 - 24 * gape * 4 * 0.7, z=8 * math.sin(2 * w + 0.6))
    bud(p, 0.02 + 0.02 * math.sin(4 * w) + gape, t, 3 * gape)
    for s in "lr":
        G.feet(p, s)
    pray(p, 1.0, (0, 0, 0), 4 * w)
    Q.knees(p)


T_RUN = 0.5333


def run(t, p):
    """Arms flung wide behind it, head back: a child running to be picked up."""
    u = G.run(t, p, T_RUN, crouch=0.075, lean=10, lift=0.21, reach=0.62, bob=0.050, twist=8)
    w = 2 * math.pi * u
    p.spread(SPINE, x=-10)
    p.turn("Head", x=-14 + 5 * math.sin(2 * w), z=6 * math.sin(w))
    bud(p, 0.10 + 0.05 * math.sin(2 * w), t)
    ch = p.at("spine_03")
    for s in "lr":
        x = 1 if s == "l" else -1
        G.hands(p, s, ch + [x * 0.42, 0.03 + 0.05 * math.sin(2 * w + (x > 0)), -0.17 + 0.05 * x * math.sin(w)], curl=-4, spread=7, elbow=(0.6, -1, -0.4))
        Q.point(p, B, s, (x * 0.8, 0.3, -0.5), 0.8, x * 40)
    Q.knees(p)


def brace(t, p):
    """Full to the skin, trembling, everything held out."""
    w = 2 * math.pi * t / 0.8
    p.move("pelvis", (0.003 * math.sin(3 * w), -0.05, 0.02))
    p.spread(SPINE, x=-22 + 2 * math.sin(w))
    p.turn("Head", x=26 + 3 * math.sin(2 * w))
    G.feet(p, "l", G.foot["l"] + [0.05, 0, 0.09])
    G.feet(p, "r", G.foot["r"] + [-0.05, 0, -0.07])
    bud(p, 0.36 + 0.07 * math.sin(w), t, 5)
    spread_arms(p, 1, 0.10 + 0.015 * math.sin(2 * w))
    Q.knees(p)


def cast(t, p):
    """It opens."""
    k = keys({0: 0.36, 0.08: 0.10, 0.20: 1.12, 0.34: 0.96, 0.75: 1.0, 1.1: 0.6})(t)
    arch = keys({0: 0.8, 0.08: 0.4, 0.20: 1.2, 0.8: 1.0, 1.1: 0.7})(t)
    p.move("pelvis", (0, -0.05 + 0.05 * arch, 0.03 * arch))
    p.spread(SPINE, x=-26 * arch)
    p.turn("Head", x=keys({0: 0, 0.08: 30, 0.22: 44, 0.34: 64, 0.8: 60, 1.1: 40})(t))
    G.feet(p, "l", G.foot["l"] + [0.05, 0, 0.09])
    G.feet(p, "r", G.foot["r"] + [-0.05, 0, -0.07], pitch=16 * max(0, arch - 0.9) * 3)
    bud(p, k, t, 6 * keys({0: 1, 0.2: 1, 0.9: 0.2, 1.1: 0})(t))
    spread_arms(p, 1, 0.10 + 0.12 * arch, 0.06 * arch)
    Q.knees(p)


def hit(t, p):
    k, late = G.flinch(t, p)
    bud(p, 0.02 + 0.45 * late, t, 6 * late)
    pray(p, 1 - max(k, late), (0, 0, 0))
    Q.knees(p)


def death(t, p):
    d, f, s = G.collapse(t, p, {"pelvis": 0.11, "spine_02": 0.10, "spine_03": 0.11, "Head": 0.06}, twist=14, head=0)
    G.limp_arms(p, t, d, f, s, out=(0.40, 0.34), fwd=(0.30, 0.10), grope=False)
    p.turn("Head", x=-34 * f)
    bud(p, 0.02 + 0.3 * s + 0.62 * f, t)
    Q.lie_flat(p, f)


def clips(sk):
    return [Clip("Acolyte_Idle", sk, 4.8, idle, loop=True, springs=SPR), Clip("Acolyte_Run", sk, T_RUN, run, loop=True, springs=SPR), Clip("Acolyte_Brace", sk, 0.8, brace, loop=True, springs=SPR), Clip("Acolyte_Cast", sk, 1.1, cast, springs=SPR),
            Clip("Acolyte_HitReact", sk, 0.5, hit, springs=SPR), Clip("Acolyte_Death", sk, 1.6, death, springs=SPR)]
