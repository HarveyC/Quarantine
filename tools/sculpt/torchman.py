"""The Torchman: carries the fire it will not put down. A furnace hand's leather apron and gauntlets, a
welder's mask, a pressure tank of something that burns, and a belt of bottles with rags in their necks."""
import math

import numpy as np

import paint as M
import people as H
import soldier as S
from anim import Clip, keys
from build import Part
from people import ELB, FIST, HEAD, HIP, KNE, SHO, WRI
from sdf import Ball, Box, Cone, F, Half, Plate, Ring, Rod, Union, euler, fbm, mix, norm, ridge, smooth, tube

TANK = np.array([0.0, 1.300, -0.235])


def skeleton():
    return H.skeleton(extra=[("bottle", "hand_r", FIST, FIST + [0, 0, 0.2]), ("hose", "spine_03", (-0.20, 1.10, -0.16), (-0.24, 0.84, -0.10)), ("apron", "pelvis", (0, 0.98, 0.10), (0, 0.42, 0.17))])


def soot(c, k=1.0):
    P = c.P
    s = smooth(0.45, 0.75, fbm(P, 5, 4, off=8) + 0.18 * smooth(0.9, 0.4, P[:, 1])) * k
    c.col = mix(c.col, M.rgb("0f0d0c"), s * 0.8)


def hide(col, dust=0.4):
    base = M.leather(col, rough=0.7, dust=dust)

    def f(c):
        base(c)
        soot(c)
    return f


def apron():
    """A slab of hide from the collar to the shins, split between the knees."""
    body = Union([Ball((0, 1.31, -0.004), (0.170, 0.215, 0.128)), (Cone((0, 1.12, -0.01), (0, 0.98, -0.01), 0.148, 0.166, (1.08, 0.84)), 0.05), (Cone((0, 0.98, -0.01), (0, 0.38, 0.000), 0.166, 0.235, (1.05, 0.88)), 0.05)], 0.04)

    def keep(P):
        x = np.abs(P[:, 0])
        side = x - (0.100 + 0.085 * smooth(1.36, 1.10, P[:, 1])) + H.ragged(P, 0.02)
        slit = 0.014 + (0.72 - P[:, 1]) * 0.10 - x
        slit = np.where(P[:, 1] < 0.72, slit, -1)
        return np.maximum.reduce([side, slit, 0.44 + H.ragged(P, 0.07) - P[:, 1], P[:, 1] - 1.455, -P[:, 2] + 0.0]).astype(F)
    return H.garment(body.disp(lambda P: S.drape(P, 6, (1, 0.4, 1), 0.016, 2), 0.02), keep, 0.012)


def straps():
    k = [H.strap([(0.085, 1.44, 0.118), (0.098, 1.535, 0.020), (0.080, 1.50, -0.115), (0.060, 1.36, -0.165)], 0.018), H.strap([(-0.085, 1.44, 0.118), (-0.098, 1.535, 0.020), (-0.080, 1.50, -0.115), (-0.060, 1.36, -0.165)], 0.018)]
    k += [Ring((0, 1.045, -0.012), (0, 1, 0), 0.156, 0.010, 2.6, (1.10, 0.90)), Box((0, 1.045, 0.142), (0.060, 0.048, 0.016), 0.004), Ring((0, 1.22, -0.010), norm((0, 1, 0.05)), 0.170, 0.007, 2.6, (1.04, 0.84))]
    return Union(k)


