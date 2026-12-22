"""The Drifter: lighter than a body should be. The lungs went on growing after everything else had
stopped, out through the back and up into one great lit bladder, and what is left of the person hangs
off the bottom of it by the ribs with its toes pointing at the floor."""
import math

import numpy as np

import paint as M
from anim import Clip, keys
from build import Part
from infected import SPINE, Body, Mover, clumps, garment, membrane, near, raw, sac_balls, shelf, skin_detail
from sdf import Ball, Cone, F, Union, euler, fbm, frame, noise, norm, ridge, smooth, tube

# It hovers: the game lifts the whole model, so y = 0 here is about a metre off the floor.
FLOOR = -0.98
B = Body({
    "pelvis": (0, 0.40, 0.02), "spine_01": (0, 0.49, 0.0), "spine_02": (0, 0.62, -0.02), "spine_03": (0, 0.75, -0.02), "neck_01": (0, 0.88, 0.05), "Head": (0, 0.90, 0.16),
    "clavicle": (0.03, 0.86, 0.04), "upperarm": (0.165, 0.86, 0.01), "lowerarm": (0.235, 0.60, 0.05), "hand": (0.215, 0.35, 0.10),
    "thigh": (0.085, 0.38, 0.02), "calf": (0.105, 0.00, 0.06), "foot": (0.105, -0.385, -0.02), "ball": (0.11, -0.52, 0.03),
}, right={"lowerarm": (0.245, 0.61, 0.0), "hand": (0.250, 0.36, -0.01), "calf": (0.10, 0.01, 0.10), "foot": (0.10, -0.36, 0.03), "ball": (0.105, -0.495, 0.085)}, arm=0.88, leg=0.88, hand=1.0, claw=0.8, toes=0.9)
J = B.J
C = np.array([0, 1.34, -0.10])
BAG = {"bag_t": (0, 1, 0), "bag_l": (1, 0.1, 0.1), "bag_r": (-1, 0.1, 0.1), "bag_f": (0, 0.1, 1), "bag_b": (0, 0.1, -1)}
TEND = 7


def tendril(i):
    a = i / TEND * 2 * math.pi + 0.5
    r = 0.26 + 0.05 * math.sin(i * 2.3)
    L = 0.75 + 0.35 * math.sin(i * 1.7 + 1) ** 2
    p = C + [r * math.sin(a), -0.235, r * math.cos(a)]
    return [p + [0.05 * math.sin(a + j) * j, -L * j / 3, 0.05 * math.cos(a * 2 + j) * j] for j in range(4)]


def skeleton():
    sk = B.skeleton()
    sk.add("bag", "spine_03", (0, 0.95, -0.09), frame((0, 1, 0)), tail=C)
    for k, d in BAG.items():
        sk.add(k, "bag", C + norm(d) * 0.16, frame(d), tail=C + norm(d) * 0.42)
    for i in range(TEND):
        q = tendril(i)
        for j in range(3):
            sk.add("tend%d%d" % (i, j), "tend%d%d" % (i, j - 1) if j else "bag", q[j], frame(q[j + 1] - q[j]), tail=q[j + 1])
    return sk


TRUNK = B.trunk(chest=(0.125, 0.150, 0.100), waist=0.062, hips=0.112, g=0.9, knuckles=0.012)


LUNG = {1: (C + [0.205, 0.02, 0.02], (0.225, 0.385, 0.300)), -1: (C + [-0.215, 0.075, -0.02], (0.245, 0.440, 0.330))}


def bag():
    """Two lungs, far too big, with the windpipe still between them."""
    k = []
    for x, (c, r) in LUNG.items():
        k += [(Ball(c, r, euler(0, 0, x * -9)), 0.035), (Ball(c + [x * 0.04, -0.17, 0.07], (0.205, 0.205, 0.250)), 0.025), (Ball(c + [x * 0.03, 0.15, -0.09], (0.190, 0.240, 0.215)), 0.025), (Cone((x * 0.05, 0.80, -0.09), c + [0, -0.25, 0], 0.045, 0.130), 0.07)]
    k += [(tube([(0, 0.82, -0.02), (0.01, 1.10, 0.10), (0.0, 1.42, 0.13), (0.03, 1.72, 0.02), (0.10, 1.86, -0.06)], [0.040, 0.046, 0.048, 0.044, 0.050], n=14).cut(Cone((0.08, 1.83, -0.04), (0.14, 1.94, -0.10), 0.020, 0.044), 0.008).disp(lambda P: np.cos(P[:, 1] * 190) * 0.005, 0.005), 0.02)]
    return Union(k, 0.03).disp(lambda P: (fbm(P, 8, 3) - 0.5) * 0.040, 0.025)


