"""The Shieldman: Colony Security's last wall, held at arm's length. Double plate, a shock baton, and a
door of scarred steel with a slot to look through."""
import math

import numpy as np

import paint as M
import people as H
import security as K
import soldier as S
import squad as Q
from anim import Clip, keys
from build import Part
from people import ELB, FIST, FIST_L, HEAD, HIP, KNE, SHO, WRI
from sdf import Ball, Box, Cone, F, Half, Plate, Ring, Rod, Union, euler, fbm, frame, mix, noise, norm, smooth, tube

# the shield as it hangs on the fist: its x, y and z (width, height, face) in the T-pose's axes
SR = np.array([[0, 0, 1.0], [1, 0, 0], [0, 1, 0]])
SC = FIST_L + SR @ np.array([-0.120, -0.075, 0.105])


def skeleton():
    return H.skeleton()


def at(x, y, z=0.0):
    z = z - x * x / (2 * 0.62)
    return SC + SR @ np.array([x, y, z])


FACE = [(0.0, -0.560), (0.235, -0.560), (0.290, -0.480), (0.290, 0.430), (0.215, 0.530), (0.0, 0.530)]


def shield():
    """One curved door: pressed ribs, a rolled rim, bullet dents, a slot."""
    s = Plate(FACE, 0.014, SC, SR, e=0.003, rc=0.004, bend_x=0.62, sym=True)
    k = [s]
    inner = [(x * 0.90, y * 0.945) for x, y in FACE]
    rim = Plate(FACE, 0.032, SC, SR, e=0.006, rc=0.005, bend_x=0.62, sym=True).cut(Plate(inner, 0.2, SC, SR, bend_x=0.62, sym=True), 0.003)
    k.append((rim, 0.004))
    for x in (-0.150, 0.150):
        k.append((Plate([(-0.020, -0.440), (0.020, -0.440), (0.020, 0.200), (-0.020, 0.200)], 0.026, at(x, 0), SR @ euler(0, math.degrees(x / 0.62)), e=0.006, ch=0.008), 0.004))
    k.append((Plate([(-0.180, -0.050), (0.180, -0.050), (0.180, 0.050), (-0.180, 0.050)], 0.036, at(0, 0.330), SR, e=0.005, ch=0.010, bend_x=0.62), 0.004))
    for x in (-0.262, 0.262):
        for y in (-0.44, -0.22, 0.0, 0.22, 0.42):
            a = at(x, y)
            k.append(Rod(a, a + SR @ np.array([0, 0, 0.022]), 0.0095, 0.002))
    m = Union(k, 0.001).cut(Plate([(-0.150, -0.022), (0.150, -0.022), (0.150, 0.022), (-0.150, 0.022)], 0.022, at(0, 0.330, 0.020), SR, bend_x=0.62), 0.002)
    r = np.random.default_rng(4)
    for i in range(9):
        a = at(r.uniform(-0.2, 0.2), r.uniform(-0.42, 0.2), 0.012)
        m = m.cut(Ball(a, r.uniform(0.008, 0.014)), 0.004)
    return m


def slot():
    return Plate([(-0.150, -0.022), (0.150, -0.022), (0.150, 0.022), (-0.150, 0.022)], 0.008, at(0, 0.330, 0.006), SR, bend_x=0.62)


def shield_paint(c):
    q = (c.P - F(SC)) @ F(SR)
    r = np.random.default_rng(4)
    K.armour(lambda P: smooth(0.012, 0.008, np.abs(q[:, 1] + 0.02 + q[:, 0] * 0.55) - 0.055), wear=0.9, dust=0.35)(c)
    for i in range(9):      # bare splashes round the dents
        x, y, w = r.uniform(-0.2, 0.2), r.uniform(-0.42, 0.2), r.uniform(0.008, 0.014)
        d = np.hypot(q[:, 0] - x, q[:, 1] - y) + (fbm(c.P, 60, 2) - 0.5) * 0.018
        on = smooth(w * 2.6, w * 1.5, d)
        c.col = mix(c.col, M.rgb("33322f"), on * 0.9)
        c.metal = np.maximum(c.metal, on * 0.6)
    c.col = mix(c.col, M.rgb("1c1a18"), smooth(-0.30, -0.56, q[:, 1] + (fbm(c.P, 12, 3) - 0.5) * 0.3) * 0.65)


def back():
    """Straps and the bar it is held by."""
    k = [Rod(FIST_L - [0, 0, 0.075], FIST_L + [0, 0, 0.075], 0.0145, 0.003)]
    for z in (0.075, -0.075):
        k.append(tube([FIST_L + [0, 0, z], FIST_L + [0.04, 0, z * 1.1], FIST_L + [0.070, 0, z * 1.1]], 0.010, n=6))
    k.append(Plate([(-0.09, -0.13), (0.05, -0.13), (0.05, 0.13), (-0.09, 0.13)], 0.016, FIST_L + SR @ np.array([0, 0, 0.068]), SR @ euler(0, 10), e=0.004))
    return Union(k)


