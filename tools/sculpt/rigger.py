"""The Rigger: strings wire across doorways for a living. A steeplejack's harness and helmet, red-lensed
goggles, a drum of wire on the back paid out through the left glove, stakes and a hammer on the hips."""
import math

import numpy as np

import civilian as C
import paint as M
import people as H
import soldier as S
import squad as Q
from anim import Clip, keys
from build import Part
from people import ELB, FIST, HEAD, HIP, KNE, SHO, WRI
from sdf import Ball, Box, Cone, F, Half, Plate, Ring, Rod, Union, euler, fbm, mix, noise, norm, smooth, tube

DRUM = np.array([0, 1.300, -0.270])
WG = WRI + [0.085, -0.035, 0.0]


def skeleton():
    sk = H.skeleton(extra=[("drum", "spine_03", DRUM, DRUM + [0, 0.1, 0]), ("slack0", "spine_03", (0.13, 1.21, -0.30), (0.26, 1.00, -0.20)), ("tail_scarf", "spine_03", (-0.05, 1.50, -0.12), (-0.09, 1.24, -0.20))])
    return sk


def overall(c):
    """Boiler suit in dead blue, knees and seat black with grease."""
    M.cloth("39454a", var=0.55, fade="7d8a88", dust=0.0)(c)
    P = c.P
    g = smooth(0.42, 0.70, fbm(P, 6, 4, off=5) + 0.22 * smooth(0.16, 0.05, np.abs(P[:, 1] - KNE[1])))
    c.col = mix(c.col, M.rgb("15161a"), g * 0.75)
    M.finish(c, 0.6)


def tape(c):
    """Harness webbing with its warning stripe."""
    M.cloth("8f6a1e", var=0.4, fade="b69b5c", dust=0.3)(c)
    P = c.P
    c.col = mix(c.col, M.rgb("1b1a18"), smooth(0.45, 0.55, np.abs(((P[:, 0] + P[:, 1]) * 26) % 2 - 1)) * 0.92)


def harness():
    k = []
    for s in (1, -1):
        k += [H.strap([(s * 0.110, 1.040, 0.120), (s * 0.085, 1.200, 0.138), (s * 0.088, 1.390, 0.120), (s * 0.104, 1.525, 0.010), (s * 0.088, 1.440, -0.125), (s * 0.050, 1.240, -0.142), (s * 0.095, 1.040, -0.130)], 0.0155, 0.42, 30)]
        k += [Ring(HIP * [s, 1, 1] + [0, -0.115, 0.0], norm((s * -0.35, 1, 0.05)), 0.106, 0.0068, 3.0, (1.0, 1.08))]
    k += [Ring((0, 1.030, -0.022), (0, 1, 0), 0.154, 0.0095, 2.8, (1.14, 0.90)), H.strap([(-0.09, 1.31, 0.132), (0, 1.305, 0.142), (0.09, 1.31, 0.132)], 0.013, 0.42, 6)]
    return Union(k)


def buckles():
    k = [Ring((0, 1.300, 0.156), (0, 0.1, 1), 0.024, 0.0048), Box((0, 1.030, 0.132), (0.062, 0.044, 0.014), 0.003)]
    for s in (1, -1):
        k += [Box((s * 0.088, 1.355, 0.136), (0.040, 0.028, 0.010), 0.002), Box((s * 0.086, 1.185, 0.146), (0.040, 0.028, 0.010), 0.002)]
        for i in range(2):      # snap hooks off the belt
            q = np.array([s * (0.105 + 0.035 * i), 0.985 - 0.01 * i, 0.108 - 0.030 * i])
            k += [Ring(q, norm((s * 0.9, 0, 0.5)), 0.019, 0.0042, 1.0, (0.7, 1.35))]
    return Union(k)


