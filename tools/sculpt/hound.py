"""The Hound: a tunnel-rescue drone. It was built to run down a collapsed gallery to whoever was
hurt worst and cut them out, and it still goes to whoever is hurt worst. The shears that opened crushed
cabs are its head."""
import math

import numpy as np

import machine as X
import paint as M
from anim import Clip, keys
from build import Part, Skeleton
from machine import V, block, bolts, drum, link
from sdf import Ball, Box, Cone, Plate, Ring, Rod, Union, euler, fbm, frame, norm, smooth, tube

ORG = "8c3b1c"
HIP, KNE, HOK, TOE = V(0.150, 0.655, -0.350), V(0.178, 0.435, -0.190), V(0.178, 0.205, -0.480), V(0.178, 0.034, -0.405)
SHO, ELB, WRI, PAW = V(0.150, 0.640, 0.250), V(0.182, 0.420, 0.085), V(0.182, 0.150, 0.262), V(0.182, 0.034, 0.300)
HD = V(0, 0.790, 0.530)
JAW = HD + [0, -0.045, 0.030]
REAR = X.Leg("thigh_l", "calf_l", "foot_l", (HIP, KNE, HOK, TOE), (0, 0.1, 1))
FORE = X.Leg("upperarm_l", "lowerarm_l", "hand_l", (SHO, ELB, WRI, PAW), (0, 0.1, -1))
PIST = {
    "ham": ("pelvis", V(0.092, 0.560, -0.420), "calf_l", KNE + (HOK - KNE) * 0.30 + [-0.040, -0.020, -0.012], 0.021),
    "arm": ("spine_03", V(0.092, 0.560, 0.330), "lowerarm_l", ELB + (WRI - ELB) * 0.30 + [-0.045, -0.020, 0.010], 0.021),
}


def skeleton():
    sk = Skeleton()
    sk.add("root", None, (0, 0, 0))
    sk.add("pelvis", "root", (0, 0.66, -0.300), tail=(0, 0.66, -0.12))
    sk.add("spine_01", "pelvis", (0, 0.68, -0.110), tail=(0, 0.69, 0.05))
    sk.add("spine_03", "spine_01", (0, 0.69, 0.060), tail=(0, 0.70, 0.30))
    sk.add("neck_01", "spine_03", (0, 0.700, 0.340), tail=HD)
    sk.add("Head", "neck_01", HD, tail=HD + [0, 0, 0.2])
    sk.add("jaw", "Head", JAW, tail=JAW + [0, -0.02, 0.24])
    sk.add("aer_0", "pelvis", (0.045, 0.765, -0.430), frame((0.05, 0.75, -0.6)), tail=(0.05, 0.900, -0.545))
    sk.add("aer_1", "aer_0", (0.05, 0.900, -0.545), frame((0.03, 0.75, -0.55)), tail=(0.06, 1.080, -0.660))
    REAR.bones(sk, "pelvis")
    FORE.bones(sk, "spine_03")
    for nm, (ba, a, bb, b, r) in PIST.items():
        for s in "lr":
            m = V(1 if s == "l" else -1, 1, 1)
            sk.add("cyl_%s_%s" % (nm, s), ba, a * m, frame((b - a) * m), tail=b * m)
            sk.add("rod_%s_%s" % (nm, s), bb[:-1] + s, b * m, frame((a - b) * m), tail=a * m)
    return sk


# --- sculpt --------------------------------------------------------------------------------------

