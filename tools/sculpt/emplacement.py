"""The Emplacement: sandbags, a gun and orders nobody cancelled. The gunner and the gun are one model;
it never leaves its tile."""
import math

import numpy as np

import guns
import paint as M
import people as H
import security as K
import soldier as S
import squad as Q
from anim import Clip, keys
from build import Part
from people import ELB, FIST, HEAD, HIP, KNE, SHO, WRI
from sdf import Ball, Box, Cone, F, Half, Plate, Ring, Rod, Union, euler, fbm, frame, mix, noise, norm, ridge, smooth, tube

PIV = np.array([0, 1.030, 0.300])        # what the gun turns on
GRIP = np.array([0.075, 0.020, -0.225])       # the spade grips, from there


def skeleton():
    return H.skeleton(extra=[("bags", None, (0, 0, 0.3), (0, 0.4, 0.3)), ("gunhead", None, PIV, PIV + [0, 0, 0.3]), ("muzzle", "gunhead", PIV + [0, 0.045, 0.640], PIV + [0, 0.045, 0.74]), ("belt", "gunhead", PIV + [0.075, 0.03, 0.06], PIV + [0.13, -0.18, 0.06])])


def sack(c, yaw, r, w=0.250):
    Rr = euler(r.uniform(-4, 4), yaw, r.uniform(-5, 5))
    c = np.asarray(c, float)
    b = Box(c, (w, 0.112, 0.150), 0.050, Rr)
    k = [b]
    for s in (1, -1):
        k.append((Box(c + Rr @ np.array([s * (w / 2 + 0.008), 0.0, 0]), (0.030, 0.070, 0.120), 0.010, Rr), 0.012))
    return Union(k)


def bags():
    """Three courses in a half ring, the top one broken for the barrel."""
    r = np.random.default_rng(12)
    k = []
    for row in range(4):
        off = 0 if row % 2 else 14
        for i in range(-3, 4):
            a = i * 28.5 + off
            if abs(a) > 100 or (row == 3 and abs(a) < 30):
                continue
            t = math.radians(a)
            R0 = 0.600 - 0.012 * row
            k.append(sack((R0 * math.sin(t), 0.058 + 0.100 * row + r.uniform(-0.006, 0.006), 0.02 + R0 * 0.92 * math.cos(t)), a, r))
    return Union(k).disp(lambda P: S.drape(P, 9, (1, 1, 1), 0.020, 2) + (fbm(P, 24, 2) - 0.5) * 0.008, 0.018)


def bag_paint(c):
    P = c.P
    M.cloth("6e6248", var=0.6, fade="a89a74", dust=0.8, top=0.6)(c)
    c.col = mix(c.col, M.rgb("3a3224"), smooth(0.24, 0.0, P[:, 1] + (fbm(P, 9, 3) - 0.5) * 0.22) * 0.75)
    n = noise(P, 3.2, off=5)
    c.col = mix(c.col, c.col * F([0.72, 0.80, 0.74]), smooth(0.55, 0.60, n))


def tripod():
    a = PIV - [0, 0.080, 0]
    k = [Rod(a, a + [0, 0.060, 0], 0.030, 0.004), Rod(a - [0, 0.18, 0], a, 0.022, 0.003)]
    for x, z in ((0.0, 0.22), (0.34, -0.10), (-0.34, -0.10)):
        f = np.array([x, 0.030, PIV[2] + z * 0.85])
        k += [Rod(a - [0, 0.03, 0], f, 0.0155, 0.003), Rod(f - [0, 0.028, 0], f, 0.034, 0.004)]
        k += [Rod(a - [0, 0.17, 0], a * 0.52 + f * 0.48, 0.009, 0.002)]
    k += [Box(PIV + [0, -0.010, 0.0], (0.074, 0.075, 0.110), 0.006)]
    return Union(k)