def stakes():
    """Steel pegs in a quiver on the right thigh, a lump hammer on the left."""
    k = []
    h = HIP * [-1, 1, 1] + [-0.112, -0.10, 0.0]
    for i in range(5):
        x, z = ((0, -0.030), (0, 0.0), (0, 0.030), (-0.022, -0.015), (-0.022, 0.016))[i]
        a = h + [x, 0, z]
        k += [Rod(a + [0, -0.10, 0], a + [0, 0.105 + 0.012 * (i % 3), 0], 0.0072, 0.001, sides=6), Ring(a + [0, 0.118 + 0.012 * (i % 3), 0], (1, 0, 0.4), 0.0115, 0.0036)]
    a = HIP + [0.118, -0.135, 0.0]
    k += [Rod(a + [0, 0.115, 0], a + [0, 0.165, 0], 0.028, 0.004).at((0, 0, 0)), Box(a + [0, 0.140, 0], (0.050, 0.046, 0.096), 0.005)]
    return Union(k)


def holders():
    h = HIP * [-1, 1, 1] + [-0.118, -0.140, 0.0]
    a = HIP + [0.118, -0.135, 0.0]
    return Union([Box(h, (0.066, 0.165, 0.105), 0.012).cut(Box(h + [0.004, 0.09, 0], (0.042, 0.10, 0.080), 0.008)), Rod(a + [0, -0.150, 0], a + [0, 0.12, 0], 0.0135, 0.003), Ring(a + [0, 0.085, 0], (0, 1, 0), 0.030, 0.007, 2.0)])


def drum():
    c = DRUM
    k = []
    for s in (1, -1):
        w = Rod(c + [s * 0.100, 0, 0], c + [s * 0.112, 0, 0], 0.142, 0.003)
        for i in range(5):
            t = i * 2 * math.pi / 5 + 0.3
            q = c + [0, 0.082 * math.sin(t), 0.082 * math.cos(t)]
            w = w.cut(Rod(q - [0.3, 0, 0], q + [0.3, 0, 0], 0.030, 0.002))
        k += [w, Ring(c + [s * 0.106, 0, 0], (1, 0, 0), 0.142, 0.0085)]
    k += [Rod(c - [0.120, 0, 0], c + [0.120, 0, 0], 0.030, 0.003), (tube([c + [-0.120, 0, 0], c + [-0.150, 0, 0], c + [-0.152, 0.075, 0.0], c + [-0.185, 0.078, 0]], 0.009), 0.0)]
    return Union(k)


def wire_wound():
    return Rod(DRUM - [0.100, 0, 0], DRUM + [0.100, 0, 0], 0.108, 0.006).disp(lambda P: (np.abs(np.sin(P[:, 0] * 520 + (noise(P, 9) - 0.5) * 3)) * 0.0042 + (noise(P, 14) - 0.5) * 0.012).astype(F), 0.010)


def cradle():
    c = DRUM
    k = [Box(c + [0, 0.0, 0.120], (0.230, 0.320, 0.018), 0.005)]
    for s in (1, -1):
        k += [Box(c + [s * 0.128, 0, 0.060], (0.012, 0.050, 0.140), 0.003), Rod(c + [s * 0.118, 0, 0], c + [s * 0.138, 0, 0], 0.036, 0.004)]
        k += [Rod(c + [s * 0.100, -0.150, 0.115], c + [s * 0.100, -0.160, -0.060], 0.010, 0.002)]
    k += [Rod(c + [-0.100, -0.160, -0.060], c + [0.100, -0.160, -0.060], 0.010, 0.002), Box(c + [0.09, -0.115, -0.01], (0.030, 0.030, 0.045), 0.004)]
    return Union(k)


def feed():
    """The wire itself, from the drum round under the arm."""
    return tube([DRUM + [0.06, -0.10, -0.03], (0.13, 1.21, -0.31), (0.22, 1.05, -0.26), (0.262, 0.995, -0.180)], 0.0045, n=20)


