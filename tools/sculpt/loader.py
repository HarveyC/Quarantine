"""The Loader frame: a dockside freight handler. Two legs like bridge piers, a forklift carriage on each
arm, a counterweight for a back. It has no face, only a sensor bar behind a grille; it was never meant
to look at anyone."""
import math

import numpy as np

import machine as X
import paint as M
from anim import Clip, keys
from build import Part, Skeleton
from machine import V, beam, block, bolts, drum, link
from sdf import Ball, Box, Plate, Ring, Rod, Union, euler, fbm, frame, norm, smooth, tube

GRN = "474d38"
HIP, KNE, ANK, TOE = V(0.235, 0.840, -0.020), V(0.275, 0.505, 0.095), V(0.290, 0.165, -0.050), V(0.295, 0.050, 0.030)
SHO, ELB, WRI = V(0.500, 1.450, -0.010), V(0.640, 1.060, -0.090), V(0.600, 0.900, 0.300)
LEG = X.Leg("thigh_l", "calf_l", "foot_l", (HIP, KNE, ANK, TOE), (0, 0.05, 1), "ball_l")
PIST = {
    "knee": ("thigh_l", HIP + [0.0, -0.110, -0.120], "calf_l", KNE + [0.0, -0.190, -0.125], 0.034),
    "bicep": ("upperarm_l", SHO + (ELB - SHO) * 0.22 + [0.0, 0.02, 0.105], "lowerarm_l", ELB + (WRI - ELB) * 0.52 + [0.0, 0.070, 0.0], 0.032),
}


def skeleton():
    sk = Skeleton()
    sk.add("root", None, (0, 0, 0))
    sk.add("pelvis", "root", (0, 0.86, -0.02), tail=(0, 1.0, -0.02))
    sk.add("spine_01", "pelvis", (0, 0.985, -0.02), tail=(0, 1.10, -0.02))
    sk.add("spine_03", "spine_01", (0, 1.120, -0.01), tail=(0, 1.50, 0))
    sk.add("Head", "spine_03", (0, 1.500, 0.190), tail=(0, 1.500, 0.33))
    sk.add("beacon", "spine_03", (0.215, 1.735, -0.205), tail=(0.215, 1.80, -0.205))
    sk.add("chain", "spine_03", (0, 1.215, 0.290), tail=(0, 1.02, 0.290))
    LEG.bones(sk, "pelvis")
    for s in "lr":
        m = V(1 if s == "l" else -1, 1, 1)
        sk.add("upperarm_" + s, "spine_03", SHO * m, frame((ELB - SHO) * m), tail=ELB * m)
        sk.add("lowerarm_" + s, "upperarm_" + s, ELB * m, frame((WRI - ELB) * m), tail=WRI * m)
        sk.add("hand_" + s, "lowerarm_" + s, WRI * m, tail=WRI * m + [0, 0, 0.3])
    X.piston_bones(sk, PIST)
    return sk


# --- sculpt --------------------------------------------------------------------------------------

def thigh():
    return Union([link(HIP + [0.070, 0, 0], KNE + [0.070, 0, 0], 0.125, 0.092, 0.040), link(HIP + [-0.070, 0, 0], KNE + [-0.065, 0, 0], 0.115, 0.085, 0.034, pocket=False),
                  beam(HIP + (KNE - HIP) * 0.22, HIP + (KNE - HIP) * 0.74, 0.12, 0.125, ch=0.016)])


def thigh_steel():
    c, d = HIP + (KNE - HIP) * 0.5 + [0.090, 0, 0], norm((KNE - HIP) * [0, 1, 1])
    return Union([drum(HIP, 0.102, 0.205), drum(KNE + [0.0, 0, 0], 0.076, 0.215)] + bolts([c + d * i for i in (-0.10, 0.10)], (1, 0, 0), 0.012, 0.010))


def calf():
    a, b = KNE, ANK
    return Union([beam(a + (b - a) * 0.10, b, 0.110, 0.120, ch=0.018, w2=0.095), link(a, b, 0.078, 0.062, 0.095, pocket=False)])


