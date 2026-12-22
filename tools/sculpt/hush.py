"""The Hush: where it walks, the radio goes quiet. A tall grey shroud with a veil over where a face
should be, and out of either side of the hood an ear as big as a dish, listening. No light on it
anywhere. It asks for silence the way a librarian would, and then it takes it."""
import math

import numpy as np
from scipy.spatial.transform import Rotation as Ro

import paint as M
from anim import Clip, keys, rot_between
from build import Part
from infected import SPINE, Body, Mover, cloth_detail, garment
from runner import _clip
from sdf import Ball, Cone, F, Node, Union, euler, fbm, frame, noise, norm, ridge, smooth, tube

B = Body({
    "pelvis": (0, 1.06, -0.03), "spine_01": (0, 1.17, -0.04), "spine_02": (0, 1.33, -0.06), "spine_03": (0, 1.50, -0.04), "neck_01": (0, 1.65, 0.02), "Head": (0, 1.75, 0.08),
    "clavicle": (0.03, 1.62, 0.02), "upperarm": (0.165, 1.60, 0.0), "lowerarm": (0.215, 1.29, -0.04), "hand": (0.090, 1.20, 0.23),
    "thigh": (0.085, 1.04, -0.02), "calf": (0.10, 0.58, 0.04), "foot": (0.105, 0.11, -0.06), "ball": (0.115, 0.035, 0.07),
}, right={"hand": (0.080, 1.24, 0.245)}, arm=0.95, leg=0.95, hand=1.25, claw=0.62, toes=1.0, fingers=4)
J = B.J
HR = euler(6)
RIBS = 7


def at(*p):
    return J["Head"] + HR @ np.array(p, float)


def ray(s, i):
    """One rib of an ear: from the side of the skull out to the rim."""
    x = 1 if s == "l" else -1
    a = math.radians(-46 + i * 26)
    L = 0.30 + 0.13 * math.sin(math.radians(30 + i * 22))
    r = at(x * 0.076, 0.045, -0.02)
    d = norm(np.array([x * math.cos(a), math.sin(a), 0.0]))
    m = r + d * L * 0.52 + [0, 0, -0.055]
    return r, m, r + d * L + [0, 0, 0.050]


def skeleton():
    sk = B.skeleton()
    for s in "lr":
        for i in range(RIBS):
            r, m, t = ray(s, i)
            sk.add("ear%d_%s" % (i, s), "Head", r, frame(t - r, (0, 0, 1)), tail=t)
    for i in range(6):
        c, e = hang(i)
        sk.add("robe%d" % i, "pelvis", c, frame(e - c), tail=e)
    sk.add("veil", "Head", at(0, 0.06, 0.12), frame((0, -1, 0.1)), tail=at(0, -0.30, 0.13))
    for s in "lr":
        x = 1 if s == "l" else -1
        sk.add("sleeve_" + s, "lowerarm_" + s, J["lowerarm_" + s] + (J["hand_" + s] - J["lowerarm_" + s]) * 0.6, frame((0, -1, 0)), tail=(J["lowerarm_" + s] + J["hand_" + s]) / 2 + [0, -0.34, 0.03])
    return sk


def hang(i):
    a = math.radians(30 + i * 60)
    return np.array([0.10 * math.sin(a), 1.02, 0.09 * math.cos(a) - 0.02]), np.array([0.30 * math.sin(a), 0.10, 0.28 * math.cos(a) - 0.04])


TRUNK = B.trunk(chest=(0.130, 0.170, 0.100), waist=0.070, hips=0.115, g=0.92, knuckles=0.012)


