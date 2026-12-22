"""Everyone on Harrow who is neither one of the squad nor infected: the looters, Colony Security, the
company's contractors. They share the soldiers' skeleton, so the armed ones play the soldiers' clips;
the rest bring their own, posed with the helpers in the second half of this file."""
import math

import numpy as np

import civilian as C
import paint as M
import soldier as S
import soldier_anims as A
import trooper as T
from anim import keys
from build import Part
from runner import garment
from sdf import Ball, Box, Cone, F, Plate, Ring, Rod, Union, euler, fbm, frame, noise, norm, ridge, smooth, tube

HEAD, SHO, ELB, WRI, HIP, KNE, ANK = S.HEAD, S.SHO, S.ELB, S.WRI, S.HIP, S.KNE, S.ANK
R = np.array([-1.0, 1, 1])
FIST = WRI * R + [-0.085, -0.035, 0.0]        # middle of the closed right hand; things held run along Z
FIST_L = FIST * R
BASE = ("trousers", "jacket", "sleeve", "glove", "boot", "boot_hard")
TAILS = 6


def base(mats=None, tris=0.8, keep=BASE, slim=False):
    """Clothes, gloves and boots, in this character's own cloth."""
    k = {n: p for n, p in T.kit().items() if n in keep}
    for n, m in (mats or {}).items():
        k[n].mat = m
    if slim:        # no cargo pockets, to go under a coat
        k["trousers"].node = k["trousers"].node.cut(Union([Box(HIP * [s, 1, 1] + [s * 0.150, -0.20, -0.012], (0.090, 0.24, 0.24), 0.02) for s in (1, -1)]), 0.02).disp(lambda P: (-0.036 * smooth(0.05, -0.04, P[:, 2]) * smooth(0.52, 0.70, P[:, 1])).astype(F), 0.036)
    for p in k.values():
        p.tris = int(p.tris * tris)
    return k


def skeleton(tails=False, extra=()):
    """The shared skeleton with empty hands; `tails` adds the bones of a long coat."""
    sk = C.skeleton()
    if tails:
        for i in range(TAILS):
            a, e = tail(i)
            sk.add("tail%d" % i, "pelvis" if i in (2, 3) else ("thigh_l" if a[0] > 0 else "thigh_r"), a, frame(e - a), tail=e)
    for e in extra:
        sk.add(*e[:3], frame(e[3] - np.asarray(e[2])), tail=e[3])
    return sk


def tail(i):
    """Coat tails, round from the left front to the right front; 2 and 3 are the back."""
    a = math.radians([38, 95, 158, 202, 265, 322][i])
    return np.array([0.13 * math.sin(a), 0.99, 0.10 * math.cos(a) - 0.03]), np.array([0.22 * math.sin(a), 0.48, 0.20 * math.cos(a) - 0.04])


TAIL_BONES = ["tail%d" % i for i in range(TAILS)]
TAIL_SPR = {"tail2": (60, 5, 0.8), "tail3": (60, 5, 0.8)}


# --- things to wear --------------------------------------------------------------------------------

def ragged(P, amt=0.12, f=16, off=3.0):
    """Frayed edges: longer up and down than across."""
    return (fbm(P, f, 3, s=(1, 0.14, 1), off=off) - 0.5) * amt