def shin():
    """A pier guard over the shank, square and heavy, notched at the ankle."""
    d = norm(ANK - KNE)
    R = euler(-math.degrees(math.atan2(d[2], -d[1])))
    c = KNE + (ANK - KNE) * 0.50 + [0.005, 0.02, 0.090]
    p = [(0.0, 0.215), (0.068, 0.205), (0.098, 0.140), (0.104, -0.060), (0.076, -0.165), (0.034, -0.165), (0.022, -0.125), (0, -0.125)]
    b = Plate(p, 0.040, c, R, e=0.005, bend_x=2.8, ch=0.012, sym=True)
    return Union([b, Plate([(-0.062, 0.028), (0.062, 0.028), (0.050, -0.028), (-0.050, -0.028)], 0.034, c + [0, 0.110, 0.022], R, e=0.004, ch=0.010)])


def calf_steel():
    return Union([drum(ANK, 0.058, 0.170), Box(KNE + [0, -0.185, -0.108], (0.055, 0.06, 0.06), 0.004, ch=0.010)])


def foot():
    return Union([beam(ANK, TOE + [0, 0.045, -0.005], 0.110, 0.115, ch=0.016), Box(TOE + [0, 0.052, -0.010], (0.150, 0.055, 0.180), 0.005, ch=0.016)])


def pad():
    """A flat freight shoe: toe bumper, heel spur, a tread plate you could stand a crate on."""
    b = block(side=[(-0.165, 0.030), (-0.175, 0.075), (-0.080, 0.105), (0.120, 0.105), (0.225, 0.070), (0.235, 0.028)], top=[(0, -0.180), (0.080, -0.180), (0.112, -0.120), (0.122, 0.130), (0.085, 0.240), (0, 0.240)], k=0.008, w=0.4)
    return b.at((TOE[0], 0, TOE[2]))


def sole():
    b = block(side=[(-0.172, 0.0), (-0.172, 0.036), (0.232, 0.036), (0.224, 0.0)], top=[(0, -0.175), (0.078, -0.175), (0.110, -0.118), (0.118, 0.128), (0.082, 0.234), (0, 0.234)], k=0.004, w=0.4)
    for z in np.arange(-0.13, 0.21, 0.048):
        b = b.cut(Box((0, -0.002, z), (0.5, 0.022, 0.016), 0.002))
    return b.at((TOE[0], 0, TOE[2]))


def pelvis():
    return Union([block(side=[(-0.150, 0.80), (-0.165, 0.92), (-0.110, 0.955), (0.090, 0.955), (0.135, 0.90), (0.110, 0.78), (-0.05, 0.75)], front=[(0, 0.70), (0.075, 0.74), (0.140, 0.80), (0.150, 0.93), (0.110, 0.97), (0, 0.97)], w=0.5),
                  Box((0, 0.800, 0.115), (0.115, 0.15, 0.035), 0.004, euler(-8), ch=0.012)])


def pelvis_steel():
    k = [Rod((0, 0.945, -0.02), (0, 1.075, -0.02), 0.128, 0.006), Rod((0, 0.955, -0.02), (0, 0.985, -0.02), 0.158, 0.006), Rod((0, 1.040, -0.02), (0, 1.075, -0.02), 0.150, 0.006)]
    k += [Rod((math.cos(a) * 0.142, 0.975, -0.02 + math.sin(a) * 0.142), (math.cos(a) * 0.142, 0.997, -0.02 + math.sin(a) * 0.142), 0.010, 0.002, sides=6) for a in np.linspace(0, 2 * math.pi, 14, endpoint=False)]
    return Union(k)


def hullb():
    """The body: a cast box, broad at the shoulders, its chin cut back to clear a load."""
    side = [(-0.170, 1.075), (-0.190, 1.400), (-0.150, 1.560), (0.060, 1.600), (0.205, 1.560), (0.245, 1.420), (0.215, 1.260), (0.110, 1.075)]
    front = [(0, 1.0), (0.175, 1.075), (0.250, 1.190), (0.385, 1.330), (0.395, 1.500), (0.320, 1.585), (0, 1.60)]
    b = block(side, None, front, w=0.9, k=0.010)
    b = b.cut(Box((0, 1.500, 0.245), (0.330, 0.105, 0.120), 0.010), 0.004)                          # where the sensor bar sits
    for x in (-1, 1):
        b = b.cut(Box((x * 0.235, 1.300, 0.225), (0.006, 0.42, 0.10), 0.001))
        for i in range(4):
            b = b.cut(Box((x * 0.300, 1.405 + i * 0.026, 0.245), (0.085, 0.010, 0.060), 0.002))
    b = b.cut(Box((0, 1.385, 0.0), (0.9, 0.006, 0.6), 0.001).cut(Box((0, 1.385, 0.0), (0.76, 0.05, 0.41), 0.01)))
    return b


