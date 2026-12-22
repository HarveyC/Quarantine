"""The Handler: watches from the back and chooses who goes home. A long pale coat that has never been
rained on, a slate in the crook of one arm, a pointer in the other hand, and on the belt the tags of
everybody chosen so far."""
import math

import numpy as np

import company as V
import paint as M
import people as H
import soldier as S
import squad as Q
from anim import Clip, keys
from build import Part
from people import ELB, FIST, FIST_L, HEAD, HIP, SHO, WRI
from sdf import Ball, Box, Cone, F, Half, Plate, Ring, Rod, Union, euler, fbm, mix, noise, norm, smooth, tube

SL = FIST_L + [0.0, 0.0, 0.0]


def skeleton():
    return H.skeleton(tails=True, extra=[("slate", "hand_l", SL, SL + [0, 0, 0.1]), ("pointer", "hand_r", FIST, FIST + [0, 0, 0.1]), ("tags", "pelvis", (0.150, 0.985, 0.070), (0.165, 0.80, 0.075))])


def coat_paint(c):
    """Pale and pressed, graphite inside the collar and down the storm flap, a copper edge to the hem."""
    P = c.P
    V.cloth(None)(c)
    flap = V.line(np.abs(P[:, 0]) - 0.048 - 0.05 * smooth(1.0, 0.5, P[:, 1]), 0.0035) * (P[:, 2] > 0.02) * (P[:, 1] < 1.44)
    c.col = mix(c.col, M.rgb(V.COPPER), flap * 0.9)
    yoke = smooth(1.395, 1.401, P[:, 1] - 0.10 * np.abs(P[:, 0]))
    c.col = mix(c.col, M.rgb("34363a") * (0.85 + 0.3 * fbm(P, 40, 2))[:, None], yoke)
    c.col = mix(c.col, M.rgb(V.COPPER), V.line(P[:, 1] - 0.10 * np.abs(P[:, 0]) - 1.394, 0.0028) * 0.9)
    back = V.mark((0.0, 1.27), 0.050, side=-1)(P) * (P[:, 2] < -0.03)
    c.col = mix(c.col, M.rgb("34363a"), back * 0.95)
    M.finish(c, 0.10)


def sleeve():
    k = [Cone(SHO + [-0.045, 0.0, 0], ELB, 0.082, 0.060), (Ball(SHO + [0.000, 0.004, 0], (0.084, 0.080, 0.084)), 0.03), (Cone(ELB, WRI + [-0.040, 0, 0], 0.060, 0.054), 0.03), (Ring(WRI + [-0.050, 0, 0], (1, 0, 0), 0.052, 0.008, 2.4), 0.004)]
    return Union(k, 0.03).disp(lambda P: S.creases(P, ELB, 0.12, 2.0, 0.005, 0, 2) + S.creases(P, SHO + [0.07, 0, 0], 0.09, 1.6, 0.005, 0, 5), 0.014)


def coat():
    return H.coat(0.44, 0.030, 0.250, collar=False, tear=2.0, off=6.0, rag=0.0)


def tall_collar():
    """Stands up round the jaw, open at the throat."""
    s = Cone((0, 1.480, -0.026), (0, 1.605, -0.040), 0.118, 0.122, (1.10, 1.02)).shell(-0.011, 0)
    return s.cut(Plate([(-0.030, -0.10), (0.030, -0.10), (0.085, 0.12), (-0.085, 0.12)], 0.30, (0, 1.545, 0.14), None, e=0.004), 0.004).disp(lambda P: S.drape(P, 9, (1, 0.4, 1), 0.005, 3), 0.004)


def belt():
    k = [Ring((0, 1.045, -0.018), (0, 1, 0), 0.176, 0.013, 2.4, (1.10, 0.92)), Box((0, 1.045, 0.150), (0.060, 0.044, 0.016), 0.004, ch=0.006)]
    k += [Box((-0.150, 1.010, 0.062), (0.030, 0.100, 0.080), 0.010, euler(0, 12), ch=0.006)]
    return Union(k)