def coat(length=0.46, open_=0.05, wide=0.235, collar=True, tear=0.7, off=0.0, sleeves=False, rag=1.0):
    """A long coat, open down the front. Returns the shape and the test for its lining."""
    k = [Ball((0, 1.33, -0.012), (0.176, 0.205, 0.124)), (Cone((0, 1.16, -0.012), (0, 1.02, -0.02), 0.150, 0.160, (1.08, 0.82)), 0.05), (Cone((0, 1.02, -0.02), (0, length - 0.06, -0.035), 0.156, wide, (1.05, 0.92)), 0.05)]
    k += [(Cone((-0.16, 1.470, -0.045), (0.16, 1.470, -0.045), 0.080, 0.080, (1, 0.95)), 0.05)]
    k += [(Ball((0, 0.925, -0.052), (0.212, 0.150, 0.158)), 0.05)]        # room for the seat
    if collar:
        k += [(Cone((0, 1.50, -0.03), (0, 1.635, -0.045), 0.098, 0.128, (1.05, 1.0)), 0.03)]
    if sleeves:
        for s in (1, -1):
            k += [(Cone(SHO * [s, 1, 1] - [s * 0.04, 0, 0], ELB * [s, 1, 1] - [s * 0.02, 0, 0], 0.090, 0.082), 0.04)]

    def folds(P):
        low = smooth(1.05, 0.7, P[:, 1])
        a = np.arctan2(P[:, 0], P[:, 2] + 0.03)
        return S.drape(P, 8, (1, 0.45, 1), 0.016, 4 + off) + (np.cos(a * 9 + noise(P, 3, off=off) * 4) * 0.014 * low).astype(F) + S.creases(P, (0, 1.05, 0), 0.10, 1.6, 0.006, off=6)

    def keep(P):
        hem = length + rag * ragged(P, 0.14, off=off + 3) - P[:, 1]
        gap = np.where(P[:, 2] > 0.0, open_ + 0.06 * smooth(1.0, 0.5, P[:, 1]) + rag * ragged(P, 0.03, off=off) - np.abs(P[:, 0]), -1.0)
        neck = 0.082 + 0.30 * np.clip(P[:, 1] - 1.53, 0, 1) - np.hypot(P[:, 0], P[:, 2] + 0.034) + np.where(P[:, 1] < 1.44, -1, 0)
        neck = np.maximum(neck, P[:, 1] - (1.640 - 0.35 * np.maximum(P[:, 2], 0) + ragged(P, 0.02, off=off)))
        arm = np.maximum(np.abs(P[:, 0]) - (0.36 if sleeves else 0.222), -1) if sleeves else 0.088 - np.linalg.norm((np.abs(P * [1, 0, 0]) + P * [0, 1, 1] - F(SHO + [0.03, -0.01, 0])).astype(F), axis=1)
        return np.maximum.reduce([hem, gap, neck, arm, smooth(tear, tear + 0.05, fbm(P, 11, 3, off=17 + off)) * 0.03 - 0.006]).astype(F)
    return garment(Union(k, 0.04).disp(folds, 0.030), keep, 0.012)


def hood(open_=0.0, off=0.0, cowl=0.215):
    """A cloth hood with its shoulders."""
    k = [Ball(HEAD + [0, 0.022, -0.022], (0.122, 0.138, 0.146)), (Ball(HEAD + [0, 0.07, -0.090], (0.075, 0.070, 0.085)), 0.05), (Cone(HEAD + [0, -0.06, -0.02], (0, 1.53, -0.03), 0.100, 0.100), 0.05), (Cone((0, 1.56, -0.03), (0, 1.43, -0.03), 0.095, cowl, (1.0, 0.80)), 0.04)]

    def folds(P):
        return S.drape(P, 10, (0.8, 1.3, 0.8), 0.016, off) + S.creases(P, (0, 1.57, 0), 0.10, 2.2, 0.006, off=7 + off)

    def keep(P):
        q = P - F(HEAD)
        face = np.where(q[:, 2] > 0.03, 0.105 + open_ - np.hypot(q[:, 0] * 1.30, (q[:, 1] + 0.010) * 0.90), -1.0)
        hem = 1.450 - 0.10 * smooth(0.02, 0.16, P[:, 2]) * smooth(0.12, 0.0, np.abs(P[:, 0])) + ragged(P, 0.08, off=off + 1) - P[:, 1]
        return np.maximum.reduce([face, hem, smooth(0.70, 0.76, fbm(P, 12, 3, off=11 + off)) * 0.02 - 0.006]).astype(F)
    return garment(Union(k, 0.03).disp(folds, 0.026), keep, 0.009)


