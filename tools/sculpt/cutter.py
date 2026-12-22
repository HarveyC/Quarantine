"""The Cutter: a looter with a pry bar and nothing left to lose. Stripped to a quilted vest, arms wound
in rags, a hood, and a respirator with one eye painted out. Always moving, always about to swing."""
import math

import numpy as np

import paint as M
import people as H
import soldier as S
from anim import Clip, keys
from build import Part
from people import ELB, FIST, HEAD, HIP, KNE, SHO, WRI
from sdf import Ball, Box, Cone, F, Plate, Ring, Rod, Union, euler, fbm, mix, norm, ridge, smooth, tube

skeleton = H.skeleton


def vest():
    """A quilted work vest, burst at the seams."""
    k = [Ball((0, 1.32, -0.012), (0.172, 0.205, 0.120)), (Cone((0, 1.10, -0.010), (0, 1.02, -0.02), 0.142, 0.156, (1.08, 0.82)), 0.05), (Cone((-0.12, 1.470, -0.045), (0.12, 1.470, -0.045), 0.078, 0.078, (1, 0.95)), 0.05)]

    def puff(P):
        return (np.abs(np.sin((P[:, 1] + (S.fbm(P, 5, 2) - 0.5) * 0.04) * math.pi / 0.062)) ** 0.5 * 0.013 + S.drape(P, 14, (1, 1, 1), 0.007, 3)).astype(F)

    def keep(P):
        arm = 0.094 - np.linalg.norm(np.stack([np.abs(P[:, 0]) - SHO[0] - 0.018, P[:, 1] - SHO[1] + 0.01, P[:, 2] - SHO[2]], 1), axis=1)
        gap = np.where(P[:, 2] > 0, 0.020 + H.ragged(P, 0.03) - np.abs(P[:, 0] + 0.02), -1)
        neck = 0.085 - np.hypot(P[:, 0], P[:, 2] + 0.03) - np.where(P[:, 1] < 1.44, 1, 0)
        return np.maximum.reduce([arm, gap, neck, 0.985 + H.ragged(P, 0.06) - P[:, 1]]).astype(F)
    return H.garment(Union(k, 0.04).disp(puff, 0.026), keep, 0.012)


def vest_paint(c):
    M.cloth("7a3a22", var=0.55, fade="b0805a", dust=0.6)(c)
    seam = smooth(0.10, 0.0, np.abs(np.sin((c.P[:, 1] + (fbm(c.P, 5, 2) - 0.5) * 0.04) * math.pi / 0.062)))
    c.col = mix(c.col, M.rgb("2a1a14"), seam * 0.7)
    burst = smooth(0.68, 0.74, fbm(c.P, 9, 3, off=21))      # the wadding shows
    c.col = mix(c.col, M.rgb("b8ac94"), burst * 0.9)


def upper_arm():
    return H.wound(SHO + [0.055, 0, 0], ELB + [-0.02, 0, -0.002], 0.056, 0.049, 0.030, 1)


def fore_arm():
    return Union([H.wound(ELB + [-0.01, 0, 0], WRI + [-0.02, 0, 0], 0.051, 0.041, 0.030, 5), (tube([WRI + [-0.05, -0.036, 0.02], WRI + [-0.06, -0.075, 0.03], WRI + [-0.05, -0.115, 0.022]], [0.010, 0.012, 0.007], flat=(1.8, 0.4)), 0.006)])


def bar():
    """The pry bar: hexagonal, a clawed hook at one end, a chisel at the other."""
    a = FIST
    k = [Rod(a + [0, 0, -0.30], a + [0, 0, 0.46], 0.0125, 0.002, sides=6)]
    k += [(tube([a + [0, 0, 0.44], a + [0, 0.004, 0.52], a + [0.0, 0.045, 0.565], a + [0, 0.095, 0.545], a + [0, 0.115, 0.500]], [0.0125, 0.0135, 0.0135, 0.014, 0.010], n=14, flat=(1.25, 0.9)), 0.004)]
    k += [(Plate([(-0.022, -0.045), (0.022, -0.045), (0.013, 0.04), (-0.013, 0.04)], 0.010, a + [0, 0.004, -0.325], euler(100), e=0.001, ch=0.004), 0.008)]
    b = Union(k, 0.002)
    return b.cut(Box(a + [0, 0.112, 0.490], (0.007, 0.06, 0.05), 0.001, euler(-30)))