def welder():
    """The mask: one plate folded round the face, rivets, a slot of black glass."""
    s = Union([Ball(HEAD + [0, 0.006, 0.006], (0.118, 0.158, 0.138)), (Box(HEAD + [0, -0.075, 0.072], (0.130, 0.150, 0.130), 0.030, euler(8)), 0.04)], 0.04)
    s = s.shell(-0.009, 0.0).both(Half(HEAD + [0, 0, -0.012], norm((0, 0.10, -1))), 0.004).cut(Half(HEAD + [0, -0.165, 0], norm((0, 1, 0.25))), 0.004)
    s = s.cut(Box(HEAD + [0, 0.022, 0.14], (0.128, 0.050, 0.10), 0.004), 0.002)
    k = [s, Box(HEAD + [0, 0.022, 0.141], (0.148, 0.070, 0.022), 0.006).cut(Box(HEAD + [0, 0.022, 0.14], (0.118, 0.040, 0.10), 0.003), 0.001)]
    for x in (1, -1):
        k += [Rod(HEAD + [x * 0.108, 0.030, -0.012], HEAD + [x * 0.134, 0.030, -0.012], 0.024, 0.004)]
        for y in (0.095, -0.055, -0.115):
            k.append(Ball(HEAD + [x * (0.076 if y < 0 else 0.066), y, 0.122 if y > 0 else 0.130], 0.0065))
    return Union(k, 0.002)


def mask_paint(c):
    M.painted("4c4a45", wear=1.0, steel="8f8a80", rough=0.55, dust=0.25)(c)
    soot(c, 0.7)
    P = c.P - F(HEAD)
    # a mouth, chalked on
    y = P[:, 1] + 0.088 - 0.012 * np.abs(np.sin(P[:, 0] * 62))
    on = smooth(0.0045, 0.0030, np.abs(y)) * smooth(0.074, 0.068, np.abs(P[:, 0])) * (P[:, 2] > 0.08)
    c.col = mix(c.col, M.rgb("b8b0a0"), on * smooth(0.35, 0.5, fbm(c.P, 70, 2)) * 0.95)


def cap():
    """Leather flying hood under the mask, down to the collar."""
    return Union([H.skull_cap(), (Ball(HEAD + [0, 0.02, -0.03], (0.108, 0.122, 0.122)), 0.02), (Cone(HEAD + [0, -0.07, -0.02], (0, 1.47, -0.04), 0.088, 0.135, (1.05, 0.9)), 0.03)], 0.02).disp(lambda P: S.creases(P, (0, 1.56, 0), 0.10, 2.4, 0.005), 0.006)


def tank():
    c = TANK
    k = [Rod(c + [0, -0.215, 0], c + [0, 0.215, 0], 0.098, 0.040), Ring(c + [0, 0.130, 0], (0, 1, 0), 0.098, 0.006, 2.4), Ring(c + [0, -0.130, 0], (0, 1, 0), 0.098, 0.006, 2.4), Ring(c + [0, 0.0, 0], (0, 1, 0), 0.0985, 0.0035, 1.4)]
    k += [Rod(c + [0, 0.205, 0], c + [0, 0.262, 0], 0.026, 0.004), Ring(c + [0, 0.268, 0], (0, 1, 0), 0.040, 0.0065), Box(c + [0, 0.268, 0], (0.078, 0.006, 0.010), 0.001), Box(c + [0, 0.268, 0], (0.010, 0.006, 0.078), 0.001)]
    return Union(k, 0.004)


def tank_paint(c):
    M.painted("7a2c1a", wear=1.1, steel="8a8176", rough=0.5, dust=0.45)(c)
    q = c.P - F(TANK)
    a = np.arctan2(q[:, 0], -q[:, 2])
    dia = np.abs(a * 0.098) + np.abs(q[:, 1] - 0.065)
    on = smooth(0.054, 0.051, dia)
    c.col = mix(c.col, M.rgb("b5a98c"), on * 0.9 * smooth(0.3, 0.42, fbm(c.P, 24, 3)))
    fl = smooth(0.020, 0.016, np.abs(a * 0.098) + 0.55 * np.abs(q[:, 1] - 0.058 - 0.010))
    c.col = mix(c.col, M.rgb("1a1512"), fl)
    soot(c, 0.6)


