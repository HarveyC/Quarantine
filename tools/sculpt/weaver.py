"""The Weaver: it sews the others shut. A small stooped body bound in its own silk, the hands given
over entirely to spinning, four long needles risen out of the back to do the work. It started on itself:
the eyes and the mouth are stitched."""
import math

import numpy as np

import paint as M
from anim import Clip, keys, rot_between
from build import Part
from infected import SPINE, Body, Mover, clumps, garment, near, sac_balls, skin_detail
from sdf import Ball, Cone, F, Ring, Union, euler, fbm, frame, noise, norm, ridge, smooth, tube

B = Body({
    "pelvis": (0, 0.90, -0.05), "spine_01": (0, 0.99, -0.07), "spine_02": (0, 1.12, -0.08), "spine_03": (0, 1.25, -0.04), "neck_01": (0, 1.37, 0.05), "Head": (0, 1.42, 0.14),
    "clavicle": (0.03, 1.34, 0.04), "upperarm": (0.160, 1.32, 0.02), "lowerarm": (0.220, 1.08, -0.05), "hand": (0.115, 1.02, 0.19),
    "thigh": (0.085, 0.88, -0.04), "calf": (0.110, 0.49, 0.04), "foot": (0.115, 0.10, -0.06), "ball": (0.13, 0.033, 0.07),
}, right={"hand": (0.105, 1.07, 0.21)}, arm=0.92, leg=0.95, hand=1.0, claw=0.9, toes=0.95, fingers=4)
J = B.J
N = {}      # the needle arms: root, first knee, second knee, point
for s_, x_ in (("l", 1), ("r", -1)):
    N["a", s_] = [np.array(p) * [x_, 1, 1] for p in ((0.060, 1.33, -0.13), (0.400, 1.78, -0.26), (0.640, 1.52, 0.20), (0.520, 1.00, 0.56))]
    N["b", s_] = [np.array(p) * [x_, 1, 1] for p in ((0.065, 1.18, -0.16), (0.470, 1.42, -0.34), (0.700, 0.98, -0.06), (0.640, 0.36, 0.10))]
NK = [(n, s) for n in "ab" for s in "lr"]


def skeleton():
    sk = B.skeleton()
    for n, s in NK:
        a, b, c, d = N[n, s]
        sk.add("n%s1_%s" % (n, s), "spine_03" if n == "a" else "spine_02", a, frame(b - a), tail=b)
        sk.add("n%s2_%s" % (n, s), "n%s1_%s" % (n, s), b, frame(c - b), tail=c)
        sk.add("n%s3_%s" % (n, s), "n%s2_%s" % (n, s), c, frame(d - c), tail=d)
    for i in range(5):
        c, e = train(i)
        sk.add("silk%d" % i, "pelvis", c, frame(e - c), tail=e)
    return sk


def train(i):
    a = math.radians(180 + (i - 2) * 58)
    return np.array([0.10 * math.sin(a), 0.86, 0.09 * math.cos(a) - 0.03]), np.array([0.27 * math.sin(a), 0.22, 0.25 * math.cos(a) - 0.05])


TRUNK = B.trunk(chest=(0.120, 0.150, 0.098), waist=0.066, hips=0.110, g=0.88, knuckles=0.014)


def needle(n, s):
    a, b, c, d = N[n, s]
    k = [tube([a, a * 0.6 + b * 0.4 + [0, 0.02, 0], b], [0.026, 0.021, 0.015], n=8), (Ball(b, 0.022), 0.008), (tube([b, b * 0.6 + c * 0.4, c], [0.015, 0.017, 0.011], n=8), 0.006), (Ball(c, 0.0165), 0.006)]
    k += [(tube([c, c * 0.6 + d * 0.4 + [0, 0, 0.012], d], [0.012, 0.0115, 0.0008], n=10), 0.005)]
    for i in range(3):       # old thread still knotted at the joints
        k.append(Ring(b + (c - b) * (0.03 + 0.018 * i), norm(c - b + [0.03 * i, 0, 0]), 0.0165, 0.0030))
    u = Union(k, 0.012)
    e = c + (d - c) * 0.72       # the eye of the needle
    return u.cut(tube([e, e + (d - c) * 0.10], 0.0042, flat=(0.8, 3), k=0), 0.001).disp(lambda P: ridge(P, 40, 2, off=2) ** 5 * 0.002, 0.002)


