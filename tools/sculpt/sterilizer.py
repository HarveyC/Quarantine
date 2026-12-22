"""The Sterilizer: contracted to burn the colony clean, and not particular. A foundry suit skinned in
silver, a gold window, a sphere of fuel under pressure and a lance as long as a man's reach."""
import math

import numpy as np

import company as V
import hazmat as Z
import paint as M
import people as H
import soldier as S
from anim import Clip, keys
from build import Part
from people import ELB, FIST, HEAD, HIP, KNE, SHO, WRI
from sdf import Ball, Box, Cone, F, Half, Plate, Ring, Rod, Union, euler, fbm, mix, noise, norm, ridge, smooth, tube

TANK = np.array([0, 1.330, -0.285])
HOOD = HEAD + [0, 0.012, 0.0]


def skeleton():
    return H.skeleton(extra=[("lance", "hand_r", FIST, FIST + [0, 0, 0.3]), ("muzzle", "lance", FIST + [0, 0, 0.92], FIST + [0, 0, 1.0]), ("hose0", "spine_03", (-0.17, 1.06, -0.24), (-0.27, 0.86, -0.10)), ("bib", "spine_03", (0, 1.44, 0.10), (0, 1.20, 0.17))])


def crinkle(P):
    """Foil that has been folded and stood in."""
    a = np.abs(noise(P, 26, (1, 0.7, 1)) - 0.5) + 0.6 * np.abs(noise(P, 55, off=3) - 0.5)
    return smooth(0.10, 0.0, a) * 0.0022 + (fbm(P, 16, 2, off=6) - 0.5) * 0.004


def foil(scorch=1.0):
    """Aluminised cloth: bright on the folds, black where the fire has licked it."""
    base = M.metal("8d8f8e", rough=0.36, edge="dcdcd4", m=0.72, dust=0.12)

    def f(c):
        base(c)
        P = c.P
        n = fbm(P, 11, 4, off=2)
        c.col = (c.col * (0.78 + 0.5 * n)[:, None]).astype(F)
        c.rough = np.clip(c.rough + 0.25 * (n - 0.4), 0.2, 0.8).astype(F)
        s = smooth(0.50, 0.78, fbm(P, 6, 4, off=9) + 0.26 * smooth(0.75, 0.05, P[:, 1])) * scorch
        c.col = mix(c.col, M.rgb("141210"), s * 0.85)
        c.col = mix(c.col, M.rgb("6b4a2a"), smooth(0.25, 0.5, s) * smooth(0.9, 0.5, s) * 0.35)
        c.rough = mix(c.rough, 0.85, s)
    return f


def shape(g=0.0):
    return Union([Ball(HOOD + [0, 0.026, -0.004], (0.146 + g, 0.158 + g, 0.158 + g)), (Box(HOOD + [0, -0.020, 0.010], (0.255 + 2 * g, 0.200 + 2 * g, 0.270 + 2 * g), 0.090), 0.05), (Cone(HOOD + [0, -0.08, -0.005], (0, 1.500, -0.026), 0.140 + g, 0.215 + g, (1.10, 0.86)), 0.06)], 0.04)


def hood():
    """One piece from the crown to a yoke that lies over the shoulders."""
    h = shape().disp(lambda P: S.creases(P, (0, 1.545, 0), 0.09, 2.0, 0.010, off=4) + S.drape(P, 9, (1, 0.6, 1), 0.007, 7), 0.018).cut(Half((0, 1.440, 0), norm((0, 1, 0.10))), 0.006)
    return h.cut(window_shape(0.012, 0.3), 0.003)


def window_shape(g=0.0, t=0.012):
    w, h = 0.108 + g, 0.056 + g
    return Plate([(-w, -h * 0.72), (-w * 0.78, -h), (w * 0.78, -h), (w, -h * 0.72), (w, h * 0.8), (w * 0.86, h), (-w * 0.86, h), (-w, h * 0.8)], t, HOOD + [0, 0.010, 0.158], None, e=0.003, bend_x=0.165)