def carriage():
    """The mast up the front of the body: two channels, a carriage plate, the chain between them."""
    k = []
    for x in (-1, 1):
        k += [Box((x * 0.120, 1.265, 0.258), (0.040, 0.370, 0.050), 0.004, ch=0.008)]
    k += [Box((0, 1.425, 0.262), (0.300, 0.040, 0.040), 0.004, ch=0.008), Box((0, 1.095, 0.250), (0.300, 0.045, 0.045), 0.004, ch=0.010), drum((0, 1.385, 0.270), 0.040, 0.050, 0.004)]
    k += bolts([(x, 1.425, 0.282) for x in (-0.125, 0.125)] + [(x, 1.095, 0.273) for x in (-0.125, 0.125)], (0, 0, 1), 0.013, 0.010)
    return Union(k)


def chain():
    k = []
    for x in (-0.018, 0.018):
        k += [Ball((x, 1.375 - i * 0.026, 0.292 + 0.004 * (i % 2)), (0.010, 0.017, 0.010) if i % 2 else (0.007, 0.017, 0.013)) for i in range(16)]
    a = V(0, 0.965, 0.290)
    k += [Box(a + [0, 0.015, 0], (0.062, 0.038, 0.030), 0.004, ch=0.008), Rod(a + [0, 0.0, 0], a + [0, -0.030, 0], 0.012, 0.002)]
    k += [tube([a + [0, -0.028, 0], a + [0.030, -0.052, 0], a + [0.026, -0.094, 0], a + [-0.012, -0.108, 0], a + [-0.034, -0.082, 0]], [0.012, 0.014, 0.014, 0.012, 0.006], n=12)]
    return Union(k)


def head():
    b = Box((0, 1.500, 0.225), (0.300, 0.080, 0.110), 0.008, ch=0.016)
    return b.cut(Box((0, 1.500, 0.285), (0.252, 0.040, 0.030), 0.004))


def grille():
    k = [Box((x, 1.500, 0.281), (0.008, 0.056, 0.012), 0.002) for x in np.linspace(-0.108, 0.108, 7)]
    k += [Box((0, 1.500 + s * 0.031, 0.281), (0.272, 0.010, 0.016), 0.002) for s in (-1, 1)]
    return Union(k)


def eye():
    return Union([Box((0, 1.500, 0.266), (0.246, 0.020, 0.010), 0.002), Ball((0.060, 1.500, 0.268), (0.026, 0.017, 0.012))])


def weight():
    """The counterweight: three cast slabs on a pair of studs, the maker's lugs still on them."""
    k = []
    for i, (z, w, h) in enumerate(((-0.240, 0.62, 0.44), (-0.320, 0.58, 0.40), (-0.395, 0.48, 0.32))):
        k.append(Box((0, 1.330, z), (w, h, 0.068), 0.007, ch=0.030))
    b = Union(k)
    return b.disp(lambda P: (fbm(P, 24, 3) - 0.5) * 0.006 - np.maximum(0, fbm(P, 7, 2, off=4) - 0.62) * 0.09, 0.004)


def weight_steel():
    k = []
    for x in (-1, 1):
        k += [Rod((x * 0.160, 1.330, -0.42), (x * 0.160, 1.330, -0.462), 0.036, 0.004, sides=6), Rod((x * 0.160, 1.330, -0.45), (x * 0.160, 1.330, -0.478), 0.018, 0.002)]
        k += [tube([(x * 0.215, 1.520, -0.285), (x * 0.215, 1.590, -0.285), (x * 0.150, 1.590, -0.285), (x * 0.150, 1.520, -0.285)], 0.013, n=14)]
    return Union(k)