BAG_S = bag()


def seams(P):
    """Where the lobes meet the skin is thick, and all of the underside."""
    q = P - F(C)
    return smooth(0.085, 0.03, np.abs(q[:, 0] + 0.01)) + smooth(-0.10, -0.32, q[:, 1]) * 0.9 + smooth(0.78, 0.92, ridge(P, 4, 2, off=3)) * 0.6


def onto_bag(p):
    p = np.array(p, float)
    c = min((q for q, _ in LUNG.values()), key=lambda q: np.linalg.norm((p - q) * [1, 0.6, 1]))
    d = norm(p - c)
    for _ in range(6):
        p = p - d * float(BAG_S.d(p.astype(F)[None])[0])
    return p, d


def ribs():
    """The ribcage opened like a pair of hands to let it out."""
    k = []
    for i in range(5):
        for x in (1, -1):
            y = 0.68 + i * 0.050
            k.append(tube([(x * 0.03, y, -0.115), (x * 0.115, y + 0.02, -0.165), (x * (0.200 + 0.015 * i), y + 0.13, -0.18 - 0.012 * i), (x * (0.215 + 0.028 * i), y + 0.26 + 0.01 * i, -0.13 - 0.02 * i)], [0.013, 0.012, 0.010, 0.003], n=10, k=0.003))
    return Union(k)


def crown():
    """Fungus where the lobes join and down the back of them."""
    k = []
    for x, y, z, o, r in ((0.02, 0.34, -0.22, (0.2, 0.3, -1), 0.120), (-0.05, 0.10, -0.30, (-0.2, 0.1, -1), 0.130), (0.04, -0.14, -0.28, (0.3, 0, -1), 0.110), (-0.40, 0.30, -0.12, (-1, 0.3, -0.3), 0.100), (0.36, 0.05, -0.16, (1, 0.1, -0.5), 0.095), (-0.36, -0.10, 0.10, (-1, 0, 0.4), 0.080)):
        p, d = onto_bag(C + [x, y, z])
        k.append((shelf(p - d * 0.012, (0.1 * x, 1, 0.1), o, r, 0.013), 0.015))
    k += [clumps([(onto_bag(C + q)[0], r) for q, r in (((0.0, 0.30, -0.24), 0.075), ((-0.03, 0.05, -0.30), 0.070), ((0.02, -0.14, -0.28), 0.060), ((-0.38, 0.28, -0.12), 0.050), ((0.35, 0.05, -0.16), 0.050))])]
    return Union(k, 0.02)


def tends(i):
    q = tendril(i)
    return tube(q, [0.020, 0.015, 0.011, 0.002], n=14, k=0.004).disp(lambda P: np.cos(P[:, 1] * 130 + i) * 0.0025, 0.003)


def shirt():
    """A hospital-green work shirt, hanging open and down."""
    loose = Union([TRUNK, (Cone((0, 0.84, 0.0), (0, 0.36, 0.02), 0.142, 0.128, (1.1, 0.88)), 0.04)] + [(Cone(J["upperarm_" + s], J["upperarm_" + s] * 0.45 + J["lowerarm_" + s] * 0.55, 0.062, 0.066), 0.04) for s in "lr"], 0.04)

    def keep(P):
        n = fbm(P, 11, 3, off=4) - 0.5
        rag = fbm(P, 20, 3, s=(1, 0.12, 1), off=8) - 0.5
        return np.maximum.reduce([0.36 + rag * 0.32 - P[:, 1], 0.045 + 0.05 * smooth(0.8, 0.4, P[:, 1]) - np.abs(P[:, 0]) - (P[:, 2] < 0.02) + n * 0.04, P[:, 1] - 0.905, 0.115 + n * 0.08 - np.abs(P[:, 0]) - (P[:, 2] > -0.03) - (P[:, 1] < 0.60), np.abs(P[:, 0]) - 0.215 + n * 0.06, smooth(0.62, 0.68, fbm(P, 12, 3, off=21)) * 0.03 - 0.006]).astype(F)
    return garment(loose.disp(lambda P: ridge(P, 10, 2, s=(1.3, 0.4, 1.3), off=2) ** 3 * 0.015 + 0.006, 0.02), keep, 0.010)


