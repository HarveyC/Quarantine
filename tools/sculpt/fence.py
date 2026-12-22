"""The Fence: sells what the others steal, and leaves before the bill. A good long coat that was somebody
else's, a wide hat, a silk scarf wound to the eyes, dark glasses, a case it never puts down."""
import math

import numpy as np

import paint as M
import people as H
import soldier as S
from anim import Clip, keys
from build import Part
from people import ELB, FIST, FIST_L, HEAD, HIP, KNE, SHO, WRI
from sdf import Ball, Box, Cone, F, Half, Plate, Ring, Rod, Union, euler, fbm, frame, mix, noise, norm, ridge, smooth, tube

CASE = FIST + [0, -0.185, 0.0]
CR = euler(0, 0, 0)


def skeleton():
    return H.skeleton(True, extra=[("case", "hand_r", FIST, CASE), ("chain", "spine_01", (0.05, 1.10, 0.150), (0.05, 1.00, 0.165))])


def coat():
    return H.coat(0.44, 0.045, 0.255, off=2.0, tear=0.80, sleeves=False)


def coat_paint(c):
    M.cloth("2e2420", var=0.45, fade="6b5a4c", dust=0.0)(c)
    P = c.P
    # a herringbone, faint, and a velvet collar
    u = np.abs((P[:, 0] * 55) % 2 - 1) * 0.018 + P[:, 1]
    c.col = mix(c.col, M.rgb("57483c"), smooth(0.35, 0.65, np.abs((u * 95) % 2 - 1)) * 0.28)
    c.col = mix(c.col, M.rgb("1a100e"), smooth(1.535, 1.555, P[:, 1]) * 0.9)
    mud = smooth(0.75, 0.40, P[:, 1] + (fbm(P, 6, 3) - 0.5) * 0.3)
    c.col = mix(c.col, M.rgb("5a4a38"), mud * 0.65)
    M.finish(c, 0.25)


def sleeve():
    k = [Cone(SHO + [-0.04, 0, 0], ELB, 0.084, 0.066), (Ball(SHO + [0, 0.004, 0], (0.088, 0.086, 0.090)), 0.03), (Cone(ELB, WRI + [-0.030, 0, 0], 0.066, 0.062), 0.02), (Rod(WRI + [-0.105, 0, 0], WRI + [-0.020, 0, 0], 0.068, 0.008), 0.004)]
    return Union(k, 0.03).disp(lambda P: S.creases(P, ELB, 0.11, 2.0, 0.008, 0, 2) + S.drape(P, 9, (0.45, 1, 1), 0.012, 5), 0.018).cut(Cone(WRI + [-0.05, 0, 0], WRI + [0.05, 0, 0], 0.054, 0.056))


def hat():
    """Wide, once expensive, pulled down in front."""
    c = HEAD + [0, 0.060, -0.010]
    Rr = euler(9)

    def brim(P):
        q = (P - F(c)) @ F(Rr)
        return ((np.abs(q[:, 0]) / 0.19) ** 2 * -0.028 + (fbm(P, 7, 2) - 0.5) * 0.022).astype(F)
    b = Rod(c - Rr @ np.array([0, 0.0095, 0]), c + Rr @ np.array([0, 0.0095, 0]), 0.205, 0.004).disp(brim, 0.055)
    k = [b, (Cone(c, c + Rr @ np.array([0, 0.088, 0.0]), 0.114, 0.098, (0.97, 1.16)), 0.014)]
    h = Union(k, 0.01)
    return h.cut(Ball(c + Rr @ np.array([0, 0.225, 0.01]), (0.036, 0.075, 0.130)), 0.02).cut(Ball(c + Rr @ np.array([0.105, 0.165, 0.110]), (0.045, 0.06, 0.05)), 0.02).cut(Ball(c + Rr @ np.array([-0.105, 0.165, 0.110]), (0.045, 0.06, 0.05)), 0.02).cut(Ball(HEAD + [0, -0.010, -0.01], (0.103, 0.125, 0.112)))


def band():
    c = HEAD + [0, 0.060, -0.010]
    Rr = euler(9)
    k = [Ring(c + Rr @ np.array([0, 0.024, 0]), Rr @ np.array([0, 1.0, 0]), 0.114, 0.005, 3.4, (0.97, 1.16))]
    for i, (a, l) in enumerate(((20, 0.15), (34, 0.11), (8, 0.10))):    # tags tucked in it, prices still on
        k.append(Box(c + Rr @ np.array([0.119, 0.030 + 0.012 * i, 0.012 + 0.022 * i]), (0.004, 0.052, 0.030), 0.001, Rr @ euler(a - 20, 8, -10)))
    return Union(k)