def frame_():
    k = [window_shape(0.018, 0.030).cut(window_shape(-0.002, 0.2), 0.001)]
    for x in (1, -1):
        k += [Box(HOOD + [x * 0.128, 0.010, 0.070], (0.018, 0.080, 0.024), 0.004, euler(0, x * 50))]
    m = HOOD + [0, -0.098, 0.135]
    k += [Box(m, (0.092, 0.048, 0.060), 0.010, euler(16), ch=0.010)] + [Box(m + [0, 0.012 - 0.012 * i, 0.032 - 0.0035 * i], (0.066, 0.0045, 0.010), 0.001, euler(16)) for i in range(3)]
    return Union(k)


def gold(c):
    """A mirror with somebody else's fire in it."""
    q = c.P - F(HOOD)
    n = fbm(c.P, 12, 3)
    h = smooth(-0.05, 0.06, q[:, 1] + (n - 0.5) * 0.02)
    c.col = mix(M.rgb("4a2a0c"), M.rgb("c08a34"), h).astype(F)
    c.col = mix(c.col, M.rgb("e8cf94"), smooth(0.020, 0.036, q[:, 1] + q[:, 0] * 0.2) * smooth(0.054, 0.044, q[:, 1] + q[:, 0] * 0.2) * 0.7)
    c.metal[:] = 0.75
    c.rough[:] = 0.10
    c.glow[:, 2] = 0.05 + 0.10 * smooth(-0.01, -0.05, q[:, 1])


def bib():
    """The hood's tongue, down over the breast, with the company's name on it."""
    return Plate([(-0.110, 0.10), (0.110, 0.10), (0.092, -0.115), (0.060, -0.145), (-0.060, -0.145), (-0.092, -0.115)], 0.012, (0, 1.345, 0.150), euler(-6), e=0.004, rc=0.012, bend_x=0.22)


def bib_paint(c):
    V.shell(lambda P: V.mark((0.0, 1.345), 0.036)(P), wear=0.6, dust=0.2)(c)


def tank():
    k = [Ball(TANK, 0.168), Ring(TANK, (0, 1, 0), 0.169, 0.007, 2.4), Rod(TANK + [0, 0.150, 0], TANK + [0, 0.200, 0], 0.034, 0.004), Ring(TANK + [0, 0.205, 0], (0, 1, 0), 0.046, 0.007)]
    k += [Box(TANK + [0, 0.205, 0], (0.088, 0.007, 0.012), 0.001), Box(TANK + [0, 0.205, 0], (0.012, 0.007, 0.088), 0.001)]
    return Union(k, 0.003)


def tank_paint(c):
    V.shell(None, "b0aa9c", wear=0.8, dust=0.3)(c)
    q = c.P - F(TANK)
    a = np.arctan2(q[:, 0], -q[:, 2]) * 0.168
    band = smooth(0.030, 0.028, np.abs(q[:, 1] + 0.075))
    u = (a + q[:, 1]) / 0.050 % 1.0
    c.col = mix(c.col, mix(np.tile(M.rgb(V.COPPER), (len(u), 1)).astype(F), M.rgb("1c1c1d"), smooth(0.47, 0.50, u) * smooth(1.0, 0.97, u)), band)
    fl = smooth(0.030, 0.026, np.abs(a) + 0.55 * np.abs(q[:, 1] - 0.060))
    c.col = mix(c.col, M.rgb("1c1c1d"), fl)
    M.finish(c, 0.1)


def cradle():
    k = [Box(TANK + [0, -0.010, 0.135], (0.260, 0.340, 0.030), 0.008, ch=0.010), Ring(TANK + [0, -0.115, 0], (0, 1, 0), 0.135, 0.012)]
    for s in (1, -1):
        k += [Rod(TANK + [s * 0.115, -0.16, 0.125], TANK + [s * 0.115, -0.115, -0.05], 0.012, 0.002), Rod(TANK + [s * 0.166, -0.13, 0.110], TANK + [s * 0.166, 0.150, 0.110], 0.034, 0.012), Ring(TANK + [s * 0.166, 0.09, 0.110], (0, 1, 0), 0.034, 0.004, 2.0)]
        k += [tube([TANK + [s * 0.166, 0.150, 0.110], TANK + [s * 0.150, 0.215, 0.07], TANK + [s * 0.035, 0.180, 0.0]], 0.0085, n=10)]
    return Union(k)