def tags():
    """One for each. There are a lot."""
    k = [Ring((0.156, 0.985, 0.075), (0.2, 0, 1), 0.024, 0.0038)]
    for i in range(9):
        a = -0.55 + 0.14 * i
        L = 0.075 + 0.022 * (i % 3) + 0.018 * (i % 2)
        c = np.array([0.156, 0.970, 0.075 + 0.006 * (i - 4)])
        d = euler(0, 0, 0) @ np.array([0.5 * math.sin(a), -math.cos(a), 0.55 * math.sin(a)])
        k += [tube([c, c + d * L], 0.0022, n=4), Box(c + d * (L + 0.026), (0.030, 0.052, 0.0045), 0.002, euler(i * 11 - 40, 70 + i * 9, math.degrees(a) * 0.5), ch=0.006)]
    return Union(k)


def slate():
    """A tablet with a clip, held flat along the forearm."""
    c = SL + [0.02, 0.018, 0.045]
    k = [Box(c, (0.200, 0.014, 0.270), 0.006, ch=0.012), Box(c + [0, 0.004, -0.128], (0.120, 0.022, 0.026), 0.004)]
    for x in (1, -1):
        for z in (1, -1):
            k.append(Box(c + [x * 0.092, 0, z * 0.127], (0.030, 0.021, 0.030), 0.005))
    return Union(k).cut(Box(c + [0, 0.012, 0.010], (0.166, 0.014, 0.210), 0.003), 0.001)


def screen(c):
    """A page of names, most of them struck out."""
    q = c.P - F(SL + [0.02, 0.018, 0.045])
    c.col[:] = M.rgb("15140f")
    c.rough[:] = 0.12
    row = (q[:, 2] + 0.10) / 0.017
    r = row % 1.0
    n = np.floor(row)
    L = 0.055 + 0.07 * ((np.sin(n * 12.99) * 43758.5) % 1.0)
    on = smooth(0.16, 0.10, np.abs(r - 0.5)) * (q[:, 0] > -0.070) * (q[:, 0] < -0.070 + L)
    on = np.maximum(on, smooth(0.40, 0.34, np.abs(r - 0.5)) * (np.abs(q[:, 0] - 0.068) < 0.006))
    c.glow[:, 2] = 0.05 + on * 0.38
    c.col = mix(c.col, M.rgb("a07038"), on)


def pointer():
    """A designator no bigger than a torch."""
    a = FIST
    k = [Rod(a - [0, 0, 0.060], a + [0, 0, 0.075], 0.0155, 0.004), Rod(a + [0, 0, 0.070], a + [0, 0, 0.128], 0.0215, 0.004), Box(a + [0, 0.020, 0.045], (0.012, 0.012, 0.040), 0.003), Ring(a + [0, 0, 0.128], (0, 0, 1), 0.0175, 0.0035)]
    k += [Ring(a + [0, 0, 0.082 + 0.012 * i], (0, 0, 1), 0.0215, 0.0022) for i in range(3)]
    return Union(k)


def mask():
    """No oval for this one: a narrow blank face with a single tall lens, set off centre."""
    s = Union([Ball(HEAD + [0, 0.004, 0.010], (0.088, 0.134, 0.116)), (Ball(HEAD + [0, -0.072, 0.045], (0.056, 0.058, 0.064)), 0.04), (Cone(HEAD + [0, 0.060, 0.095], HEAD + [0, -0.085, 0.108], 0.020, 0.014), 0.03)], 0.03)
    s = s.both(Half(HEAD + [0, 0, 0.006], (0, 0, -1)), 0.004)
    a, d = HEAD + [-0.034, 0.012, 0.106], norm((-0.24, 0.02, 1))
    s = s.cut(Rod(a - d * 0.02, a + d * 0.06, 0.026, 0.001), 0.002)
    k = [s, Rod(a - d * 0.030, a + d * 0.024, 0.032, 0.004).cut(Rod(a, a + d * 0.06, 0.0245, 0.001), 0.001), Ring(a + d * 0.024, d, 0.0275, 0.0035)]
    k += [Box(HEAD + [0.036, 0.012, 0.112], (0.040, 0.0050, 0.012), 0.001, euler(0, 16))]       # the other eye: a shut line
    k += [Box(HEAD + [0, -0.072 - 0.010 * i, 0.105], (0.034 - 0.005 * i, 0.0040, 0.010), 0.001) for i in range(3)]
    return Union(k, 0.002)