def scarf():
    k = [Ball(HEAD + [0, -0.062, 0.022], (0.106, 0.066, 0.112)), (Ring((0, 1.575, -0.012), norm((0, 1, 0.22)), 0.096, 0.036, 1.0, (1.12, 1.06)), 0.02), (Ring((0.004, 1.530, 0.002), norm((0.10, 1, 0.30)), 0.108, 0.030, 1.0, (1.14, 1.02)), 0.012)]
    k += [(tube([(0.030, 1.53, 0.110), (0.040, 1.42, 0.155), (0.050, 1.30, 0.165), (0.045, 1.19, 0.165)], [0.030, 0.034, 0.038, 0.034], n=10, flat=(1.3, 0.35)), 0.015)]
    return Union(k, 0.015).disp(lambda P: S.drape(P, 16, (0.5, 1.3, 0.5), 0.012, 5) + S.creases(P, HEAD + [0, -0.09, 0], 0.12, 3.4, 0.004, off=7), 0.014)


def silk(c):
    P = c.P
    M.cloth("43161f", var=0.35, fade="74383d", rough=0.6, dust=0.15)(c)
    d = np.abs(np.sin(P[:, 0] * 160)) + np.abs(np.sin(P[:, 1] * 160 + P[:, 2] * 90))
    c.col = mix(c.col, M.rgb("b39a5c"), smooth(0.35, 0.22, d) * 0.8)


def glasses():
    k, g = [], []
    for s in (1, -1):
        a, d = HEAD + [s * 0.036, 0.004, 0.112], norm((s * 0.24, -0.03, 1))
        k += [Ring(a, d, 0.0275, 0.0034), Rod(HEAD + [s * 0.066, 0.008, 0.100], HEAD + [s * 0.104, 0.012, -0.02], 0.0032, 0.001)]
        g.append(Rod(a - d * 0.002, a + d * 0.002, 0.026, 0.001))
    k.append(tube([HEAD + [0.012, 0.010, 0.117], HEAD + [0, 0.016, 0.120], HEAD + [-0.012, 0.010, 0.117]], 0.003, n=6))
    return Union(k), Union(g)


def case():
    """A steel sample case, corners bound, chained to the wrist."""
    c = CASE
    k = [Box(c, (0.125, 0.260, 0.400), 0.012, CR, ch=0.010).cut(Box(c + [0, 0, 0], (0.004, 0.40, 0.60), 0.0005), 0.001)]
    for z in (1, -1):
        for y in (1, -1):
            k.append(Box(c + [0, y * 0.112, z * 0.182], (0.133, 0.044, 0.044), 0.006))
    for z in (0.10, -0.10):
        k += [Box(c + [0.0, 0.128, z], (0.036, 0.016, 0.036), 0.003), Box(c + [0, 0, z * 1.25], (0.131, 0.266, 0.016), 0.003)]
    k += [tube([c + [0, 0.128, 0.070], FIST + [0, -0.012, 0.062], FIST + [0, 0, 0.040], FIST + [0, 0, -0.040], FIST + [0, -0.012, -0.062], c + [0, 0.128, -0.070]], 0.011, n=16)]
    return Union(k)


def case_paint(c):
    M.painted("55554f", wear=0.9, steel="c0bcb0", rough=0.4, dust=0.25)(c)
    q = c.P - F(CASE)
    st = smooth(0.030, 0.026, np.abs(q[:, 1] - 0.02)) * smooth(0.075, 0.071, np.abs(q[:, 2] + 0.02)) * (np.abs(q[:, 0]) > 0.05)
    c.col = mix(c.col, M.rgb("7a2a20"), st * smooth(0.3, 0.45, fbm(c.P, 30, 3)) * 0.9)


def wrist_chain():
    k, a, b = [], WRI * H.R + [-0.01, 0, -0.045], CASE + [0, 0.128, -0.10]
    for i in range(9):
        t = i / 8
        p = a * (1 - t) + b * t + np.array([0.020 * math.sin(math.pi * t), -0.045 * math.sin(math.pi * t), -0.025 * math.sin(math.pi * t)])
        k.append(Ring(p, (1, 0, 0) if i % 2 else (0, 0.3, 1), 0.0095, 0.0030, 1.0, (1, 1.2)))
    return Union(k + [Ring(WRI * H.R + [-0.0, 0, 0], (1, 0, 0), 0.047, 0.006, 1.5)])