def shroud():
    k = [TRUNK, (Cone((0, 1.60, -0.01), (0, 1.12, -0.03), 0.148, 0.128, (1.12, 0.92)), 0.05), (Cone((0, 1.14, -0.03), (0, 0.04, -0.04), 0.128, 0.325, (1.0, 0.92)), 0.06), (Cone(J["neck_01"] - [0, 0.06, 0.02], at(0, 0.02, -0.03), 0.105, 0.108), 0.06), (Ball(at(0, 0.058, -0.012), (0.112, 0.128, 0.134), HR), 0.04)]
    for s in "lr":
        el, wr = J["lowerarm_" + s], J["hand_" + s]
        k += [(Cone(J["upperarm_" + s], el, 0.072, 0.080), 0.05), (Cone(el, wr - (wr - el) * 0.06, 0.082, 0.098), 0.03), (Cone(el * 0.35 + wr * 0.65, (el * 0.4 + wr * 0.6) + [0, -0.30, 0.02], 0.082, 0.085, (0.55, 1.35), z=wr - el), 0.05)]
    loose = Union(k, 0.045)

    def folds(P):
        low = smooth(1.20, 0.7, P[:, 1])
        a = np.arctan2(P[:, 0], P[:, 2] + 0.03)
        return ridge(P, 8, 2, s=(1.3, 0.25, 1.3), off=4) ** 2 * 0.020 + np.cos(a * 13 + noise(P, 3, s=(1, 0.3, 1)) * 6) * 0.017 * low + 0.004

    def keep(P):
        rag = fbm(P, 18, 3, s=(1, 0.10, 1), off=3) - 0.5
        hem = 0.045 + rag * 0.16 - P[:, 1]
        q = (P - F(at(0, 0.035, 0.0))) @ F(HR)
        face = np.where(q[:, 2] > 0.03, 0.098 - np.hypot(q[:, 0] * 1.25, q[:, 1] * 0.88), -1.0)
        out = np.full(len(P), -1.0, F)
        for s in "lr":
            el, wr = J["lowerarm_" + s], J["hand_" + s]
            d = norm(wr - el)
            t = (P - F(el)) @ F(d)
            mouth = t - np.linalg.norm(wr - el) * 0.90 + rag * 0.05
            near_ = (P[:, 2] > 0.155) & (P[:, 1] > 0.84) & (P[:, 0] * (1 if s == "l" else -1) > 0) & (P[:, 1] < 1.36)
            out = np.maximum(out, np.where(near_, np.maximum(mouth, 0.92 + rag * 0.14 - P[:, 1]), -1.0))
        ears = np.where(q[:, 1] > -0.03, 0.034 - np.hypot(np.abs(np.abs(q[:, 0]) - 0.105), np.hypot(q[:, 1] - 0.045, q[:, 2] + 0.02) * 0.62), -1.0)
        return np.maximum.reduce([hem, face, out, ears, smooth(0.66, 0.71, fbm(P, 9, 3, off=27)) * 0.03 - 0.006]).astype(F)
    return garment(loose.disp(folds, 0.035), keep, 0.011)


def shroud_paint(c):
    P = c.P
    M.cloth("5b5a5c", var=0.5, fade="8f8d88", dust=0.0)(c)
    n = fbm(P, 7, 4, off=2)
    c.col = M.mix(c.col, M.rgb("232225"), smooth(0.75, 0.0, P[:, 1] + (n - 0.5) * 0.7) * 0.85)
    c.col = M.mix(c.col, M.rgb("3a3032"), smooth(0.58, 0.76, n) * 0.5)
    M.finish(c, 0.45, top=0.35)


def veil():
    """Gauze drawn over the hood's mouth and down onto the chest."""
    sh = Union([Ball(at(0, 0.045, 0.028), (0.086, 0.110, 0.094), HR), (Cone(at(0, -0.02, 0.045), at(0, -0.30, 0.065), 0.076, 0.105, (1.0, 0.72)), 0.04)], 0.03).disp(lambda P: ridge(P, 11, 2, s=(1.6, 0.25, 1.6), off=8) ** 2 * 0.012, 0.015)

    def keep(P):
        rag = fbm(P, 24, 3, s=(1, 0.12, 1), off=5) - 0.5
        q = (P - F(J["Head"])) @ F(HR)
        return np.maximum.reduce([-q[:, 2] + 0.045, -0.26 - q[:, 1] + rag * 0.13, smooth(0.66, 0.72, fbm(P, 16, 3, off=31)) * 0.02 - 0.005]).astype(F)
    return garment(sh, keep, 0.006)


