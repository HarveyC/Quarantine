"""The Grenadier: throws first and counts the survivors later. A blast collar up to the eyes, a padded
apron, and fragmentation grenades wherever one will hang."""
import math

import numpy as np

import paint as M
import people as H
import security as K
import soldier as S
import squad as Q
from anim import Clip, keys
from build import Part
from people import ELB, FIST, HEAD, HIP, KNE, SHO, WRI
from runner import garment
from sdf import Ball, Box, Cone, F, Half, Plate, Ring, Rod, Union, euler, fbm, frame, mix, noise, norm, smooth, tube


def skeleton():
    return H.skeleton(extra=[("nade", "hand_r", FIST, FIST + [0, 0, 0.08]), ("apron", "pelvis", (0, 0.98, 0.13), (0, 0.62, 0.17)), ("swing", "spine_03", (0.05, 1.20, 0.17), (0.10, 1.04, 0.17))])


def grenade(c, d=(0, 1, 0), s=1.0):
    """Body, cap and lever; returns (iron, brass)."""
    c, d = np.asarray(c, float), norm(d)
    X = frame(d)
    e = X @ np.array([1.0, 0, 0])
    b = Ball(c, (0.0330 * s, 0.0420 * s, 0.0330 * s), X)
    for i in range(-1, 2):
        b = b.cut(Ring(c + d * 0.0175 * i * s, d, 0.0345 * s, 0.0035 * s), 0.001)
    for i in range(6):
        a = i * math.pi / 6
        n = X @ np.array([math.cos(a), 0, math.sin(a)])
        b = b.cut(Box(c, (0.004 * s, 0.075 * s, 0.09 * s), 0.001, frame(d, np.cross(n, d))).cut(Ball(c, (0.0305 * s, 0.0395 * s, 0.0305 * s), X)), 0.001)
    cap = Union([Rod(c + d * 0.036 * s, c + d * 0.058 * s, 0.0135 * s, 0.002), Rod(c + d * 0.056 * s, c + d * 0.064 * s, 0.0170 * s, 0.002), tube([c + d * 0.061 * s + e * 0.012 * s, c + d * 0.050 * s + e * 0.034 * s, c - d * 0.010 * s + e * 0.040 * s], 0.0060 * s, n=8, flat=(1.4, 0.5)), Ring(c + d * 0.050 * s - e * 0.026 * s, X @ np.array([0, 0, 1.0]), 0.0125 * s, 0.0022 * s)])
    return b, cap


BELT = [((0.128, 1.115, 0.120), 60), ((0.075, 1.180, 0.158), 35), ((0.012, 1.245, 0.172), 25), ((-0.052, 1.312, 0.166), 15), ((-0.110, 1.385, 0.128), 5)]
HIPS = [((0.168, 0.950, 0.060), 0), ((-0.168, 0.950, 0.060), 0), ((-0.192, 0.950, -0.030), 0)]


def load():
    a, b = zip(*[grenade(c, (0.75, 1, 0)) for c, _ in BELT])
    a2, b2 = zip(*[grenade(c, (0, 1, 0)) for c, _ in HIPS])
    return Union(list(a)), Union(list(b)), Union(list(a2)), Union(list(b2))


def bandolier():
    return H.strap([(0.165, 1.040, 0.075), (0.125, 1.100, 0.108), (0.012, 1.232, 0.138), (-0.110, 1.375, 0.098), (-0.150, 1.480, 0.010), (-0.110, 1.420, -0.135), (0.020, 1.230, -0.150), (0.150, 1.060, -0.090)], 0.021, 0.36, 36)


def collar():
    """Blast collar: a padded bucket the head sits in."""
    k = [Cone((0, 1.430, -0.025), (0, 1.660, -0.030), 0.160, 0.192, (1.04, 1.04))]

    def f(P):
        return ((np.abs(np.sin(P[:, 1] * math.pi / 0.066)) ** 0.5 - 0.7) * 0.014).astype(F) + S.drape(P, 10, (1, 1, 1), 0.010, 3)

    def keep(P):
        return np.maximum(P[:, 1] - 1.655 + 0.30 * np.maximum(P[:, 2], 0) + 0.010, 1.430 - P[:, 1]).astype(F)
    return garment(Union(k).disp(f, 0.020), keep, 0.026)


def apron():
    """Kevlar to the knees in three stiff panels."""
    k = []
    for i, (y, w) in enumerate(((0.890, 0.128), (0.765, 0.122), (0.640, 0.112))):
        k.append(Plate([(-w, -0.072), (w, -0.072), (w + 0.006, 0.072), (-w - 0.006, 0.072)], 0.020, (0, y, 0.152 + 0.014 * i), euler(-5), e=0.006, rc=0.010, bend_x=0.24))
    return Union(k).disp(lambda P: S.drape(P, 11, (1, 1, 1), 0.008, 2), 0.008)