def plumbing():
    """Cradle, gauge, regulator."""
    c = TANK
    k = [Box(c + [0, 0.0, 0.085], (0.180, 0.360, 0.018), 0.004), Box(c + [0, -0.222, 0.030], (0.150, 0.016, 0.130), 0.004)]
    k += [Rod(c + [0.030, 0.236, 0], c + [0.085, 0.236, 0], 0.013, 0.002), Rod(c + [0.085, 0.236, -0.014], c + [0.085, 0.236, 0.022], 0.030, 0.003), Ring(c + [0.085, 0.236, 0.022], (0, 0, 1), 0.028, 0.003)]
    k += [Rod(c + [-0.030, 0.236, 0], c + [-0.075, 0.236, 0], 0.013, 0.002)]
    return Union(k)


def hose():
    t = tube([TANK + [-0.075, 0.236, 0], TANK + [-0.150, 0.215, 0.0], TANK + [-0.200, 0.05, 0.02], (-0.215, 1.05, -0.150), (-0.235, 0.90, -0.120), (-0.200, 0.80, -0.060)], 0.0125, n=26)
    return Union([t.disp(lambda P: (np.sin(P[:, 1] * 420) * 0.0014).astype(F), 0.002), Rod((-0.200, 0.815, -0.066), (-0.196, 0.690, -0.040), 0.017, 0.003), Rod((-0.196, 0.700, -0.042), (-0.194, 0.640, -0.030), 0.024, 0.003), Ring((-0.196, 0.70, -0.042), (0, 1, 0), 0.022, 0.004)])


def pilot():
    return Ball((-0.1935, 0.636, -0.029), (0.016, 0.022, 0.016))


def bottle_at(c, axis, s=1.0):
    """Glass body, neck, and a rag stuffed in it. Returns (glass, rag)."""
    c, d = np.asarray(c, float), norm(axis)
    g = Union([Rod(c - d * 0.090 * s, c + d * 0.030 * s, 0.034 * s, 0.010 * s), (Cone(c + d * 0.020 * s, c + d * 0.060 * s, 0.032 * s, 0.012 * s), 0.008), (Rod(c + d * 0.050 * s, c + d * 0.100 * s, 0.0125 * s, 0.002), 0.004), Ring(c + d * 0.096 * s, d, 0.0125 * s, 0.003 * s)], 0.004)
    side = norm(np.cross(d, (0.3, 1, 0.2)))
    r = tube([c + d * 0.085 * s, c + d * 0.112 * s, c + d * 0.135 * s + side * 0.018 * s, c + d * 0.120 * s + side * 0.045 * s], [0.0105 * s, 0.013 * s, 0.013 * s, 0.006 * s], n=8, flat=(1.3, 0.7)).disp(lambda P: (fbm(P, 60, 2) - 0.5) * 0.010, 0.006)
    return g, r


def glass(c):
    P = c.P
    n = fbm(P, 14, 3)
    c.col = (M.rgb("5a4a1e") * (0.6 + 0.7 * n)[:, None]).astype(F)
    c.rough = (0.10 + 0.25 * smooth(0.5, 0.8, n)).astype(F)
    c.glow[:, 2] = 0.10
    M.finish(c, 0.15)


BELT = [((0.150, 0.950, 0.055), 68), ((0.176, 0.950, -0.030), 98), ((-0.150, 0.950, 0.055), -68)]


def spare():
    g, r = zip(*[bottle_at(c, (0.10 * np.sign(c[0]), 1, 0), 0.95) for c, a in BELT])
    return Union(list(g)), Union(list(r))


def loops():
    return Union([Ring(np.array(c) + [0, y, 0], (0, 1, 0), 0.0345, 0.0055, 2.2) for c, a in BELT for y in (-0.05, 0.005)] + [Box(np.array(c) * [0.86, 1, 0.8] + [0, 0.02, 0], (0.04, 0.10, 0.03), 0.004, euler(0, a)) for c, a in BELT])


def gauntlet(sk):
    """Great stiff cuffs over ordinary gloves."""
    return Union([Cone(WRI + [-0.005, 0, 0], ELB + [0.085, 0, 0], 0.047, 0.072), (Ring(ELB + [0.088, 0, 0], (1, 0, 0), 0.070, 0.008, 1.6), 0.006)], 0.01).disp(lambda P: S.creases(P, WRI + [-0.03, 0, 0], 0.09, 2.2, 0.005, 0, 3), 0.006)


