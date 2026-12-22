"""The Arc-welder: a seam walker. It ran along the hulls on bird's legs with two transformer coils on
its back and laid weld with both hands at once. It has a welder's mask for a face and it still folds its
electrodes in front of it, like a mantis, while it thinks about what to join next."""
import math

import numpy as np

import machine as X
import paint as M
from anim import Clip, keys, rot_between
from build import Part, Skeleton
from machine import V, block, drum, link
from sdf import Ball, Box, Cone, Plate, Ring, Rod, Union, euler, fbm, frame, norm, smooth, tube

BLU = "43525c"
HIP, KNE, HOK, TOE = V(0.120, 0.880, -0.030), V(0.175, 0.690, 0.185), V(0.185, 0.330, -0.150), V(0.190, 0.048, 0.015)
LEG = X.Leg("thigh_l", "calf_l", "foot_l", (HIP, KNE, HOK, TOE), (0, 0.1, 1), "ball_l")
CHN = V(0, 1.180, 0.060)
SHO, ELB, WRI = V(0.195, 1.300, 0.070), V(0.330, 1.050, -0.050), V(0.255, 1.110, 0.250)
D = norm(WRI - ELB)
TIP = WRI + D * 0.42
HD = V(0, 1.470, 0.215)
COIL = V(0.115, 1.250, -0.165)
PIST = {
    "leg": ("thigh_l", HIP + [0.0, -0.075, -0.030], "calf_l", KNE + (HOK - KNE) * 0.36 + [0.0, 0.0, -0.030], 0.019),
}


def skeleton():
    sk = Skeleton()
    sk.add("root", None, (0, 0, 0))
    sk.add("pelvis", "root", (0, 0.90, -0.03), tail=(0, 1.0, 0))
    sk.add("spine_01", "pelvis", (0, 0.965, -0.010), tail=(0, 1.15, 0.05))
    sk.add("spine_03", "spine_01", CHN, tail=CHN + [0, 0.20, 0.03])
    sk.add("neck_01", "spine_03", (0, 1.360, 0.110), tail=HD)
    sk.add("Head", "neck_01", HD, tail=HD + [0, 0, 0.12])
    sk.add("mask", "Head", HD + [0, 0.080, 0.020], tail=HD + [0, -0.08, 0.12])
    LEG.bones(sk, "pelvis")
    for s in "lr":
        m = V(1 if s == "l" else -1, 1, 1)
        sk.add("upperarm_" + s, "spine_03", SHO * m, frame((ELB - SHO) * m), tail=ELB * m)
        sk.add("lowerarm_" + s, "upperarm_" + s, ELB * m, frame((WRI - ELB) * m), tail=WRI * m)
        sk.add("hand_" + s, "lowerarm_" + s, WRI * m, frame(D * m), tail=TIP * m)
        q = lead()
        for i in range(2):
            a, b = V(*q[3 + i * 3]), V(*q[6 + i * 3])
            sk.add("lead%d_%s" % (i, s), "lead0_" + s if i else "spine_03", a * m, frame((b - a) * m), tail=b * m)
    sk.add("muzzle", "hand_l", TIP)
    X.piston_bones(sk, PIST)
    return sk


def lead():
    """The slack welding cable hanging off each coil."""
    return [(0.150, 1.330, -0.200), (0.215, 1.330, -0.230), (0.255, 1.260, -0.250), (0.270, 1.150, -0.260), (0.268, 1.040, -0.255), (0.245, 0.930, -0.235), (0.205, 0.850, -0.200), (0.170, 0.860, -0.170), (0.150, 0.930, -0.150), (0.140, 1.030, -0.135), (0.128, 1.125, -0.150)]


# --- sculpt --------------------------------------------------------------------------------------

def thigh():
    return Union([link(HIP + [0.030, 0, 0], KNE + [0.018, 0, 0], 0.074, 0.050, 0.030), X.beam(HIP, KNE, 0.044, 0.050, ch=0.008)])


def shank():
    a, b = KNE, HOK
    q = X.side_plate(X.hull(a, 0.046, b, 0.030), 0.038, (a[0] + b[0]) / 2, 0.004, 0.007)
    d = b - a
    return q.cut(X.side_plate(X.hull(a + d * 0.45, 0.012, a + d * 0.80, 0.012), 0.2, a[0], 0.003), 0.002)