def bar_paint(c):
    M.painted("8a2417", wear=1.0, steel="a7a39a", rough=0.5, dust=0.25)(c)
    P = c.P
    end = np.maximum(smooth(FIST[2] + 0.40, FIST[2] + 0.47, P[:, 2] + (fbm(P, 40, 3) - 0.5) * 0.08), smooth(FIST[2] - 0.24, FIST[2] - 0.30, P[:, 2]))
    c.col = mix(c.col, M.rgb("8f8a80") * (0.7 + 0.5 * fbm(P, 60, 3))[:, None], end * 0.9)
    c.col = mix(c.col, M.rgb("3a0f0b"), end * smooth(0.50, 0.62, fbm(P, 30, 3, off=4)) * 0.85)       # used
    c.rough = mix(c.rough, 0.35, end)
    c.metal = np.maximum(c.metal, end)


def bar_tape():
    return Union([H.wound(FIST + [0, 0, -0.075], FIST + [0, 0, 0.075], 0.0165, 0.0165, 0.018, 2)] + [Rod(FIST + [0, 0, z], FIST + [0, 0, z + 0.004], 0.0185, 0.001) for z in (-0.078, 0.076)])


def rig():
    """A belt of stolen tools, a coil of cable, one knee plated with half a road sign."""
    k = [Ring((0, 1.000, -0.028), norm((0.06, 1, 0)), 0.156, 0.009, 2.8, (1.17, 0.93)), Box((0.01, 1.000, 0.124), (0.062, 0.048, 0.018), 0.004)]
    c = np.array([0.168, 0.915, -0.03])
    k += [Ring(c + [0.004 * i, 0.002 * i, 0.006 * i], norm((1, 0.05 * i, 0.12 * (i % 2))), 0.058, 0.0068, 1.0, (1.0, 1.25)) for i in range(-2, 3)]
    d = np.array([-0.165, 0.930, -0.02])
    k += [Rod(d + [0, -0.13, 0.01], d + [0, 0.05, 0.0], 0.009, 0.002), Box(d + [0, -0.145, 0.012], (0.012, 0.050, 0.026), 0.003), Rod(d + [0, -0.02, 0.045], d + [0, 0.06, 0.045], 0.014, 0.003), Rod(d + [0, -0.12, 0.045], d + [0, -0.02, 0.045], 0.0055, 0.001)]
    return Union(k)


def chest_strap():
    return H.strap([(0.150, 1.02, 0.09), (0.085, 1.20, 0.142), (-0.030, 1.36, 0.136), (-0.110, 1.505, 0.040), (-0.115, 1.500, -0.090), (-0.02, 1.32, -0.150), (0.12, 1.10, -0.130), (0.170, 1.02, -0.05)], 0.017, n=34)


def one_eye(c):
    """The left lens is painted out with an X; the right one is just dark."""
    P = c.P
    c.col = (M.rgb("14191a") * (0.7 + 0.6 * fbm(P, 30, 2))[:, None]).astype(F)
    c.rough[:] = 0.12
    q = P - F(HEAD + [0.037, 0.008, 0.106])
    x = np.minimum(np.abs(q[:, 0] - q[:, 1]), np.abs(q[:, 0] + q[:, 1]))
    on = smooth(0.0085, 0.0065, x + (fbm(P, 90, 2) - 0.5) * 0.003) * (q[:, 0] > -0.034)
    c.col = mix(c.col, M.rgb("b9b3a4"), on)
    c.rough = mix(c.rough, 0.8, on)


def sign_paint(c):
    """Half a road sign, still yellow under the rust."""
    M.painted("b58a22", wear=1.1, steel="7b6a58", rough=0.6, dust=0.4)(c)
    q = c.P - F(KNE)
    c.col = mix(c.col, M.rgb("1c1b19"), smooth(0.010, 0.008, np.abs(q[:, 0] * 0.8 + q[:, 1] - 0.02)) * 0.9)