def tank():
    c = V(-0.110, 1.655, -0.185)
    return Union([Rod(c + [-0.185, 0, 0], c + [0.185, 0, 0], 0.076, 0.030), Rod(c + [0.17, 0, 0], c + [0.225, 0, 0], 0.030, 0.004)])


def deck_steel():
    k = []
    c = V(-0.110, 1.655, -0.185)
    for x in (-0.115, 0.095):
        k += [Ring(c + [x, 0, 0], (1, 0, 0), 0.077, 0.008), Box(c + [x, -0.080, 0], (0.032, 0.040, 0.130), 0.004, ch=0.008)]
    k += [tube([c + [0.225, 0, 0], c + [0.262, 0.0, 0.03], c + [0.262, -0.05, 0.08], c + [0.25, -0.09, 0.11]], 0.010, n=12), Rod((0.215, 1.575, -0.205), (0.215, 1.735, -0.205), 0.012, 0.002), Rod((0.215, 1.722, -0.205), (0.215, 1.742, -0.205), 0.038, 0.003)]
    for i in range(4):      # an exhaust with its rain flap
        k.append(Ring((0.290, 1.60 + i * 0.030, -0.090), (0, 1, 0), 0.030, 0.005))
    k += [Rod((0.290, 1.54, -0.090), (0.290, 1.735, -0.090), 0.027, 0.003).cut(Rod((0.290, 1.68, -0.090), (0.290, 1.80, -0.090), 0.020, 0.001)), Box((0.290, 1.752, -0.105), (0.060, 0.006, 0.062), 0.002, euler(-34))]
    return Union(k)


def beacon():
    return Rod((0.215, 1.742, -0.205), (0.215, 1.795, -0.205), 0.030, 0.012)


def shoulder():
    """A slab over the joint, striped, turned down at the outer edge."""
    side = [(-0.150, 1.420), (-0.155, 1.520), (-0.090, 1.600), (0.075, 1.600), (0.150, 1.530), (0.150, 1.420)]
    b = X.side_plate(side, 0.200, 0.545, 0.006, 0.018)
    front = Plate([(0.42, 1.43), (0.42, 1.62), (0.57, 1.615), (0.66, 1.540), (0.672, 1.38), (0.615, 1.38), (0.608, 1.500), (0.55, 1.545), (0.46, 1.545), (0.46, 1.43)], 2.0, (0, 0, 0), None, e=0.004)
    return b.both(front, 0.004)


def upper():
    d = ELB - SHO
    return Union([beam(SHO + d * 0.10, SHO + d * 0.92, 0.120, 0.150, ch=0.020, w2=0.105)])


def arm_steel():
    d = norm(ELB - SHO)
    return Union([Rod(SHO + [-0.140, 0, 0], SHO + [0.080, 0, 0], 0.092, 0.006), Rod(SHO + [-0.13, 0, 0], SHO + [-0.10, 0, 0], 0.112, 0.006), drum(ELB, 0.072, 0.180), Box(SHO + d * 0.10 + [0, 0.0, 0.090], (0.060, 0.05, 0.05), 0.004, frame(d), ch=0.010),
                  tube([SHO + [0.03, -0.03, -0.09], SHO + [0.10, -0.14, -0.13], ELB + [0.075, 0.12, -0.09], ELB + [0.07, 0.0, -0.08], ELB + [0.065, -0.03, 0.08]], 0.012, n=16)])


def fore():
    d = WRI - ELB
    return Union([beam(ELB + d * 0.06, WRI - d * 0.06, 0.130, 0.135, z=(0, 1, 0), ch=0.022, w2=0.115), Box(ELB + d * 0.52 + [0, 0.070, 0], (0.05, 0.05, 0.06), 0.004, frame(d), ch=0.010)])


def carriage_hand():
    """What it has for a hand: a fork carriage on a swivel."""
    w = WRI
    k = [Rod(w + [0, 0, -0.045], w + [0, 0, 0.030], 0.078, 0.005), Box(w + [0, -0.010, 0.050], (0.250, 0.250, 0.034), 0.005, ch=0.016)]
    k += [Box(w + [0, y, 0.066], (0.285, 0.040, 0.034), 0.004, ch=0.008) for y in (0.070, -0.100)]
    k += [Box(w + [x, 0.125, 0.050], (0.030, 0.090, 0.028), 0.003, ch=0.008) for x in (-0.105, 0.105)]
    return Union(k)