def parts():
    canvas = M.cloth("4b4238", var=0.6, fade="84765f", dust=0.6)
    k = H.base({"trousers": canvas, "jacket": canvas, "sleeve": canvas, "glove": hide("3a2a1c"), "boot": hide("2c2119"), }, 0.8)
    ap, ap_in = apron()
    g, r = bottle_at(FIST + [0, 0, 0.02], (0, 0, 1))
    sg, sr = spare()
    rag = M.cloth("9a8a6c", var=0.6, dust=0.2)
    return list(k.values()) + [
        Part("apron", ap, hide("4a2f1d"), ["spine_02", "spine_03", "pelvis", "apron", "thigh_l", "thigh_r"], 0.0055, 2600, soft=0.05, hide=False, drop=ap_in),
        Part("straps", straps(), M.leather("271d15", dust=0.4), ["spine_01", "spine_02", "spine_03"], 0.0038, 1600, soft=0.04, hide=False),
        Part("gauntlet", gauntlet(None), hide("5a3a22"), "lowerarm_l", 0.0042, 800, mirror=True, hide=False),
        Part("cap", cap(), hide("33251a", 0.2), ["spine_03", "neck_01", "Head"], 0.0048, 1100, soft=0.03),
        Part("mask", welder(), mask_paint, "Head", 0.0032, 2200, uv=1.5, hide=False),
        Part("slot", Box(HEAD + [0, 0.022, 0.134], (0.122, 0.044, 0.008), 0.002), M.metal("0c0f10", rough=0.08, edge="20282a", m=0.6, dust=0.0), "Head", 0.003, 80, uv=1.2),
        Part("tank", tank(), tank_paint, "spine_03", 0.0038, 1900, uv=1.2, hide=False),
        Part("plumbing", plumbing(), M.metal("4a4641", rough=0.5, dust=0.4), "spine_03", 0.0032, 1100, hide=False),
        Part("hose", hose(), M.rubber("201d1b", dust=0.4), ["spine_03", "hose"], 0.0034, 1200, soft=0.05, hide=False),
        Part("pilot", pilot(), M.glowing("ffb45a", 2, 0.9), "hose", 0.003, 120, hide=False),
        Part("spare", sg, glass, "pelvis", 0.0032, 1100, hide=False),
        Part("spare_rags", sr, rag, "pelvis", 0.0032, 420, hide=False),
        Part("loops", loops(), M.leather("271d15", dust=0.3), "pelvis", 0.0032, 900, hide=False),
        Part("bottle", g, glass, "bottle", 0.0030, 700, hide=False, uv=1.2),
        Part("rag", r, rag, "bottle", 0.0030, 260, hide=False),
        Part("ember", Ball(FIST + [0, 0, 0.02] + np.array([0, 0, 0.128]) + norm(np.cross((0, 0, 1.0), (0.3, 1, 0.2))) * 0.048, 0.011), M.glowing("ffb45a", 2, 1.0), "bottle", 0.0028, 90, hide=False, uv=0.7),
        Part("kneepad", S.kneepad(), hide("3a2718"), ["thigh_l", "calf_l"], 0.0038, 500, mirror=True, soft=0.05),
    ]


# --- movement -------------------------------------------------------------------------------------------

SPR = {"hose": (70, 4, 0.9), "apron": (80, 6, 0.6)}
L0 = (0.265, -0.330, 0.150)
R0 = (-0.245, -0.150, 0.300)
UP = ((0.12, 0.97, 0.20), (0.45, -0.25, 0.86))


def body(p, drop=0.055):
    p.move("pelvis", (0, -drop, 0))
    p.turn("pelvis", y=-8, x=2)
    p.spread(H.SP, x=15, y=4)
    p.turn("Head", x=-8)