def parts():
    denim = M.cloth("2f343b", var=0.8, fade="7d8084", dust=0.8, top=0.9)
    rag = M.cloth("8c7f68", var=0.55, fade="b7ab92", dust=0.6)
    k = H.base({"trousers": denim, "jacket": M.cloth("4a4a44", var=0.5, dust=0.5), "glove": M.leather("4a3626", dust=0.3, top=0), "boot": M.leather("3a2c20", dust=0.5)}, 0.8, ("trousers", "jacket", "glove", "boot", "boot_hard"))
    v, v_in = vest()
    ho, ho_in = H.hood(off=3.0)
    rub, met, glass = H.gasmask(0.045, -1)
    arm = ["spine_03", "clavicle_l", "upperarm_l", "lowerarm_l"]
    kn = KNE + [0, 0.004, 0.100]
    return list(k.values()) + [
        Part("shoulder", Union([Ball(SHO + [0.0, 0, 0], (0.074, 0.076, 0.076)), (Cone(SHO + [-0.03, 0, 0], SHO + [0.075, 0, 0], 0.070, 0.058), 0.03)], 0.03).disp(lambda P: S.drape(P, 12, (1, 1, 1), 0.010, 8), 0.010), k["jacket"].mat, arm, 0.005, 500, mirror=True, detail=S.weave, soft=0.03),
        Part("wrap_up", upper_arm(), rag, arm[1:], 0.0038, 900, mirror=True, detail=S.weave, soft=0.02, hide=False),
        Part("wrap_low", fore_arm(), rag, ["upperarm_l", "lowerarm_l", "hand_l"], 0.0038, 1000, mirror=True, detail=S.weave, soft=0.02, hide=False),
        Part("vest", v, vest_paint, H.SP + ["pelvis"], 0.0055, 3200, detail=S.weave, soft=0.045, hide=False, drop=v_in),
        Part("strap", chest_strap(), M.leather("33271c", dust=0.4), H.SP + ["pelvis"], 0.0038, 900, soft=0.04, hide=False),
        Part("rig", rig(), M.metal("4a4640", rough=0.55, dust=0.4), "pelvis", 0.0034, 2200, hide=False),
        Part("head", H.skull_cap(), M.cloth("23221f", var=0.3), ["neck_01", "Head"], 0.005, 500, soft=0.03),
        Part("mask", rub, M.rubber("2a2925", rough=0.7, dust=0.35, top=1.2), "Head", 0.003, 1900, uv=1.5),
        Part("mask_metal", met, M.metal("5c5a50", rough=0.5, dust=0.25), "Head", 0.0024, 1700, uv=1.2, hide=False),
        Part("lens", glass, one_eye, "Head", 0.0022, 260, uv=1.6),
        Part("hood", ho, M.cloth("55503f", var=0.6, fade="8d8466", dust=0.5), ["spine_03", "neck_01", "Head", "clavicle_l", "clavicle_r"], 0.0045, 2700, detail=S.weave, soft=0.04, hide=False, drop=ho_in, uv=1.2),
        Part("knee_sign", Plate([(-0.060, -0.078), (0.052, -0.085), (0.070, 0.010), (0.020, 0.088), (-0.050, 0.070)], 0.006, kn, euler(3, 0, 7), e=0.001, bend_x=0.080, bend_y=0.2), sign_paint, "calf_l", 0.003, 300, hide=False, uv=1.3),
        Part("knee_ties", Union([Ring(KNE + [0, 0.040, 0.002], (0, 1, 0.05), 0.086, 0.0045, 2.0, (1.0, 1.08)), Ring(KNE + [0, -0.050, -0.004], (0, 1, -0.08), 0.084, 0.0045, 2.0, (1.0, 1.08))]), rag, "calf_l", 0.003, 420, hide=False),
        Part("shin_wrap", H.wound(KNE * H.R + [0, -0.12, -0.012], S.ANK * H.R + [0, 0.10, 0.004], 0.080, 0.070, 0.036, 7), rag, "calf_r", 0.0045, 700, detail=S.weave, hide=False),
        Part("bar", bar(), bar_paint, "hand_r", 0.0028, 1000, uv=1.4, hide=False, ao=False),
        Part("bar_tape", bar_tape(), M.cloth("2a2723", var=0.4), "hand_r", 0.0026, 420, hide=False, ao=False),
    ]


# --- movement ------------------------------------------------------------------------------------------