def gauze(c):
    P = c.P
    n = fbm(P, 14, 4)
    c.col = (M.rgb("8e8a80") * (0.65 + 0.5 * n)[:, None]).astype(F)
    q = (P - F(J["Head"])) @ F(HR)
    # what is under it shows through as a stain: two eyes, and a mouth that has been open a long time
    for x in (1, -1):
        d = np.hypot((q[:, 0] - x * 0.034) / 0.020, (q[:, 1] - 0.048 - 0.02 * (n - 0.5)) / 0.016)
        c.col = M.mix(c.col, M.rgb("171416"), smooth(1.3, 0.5, d) * 0.92)
        drip = smooth(0.011, 0.003, np.abs(q[:, 0] - x * 0.035 + (n - 0.5) * 0.02)) * smooth(0.05, 0.02, q[:, 1]) * smooth(-0.20, -0.02, q[:, 1] + 0.05 * x)
        c.col = M.mix(c.col, M.rgb("231d1e"), drip * 0.75)
    d = np.hypot(q[:, 0] / 0.024, (q[:, 1] + 0.048) / 0.040)
    c.col = M.mix(c.col, M.rgb("171416"), smooth(1.25, 0.5, d) * 0.9)
    c.rough[:] = 0.92
    M.finish(c, 0.0)


class Fan(Node):
    """A sheet hung on the ribs: scalloped between them at the rim, dished like they are."""

    def __init__(self, s):
        self.x = 1 if s == "l" else -1
        self.c = F(ray(s, 3)[0])
        self.a = np.array([math.radians(-46 + i * 26) for i in range(RIBS)])
        self.L = np.array([np.linalg.norm((ray(s, i)[2] - ray(s, i)[0])[:2]) for i in range(RIBS)])
        m = float(self.L.max()) + 0.05
        self.bb = (self.c - F([m, m, 0.12]), self.c + F([m, m, 0.12]))

    def polar(self, P):
        q = P - self.c
        r = np.hypot(q[:, 0], q[:, 1]) + 1e-6
        a = np.arctan2(q[:, 1], q[:, 0] * self.x)
        return r, np.where(a < -2.2, a + 2 * math.pi, a), q[:, 2]

    def d(self, P):
        r, a, z = self.polar(P)
        L = np.interp(a, self.a, self.L)
        u = (a - self.a[0]) / math.radians(26)
        sag = 1 - 0.17 * np.abs(np.sin(math.pi * u))
        t = np.clip(r / L, 0, 1.1)
        mid = 0.050 * t - 0.082 * 4 * t * (1 - t) * 0.98 - 0.010 * np.abs(np.sin(math.pi * u)) * t
        side = np.maximum(self.a[0] - a, a - self.a[-1]) * r
        return (np.maximum.reduce([np.abs(z - mid) - 0.0042, r - L * sag, side]) * 0.7).astype(F)


def ear(s):
    """Skin stretched between the ribs, thin enough to be torn."""
    fan = Fan(s)

    def tear(P):
        r, _, _ = fan.polar(P)
        return (smooth(0.64, 0.72, fbm(P, 13, 3, off=5 + fan.x)) * 0.03 * smooth(0.10, 0.2, r) - 0.006).astype(F)
    return _clip(fan, tear)


def ear_ribs(s):
    return Union([tube([r, m, t + (t - m) * 0.06], [0.0110, 0.0085, 0.0042], n=9) for r, m, t in (ray(s, i) for i in range(RIBS))] + [Ball(at((1 if s == "l" else -1) * 0.080, 0.045, -0.02), (0.022, 0.036, 0.034))], 0.006)


def ear_skin(c):
    P = c.P
    n = fbm(P, 12, 4)
    c.col = (M.rgb("7a5f58") * (0.6 + 0.6 * n)[:, None]).astype(F)
    c.col = M.mix(c.col, M.rgb("35201f"), np.clip(smooth(0.86, 0.96, ridge(P, 16, 3, off=6)) * 0.85 + smooth(0.93, 0.98, ridge(P, 8, 2, off=2)), 0, 1))
    c.col = M.mix(c.col, M.rgb("a68f80"), smooth(0.3, 0.8, c.edge) * 0.6)
    c.rough = (0.5 + 0.2 * n).astype(F)
    M.finish(c, 0.0)