def coil():
    """A few turns kept ready in the left fist, a peg on the end."""
    k = [Ring(WG + [0.004 * i, -0.055 + 0.004 * i, 0.003 * i], norm((1, 0.10 * i, 0.14 * (i % 2))), 0.056, 0.0042, 1.0, (1, 1.15)) for i in range(-2, 3)]
    k += [tube([WG + [0, -0.11, 0.02], WG + [0.01, -0.17, 0.05], WG + [0, -0.235, 0.03]], 0.0038, n=8), Rod(WG + [0, -0.330, 0.03], WG + [0, -0.215, 0.03], 0.0072, 0.001, sides=6), Ring(WG + [0, -0.205, 0.03], (1, 0, 0), 0.011, 0.0035)]
    return Union(k)


def cutters():
    """Long-handled wire cutters, in the right."""
    a = FIST
    k = []
    for s in (1, -1):
        k += [tube([a + [0, s * 0.026, -0.110], a + [0, s * 0.020, 0.030], a + [0, s * 0.034, 0.130], a + [0, 0.0, 0.215]], [0.0115, 0.0115, 0.008, 0.012], n=14)]
        k += [(Plate([(-0.012, -0.010), (0.012, -0.014), (0.020, 0.030), (0.004, 0.062), (-0.004, 0.050)] if s > 0 else [(-0.004, 0.050), (0.004, 0.062), (0.020, 0.030), (0.012, -0.014), (-0.012, -0.010)][::-1], 0.010, a + [0, s * 0.013, 0.235], euler(90, 0, 0) @ euler(0, 0, 90 * s), e=0.001, ch=0.003), 0.004)]
    k += [Rod(a + [-0.014, 0, 0.215], a + [0.014, 0, 0.215], 0.014, 0.002)]
    return Union(k, 0.002)


def helmet():
    s = Ball(HEAD + [0, 0.030, -0.010], (0.124, 0.122, 0.146)).cut(Half(HEAD + [0, 0.022, 0], norm((0, 1, 0.10))), 0.004)
    k = [s, (Ball(HEAD + [0, 0.030, -0.006], (0.130, 0.128, 0.156)).both(Box(HEAD + [0, 0.026, 0], (0.5, 0.020, 0.5), 0.003, euler(6)), 0.002), 0.003)]
    for x in (0.045, -0.045):
        for z in (0.05, -0.02, -0.09):
            k.append((Box(HEAD + [x, 0.142 - (z + 0.02) ** 2 * 5, z - 0.005], (0.016, 0.014, 0.046), 0.005), 0.004))
    h = Union(k, 0.004)
    return h.cut(Ball(HEAD + [0, 0.020, -0.008], (0.114, 0.112, 0.136)))


def helmet_paint(c):
    M.painted("a4a08e", wear=0.9, primer="6a675b", dust=0.35)(c)
    q = c.P - F(HEAD)
    st = smooth(0.020, 0.018, np.abs(q[:, 0])) * (q[:, 1] > 0.045)
    c.col = mix(c.col, M.rgb("6e2418"), st * smooth(0.3, 0.42, fbm(c.P, 30, 3)))
    c.col = mix(c.col, M.rgb("17161a"), smooth(0.60, 0.80, fbm(c.P, 9, 4, off=2)) * 0.7)


def bandana():
    """Over the nose and tied behind."""
    k = [Ball(HEAD + [0, -0.045, 0.022], (0.098, 0.086, 0.110)), (Cone(HEAD + [0, -0.07, 0.03], (0, 1.545, 0.03), 0.080, 0.095, (1.0, 0.85)), 0.03), (Ring((0, 1.560, -0.020), norm((0, 1, 0.18)), 0.092, 0.026, 1.0, (1.08, 1.05)), 0.02)]
    return Union(k, 0.02).disp(lambda P: S.drape(P, 14, (0.6, 1.2, 0.6), 0.013, 5) + S.creases(P, HEAD + [0, -0.12, 0], 0.10, 2.6, 0.004, off=7), 0.014).cut(Half(HEAD + [0, -0.034, 0], (0, -1, -0.25)), 0.006)