def forks():
    """Two tines an arm, worn to a wedge and splayed by things they were not rated for."""
    w = WRI
    k = []
    for x, y, tw in ((-0.082, 0.004, 1.5), (0.082, -0.004, -2.5)):
        p = [(0.066, 0.095), (0.092, 0.095), (0.096, -0.092), (0.250, -0.106), (0.545, -0.122), (0.545, -0.130), (0.080, -0.136), (0.066, -0.122)]
        k.append(Plate([(-z, yy) for z, yy in p], 0.056, w + [x, y, 0], euler(0, 90 + tw), e=0.003, ch=0.006))
    return Union(k)


def forks_all():
    return forks().disp(lambda P: -np.maximum(0, fbm(P, 20, 2, off=2) - 0.66) * 0.06, 0.002)


def fork_paint(c):
    """Bare where it slides under a load, striped at the tips so people keep clear."""
    X.bare(c)
    s = ((c.P[:, 2] + c.P[:, 0] * 1.0) / 0.075) % 1.0
    on = smooth(0, 0.03, s) * smooth(0.52, 0.49, s)
    k = smooth(0.640, 0.650, c.P[:, 2]) * smooth(0.30, 0.48, fbm(c.P, 26, 3)) * 0.92
    c.col = M.mix(c.col, M.mix(np.tile(M.rgb("b98a1e"), (len(on), 1)), np.float32([0.045, 0.045, 0.048]), on), k)
    c.metal = c.metal * (1 - k)


def parts():
    grn = X.paint(GRN, 1.0)
    cast = M.metal("3b3a37", 0.75, edge="7d786d", m=0.5, dust=0.5, heat=0.7)
    haz = X.paint(GRN, 1.1, X.hazard(lambda P: smooth(1.500, 1.495, P[:, 1]) * (np.abs(P[:, 0]) > 0.602), 0.085))
    return [
        Part("thigh", thigh(), grn, "thigh_l", 0.006, 900, mirror=True),
        Part("thigh_steel", thigh_steel(), X.steel, "thigh_l", 0.005, 900, mirror=True, uv=0.8),
        Part("calf", calf(), X.dark, "calf_l", 0.006, 400, mirror=True, uv=0.8),
        Part("shin", shin(), X.paint(GRN, 1.2, X.hazard(lambda P: smooth(0.285, 0.280, P[:, 1]), 0.080)), "calf_l", 0.005, 700, mirror=True),
        Part("calf_steel", calf_steel(), X.steel, "calf_l", 0.005, 500, mirror=True, uv=0.8),
        Part("foot", foot(), X.dark, "foot_l", 0.005, 400, mirror=True, uv=0.8),
        Part("pad", pad(), X.paint("4a4433", 1.3), "ball_l", 0.005, 500, mirror=True),
        Part("sole", sole(), X.rub, "ball_l", 0.005, 500, mirror=True, uv=0.7),
        Part("pelvis", pelvis(), X.dark, "pelvis", 0.006, 600, uv=0.8),
        Part("ring", pelvis_steel(), X.steel, "pelvis", 0.005, 1000, uv=0.7),
        Part("hull", hullb(), grn, "spine_03", 0.0065, 2200, uv=1.05),
        Part("mast", carriage(), X.steel, "spine_03", 0.005, 900, uv=0.8),
        Part("chain", chain(), X.bare, "chain", 0.0035, 1100, uv=0.8),
        Part("head", head(), X.dark, "Head", 0.004, 400, uv=0.9),
        Part("grille", grille(), X.steel, "Head", 0.003, 420, uv=0.7),
        Part("eye", eye(), M.glowing("ff9a3c", 2, 1.0), "Head", 0.003, 160, uv=0.6, hide=False),
        Part("weight", weight(), cast, "spine_03", 0.007, 1500, uv=0.9),
        Part("weight_steel", weight_steel(), X.steel, "spine_03", 0.004, 700, uv=0.7),
        Part("tank", tank(), X.paint("8a8472", 1.1, X.stencil("16", (-0.075, 1.690, -0.250), (-1, 0, 0), (0, 0.9, 0.43), 0.070, "17171a")), "spine_03", 0.005, 420),
        Part("deck", deck_steel(), X.steel, "spine_03", 0.004, 1400, uv=0.7),
        Part("beacon", beacon(), M.glowing("d8641c", 2, 0.6), "beacon", 0.004, 120, uv=0.6, hide=False),
        Part("shoulder", shoulder(), haz, "upperarm_l", 0.005, 700, mirror=True),
        Part("upper", upper(), X.dark, "upperarm_l", 0.006, 300, mirror=True, uv=0.8),
        Part("arm_steel", arm_steel(), X.steel, "upperarm_l", 0.005, 1000, mirror=True, uv=0.8),
        Part("fore", fore(), grn, "lowerarm_l", 0.005, 500, mirror=True),
        Part("carriage", carriage_hand(), X.dark, "hand_l", 0.005, 800, mirror=True, uv=0.8),
        Part("forks", forks_all(), fork_paint, "hand_l", 0.004, 700, mirror=True, uv=0.9),
    ] + X.piston_parts(PIST, 0.0045, 320)