def goods():
    """What is on offer today: watches on the waistcoat, a string of rings, a lucky key."""
    k = []
    for i, x in enumerate((0.055, 0.020, -0.018, -0.052)):
        y = 1.255 - 0.020 * (i % 2)
        z = 0.128 - abs(x) * 0.25
        k += [Rod((x, y, z - 0.004), (x, y, z + 0.010), 0.0195, 0.003), Ring((x, y, z + 0.010), (0, 0, 1), 0.017, 0.0022), Box((x, y + 0.034, z), (0.010, 0.040, 0.005), 0.001), Box((x, y - 0.030, z), (0.010, 0.032, 0.005), 0.001)]
    return Union(k)


def chain():
    k = []
    for i in range(16):
        t = i / 15
        k.append(Ring((0.085 - 0.150 * t, 1.115 - 0.055 * math.sin(math.pi * t), 0.142 + 0.018 * math.sin(math.pi * t)), (0, 0.4, 1) if i % 2 else (0.3, 1, 0), 0.0065, 0.0019))
    return Union(k)


def waistcoat():
    k = Union([Ball((0, 1.31, -0.010), (0.160, 0.200, 0.110)), (Cone((0, 1.10, -0.010), (0, 1.01, -0.018), 0.134, 0.146, (1.08, 0.82)), 0.05)], 0.04).disp(lambda P: S.drape(P, 10, (1, 0.6, 1), 0.006, 3), 0.008)

    def keep(P):
        v = np.where(P[:, 2] > 0, (P[:, 1] - 1.30) * 0.55 - np.abs(P[:, 0]), -1)
        return np.maximum.reduce([v, P[:, 1] - 1.46, 0.990 + 0.5 * np.abs(P[:, 0]) * (P[:, 2] > 0) - P[:, 1]]).astype(F)
    from people import garment
    return garment(k, keep, 0.010)


def damask(c):
    M.cloth("463a1e", var=0.3, fade="7d6d42", rough=0.65, dust=0.2)(c)
    P = c.P
    c.col = mix(c.col, M.rgb("241d0f"), smooth(0.55, 0.62, np.abs(np.sin(P[:, 0] * 95) * np.sin(P[:, 1] * 70))) * 0.8)
    b = np.hypot(P[:, 0], (P[:, 1] % 0.05) - 0.025) * (P[:, 2] > 0) + (P[:, 2] <= 0)
    c.col = mix(c.col, M.rgb("8d7c58"), smooth(0.0075, 0.0065, b))


def parts():
    k = H.base({"trousers": M.cloth("33302c", var=0.4, fade="6f695f", dust=0.6), "jacket": M.cloth("5b5548", var=0.35, dust=0.3), "glove": M.leather("241a15", dust=0.1, top=0), "boot": M.leather("2b1c14", dust=0.35, rough=0.4)}, 0.7, ("trousers", "jacket", "glove", "boot", "boot_hard"), slim=True)
    co, co_in = coat()
    wc, wc_in = waistcoat()
    fr, gl = glasses()
    arm = ["spine_03", "clavicle_l", "upperarm_l", "lowerarm_l"]
    gold = M.metal("8a6a2a", rough=0.28, edge="d8b868", dust=0.05)
    return list(k.values()) + [
        Part("sleeve_coat", sleeve(), coat_paint, arm, 0.0055, 1500, mirror=True, detail=S.weave, soft=0.03, hide=False),
        Part("coat", co, coat_paint, ["spine_02", "spine_03", "pelvis", "clavicle_l", "clavicle_r"] + H.TAIL_BONES, 0.0060, 5200, detail=S.weave, soft=0.045, hide=False, drop=co_in),
        Part("waistcoat", wc, damask, H.SP + ["pelvis"], 0.0048, 1300, detail=S.weave, soft=0.045, hide=False, drop=wc_in, uv=1.2),
        Part("goods", goods(), gold, "spine_02", 0.0024, 1500, hide=False),
        Part("chain", chain(), gold, "chain", 0.0020, 900, hide=False),
        Part("head", H.skull_cap(), M.cloth("1d1a18", var=0.3), ["neck_01", "Head"], 0.005, 500, soft=0.03),
        Part("scarf", scarf(), silk, ["spine_03", "neck_01", "Head"], 0.0042, 2100, detail=S.weave, soft=0.04, uv=1.3),
        Part("hat", hat(), M.cloth("2a2320", var=0.4, fade="6d5f50", dust=0.5, top=1.2), "Head", 0.0036, 2300, detail=S.weave, uv=1.2),
        Part("hat_band", band(), M.cloth("8d8468", var=0.3), "Head", 0.0026, 700, hide=False),
        Part("frames", fr, gold, "Head", 0.0021, 700, hide=False),
        Part("lenses", gl, M.metal("0e1416", rough=0.05, edge="3a4a4c", m=0.7, dust=0.0), "Head", 0.0022, 160, hide=False, uv=1.2),
        Part("case", case(), case_paint, "case", 0.0036, 2100, hide=False, uv=1.2),
        Part("wrist_chain", wrist_chain(), M.metal("6a6a68", rough=0.35), ["hand_r", "case"], 0.0024, 1300, hide=False, soft=0.03),
    ]