LOOSE = ((0.2, -0.55, 0.80), (-0.6, -0.7, 0.2))


def body(p, drop=0.095):
    p.move("pelvis", (0, -drop, 0))
    p.turn("pelvis", y=-20, x=6)
    p.spread(H.SP, x=18, y=8)
    p.turn("Head", x=-18, y=12)


FL, FR = (0.165, 0.150), (-0.170, -0.230)


def idle(t, p):
    """Rocks on the balls of its feet and slaps the bar into its palm, twice, then twitches a look round."""
    L = 3.0
    w = 2 * math.pi * t / L
    b = math.sin(3 * w)
    body(p, 0.095 + 0.014 * b)
    p.move("pelvis", (0.028 * math.sin(w), 0, 0.012 * math.cos(w)))
    p.turn("Head", y=keys({0: 0, 1.5: 0, 1.62: 26, 2.0: 24, 2.12: -22, 2.6: -20, 2.75: 0}, L)(t), z=keys({0: 0, 1.6: 0, 1.7: 10, 2.1: 0}, L)(t))
    p.spread(H.SP, y=3 * math.sin(w))
    H.feet(p, FL, FR, 10, -44, pr=14)
    sl = keys({0: 0, 0.10: 1, 0.28: 0, 0.42: 0, 0.52: 1, 0.72: 0, 1.2: 0.1}, L)(t)
    palm = np.array([0.030, -0.190, 0.330])
    H.free(p, "l", palm + [0.05, -0.02 * sl, 0], (-0.85, 0.05, 0.45), (0, 1, 0.15), 26 + 18 * sl, pole=(1, -1, -0.2))
    H.hold(p, (-0.280, -0.215 + 0.02 * sl, 0.190), (0.72, 0.52 - 0.62 * sl, 0.40), (0.35, -0.55 - 0.3 * sl, 0.62), pole=(-1, -0.6, -0.3))


T_RUN = 0.5


def run(t, p):
    w, b = H.gait(t, p, T_RUN, lean=14, crouch=0.095, twist=20, head=-24, wide=0.080)
    sw = math.sin(w)
    H.hold(p, (-0.330, -0.120 + 0.03 * b, 0.02 - 0.16 * sw), (-0.35, 0.78 + 0.10 * b, -0.52), (-0.20, 0.52, 0.80), pole=(-1, -0.3, -0.7))
    H.free(p, "l", (0.255, -0.180 + 0.10 * -sw, 0.130 - 0.27 * sw), (-0.1, 0.45 - 0.4 * sw, 0.8), (-1, -0.2, 0), 58, pole=(0.9, -0.5, -0.8))


def brace(t, p):
    """Bar up behind the shoulder, waiting."""
    b = math.sin(2 * math.pi * t / 0.8)
    body(p, 0.120 + 0.010 * b)
    p.spread(H.SP, y=-22)
    p.turn("Head", y=24)
    H.feet(p, FL, FR, 10, -44, pr=20)
    H.hold(p, (-0.290, 0.230 + 0.008 * b, -0.060), (0.10, 0.75, -0.62), (0.05, 0.55, 0.80), pole=(-1, 0.1, -0.2))
    H.free(p, "l", (0.200, -0.03, 0.400), (0.0, 0.5, 0.85), (-0.5, -0.3, 0.8), 18)