def swing(p):
    """The apron rides on whichever knee is forward."""
    a = 0.0
    for s in "lr":
        d = p.G[p.i("pelvis")].T @ (p.at("calf_" + s) - p.at("thigh_" + s))
        a = max(a, math.degrees(math.atan2(d[2], -d[1])))
    p.turn("apron", x=-a * 0.75)


def idle(t, p):
    """Stands like furniture. Lifts the bottle up to the slot in its mask to watch it burn."""
    L = 5.0
    w = 2 * math.pi * t / L
    b = math.sin(2 * w)
    body(p, 0.055 + 0.006 * b)
    p.move("pelvis", (0.018 * math.sin(w), 0, 0))
    p.spread(H.SP, x=1.6 * b, z=2 * math.sin(w))
    up = keys({0: 0, 1.2: 0, 2.0: 1, 3.6: 1, 4.4: 0}, L)(t)
    p.turn("Head", x=2 * up, z=-10 * up, y=-12 * up)
    H.feet(p, (0.165, 0.045), (-0.165, -0.070), 14, -24)
    H.free(p, "l", (L0[0] - 0.01 * b, L0[1] + 0.006 * b, L0[2]), (-0.15, -0.8, 0.5), (-1, 0, 0), 34, pole=(1, -0.2, -0.6))
    wob = 0.10 * math.sin(4 * w) * up
    H.hold(p, np.array(R0) + np.array([0.070, 0.165, 0.030]) * up + [0, 0.006 * b, 0], (UP[0][0] + wob, UP[0][1], UP[0][2]), UP[1], pole=(-1, -0.7, -0.2))
    swing(p)


T_RUN = 0.60


def run(t, p):
    w, b = H.gait(t, p, T_RUN, lean=9, crouch=0.085, twist=13, high=0.80, bob=0.036, wide=0.115, head=-12, roll=8)
    sw = math.sin(w)
    H.hold(p, (-0.300, -0.050 + 0.02 * b, 0.250 - 0.05 * sw), (0.05, 0.98, 0.22 + 0.12 * b), UP[1], pole=(-1, -0.7, -0.4))
    H.free(p, "l", (0.300, -0.260 - 0.08 * sw, 0.080 - 0.22 * sw), (0, -0.2 - 0.4 * sw, 0.8), (-1, -0.2, 0), 52, pole=(0.9, -0.5, -0.8))
    swing(p)


def brace(t, p):
    """Shielding the flame with the other hand."""
    b = math.sin(2 * math.pi * t / 0.9)
    body(p, 0.085)
    H.feet(p, (0.170, 0.130), (-0.170, -0.160), 12, -34)
    p.turn("Head", x=12)
    H.hold(p, (-0.120, -0.070, 0.340), (0.10 + 0.05 * b, 0.97, 0.20), UP[1], pole=(-1, -0.9, -0.1))
    H.free(p, "l", (0.090, 0.050 + 0.006 * b, 0.390), (-0.30, 0.9, 0.2), (-0.9, -0.1, -0.4), 26, pole=(1, -0.8, 0))
    swing(p)