def leg_steel():
    return Union([drum(KNE, 0.040, 0.105, 0.004), drum(HOK, 0.030, 0.072, 0.004), Box(KNE + (HOK - KNE) * 0.36 + [0, 0, -0.022], (0.030, 0.04, 0.03), 0.003)])


def foot():
    return Union([X.beam(HOK, TOE + [0, 0.012, -0.006], 0.032, 0.040, ch=0.007), drum(TOE + [0, 0.004, 0], 0.024, 0.060, 0.003)])


def toes():
    """Three magnet pads on sprung toes, and a spur."""
    k = []
    for a, L in ((-32, 0.150), (0, 0.175), (32, 0.150), (180, 0.100)):
        R = euler(0, a)
        e = TOE + R @ V(0, -0.026, L)
        k += [Cone(TOE + R @ V(0, 0.000, 0.016), e + R @ V(0, 0.014, -0.02), 0.0145, 0.0095)]
        k += [Rod(e + [0, -0.018, 0], e + [0, -0.002, 0], 0.027, 0.003), Rod(e + [0, -0.004, 0], e + [0, 0.018, 0], 0.012, 0.002)]
    return Union(k, 0.003)


def pelvis():
    return Union([block(side=[(-0.100, 0.855), (-0.110, 0.935), (-0.060, 0.985), (0.050, 0.985), (0.080, 0.915), (0.050, 0.840), (-0.040, 0.820)], front=[(0, 0.78), (0.050, 0.825), (0.080, 0.870), (0.080, 0.950), (0.050, 0.99), (0, 0.99)], w=0.4, k=0.008), drum(HIP, 0.060, 0.070, 0.005), drum(HIP * X.MX, 0.060, 0.070, 0.005)])


def spine():
    """A column of insulators: it runs hot at one end and must not at the other."""
    a, b = V(0, 0.965, -0.010), V(0, 1.215, 0.050)
    d = norm(b - a)
    k = [Rod(a, b, 0.030, 0.003)]
    for i in range(6):
        c = a + (b - a) * (0.10 + i * 0.155)
        k += [Rod(c - d * 0.011, c + d * 0.011, 0.066 - 0.002 * i, 0.007)]
    return Union(k, 0.006)


def chest():
    b = block(side=[(-0.080, 1.165), (-0.105, 1.300), (-0.060, 1.385), (0.090, 1.395), (0.175, 1.320), (0.170, 1.235), (0.090, 1.150)], front=[(0, 1.10), (0.075, 1.150), (0.130, 1.230), (0.140, 1.330), (0.090, 1.40), (0, 1.40)], w=0.5, k=0.010)
    b = b.cut(Rod((0, 1.275, 0.12), (0, 1.300, 0.30), 0.048, 0.003))
    for x in (-1, 1):
        for i in range(3):
            b = b.cut(Box((x * 0.090, 1.215 + i * 0.022, 0.165), (0.060, 0.009, 0.05), 0.002, euler(0, x * 20)))
    return b


def meter():
    c, d = V(0, 1.288, 0.150), norm(V(0, 0.10, 1))
    return Union([Ring(c + d * 0.012, d, 0.047, 0.007), Rod(c, c + d * 0.008, 0.045, 0.001), Rod(c + d * 0.008 + [-0.004, -0.018, 0], c + d * 0.012 + [0.020, 0.020, 0], 0.003, 0.0005)])


def meter_glass():
    c, d = V(0, 1.288, 0.150), norm(V(0, 0.10, 1))
    n = Ring(c + d * 0.010, d, 0.034, 0.004)
    return n.cut(Box(c + [0, -0.030, 0], (0.2, 0.045, 0.2), 0.001))


def coil():
    """One transformer: a laminated core, a fat copper winding, a porcelain stack on top."""
    c = COIL
    k = [Box(c + [0, y, 0], (0.130, 0.030, 0.130), 0.004, ch=0.010) for y in (-0.125, 0.125)]
    k += [Rod(c + [0, -0.12, 0], c + [0, 0.12, 0], 0.036, 0.003)]
    k += [Box(c + [x * 0.055, 0, -0.055], (0.014, 0.25, 0.014), 0.002) for x in (-1, 1)]
    return Union(k)


def winding():
    return Rod(COIL + [0, -0.105, 0], COIL + [0, 0.105, 0], 0.055, 0.010).disp(lambda P: np.cos(P[:, 1] * 420) * 0.005, 0.005)