def bag():
    c = np.array([0.0, 1.300, -0.215])
    k = [Box(c, (0.300, 0.300, 0.130), 0.030), (Box(c + [0, 0.100, -0.012], (0.312, 0.110, 0.136), 0.024), 0.004)]
    for x in (-0.080, 0.080):
        k += [Box(c + [x, -0.010, -0.074], (0.024, 0.250, 0.008), 0.003)]
    return Union(k).disp(lambda P: S.drape(P, 8, (1, 1, 1), 0.016, 6), 0.014)


def tubes():
    """Launch tubes strapped to the bag's sides, painted caps out."""
    k = []
    for s in (1, -1):
        for i in range(2):
            c = np.array([s * 0.178, 1.300, -0.180 - 0.062 * i])
            k += [Rod(c - [0, 0.165, 0], c + [0, 0.165, 0], 0.028, 0.004), Rod(c + [0, 0.155, 0], c + [0, 0.185, 0], 0.031, 0.004)]
    return Union(k)


def tube_paint(c):
    M.painted("3a4034", wear=0.9, dust=0.4)(c)
    on = smooth(1.448, 1.452, c.P[:, 1]) + smooth(0.010, 0.008, np.abs(c.P[:, 1] - 1.24))
    c.col = mix(c.col, M.rgb("8a7a34"), np.clip(on, 0, 1) * smooth(0.35, 0.45, fbm(c.P, 40, 3)))


def iron(c):
    M.painted("3b4230", wear=0.8, steel="7a7566", rough=0.55, dust=0.25)(c)


def parts():
    k = K.kit(0.62)
    Q.drop(k, "collar", "respirator", "shield", "shield_rim", "lames")
    ap = M.cloth("262c36", var=0.45, fade="6a7078", dust=0.7)
    co, co_in = collar()
    a, b, a2, b2 = load()
    g, gb = grenade(FIST + [0, 0, 0.035], (0, 0, 1), 1.40)
    rub, met, glass = H.gasmask(0.020, -1, x=0.040, r=0.036)
    brass = M.metal("8a7448", rough=0.4, edge="d8c088", dust=0.2)
    Q.put(k,
          Part("collar", co, ap, ["spine_03"], 0.0058, 1900, detail=S.weave, hide=False, drop=co_in),
          Part("belly", S.carrier_soft(), ap, ["spine_01", "spine_02", "spine_03"], 0.0055, 1500, detail=S.weave, soft=0.04),
          Part("apron", apron(), ap, "apron", 0.0052, 1500, detail=S.weave, hide=False),
          Part("mask", rub, M.rubber("202225", rough=0.6, dust=0.3), "Head", 0.0032, 1300, uv=1.4),
          Part("mask_metal", met, M.metal("55574f", rough=0.45, dust=0.25), "Head", 0.0026, 1200, hide=False),
          Part("lens", glass, M.metal("4a1512", rough=0.06, edge="8a3024", m=0.6, dust=0.0), "Head", 0.0024, 220, uv=1.2),
          Part("bandolier", bandolier(), M.leather("2a2620", dust=0.4), ["spine_01", "spine_02", "spine_03"], 0.0038, 900, soft=0.04, hide=False),
          Part("nades", a, iron, ["spine_02", "spine_03"], 0.0026, 2700, soft=0.03, hide=False),
          Part("caps", b, brass, ["spine_02", "spine_03"], 0.0022, 1500, soft=0.03, hide=False),
          Part("hip_nades", a2, iron, "pelvis", 0.0028, 1300, hide=False),
          Part("hip_caps", b2, brass, "pelvis", 0.0024, 800, hide=False),
          Part("bag", bag(), M.cloth("3c3c30", var=0.5, fade="7c7a62", dust=0.7), "spine_03", 0.0056, 1200, detail=S.weave, hide=False),
          Part("tubes", tubes(), tube_paint, "spine_03", 0.0036, 1100, hide=False),
          Part("nade", g, iron, "nade", 0.0022, 700, hide=False, ao=False),
          Part("nade_cap", gb, brass, "nade", 0.0019, 420, hide=False, ao=False))
    return list(k.values())


# --- movement -------------------------------------------------------------------------------------------

SPR = {"apron": (90, 7, 0.5)}
UP = ((0.10, 0.96, 0.25), (0.45, -0.25, 0.86))
L0, R0 = np.array([0.215, -0.270, 0.260]), np.array([-0.190, -0.170, 0.330])