def chest():
    """The front shell: deep at the keel, shoulders cut away for the legs."""
    side = [(0.020, 0.600), (0.050, 0.790), (0.130, 0.838), (0.300, 0.800), (0.420, 0.720), (0.405, 0.590), (0.300, 0.500), (0.110, 0.520)]
    front = [(0.0, 0.40), (0.050, 0.495), (0.128, 0.570), (0.140, 0.690), (0.098, 0.800), (0.050, 0.85), (0, 0.85)]
    top = [(0.0, 0.0), (0.105, 0.0), (0.140, 0.080), (0.138, 0.280), (0.092, 0.430), (0, 0.450)]
    b = block(side, top, front, k=0.010)
    b = b.cut(Box((0, 0.862, 0.17), (0.044, 0.08, 0.30), 0.004), 0.002)                              # the spine slot
    for z in (0.115, 0.330):
        b = b.cut(Box((0, 0.70, z), (0.5, 0.5, 0.0055), 0.001).cut(Box((0, 0.68, z), (0.255, 0.235, 0.05), 0.02)))
    return b


def rump():
    side = [(-0.180, 0.600), (-0.175, 0.770), (-0.260, 0.812), (-0.430, 0.790), (-0.520, 0.700), (-0.490, 0.600), (-0.400, 0.545), (-0.270, 0.545)]
    front = [(0.0, 0.50), (0.080, 0.555), (0.125, 0.610), (0.132, 0.700), (0.090, 0.790), (0.045, 0.83), (0, 0.83)]
    top = [(0.0, -0.55), (0.070, -0.530), (0.128, -0.420), (0.130, -0.240), (0.090, -0.160), (0, -0.160)]
    b = block(side, top, front, k=0.010)
    b = b.cut(Box((0, 0.70, -0.400), (0.5, 0.5, 0.0055), 0.001).cut(Box((0, 0.68, -0.40), (0.235, 0.215, 0.05), 0.02)))
    for i in range(4):                                                        # louvres over the motor
        b = b.cut(Box((0, 0.822 - 0.010 * i, -0.285 - i * 0.034), (0.115, 0.050, 0.014), 0.004, euler(-35)))
    return b


def frame_steel():
    """Bellows for a waist, the backbone over it, hip and shoulder drums."""
    k = [tube([(0, 0.665, -0.20), (0, 0.676, -0.08), (0, 0.680, 0.05)], 0.078, n=8).disp(lambda P: np.cos(P[:, 2] * 175) * 0.010, 0.010)]
    return Union(k)


def backbone():
    k = [Box((0, 0.826, z), (0.036, 0.030, 0.034), 0.004, euler(e), ch=0.006) for z, e in ((0.235, 12), (0.190, 8), (0.145, 2), (0.100, -3), (0.055, -7))]
    return Union(k)


def shoulders():
    k = [drum(SHO + [0.0, 0, 0], 0.062, 0.110, 0.006), drum(V(0.095, 0.560, 0.330), 0.024, 0.05, 0.004)]
    k += [Box((0.115, 0.578, 0.335), (0.05, 0.032, 0.04), 0.004)]
    k += bolts([(0.134, 0.765, z) for z in (0.150, 0.300)], (1, 0.55, 0), 0.008, 0.006)
    return Union(k)


def hips():
    k = [drum(HIP, 0.066, 0.115, 0.006), drum(V(0.095, 0.560, -0.420), 0.024, 0.05, 0.004), Box((0.108, 0.580, -0.415), (0.05, 0.034, 0.05), 0.004)]
    k += bolts([(0.122, 0.752, z) for z in (-0.260, -0.360)], (1, 0.5, 0), 0.008, 0.006)
    return Union(k)


def keel():
    """A lamp box, a winch hook and the rescue line on its reel, under the chest."""
    k = [Box((0, 0.518, 0.225), (0.070, 0.06, 0.19), 0.006, ch=0.012), Rod((-0.050, 0.500, 0.130), (0.050, 0.500, 0.130), 0.046, 0.004), Rod((-0.056, 0.500, 0.130), (0.056, 0.500, 0.130), 0.020, 0.003, sides=6)]
    return Union(k)