def stack():
    c = COIL + [0, 0.140, 0]
    k = [Rod(c, c + [0, 0.115, 0], 0.013, 0.002)]
    k += [Cone(c + [0, 0.008 + i * 0.030, 0], c + [0, 0.026 + i * 0.030, 0], 0.034 - i * 0.004, 0.018 - i * 0.002) for i in range(3)]
    return Union(k, 0.003)


def cap():
    c = COIL + [0, 0.255, 0]
    return Union([Ball(c + [0, 0.012, 0], 0.024), Rod(c + [0, -0.012, 0], c + [0, 0.002, 0], 0.018, 0.002)])


def rack():
    """Holds both coils off its back, with a grab bar over the top."""
    k = []
    for x in (-1, 1):
        k += [tube([(x * 0.060, 1.180, -0.040), (x * 0.115, 1.100, -0.110), (x * 0.190, 1.110, -0.170), (x * 0.192, 1.260, -0.170), (x * 0.186, 1.390, -0.165), (x * 0.090, 1.395, -0.060)], 0.0105, n=16)]
    k += [Rod((-0.192, 1.250, -0.170), (0.192, 1.250, -0.170), 0.009, 0.002), Box((0, 1.250, -0.090), (0.080, 0.060, 0.080), 0.004, ch=0.010)]
    return Union(k)


def cables():
    return tube(lead(), 0.0135, n=26)


def neck():
    a = V(0, 1.350, 0.100)
    return tube([a, V(0, 1.420, 0.110), V(0, 1.460, 0.150), HD + [0, 0, -0.02]], [0.036, 0.032, 0.030, 0.030], n=10).disp(lambda P: np.cos((P[:, 1] + P[:, 2]) * 200) * 0.005, 0.005)


def skull():
    """What is behind the mask: a sensor can with a fan."""
    k = [Rod(HD + [0, 0.005, -0.060], HD + [0, 0.005, 0.045], 0.058, 0.010), drum(HD + [0, 0.080, 0.020], 0.018, 0.180, 0.003), Box(HD + [0, 0.060, 0.010], (0.060, 0.050, 0.060), 0.004, ch=0.010)]
    k += [Ring(HD + [0, 0.005, -0.062], (0, 0, 1), 0.044, 0.006)]
    return Union(k)


def mask():
    """A welder's shield, hinged at the brow: long, creased down the middle, spattered."""
    p = [(0.0, 0.115), (0.062, 0.105), (0.098, 0.060), (0.104, -0.030), (0.086, -0.110), (0.050, -0.168), (0.0, -0.185)]
    c = HD + [0, -0.010, 0.112]
    b = Plate(p, 0.013, c, euler(8), e=0.003, bend_x=6.5, bend_y=1.2, sym=True)
    b = b.disp(lambda P: 0.012 * np.exp(-(P[:, 0] / 0.012) ** 2), 0.012)
    b = Union([b, Plate([(-0.066, 0.030), (0.066, 0.030), (0.060, -0.030), (-0.060, -0.030)], 0.020, c + [0, 0.030, 0.005], euler(8), e=0.003, bend_x=6.5, ch=0.005)])
    b = b.cut(Plate([(-0.052, 0.0125), (0.052, 0.0125), (0.048, -0.0125), (-0.048, -0.0125)], 0.2, c + [0, 0.030, 0], euler(8), e=0.002))
    for i in range(3):
        for x in (-1, 1):
            b = b.cut(Box(c + [x * 0.040, -0.075 - i * 0.022, 0], (0.032, 0.006, 0.2), 0.002, euler(0, 0, x * 14)))
    k = [b] + [Box(HD + [x * 0.082, 0.065, 0.060], (0.014, 0.034, 0.100), 0.003, euler(-14)) for x in (-1, 1)]
    return Union(k)


def slit():
    c = HD + [0, -0.010, 0.100]
    return Plate([(-0.054, 0.015), (0.054, 0.015), (0.050, -0.015), (-0.050, -0.015)], 0.008, c + [0, 0.030, 0], euler(8), e=0.002, bend_x=6.5)


def upper():
    return Union([X.beam(SHO, ELB, 0.036, 0.046, ch=0.008, w2=0.032), drum(SHO, 0.046, 0.080, 0.004)])


def fore():
    return Union([X.beam(ELB, WRI, 0.034, 0.042, z=(0, 1, 0), ch=0.008), X.beam(ELB + D * 0.06, WRI - D * 0.08, 0.044, 0.026, z=(0, 1, 0), ch=0.006)])