# --- movement ------------------------------------------------------------------------------------

SPR = {"chain": (60, 1.6, 1.0)}


def feet(p, l, r):
    """(x, z, y, tip, yaw) for each foot; x and yaw outward."""
    for s, q in (("l", l), ("r", r)):
        q = tuple(q) + (0.0,) * (5 - len(q))
        m = 1 if s == "l" else -1
        LEG.stand(p, s, (m * q[0], TOE[1] + q[2], q[1]), q[3] * 0.5, yaw=m * q[4], pole=(0.12, 0.05, 1), pad=q[3])


def hand(p, s, at, tip=0.0, yaw=0.0, roll=0.0, body=True, pole=(0.6, -0.5, -0.8)):
    """Fork carriage `at` a point in the hull's axes (x outward), tines tipped down by `tip`."""
    m = V(1 if s == "l" else -1, 1, 1)
    G, o = (p.G[p.i("spine_03")], p.at("spine_03")) if body else (np.eye(3), np.zeros(3))
    p.reach("upperarm_" + s, "lowerarm_" + s, "hand_" + s, o + G @ (np.asarray(at, float) * m - (V(0, 1.12, -0.01) if body else 0)), G @ (V(*pole) * m), rest_pole=(0, 0, -1))
    p.aim("hand_" + s, G @ euler(tip, yaw * m[0], roll * m[0]))


def rig(fn, hz=11.0, amp=1.0):
    def f(t, p):
        fn(t, p)
        p.move("spine_03", (0.0010 * amp * math.sin(2 * math.pi * hz * t), 0.0016 * amp * math.sin(2 * math.pi * hz * t + 1), 0))
        p.turn("beacon", y=360 * t)
        X.pistons(p, PIST)
    return f


REST = V(0.560, 0.870, 0.330)
FL, FR = (0.310, 0.10, 0, 0, 10), (0.310, -0.04, 0, 0, 14)


def idle(t, p):
    L = 5.0
    w = 2 * math.pi * t / L
    y = keys({0: 0, 0.7: 0, 1.05: 1, 1.15: 0.94, 2.4: 0.94, 2.9: -1, 3.0: -0.94, 4.1: -0.94, 4.6: 0}, L)(t)
    sag = keys({0: 0, 1.05: 0, 1.2: 1, 1.6: 0.2, 2.9: 0, 3.05: 1, 3.5: 0.2, 4.6: 0, 4.72: 0.6}, L)(t)
    lift = keys({0: 0, 1.45: 0, 1.62: 1, 1.95: 1, 2.10: 0}, L)(t)
    op = keys({0: 0, 3.4: 0, 3.52: 1, 3.75: 1, 3.85: 0}, L)(t)
    p.move("pelvis", (0.012 * math.sin(w), -0.040 - 0.008 * sag, 0))
    p.turn("pelvis", x=2)
    p.turn("spine_01", y=15 * y)
    p.turn("spine_03", x=6 + 0.8 * sag, z=1.0 * math.sin(w))
    p.turn("Head", y=11 * y)
    feet(p, FL, FR)
    hand(p, "l", REST + [0, 0.07 * lift - 0.004 * sag, 0], 4 - 14 * lift, -4)
    hand(p, "r", REST + [0, 0.05 * op - 0.004 * sag, 0], 6, -4, 24 * op)