def ends():
    return Union([tube([(-0.045, 1.52, -0.115), (-0.075, 1.42, -0.165), (-0.085, 1.27, -0.190)], [0.020, 0.028, 0.022], n=10, flat=(1.3, 0.3)), tube([(-0.02, 1.52, -0.12), (-0.04, 1.44, -0.165), (-0.055, 1.33, -0.180)], [0.018, 0.024, 0.016], n=10, flat=(1.3, 0.3))]).disp(lambda P: S.drape(P, 12, (1, 1, 1), 0.012, 1), 0.01)


def lamp():
    a = HEAD + [0.0, 0.082, 0.126]
    return Union([Box(a, (0.056, 0.040, 0.040), 0.006, euler(-14)), Ring(a + [0, 0.004, 0.024], norm((0, 0.24, 1)), 0.017, 0.004)])


def parts():
    k = H.base({"trousers": overall, "jacket": overall, "sleeve": overall, "glove": M.leather("6a4c28", dust=0.3, top=0), "boot": M.leather("2a241e", dust=0.5)}, 0.75)
    rim, glass = Q.goggles(0.034, 0.038, -0.004, 0.106)
    wire = M.metal("7f8080", rough=0.32, edge="c9c9c4", dust=0.1)
    steel = M.metal("565248", rough=0.5, dust=0.35)
    clothr = M.cloth("6a2a1f", var=0.5, fade="9a6a55", dust=0.4)
    return list(k.values()) + [
        Part("harness", harness(), tape, H.SP + ["pelvis", "thigh_l", "thigh_r"], 0.0036, 2900, soft=0.035, hide=False),
        Part("buckles", buckles(), steel, H.SP + ["pelvis"], 0.0026, 1500, soft=0.01, hide=False),
        Part("stakes", stakes(), steel, ["thigh_l", "thigh_r"], 0.0028, 1300, soft=0.001, hide=False),
        Part("holders", holders(), M.leather("3b2a1b", dust=0.4), ["thigh_l", "thigh_r"], 0.0036, 900, soft=0.001, hide=False),
        Part("cradle", cradle(), M.painted("4a4238", wear=1.0, dust=0.5), "spine_03", 0.0038, 900, hide=False),
        Part("drum", drum(), M.painted("7a3a20", wear=1.2, steel="8a8276", dust=0.35), "drum", 0.0036, 2300, hide=False),
        Part("wound", wire_wound(), wire, "drum", 0.0040, 1200, hide=False, detail=lambda P: np.abs(np.sin(P[:, 0] * 520)) * 0.002),
        Part("feed", feed(), wire, ["spine_03", "slack0"], 0.0022, 600, hide=False, soft=0.03),
        Part("coil", coil(), wire, "hand_l", 0.0022, 1700, hide=False, ao=False),
        Part("cutters", cutters(), M.metal("3c3d3e", rough=0.4, dust=0.15), "hand_r", 0.0028, 1000, hide=False, ao=False),
        Part("cutter_grips", Union([tube([FIST + [0, s * 0.026, -0.115], FIST + [0, s * 0.021, 0.035]], 0.0150) for s in (1, -1)]), M.rubber("7a2218", rough=0.6, dust=0.15), "hand_r", 0.0028, 300, hide=False, ao=False),
        Part("head", H.skull_cap(), M.cloth("26241f", var=0.3), ["neck_01", "Head"], 0.005, 500, soft=0.03),
        Part("bandana", bandana(), clothr, ["spine_03", "neck_01", "Head"], 0.0042, 1700, detail=S.weave, soft=0.04, uv=1.2),
        Part("ends", ends(), clothr, "tail_scarf", 0.0036, 420, hide=False),
        Part("helmet", helmet(), helmet_paint, "Head", 0.0034, 1700, uv=1.3, hide=False),
        Part("lamp_box", lamp(), M.metal("2e2f30", dust=0.2), "Head", 0.0026, 420, hide=False),
        Part("lamp", Rod(HEAD + [0, 0.085, 0.146], HEAD + [0, 0.0875, 0.153], 0.0155, 0.001), M.glowing("e0c08a", 2, 0.7), "Head", 0.0024, 90, hide=False),
        Part("goggle_rim", rim, M.leather("2b2118", dust=0.2), "Head", 0.0025, 900, uv=1.3),
        Part("goggles", glass, M.metal("4a1210", rough=0.08, edge="7a2a22", m=0.6, dust=0.0), "Head", 0.0025, 260, uv=1.2),
        Part("kneepad", S.kneepad(), M.rubber("1c1c1e", dust=0.5), ["thigh_l", "calf_l"], 0.0036, 600, mirror=True, soft=0.05),
    ]