def mask_paint(c):
    M.painted("b9b4a8", wear=0.15, steel="8f8b84", rough=0.30, dust=0.10, streaks=0.3)(c)
    q = c.P - F(HEAD)
    c.col = mix(c.col, M.rgb("222326"), smooth(0.0045, 0.0030, np.abs(q[:, 1] - 0.012)) * (q[:, 0] > 0.014) * (q[:, 0] < 0.062) * (q[:, 2] > 0.06))
    c.col = mix(c.col, M.rgb(V.COPPER), V.line(q[:, 0] - 0.0, 0.0030) * (q[:, 1] > 0.05))
    c.col = mix(c.col, c.col * F([0.35, 0.33, 0.32]), np.clip(c.cavity, 0, 1) * 0.9)


def lens():
    a, d = HEAD + [-0.034, 0.012, 0.106], norm((-0.24, 0.02, 1))
    return Rod(a - d * 0.006, a + d * 0.008, 0.0245, 0.003)


def lens_paint(c):
    a = F(HEAD + [-0.034, 0.012, 0.114])
    r = np.linalg.norm((c.P - a) * F([1, 1, 0.3]), axis=1)
    c.col = mix(M.rgb("3b2413"), M.rgb("0c0a09"), smooth(0.006, 0.020, r)).astype(F)
    c.rough[:] = 0.05
    c.glow[:, 2] = smooth(0.0065, 0.0040, r) * 0.55 + V.line(r - 0.017, 0.0010, 0.0008) * 0.22


def headset():
    """A band over the hood, one earpiece, two thin aerials."""
    k = [Ring(HEAD + [0, 0.012, -0.016], norm((0, 0.0, 1)), 0.112, 0.0085, 1.8, (0.98, 1.16)).cut(Half(HEAD + [0, 0, 0], (0, 1, 0)), 0.002)]
    a = HEAD + [0.112, 0.004, -0.014]
    k += [Rod(a - [0.016, 0, 0], a + [0.020, 0, 0], 0.034, 0.006), Ring(a + [0.021, 0, 0], (1, 0, 0), 0.024, 0.0032), Rod(HEAD + [-0.122, 0.004, -0.014], HEAD + [-0.096, 0.004, -0.014], 0.026, 0.005)]
    for z, L in ((-0.006, 0.23), (-0.030, 0.16)):
        k += [Rod(a + [0.008, 0.02, z], a + [0.020, L, z - 0.03], 0.0032, 0.001), Rod(a + [0.008, 0.02, z], a + [0.011, 0.055, z - 0.005], 0.0060, 0.001)]
    return Union(k)


def parts():
    k = V.kit(0.7)
    Q.drop(k, "vest", "helmet", "visor", "pad", "knee", "belt", "collar", "sleeve", "guard")
    dark = V.cloth(None, "34363a")
    k["trousers"].mat = dark
    k["trousers"].node = k["trousers"].node.disp(lambda P: (-0.030 * smooth(0.09, 0.15, np.abs(P[:, 0])) * smooth(0.44, 0.58, P[:, 1])).astype(F), 0.030)
    k["jacket"].mat = dark
    co, co_in = coat()
    arm = ["spine_03", "clavicle_l", "upperarm_l", "lowerarm_l"]
    black = M.rubber("1a1b1d", rough=0.6, dust=0.1)
    return list(k.values()) + [
        Part("coat_sleeve", sleeve(), V.cloth(lambda P: smooth(1.38, 1.386, P[:, 1] * 0 + 1.38 + 0.05 * (SHO[0] + 0.030 - np.abs(P[:, 0])))), arm, 0.0052, 1500, mirror=True, detail=S.weave, soft=0.03, hide=False),
        Part("coat", co, coat_paint, ["spine_02", "spine_03", "pelvis", "clavicle_l", "clavicle_r"] + H.TAIL_BONES, 0.0060, 5200, detail=S.weave, soft=0.045, hide=False, drop=co_in, uv=1.1),
        Part("tall_collar", tall_collar(), dark, ["spine_03", "neck_01"], 0.0044, 900, soft=0.03, hide=False),
        Part("belt", belt(), black, "spine_01", 0.0036, 900, hide=False),
        Part("tags", tags(), M.metal("8f8c84", rough=0.3, edge="d8d4c8", dust=0.05), "tags", 0.0024, 1500, hide=False),
        Part("mask", mask(), mask_paint, "Head", 0.0028, 2100, uv=1.6),
        Part("lens", lens(), lens_paint, "Head", 0.0022, 200, uv=1.8, hide=False),
        Part("headset", headset(), V.shell(), "Head", 0.0028, 1300, hide=False),
        Part("slate", slate(), V.shell(), "slate", 0.0032, 800, hide=False),
        Part("screen", Box(SL + [0.02, 0.0225, 0.055], (0.164, 0.004, 0.208), 0.001), screen, "slate", 0.0032, 120, hide=False, uv=1.8),
        Part("pointer", pointer(), V.shell(lambda P: V.line(P[:, 2] - FIST[2] - 0.066, 0.004)), "pointer", 0.0024, 800, hide=False),
        Part("beam", Rod(FIST + [0, 0, 0.118], FIST + [0, 0, 0.126], 0.0165, 0.001), M.glowing("c0402a", 2, 0.7), "pointer", 0.0024, 90, hide=False),
    ]