def tow():
    """A steel handle down each flank: what you were meant to hold on to."""
    k = [tube([(0.128, 0.735, 0.060), (0.166, 0.742, 0.040), (0.170, 0.745, -0.100), (0.166, 0.742, -0.225), (0.118, 0.735, -0.245)], 0.0085, n=16)]
    return Union(k)


def upper(a, b, ra, rb):
    s = link(a, b, ra, rb, 0.040, 0.028)
    s = Union([s, side_core(a, b, ra * 0.7, rb * 0.72)])
    return s


def side_core(a, b, ra, rb):
    return X.side_plate(X.hull(a + (b - a) * 0.12, ra, b, rb), 0.050, (a[0] + b[0]) / 2 - 0.004, 0.004, 0.006)


def thigh():
    return upper(HIP, KNE, 0.072, 0.048)


def armu():
    return upper(SHO, ELB, 0.066, 0.046)


def shank(a, b, ra, rb):
    """The long lower link: a tapered box with a lightening slot, a guard on the leading edge."""
    x = a[0]
    q = X.side_plate(X.hull(a, ra, b, rb), 0.036, x, 0.004, 0.007)
    m0, m1 = a + (b - a) * 0.40, a + (b - a) * 0.74
    q = q.cut(X.side_plate(X.hull(m0, ra * 0.28, m1, rb * 0.42), 0.2, x, 0.003), 0.002)
    return q


def leg_steel(k, h, rk=0.044, rh=0.033):
    return Union([drum(k, rk * 0.92, 0.098, 0.005), drum(h, rh * 0.95, 0.066, 0.004)])


def foot(h, t):
    d = t - h
    return Union([X.beam(h, t + d * 0.05, 0.030, 0.034, ch=0.006, w2=0.036), Box(t + [0, 0.006, 0.004], (0.046, 0.030, 0.060), 0.006, ch=0.010)])


def paws(t, big):
    """A rubber pad and three hardened climbing claws."""
    k = []
    for x in (-0.022, 0.0, 0.022):
        a = t + [x, 0.006, 0.028]
        k += [Cone(a, a + V(x * 0.4, 0.012, 0.030) * big, 0.0125, 0.0105, (1, 1)), Cone(a + V(x * 0.4, 0.012, 0.030) * big, a + V(x * 0.8, -0.036, 0.060) * big, 0.0105, 0.0022)]
    return Union(k, 0.004)


def pad(t):
    return Box(t + [0, -0.020, 0.002], (0.050, 0.026, 0.066), 0.008)


def neck():
    a, b = V(0, 0.695, 0.330), HD + [0, -0.005, -0.050]
    return tube([a, (a + b) / 2 + [0, -0.012, 0], b], [0.066, 0.058, 0.054], n=8).disp(lambda P: np.cos((P @ np.array([0, 0.45, 0.9], np.float32)) * 210) * 0.007, 0.007)


def neck_rods():
    k = []
    for x in (-1, 1):
        k += [Rod((x * 0.066, 0.735, 0.340), HD + [x * 0.058, 0.026, -0.050], 0.012, 0.002)]
    return Union(k)


def skull():
    """A wedge of plate: brow over the lens, cheeks that carry the shear pivot, the upper blade."""
    side = [(0.440, 0.755), (0.450, 0.860), (0.520, 0.888), (0.630, 0.862), (0.745, 0.806), (0.755, 0.785), (0.640, 0.772), (0.560, 0.735), (0.480, 0.722)]
    front = [(0.0, 0.70), (0.082, 0.72), (0.094, 0.790), (0.066, 0.868), (0.030, 0.895), (0, 0.895)]
    top = [(0.0, 0.42), (0.070, 0.430), (0.094, 0.500), (0.080, 0.610), (0.046, 0.720), (0.024, 0.765), (0, 0.765)]
    b = block(side, top, front, k=0.006)
    b = b.cut(Rod((0.0, 0.838, 0.600), (0.0, 0.838, 0.800), 0.034, 0.002, sides=0), 0.003)         # lens socket
    for x in (-1, 1):
        b = b.cut(Box((x * 0.090, 0.822, 0.585), (0.040, 0.020, 0.075), 0.004, euler(8, x * -12)))  # side sensors
        b = b.cut(Box((x * 0.075, 0.878, 0.480), (0.07, 0.008, 0.090), 0.002, euler(0, 0, x * -40)))
    return b