def baton():
    a = FIST
    k = [Rod(a + [0, 0, -0.075], a + [0, 0, 0.085], 0.0185, 0.004), Rod(a + [0, 0, 0.080], a + [0, 0, 0.100], 0.028, 0.004), Rod(a + [0, 0, 0.09], a + [0, 0, 0.43], 0.0145, 0.003)]
    k += [Ring(a + [0, 0, -0.03 + 0.022 * i], (0, 0, 1), 0.0185, 0.0028) for i in range(5)]
    return Union(k)


def prongs():
    a = FIST
    return Union([Ring(a + [0, 0, 0.27 + 0.032 * i], (0, 0, 1), 0.0165, 0.0045) for i in range(5)] + [Rod(a + [s * 0.008, 0, 0.425], a + [s * 0.011, 0, 0.462], 0.0036, 0.001) for s in (1, -1)])


def gorget():
    """A high steel collar and a second pair of shoulders."""
    k = [Cone((0, 1.475, -0.030), (0, 1.600, -0.032), 0.128, 0.142, (1.10, 1.02)).shell(-0.012, 0).cut(Half((0, 1.590, 0), norm((0, -1, 0.35)))).cut(Half((0, 1.492, 0), (0, 1, 0)))]
    for s in (1, -1):
        k.append(Plate([(-0.080, -0.105), (0.060, -0.100), (0.080, 0.0), (0.060, 0.100), (-0.080, 0.105)], 0.016, SHO * [s, 1, 1] + [s * 0.002, 0.100, 0], euler(0, 0, s * -27) @ euler(-90) @ np.diag([s, 1, s]), e=0.004, bend_y=0.13, ch=0.006))
    return Union(k)


def parts():
    k = K.kit(0.60)
    black = M.rubber("1d1f22", rough=0.6, dust=0.3)
    grime = lambda st=None: K.armour(st, wear=0.95, dust=0.4)
    k["thigh"].mat = k["shin"].mat = grime()
    Q.put(k,
          Part("gorget", gorget(), grime(lambda P: smooth(0.010, 0.008, np.abs(np.abs(P[:, 0]) - SHO[0] - 0.02))), ["spine_03", "clavicle_l", "clavicle_r"], 0.0040, 1500, soft=0.01, hide=False),
          Part("shield", shield(), shield_paint, "hand_l", 0.0046, 4200, hide=False, uv=1.3),
          Part("slot", slot(), K.glass(), "hand_l", 0.0040, 160, hide=False),
          Part("shield_back", back(), black, "hand_l", 0.0034, 700, hide=False),
          Part("baton", baton(), black, "hand_r", 0.0030, 700, hide=False, ao=False),
          Part("prongs", prongs(), M.metal("8a7a58", rough=0.3, edge="e0c890", dust=0.1), "hand_r", 0.0024, 700, hide=False, ao=False))
    return list(k.values())


# --- movement -------------------------------------------------------------------------------------------

BAT = ((0.10, 0.75, 0.65), (-0.40, -0.62, 0.68))
L0, R0 = np.array([0.085, -0.160, 0.400]), np.array([-0.300, -0.150, 0.180])


def body(p, drop=0.090):
    p.move("pelvis", (0, -drop, 0))
    p.turn("pelvis", y=-20, x=3)
    p.spread(H.SP, x=16, y=8)
    p.turn("Head", x=-10, y=12)


def door(p, at, tilt=0.0, yaw=0.0, roll=0.0):
    """Holds the shield up by its bar; angles are of its face."""
    r = euler(tilt, yaw, roll)
    H.hold(p, at, r @ np.array([0, 1.0, 0]), r @ np.array([0, 0, 1.0]), pole=(-1, -0.7, -0.5), s="l")


FL, FR = (0.150, 0.120), (-0.165, -0.150)


def idle(t, p):
    """Raps the door twice with the baton, looks over the top, settles behind it."""
    L = 4.0
    w = 2 * math.pi * t / L
    b = math.sin(2 * w)
    rap = keys({0: 0, 1.9: 0, 2.10: 1, 2.20: 0.45, 2.34: 1, 2.60: 0}, L)(t)
    hit = keys({0: 0, 2.08: 0, 2.11: 1, 2.20: 0, 2.32: 0, 2.35: 1, 2.46: 0}, L)(t)
    peek = keys({0: 0, 0.4: 0, 0.8: 1, 1.5: 1, 1.9: 0}, L)(t)
    body(p, 0.090 + 0.006 * b - 0.035 * peek)
    p.move("pelvis", (0.014 * math.sin(w), 0, 0))
    p.turn("Head", x=-4 * peek + 3 * rap, y=-26 * rap + 16 * peek * math.sin(3 * w))
    H.feet(p, FL, FR, 6, -40)
    door(p, L0 + [0, 0.006 * b - 0.03 * peek, -0.012 * hit], 4 + 3 * hit, 0, 0)
    H.hold(p, R0 + np.array([0.06, 0.05, 0.10]) * rap + [0, 0.006 * b, 0], np.array(BAT[0]) + np.array([0.7, -0.25, 0.1]) * rap, BAT[1], pole=(-1, -0.6, -0.4))


T_RUN = 0.60