def parts():
    ash = M.flesh("8d867c", bruise="4d4048", limb=lambda P: smooth(0.12, 0.26, P[:, 2]) * (P[:, 1] > 0.9) * 0.55, wet=0.1)
    sh, sh_in = shroud()
    ve, ve_in = veil()
    out = [p for p in B.parts(TRUNK, ash, nails=("3a332c", "100e0c")) if p.name not in ("torso",)]
    for p in out:
        if p.name.startswith("leg"):
            p.tris = 1400
    return out + [
        Part("head", Union([Ball(at(0, 0.050, 0.0), (0.076, 0.092, 0.098), HR), (Cone(J["neck_01"], at(0, 0, -0.01), 0.05, 0.05), 0.04), (Ball(at(0, -0.03, 0.055), (0.048, 0.055, 0.04), HR), 0.03)], 0.03), ash, ["neck_01", "Head"], 0.005, 500, uv=0.6, soft=0.03),
        Part("shroud", sh, shroud_paint, SPINE + ["pelvis", "neck_01", "Head", "clavicle_l", "clavicle_r", "upperarm_l", "upperarm_r", "lowerarm_l", "lowerarm_r", "sleeve_l", "sleeve_r"] + ["robe%d" % i for i in range(6)], 0.007, 8200, detail=cloth_detail, soft=0.045, hide=False, drop=sh_in),
        Part("veil", ve, gauze, ["Head", "veil"], 0.0038, 1700, uv=1.7, soft=0.05, hide=False, drop=ve_in, detail=lambda P: np.cos(P[:, 1] * 900) * np.cos(P[:, 0] * 900) * 0.0006),
    ] + [q for s in "lr" for q in (Part("ear_" + s, ear(s), ear_skin, ["ear%d_%s" % (i, s) for i in range(RIBS)], 0.0042, 2600, soft=0.02, uv=1.1, hide=False),
                                   Part("earribs_" + s, ear_ribs(s), M.flesh("6b5a50", bruise="3a2c2e", wet=0.2), ["ear%d_%s" % (i, s) for i in range(RIBS)], 0.0036, 1100, soft=0.006, hide=False))]


# --- movement ------------------------------------------------------------------------------------

G = Mover(B, elbow=(1.0, -0.3, -0.6), foot_yaw=6)
SPR = {"robe%d" % i: (42, 5, 0.85) for i in range(6)}
SPR.update({"veil": (70, 6, 0.8), "sleeve_l": (60, 5, 0.8), "sleeve_r": (60, 5, 0.8)})


def fan(p, l, r=None, shiver=0.0, t=0.0):
    """Ears: 0 spread wide and forward, 1 folded back along the head."""
    for s, k in (("l", l), ("r", l if r is None else r)):
        x = 1 if s == "l" else -1
        for i in range(RIBS):
            q = i - (RIBS - 1) / 2
            p.turn("ear%d_%s" % (i, s), y=x * (62 * k) + x * shiver * math.sin(t * 40 + i), z=-x * q * 11 * k)


def fold(p, d=(0, 0, 0), w=0.0):
    """Hands one over the other below the chest."""
    for s in "lr":
        x = 1 if s == "l" else -1
        G.hands(p, s, G.rest_hand(p, s, 0.8) + np.array(d, float) * [x, 1, 1] + [0, 0.012 * math.sin(w + (s == "l")), 0], curl=12, spread=3)


def shush(p, k):
    """The right forefinger goes up to the veil."""
    r = G.rest_hand(p, "r", 0.8)
    f = p.at("Head") + p.G[p.i("Head")] @ np.array([-0.075, -0.255, 0.185])
    G.hands(p, "r", r * (1 - k) + f * k, elbow=(1.0, -0.4 - 0.3 * k, -0.2), curl=0)
    if k > 0:
        # finger bones: the first stands up, the others close
        for i in range(5):
            up = i == 1
            p.turn("claw%da_r" % i, z=(0 if up else 98) * k)
            p.turn("claw%db_r" % i, z=(-6 if up else 105) * k)


def lift(p, k):
    """Bends the wrist so the raised finger points at the sky."""
    want = p.G[p.i("hand_r")]
    d = norm(want @ norm(J["hand_r"] - J["lowerarm_r"]))
    goal = norm(np.array([0.10, 1.0, -0.12]))
    v = Ro.from_matrix(rot_between(d, goal)).as_rotvec() * k
    p.aim("hand_r", Ro.from_rotvec(v).as_matrix() @ want)