def parts():
    B.back, B.up = np.array([0, 0, -1.0]), np.array([0, 1.0, 0])
    bones = ["bag"] + list(BAG)
    hd = B.skull(euler(48))
    skin = M.flesh("85826f", bruise="544a58", limb=lambda P: np.maximum(smooth(0.05, -0.35, P[:, 1]), smooth(0.55, 0.38, P[:, 1]) * (np.abs(P[:, 0]) > 0.17)) * 0.9, bloom=near([(0, 0.82, -0.12), (0, 0.72, -0.12)], 0.14, 0.05), wet=0.25, dust=0.0)
    sh, sh_in = shirt()
    r = np.random.default_rng(12)
    pts = []
    for i in range(13):
        a, e = r.uniform(0, 6.28), r.uniform(-0.5, 0.5)
        p, d = onto_bag(LUNG[1 if i % 2 else -1][0] + np.array([math.sin(a) * math.cos(e), math.sin(e), math.cos(a) * math.cos(e)]) * 0.4)
        pts.append((p, r.uniform(0.016, 0.040), d))
    out = B.parts(TRUNK, skin, M.cloth("35383d", var=0.6, fade="6f6e68", dust=0.0), hem=(-0.26, -0.10), loose=1.1, waist=0.46)
    return out + [
        Part("bag", BAG_S, membrane("2b9480", "5e4a45", glow=0.34, seams=seams), bones, 0.010, 5200, soft=0.14, uv=0.75, detail=lambda P: smooth(0.86, 0.97, ridge(P, 13, 3, off=8)) * 0.006),
        Part("spores", sac_balls(pts), M.sac(), bones, 0.006, 1300, soft=0.10, uv=0.6),
        Part("crown", crown(), M.growth(glow=0.5), ["bag", "bag_t"], 0.006, 3200, soft=0.05, uv=0.8),
        Part("ribs", ribs(), M.bone("a2936f", "3c2c20"), ["spine_02", "spine_03", "bag"], 0.004, 1300, soft=0.05, hide=False),
        Part("gut", tube([(0.0, 0.84, 0.05), (0.02, 0.70, 0.075), (-0.01, 0.58, 0.07)], [0.05, 0.05, 0.02], n=8).disp(lambda P: ridge(P, 26, 2) ** 3 * 0.01, 0.01), raw(), ["spine_02", "spine_03"], 0.005, 300),
        Part("head", hd, M.flesh("8b8875", bruise="544a58", wet=0.35, dust=0.0), ["neck_01", "Head"], 0.0035, 2000, detail=skin_detail, uv=1.5, soft=0.03),
        Part("eyes", Union([Ball(B.at(x * 0.030, 0.033, 0.086), 0.0110) for x in (1, -1)]), M.glowing("8ff5dc", 1, 0.8), "Head", 0.003, 120, hide=False),
        Part("shirt", sh, M.cloth("53645b", var=0.5, fade="8d9284", dust=0.0), ["pelvis"] + SPINE + ["clavicle_l", "clavicle_r", "upperarm_l", "upperarm_r"], 0.005, 3000, soft=0.04, hide=False, drop=sh_in),
    ] + [Part("tend%d" % i, tends(i), M.growth(base="4a3a36", rim="8fe0cc", glow=0.45), ["tend%d%d" % (i, j) for j in range(3)], 0.005, 260, soft=0.02, uv=0.7) for i in range(TEND)]