def wound(a, b, ra, rb, pitch=0.034, off=0.0, flat=(1, 1)):
    """Cloth strips wound round a limb."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    X = frame(b - a)

    def f(P):
        q = (P - F(a)) @ F(X)
        u = (q[:, 1] / pitch + np.arctan2(q[:, 0], q[:, 2]) / (2 * math.pi) + noise(P, 5, off=off) * 0.9) % 1.0
        return ((u - 0.5) * 0.011 * smooth(1.0, 0.88, u) + (fbm(P, 30, 2, off=off) - 0.5) * 0.004).astype(F)
    return Cone(a, b, ra, rb, flat).disp(f, 0.010)


def strips(a, b):
    """The same wrapping, as a fine relief for the normal map."""
    return lambda P: S.weave(P)


def skull_cap():
    """A plain covered head to build masks on."""
    return Union([Ball(HEAD + [0, 0.014, -0.004], (0.096, 0.122, 0.118)), (Cone(HEAD + [0, -0.07, -0.01], (0, 1.50, -0.035), 0.068, 0.070), 0.03)], 0.03)


def gasmask(snout=0.05, can=1, x=0.037, r=0.031):
    """An old rubber respirator: cheeks, a snout, one canister off to the side (can: 1 left, -1 right, 0 none).
    Returns the rubber, the metal, and the lenses."""
    k = [Ball(HEAD + [0, -0.022, 0.018], (0.088, 0.108, 0.104)), (Cone(HEAD + [0, -0.058, 0.085], HEAD + [0, -0.070, 0.098 + snout], 0.046, 0.032), 0.02), (Box(HEAD + [0, -0.108, 0.048], (0.085, 0.040, 0.095), 0.016), 0.03)]
    rub = Union(k, 0.02)
    met, glass = [], []
    for s in (1, -1):
        a, d = HEAD + [s * x, 0.008, 0.098], norm((s * 0.32, 0.03, 1))
        rub = rub.cut(Rod(a - d * 0.01, a + d * 0.05, r - 0.004, 0.001), 0.002)
        rub = Union([rub, (Ring(a + d * 0.006, d, r, 0.0085), 0.006)])
        met.append(Ring(a + d * 0.012, d, r - 0.001, 0.0042, 1.6))
        glass.append(Rod(a - d * 0.004, a + d * 0.008, r - 0.003, 0.003))
    tip = HEAD + [0, -0.070, 0.098 + snout]
    met += [Rod(tip - [0, 0, 0.004], tip + [0, 0, 0.022], 0.027, 0.004), Ring(tip + [0, 0, 0.022], (0, 0, 1), 0.018, 0.003)]
    if can:
        a, d = HEAD + [can * 0.050, -0.074, 0.088], norm((can * 0.86, -0.30, 0.42))
        met += [Rod(a, a + d * 0.026, 0.022, 0.003), Rod(a + d * 0.022, a + d * 0.075, 0.040, 0.005)] + [Ring(a + d * (0.034 + 0.013 * i), d, 0.040, 0.0028) for i in range(3)]
    for y, z in ((0.050, -0.02), (-0.030, -0.04)):       # head straps
        met.append(Ring(HEAD + [0, y, z + 0.01], norm((0, 1, 0.12)), 0.100, 0.0032, 3.0, (1.0, 1.20)))
    return rub, Union(met), Union(glass)


def strap(pts, w=0.016, t=0.45, n=20):
    return tube(pts, w, n=n, flat=(1.6, t), z=(0, 0.2, 1))


def bedroll(c, w=0.36, r=0.062, ax=(1, 0, 0)):
    c, ax = np.asarray(c, float), norm(ax)
    a, b = c - ax * w / 2, c + ax * w / 2
    k = [Rod(a, b, r, 0.014).disp(lambda P: S.drape(P, 14, (0.4, 1, 1), 0.012, 2), 0.010)]
    for t in (-0.28, 0.28):
        k.append((Ring(c + ax * w * t, ax, r + 0.002, 0.006, 2.4), 0.002))
    return Union(k)


# --- how they move ----------------------------------------------------------------------------------

SP = A.SP


def free(p, s, at, fingers_to, palm, curl=24, pole=None, chest=True):
    """An open hand. `at` is from the chest (or from the origin); fingers_to and palm are directions."""
    sx = 1 if s == "l" else -1
    q = np.asarray(at, float) + (p.at("spine_03") if chest else 0)
    f = norm(fingers_to)
    y = -norm(np.asarray(palm, float) - f * np.dot(palm, f))
    A.arm(p, s, q, np.stack([f * sx, y, np.cross(f * sx, y)], 1), pole if pole is not None else (sx * 1.0, -0.8, -0.6))
    A.fingers(p, s, curl, thumb=10)


def hold(p, at, point, knuckles, pole=(-1.0, -0.5, -0.5), chest=True, s="r"):
    """A fist round something that points along `point`, knuckles towards `knuckles`."""
    q = np.asarray(at, float) + (p.at("spine_03") if chest else 0)
    turn = A.grip(point, knuckles)
    if s == "l":
        turn = turn @ np.diag([-1.0, -1.0, 1.0])
        pole = np.asarray(pole) * R
    A.arm(p, s, q, turn, pole)
    A.fingers(p, s, 66)


def second(p, bone, along, point, knuckles=(-0.75, -0.60, 0.05), pole=(-1, -0.7, -0.3)):
    """The left fist closed on something the right hand carries: `along` metres up from `bone`."""
    d = norm(point)
    off = (A.grip(d, knuckles) @ np.diag([-1.0, -1.0, 1.0])) @ (FIST_L - WRI)
    hold(p, p.at(bone) + d * along - off, d, knuckles, pole=pole, chest=False, s="l")


def feet(p, l=(0.13, 0.03), r=(-0.14, -0.14), yl=6, yr=-26, pl=0, pr=0):
    A.leg(p, "l", (l[0], 0.086 + (l[2] if len(l) > 2 else 0), l[1]), yaw=yl, pitch=pl, toe=-max(0, pl))
    A.leg(p, "r", (r[0], 0.086 + (r[2] if len(r) > 2 else 0), r[1]), yaw=yr, pitch=pr, toe=-max(0, pr))


def gait(t, p, T=0.5667, lean=10, crouch=0.075, twist=17, reach=1.0, high=1.0, bob=0.030, wide=0.090, head=-15, roll=5):
    """Running legs and body; the hands are the caller's. Returns the phase and the bounce."""
    u = t / T
    w = 2 * math.pi * u
    b = math.cos(2 * w + 0.9)
    sw = math.sin(w)
    p.move("pelvis", (0.018 * sw, -crouch - bob * b, 0.02))
    p.turn("pelvis", x=lean, y=10 * sw, z=roll * sw)
    p.spread(SP, x=lean + 2.5 * b, y=-twist * sw, z=-roll * 1.2 * sw)
    p.turn("Head", x=head - 2 * b, y=8 * sw)
    hip = p.at("pelvis")
    for s, off in (("l", 0.0), ("r", 0.5)):
        sx = 1 if s == "l" else -1
        q = (u + off) % 1.0
        z = keys({0.0: 0.36, 0.16: 0.02, 0.32: -0.42, 0.44: -0.56, 0.66: -0.10, 0.86: 0.42}, 1.0)(q) * reach
        y = keys({0.0: 0.100, 0.10: 0.086, 0.22: 0.100, 0.32: 0.180, 0.48: 0.420, 0.64: 0.380, 0.84: 0.185}, 1.0)(q)
        pt = keys({0.0: -14, 0.09: 0, 0.20: 10, 0.33: 48, 0.46: 72, 0.66: 34, 0.86: -12}, 1.0)(q)
        A.leg(p, s, (sx * wide, 0.086 + (y - 0.086) * high, hip[2] + 0.02 + z), pitch=pt * high, toe=-0.4 * max(0, pt * high - 10), knee=(sx * 0.14, 0.15, 1))
    return w, b