def harness():
    k = []
    for s in (1, -1):
        k.append(H.strap([(s * 0.130, 1.050, 0.155), (s * 0.150, 1.22, 0.150), (s * 0.158, 1.40, 0.112), (s * 0.155, 1.49, 0.0), (s * 0.130, 1.42, -0.13)], 0.020, 0.42, 22))
    k += [Ring((0, 1.045, -0.010), (0, 1, 0), 0.178, 0.013, 2.6, (1.10, 0.92)), Box((0, 1.045, 0.164), (0.076, 0.056, 0.020), 0.005, ch=0.007)]
    return Union(k)


def hose():
    t = tube([TANK + [-0.10, -0.15, 0.03], (-0.17, 1.06, -0.24), (-0.29, 0.93, -0.16), (-0.270, 0.86, -0.08)], 0.0165, n=24)
    return t.disp(lambda P: (np.sin(P[:, 1] * 330 + P[:, 0] * 200) * 0.0016).astype(F), 0.002)


def lance():
    a = FIST
    k = [Rod(a + [0, 0.0, -0.16], a + [0, 0, 0.80], 0.0140, 0.003), Rod(a + [0, 0, 0.42], a + [0, 0, 0.78], 0.0300, 0.004)]
    k += [Rod(a + [0, 0, 0.76], a + [0, 0, 0.90], 0.0240, 0.003, 0.0420).cut(Rod(a + [0, 0, 0.80], a + [0, 0, 0.95], 0.018, 0.002, 0.036), 0.001)]
    k += [Ring(a + [0, 0, 0.45 + 0.045 * i], (0, 0, 1), 0.0300, 0.0045) for i in range(7)]
    k += [Rod(a + [0, -0.045, 0.40], a + [0, -0.045, 0.875], 0.0065, 0.001), Rod(a + [0, -0.045, 0.86], a + [0, -0.034, 0.905], 0.0100, 0.002)]
    k += [Box(a + [0, 0.0, -0.170], (0.060, 0.080, 0.110), 0.010, ch=0.012), Box(a + [0, -0.040, 0.10], (0.018, 0.030, 0.060), 0.004), Box(a + [0, 0, 0.385], (0.056, 0.072, 0.060), 0.007, ch=0.008)]
    k += [Rod(a + [0, 0.036, 0.385], a + [0, 0.062, 0.385], 0.020, 0.003)]
    return Union(k)


def lance_paint(c):
    V.shell(lambda P: V.line(P[:, 2] - FIST[2] - 0.385, 0.012), wear=0.7)(c)
    z = c.P[:, 2] - FIST[2]
    h = smooth(0.62, 0.88, z)
    c.col = mix(c.col, mix(np.tile(M.rgb("5a4a6a"), (len(z), 1)), M.rgb("8a6236"), smooth(0.70, 0.84, z)).astype(F), h * 0.75)
    c.col = mix(c.col, M.rgb("0e0c0b"), smooth(0.84, 0.90, z) * 0.8)


def grips():
    a = FIST
    return Union([Rod(a - [0, 0, 0.080], a + [0, 0, 0.080], 0.0190, 0.003), Rod(a + [0, 0, 0.18], a + [0, 0, 0.345], 0.0200, 0.003)]).disp(lambda P: (np.sin(P[:, 2] * 480) * 0.0012).astype(F), 0.002)


def feed():
    """The hose's other end, on the lance."""
    return tube([FIST + [0, -0.02, -0.22], FIST + [0, -0.05, -0.31], FIST + [-0.01, -0.13, -0.38]], 0.0165, n=10)