def arm_steel():
    return Union([drum(ELB, 0.034, 0.076, 0.004), Rod(WRI - D * 0.012, WRI + D * 0.022, 0.031, 0.003)])


def holder():
    """Porcelain between the arm and what the arm is holding."""
    k = [Rod(WRI + D * 0.02, WRI + D * 0.130, 0.016, 0.002)]
    k += [Rod(WRI + D * (0.034 + i * 0.026), WRI + D * (0.046 + i * 0.026), 0.034 - 0.003 * i, 0.005) for i in range(4)]
    return Union(k, 0.004)


def rod():
    """The electrode: a carbon rod in a copper clamp, burnt back to a point. A barb of slag on one side."""
    b = Union([Rod(WRI + D * 0.150, WRI + D * 0.350, 0.0135, 0.002), Cone(WRI + D * 0.345, TIP - D * 0.012, 0.0135, 0.0045)], 0.004)
    return b.disp(lambda P: (fbm(P, 60, 2) - 0.5) * 0.006, 0.004)


def clampj():
    R = frame(D)
    k = [Rod(WRI + D * 0.128, WRI + D * 0.186, 0.023, 0.003), Box(WRI + D * 0.158 + R @ V(0.026, 0, 0), (0.030, 0.034, 0.020), 0.003, R), Rod(WRI + D * 0.158 + R @ V(0.03, 0, -0.022), WRI + D * 0.158 + R @ V(0.03, 0, 0.022), 0.007, 0.001, sides=6)]
    return Union(k)


def hot():
    return Union([Cone(TIP - D * 0.050, TIP, 0.0085, 0.0040), Ball(TIP, 0.0075)], 0.004)


def shoulder_cable():
    return tube([(0.130, 1.390, -0.120), (0.205, 1.400, -0.040), SHO + [0.050, 0.02, 0.0], SHO + [0.055, -0.06, -0.02]], 0.012, n=12)


def arm_cable():
    a = V(0.045, 0, 0)
    return tube([SHO + a + [0.01, -0.05, -0.02], (SHO + ELB) / 2 + a + [0, 0, -0.02], ELB + a + [0, 0, -0.045]], 0.0105, n=10)


def fore_cable():
    n = norm(np.cross(D, V(0, 0, 1)))
    u = norm(np.cross(n, D)) if np.cross(n, D)[1] < 0 else -norm(np.cross(n, D))
    return tube([ELB + [0.045, 0, -0.040], ELB + D * 0.06 + u * 0.040 + [0.025, 0, 0], ELB + D * 0.20 + u * 0.044, WRI + D * 0.08 + u * 0.050, WRI + D * 0.150 + u * 0.022], 0.0095, n=14)


def spatter(c):
    """Soot round the slot and beads of steel all over the chin."""
    P = c.P
    q = P - np.float32(HD + V(0, 0.020, 0.112))
    k = smooth(0.105, 0.030, np.sqrt(q[:, 0] ** 2 * 0.5 + q[:, 1] ** 2)) * smooth(0.25, 0.6, fbm(P, 24, 3))
    c.col *= (1 - 0.72 * k)[:, None]


def burnt(c):
    """Copper gone blue and straw by the heat."""
    M.metal("8a5230", 0.36, edge="e0a878", dust=0.12)(c)
    k = smooth(0.45, 0.68, fbm(c.P, 16, 3))
    c.col = M.mix(c.col, M.rgb("4a3a4e"), k * 0.55)


def rod_paint(c):
    M.metal("2a2826", 0.8, edge="55504a", m=0.3, dust=0.1)(c)
    d = (c.P - np.float32(TIP)) @ np.float32(D)
    c.col = M.mix(c.col, M.rgb("7d3418"), smooth(-0.14, -0.03, d) * 0.8)
    c.glow[:, 2] = smooth(-0.110, -0.02, d) * 0.4