# --- movement ------------------------------------------------------------------------------------

G = Mover(B)
SPR = {"tend%d%d" % (i, j): (26 - 5 * j, 3.4, 0.8) for i in range(TEND) for j in range(3)}


def puff(p, k):
    for i, (b, d) in enumerate(BAG.items()):
        p.move(b, norm(d) * 0.07 * k)


def limp(p, t, swing=0.0, amp=1.0, k=1.0):
    """Everything below the ribs only hangs. `swing` trails it behind, in degrees."""
    for s, o in (("l", 0.0), ("r", 1.3)):
        a = math.sin(t + o) * amp
        p.turn("thigh_" + s, x=swing * 0.8 + 5 * a, z=(2 if s == "l" else -2) * a)
        p.turn("calf_" + s, x=swing * 0.7 + 7 * abs(a) + 6)
        p.turn("foot_" + s, x=6 * a)
        p.turn("upperarm_" + s, x=swing * 0.7 + 6 * math.sin(t + o + 0.7) * amp, z=(1 if s == "l" else -1) * (4 + 3 * a))
        p.turn("lowerarm_" + s, x=swing * 0.3 - 6 * k + 5 * math.sin(t + o + 1.4) * amp)


def idle(t, p):
    L = 5.0
    w = 2 * math.pi * t / L
    p.move("pelvis", (0.03 * math.sin(w), 0.055 * math.sin(2 * w), 0.02 * math.cos(w)))
    p.turn("pelvis", z=4 * math.sin(w), x=2 * math.sin(2 * w), y=8 * math.sin(w + 1))
    br = math.sin(2 * w + 1.2)
    puff(p, 0.45 * br)
    limp(p, w, 0, 1.0)
    look = keys({0: 0, 1.6: 0, 1.9: 1, 3.4: 1, 4.0: 0}, L)(t)
    p.turn("Head", x=-26 * look + 6 * math.sin(w), y=18 * math.sin(w) * look, z=8 * math.sin(w))
    p.turn("bag", z=-5 * math.sin(w))


T_RUN = 1.0


def run(t, p):
    """Leans into it like a jellyfish: the bladder clenches, the rest streams after."""
    w = 2 * math.pi * t / T_RUN
    sq = keys({0: 0, 0.22: -1, 0.7: 0.5}, 1.0)(t / T_RUN)
    p.move("pelvis", (0.015 * math.sin(w), 0.05 * math.sin(w + 0.8), 0))
    p.turn("pelvis", x=26 + 4 * math.sin(w), z=3 * math.sin(w))
    p.turn("bag", x=-10 + 6 * math.sin(w))
    puff(p, 0.9 * sq)
    limp(p, w, 22 + 6 * math.sin(w + 2), 0.8)
    p.turn("Head", x=-40, z=5 * math.sin(w))


def brace(t, p):
    w = 2 * math.pi * t / 0.8
    puff(p, 1.0 + 0.4 * math.sin(w))
    p.turn("pelvis", x=-6)
    p.turn("Head", x=-34, z=6 * math.sin(w))
    limp(p, w, -4, 0.5)


def attack(t, p):
    """Clenches, and lets go of a lungful downwards."""
    k = keys({0: 0, 0.20: 1.4, 0.32: -1.6, 0.55: -0.8, 0.9: 0})(t)
    d = keys({0: 0, 0.20: -0.05, 0.34: 0.14, 0.6: 0.06, 0.9: 0})(t)
    kick = keys({0: 0, 0.28: 0, 0.36: 1, 0.6: -0.3, 0.9: 0})(t)
    p.move("pelvis", (0, d, 0))
    puff(p, k)
    p.spread(SPINE, x=-16 * max(k, 0) / 1.4 + 26 * kick)
    p.turn("Head", x=-20 * max(k, 0) + 18 * kick)
    limp(p, 0, -24 * kick, 1)
    for s, x in (("l", 1), ("r", -1)):
        p.turn("upperarm_" + s, z=x * 34 * kick, x=-20 * kick)