# --- movement ------------------------------------------------------------------------------------------

SPR = {"slack0": (60, 4, 1.0), "tail_scarf": (50, 3.5, 1.0)}
CUT = ((0.35, 0.25, 0.90), (-0.30, -0.80, 0.35))


def body(p, drop=0.085):
    p.move("pelvis", (0, -drop, 0))
    p.turn("pelvis", y=14, x=4)
    p.spread(H.SP, x=20, y=-6)
    p.turn("Head", x=-16, y=-6)


def idle(t, p):
    """Runs a yard of wire through the fingers, tests it, snips the air."""
    L = 3.6
    w = 2 * math.pi * t / L
    b = math.sin(2 * w)
    body(p, 0.085 + 0.008 * b)
    p.move("pelvis", (-0.020 * math.sin(w), 0, 0))
    tug = keys({0: 0, 0.5: 0, 0.66: 1, 0.80: 0.2, 0.96: 1, 1.15: 0}, L)(t)
    look = keys({0: 0, 1.4: 0, 1.7: 1, 2.4: 1, 2.7: -0.8, 3.2: -0.8, 3.5: 0}, L)(t)
    p.turn("Head", x=8 * (1 - abs(look)) + 4 * tug, y=36 * look)
    H.feet(p, (0.150, -0.090), (-0.150, 0.110), 28, -8)
    H.hold(p, (0.110 + 0.05 * tug, -0.190 + 0.01 * b, 0.310), (-0.90, 0.10, 0.35), (0.10, -0.95, 0.10), pole=(-1, -0.8, -0.3), s="l")
    sn = max(0, math.sin(2 * math.pi * t / 0.3)) * keys({0: 0, 2.7: 0, 2.75: 1, 3.3: 1, 3.35: 0}, L)(t)
    H.hold(p, (-0.180 - 0.07 * tug, -0.165 + 0.01 * b, 0.300), CUT[0], CUT[1], pole=(-1, -0.8, -0.3))
    p.turn("index_01_r", z=8 * sn)
    p.turn("drum", x=-90 * tug)


T_RUN = 0.4667


def run(t, p):
    """Light on the feet, elbows in, the drum spinning."""
    w, b = H.gait(t, p, T_RUN, lean=14, crouch=0.105, twist=15, high=1.0, reach=0.95, head=-22, wide=0.075)
    sw = math.sin(w)
    H.hold(p, (0.265, -0.225 + 0.10 * -sw, 0.150 - 0.22 * sw), (-0.45, 0.35, 0.80), (0.15, -0.85, 0.30), pole=(-0.9, -0.5, -0.8), s="l")
    H.hold(p, (-0.265, -0.225 + 0.10 * sw, 0.150 + 0.22 * sw), (0.10, 0.55, 0.80), (-0.15, -0.75, 0.50), pole=(-0.9, -0.5, -0.8))
    p.turn("drum", x=-360 * t / T_RUN)


def brace(t, p):
    """The wire between both hands, pulled tight."""
    b = math.sin(2 * math.pi * t / 0.8)
    body(p, 0.13)
    H.feet(p, (0.170, -0.130), (-0.160, 0.150), 30, -10, pl=12)
    H.hold(p, (0.230 + 0.006 * b, -0.050, 0.330), (-1, 0.05, 0.1), (0.0, -0.95, 0.3), pole=(-1, -0.6, -0.2), s="l")
    H.hold(p, (-0.230 - 0.006 * b, -0.050, 0.330), (0.9, 0.15, 0.35), (0.0, -0.95, 0.3), pole=(-1, -0.6, -0.2))