# --- movement ------------------------------------------------------------------------------------------

SPR = dict(H.TAIL_SPR)
SPR.update({"tags": (70, 4, 1.0), "tail0": (90, 8, 0.4), "tail1": (90, 8, 0.4), "tail4": (90, 8, 0.4), "tail5": (90, 8, 0.4)})
SLATE = ((0.20, 0.45, 0.86), (0.85, -0.50, 0.10))


def body(p, drop=0.022):
    """Upright. Nobody who matters has ever made this one hurry."""
    p.move("pelvis", (0, -drop, 0))
    p.turn("pelvis", y=8)
    p.spread(H.SP, x=-2, y=-4)
    p.turn("Head", x=6)


def slate_hand(p, d=(0, 0, 0)):
    """Fist closed on the slate's edge, its face to the wearer's."""
    H.hold(p, np.array([0.105, -0.190, 0.290]) + d, (-0.62, 0.42, 0.66), (0.62, -0.30, 0.72), pole=(-1, -0.9, -0.3), s="l")


def idle(t, p):
    """Reads. Marks a line. Looks up at somebody for exactly as long as it takes."""
    L = 6.0
    w = 2 * math.pi * t / L
    b = math.sin(2 * w)
    body(p, 0.022 + 0.004 * b)
    p.spread(H.SP, x=1.2 * b)
    up = keys({0: 0, 2.6: 0, 3.0: 1, 4.9: 1, 5.4: 0}, L)(t)
    mk = keys({0: 0, 0.6: 0, 0.95: 1, 1.9: 1, 2.3: 0}, L)(t)
    p.turn("Head", x=20 * (1 - up) - 4 * up, y=16 * (1 - up) - 20 * up, z=-12 * keys({0: 0, 3.5: 0, 3.8: 1, 4.7: 1, 5.1: 0}, L)(t))
    H.feet(p, (0.095, 0.030), (-0.100, -0.030), 14, -18)
    slate_hand(p, (0, 0.004 * b - 0.03 * up, 0))
    sw = 0.030 * math.sin(2 * math.pi * t / 0.45) * mk
    q = np.array([-0.255, -0.400, 0.060]) * (1 - mk) + np.array([-0.070 + sw, -0.110, 0.330]) * mk
    H.hold(p, q, norm(np.array([0.05, -0.75, 0.65]) * (1 - mk) + np.array([0.72, -0.35, 0.25]) * mk), norm(np.array([0.1, -0.65, -0.75]) * (1 - mk) + np.array([-0.1, -0.7, 0.7]) * mk), pole=(-1, -0.5, -0.6))
    H.tails(p)


T_RUN = 0.60