def parts():
    blu = X.paint(BLU, 1.0)
    porc = M.painted("8d8168", 0.5, steel="cfc7b4", rough=0.25, dust=0.45, top=0.5)
    return [
        Part("thigh", thigh(), blu, "thigh_l", 0.004, 800, mirror=True),
        Part("shank", shank(), X.dark, "calf_l", 0.004, 520, mirror=True, uv=0.9),
        Part("leg_steel", leg_steel(), X.steel, "calf_l", 0.004, 700, mirror=True, uv=0.8),
        Part("foot", foot(), blu, "foot_l", 0.004, 500, mirror=True, uv=0.9),
        Part("toes", toes(), X.steel, "ball_l", 0.0035, 1000, mirror=True, uv=0.8),
        Part("pelvis", pelvis(), X.dark, "pelvis", 0.0045, 900, uv=0.9),
        Part("spine", spine(), porc, ["spine_01", "spine_03"], 0.0035, 1300, soft=0.05, uv=0.9),
        Part("chest", chest(), X.paint(BLU, 1.0, X.hazard(lambda P: smooth(1.200, 1.195, P[:, 1]), 0.060)), "spine_03", 0.0045, 1200, uv=1.1),
        Part("meter", meter(), X.steel, "spine_03", 0.003, 420, uv=0.9),
        Part("meter_glass", meter_glass(), M.glowing("ffb060", 2, 0.55), "spine_03", 0.0025, 120, uv=0.6, hide=False),
        Part("coil", coil(), X.dark, "spine_03", 0.004, 500, mirror=True, uv=0.8),
        Part("winding", winding(), burnt, "spine_03", 0.0032, 1500, mirror=True, uv=0.9),
        Part("stack", stack(), porc, "spine_03", 0.003, 420, mirror=True, uv=0.8),
        Part("cap", cap(), M.glowing("a87848", 2, 0.10), "spine_03", 0.003, 140, mirror=True, uv=0.6, hide=False),
        Part("rack", rack(), X.steel, "spine_03", 0.0035, 900, uv=0.8),
        Part("cables", cables(), X.rub, ["spine_03", "lead0_l", "lead1_l"], 0.0035, 460, mirror=True, soft=0.06, uv=0.6),
        Part("neck", neck(), X.rub, ["neck_01", "Head"], 0.004, 420, soft=0.05, uv=0.7),
        Part("skull", skull(), X.steel, "Head", 0.0035, 700, uv=0.9),
        Part("mask", mask(), X.paint("6d6a5e", 1.4, spatter), "mask", 0.0028, 1700, uv=1.5),
        Part("slit", slit(), M.glowing("ff9a3c", 2, 1.0), "mask", 0.0025, 100, uv=0.7, hide=False),
        Part("upper", upper(), blu, "upperarm_l", 0.004, 500, mirror=True),
        Part("fore", fore(), blu, "lowerarm_l", 0.004, 420, mirror=True),
        Part("arm_steel", arm_steel(), X.steel, "lowerarm_l", 0.0035, 460, mirror=True, uv=0.8),
        Part("cable_a", shoulder_cable(), X.rub, "spine_03", 0.0035, 180, mirror=True, uv=0.6),
        Part("cable_b", arm_cable(), X.rub, "upperarm_l", 0.0035, 160, mirror=True, uv=0.6),
        Part("cable_c", fore_cable(), X.rub, ["lowerarm_l", "hand_l"], 0.0035, 240, mirror=True, soft=0.03, uv=0.6),
        Part("holder", holder(), porc, "hand_l", 0.003, 460, mirror=True, uv=0.8),
        Part("clamp", clampj(), burnt, "hand_l", 0.003, 340, mirror=True, uv=0.8),
        Part("rod", rod(), rod_paint, "hand_l", 0.0028, 360, mirror=True, uv=0.9),
        Part("hot", hot(), M.glowing("ffd9a8", 2, 1.0), "hand_l", 0.0022, 120, mirror=True, uv=0.6, hide=False),
    ] + X.piston_parts(PIST, 0.0032, 240)


# --- movement ------------------------------------------------------------------------------------
# A wading bird with something on its mind: long holds, sudden steps, the mask always level.

SPR = {"lead%d_%s" % (i, s): (46 - 14 * i, 2.0, 1.0) for i in range(2) for s in "lr"}


def feet(p, l, r):
    """(x, z, y, tip, yaw, pad) for each foot."""
    for s, q in (("l", l), ("r", r)):
        q = tuple(q) + (0.0,) * (6 - len(q))
        m = 1 if s == "l" else -1
        LEG.stand(p, s, (m * q[0], TOE[1] + q[2], q[1]), q[3], yaw=m * q[4], pole=(0.10, 0.1, 1), pad=q[5])