def run(t, p):
    """Shuffles in behind it, never lowering it."""
    w, b = H.gait(t, p, T_RUN, lean=12, crouch=0.130, twist=6, high=0.75, bob=0.026, wide=0.110, head=-16, roll=4)
    sw = math.sin(w)
    door(p, L0 + [0.02 - 0.012 * sw, 0.020 + 0.016 * b, 0.03], -2 + 2 * b, 0, 2.5 * sw)
    H.hold(p, R0 + np.array([-0.02, 0.02 * b, -0.08 + 0.10 * sw]), (-0.05, 0.62, 0.78), BAT[1], pole=(-1, -0.5, -0.7))


def brace(t, p):
    b = math.sin(2 * math.pi * t / 1.0)
    body(p, 0.190)
    p.spread(H.SP, x=8)
    p.turn("Head", x=-8)
    H.feet(p, (0.165, 0.200), (-0.180, -0.260), 4, -48, pr=18)
    door(p, L0 + [-0.01, 0.075 + 0.005 * b, 0.0], -6, 0, 0)
    H.hold(p, (-0.270, 0.120, 0.060), (0.10, 0.80, -0.55), (-0.3, 0.5, 0.8), pole=(-1, -0.2, -0.6))


def attack(t, p):
    """Drops his weight and drives the whole door through them. Lands at 0.36 s."""
    wd = keys({0: 0, 0.20: 1, 0.27: 1, 0.37: 0, 1.05: 0})(t)
    go = keys({0: 0, 0.26: 0, 0.36: 1, 0.52: 0.92, 1.05: 0})(t)
    body(p)
    p.move("pelvis", (0, -0.075 * wd - 0.030 * go, -0.13 * wd + 0.30 * go))
    p.turn("pelvis", y=26 * wd - 16 * go, x=6 * go)
    p.spread(H.SP, y=26 * wd - 22 * go, x=4 * wd + 10 * go)
    p.turn("Head", y=-46 * wd + 32 * go, x=-8 * go)
    st = keys({0: 0, 0.16: 0, 0.34: 1, 0.70: 1, 0.98: 0, 1.05: 0})(t)
    up = keys({0: 0, 0.16: 0, 0.26: 1, 0.34: 0, 0.70: 0, 0.84: 0.6, 0.98: 0, 1.05: 0})(t)
    H.feet(p, (FL[0], FL[1] + 0.30 * st, 0.10 * up), (FR[0], FR[1] + 0.02 * go, 0.02 * go), 6, -40, pr=30 * go)
    door(p, L0 + np.array([0.06, 0.02, -0.170]) * wd + np.array([-0.03, 0.100, 0.115]) * go, 10 * wd - 14 * go, 22 * wd - 4 * go, -8 * wd + 10 * go)
    H.hold(p, R0 + np.array([-0.04, -0.03, -0.06]) * wd + np.array([-0.03, 0.02, -0.16]) * go, (-0.10, 0.55, 0.80), BAT[1], pole=(-1, -0.5, -0.6))


def hit(t, p):
    k = keys({0: 0, 0.06: 1, 0.18: 0.7, 0.38: 0.15, 0.55: 0})(t)
    late = keys({0: 0, 0.04: 0, 0.14: 1, 0.30: 0.3, 0.55: 0})(t)
    body(p)
    H.jolt(p, k * 0.8, late * 0.8)
    H.feet(p, FL, (FR[0], FR[1] - 0.12 * late, 0.04 * math.sin(math.pi * late)), 6, -40)
    door(p, L0 + [0.10 * k, -0.06 * k, -0.07 * k], 8 * k, 24 * k, -16 * k)
    H.hold(p, R0 + [-0.08 * k, 0.14 * k, -0.04 * k], BAT[0], BAT[1], pole=(-1, -0.6, -0.4))


def death(t, p):
    """Goes over backwards, and the door comes down on top of him."""
    H.fall_back(t, p, BAT, side=-1)
    c = p.at("spine_03")
    sl = H.A.smooth01((t - 0.22) / 0.62)
    bump = keys({0: 0, 0.84: 0, 0.92: 1, 1.02: 0, 1.8: 0})(t)
    tilt = -84 * sl + 5 * bump
    r = euler(tilt, 20 * sl, 0)
    q = c + (L0 + [0, 0, -0.03]) * (1 - sl) + np.array([0.130, 0.060 + 0.02 * bump, 0.170]) * sl + np.array([0, 0.10, 0.04]) * math.sin(math.pi * sl)
    H.hold(p, q, r @ np.array([0, 1.0, 0]), r @ np.array([0, 0, 1.0]), pole=(-1, -0.2, 0.4), s="l", chest=False)


def clips(sk):
    return [Clip("Shieldman_Idle", sk, 4.0, idle, loop=True), Clip("Shieldman_Run", sk, T_RUN, run, loop=True), Clip("Shieldman_Brace", sk, 1.0, brace, loop=True), Clip("Shieldman_Attack", sk, 1.05, attack),
            Clip("Shieldman_HitReact", sk, 0.55, hit), Clip("Shieldman_Death", sk, 1.8, death)]