def skull_steel():
    k = [Ring((0.0, 0.838, 0.668), (0, 0.18, 1), 0.034, 0.0075), drum(JAW, 0.040, 0.196, 0.005)]
    for x in (-1, 1):                                                          # ears: two stub aerials, laid back
        k += [Box((x * 0.074, 0.878, 0.470), (0.022, 0.030, 0.070), 0.004, euler(20, 0, x * -18), ch=0.006), Plate([(-0.030, 0), (0.030, 0), (-0.014, 0.105), (-0.030, 0.110)], 0.010, (x * 0.082, 0.888, 0.462), euler(0, 90) @ euler(0, 0, -28), e=0.003)]
    return Union(k)


def blade(up):
    """One side of the shears: a hooked cutter, serrated, ground bright."""
    s = 1 if up else -1
    c = JAW + [0, 0.004 * s, 0]
    if up:
        p = [(-0.02, 0.040), (0.13, 0.050), (0.225, 0.028), (0.268, -0.034), (0.232, -0.012), (0.205, -0.002), (0.190, -0.014), (0.170, 0.000), (0.155, -0.012), (0.135, 0.002), (0.120, -0.010), (0.100, 0.004), (0.04, 0.0)]
        k = [Plate([(-z, y) for z, y in p], 0.014, c + [x, 0, 0], euler(0, 90), e=0.0025, ch=0.004) for x in (-0.026, 0.026)]
        return Union(k)
    p = [(-0.030, -0.030), (-0.020, 0.024), (0.060, -0.004), (0.100, -0.010), (0.118, 0.006), (0.135, -0.010), (0.152, 0.008), (0.170, -0.008), (0.188, 0.012), (0.205, -0.002), (0.236, 0.040), (0.246, -0.006), (0.205, -0.050), (0.110, -0.066), (0.030, -0.058)]
    return Union([Plate([(-z, y) for z, y in p], 0.022, c, euler(0, 90), e=0.0025, ch=0.004), Box(c + [0, -0.040, 0.075], (0.074, 0.026, 0.150), 0.005, euler(4), ch=0.008), Box(c + [0, -0.018, -0.004], (0.110, 0.050, 0.050), 0.005, ch=0.010)])


def aerial():
    a, b, c = V(0.045, 0.765, -0.430), V(0.05, 0.900, -0.545), V(0.06, 1.080, -0.660)
    return Union([tube([a, b, c], [0.0075, 0.006, 0.0045], n=10), Rod(a - norm(b - a) * 0.02, a + norm(b - a) * 0.050, 0.015, 0.003), Ball(c, 0.010)])


def pack():
    """The medic's box on its back. Nobody has opened it."""
    b = Box((0, 0.842, -0.335), (0.140, 0.080, 0.175), 0.010, euler(5), ch=0.016)
    b = b.cut(Box((0, 0.850, -0.335), (0.3, 0.0055, 0.4), 0.001, euler(5)).cut(Box((0, 0.850, -0.335), (0.128, 0.05, 0.163), 0.01, euler(5))))
    return Union([b, Box((0, 0.868, -0.243), (0.030, 0.034, 0.012), 0.002, euler(5))])


def scheme(c):
    """A pale band right round the ribs: rescue service."""
    P = c.P
    k = smooth(0.128, 0.132, P[:, 2]) * smooth(0.318, 0.314, P[:, 2])
    c.col = M.mix(c.col, M.rgb("a89f89") * (0.8 + 0.3 * fbm(P, 9))[:, None], k)