def parts():
    mitt = M.leather("5d5a54", rough=0.6, dust=0.15)
    k = H.base({"glove": mitt}, 0.8, ("glove",))
    sole = M.rubber("1c1b1b", dust=0.4)
    k["glove"].node = k["glove"].node.grow(0.004)
    return list(k.values()) + [
        Part("suit", Z.suit(), foil(), ["pelvis", "spine_01", "spine_02", "spine_03", "thigh_l", "thigh_r", "calf_l", "calf_r"], 0.0062, 5200, detail=crinkle, soft=0.05),
        Part("sleeve", Z.sleeve(), foil(), ["spine_03", "clavicle_l", "upperarm_l", "lowerarm_l"], 0.0052, 1900, mirror=True, detail=crinkle, soft=0.035),
        Part("cuffs", Z.cuffs(), sole, "lowerarm_l", 0.0040, 700, mirror=True),
        Part("boots", Z.boot(), sole, ["calf_l", "foot_l", "ball_l"], 0.0050, 1400, mirror=True, soft=0.03),
        Part("hood", hood(), foil(0.5), ["spine_03", "neck_01", "Head", "clavicle_l", "clavicle_r"], 0.0050, 3000, detail=crinkle, soft=0.05, uv=1.2),
        Part("frame", frame_(), V.shell(), "Head", 0.0030, 1400, uv=1.2, hide=False),
        Part("window", window_shape(0.002, 0.008), gold, "Head", 0.0028, 420, uv=1.4, hide=False),
        Part("bib", bib(), bib_paint, "bib", 0.0036, 500, uv=1.2, hide=False),
        Part("harness", harness(), M.leather("232221", dust=0.2), H.SP, 0.0038, 1600, soft=0.03, hide=False),
        Part("tank", tank(), tank_paint, "spine_03", 0.0040, 2300, uv=1.2, hide=False),
        Part("cradle", cradle(), V.shell(), "spine_03", 0.0038, 1700, hide=False),
        Part("hose", hose(), M.rubber("1f1f20", dust=0.2), ["spine_03", "hose0"], 0.0036, 900, soft=0.06, hide=False),
        Part("lance", lance(), lance_paint, "lance", 0.0032, 2600, hide=False, uv=1.1, ao=False),
        Part("grips", grips(), M.rubber("1a1a1b", rough=0.7, dust=0.1), "lance", 0.0030, 500, hide=False, ao=False),
        Part("feed", feed(), M.rubber("1f1f20", dust=0.2), "lance", 0.0034, 260, hide=False, ao=False),
        Part("pilot", Union([Cone(FIST + [0, -0.033, 0.902], FIST + [0, -0.024, 0.965], 0.0105, 0.0025)]), M.glowing("ffb45a", 2, 0.95), "lance", 0.0022, 100, hide=False, ao=False, uv=0.7),
    ]


# --- movement ------------------------------------------------------------------------------------------

SPR = {"hose0": (60, 4, 1.0), "bib": (90, 7, 0.5)}
LOW = ((0.34, -0.36, 0.87), (0.80, 0.52, -0.10))
MID = ((0.10, 0.02, 0.99), (0.93, 0.36, -0.10))


def body(p, drop=0.055):
    p.move("pelvis", (0, -drop, 0))
    p.turn("pelvis", y=-14, x=2)
    p.spread(H.SP, x=13, y=4)
    p.turn("Head", x=-6, y=8)


def two(p, q, a, k=None):
    H.hold(p, q, a[0], a[1], pole=(-1, -0.4, -0.7))
    H.second(p, "lance", 0.26, a[0])


def idle(t, p):
    """Swings the pilot flame slowly over the floor, looking for something it missed."""
    L = 5.4
    w = 2 * math.pi * t / L
    b = math.sin(2 * w)
    body(p, 0.055 + 0.006 * b)
    s = math.sin(w)
    p.move("pelvis", (0.020 * s, 0, 0))
    p.spread(H.SP, y=8 * s, x=1.5 * b)
    p.turn("Head", x=10, y=12 * s)
    H.feet(p, (0.165, 0.080), (-0.165, -0.110), 12, -30)
    two(p, (-0.155, -0.255 + 0.006 * b, 0.140), (norm((0.30 + 0.14 * s, -0.36, 0.87)), LOW[1]))


T_RUN = 0.60


def run(t, p):
    """All that rubber: a heavy, rolling trot."""
    w, b = H.gait(t, p, T_RUN, lean=11, crouch=0.080, twist=9, high=0.78, bob=0.036, wide=0.120, head=-12, roll=7)
    sw = math.sin(w)
    two(p, (-0.150, -0.240 + 0.02 * b, 0.140), (norm((0.42 + 0.05 * sw, 0.10 + 0.06 * b, 0.90)), (0.85, 0.40, -0.35)))