def body(p, drop=0.070):
    p.move("pelvis", (0, -drop, 0))
    p.turn("pelvis", y=10, x=2)
    p.spread(H.SP, x=12, y=-4)
    p.turn("Head", x=-8, y=-4)


def swing(p):
    a = 0.0
    for s in "lr":
        d = p.G[p.i("pelvis")].T @ (p.at("calf_" + s) - p.at("thigh_" + s))
        a = max(a, math.degrees(math.atan2(d[2], -d[1])))
    p.turn("apron", x=-a * 0.8)


FL, FR = (0.150, -0.050), (-0.155, 0.070)


def idle(t, p):
    """Tosses one up, catches it, weighs it."""
    L = 3.2
    w = 2 * math.pi * t / L
    b = math.sin(2 * w)
    dip = keys({0: 0, 0.70: 0, 0.90: 1, 1.04: -0.7, 1.20: -0.2, 1.46: 0, 1.56: 0.9, 1.90: 0}, L)(t)
    body(p, 0.070 + 0.006 * b + 0.012 * dip)
    p.move("pelvis", (-0.018 * math.sin(w), 0, 0))
    fly = 0.0
    if 1.02 < t < 1.50:
        u = (t - 1.02) / 0.48
        fly = 4 * 0.20 * u * (1 - u)
    p.turn("Head", x=8 * abs(dip) - 40 * fly, y=-14 * keys({0: 0, 0.5: 0, 0.8: 1, 1.7: 1, 2.1: 0}, L)(t))
    H.feet(p, FL, FR, 26, -10)
    H.free(p, "l", L0 + [0, 0.006 * b, 0], (-0.9, 0.1, 0.4), (-0.1, 0.1, -1), 50, pole=(1, -0.6, -0.3))
    H.hold(p, R0 + [0, -0.055 * dip, 0], UP[0], UP[1], pole=(-1, -0.8, -0.2))
    if fly > 0:
        for f in ("index", "middle", "ring", "pinky"):
            p.turn(f + "_01_r", z=-34 * min(1, fly * 12))
        i = p.i("nade")
        G = p.G[p.sk.parent[i]]
        p.move("nade", G.T @ np.array([0, fly, 0]))
        p.turn("nade", x=360 * (t - 1.02) / 0.48)
    swing(p)


T_RUN = 0.5667


def run(t, p):
    w, b = H.gait(t, p, T_RUN, lean=9, crouch=0.085, twist=13, high=0.85, bob=0.034, wide=0.105, head=-12, roll=7)
    sw = math.sin(w)
    H.hold(p, (-0.255, -0.120 + 0.02 * b, 0.250 + 0.06 * sw), (0.05, 0.96, 0.25), UP[1], pole=(-1, -0.7, -0.4))
    H.free(p, "l", (0.265, -0.250 - 0.07 * sw, 0.090 - 0.22 * sw), (0, -0.2 - 0.4 * sw, 0.8), (-1, -0.2, 0), 58, pole=(0.9, -0.5, -0.8))
    swing(p)


def brace(t, p):
    """Pin out, arm cocked, the other hand measuring the distance."""
    b = math.sin(2 * math.pi * t / 0.9)
    body(p, 0.095)
    p.spread(H.SP, y=-24, x=-6)
    p.turn("Head", y=26)
    H.feet(p, (0.160, 0.190), (-0.170, -0.190), 10, -46, pr=12)
    H.hold(p, (-0.330, 0.210 + 0.006 * b, -0.080), (0.0, 0.85, -0.5), (0.1, 0.5, 0.85), pole=(-1, -0.1, -0.4))
    H.free(p, "l", (0.230, 0.110 + 0.008 * b, 0.430), (-0.05, 0.25, 1), (0, -1, 0.2), 14, pole=(1, -0.6, 0))
    swing(p)