def parts():
    org = X.paint(ORG, 0.9)
    num = X.paint(ORG, 0.9, scheme)
    shin = X.paint("2f3236", 0.9)
    edge = M.metal("8d8a83", 0.32, edge="e0dcd0", heat=0.45, dust=0.15)
    out = [
        Part("chest", chest(), num, "spine_03", 0.0045, 1700, uv=1.1),
        Part("rump", rump(), org, "pelvis", 0.0045, 1500),
        Part("waist", frame_steel(), X.rub, ["pelvis", "spine_01", "spine_03"], 0.005, 900, soft=0.06, uv=0.8),
        Part("backbone", backbone(), X.steel, "spine_03", 0.004, 500, uv=0.8),
        Part("shoulders", shoulders(), X.steel, "spine_03", 0.004, 800, mirror=True, uv=0.8),
        Part("hips", hips(), X.steel, "pelvis", 0.004, 800, mirror=True, uv=0.8),
        Part("keel", keel(), X.dark, "spine_03", 0.004, 500, uv=0.8),
        Part("tow", tow(), X.steel, ["spine_03", "pelvis"], 0.0035, 420, mirror=True, uv=0.7, soft=0.2),
        Part("thigh", thigh(), org, "thigh_l", 0.004, 800, mirror=True),
        Part("shank", shank(KNE, HOK, 0.046, 0.030), shin, "calf_l", 0.004, 520, mirror=True, uv=0.9),
        Part("knee", leg_steel(KNE, HOK), X.steel, "calf_l", 0.004, 560, mirror=True, uv=0.8),
        Part("foot", foot(HOK, TOE), X.dark, "foot_l", 0.004, 360, mirror=True, uv=0.8),
        Part("claws", paws(TOE, 0.8), edge, "foot_l", 0.003, 420, mirror=True, uv=0.8),
        Part("pad", pad(TOE), X.rub, "foot_l", 0.004, 120, mirror=True, uv=0.7),
        Part("arm", armu(), org, "upperarm_l", 0.004, 800, mirror=True),
        Part("fshank", shank(ELB, WRI, 0.045, 0.030), shin, "lowerarm_l", 0.004, 520, mirror=True, uv=0.9),
        Part("elbow", leg_steel(ELB, WRI), X.steel, "lowerarm_l", 0.004, 560, mirror=True, uv=0.8),
        Part("paw", foot(WRI, PAW), X.dark, "hand_l", 0.004, 360, mirror=True, uv=0.8),
        Part("fclaws", paws(PAW, 1.15), edge, "hand_l", 0.003, 420, mirror=True, uv=0.8),
        Part("fpad", pad(PAW), X.rub, "hand_l", 0.004, 120, mirror=True, uv=0.7),
        Part("neck", neck(), X.rub, ["neck_01", "Head"], 0.004, 700, soft=0.05, uv=0.8),
        Part("neck_rods", neck_rods(), X.chrome, ["neck_01", "Head"], 0.0035, 160, soft=0.04, uv=0.6),
        Part("skull", skull(), org, "Head", 0.0032, 1500, uv=1.4),
        Part("skull_steel", skull_steel(), X.steel, "Head", 0.003, 900, uv=0.9),
        Part("lens", Ball((0.0, 0.838, 0.650), 0.029), M.glowing("ff8f30", 2, 1.0), "Head", 0.003, 160, uv=0.7, hide=False),
        Part("slits", Union([Box((x * 0.079, 0.822, 0.585), (0.012, 0.011, 0.062), 0.003, euler(8, x * -12)) for x in (-1, 1)]), M.glowing("ffb060", 2, 0.7), "Head", 0.003, 80, uv=0.6, hide=False),
        Part("shear_top", blade(True), edge, "Head", 0.003, 800, uv=1.1),
        Part("shear_low", blade(False), edge, "jaw", 0.003, 800, uv=1.1),
        Part("aerial", aerial(), X.dark, ["aer_0", "aer_1"], 0.003, 220, soft=0.05, uv=0.6),
        Part("pack", pack(), X.paint("a89f89", 1.0, lid), "pelvis", 0.004, 420, uv=1.1),
    ]
    for q in X.piston_parts({k: ("_l", a, bb, b, r) for k, (ba, a, bb, b, r) in PIST.items()}, 0.0035, 260):
        out.append(q)
    return out