def attack(t, p):
    """Two hands on it by the time it lands, 0.34 s in, and all its weight."""
    wd = keys({0: 0, 0.15: 1, 0.23: 1, 0.35: 0, 0.9: 0})(t)
    h = keys({0: 0, 0.23: 0, 0.34: 0.85, 0.42: 1, 0.58: 0.95, 0.9: 0})(t)
    body(p)
    p.move("pelvis", (0.02 * h, 0.07 * wd - 0.13 * h, -0.08 * wd + 0.30 * h))
    p.turn("pelvis", y=-20 * wd + 30 * h, x=-8 * wd + 12 * h)
    p.spread(H.SP, x=-22 * wd + 30 * h, y=-26 * wd + 26 * h)
    p.turn("Head", x=14 * wd - 26 * h, y=38 * wd - 40 * h)
    go = keys({0: 0, 0.14: 0, 0.32: 1, 0.62: 1, 0.86: 0})(t)
    hop = keys({0: 0, 0.14: 0, 0.24: 1, 0.33: 0, 0.62: 0, 0.74: 0.6, 0.86: 0, 0.9: 0})(t)
    H.feet(p, (FL[0], FL[1] + 0.28 * go, 0.10 * hop), (FR[0] + 0.02 * h, FR[1] + 0.05 * h, 0.03 * h), 8, -44 + 20 * h, pr=14 + 26 * h)
    r0 = np.array([-0.280, -0.215, 0.190])
    q = keys({0: r0, 0.15: [-0.240, 0.360, -0.150], 0.23: [-0.220, 0.390, -0.150], 0.29: [-0.150, 0.330, 0.260], 0.34: [-0.060, 0.020, 0.500], 0.41: [0.040, -0.300, 0.400], 0.56: [0.060, -0.330, 0.360], 0.9: r0})(t)
    pt = keys({0: [0.72, 0.52, 0.40], 0.15: [0.25, 0.55, -0.80], 0.23: [0.25, 0.30, -0.92], 0.29: [0.10, 0.95, 0.30], 0.34: [0.10, 0.10, 1.0], 0.41: [0.25, -0.70, 0.65], 0.56: [0.30, -0.75, 0.55], 0.9: [0.72, 0.52, 0.40]})(t)
    kn = keys({0: [0.35, -0.55, 0.62], 0.15: [0.0, 0.8, 0.55], 0.23: [0, 0.92, 0.35], 0.29: [0, -0.25, 0.97], 0.34: [0, -1, 0.1], 0.41: [0, -0.65, -0.75], 0.56: [0, -0.55, -0.80], 0.9: [0.35, -0.55, 0.62]})(t)
    H.hold(p, q, pt, kn, pole=(-1, -0.3, -0.2))
    k = keys({0: 0, 0.13: 1, 0.60: 1, 0.8: 0, 0.9: 0})(t)
    grip = p.at("hand_r") - p.at("spine_03") - norm(pt) * 0.15 + [0.045, 0, 0.0]
    l0 = np.array([0.080, -0.190, 0.330])
    H.free(p, "l", l0 * (1 - k) + grip * k, norm(np.array([-0.85, 0.05, 0.45]) * (1 - k) + np.array([-0.95, 0.15, 0.2]) * k), np.array([0, 1, 0.15]) * (1 - k) + -norm(kn) * k + [0, 0.01, 0], 26 + 36 * k, pole=(1, -0.6, -0.2))


def hit(t, p):
    k = keys({0: 0, 0.06: 1, 0.16: 0.7, 0.36: 0.15, 0.55: 0})(t)
    late = keys({0: 0, 0.04: 0, 0.13: 1, 0.28: 0.3, 0.55: 0})(t)
    body(p)
    H.jolt(p, k, late)
    st = keys({0: 0, 0.05: 0, 0.18: 1, 0.38: 1, 0.55: 0})(t)
    H.feet(p, FL, (FR[0] - 0.03 * st, FR[1] - 0.12 * st, 0.05 * math.sin(math.pi * st)), 10, -44, pr=14)
    H.hold(p, (-0.280 - 0.12 * k, -0.215 + 0.16 * k, 0.190 - 0.10 * k), (0.72 - 0.7 * k, 0.52, 0.40 + 0.4 * k), (0.35, -0.55, 0.62), pole=(-1, -0.6, -0.3))
    H.free(p, "l", (0.110 + 0.08 * late, -0.190 + 0.14 * late, 0.330 - 0.06 * k), (-0.85, 0.2, 0.45), (-0.2, 0.2 - 0.8 * late, -0.8), 34, pole=(1, -1, -0.2))


def death(t, p):
    H.fall_front(t, p, 1, (0.30, 0.44), (-0.44, 0.10), LOOSE)


def clips(sk):
    return [Clip("Cutter_Idle", sk, 3.0, idle, loop=True), Clip("Cutter_Run", sk, T_RUN, run, loop=True), Clip("Cutter_Brace", sk, 0.8, brace, loop=True), Clip("Cutter_Attack", sk, 0.9, attack),
            Clip("Cutter_HitReact", sk, 0.55, hit), Clip("Cutter_Death", sk, 1.8, death)]