def hit(t, p):
    k = keys({0: 0, 0.07: 1, 0.2: 0.7, 0.4: 0.1, 0.5: 0})(t)
    late = keys({0: 0, 0.06: 0, 0.18: 1, 0.34: -0.2, 0.5: 0})(t)
    p.move("pelvis", (0.03 * k, -0.05 * k, -0.12 * k))
    p.turn("pelvis", x=-12 * k, z=-10 * k, y=-14 * k)
    p.turn("Head", x=26 * late)
    puff(p, -0.8 * k + 0.9 * late)
    limp(p, 0, -18 * k + 20 * late, 1)


def death(t, p):
    """The bladder goes, and it remembers what it weighs."""
    f = keys({0: 0, 0.10: -0.04, 0.16: 0.0, 0.36: 0.55, 0.50: 1.0, 0.56: 0.95, 0.64: 1.0, 1.5: 1.0})(t)
    pf = keys({0: 0, 0.08: 1.6, 0.13: 1.9, 0.18: -0.6, 0.5: -2.2, 0.9: -3.6, 1.5: -4.2})(t)
    fold = keys({0: 0, 0.42: 0, 0.78: 1.03, 0.9: 0.98, 1.05: 1, 1.5: 1})(t)
    spin = keys({0: 0, 0.12: 0, 0.4: 1, 0.6: 0.8, 1.5: 0.8})(t)
    puff(p, pf)
    # feet to the floor, then the knees, then the rest over them
    top = FLOOR + 0.62
    p.move("pelvis", (0.03 * spin, (top - 0.40) * f - 0.46 * fold, 0.05 * fold))
    p.turn("pelvis", x=8 * f + 66 * fold, y=24 * spin, z=8 * fold)
    p.spread(SPINE, x=10 * f + 6 * fold)
    p.turn("Head", x=-14 * fold, y=30 * fold)
    h = p.at("pelvis")
    if fold > 0:
        low = min(p.at(b)[1] - r for b, r in (("pelvis", 0.11), ("spine_03", 0.12), ("Head", 0.09)))
        p.move("pelvis", (0, (FLOOR - low) * min(1, fold), 0))
        h = p.at("pelvis")
    for s, x in (("l", 1), ("r", -1)):
        hang = h + (J["foot_" + s] - J["pelvis"])
        kneel = np.array([h[0] + x * 0.16, FLOOR + 0.08, h[2] - 0.38 + 0.08 * x])
        k = max(0.0, min(1.0, (f - 0.6) / 0.4))
        e = hang * (1 - k) + kneel * k
        e[1] = max(e[1], FLOOR + 0.07)
        G.feet(p, s, e, pitch=60 * k + 30 * (1 - k), yaw=10, knee=(0.5, 0, 1))
        ch = p.at("spine_03")
        a = ch + [x * 0.30, 0.12 * spin, 0.10]
        lie = np.array([ch[0] + x * 0.36, FLOOR + 0.05, ch[2] + (0.36 if x > 0 else 0.10)])
        G.hands(p, s, a * (1 - fold) + lie * fold, elbow=(1, 0.3, -0.4), curl=12, wrist=(-60 * fold, 0, 0))
    # the empty skin settles over the back
    p.turn("bag", x=-24 * f * (1 - fold) - 20 * fold, z=26 * fold)
    ip = p.i("bag")
    p.off[ip] += np.array([0, -0.16, 0]) * fold
    p.fk()
    for i in range(TEND):
        for j in range(3):
            p.turn("tend%d%d" % (i, j), x=(20 + 6 * i) * fold * (1 if i % 2 else -1), z=14 * fold * (1 if i % 3 else -1))


def clips(sk):
    return [Clip("Drifter_Idle", sk, 5.0, idle, loop=True, springs=SPR), Clip("Drifter_Run", sk, T_RUN, run, loop=True, springs=SPR), Clip("Drifter_Brace", sk, 0.8, brace, loop=True, springs=SPR), Clip("Drifter_Attack", sk, 0.9, attack, springs=SPR),
            Clip("Drifter_HitReact", sk, 0.5, hit, springs=SPR), Clip("Drifter_Death", sk, 1.5, death)]