def cast(t, p):
    """Down on a knee, drives the peg, draws the wire taut across: done at 0.75 s, gone by 1.2."""
    dn = keys({0: 0, 0.22: 1, 0.86: 1, 1.2: 0})(t)
    hm = keys({0: 0, 0.20: 0, 0.30: 1, 0.38: 0, 0.48: 0.9, 0.55: 0, 1.2: 0})(t)
    pull = keys({0: 0, 0.55: 0, 0.74: 1, 0.86: 0.9, 1.1: 0, 1.2: 0})(t)
    body(p, 0.085 * (1 - dn))
    p.move("pelvis", (0, -0.420 * dn, 0.02 * dn))
    p.turn("pelvis", x=10 * dn, y=-10 * pull)
    p.spread(H.SP, x=26 * dn - 14 * pull, y=-20 * pull)
    p.turn("Head", x=6 * dn - 14 * pull, y=16 * pull)
    H.A.leg(p, "l", (0.150, 0.086 + 0.05 * dn, -0.090 - 0.30 * dn), yaw=28 - 18 * dn, pitch=62 * dn, toe=-56 * dn, knee=(0.35, -0.2 * dn, 1))
    H.A.leg(p, "r", (-0.150, 0.086, 0.110 + 0.16 * dn), yaw=-8, knee=(-0.35, 0, 1))
    ch = p.at("spine_03")
    peg = np.array([0.050, 0.210, 0.50])
    l0, r0 = ch + [0.110, -0.190, 0.310], ch + [-0.180, -0.165, 0.300]
    lq = l0 * (1 - dn) + (peg + [0.02, 0.05, 0]) * dn + np.array([0.34, 0.20, -0.22]) * pull
    rq = r0 * (1 - dn) + (peg + [-0.08, 0.12 + 0.30 * hm, -0.04 - 0.10 * hm]) * dn * (1 - pull) + (ch + [-0.28, -0.22, 0.16]) * dn * pull
    H.hold(p, lq, (-0.9, 0.1, 0.35), (0.1, -0.95, 0.1), pole=(-1, -0.5, -0.4), s="l", chest=False)
    H.hold(p, rq, norm((0.35, 0.25 + 0.5 * hm, 0.9)), norm((-0.3, -0.8, 0.35 + 0.4 * hm)), pole=(-1, -0.2, -0.4), chest=False)
    p.turn("drum", x=-420 * keys({0: 0, 0.55: 0, 0.8: 1, 1.2: 1})(t))


def hit(t, p):
    k = keys({0: 0, 0.06: 1, 0.16: 0.7, 0.36: 0.15, 0.55: 0})(t)
    late = keys({0: 0, 0.04: 0, 0.13: 1, 0.28: 0.3, 0.55: 0})(t)
    body(p)
    H.jolt(p, k, late)
    H.feet(p, (0.150, -0.090 - 0.12 * late, 0.04 * late), (-0.150, 0.110), 28, -8)
    H.hold(p, (0.110 + 0.10 * k, -0.190 + 0.16 * k, 0.310 - 0.06 * k), (-0.90, 0.10, 0.35), (0.10, -0.95, 0.10), pole=(-1, -0.8, -0.3), s="l")
    H.hold(p, (-0.180 - 0.10 * k, -0.165 + 0.14 * k, 0.300), CUT[0], CUT[1], pole=(-1, -0.8, -0.3))


def death(t, p):
    H.fall_front(t, p, -1, (0.42, 0.16), (-0.32, 0.42), CUT)
    p.turn("drum", x=-300 * H.A.smooth01(t / 1.5))


def clips(sk):
    return [Clip("Rigger_Idle", sk, 3.6, idle, loop=True, springs=SPR), Clip("Rigger_Run", sk, T_RUN, run, loop=True, springs=SPR), Clip("Rigger_Brace", sk, 0.8, brace, loop=True, springs=SPR), Clip("Rigger_Cast", sk, 1.2, cast, springs=SPR),
            Clip("Rigger_HitReact", sk, 0.55, hit, springs=SPR), Clip("Rigger_Death", sk, 1.8, death)]