def idle(t, p):
    L = 4.6
    w = 2 * math.pi * t / L
    p.move("pelvis", (0.012 * math.sin(w), 0.008 * math.sin(2 * w), 0))
    p.spread(SPINE, x=4 + 1.5 * math.sin(2 * w))
    turn = keys({0: 0, 0.8: 0, 1.3: 1, 2.7: 1, 3.3: -0.6, 4.0: -0.6, 4.6: 0}, L)(t)
    p.turn("Head", y=26 * turn, z=-10 * turn, x=2)
    cock = keys({0: 0.25, 1.3: 0.25, 1.45: -0.05, 2.6: -0.05, 3.0: 0.25}, L)(t)
    fan(p, 0.25 - 0.1 * math.sin(2 * w), cock, 2.0 if 1.4 < t < 2.6 else 0, t)
    for s in "lr":
        G.feet(p, s)
    fold(p, (0, 0, 0), 2 * w)


T_RUN = 0.7


def run(t, p):
    """Glides. Whatever the feet are doing under there, the hem hides it."""
    u = G.run(t, p, T_RUN, crouch=0.03, lean=13, lift=0.03, reach=0.24, bob=0.008, twist=2, hips=4, foot_pitch=8)
    w = 2 * math.pi * u
    p.turn("Head", x=-8, z=2 * math.sin(w))
    fan(p, 0.72 + 0.06 * math.sin(2 * w))
    fold(p, (0.0, 0.02, 0.0), w)


def brace(t, p):
    w = 2 * math.pi * t / 1.2
    p.spread(SPINE, x=8)
    p.turn("Head", x=4, z=3 * math.sin(w))
    for s in "lr":
        G.feet(p, s)
    fan(p, -0.12 + 0.05 * math.sin(2 * w), None, 1.6, t)
    G.hands(p, "l", G.rest_hand(p, "l", 0.8), curl=12)
    shush(p, 0.97)
    lift(p, 1)


def cast(t, p):
    """Finger to the lips; the ears open all the way; everything stops."""
    k = keys({0: 0, 0.26: 0.98, 0.95: 0.98, 1.3: 0})(t)
    op = keys({0: 0.25, 0.20: 0.75, 0.34: -0.25, 0.9: -0.18, 1.3: 0.25})(t)
    p.move("pelvis", (0, 0.03 * k, 0.05 * k))
    p.spread(SPINE, x=-7 * k + 4)
    p.turn("Head", x=8 * k)
    for s in "lr":
        G.feet(p, s)
    fan(p, op, None, 5 * keys({0: 0, 0.3: 0, 0.36: 1, 0.8: 0.3, 1.0: 0})(t), t)
    G.hands(p, "l", G.rest_hand(p, "l", 0.8) + np.array([0.10, -0.06, 0.02]) * k, curl=12 - 10 * k, spread=3 + 5 * k)
    shush(p, k)
    lift(p, k)


def hit(t, p):
    k, late = G.flinch(t, p)
    fan(p, 0.25 + 0.9 * k)
    fold(p, (0.16 * late, 0.10 * late, 0.06 * late))


def death(t, p):
    """No sound. The shroud simply finds there is less and less in it."""
    d, f, s = G.collapse(t, p, {"pelvis": 0.11, "spine_02": 0.11, "spine_03": 0.12, "Head": 0.11}, twist=-10, head=24)
    G.limp_arms(p, t, d, f, s, out=(0.30, 0.34), fwd=(0.34, 0.20), grope=False)
    fan(p, 0.25 - 0.4 * s + 0.9 * f)
    for i in range(6):       # the hem lies down flat round the legs
        p.turn("robe%d" % i, x=22 * math.cos(math.radians(30 + i * 60)) * f)


def clips(sk):
    return [Clip("Hush_Idle", sk, 4.6, idle, loop=True, springs=SPR), Clip("Hush_Run", sk, T_RUN, run, loop=True, springs=SPR), Clip("Hush_Brace", sk, 1.2, brace, loop=True, springs=SPR), Clip("Hush_Cast", sk, 1.3, cast, springs=SPR),
            Clip("Hush_HitReact", sk, 0.5, hit, springs=SPR), Clip("Hush_Death", sk, 1.7, death, springs=SPR)]