def lid(c):
    """Its unit number in black, where a camera on the roof of the gallery would read it."""
    X.stencil("40", (0.030, 0.882, -0.345), (-1, 0, 0), (0, 0, 1), 0.075, "17171a")(c)


# --- movement ------------------------------------------------------------------------------------
# Quick, exact and tireless: it stops dead, looks, and is already moving again.

SPR = {"aer_0": (70, 2.2, 1.0), "aer_1": (34, 1.6, 1.0)}
RT, FT = TOE + [0.0, 0, 0.0], PAW + [0.0, 0, 0.0]


def legs(p, rl, rr, fl, fr):
    """Each leg as (dx, y, dz, tip) from where it stands; the right side is mirrored."""
    for s, r, f in (("l", rl, fl), ("r", rr, fr)):
        m = V(1 if s == "l" else -1, 1, 1)
        for leg, base, q in ((REAR, RT, r), (FORE, FT, f)):
            q = tuple(q) + (0.0,) * (4 - len(q))
            leg.stand(p, s, base * m + V(q[0] * m[0], q[1], q[2]), q[3])


def done(p):
    X.pistons(p, {k: ("x_l", a, bb, b, r) for k, (ba, a, bb, b, r) in PIST.items()})


def rig(fn):
    def f(t, p):
        fn(t, p)
        done(p)
    return f


def idle(t, p):
    L = 4.8
    hd = keys({0: 0, 0.50: 0, 0.62: 24, 0.70: 22, 1.45: 22, 1.60: -30, 1.70: -28, 2.55: -28, 2.72: 4, 2.8: 0, 4.8: 0}, L)(t)
    dn = keys({0: 0, 2.75: 0, 2.95: 1, 3.75: 1, 3.95: 0}, L)(t)                         # noses at the floor
    nod = keys({2.9: 0, 3.05: 1, 3.2: 0, 3.35: 1, 3.5: 0, 3.65: 0.8, 3.8: 0}, L)(t)
    tilt = keys({0: 0, 0.95: 0, 1.05: 13, 1.38: 13, 1.5: 0, 1.95: 0, 2.05: -14, 2.45: -14, 2.6: 0}, L)(t)
    clack = keys({0: 0, 4.10: 0, 4.17: 1, 4.24: 0.05, 4.31: 0.9, 4.40: 0}, L)(t)
    paw = keys({0: 0, 2.10: 0, 2.22: 1, 2.40: 1, 2.50: 0}, L)(t)
    sag = 0.006 * math.sin(2 * math.pi * t / L * 2)
    p.move("pelvis", (0.010 * hd / 30 - 0.012 * paw, -0.030 + sag - 0.012 * dn, -0.010 - 0.02 * dn))
    p.turn("pelvis", x=1 + 5 * dn, y=-hd * 0.06, z=1.5 * paw)
    p.turn("spine_03", y=hd * 0.14, x=2 + 6 * dn)
    p.turn("neck_01", y=hd * 0.30, x=2 + 24 * dn)
    p.turn("Head", y=hd * 0.62, z=tilt, x=2 + 20 * dn + 5 * nod)
    p.turn("jaw", x=6 + 24 * clack + 5 * nod)
    legs(p, (0.03, 0, -0.03), (0.03, 0, 0.05), (0.02, 0, 0.02), (0.02, 0.055 * paw, -0.03 + 0.03 * paw, 30 * paw))


T_RUN = 0.50