def gun():
    """A heavy gun: long shroud, open sight, spade grips."""
    p = PIV
    k = [Box(p + [0, 0.045, -0.010], (0.086, 0.110, 0.330), 0.008, ch=0.010), Box(p + [0, 0.108, -0.030], (0.076, 0.026, 0.250), 0.006, ch=0.007)]
    sh = Rod(p + [0, 0.045, 0.150], p + [0, 0.045, 0.520], 0.041, 0.005)
    for i in range(6):
        for a in range(6):
            t = a * math.pi / 3 + (i % 2) * math.pi / 6
            sh = sh.cut(Ball(p + [math.sin(t) * 0.041, 0.045 + math.cos(t) * 0.041, 0.195 + i * 0.054], (0.0145, 0.0145, 0.018)))
    k += [sh, Rod(p + [0, 0.045, 0.40], p + [0, 0.045, 0.605], 0.0185, 0.002), Rod(p + [0, 0.045, 0.590], p + [0, 0.045, 0.640], 0.030, 0.003, 0.034).cut(Rod(p + [0, 0.045, 0.60], p + [0, 0.045, 0.70], 0.016, 0.001))]
    k += [Ring(p + [0, 0.165, 0.140], (0, 0, 1), 0.030, 0.0035), Rod(p + [0, 0.11, 0.140], p + [0, 0.138, 0.140], 0.004, 0.001), Rod(p + [0, 0.138, 0.140], p + [0, 0.192, 0.140], 0.0022, 0.0005), Box(p + [0, 0.140, -0.120], (0.030, 0.040, 0.008), 0.002)]
    k += [Rod(p + [0.043, 0.050, 0.02], p + [0.080, 0.050, 0.02], 0.009, 0.002), Box(p + [0, 0.045, -0.190], (0.070, 0.090, 0.030), 0.006)]
    for s in (1, -1):
        g = p + GRIP * [s, 1, 1]
        k += [tube([p + [s * 0.030, 0.085, -0.190], g + [0, 0.070, 0], g + [0, 0.060, 0]], 0.009, n=6), tube([p + [s * 0.030, 0.000, -0.190], g + [0, -0.070, 0], g + [0, -0.060, 0]], 0.009, n=6)]
    return Union(k)


def grips():
    return Union([Rod(PIV + GRIP * [s, 1, 1] - [0, 0.066, 0], PIV + GRIP * [s, 1, 1] + [0, 0.066, 0], 0.0165, 0.004) for s in (1, -1)])


def plate():
    """Gun shield, two leaves with a gap for the sight."""
    k = []
    for s in (1, -1):
        k.append(Plate([(-0.012, -0.155), (0.155, -0.120), (0.215, 0.020), (0.200, 0.200), (0.040, 0.265), (0.040, 0.110), (-0.012, 0.100)], 0.011, PIV + [s * 0.050, 0.045, 0.165], euler(-6, s * 14) @ np.diag([s, 1, s]), e=0.002, rc=0.006, ch=0.003))
    for s in (1, -1):
        for y in (-0.05, 0.13):
            a = PIV + [s * 0.180, 0.045 + y, 0.140]
            k.append(Rod(a, a + [0, 0, 0.022], 0.009, 0.002))
        k.append(Rod(PIV + [s * 0.03, 0.03, 0.12], PIV + [s * 0.10, 0.03, 0.150], 0.010, 0.002))
    return Union(k)


def ammo():
    c = PIV + [0.150, -0.190, 0.060]
    b = Box(c, (0.100, 0.170, 0.190), 0.008, ch=0.010)
    return Union([b, Box(c + [0, 0.080, 0], (0.108, 0.016, 0.198), 0.004), Rod(c + [0, 0.105, -0.05], c + [0, 0.105, 0.05], 0.007, 0.002)] + [Rod(c + [0, 0.085, z], c + [0, 0.105, z], 0.006, 0.002) for z in (-0.05, 0.05)])


def rounds():
    k = []
    pts = [PIV + [0.150, -0.105, 0.06], PIV + [0.150, -0.030, 0.06], PIV + [0.118, 0.030, 0.06], PIV + [0.070, 0.052, 0.06], PIV + [0.040, 0.055, 0.06]]
    from sdf import curve
    for q in curve(pts, 13):
        q = np.asarray(q)
        k += [Rod(q - [0, 0, 0.045], q + [0, 0, 0.030], 0.0078, 0.001), Cone(q + [0, 0, 0.030], q + [0, 0, 0.055], 0.0058, 0.0016)]
    r = np.random.default_rng(3)
    for i in range(26):         # spent brass
        a = np.array([-0.05 - r.uniform(0, 0.30), 0.010, 0.22 + r.uniform(-0.30, 0.16)])
        d = norm((r.uniform(-1, 1), 0, r.uniform(-1, 1)))
        k.append(Rod(a - d * 0.028, a + d * 0.028, 0.0076, 0.001))
    return Union(k)