def hold(p, s, at, point, pole=(0.8, -0.8, -0.5)):
    """Electrode holder `at` a point in chest axes, the rod pointing along `point`."""
    m = V(1 if s == "l" else -1, 1, 1)
    G, o = p.G[p.i("spine_03")], p.at("spine_03")
    p.reach("upperarm_" + s, "lowerarm_" + s, "hand_" + s, o + G @ (V(*at) * m - CHN), G @ norm(V(*pole) * m), rest_pole=norm((ELB - (SHO + WRI) / 2) * m))
    p.aim("hand_" + s, rot_between(D * m, G @ norm(V(*point) * m)))


def rig(fn):
    def f(t, p):
        fn(t, p)
        X.pistons(p, PIST)
    return f


# folded: hands high and close, rods up and in, almost touching
RH, RP = V(0.160, 1.120, 0.250), V(-0.22, 0.72, 0.62)
FL, FR = (0.185, 0.06, 0, 0, 10), (0.185, -0.07, 0, 0, 14)


def base(p, k=0.0):
    p.move("pelvis", (0, -0.055 - k, 0))
    p.turn("pelvis", x=5)
    p.turn("spine_01", x=5)
    p.turn("neck_01", x=-3)


def idle(t, p):
    L = 5.0
    w = 2 * math.pi * t / L
    y = keys({0: 0, 0.55: 0, 0.68: 1, 1.75: 1, 1.90: -1, 2.75: -1, 2.88: 0, 5.0: 0}, L)(t)
    z = keys({0: 0, 1.05: 0, 1.15: 1, 1.65: 1, 1.78: 0, 2.2: 0, 2.3: -1, 2.65: -1, 2.8: 0}, L)(t)
    tap = keys({3.05: 0, 3.15: 1, 3.24: 0, 3.32: 1, 3.42: 0, 3.50: 1, 3.75: 1, 3.95: 0}, L)(t)       # strikes an arc between the tips
    vis = keys({0: 0, 2.85: 0, 2.97: 1, 3.95: 1, 4.12: -0.12, 4.22: 0}, L)(t)                           # mask down for it, and up again
    lf = keys({0: 0, 4.20: 0, 4.38: 1, 4.60: 1, 4.78: 0}, L)(t)
    base(p, 0.008 * math.sin(2 * w) + 0.004)
    p.move("pelvis", (0.035 * lf + 0.008 * math.sin(w), 0, 0))
    p.turn("pelvis", y=3 * y, z=-3 * lf)
    p.turn("spine_03", y=9 * y, x=2 * math.sin(2 * w) + 5 * vis)
    p.turn("neck_01", y=10 * y, x=6 * vis)
    p.turn("Head", y=20 * y, z=15 * z, x=2 + 6 * vis)
    p.turn("mask", x=-9 + 13 * vis)
    feet(p, FL, (0.185, -0.07 + 0.03 * lf, 0.11 * lf, 24 * lf, 14, 40 * lf))
    b = 0.010 * math.sin(2 * w + 0.7)
    for s, m in (("l", 1), ("r", -1)):
        hold(p, s, RH + V(-0.012 * tap, b + 0.02 * vis, 0.02 * vis), RP + V(-0.16 * tap - 0.03, 0, 0.10 * vis))


T_RUN = 0.52


def run(t, p):
    """High quick strides; everything above the hips stays where it is, rods folded back."""
    u = t / T_RUN
    w = 2 * math.pi * u
    k = keys({0.0: 0.2, 0.10: 1.0, 0.26: 0.0, 0.40: -0.7, 0.5: 0.2, 0.60: 1.0, 0.76: 0.0, 0.90: -0.7}, 1.0)(u)
    base(p, 0.035 + 0.030 * k)
    p.move("pelvis", (0.012 * math.sin(w), 0, 0.02))
    p.turn("pelvis", x=9, y=8 * math.cos(w), z=3 * math.sin(w))
    p.turn("spine_01", x=8 + 2 * k, y=-8 * math.cos(w))
    p.turn("spine_03", x=5 + 2 * k)
    p.turn("neck_01", x=-10 - 2 * k)
    p.turn("Head", x=-10 - 2 * k)
    p.turn("mask", x=-4 + 4 * math.sin(2 * w))
    q = []
    for off in (0.0, 0.5):
        z, y, tp = X.gait(u - off, 0.30, 0.38, -0.36, 0.24, (-16, 40))
        q.append((0.130, z, y, tp, 4, min(tp, 60) if y > 0 else 0))
    feet(p, q[0], q[1])
    for s, m in (("l", 1), ("r", -1)):
        g = m * math.cos(w)
        hold(p, s, V(0.270, 1.130 - 0.012 * k, 0.130 - 0.05 * g), V(0.10, 0.50, 0.85), pole=(0.8, -0.5, -0.9))