def run(t, p):
    """A flat-out gallop: gathered under itself, then strung out with nothing on the ground."""
    u = t / T_RUN
    w = 2 * math.pi * u
    ext = math.cos(w - 2 * math.pi * 0.36)                                              # 1 stretched, -1 gathered
    p.move("pelvis", (0, -0.055 + 0.045 * math.sin(w - 2 * math.pi * 0.14), 0.02 * ext))
    p.turn("pelvis", x=-9 * math.sin(w - 0.5) + 3 - 9 * ext * 0.7)
    p.turn("spine_01", x=13 * -ext + 1)
    p.turn("spine_03", x=13 * -ext + 1)
    p.turn("neck_01", x=6 + 10 * ext + 6 * math.sin(w - 0.5))
    p.turn("Head", x=2 + 6 * ext + 4 * math.sin(w - 0.5))
    p.turn("jaw", x=12 + 7 * math.sin(w))
    q = []
    for off, base in ((0.00, 0), (0.11, 0), (0.50, 1), (0.60, 1)):
        z, y, tp = X.gait(u - off, 0.25, 0.30 if base else 0.36, -0.30 if base else -0.24, 0.11 if base else 0.17, (-14, 4 if base else 30))
        q.append((-0.035, y, z, tp))
    legs(p, q[0], q[1], q[2], q[3])


def attack(t, p):
    """Drops its chest, springs, both forepaws first, and the shears shut at 0.34 s; then it worries
    at whatever it has and pushes off."""
    c = keys({0: 0, 0.15: 1, 0.20: 1, 0.32: 0, 1.05: 0})(t)
    j = keys({0: 0, 0.19: 0, 0.33: 1, 0.62: 0.92, 0.90: 0, 1.05: 0})(t)
    sh = keys({0: 0, 0.38: 0, 0.45: 1, 0.53: -1, 0.61: 0.7, 0.70: 0, 1.05: 0})(t)
    p.move("pelvis", (0, -0.030 - 0.115 * c - 0.035 * j, -0.10 * c + 0.20 * j))
    p.turn("pelvis", x=1 + 5 * c - 27 * j, y=5 * sh, z=3 * sh)
    p.turn("spine_01", x=6 * c - 9 * j)
    p.turn("spine_03", x=2 + 7 * c - 9 * j, y=7 * sh)
    p.turn("neck_01", x=2 - 12 * c + 20 * j, y=9 * sh)
    p.turn("Head", x=2 - 8 * c + 22 * j, y=9 * sh, z=20 * sh)
    p.turn("jaw", x=keys({0: 6, 0.16: 52, 0.30: 56, 0.345: 1, 0.64: 2, 0.74: 30, 1.05: 6})(t))
    hold = keys({0: 0, 0.20: 0, 0.33: 1, 0.60: 0.9, 0.80: 0.2, 0.95: 0})(t)
    fl = (0.02 - 0.03 * hold, 0.60 * hold, 0.02 + 0.30 * hold + 0.05 * c, 60 * hold)
    fr = (0.02 - 0.03 * hold, 0.50 * hold - 0.04 * sh * hold, -0.03 + 0.34 * hold + 0.10 * c, 60 * hold)
    step = keys({0: 0, 0.20: 0, 0.33: 1, 0.70: 1, 0.95: 0})(t)
    legs(p, (0.03, 0.05 * math.sin(math.pi * step), -0.03 + 0.10 * step, 14 * j), (0.03, 0, 0.05, 20 * j), fl, fr)