def stow(p, bone, at):
    """Hides something held (inside the body or a bag) once it has been thrown; at: where, in the world."""
    i = p.i(bone)
    p.move(bone, p.G[p.sk.parent[i]].T @ (np.asarray(at, float) - p.at(bone)))


def tails(p, k=0.75):
    """The back of the coat gives way to whichever leg goes back."""
    for i, s in ((2, "l"), (3, "r")):
        a, b = p.at("thigh_" + s), p.at("calf_" + s)
        d = p.G[p.i("pelvis")].T @ (b - a)
        p.turn("tail%d" % i, x=max(-10.0, math.degrees(math.atan2(-d[2], -d[1]))) * k)


def flinch(t, p, idle, back=1.0):
    """Taken in the chest: the idle, broken for half a second. Returns the jolt and what trails it."""
    k = keys({0: 0, 0.06: 1, 0.16: 0.7, 0.36: 0.15, 0.55: 0})(t)
    late = keys({0: 0, 0.04: 0, 0.13: 1, 0.28: 0.3, 0.55: 0})(t)
    idle(0.0, p)
    return k * back, late * back


def jolt(p, k, late):
    """The body of a flinch; call it before placing hands and feet."""
    p.move("pelvis", (-0.02 * k, -0.07 * k, -0.11 * k))
    p.turn("pelvis", x=-8 * k, y=-10 * k)
    p.spread(SP, x=-18 * k + 20 * late, y=-22 * k, z=7 * k)
    p.turn("Head", x=18 * late - 16 * k, y=14 * late, z=-8 * late)