def run(t, p):
    """A brisk walk that happens to be fast."""
    w, b = H.gait(t, p, T_RUN, lean=5, crouch=0.045, twist=9, high=0.75, bob=0.020, reach=1.05, wide=0.070, head=-8, roll=3)
    sw = math.sin(w)
    slate_hand(p, (0.02, -0.02 + 0.01 * b, 0.0))
    H.hold(p, (-0.270, -0.290 + 0.05 * abs(sw), 0.060 + 0.22 * sw), (0.10, -0.30 + 0.5 * sw, 0.9), (0.15, -0.90, -0.30), pole=(-0.9, -0.5, -0.8))
    H.tails(p)


def aim_hand(p, k=1.0, dy=0.0):
    H.hold(p, np.array([-0.255, -0.400, 0.060]) * (1 - k) + np.array([-0.130, 0.130 + dy, 0.500]) * k, norm(np.array([0.05, -0.75, 0.65]) * (1 - k) + np.array([0.06, 0.02, 1.0]) * k), norm(np.array([0.1, -0.65, -0.75]) * (1 - k) + np.array([0.25, -0.95, 0.05]) * k), pole=(-1, -0.7, -0.2))


def brace(t, p):
    b = math.sin(2 * math.pi * t / 1.0)
    body(p)
    p.turn("pelvis", y=14)
    H.feet(p, (0.095, -0.060), (-0.100, 0.070), 26, -4)
    p.turn("Head", x=-4, y=-12)
    slate_hand(p, (0.02, -0.06, -0.03))
    aim_hand(p, 1, 0.004 * b)
    H.tails(p)


def cast(t, p):
    """The arm comes up, straight, and stays there. That one."""
    k = keys({0: 0, 0.20: 1.0, 0.80: 1.0, 1.15: 0})(t)
    tk = keys({0: 0, 0.24: 0, 0.31: 1, 0.42: 0, 1.15: 0})(t)
    body(p)
    p.turn("pelvis", y=14 * k)
    p.move("pelvis", (0, 0, 0.04 * k))
    p.spread(H.SP, x=3 * k, y=12 * k)
    p.turn("Head", x=(1 - k) * 20 - 4 * k, y=16 * (1 - k) - 24 * k)
    H.feet(p, (0.095, 0.030 - 0.02 * k), (-0.100, -0.030 + 0.20 * k, 0.05 * math.sin(math.pi * k)), 14, -14)
    slate_hand(p, np.array([0.03, -0.07, -0.04]) * k)
    aim_hand(p, k, 0.025 * tk)
    H.tails(p)


def hit(t, p):
    k = keys({0: 0, 0.06: 1, 0.16: 0.7, 0.36: 0.15, 0.55: 0})(t)
    late = keys({0: 0, 0.04: 0, 0.13: 1, 0.28: 0.3, 0.55: 0})(t)
    body(p)
    H.jolt(p, k, late)
    p.turn("Head", x=20 * (1 - k), y=16 * (1 - k))
    H.feet(p, (0.095, 0.030), (-0.100, -0.030 - 0.16 * late, 0.04 * math.sin(math.pi * late)), 14, -18)
    slate_hand(p, np.array([0.05, 0.12, -0.10]) * k)
    H.hold(p, np.array([-0.255, -0.400, 0.060]) + np.array([-0.10, 0.22, 0.05]) * k, (0.05, -0.75 + 0.6 * k, 0.65), (0.1, -0.65, -0.75), pole=(-1, -0.5, -0.6))
    H.tails(p)


def death(t, p):
    H.fall_front(t, p, 1, (0.30, 0.40), (-0.36, 0.20), ((0.05, -0.75, 0.65), (0.1, -0.65, -0.75)))
    H.tails(p, 1 - H.A.smooth01((t - 0.35) / 0.35))


def clips(sk):
    return [Clip("Handler_Idle", sk, 6.0, idle, loop=True, springs=SPR), Clip("Handler_Run", sk, T_RUN, run, loop=True, springs=SPR), Clip("Handler_Brace", sk, 1.0, brace, loop=True, springs=SPR), Clip("Handler_Cast", sk, 1.15, cast, springs=SPR),
            Clip("Handler_HitReact", sk, 0.55, hit, springs=SPR), Clip("Handler_Death", sk, 1.8, death, springs=SPR)]