def hit(t, p):
    k = keys({0: 0, 0.06: 1, 0.16: 0.7, 0.30: -0.12, 0.45: 0})(t)
    st = keys({0: 0, 0.05: 0, 0.13: 1, 0.24: 0, 0.45: 0})(t)
    p.move("pelvis", (0.02 * k, -0.030 - 0.045 * k, -0.075 * k))
    p.turn("pelvis", x=1 - 7 * k, z=7 * k, y=-6 * k)
    p.turn("spine_03", x=2 - 5 * k, y=-9 * k)
    p.turn("neck_01", x=2 - 16 * k, y=-14 * k)
    p.turn("Head", x=2 + 16 * k, y=-14 * k, z=-20 * k)
    p.turn("jaw", x=6 + 26 * k)
    legs(p, (0.03, 0, -0.03), (0.03, 0.05 * st, 0.05 - 0.05 * k), (0.02, 0.05 * st, 0.02 - 0.06 * k, 20 * st), (0.02, 0, -0.03))


def death(t, p):
    """The front legs fold first and it ploughs in on its chest; then the back end goes over sideways and
    the legs draw up. One of them keeps trying."""
    a = keys({0: 0, 0.06: 1, 0.22: 0.2, 0.5: 0})(t)
    f = keys({0: 0, 0.05: 0, 0.30: 1.0, 0.38: 0.93, 0.46: 1, 1.9: 1})(t)
    r = keys({0: 0, 0.22: 0, 0.56: 1.04, 0.64: 0.96, 0.74: 1, 1.9: 1})(t)
    kick = keys({0: 0, 0.95: 0, 1.02: 1, 1.10: 0, 1.22: 0, 1.28: 0.8, 1.36: 0, 1.60: 0, 1.65: 0.35, 1.72: 0, 1.9: 0})(t)
    p.move("pelvis", (-0.10 * r, -0.030 - 0.06 * f - 0.395 * r, -0.04 * a + 0.10 * f))
    p.turn("pelvis", x=1 - 5 * a + 27 * f * (1 - r) + 3 * r, z=78 * r, y=-8 * a + 10 * r)
    p.turn("spine_01", x=7 * f)
    p.turn("spine_03", x=2 + 5 * f, y=-9 * r + 5 * a)
    p.turn("neck_01", x=2 - 20 * a + 8 * f, y=-12 * r)
    p.turn("Head", x=2 - 14 * f + 22 * r, z=-16 * a + 9 * r, y=-10 * r)
    p.turn("jaw", x=6 + 26 * a + 18 * r)
    g = p.G[p.i("spine_03")]
    h = p.G[p.i("pelvis")]
    # standing feet slide out from under it, then the legs are carried by the body, half folded
    for s in "lr":
        m = V(1 if s == "l" else -1, 1, 1)
        for leg, base, R, root, fold, w in ((FORE, FT, g, "upperarm_" + s, 0.24, max(f, r)), (REAR, RT, h, "thigh_" + s, 0.22, r)):
            w = min(max(w, 0), 1)
            up = 1 if s == "l" else 0
            stood = base * m + V(0.04 * m[0], 0, 0.16 * f if leg is FORE else 0.04)
            o = p.at(root)
            k = kick if (leg is REAR and s == "l") else 0.0
            sg = -1 if leg is FORE else 1
            local = V(0.03 * m[0], -0.30 - 0.10 * k - 0.05 * up, sg * (0.02 + 0.20 * k) + (0.15 if leg is FORE else 0.02))
            lay = o + R @ local
            lay[1] = max(lay[1], 0.034 if s == "r" else 0.10)
            toe = stood * (1 - w) + lay * w
            leg.stand(p, s, toe, (28 if leg is FORE else 10) * w, roll=62 * r, pole=R @ (leg.pole * m) * m if w > 0.02 else None)


def clips(sk):
    return [Clip("Hound_Idle", sk, 4.8, rig(idle), loop=True, springs=SPR), Clip("Hound_Run", sk, T_RUN, rig(run), loop=True, springs=SPR), Clip("Hound_Attack", sk, 1.05, rig(attack), springs=SPR),
            Clip("Hound_HitReact", sk, 0.45, rig(hit), springs=SPR), Clip("Hound_Death", sk, 1.9, rig(death), springs=SPR)]