# --- movement ---------------------------------------------------------------------------------------------

SPR = dict(H.TAIL_SPR)
SPR.update({"case": (90, 6, 0.6), "chain": (90, 4, 1.0), "tail0": (90, 8, 0.4), "tail1": (90, 8, 0.4), "tail4": (90, 8, 0.4), "tail5": (90, 8, 0.4)})
DOWN = ((0.05, 0.0, 1.0), (-0.15, -1.0, 0.0))


def level(p):
    """The case hangs straight down, whatever the wrist is doing."""
    G = p.G[p.i("case")]
    from anim import rot_between
    f = norm(G @ np.array([0, 0, 1.0]) * [1, 0, 1])
    p.aim("case", np.stack([norm(np.cross((0, 1.0, 0), f)), (0, 1.0, 0), f], 1))


def body(p, drop=0.045):
    p.move("pelvis", (0.02, -drop, 0))
    p.turn("pelvis", y=-10, z=-2)
    p.spread(H.SP, x=8, y=6, z=3)


def idle(t, p):
    """Checks the watch, checks behind, straightens the hat."""
    L = 5.6
    w = 2 * math.pi * t / L
    b = math.sin(2 * w)
    body(p, 0.045 + 0.005 * b)
    p.spread(H.SP, x=1.5 * b)
    wat = keys({0: 0, 0.4: 0, 0.8: 1, 1.9: 1, 2.3: 0}, L)(t)
    hatk = keys({0: 0, 4.1: 0, 4.5: 1, 5.0: 1, 5.4: 0}, L)(t)
    look = keys({0: 0, 2.4: 0, 2.7: 1, 3.6: 1, 3.95: 0}, L)(t)
    p.turn("Head", x=18 * wat + 7 * hatk, y=16 * wat - 58 * look, z=-4 * look)
    p.spread(H.SP, y=-22 * look)
    H.feet(p, (0.130, 0.060), (-0.110, -0.050), 20, -14)
    side = np.array([0.255, -0.385, 0.070])
    q = side * (1 - wat - hatk) + np.array([0.060, -0.060, 0.330]) * wat + np.array([0.085, 0.475, 0.200]) * hatk
    f = np.array([-0.05, -0.95, 0.25]) * (1 - wat - hatk) + np.array([-0.9, 0.15, 0.3]) * wat + np.array([-0.5, 0.35, -0.5]) * hatk
    pl = np.array([-1, 0, 0.1]) * (1 - wat - hatk) + np.array([0.1, 0.5, -0.9]) * wat + np.array([-0.3, -0.9, 0.0]) * hatk
    H.free(p, "l", q, f, pl, 28 + 20 * wat, pole=(1, -0.8, -0.3))
    H.hold(p, (-0.300, -0.375 + 0.004 * b, 0.040), *DOWN, pole=(-1, 0, -0.6))
    level(p)
    H.tails(p)


T_RUN = 0.5333


def run(t, p):
    """Holds on to the hat, hugs the case, and goes."""
    w, b = H.gait(t, p, T_RUN, lean=11, crouch=0.070, twist=11, reach=1.02, high=1.05, head=-16, wide=0.075)
    sw = math.sin(w)
    p.turn("Head", y=keys({0: 0, 0.5333: 0}, 0)(t))
    hd, G = p.at("Head"), p.G[p.i("Head")]
    H.free(p, "l", hd + G @ np.array([0.110, 0.115, 0.090]), G @ np.array([-0.62, 0.30, -0.45]), G @ np.array([-0.25, -0.95, 0.0]), 22, pole=(1, 0.0, 0.2), chest=False)
    H.hold(p, (-0.310, -0.300 + 0.02 * b, 0.060 - 0.10 * sw), (0.06, 0.15 * sw, 1.0), (-0.25, -1, 0), pole=(-1, 0, -0.8))
    H.tails(p, 0.9)