def lacquer(c):
    n = fbm(c.P, 24, 4)
    c.col = (M.rgb("2a2422") * (0.6 + 0.8 * n)[:, None]).astype(F)
    c.col = M.mix(c.col, M.rgb("8d8068"), smooth(0.35, 0.85, c.edge * (0.5 + n)) * 0.7)
    d = np.full(len(c.P), 9.0, F)
    for q in NK:
        d = np.minimum(d, np.linalg.norm(c.P - F(N[q][3]), axis=1))
    c.col = M.mix(c.col, M.rgb("c4b894"), smooth(0.30, 0.05, d))
    c.rough = np.clip(0.30 + 0.3 * (n - 0.5), 0, 1).astype(F)
    M.finish(c, 0.0)


def head():
    c, R = J["Head"], euler(10)
    B.at = at = lambda *p: c + R @ np.array(p, float)
    k = [Ball(at(0, 0.055, -0.010), (0.078, 0.086, 0.108), R), (Ball(at(0, 0.0, 0.055), (0.050, 0.050, 0.046), R), 0.035), (Cone(J["neck_01"] - [0, 0.02, 0.03], at(0, 0, -0.02), 0.040, 0.044), 0.04)]
    for x in (1, -1):
        k += [(Cone(at(x * 0.055, 0.020, 0.040), at(x * 0.028, 0.004, 0.088), 0.014, 0.010), 0.014), (Ball(at(x * 0.032, 0.036, 0.074), (0.021, 0.016, 0.014)), 0.010)]
    h = Union(k, 0.035)
    for x in (1, -1):        # lids pulled together
        h = h.cut(tube([at(x * 0.012, 0.031, 0.094), at(x * 0.033, 0.034, 0.091), at(x * 0.054, 0.040, 0.074)], 0.0034, n=6), 0.004)
    return h.cut(tube([at(0.036, -0.030, 0.080), at(0.012, -0.022, 0.100), at(-0.014, -0.024, 0.100), at(-0.038, -0.034, 0.078)], 0.0042, n=8), 0.005)


STITCH = [((-0.030, -0.030, 0.092), 0.013), ((-0.018, -0.024, 0.101), 0.014), ((-0.005, -0.022, 0.104), 0.014), ((0.008, -0.022, 0.103), 0.014), ((0.021, -0.026, 0.098), 0.013), ((0.031, -0.030, 0.090), 0.012),
          ((0.022, 0.032, 0.094), 0.010), ((0.033, 0.034, 0.092), 0.011), ((0.045, 0.037, 0.084), 0.010), ((-0.022, 0.032, 0.094), 0.010), ((-0.033, 0.034, 0.092), 0.011), ((-0.045, 0.037, 0.084), 0.010)]


def stitches():
    k = []
    for i, (p, h) in enumerate(STITCH):
        t = 0.004 * (-1) ** i
        k.append(tube([B.at(p[0] - t, p[1] - h, p[2] - 0.006), B.at(p[0], p[1], p[2] + 0.003), B.at(p[0] + t, p[1] + h, p[2] - 0.006)], 0.0024, n=5))
    e = B.at(0.036, -0.030, 0.086)       # the end of it left hanging
    k.append(tube([e, e + [0.012, -0.05, 0.02], e + [0.004, -0.12, 0.005], e + [0.018, -0.19, 0.012]], 0.0020, n=10))
    return Union(k)