def throw(t, p):
    """Overarm and stiff, the whole tank going with it. Lets go at 0.55 s, then takes the next off the belt."""
    wd = keys({0: 0, 0.24: 0.6, 0.40: 1, 0.55: 0, 1.3: 0})(t)
    rl = keys({0: 0, 0.42: 0, 0.56: 1, 0.76: 0.8, 1.15: 0, 1.3: 0})(t)
    body(p)
    p.move("pelvis", (0, -0.03 * wd - 0.05 * rl, -0.12 * wd + 0.17 * rl))
    p.turn("pelvis", y=-30 * wd + 26 * rl)
    p.spread(H.SP, x=-20 * wd + 22 * rl, y=-30 * wd + 32 * rl, z=-6 * wd)
    p.turn("Head", y=46 * wd - 30 * rl, x=-6 * rl)
    H.feet(p, (0.165, 0.045 + 0.20 * keys({0: 0, 0.24: 0, 0.5: 1, 0.85: 1, 1.1: 0, 1.3: 0})(t), 0.10 * keys({0: 0, 0.24: 0, 0.38: 1, 0.50: 0, 0.85: 0, 0.97: 0.5, 1.1: 0, 1.3: 0})(t)), (-0.165, -0.070, 0.03 * rl), 12, -28, pr=28 * rl)
    q = keys({0: R0, 0.22: [-0.330, 0.050, 0.060], 0.40: [-0.320, 0.330, -0.240], 0.48: [-0.270, 0.470, 0.030], 0.55: [-0.150, 0.360, 0.400], 0.68: [0.050, -0.080, 0.440], 0.92: [-0.100, -0.330, 0.180], 1.04: [-0.110, -0.340, 0.170], 1.3: R0})(t)
    pt = keys({0: UP[0], 0.22: [-0.1, 0.95, -0.3], 0.40: [0.0, 0.45, -0.90], 0.48: [0.0, 0.95, -0.3], 0.55: [0, 0.55, 0.83], 0.68: [0.3, -0.7, 0.65], 0.92: [0.3, 0.9, 0.3], 1.04: [0.3, 0.9, 0.3], 1.3: UP[0]})(t)
    kn = keys({0: UP[1], 0.22: [0.3, 0.3, 0.9], 0.40: [0.1, 0.9, 0.45], 0.48: [0.1, 0.3, 0.95], 0.55: [0.1, -0.8, 0.55], 0.68: [0.2, -0.7, -0.7], 0.92: [0.8, -0.3, 0.5], 1.04: [0.8, -0.3, 0.5], 1.3: UP[1]})(t)
    H.hold(p, q, pt, kn, pole=(-1, -0.4, -0.5))
    if 0.55 < t < 1.0:
        op = keys({0.55: 0, 0.60: 1, 0.85: 1, 1.0: 0})(t)
        for f in ("index", "middle", "ring", "pinky"):
            p.turn(f + "_01_r", z=-46 * op)
            p.turn(f + "_02_r", z=-50 * op)
        H.stow(p, "bottle", p.at("spine_02"))
    H.free(p, "l", np.array(L0) + np.array([0.04, 0.30, 0.22]) * wd + np.array([0.05, 0.02, -0.22]) * rl, (0.1, 0.3 - 0.6 * rl, 0.9), (-0.6, -0.7, 0.2), 30, pole=(1, -0.3, -0.5))
    swing(p)


def hit(t, p):
    k = keys({0: 0, 0.07: 1, 0.20: 0.7, 0.42: 0.15, 0.55: 0})(t)
    late = keys({0: 0, 0.05: 0, 0.15: 1, 0.30: 0.3, 0.55: 0})(t)
    body(p)
    H.jolt(p, k * 0.8, late * 0.8)
    H.feet(p, (0.165, 0.045), (-0.165, -0.070 - 0.10 * late, 0.04 * math.sin(math.pi * late)), 14, -24)
    H.free(p, "l", np.array(L0) + [0.03 * k, 0.16 * k, 0.08 * k], (-0.15, -0.8 + 0.6 * k, 0.5), (-1, 0, 0), 34, pole=(1, -0.2, -0.6))
    H.hold(p, np.array(R0) + [-0.09 * k, 0.05 * k, -0.08 * k], UP[0], UP[1], pole=(-1, -0.7, -0.2))
    swing(p)


def death(t, p):
    H.fall_front(t, p, -1, (0.36, 0.30), (-0.36, 0.36), UP)
    f = H.A.smooth01((t - 0.3) / 0.5)
    p.turn("apron", x=4 * f)


def clips(sk):
    return [Clip("Torchman_Idle", sk, 5.0, idle, loop=True, springs=SPR), Clip("Torchman_Run", sk, T_RUN, run, loop=True, springs=SPR), Clip("Torchman_Brace", sk, 0.9, brace, loop=True, springs=SPR), Clip("Torchman_Throw", sk, 1.3, throw, springs=SPR),
            Clip("Torchman_HitReact", sk, 0.55, hit, springs=SPR), Clip("Torchman_Death", sk, 1.8, death, springs={"hose": SPR["hose"]})]