def brace(t, p):
    b = math.sin(2 * math.pi * t / 1.2)
    body(p, 0.09)
    H.feet(p, (0.150, 0.020), (-0.130, -0.170), 24, -20)
    p.spread(H.SP, x=10 + b, y=-14)
    p.turn("Head", y=18, x=-8)
    H.free(p, "l", (0.130, -0.02, 0.420), (0.05, 0.95, 0.25), (0, -0.25, 1), 8, pole=(1, -1, 0))        # now, now
    H.hold(p, (-0.330, -0.350, -0.060), *DOWN, pole=(-1, 0, -0.6))
    level(p)
    H.tails(p)


def attack(t, p):
    """Swings the case. It is full of batteries."""
    back = keys({0: 0, 0.18: 1, 0.26: 0.85, 0.35: 0, 0.9: 0})(t)
    k = keys({0: 0, 0.24: 0, 0.34: 1, 0.52: 0.8, 0.9: 0})(t)
    body(p)
    p.move("pelvis", (0, -0.05 * k, -0.06 * back + 0.20 * k))
    p.turn("pelvis", y=-20 * back + 26 * k)
    p.spread(H.SP, y=-32 * back + 36 * k, x=-5 * back + 10 * k)
    p.turn("Head", y=46 * back - 44 * k)
    H.feet(p, (0.130, 0.060 + 0.22 * k, 0.03 * back), (-0.120, -0.080, 0.02 * k), 14, -24, pr=26 * k)
    q = keys({0: [-0.300, -0.375, 0.040], 0.18: [-0.420, -0.180, -0.300], 0.26: [-0.500, -0.120, -0.050], 0.34: [-0.120, -0.080, 0.520], 0.50: [0.220, -0.160, 0.420], 0.9: [-0.300, -0.375, 0.040]})(t)
    out = norm(q * [1, 0.3, 1])
    sw = max(back * 0.5, k)
    H.hold(p, q, norm(np.array([0.05, 0, 1]) * (1 - sw) + np.array([-out[2], 0.0, out[0]]) * -sw), norm(np.array([-0.15, -1, 0]) * (1 - sw) + out * sw + [0, -0.2, 0]), pole=(-1, 0, -0.3))
    H.free(p, "l", (0.255 + 0.05 * k, -0.300 + 0.2 * back, 0.120 + 0.2 * back - 0.2 * k), (0, -0.4, 0.9), (-1, -0.3, 0), 30, pole=(1, -0.6, -0.5))
    H.tails(p)


def hit(t, p):
    k = keys({0: 0, 0.06: 1, 0.16: 0.7, 0.36: 0.15, 0.55: 0})(t)
    late = keys({0: 0, 0.04: 0, 0.13: 1, 0.28: 0.3, 0.55: 0})(t)
    body(p)
    H.jolt(p, k, late)
    H.feet(p, (0.130, 0.060), (-0.110, -0.050 - 0.13 * late, 0.04 * late), 20, -14)
    H.free(p, "l", (0.255 - 0.10 * late, -0.385 + 0.34 * late, 0.070 + 0.18 * late), (-0.3, -0.95 + 1.5 * late, 0.35), (-0.9, 0, -0.3), 20, pole=(1, -0.6, -0.3))
    H.hold(p, (-0.300 - 0.05 * k, -0.375 + 0.05 * k, 0.040), *DOWN, pole=(-1, 0, -0.6))
    H.tails(p)


def death(t, p):
    H.fall_back(t, p, DOWN, 1)
    f = H.A.smooth01((t - 0.35) / 0.4)
    G = p.G[p.i("case")]
    want = np.stack([(0, 1.0, 0), (1.0, 0, 0), (0, 0, -1.0)], 1) @ euler(0, 0, 0)      # it lands flat
    from scipy.spatial.transform import Rotation as Ro
    d = Ro.from_matrix(want @ G.T).as_rotvec() * f
    p.aim("case", Ro.from_rotvec(d).as_matrix() @ G)
    for i in range(H.TAILS):
        p.turn("tail%d" % i, x=(14 if i in (2, 3) else -4) * f)


def clips(sk):
    stiff = {"chain": SPR["chain"]}
    return [Clip("Fence_Idle", sk, 5.6, idle, loop=True, springs=SPR), Clip("Fence_Run", sk, T_RUN, run, loop=True, springs=SPR), Clip("Fence_Brace", sk, 1.2, brace, loop=True, springs=SPR), Clip("Fence_Attack", sk, 0.9, attack, springs=SPR),
            Clip("Fence_HitReact", sk, 0.55, hit, springs=SPR), Clip("Fence_Death", sk, 1.8, death, springs=stiff)]