def bind():
    """Silk wound round and round: a corset, a cowl, a skirt that drags."""
    loose = Union([TRUNK, (Cone((0, 1.33, 0.0), (0, 0.95, -0.05), 0.135, 0.115, (1.12, 0.9)), 0.04), (Cone((0, 0.96, -0.05), (0, 0.20, -0.06), 0.115, 0.285, (1.0, 0.95)), 0.05), (Cone(J["neck_01"] - [0, 0.04, 0.02], J["Head"] + [0, 0.05, -0.045], 0.075, 0.098), 0.05)], 0.05)

    def folds(P):
        up = smooth(0.90, 1.0, P[:, 1])
        a = np.arctan2(P[:, 0], P[:, 2] + 0.05)
        wrap = np.abs(np.sin((P[:, 1] + 0.05 * np.sin(a + 1.0) + 0.02 * noise(P, 6)) * 75)) ** 0.6 * 0.007
        fall = ridge(P, 9, 2, s=(1.3, 0.22, 1.3), off=5) ** 2 * 0.030
        return wrap * up + fall * (1 - up) + 0.004

    def keep(P):
        a = np.arctan2(P[:, 0], P[:, 2] + 0.05)
        rag = fbm(P, 17, 3, s=(1, 0.09, 1), off=4) - 0.5
        hem = 0.26 + 0.34 * smooth(1.0, 0.2, np.abs(a)) + rag * 0.42 - P[:, 1]
        face = np.minimum(smooth(1.30, 1.36, P[:, 1]) * 0.3 - 0.1, 0.095 - np.linalg.norm((P - F(B.at(0, 0.015, 0.09))) * F([1, 0.85, 1]), axis=1) + (fbm(P, 20, 2) - 0.5) * 0.03)
        over = P[:, 1] - 1.505 + (P[:, 2] - 0.1) * 0.3
        arms = np.minimum(np.abs(P[:, 0]) - 0.152, P[:, 1] - 1.10)
        return np.maximum.reduce([hem, face, over, arms, smooth(0.62, 0.68, fbm(P, 12, 3, off=22)) * 0.03 - 0.008])
    return garment(loose.disp(folds, 0.03), keep, 0.010)


def silk(c):
    P = c.P
    n = fbm(P, 12, 4)
    f = ridge(P, 70, 2, s=(1, 0.25, 1), off=9)
    c.col = (M.rgb("a19a88") * (0.55 + 0.45 * n + 0.2 * f)[:, None]).astype(F)
    c.col = M.mix(c.col, M.rgb("4d4438"), smooth(0.5, 0.75, fbm(P, 6, 4, off=2)) * 0.6)
    c.col = M.mix(c.col, M.rgb("4a221d"), smooth(0.66, 0.78, fbm(P, 9, 4, off=31)) * 0.75)       # somebody's blood
    thr = smooth(0.965, 0.992, ridge(P, 13, 2, s=(1, 0.4, 1), off=14))
    c.glow[:, 1] = thr * 0.45
    c.rough = (0.65 - 0.2 * f).astype(F)
    M.finish(c, 0.5, top=0.5)


def spinners():
    """What the hands are for now: glands swollen along the forearms, spools between the fingers."""
    k = []
    for s in "lr":
        el, wr = J["lowerarm_" + s], J["hand_" + s]
        x = 1 if s == "l" else -1
        for i in range(4):
            p = el + (wr - el) * (0.2 + 0.2 * i) + [x * 0.022, -0.012, 0]
            k.append((p, 0.021 - 0.002 * i, wr - el))
        k.append((wr + norm(wr - el) * 0.05 + [0, -0.022, 0.0], 0.021))
    return sac_balls(k)


def parts():
    skin = M.flesh("8a8478", bruise="5c4a55", limb=lambda P: np.maximum(smooth(0.35, 0.05, P[:, 1]), smooth(0.05, 0.22, P[:, 2]) * (P[:, 1] < 1.2) * (P[:, 1] > 0.9)) * 0.85, bloom=near([N[q][0] for q in NK], 0.10, 0.03), wet=0.3)
    sl, sl_in = bind()
    tr = ["silk%d" % i for i in range(5)]
    out = B.parts(TRUNK, skin) + [
        Part("head", head(), M.flesh("948e82", bruise="5c4a55", wet=0.3), ["neck_01", "Head"], 0.0033, 2000, detail=skin_detail, uv=1.6, soft=0.03),
        Part("stitches", stitches(), M.glowing("8ff5dc", 1, 0.55, rough=0.4), "Head", 0.0018, 700, uv=0.8, hide=False),
        Part("silk", sl, silk, SPINE + ["pelvis", "neck_01", "Head"] + tr, 0.006, 5200, soft=0.045, hide=False, drop=sl_in, detail=lambda P: ridge(P, 95, 2, s=(1, 0.3, 1), off=9) ** 2 * 0.0016),
        Part("glands", spinners(), M.sac(), ["lowerarm_l", "hand_l", "lowerarm_r", "hand_r"], 0.004, 800, uv=0.7, soft=0.02),
        Part("roots", clumps([(N[q][0] + norm(N[q][1] - N[q][0]) * 0.015, 0.046) for q in NK] + [((0, 1.30, -0.13), 0.035), ((0, 1.18, -0.16), 0.035)]), M.growth(glow=0.5), ["spine_02", "spine_03"], 0.0045, 1500, soft=0.03),
    ]
    for n, s in NK:
        out.append(Part("needle%s_%s" % (n, s), needle(n, s), lacquer, ["n%s%d_%s" % (n, i, s) for i in (1, 2, 3)], 0.0034, 1200, soft=0.008))
    k = [tube([B.finger("l", i)[2], B.finger("r", (i + 1) % 4)[2] + [0, -0.01 - 0.012 * i, 0.01]], 0.0020) for i in range(3)]
    out.append(Part("threads", Union(k), M.glowing("a8ffe9", 1, 0.9), ["hand_l", "hand_r"], 0.0018, 200, uv=0.5, soft=0.02, hide=False))
    return out