def fall_front(t, p, side=1, l_hand=(0.34, 0.42), r_hand=(-0.40, 0.12), tool=None, lift=0.0):
    """The knees go, then he pitches onto his face. Lands at 0.80 s. tool: (point, knuckles) keeps the
    right fist closed on what it holds."""
    k = keys({0: 0, 0.08: 1, 0.24: 0.5, 0.42: 0})(t)
    sink = keys({0: 0, 0.10: 0.05, 0.42: 1, 1.8: 1})(t)
    over = keys({0: 0, 0.34: 0, 0.80: 1.04, 0.90: 0.97, 1.0: 1, 1.8: 1})(t)
    sl = A.smooth01((t - 0.30) / 0.5)
    y = 0.965 - 0.035 - 0.45 * sink - (0.345 - lift) * over + 0.015 * keys({0: 0, 0.8: 0, 0.88: 1, 0.98: 0})(t)
    p.off[p.i("pelvis")] = np.array([0.03 * side * over, y - 0.965, -0.10 * k + 0.10 * sink + 0.12 * over])
    p.fk()
    p.turn("pelvis", x=-8 * k + 10 * sink * (1 - over) + 86 * over, y=8 * side * over)
    p.spread(SP, x=26 * k + 22 * sink * (1 - over) - 7 * over, y=12 * side * over, z=5 * side * over)
    p.turn("neck_01", x=14 * sink * (1 - over) - 6 * over)
    p.turn("Head", x=18 * k + 16 * sink * (1 - over) - 14 * over, y=52 * side * over)
    h = p.at("pelvis")
    for s, sx in (("l", 1), ("r", -1)):
        st = np.array([sx * 0.13, 0.086, 0.03 if s == "l" else -0.14])
        kn = np.array([sx * 0.15, 0.10, h[2] - 0.40])
        dn = np.array([sx * (0.17 + (0.05 if sx == side else 0)), 0.075, h[2] - (0.80 if sx != side else 0.70)])
        q = st * (1 - sink) + kn * sink
        q = q * (1 - over) + dn * over
        A.leg(p, s, q, pitch=70 * sink + 62 * over * (1 if sink >= 1 else 0) * 0.0 + 80 * over * 0.9, toe=-40 * sink * (1 - over), yaw=sx * 14, knee=(sx * (0.35 + 0.4 * over), -0.4 * over, 1 - 0.8 * over))
    c = p.at("spine_03")
    for s, sx, e in (("l", 1, l_hand), ("r", -1, r_hand)):
        a = np.array([sx * 0.26, c[1] - 0.30 + 0.12 * k, c[2] + 0.20])
        b = np.array([c[0] + e[0], 0.055, c[2] + e[1]])
        q = a * (1 - sl) + b * sl
        q[1] = max(q[1], 0.055)
        f = norm(np.array([sx * 0.2 + e[0] * sl, -0.5 * (1 - sl), 0.6 + e[1]]))
        if s == "r" and tool is not None:
            pt = norm(np.asarray(tool[0], float) * (1 - sl) + np.array([-0.35, 0.0, 0.94]) * sl)
            kn = norm(np.asarray(tool[1], float) * (1 - sl) + np.array([-0.94, 0.0, -0.35]) * sl)
            hold(p, q, pt, kn, pole=(-0.8, 0.5 * sl - 0.4, -0.4), chest=False)
        else:
            free(p, s, q, f, (0, -1, 0.05), 24, pole=(sx * 0.9, 0.5 * sl - 0.4, -0.4), chest=False)