def cast(t, p):
    """The arc: a snap forward from the hips, both rods out and crossed at the tips, held shaking while
    the current runs, then flung apart."""
    o = keys({0: 0, 0.10: 1.0, 0.55: 1, 0.66: 0.75, 1.0: 0})(t)
    fl = keys({0: 0, 0.52: 0, 0.62: 1, 0.76: 0.7, 1.0: 0})(t)
    on = keys({0: 0, 0.08: 0, 0.12: 1, 0.52: 1, 0.56: 0, 1.0: 0})(t)
    j = on * math.sin(t * 2 * math.pi * 14)
    base(p, 0.085 * o - 0.03 * fl)
    p.move("pelvis", (0, 0, 0.10 * o - 0.05 * fl))
    p.turn("pelvis", x=8 * o)
    p.turn("spine_01", x=8 * o - 12 * fl)
    p.turn("spine_03", x=9 * o - 10 * fl + 0.7 * j, y=0.8 * j)
    p.turn("neck_01", x=-6 * o)
    p.turn("Head", x=2 - 6 * o + 10 * fl, z=1.0 * j)
    p.turn("mask", x=-9 + 14 * o - 22 * fl)
    st = keys({0: 0, 0.02: 0, 0.12: 1, 0.70: 1, 0.95: 0})(t)
    hop = keys({0: 0, 0.02: 0, 0.07: 1, 0.12: 0, 0.72: 0, 0.84: 1, 0.95: 0})(t)
    feet(p, (0.185, 0.06 + 0.20 * st, 0.06 * hop, 0, 10), (0.185, -0.07, 0, 14 * o, 14))
    a, b = V(0.120, 1.180, 0.400), V(-0.30, 0.55, 0.85)
    for s, m in (("l", 1), ("r", -1)):
        at = RH * (1 - o) + a * o + V(0.20, 0.10, -0.12) * fl + V(0.004, 0.005, 0.0) * j * m
        pt = norm(RP) * (1 - o) + norm(b) * o + V(0.75, 0.35, -0.10) * fl + V(0.02 * j, 0.02 * j * m, 0)
        hold(p, s, at, pt)


def attack(t, p):
    """Up close it just stabs: one rod, then a rake with the other. The first lands at 0.34 s."""
    wd = keys({0: 0, 0.20: 1, 0.26: 1, 0.34: 0, 1.0: 0})(t)
    h = keys({0: 0, 0.26: 0, 0.34: 1, 0.60: 0.8, 0.9: 0, 1.0: 0})(t)
    h2 = keys({0: 0, 0.36: 0, 0.50: 1, 0.66: 0.8, 0.95: 0, 1.0: 0})(t)
    base(p, 0.06 * h - 0.01 * wd)
    p.move("pelvis", (0, 0, -0.06 * wd + 0.16 * h))
    p.turn("pelvis", y=-14 * wd + 12 * h - 8 * h2)
    p.turn("spine_03", y=-18 * wd + 20 * h - 24 * h2, x=-6 * wd + 12 * h)
    p.turn("Head", y=22 * wd - 20 * h + 18 * h2, x=2 - 6 * h)
    p.turn("mask", x=-9 + 14 * h)
    st = keys({0: 0, 0.22: 0, 0.34: 1, 0.70: 1, 0.95: 0})(t)
    feet(p, (0.185, 0.06 + 0.22 * st, 0.08 * math.sin(math.pi * st), 0, 10), (0.185, -0.07, 0, 16 * h, 14))
    r = 1 - wd - h
    hold(p, "l", RH, RP + V(0.2, 0, 0) * h2)
    hold(p, "r", RH * (1 - wd - h) + V(0.240, 1.330, 0.080) * wd + V(0.020, 1.130, 0.460) * h, norm(RP) * r + V(0.05, 0.35, 0.93) * wd + V(0.10, 0.30, 0.95) * h)
    hold(p, "l", RH * (1 - h2) + V(0.050, 1.180, 0.430) * h2 + V(0.06, 0.10, -0.05) * h * (1 - h2), norm(RP) * (1 - h2) + V(-0.45, 0.35, 0.85) * h2)