# --- movement ------------------------------------------------------------------------------------

G = Mover(B, elbow=(1.0, -0.2, -0.6), foot_yaw=6)
SPR = {"silk%d" % i: (55, 5, 0.75) for i in range(5)}


def needles(p, tgt):
    """Points the needle arms: tgt {(n, s): shift of the tip from rest, in the chest's axes}."""
    for n, s in NK:
        a, b, c, d = N[n, s]
        x = 1 if s == "l" else -1
        par = p.G[p.i("spine_03" if n == "a" else "spine_02")]
        root = p.at("n%s1_%s" % (n, s))
        sh = np.array(tgt.get((n, s), (0, 0, 0)), float) * [x, 1, 1]
        e = root + par @ (c - a + sh * 0.55)
        p.reach("n%s1_%s" % (n, s), "n%s2_%s" % (n, s), "n%s3_%s" % (n, s), e, par @ np.array([x * 0.5, 1, -0.5]), rest_pole=b - (a + c) / 2)
        want = root + par @ (d - a + sh)
        kn = p.at("n%s3_%s" % (n, s))
        p.aim("n%s3_%s" % (n, s), rot_between(d - c, want - kn))


def spin(p, t, rate=1.0, amp=1.0, d=(0, 0, 0)):
    """The hands never stop: knitting the air in front of the belly."""
    for s in "lr":
        x = 1 if s == "l" else -1
        a = t * 2 * math.pi * rate + (0 if s == "l" else math.pi)
        G.hands(p, s, G.rest_hand(p, s) + np.array([0.028 * math.cos(a) * x, 0.026 * math.sin(a), 0.016 * math.cos(2 * a)]) * amp + np.array(d) * [x, 1, 1], curl=12 + 12 * math.sin(a * 2), spread=4)


def idle(t, p):
    L = 3.0
    w = 2 * math.pi * t / L
    G.sway(p, w, 0.6)
    p.spread(SPINE, x=5)
    p.turn("Head", x=8 + 3 * math.sin(2 * w), y=10 * math.sin(w), z=-7 * math.sin(w + 0.8))
    for s in "lr":
        G.feet(p, s)
    spin(p, t, 4 / L)
    needles(p, {("a", "l"): (0.05 * math.sin(w), 0.05 * math.sin(2 * w), 0.04), ("a", "r"): (0.05 * math.sin(w + 2), 0.06 * math.sin(2 * w + 1.5), 0), ("b", "l"): (0, 0.03 * math.sin(w + 1), 0.03 * math.sin(w)), ("b", "r"): (0, 0.04 * math.sin(w + 3), -0.03 * math.sin(w))})


T_RUN = 0.6


def run(t, p):
    """Its own feet hardly matter: the lower needles walk it along like stilts."""
    u = G.run(t, p, T_RUN, crouch=0.05, lean=17, lift=0.15, reach=0.60, bob=0.03)
    w = 2 * math.pi * u
    p.turn("Head", x=-10)
    spin(p, t, 2 / T_RUN, 0.6)
    st = {}
    for s, off in (("l", 0.5), ("r", 0.0)):
        q = (u + off) % 1
        st["b", s] = (0.02, keys({0: -0.20, 0.3: -0.20, 0.55: 0.22, 0.85: 0.02}, 1.0)(q), keys({0: 0.42, 0.34: -0.28, 0.6: 0.05, 0.9: 0.46}, 1.0)(q))
        st["a", s] = (0.06, 0.14 + 0.05 * math.sin(2 * w), 0.06 * math.cos(w))
    needles(p, st)