def fall_back(t, p, tool=None, side=1):
    """Rocked back on his heels, sits, and goes flat. Lands at 0.76 s."""
    k = keys({0: 0, 0.08: 1, 0.25: 0.6, 0.45: 0})(t)
    drop = keys({0: 0, 0.12: 0.08, 0.50: 0.75, 0.76: 1.0, 1.8: 1.0})(t)
    back = keys({0: 0, 0.30: 0.08, 0.76: 1.03, 0.86: 0.97, 0.98: 1.0, 1.8: 1.0})(t)
    p.off[p.i("pelvis")] = np.array([0.02 * back, -0.035 - 0.79 * drop + 0.018 * keys({0: 0, 0.76: 0, 0.84: 1, 0.94: 0})(t), -0.08 * k - 0.32 * drop])
    p.fk()
    p.turn("pelvis", x=-8 * k - 84 * back, y=-6 * k - 16 * side * back, z=-7 * side * back)
    p.spread(SP, x=14 * k + 14 * drop * (1 - back) - 5 * back, y=-20 * k, z=-8 * side * back)
    p.turn("neck_01", x=10 * drop * (1 - back) - 6 * back)
    p.turn("Head", x=16 * k + 14 * drop * (1 - back) - 10 * back, y=-38 * side * back)
    h = p.at("pelvis")
    for s, sx in (("l", 1), ("r", -1)):
        st = np.array([sx * 0.135, 0.086, 0.03 if s == "l" else -0.14])
        up = sx == side
        dn = np.array([sx * (0.24 if up else 0.17), 0.090, h[2] + (0.52 if up else 0.78)])
        A.leg(p, s, st * (1 - back) + dn * back, yaw=sx * 20 * back + (6 if s == "l" else -26) * (1 - back), pitch=-30 * back * (0.4 if up else 1), knee=(sx * (0.2 + 0.4 * back), 0.8 * back, 1 - 0.6 * back))
    c = p.at("spine_03")
    sl = A.smooth01((t - 0.12) / 0.62)
    for s, sx in (("l", 1), ("r", -1)):
        a = c + [sx * 0.28, -0.16 + 0.20 * k, 0.24]
        q = a * (1 - sl) + np.array([sx * (0.52 if sx == side else 0.42), 0.055, c[2] + (0.16 if sx == side else -0.36)]) * sl
        q[1] = max(q[1] + 0.16 * math.sin(math.pi * sl), 0.055)
        if s == "r" and tool is not None:
            pt = norm(np.asarray(tool[0], float) * (1 - sl) + np.array([-0.5, 0.0, 0.86]) * sl)
            kn = norm(np.asarray(tool[1], float) * (1 - sl) + np.array([-0.86, 0.05, -0.5]) * sl)
            hold(p, q, pt, kn, pole=(-0.7, 0.3 * sl - 0.6, -0.4), chest=False)
        else:
            free(p, s, q, norm((sx * 0.5, 0.3 * (1 - sl), 0.6 - 0.9 * sl)), (0, 1 - 2 * (1 - sl), 0.2), 34, pole=(sx * 0.7, 0.3 * sl - 0.6, -0.4), chest=False)