def cover():
    """A neck cloth and an old poncho roll; he has been here a while."""
    k = [Cone(HEAD + [0, -0.060, -0.055], (0, 1.480, -0.070), 0.128, 0.150, (1.05, 0.95)).shell(-0.010, 0).cut(Half((0, 0, -0.030), (0, 0, -1)))]
    return Union(k).disp(lambda P: S.drape(P, 9, (1.4, 0.5, 1.4), 0.020, 3), 0.014).cut(Half((0, 1.490, 0), (0, 1, 0)).disp(lambda P: H.ragged(P, 0.06), 0.03))


def parts():
    k = K.kit(0.58)
    Q.drop(k, "shield", "shield_rim", "collar")
    rim, glass = Q.goggles(0.036, 0.038, 0.004, 0.104)
    dirty = lambda st=None: K.armour(st, wear=0.9, dust=0.9)
    for n, st in (("cuirass", lambda P: K.band(0.065, 0.0135)(P) + K.band(0.037, 0.004)(P)), ("cap", None), ("forearm", None), ("thigh", None), ("shin", None)):
        k[n].mat = dirty(st)
    steel = M.metal("35373a", rough=0.42, dust=0.35)
    Q.put(k,
          Part("goggle_rim", rim, M.rubber("202225", dust=0.4), "Head", 0.0026, 900, uv=1.3),
          Part("goggles", glass, M.metal("3a2a14", rough=0.08, edge="8a6a34", m=0.6, dust=0.1), "Head", 0.0025, 260, uv=1.2),
          Part("cover", cover(), M.cloth("4d4a3a", var=0.5, fade="8a856c", dust=0.8), "Head", 0.0048, 800, detail=S.weave, hide=False),
          Part("bags", bags(), bag_paint, "bags", 0.0080, 4600, detail=lambda P: (fbm(P, 160, 2) - 0.5) * 0.002, hide=False, uv=0.8),
          Part("tripod", tripod(), M.painted("454a42", wear=1.0, dust=0.6), "bags", 0.0040, 1500, hide=False),
          Part("gun", gun(), steel, "gunhead", 0.0030, 2800, hide=False),
          Part("grips", grips(), M.rubber("1a1a1a", dust=0.2), "gunhead", 0.003, 300, hide=False),
          Part("gun_plate", plate(), dirty(lambda P: smooth(0.012, 0.010, np.abs(np.abs(P[:, 0]) - 0.155))), "gunhead", 0.0036, 1300, hide=False),
          Part("ammo", ammo(), M.painted("3d4234", wear=1.0, dust=0.4), "gunhead", 0.0036, 500, hide=False),
          Part("rounds", rounds(), M.metal("8a6b34", rough=0.35, edge="d8b878", dust=0.15), ["gunhead", "bags"], 0.0028, 1700, soft=0.001, hide=False))
    return list(k.values())


# --- movement -------------------------------------------------------------------------------------------

def man(p, yaw=0.0, pitch=0.0, kick=0.0, drop=0.150, lean=26, head=-14, grips=True):
    """Behind the gun and turning with it: feet stay put, hips and shoulders follow the grips."""
    t = math.radians(yaw)
    p.turn("gunhead", x=pitch, y=yaw)
    G = p.G[p.i("gunhead")]
    p.move("gunhead", G @ np.array([0, 0, -kick]))
    p.move("pelvis", (-0.42 * math.sin(t) * 0.8, -drop, -0.320 + 0.10 * (1 - math.cos(t)) - kick * 0.4))
    p.turn("pelvis", y=yaw * 0.7, x=6)
    p.spread(H.SP, x=lean, y=yaw * 0.3)
    p.turn("Head", x=head)
    H.feet(p, (0.190, -0.200), (-0.190, -0.480), 16, -34, pr=12)
    if grips:
        G, a = p.G[p.i("gunhead")], p.at("gunhead")
        for s, sx in (("l", 1), ("r", -1)):
            H.hold(p, a + G @ (GRIP * [sx, 1, 1]), G @ np.array([0, 1.0, 0]), G @ norm((0, 0, 1.0)), pole=(-1, -0.9, -0.3), chest=False, s=s)


def idle(t, p):
    """Sweeps the lane, stops on something, sweeps back."""
    L = 6.0
    y = keys({0: 0, 1.2: 20, 2.0: 21, 2.2: 17, 2.9: 18, 4.2: -20, 5.0: -21}, L)(t)
    b = math.sin(2 * math.pi * t / 2.0)
    man(p, y, 1.0 * b, drop=0.140 + 0.004 * b)
    p.turn("Head", y=keys({0: 6, 1.2: 4, 2.0: -8, 2.9: -10, 4.2: -4, 5.0: 10}, L)(t))