T_RUN = 0.64


def run(t, p):
    """Heavy, quick for its weight: a stamping run with the forks carried level."""
    u = t / T_RUN
    w = 2 * math.pi * u
    k = keys({0.0: 0.0, 0.08: 1.0, 0.24: 0.1, 0.40: -0.5, 0.5: 0.0, 0.58: 1.0, 0.74: 0.1, 0.90: -0.5}, 1.0)(u)
    p.move("pelvis", (0.030 * math.sin(w), -0.075 - 0.050 * k, 0.02))
    p.turn("pelvis", x=9 + 3 * k, y=9 * math.cos(w), z=4 * math.sin(w))
    p.turn("spine_01", y=-13 * math.cos(w))
    p.turn("spine_03", x=9 + 4 * k, z=-3 * math.sin(w))
    p.turn("Head", x=0)
    q = []
    for off in (0.0, 0.5):
        z, y, tp = X.gait(u - off, 0.36, 0.40, -0.40, 0.19, (-16, 38))
        q.append((0.255, z, y, tp, 5))
    feet(p, q[0], q[1])
    s = math.cos(w)
    hand(p, "l", REST + [0.02, 0.04 - 0.030 * k, 0.02 - 0.11 * s], 0 - 4 * k, -4)
    hand(p, "r", REST + [0.02, 0.04 - 0.030 * k, 0.02 + 0.11 * s], 0 - 4 * k, -4)


def brace(t, p):
    """Down behind its forks, revving, one foot dug in."""
    L = 0.8
    w = 2 * math.pi * t / L
    p.move("pelvis", (0, -0.190 + 0.008 * math.sin(w), -0.08))
    p.turn("pelvis", x=14)
    p.turn("spine_03", x=20 + 1.2 * math.sin(w))
    p.turn("Head", x=-18)
    feet(p, (0.32, 0.27, 0, 0, 8), (0.34, -0.34, 0, 26, 14))
    for s in "lr":
        hand(p, s, REST + [-0.10, 0.03, 0.10 + 0.012 * math.sin(w)], -24, -8)


def attack(t, p):
    """Both carriages over its head, a stop at the top, and the whole machine comes down with them at
    0.46 s. The deck jumps."""
    up = keys({0: 0, 0.26: 1, 0.36: 1.04, 0.46: 0, 1.3: 0})(t)
    dn = keys({0: 0, 0.36: 0, 0.46: 1, 0.52: 0.94, 0.80: 0.97, 1.15: 0, 1.3: 0})(t)
    jar = keys({0: 0, 0.455: 0, 0.50: 1, 0.60: -0.35, 0.72: 0.1, 0.85: 0})(t)
    p.move("pelvis", (0, -0.040 + 0.035 * up - 0.200 * dn - 0.02 * jar, -0.09 * up + 0.16 * dn))
    p.turn("pelvis", x=2 - 7 * up + 17 * dn)
    p.turn("spine_03", x=6 - 19 * up + 30 * dn - 4 * jar)
    p.turn("Head", x=-10 * up - 8 * dn)
    st = keys({0: 0, 0.22: 0, 0.44: 1, 1.0: 1, 1.25: 0})(t)
    hop = keys({0: 0, 0.22: 0, 0.34: 1, 0.45: 0, 1.0: 0, 1.12: 0.4, 1.25: 0})(t)
    feet(p, (0.31, 0.10 + 0.20 * st, 0.12 * hop, -18 * hop, 10), (0.31, -0.04 - 0.05 * st, 0, 22 * dn, 14))
    r = max(0.0, 1 - up - dn)
    for s in "lr":
        e = 0.02 if s == "l" else 0.0
        at = REST * r + V(0.330, 1.890 + e, 0.080) * up + V(0.300, 0.950 + e, 0.560) * dn
        hand(p, s, at / max(r + up + dn, 1e-6) if r + up + dn < 1 else at / (r + up + dn), 4 * r - 74 * up - 24 * dn, -4 * r, pole=(0.9, -0.3 + 0.3 * up, -0.6 + 0.5 * up))