def brace(t, p):
    b = math.sin(2 * math.pi * t / 0.9)
    body(p, 0.110)
    H.feet(p, (0.180, 0.190), (-0.180, -0.200), 8, -38)
    p.spread(H.SP, x=5)
    two(p, (-0.150, -0.180 + 0.004 * b, 0.170), MID)


def cast(t, p):
    """Opens the valve: plants, levels the lance, and lets everyone see where."""
    k = keys({0: 0, 0.24: 1, 0.85: 1, 1.2: 0})(t)
    v = keys({0: 0, 0.30: 0, 0.38: 1, 0.50: 0, 1.2: 0})(t)
    body(p, 0.055 + 0.055 * k)
    H.feet(p, (0.165, 0.080 + 0.11 * k), (-0.165, -0.110 - 0.09 * k), 10, -34)
    p.spread(H.SP, x=5 * k - 5 * v)
    q = np.array([-0.155, -0.255, 0.140]) * (1 - k) + np.array([-0.150, -0.180, 0.170 - 0.04 * v]) * k
    two(p, q, (norm(np.array([0.30, -0.36, 0.87]) * (1 - k) + np.array(MID[0]) * k), norm(np.array(LOW[1]) * (1 - k) + np.array(MID[1]) * k)))


def attack(t, p):
    """Fire from the first instant: leans into it and sweeps left to right across the cone."""
    on = keys({0: 0.75, 0.08: 1, 0.90: 1, 1.25: 0})(t)
    s = keys({0: -0.6, 0.15: -1, 0.80: 1, 0.95: 0.8, 1.25: 0})(t)
    j = 0.006 * math.sin(t * 95) * on
    body(p, 0.055 + 0.075 * on)
    H.feet(p, (0.165, 0.080 + 0.13 * on), (-0.165, -0.110 - 0.11 * on), 8, -38)
    p.spread(H.SP, x=8 * on, y=-20 * s)
    p.turn("Head", y=-6 * s, x=-4 * on)
    d = norm(np.array([0.30, -0.36, 0.87]) * (1 - on) + np.array([0.08 - 0.32 * s, -0.04, 0.95]) * on)
    two(p, np.array([-0.155, -0.255, 0.140]) * (1 - on) + np.array([-0.140, -0.180 + j, 0.180 + j]) * on, (d, norm(np.array(LOW[1]) * (1 - on) + np.array(MID[1]) * on)))


def hit(t, p):
    k = keys({0: 0, 0.07: 1, 0.20: 0.7, 0.42: 0.15, 0.55: 0})(t)
    late = keys({0: 0, 0.05: 0, 0.15: 1, 0.30: 0.3, 0.55: 0})(t)
    body(p)
    H.jolt(p, k * 0.8, late * 0.8)
    H.feet(p, (0.165, 0.080), (-0.165, -0.110 - 0.12 * late, 0.04 * math.sin(math.pi * late)), 12, -30)
    two(p, (-0.155, -0.255 + 0.09 * k, 0.140 - 0.03 * k), (norm((0.30 + 0.2 * k, -0.36 + 0.5 * k, 0.87)), LOW[1]))


def death(t, p):
    H.fall_front(t, p, -1, (0.34, 0.34), (-0.34, 0.30), LOW)


def clips(sk):
    return [Clip("Sterilizer_Idle", sk, 5.4, idle, loop=True, springs=SPR), Clip("Sterilizer_Run", sk, T_RUN, run, loop=True, springs=SPR), Clip("Sterilizer_Brace", sk, 0.9, brace, loop=True, springs=SPR), Clip("Sterilizer_Cast", sk, 1.2, cast, springs=SPR), Clip("Sterilizer_Attack", sk, 1.25, attack, springs=SPR),
            Clip("Sterilizer_HitReact", sk, 0.55, hit, springs=SPR), Clip("Sterilizer_Death", sk, 1.8, death, springs=SPR)]