def brace(t, p):
    man(p, 0.8 * math.sin(2 * math.pi * t / 1.2), 0.5, drop=0.190, lean=30, head=-18)


def attack(t, p):
    """A long burst; the whole nest shakes. First round at 0.06 s."""
    on = keys({0: 0, 0.05: 1, 0.75: 1, 0.85: 0, 1.1: 0})(t)
    k = on * (0.5 + 0.5 * math.cos(2 * math.pi * (t - 0.06) / 0.10))
    man(p, 5 * math.sin(2 * math.pi * t / 0.9) * on, -1.6 * k, kick=0.022 * k, drop=0.185, lean=30 - 2 * k, head=-18 + 2 * k)
    p.move("belt", (0, 0.004 * k, 0))


def hit(t, p):
    k = keys({0: 0, 0.06: 1, 0.17: 0.7, 0.38: 0.15, 0.55: 0})(t)
    late = keys({0: 0, 0.04: 0, 0.14: 1, 0.29: 0.3, 0.55: 0})(t)
    man(p, 9 * k, -7 * k, drop=0.140 + 0.05 * k, grips=False)
    H.jolt(p, k * 0.6, late * 0.7)
    G, a = p.G[p.i("gunhead")], p.at("gunhead")
    H.hold(p, a + G @ (GRIP * [-1, 1, 1]), G @ np.array([0, 1.0, 0]), G @ np.array([0, 0, 1.0]), pole=(-1, -0.9, -0.3), chest=False)
    l0 = a + G @ GRIP
    H.free(p, "l", l0 * (1 - k) + (p.at("spine_03") + [0.10, 0.02, 0.24]) * k, (-0.4 * k, 0.9, 0.3), (-0.2, 0, 1), 60 - 20 * k, pole=(1, -0.8, -0.2), chest=False)


def death(t, p):
    """Slumps over it, and the barrel swings up at nothing. Lands at 0.70 s."""
    k = keys({0: 0, 0.08: 1, 0.26: 0.4, 0.45: 0})(t)
    f = keys({0: 0, 0.18: 0, 0.70: 1.04, 0.82: 0.97, 0.94: 1, 1.8: 1})(t)
    p.turn("gunhead", x=-26 * f, y=-16 * f)
    p.move("pelvis", (0.02 * f, -0.140 - 0.235 * f, -0.320 - 0.10 * k + 0.05 * f))
    p.turn("pelvis", x=6 - 8 * k + 30 * f, y=10 * f)
    p.spread(H.SP, x=26 - 30 * k + 36 * f, y=14 * f, z=-10 * f)
    p.turn("neck_01", x=14 * f)
    p.turn("Head", x=-14 + 34 * f, y=30 * f, z=-14 * f)
    H.A.leg(p, "l", (0.190, 0.086, -0.200), yaw=16, knee=(0.5, 0, 1))
    H.A.leg(p, "r", (-0.190, 0.086 + 0.03 * f, -0.480 - 0.10 * f), yaw=-34, pitch=12 + 50 * f, toe=-12 - 30 * f, knee=(-0.5, -0.2, 1))
    G, a = p.G[p.i("gunhead")], p.at("gunhead")
    c = p.at("spine_03")
    for s, sx, e in (("l", 1, (0.330, 0.640, 0.420)), ("r", -1, (-0.300, 0.560, 0.330))):
        q = (a + G @ (GRIP * [sx, 1, 1])) * (1 - f) + np.array(e) * f + np.array([0, 0.10 * k, 0])
        H.free(p, s, q, norm(np.array([0, 0.9, 0.4]) * (1 - f) + np.array([sx * 0.3, -0.9, 0.35]) * f), norm(np.array([0, 0, 1.0]) * (1 - f) + np.array([0, -0.3, -1.0]) * f), 60 - 34 * f, pole=(sx, -0.5 + 0.6 * f, -0.3), chest=False)


def clips(sk):
    return [Clip("Emplacement_Idle", sk, 6.0, idle, loop=True), Clip("Emplacement_Run", sk, 1.2, brace, loop=True), Clip("Emplacement_Brace", sk, 1.2, brace, loop=True), Clip("Emplacement_Attack", sk, 1.1, attack),
            Clip("Emplacement_HitReact", sk, 0.55, hit), Clip("Emplacement_Death", sk, 1.8, death)]