def hit(t, p):
    k = keys({0: 0, 0.06: 1, 0.18: 0.6, 0.32: -0.15, 0.48: 0})(t)
    st = keys({0: 0, 0.05: 0, 0.14: 1, 0.26: 0, 0.48: 0})(t)
    base(p, 0.05 * k)
    p.move("pelvis", (0, 0, -0.07 * k))
    p.turn("pelvis", x=-7 * k)
    p.turn("spine_01", x=-10 * k)
    p.turn("spine_03", x=-8 * k, y=-10 * k, z=5 * k)
    p.turn("Head", x=2 + 14 * k, y=-10 * k, z=-14 * k)
    p.turn("mask", x=-9 - 26 * k)
    feet(p, FL, (0.185, -0.07 - 0.10 * k, 0.05 * st, 12 * st, 14))
    for s, m in (("l", 1), ("r", -1)):
        hold(p, s, RH + V(0.09, 0.07, -0.05) * k, RP + V(0.6, 0.1, 0) * k)


def death(t, p):
    """Shorts out: goes rigid and shakes with its rods flung wide, then drops where it stands and tips
    back over its coils. The mask falls shut."""
    a = keys({0: 0, 0.06: 1, 0.40: 0.9, 0.52: 0, 2.0: 0})(t)
    j = a * math.sin(t * 2 * math.pi * 13)
    f = keys({0: 0, 0.40: 0, 0.62: 0.62, 0.84: 1.04, 0.92: 0.95, 1.02: 1, 2.0: 1})(t)
    g = keys({0: 0, 0.56: 0, 0.86: 1.04, 0.95: 0.95, 1.06: 1, 2.0: 1})(t)
    tw = keys({0: 0, 1.28: 0, 1.33: 1, 1.40: 0, 1.46: 0.7, 1.54: 0, 2.0: 0})(t)
    base(p, -0.03 * a)
    p.move("pelvis", (0.006 * j - 0.03 * g, -0.640 * f, -0.03 * a - 0.14 * f))
    p.turn("pelvis", x=-8 * a - 30 * g, z=7 * f, y=8 * g)
    p.turn("spine_01", x=-10 * a - 20 * g + 1.5 * j)
    p.turn("spine_03", x=-10 * a - 12 * g, z=5 * g)
    p.turn("neck_01", x=-14 * a + 10 * g)
    p.turn("Head", x=2 - 12 * a + 38 * g, z=-26 * g + 3 * j, y=-16 * g)
    p.turn("mask", x=-9 - 34 * a + 15 * g)
    h = p.at("pelvis")
    u = min(max(f, 0), 1)
    feet(p, (0.185 + 0.10 * u, 0.06 + (h[2] + 0.44 - 0.06) * u, 0.015 * u + 0.02 * tw, -6 * u, 10 + 14 * u, -20 * u), (0.185 + 0.06 * u, -0.07 + (h[2] + 0.30 + 0.07) * u, 0.010 * u, 2 * u, 14 + 16 * u, 0))
    for s, m in (("l", 1), ("r", -1)):
        G, o = p.G[p.i("spine_03")], p.at("spine_03")
        at = RH + V(0.20, 0.14, -0.06) * a + V(0.004, 0.006, 0) * j
        pt = norm(RP) * (1 - a) + V(0.75, 0.45, 0.45) * a
        if g > 0.02:
            v = min(max(g, 0), 1)
            m_ = V(m, 1, 1)
            wq = o + G @ (at * m_ - CHN)
            wq = wq * (1 - v) + V(m * 0.420, 0.055, o[2] + 0.06 + 0.10 * m) * v
            wq[1] = max(wq[1], 0.05) + 0.012 * tw
            at = (G.T @ (wq - o) + CHN) * m_
            pt = G.T @ (G @ (pt * m_) * (1 - v) + V(m * 0.75, -0.015, 0.45 - 0.3 * m) * v) * m_
        hold(p, s, at, pt, pole=(0.8, -0.8 + 1.4 * max(g, 0), -0.5) if g < 0.5 else (0.7, 0.2, 0.7))


def clips(sk):
    return [Clip("ArcWelder_Idle", sk, 5.0, rig(idle), loop=True, springs=SPR), Clip("ArcWelder_Run", sk, T_RUN, rig(run), loop=True, springs=SPR), Clip("ArcWelder_Cast", sk, 1.0, rig(cast), springs=SPR), Clip("ArcWelder_Attack", sk, 1.0, rig(attack), springs=SPR),
            Clip("ArcWelder_HitReact", sk, 0.48, rig(hit), springs=SPR), Clip("ArcWelder_Death", sk, 2.0, rig(death), springs=SPR)]