def brace(t, p):
    w = 2 * math.pi * t
    p.spread(SPINE, x=6)
    p.turn("Head", x=2, z=5 * math.sin(w))
    for s in "lr":
        G.feet(p, s)
    spin(p, t, 3, 1.3, (0, 0.06, 0.05))
    needles(p, {(n, s): (0.04, (0.24 if n == "a" else 0.35) + 0.03 * math.sin(2 * w + (n == "a")), 0.10) for n, s in NK})


def cast(t, p):
    """All four needles go in, one after another, and draw the thread tight."""
    up = keys({0: 0, 0.16: 1, 0.26: 1, 0.4: 0.2, 1.2: 0})(t)
    k = keys({0: 0, 0.2: 0, 0.42: 1, 0.85: 1, 1.2: 0})(t)
    p.move("pelvis", (0, -0.03 * k, 0.05 * k))
    p.spread(SPINE, x=-12 * up + 18 * k)
    p.turn("Head", x=-6 * up + 2 * k)
    for s in "lr":
        G.feet(p, s)
    spin(p, t, 5, 1.0, (0.06 * up, 0.12 * up + 0.10 * k, 0.12 * k))
    d = {}
    for i, q in enumerate((("a", "l"), ("a", "r"), ("b", "l"), ("b", "r"))):
        j = keys({0: 0, 0.24 + 0.09 * i: 0, 0.31 + 0.09 * i: 1, 0.42 + 0.09 * i: 0.35, 0.9: 0.4, 1.2: 0})(t)
        d[q] = (0.10 * up * (1 - j) - 0.42 * j, 0.34 * up * (1 - j) + (0.10 if q[0] == "a" else 0.72) * j, 0.04 * up + (0.32 if q[0] == "a" else 0.70) * j)
    needles(p, d)


def hit(t, p):
    k, late = G.flinch(t, p)
    spin(p, 0, 1, 1, (0.08 * late, 0.10 * late, 0.04 * late))
    needles(p, {(n, s): (0.12 * late - 0.04 * k, 0.22 * late, -0.12 * k + 0.05 * late) for n, s in NK})


def death(t, p):
    """The body drops first; the needles stay up a moment, then fold over it."""
    d, f, s = G.collapse(t, p, {"pelvis": 0.11, "spine_02": 0.11, "spine_03": 0.12, "Head": 0.09}, twist=10, head=40)
    G.limp_arms(p, t, d, f, s, out=(0.26, 0.30), fwd=(0.30, 0.44))
    q = keys({0: 0, 0.5: 0.1, 1.05: 1, 1.8: 1})(t)
    kick = keys({0: 0, 0.08: 1, 0.4: 0.3, 0.9: 0, 1.1: 0.25, 1.3: 0})(t)
    for n, sd in NK:
        a, b, c, e = N[n, sd]
        x = 1 if sd == "l" else -1
        root = p.at("n%s1_%s" % (n, sd))
        h = root + (c - a) * [1, 1.0, 1] + np.array([x * 0.10, 0.20, -0.05]) * kick
        lie = root + np.array([x * (0.46 if n == "a" else 0.36), 0.0, 0.34 if n == "a" else -0.42])
        lie[1] = 0.14
        g = h * (1 - q) + lie * q
        g[1] = max(g[1], 0.05)
        p.reach("n%s1_%s" % (n, sd), "n%s2_%s" % (n, sd), "n%s3_%s" % (n, sd), g, (x * 0.4, 1, -0.2 if n == "a" else 0.2), rest_pole=b - (a + c) / 2)
        kn = p.at("n%s3_%s" % (n, sd))
        L = np.linalg.norm(e - c)
        dv = norm(norm(e - c) * (1 - q) + np.array([x * 0.55, -0.12, 0.8 if n == "a" else -0.8]) * q)
        if kn[1] + dv[1] * L < 0.015:
            dv[1] = (0.015 - kn[1]) / L
            dv = norm(dv)
        p.aim("n%s3_%s" % (n, sd), rot_between(e - c, dv))


def clips(sk):
    return [Clip("Weaver_Idle", sk, 3.0, idle, loop=True, springs=SPR), Clip("Weaver_Run", sk, T_RUN, run, loop=True, springs=SPR), Clip("Weaver_Brace", sk, 1.0, brace, loop=True, springs=SPR), Clip("Weaver_Cast", sk, 1.2, cast, springs=SPR),
            Clip("Weaver_HitReact", sk, 0.5, hit, springs=SPR), Clip("Weaver_Death", sk, 1.8, death, springs=SPR)]