def throw(t, p):
    """A clean overarm. Lets go at 0.50 s and unhooks the next."""
    wd = keys({0: 0, 0.20: 0.6, 0.35: 1, 0.50: 0, 1.2: 0})(t)
    rl = keys({0: 0, 0.38: 0, 0.52: 1, 0.72: 0.8, 1.05: 0, 1.2: 0})(t)
    body(p)
    p.move("pelvis", (0, -0.04 * wd - 0.06 * rl, -0.13 * wd + 0.20 * rl))
    p.turn("pelvis", y=-40 * wd + 14 * rl)
    p.spread(H.SP, x=-20 * wd + 26 * rl, y=-34 * wd + 34 * rl, z=-8 * wd)
    p.turn("Head", y=60 * wd - 24 * rl, x=6 * wd - 10 * rl)
    st = keys({0: 0, 0.18: 0, 0.44: 1, 0.80: 1, 1.05: 0, 1.2: 0})(t)
    up = keys({0: 0, 0.18: 0, 0.32: 1, 0.44: 0, 0.80: 0, 0.92: 0.5, 1.05: 0, 1.2: 0})(t)
    H.feet(p, (FL[0], FL[1] + 0.32 * st, 0.13 * up), (FR[0], FR[1] - 0.10 * st, 0.03 * rl), 26 - 16 * st, -10 - 26 * st, pr=30 * rl)
    q = keys({0: R0, 0.18: [-0.320, 0.060, 0.060], 0.35: [-0.330, 0.330, -0.260], 0.43: [-0.270, 0.480, 0.020], 0.50: [-0.150, 0.390, 0.400], 0.62: [0.060, -0.080, 0.450], 0.84: [-0.060, -0.330, 0.200], 0.94: [-0.070, -0.340, 0.190], 1.2: R0})(t)
    pt = keys({0: UP[0], 0.18: [-0.1, 0.95, -0.3], 0.35: [0.0, 0.45, -0.90], 0.43: [0.0, 0.95, -0.3], 0.50: [0, 0.55, 0.83], 0.62: [0.3, -0.7, 0.65], 0.84: [0.3, 0.9, 0.3], 0.94: [0.3, 0.9, 0.3], 1.2: UP[0]})(t)
    kn = keys({0: UP[1], 0.18: [0.3, 0.3, 0.9], 0.35: [0.1, 0.9, 0.45], 0.43: [0.1, 0.3, 0.95], 0.50: [0.1, -0.8, 0.55], 0.62: [0.2, -0.7, -0.7], 0.84: [0.8, -0.3, 0.5], 0.94: [0.8, -0.3, 0.5], 1.2: UP[1]})(t)
    H.hold(p, q, pt, kn, pole=(-1, -0.4, -0.5))
    if 0.50 < t < 0.92:
        op = keys({0.50: 0, 0.55: 1, 0.78: 1, 0.92: 0})(t)
        for f in ("index", "middle", "ring", "pinky"):
            p.turn(f + "_01_r", z=-46 * op)
            p.turn(f + "_02_r", z=-50 * op)
        H.stow(p, "nade", p.at("spine_02"))
    l = keys({0: L0, 0.35: [0.180, 0.200, 0.420], 0.52: [0.300, -0.240, 0.060], 0.80: [0.300, -0.220, 0.080], 1.2: L0})(t)
    H.free(p, "l", l, np.array([-0.9, 0.1, 0.4]) * (1 - wd) + np.array([0, 0.25, 1]) * wd, np.array([-0.1, 0.1, -1]) * (1 - wd) + np.array([0, -1, 0.1]) * wd, 50 - 34 * wd, pole=(1, -0.5, -0.3))
    swing(p)


def hit(t, p):
    k = keys({0: 0, 0.06: 1, 0.17: 0.7, 0.38: 0.15, 0.55: 0})(t)
    late = keys({0: 0, 0.04: 0, 0.14: 1, 0.29: 0.3, 0.55: 0})(t)
    body(p)
    H.jolt(p, k * 0.9, late * 0.9)
    H.feet(p, (FL[0], FL[1] - 0.12 * late, 0.04 * math.sin(math.pi * late)), FR, 26, -10)
    H.free(p, "l", L0 + [0.06 * k, 0.16 * k, -0.02 * k], (-0.9, 0.3, 0.4), (-0.1, 0.1, -1), 40, pole=(1, -0.4, -0.3))
    H.hold(p, R0 + [-0.10 * k, 0.05 * k, -0.08 * k], UP[0], UP[1], pole=(-1, -0.8, -0.2))
    swing(p)


def death(t, p):
    H.fall_back(t, p, UP, side=1)
    p.turn("apron", x=-26 * H.A.smooth01((t - 0.1) / 0.5) + 20 * H.A.smooth01((t - 0.6) / 0.4))


def clips(sk):
    return [Clip("Grenadier_Idle", sk, 3.2, idle, loop=True, springs=SPR), Clip("Grenadier_Run", sk, T_RUN, run, loop=True, springs=SPR), Clip("Grenadier_Brace", sk, 0.9, brace, loop=True, springs=SPR), Clip("Grenadier_Throw", sk, 1.2, throw, springs=SPR),
            Clip("Grenadier_HitReact", sk, 0.55, hit, springs=SPR), Clip("Grenadier_Death", sk, 1.8, death)]