def hit(t, p):
    k = keys({0: 0, 0.07: 1, 0.20: 0.5, 0.36: -0.1, 0.5: 0})(t)
    p.move("pelvis", (0, -0.040 - 0.025 * abs(k), -0.05 * k))
    p.turn("pelvis", x=2 - 4 * k)
    p.turn("spine_01", y=-10 * k)
    p.turn("spine_03", x=6 - 8 * k, z=4 * k)
    p.turn("Head", y=8 * k)
    feet(p, FL, FR)
    hand(p, "l", REST + [0.02 * k, 0.06 * k, -0.05 * k], 4 - 16 * k, -4 - 8 * k)
    hand(p, "r", REST + [0.03 * k, 0.03 * k, 0.03 * k], 6 + 10 * k, -4 - 8 * k)


def death(t, p):
    """The knees let go one after the other; it kneels, holds, and goes over onto its forks,
    which carry the weight for a moment and then do not."""
    a = keys({0: 0, 0.08: 1, 0.28: 0.3, 0.6: 0})(t)
    kn = keys({0: 0, 0.12: 0, 0.48: 1.03, 0.56: 0.96, 0.66: 1, 2.4: 1})(t)
    f = keys({0: 0, 0.66: 0, 0.92: 0.55, 1.10: 1.05, 1.18: 0.95, 1.30: 1, 2.4: 1})(t)
    p.move("pelvis", (-0.03 * kn, -0.040 - 0.385 * kn - 0.155 * f, -0.05 * a + 0.05 * kn + 0.06 * f))
    p.turn("pelvis", x=2 - 5 * a + 4 * kn + 52 * f, z=4 * kn * (1 - f) - 5 * f, y=6 * f)
    p.turn("spine_01", y=-8 * a + 6 * f)
    p.turn("spine_03", x=6 - 8 * a + 15 * kn + 1 * f, z=-3 * f)
    p.turn("Head", x=10 * kn - 6 * f, z=5 * f)
    h = p.at("pelvis")
    for s in "lr":
        m = 1 if s == "l" else -1
        kk = min(max(kn * 1.15 - (0.0 if s == "l" else 0.12), 0), 1)
        LEG.stand(p, s, (m * (0.31 + 0.05 * kk), TOE[1] + 0.03 * kk, (0.10 if s == "l" else -0.04) * (1 - kk) + (h[2] - 0.32) * kk), 34 * kk, yaw=m * (10 + 8 * kk), pole=(0.25, -0.15 * kk, 1), pad=52 * kk)
    late = keys({0: 0, 0.98: 0, 1.20: 1.0, 2.4: 1})(t)
    for s in "lr":
        e = 1 if s == "l" else -1
        hang = REST + [0.03, 0.05 * a, -0.02]
        if f < 0.02:
            hand(p, s, hang, 4 - 14 * a + 10 * kn, -4)
        else:
            G, o = p.G[p.i("spine_03")], p.at("spine_03")
            m = V(e, 1, 1)
            w0 = o + G @ (hang * m - V(0, 1.12, -0.01))
            w1 = V(e * (0.62 + 0.06 * e), 0.150, h[2] + 0.80 + 0.10 * e)
            u = min(max(f, 0), 1)
            at = w0 * (1 - u) + w1 * u
            at[1] = max(at[1], 0.150)
            p.reach("upperarm_" + s, "lowerarm_" + s, "hand_" + s, at, V(e * 0.9, 0.5, -0.4), rest_pole=(0, 0, -1))
            p.aim("hand_" + s, G @ euler(14, 0, 0) if u < 0.4 else euler(18 * (1 - late), e * -14 * u, e * -6 * late))


def clips(sk):
    return [Clip("Loader_Idle", sk, 5.0, rig(idle), loop=True, springs=SPR), Clip("Loader_Run", sk, T_RUN, rig(run, 6 / T_RUN, 1.5), loop=True, springs=SPR), Clip("Loader_Brace", sk, 0.8, rig(brace, 12.5, 2.6), loop=True, springs=SPR),
            Clip("Loader_Attack", sk, 1.3, rig(attack), springs=SPR), Clip("Loader_HitReact", sk, 0.5, rig(hit), springs=SPR), Clip("Loader_Death", sk, 2.4, rig(death, 7.0, 0.6), springs=SPR)]
