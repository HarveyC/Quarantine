"""The Breaker: the wall engineers' demolition rig, still working with nobody in the seat. Reverse-
kneed hydraulic legs, a pile driver for a right arm, a concrete crusher for a left, an empty roll
cage where the driver sat. Its dozer plate ("plate_front") and hip skirts ("skirts") are meshes of
their own, so it can shed them."""
import math

import numpy as np

import paint as M
from anim import Clip, keys
from build import Part, Skeleton
from sdf import Ball, Box, Cone, F, Half, Node, Plate, Ring, Rod, Union, euler, fbm, frame, norm, rect, smooth, tube

HIP, KNE, HOK, TOE = (np.array(p, float) for p in ((0.31, 1.33, -0.04), (0.385, 1.03, 0.31), (0.415, 0.47, -0.21), (0.425, 0.115, 0.03)))
SHO, ELB, WRI = (np.array(p, float) for p in ((0.80, 2.04, -0.10), (0.915, 1.53, -0.24), (0.90, 1.27, 0.36)))
MX = np.array([-1.0, 1, 1])
SHR, ELR, WRR = SHO * MX, ELB * MX, np.array([-0.915, 1.24, 0.34])
RD = norm(WRR - ELR)                 # the way the pile driver points
CD = norm(WRI - ELB)                 # and the crusher
RAM = ELR + RD * 0.56
CLAW = WRI + CD * 0.12
CU = norm(np.array([0, 1.0, 0]) - CD * CD[1])
CR = np.stack([CD, CU, np.cross(CD, CU)], 1)       # crusher frame: x forward, y up, z across
YEL, GUN = "bd9020", "3c3f43"
SEAT = np.array([0, 1.80, 0.16])


def bolts(pts, n, r=0.013, h=0.010):
    n = norm(n)
    return [Rod(np.asarray(p, float) - n * 0.004, np.asarray(p, float) + n * h, r, 0.002, sides=6) for p in pts]


def beam(a, b, w, d, z=(0, 0, 1), ch=0.018, ext=0.0, w2=None):
    """Box girder from a to b, `w` across and `d` deep; the edges are cut flat."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    ax = norm(b - a)
    a, b = a - ax * ext, b + ax * ext
    R = frame(b - a, z)
    if w2 is not None:
        L = np.linalg.norm(b - a) / 2
        return Plate([(-w / 2, -L), (w / 2, -L), (w2 / 2, L), (-w2 / 2, L)], d, (a + b) / 2, R, e=0.004, ch=ch)
    return Box((a + b) / 2, (w, np.linalg.norm(b - a), d), 0.004, R, ch=ch)


def drum(c, r, w, e=0.010, ax=(1, 0, 0)):
    ax = norm(ax)
    c = np.asarray(c, float)
    k = [Rod(c - ax * w / 2, c + ax * w / 2, r, e), Rod(c - ax * (w / 2 + 0.014), c + ax * (w / 2 + 0.014), r * 0.62, 0.005), Rod(c - ax * (w / 2 + 0.03), c + ax * (w / 2 + 0.03), r * 0.30, 0.004, sides=6)]
    R = frame(ax)
    for i in range(6):
        o = R @ np.array([math.cos(i * math.pi / 3), 0, math.sin(i * math.pi / 3)]) * r * 0.80
        k.append(Rod(c + o - ax * (w / 2 + 0.008), c + o + ax * (w / 2 + 0.008), r * 0.085 + 0.003, 0.002, sides=6))
    return Union(k)


# --- pistons: each half is its own bone and points at the other's pin --------------------------
# name: (bone of the cylinder end, its pin, bone of the rod end, its pin, cylinder radius); left side
PIST = {
    "knee": ("thigh_l", HIP + [0.02, -0.135, 0.175], "calf_l", KNE + [0.01, -0.235, -0.060], 0.050),
    "hock": ("calf_l", KNE + [0.0, -0.15, -0.255], "foot_l", HOK + [0.0, -0.165, -0.075], 0.048),
    "elbow": ("upperarm_l", SHO + [0.02, -0.12, -0.185], "lowerarm_l", ELB + CD * 0.10 + [0.0, -0.13, -0.10], 0.040),
}


def piston_parts(steel, chrome):
    out = []
    for nm, (ba, a, bb, b, r) in PIST.items():
        d = norm(b - a)
        L = np.linalg.norm(b - a)
        cyl = Union([Rod(a + d * 0.03, a + d * (L * 0.62), r, 0.005), Rod(a + d * (L * 0.62), a + d * (L * 0.62 + 0.022), r * 1.16, 0.004), Ring(a + d * L * 0.30, d, r, 0.005), drum(a, r * 0.95, 0.075, 0.005)])
        rod = Union([Rod(a + d * L * 0.40, b - d * 0.02, r * 0.52, 0.003), drum(b, r * 0.90, 0.070, 0.005), Rod(b - d * 0.075, b - d * 0.03, r * 0.72, 0.004)])
        out += [Part("cyl_" + nm, cyl, steel, "cyl_%s_l" % nm, 0.005, 520, mirror=True, uv=0.8), Part("rod_" + nm, rod, chrome, "rod_%s_l" % nm, 0.005, 360, mirror=True, uv=0.7)]
    return out


# --- skeleton ------------------------------------------------------------------------------------

def skeleton():
    sk = Skeleton()
    sk.add("root", None, (0, 0, 0))
    sk.add("pelvis", "root", (0, 1.33, -0.04), tail=(0, 1.5, -0.04))
    sk.add("spine_01", "pelvis", (0, 1.50, -0.04), tail=(0, 1.6, -0.04))        # the turret ring
    sk.add("spine_03", "spine_01", (0, 1.72, 0.0), tail=(0, 2.1, 0.0))
    sk.add("Head", "spine_03", (0, 2.44, 0.26), tail=(0, 2.6, 0.26))
    sk.add("muzzle", "Head", (0, 2.50, 0.45))
    sk.add("beacon", "spine_03", (-0.27, 2.42, -0.16), tail=(-0.27, 2.55, -0.16))
    sk.add("harness", "spine_03", SEAT + [0.10, 0.42, 0.0], tail=SEAT + [0.10, 0.10, 0.04])
    for s in "lr":
        m = np.array([1.0 if s == "l" else -1.0, 1, 1])
        wr = WRI if s == "l" else WRR
        sk.add("thigh_" + s, "pelvis", HIP * m, frame((KNE - HIP) * m), tail=KNE * m)
        sk.add("calf_" + s, "thigh_" + s, KNE * m, frame((HOK - KNE) * m), tail=HOK * m)
        sk.add("foot_" + s, "calf_" + s, HOK * m, frame((TOE - HOK) * m), tail=TOE * m)
        sk.add("ball_" + s, "foot_" + s, TOE * m, tail=TOE * m + [0, 0, 0.2])
        sk.add("upperarm_" + s, "spine_03", SHO * m, frame((ELB - SHO) * m), tail=ELB * m)
        sk.add("lowerarm_" + s, "upperarm_" + s, ELB * m, frame(wr - ELB * m), tail=wr)
        sk.add("hand_" + s, "lowerarm_" + s, wr, frame(wr - ELB * m), tail=wr + norm(wr - ELB * m) * 0.2)
    sk.add("ram", "lowerarm_r", RAM, frame(RD), tail=RAM + RD * 0.4)
    sk.add("jaw_a", "hand_l", CLAW, frame(CD), tail=CLAW + CD * 0.3)
    sk.add("jaw_b", "hand_l", CLAW, frame(CD), tail=CLAW + CD * 0.3)
    for nm, (ba, a, bb, b, r) in PIST.items():
        for s in "lr":
            m = np.array([1.0 if s == "l" else -1.0, 1, 1])
            sk.add("cyl_%s_%s" % (nm, s), ba[:-1] + s, a * m, frame((b - a) * m), tail=b * m)
            sk.add("rod_%s_%s" % (nm, s), bb[:-1] + s, b * m, frame((a - b) * m), tail=a * m)
    return sk


# --- sculpt: legs ----------------------------------------------------------------------------------

def side_plate(poly, t, x, e=0.004, ch=0.010):
    """A plate seen from the side: `poly` in (z, y), at `x`."""
    return Plate([(-a, b) for a, b in poly], t, (x, 0, 0), euler(0, 90), e=e, ch=ch)


def hull(a, ra, b, rb, n=7):
    """Outline (z, y) round two circles: the shape of a link plate."""
    a, b = np.array([a[2], a[1]]), np.array([b[2], b[1]])
    d = b - a
    t0 = math.atan2(d[1], d[0])
    k = math.acos(max(-1, min(1, (ra - rb) / np.linalg.norm(d))))
    out = [a + ra * np.array([math.cos(t0 + x), math.sin(t0 + x)]) for x in np.linspace(k, 2 * math.pi - k, n)]
    out += [b + rb * np.array([math.cos(t0 + x), math.sin(t0 + x)]) for x in np.linspace(-k, k, n)]
    return [tuple(p) for p in out]


def thigh():
    out = hull(HIP, 0.175, KNE, 0.125)
    k = [side_plate(out, 0.034, HIP[0] + 0.105), side_plate(hull(HIP, 0.16, KNE, 0.115), 0.034, HIP[0] - 0.055)]
    k += [beam(HIP + (KNE - HIP) * 0.18 + [0.015, 0, 0], HIP + (KNE - HIP) * 0.80 + [0.0, 0, 0], 0.17, 0.17, ch=0.025)]
    return Union(k)


def thigh_steel():
    k = [drum(HIP + [0.02, 0, 0], 0.135, 0.235), drum(KNE + [-0.035, 0, 0], 0.098, 0.27)]
    c = HIP + (KNE - HIP) * 0.5 + [0.1275, 0, 0]
    d = norm(KNE - HIP) * [0, 1, 1]
    u = np.array([0, d[2], -d[1]])
    k += bolts([c + d * i + u * j for i in (-0.08, 0.0, 0.08) for j in (-0.055, 0.055)], (1, 0, 0), 0.012, 0.008)
    k += [tube([HIP + [0.06, 0.10, -0.12], HIP + [0.14, 0.0, -0.17], HIP + [0.12, -0.16, -0.05], KNE + [0.05, -0.05, -0.15], KNE + [0.045, -0.2, -0.17]], 0.013, n=14)]
    return Union(k)


def calf():
    d = norm(HOK - KNE)
    k = [beam(KNE + d * 0.02, HOK - d * 0.04, 0.190, 0.200, ch=0.040, w2=0.145), beam(KNE + d * 0.10 + [0, 0.0, -0.07], HOK - d * 0.12 + [0, 0.02, -0.05], 0.10, 0.11, ch=0.018)]
    return Union(k).cut(Box(KNE + d * 0.36 + [0.105, 0, 0], (0.05, 0.22, 0.06), 0.01, frame(d))).cut(Box(KNE + d * 0.36 - [0.105, 0, 0], (0.05, 0.22, 0.06), 0.01, frame(d)))


def shin_plate():
    d = norm(HOK - KNE)
    n = norm(np.cross(d, (1, 0, 0)))
    n = n if n[2] > 0 else -n
    R = np.stack([np.cross(-d, n), -d, n], 1)
    c = KNE + d * 0.28 + n * 0.130
    k = [Plate([(-0.105, -0.275), (0.105, -0.275), (0.150, 0.02), (0.150, 0.20), (0.100, 0.28), (-0.100, 0.28), (-0.150, 0.20), (-0.150, 0.02)], 0.028, c, R, e=0.004, bend_x=0.22, ch=0.010)]
    k += [Plate([(-0.040, -0.20), (0.040, -0.20), (0.058, 0.12), (-0.058, 0.12)], 0.022, c + n * 0.016, R, e=0.003, bend_x=0.20, ch=0.008)]
    k += [Ball(KNE + n * 0.050 - d * 0.01, (0.145, 0.130, 0.115), R).both(Half(KNE + n * 0.070, -n)).both(Half(KNE + d * 0.085, d)).both(Box(KNE + n * 0.09, (0.21, 0.24, 0.14), 0.02, R))]     # knee cop
    return Union(k)


def calf_steel():
    d = norm(HOK - KNE)
    n = np.array([0, -d[2], d[1]]) * -1
    k = [drum(HOK, 0.100, 0.245)]
    k += bolts([KNE + d * a + n * 0.145 + [sx * 0.105, 0, -0.018] for a in (0.10, 0.45) for sx in (-1, 1)], n, 0.012, 0.012)
    return Union(k)


def foot():
    d = norm(TOE - HOK)
    k = [beam(HOK + d * 0.02, TOE - d * 0.015, 0.165, 0.170, ch=0.030), side_plate(hull(HOK, 0.088, HOK + d * 0.17 + [0, 0, -0.035], 0.062), 0.130, HOK[0])]
    return Union(k)


def _big(node):
    """The pads were drawn small: 1.28 times wider and longer round the ankle, no taller."""
    return _Wide(node, F([TOE[0], 0, TOE[2]]), 1.28)


class _Wide(Node):
    def __init__(self, a, c, k):
        self.a, self.c, self.k = a, c, F([k, 1, k])
        self.bb = ((a.bb[0] - c) * self.k + c, (a.bb[1] - c) * self.k + c)

    def d(self, P):
        return self.a.d((P - self.c) / self.k + self.c)


def pad():
    """The foot: two splayed toes and a heel spur on a hinged pad."""
    c = np.array([TOE[0], 0, TOE[2]])
    k = [Box(c + [0, 0.085, 0.0], (0.235, 0.070, 0.24), 0.008, ch=0.02)]
    for sx in (-1, 1):
        R = euler(0, sx * 11)
        k += [Plate([(-0.062, -0.02), (0.062, -0.02), (0.068, 0.17), (0.040, 0.235), (-0.040, 0.235), (-0.068, 0.17)], 0.060, c + [sx * 0.072, 0.066, 0.085], R @ euler(90 + 5) @ np.diag([1, 1, -1.0]), e=0.005, ch=0.014)]
    k += [Plate([(-0.055, 0), (0.055, 0), (0.036, 0.16), (-0.036, 0.16)], 0.055, c + [0, 0.066, -0.095], euler(90 - 5) @ np.diag([1, -1, 1.0]) @ np.diag([1, 1, 1.0]), e=0.005, ch=0.012)]
    return Union(k)


def treads():
    c = np.array([TOE[0], 0, TOE[2]])
    k = []
    for sx in (-1, 1):
        R = euler(0, sx * 11)
        o = c + np.array([sx * 0.072, 0, 0.085])
        s = Box(o + R @ np.array([0, 0.021, 0.105]), (0.142, 0.040, 0.265), 0.006, R)
        for i in range(6):
            s = s.cut(Box(o + R @ np.array([0, 0.004, -0.005 + i * 0.044]), (0.2, 0.026, 0.014), 0.001, R))
        k.append(s)
    s = Box(c + [0, 0.021, -0.155], (0.112, 0.040, 0.20), 0.006)
    for i in range(4):
        s = s.cut(Box(c + [0, 0.004, -0.225 + i * 0.044], (0.2, 0.026, 0.014), 0.001))
    k.append(s)
    return Union(k)


def pad_steel():
    c = np.array([TOE[0], 0, TOE[2]])
    k = [drum(TOE + [0, 0.025, 0], 0.074, 0.225)]
    k += bolts([c + [sx * 0.125, 0.118, z] for sx in (-1, 1) for z in (-0.11, 0.11)], (0, 1, 0), 0.015, 0.010)
    return Union(k)


# --- hull ------------------------------------------------------------------------------------------

def pelvis():
    p = [(-0.27, 0), (-0.20, -0.135), (0.20, -0.135), (0.27, 0), (0.27, 0.10), (-0.27, 0.10)]
    k = [Plate(p, 0.40, (0, 1.36, -0.04), None, e=0.006, ch=0.03), Box((0, 1.27, 0.185), (0.22, 0.15, 0.06), 0.005, ch=0.015)]
    return Union(k)


def pelvis_steel():
    k = [Rod((-0.24, HIP[1], HIP[2]), (0.24, HIP[1], HIP[2]), 0.095, 0.008), Rod((0, 1.45, -0.04), (0, 1.50, -0.04), 0.285, 0.006), Rod((0, 1.50, -0.04), (0, 1.54, -0.04), 0.255, 0.004)]
    k += [Rod((math.cos(a) * 0.268, 1.49, -0.04 + math.sin(a) * 0.268), (math.cos(a) * 0.268, 1.513, -0.04 + math.sin(a) * 0.268), 0.012, 0.002, sides=6) for a in np.linspace(0, 2 * math.pi, 20, endpoint=False)]
    k += [Rod((sx * 0.07, 1.27, 0.2), (sx * 0.07, 1.27, 0.245), 0.022, 0.004) for sx in (-1, 1)]
    return Union(k)


def deck():
    """Floor of the cab and the frame that carries the engine and the arms."""
    k = [Plate([(-0.40, -0.52), (0.40, -0.52), (0.45, -0.40), (0.45, 0.34), (0.36, 0.44), (-0.36, 0.44), (-0.45, 0.34), (-0.45, -0.40)], 0.10, (0, 1.605, 0), euler(-90) @ np.diag([1, -1, -1.0]), e=0.005, ch=0.018)]
    k += [Box((0, 1.70, 0.40), (0.68, 0.16, 0.07), 0.005, ch=0.02)]                                     # front sill
    k += [Box((sx * 0.405, 1.78, 0.18), (0.060, 0.30, 0.46), 0.005, ch=0.016) for sx in (-1, 1)]          # half doors
    return Union(k).cut(Box((0, 1.70, 0.44), (0.40, 0.05, 0.05), 0.008))


def engine_cover():
    p = [(-0.60, 1.66), (-0.60, 2.10), (-0.50, 2.27), (-0.10, 2.30), (-0.10, 1.66)]
    b = side_plate(p, 0.80, 0, e=0.006, ch=0.035)
    for i in range(6):                                                                                   # louvres down both flanks
        b = b.cut(Box((0, 1.80 + i * 0.052, -0.36), (0.9, 0.020, 0.24), 0.004, euler(18)).both(Union([Box((sx * 0.41, 1.93, -0.36), (0.05, 0.6, 0.6), 0.001) for sx in (-1, 1)])))
    b = b.cut(Box((0, 1.90, -0.61), (0.56, 0.36, 0.08), 0.01))                                           # radiator mouth
    b = b.cut(Box((0, 2.29, -0.30), (0.40, 0.05, 0.20), 0.008))
    return b


def engine_steel():
    k = [Box((0, 1.90, -0.575), (0.57, 0.37, 0.02), 0.002)]
    k += [Box((x, 1.90, -0.592), (0.012, 0.36, 0.022), 0.002) for x in np.linspace(-0.25, 0.25, 11)]
    k += [Box((0, y, -0.602), (0.56, 0.018, 0.016), 0.002) for y in (1.80, 2.0)]
    k += [Ring((0, 1.90, -0.606), (0, 0, 1), 0.155, 0.010), Rod((0, 1.90, -0.62), (0, 1.90, -0.58), 0.045, 0.004)]
    k += [Box((x, 2.27, -0.30), (0.026, 0.03, 0.19), 0.004) for x in np.linspace(-0.16, 0.16, 6)]
    k += [Box((0, 1.665, -0.63), (0.70, 0.13, 0.12), 0.006, ch=0.025)]                                    # counterweight
    k += [Rod((sx * 0.25, 1.665, -0.72), (sx * 0.25, 1.665, -0.65), 0.028, 0.004) for sx in (-1, 1)]
    # arm yokes
    for sx in (-1, 1):
        k += [Box((sx * 0.50, 2.03, -0.12), (0.24, 0.24, 0.27), 0.005, ch=0.03), Rod((sx * 0.56, 2.04, -0.10), (sx * 0.665, 2.04, -0.10), 0.155, 0.008)]
        k += [Rod((sx * (0.614), 2.04 + math.cos(a) * 0.125, -0.10 + math.sin(a) * 0.125), (sx * 0.676, 2.04 + math.cos(a) * 0.125, -0.10 + math.sin(a) * 0.125), 0.012, 0.002, sides=6) for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)]
    return Union(k)


def cage():
    """Roll cage: posts, roof frame and cross bracing round the empty seat."""
    r = 0.026
    k = []
    for sx in (-1, 1):
        k += [tube([(sx * 0.40, 1.70, 0.40), (sx * 0.385, 2.02, 0.42), (sx * 0.355, 2.33, 0.33)], r, k=0.01, n=8), Rod((sx * 0.36, 1.70, -0.09), (sx * 0.355, 2.36, -0.09), r, 0.006), Rod((sx * 0.355, 2.34, 0.33), (sx * 0.355, 2.34, -0.10), r, 0.006),
              Rod((sx * 0.402, 1.95, 0.40), (sx * 0.36, 1.95, -0.09), r * 0.72, 0.004)]
        k += [Ball((sx * 0.355, 2.335, 0.33), 0.033)]
    k += [Rod((-0.355, 2.335, 0.33), (0.355, 2.335, 0.33), r, 0.006), Rod((-0.39, 1.98, 0.42), (0.39, 1.98, 0.42), r * 0.72, 0.004), Rod((-0.30, 1.98, 0.42), (-0.12, 2.33, 0.335), r * 0.6, 0.004), Rod((0.30, 1.98, 0.42), (0.12, 2.33, 0.335), r * 0.6, 0.004)]
    return Union(k)


def roof():
    k = [Plate([(-0.40, -0.13), (0.40, -0.13), (0.40, 0.33), (0.34, 0.42), (-0.34, 0.42), (-0.40, 0.33)], 0.045, (0, 2.385, 0), euler(-90) @ np.diag([1, -1, -1.0]), e=0.005, ch=0.014)]
    k += [Box((0, 2.413, 0.0), (0.44, 0.022, 0.14), 0.004, ch=0.01)]
    return Union(k)


def seat():
    s = SEAT
    k = [Box(s + [0, -0.03, 0.02], (0.36, 0.10, 0.34), 0.035), Box(s + [0, 0.20, -0.15], (0.34, 0.46, 0.09), 0.035, euler(-8)), Box(s + [0, 0.47, -0.17], (0.20, 0.12, 0.075), 0.028, euler(-8))]
    for sx in (-1, 1):
        k += [Box(s + [sx * 0.14, 0.17, -0.105], (0.05, 0.40, 0.045), 0.018, euler(-8)), Box(s + [sx * 0.15, 0.03, 0.04], (0.055, 0.05, 0.30), 0.020)]
    b = Union(k, 0.012)
    return b


def seat_steel():
    s = SEAT
    k = [Box(s + [0, -0.115, 0.02], (0.24, 0.09, 0.24), 0.006, ch=0.01)]
    for sx in (-1, 1):       # armrest consoles and their sticks, left just as they were
        k += [Box(s + [sx * 0.255, 0.06, 0.08], (0.08, 0.06, 0.26), 0.008, ch=0.012), Rod(s + [sx * 0.255, 0.08, 0.17], s + [sx * (0.255 - 0.02), 0.20, 0.19 - 0.03 * sx], 0.010, 0.002), Ball(s + [sx * (0.255 - 0.021), 0.215, 0.192 - 0.03 * sx], (0.021, 0.030, 0.021))]
    k += [Box(s + [0, 0.06, 0.27], (0.30, 0.16, 0.05), 0.008, euler(-28), ch=0.01)]
    return Union(k)


def harness():
    """A belt cut through, swinging where the driver was."""
    a = SEAT + [0.10, 0.42, 0.0]
    return Union([tube([a, a + [0.01, -0.12, 0.035], a + [-0.01, -0.24, 0.03], a + [0.0, -0.33, 0.05]], 0.016, flat=(1.0, 0.25), n=8), Box(a + [0, -0.35, 0.05], (0.044, 0.05, 0.014), 0.004)])


def stacks():
    k = []
    for sx, h in ((-1, 2.86), (1, 2.76)):
        x, z = sx * 0.29, -0.44
        s = Rod((x, 2.16, z), (x, h, z), 0.050, 0.004).cut(Rod((x, h - 0.10, z), (x, h + 0.02, z), 0.040, 0.001)).both(Half((x, h - 0.03, z), (0, 0.8, 0.6)))
        k += [s, Rod((x, 2.24, z), (x, 2.27, z), 0.066, 0.004), Rod((x, h - 0.12, z), (x, h - 0.10, z), 0.056, 0.003)]
        g = Rod((x, 2.32, z), (x, h - 0.17, z), 0.071, 0.003).cut(Rod((x, 2.30, z), (x, h - 0.15, z), 0.063, 0.001))
        for i in range(5):
            for j in range(9):
                a = j * 2 * math.pi / 9 + i * 0.35
                g = g.cut(Ball((x + math.cos(a) * 0.067, 2.36 + i * 0.056, z + math.sin(a) * 0.067), 0.016))
        k.append(g)
    return Union(k)


def hoses():
    k = []
    for sx in (-1, 1):
        k += [tube([(sx * 0.33, 1.72, -0.50), (sx * 0.52, 1.74, -0.46), (sx * 0.62, 1.88, -0.32), (sx * 0.60, 2.02, -0.26)], 0.022, n=12), tube([(sx * 0.30, 1.70, -0.54), (sx * 0.50, 1.66, -0.52), (sx * 0.665, 1.84, -0.36), (sx * 0.62, 2.10, -0.24)], 0.016, n=12)]
        k += [tube([(sx * 0.20, 1.58, -0.38), (sx * 0.24, 1.50, -0.42), (sx * 0.22, 1.42, -0.32), (sx * 0.18, 1.38, -0.22)], 0.020, n=10)]
        for p in ((0.52, 1.74, -0.46), (0.62, 1.88, -0.32)):
            k += [Ball((sx * p[0], p[1], p[2]), 0.029)]
    return Union(k)


def head():
    c = np.array([0, 2.49, 0.28])
    b = Box(c, (0.30, 0.150, 0.22), 0.006, ch=0.03) | Box(c + [0, -0.085, -0.02], (0.12, 0.05, 0.12), 0.005) | Box(c + [0, 0.082, 0.02], (0.34, 0.020, 0.27), 0.004, ch=0.006)
    b = b.cut(Rod(c + [-0.065, 0, 0.09], c + [-0.065, 0, 0.14], 0.056, 0.002)).cut(Rod(c + [0.055, 0.020, 0.09], c + [0.055, 0.020, 0.14], 0.032, 0.002)).cut(Rod(c + [0.105, -0.035, 0.09], c + [0.105, -0.035, 0.14], 0.020, 0.002))
    return b | Ring(c + [-0.065, 0, 0.110], (0, 0, 1), 0.056, 0.008) | Ring(c + [0.055, 0.020, 0.110], (0, 0, 1), 0.032, 0.005)


def eye():
    c = np.array([0, 2.49, 0.28])
    return Union([Ball(c + [-0.065, 0, 0.076], (0.050, 0.050, 0.030)), Ball(c + [0.055, 0.020, 0.082], (0.029, 0.029, 0.016)), Ball(c + [0.105, -0.035, 0.086], (0.018, 0.018, 0.012))])


def lamp_pos():
    return [(sx * x, 2.445, 0.405 - 0.03 * (x > 0.25)) for sx in (-1, 1) for x in (0.225, 0.325)]


def lamps():
    return Union([Rod((x, y, z - 0.052), (x, y, z), 0.044, 0.006) | Box((x, y - 0.045, z - 0.03), (0.02, 0.05, 0.03), 0.002) for x, y, z in lamp_pos()])


def lamp_glass():
    k = [Rod((x, y, z - 0.01), (x, y, z + 0.004), 0.036, 0.003) for x, y, z in lamp_pos()]
    return Union(k)


def beacon():
    return Rod((-0.27, 2.42, -0.16), (-0.27, 2.50, -0.16), 0.040, 0.018)


# --- arms ------------------------------------------------------------------------------------------

def upper_arm():
    d = norm(ELB - SHO)
    k = [beam(SHO + d * 0.02, ELB - d * 0.02, 0.165, 0.185, ch=0.028, w2=0.135)]
    k += [side_plate(hull(SHO, 0.165, SHO + d * 0.20, 0.12), 0.040, SHO[0] + 0.075, ch=0.012)]
    return Union(k)


def shoulder_guard():
    c = SHO + np.array([0.07, 0.055, 0])
    b = Box(c, (0.30, 0.34, 0.42), 0.006, euler(0, 0, -7), ch=0.075)
    b = b.cut(Box(c + [-0.045, -0.075, 0], (0.30, 0.34, 0.36), 0.01, euler(0, 0, -7)))
    return b | Box(c + [0.03, 0.175, 0], (0.13, 0.02, 0.20), 0.004, euler(0, 0, -7), ch=0.006)


def arm_steel():
    k = [drum(SHO, 0.112, 0.21), drum(ELB, 0.105, 0.235)]
    c = SHO + np.array([0.21, 0.04, 0])
    k += bolts([c + [0.014 + 0.006 * (dy < 0), dy, dz] for dy in (-0.05, 0.07) for dz in (-0.10, 0.10)], (1, -0.12, 0), 0.014, 0.012)
    return Union(k)


def driver():
    """The pile driver: a breech, a slotted barrel between four guide rods."""
    e, d = ELR, RD
    R = frame(d, (0, 1, 0))
    k = [Rod(e - d * 0.24, e + d * 0.10, 0.150, 0.012), Rod(e - d * 0.29, e - d * 0.23, 0.110, 0.010), Rod(e + d * 0.10, e + d * 0.60, 0.128, 0.006), Rod(e + d * 0.58, e + d * 0.65, 0.172, 0.010), Rod(e + d * 0.08, e + d * 0.13, 0.172, 0.008)]
    for a in (45, 135, 225, 315):
        o = R @ np.array([math.cos(math.radians(a)), 0, math.sin(math.radians(a))]) * 0.150
        k += [Rod(e + d * 0.10 + o, e + d * 0.62 + o, 0.020, 0.003), Rod(e + d * 0.645 + o, e + d * 0.668 + o, 0.026, 0.002, sides=6)]
    b = Union(k)
    for a in range(5):
        b = b.cut(Ring(e - d * (0.05 + a * 0.035), d, 0.152, 0.007))
    return b.cut(Rod(e + d * 0.50, e + d * 0.70, 0.094, 0.002))


def driver_cover():
    e, d = ELR, RD
    s = Rod(e + d * 0.17, e + d * 0.53, 0.188, 0.008)
    s = s.cut(Rod(e + d * 0.15, e + d * 0.55, 0.174, 0.002))
    up = frame(d, (0, 1, 0))[:, 2]
    s = s.cut(Box(e + d * 0.35 - up * 0.17, (0.17, 0.5, 0.14), 0.01, frame(d, (0, 1, 0))))      # open below
    for sx in (-1, 1):
        s = s.cut(Box(e + d * 0.35 + np.array([sx * 0.18, 0, 0]), (0.05, 0.20, 0.045), 0.018, frame(d, (0, 1, 0))))
    return s


def ram():
    d = RD
    k = [Rod(RAM - d * 0.34, RAM + d * 0.16, 0.082, 0.004)]
    k += [Rod(RAM + d * 0.12, RAM + d * 0.17, 0.125, 0.008), Rod(RAM + d * 0.165, RAM + d * 0.37, 0.215, 0.022, sides=8)]
    b = Union(k)
    R = frame(d, (0, 1, 0))
    for i in (-1, 0, 1):                          # the face is scored so it bites, the edge chewed
        for ax in (0, 2):
            o = np.zeros(3)
            o[ax] = i * 0.105
            sz = [0.5, 0.036, 0.5]
            sz[ax] = 0.020
            b = b.cut(Box(RAM + d * 0.37 + R @ o, sz, 0.004, R))
    b = b.cut(Ring(RAM + d * 0.225, d, 0.212, 0.010)).cut(Ring(RAM + d * 0.27, d, 0.212, 0.010))
    return b.disp(lambda P: -np.maximum(0, fbm(P, 11, 2) - 0.60) * 0.09, 0.002)


def crusher_arm():
    e, d = ELB, CD
    k = [beam(e - d * 0.10, WRI - d * 0.02, 0.215, 0.235, z=(0, 1, 0), ch=0.04), beam(e + d * 0.06, WRI - d * 0.10, 0.265, 0.140, z=(0, 1, 0), ch=0.02)]
    return Union(k)


def crusher_steel():
    d = CD
    k = [Rod(WRI - d * 0.04, WRI + d * 0.03, 0.140, 0.008), Rod(WRI + d * 0.03, WRI + d * 0.07, 0.112, 0.004), drum(CLAW, 0.090, 0.29, ax=CR[:, 2])]
    k += [Box(CLAW - d * 0.02 + CR[:, 2] * z, (0.19, 0.21, 0.036), 0.005, CR, ch=0.025) for z in (-0.125, 0.125)]
    k += [Rod(WRI + d * 0.0 + CR @ np.array([0, math.cos(a), math.sin(a)]) * 0.098, WRI + d * 0.045 + CR @ np.array([0, math.cos(a), math.sin(a)]) * 0.098, 0.012, 0.002, sides=6) for a in np.linspace(0, 2 * math.pi, 8, endpoint=False)]
    return Union(k)


JAW = 1.32


def jaw(up):
    """Half of the crusher: a hooked jaw with a row of teeth."""
    s = 1 if up else -1
    p = [(-0.03, -0.03), (-0.02, 0.10), (0.10, 0.195), (0.27, 0.205), (0.40, 0.13), (0.47, -0.005), (0.415, 0.020), (0.35, 0.075), (0.22, 0.085), (0.12, 0.045), (0.05, -0.04)]
    p = [(x * JAW, y * s * JAW) for x, y in p]
    zs = (-0.072, 0.072) if up else (0.0,)
    k = [Plate(p, 0.046 if up else 0.086, CLAW + CR[:, 2] * z, CR, e=0.004, ch=0.010) for z in zs]
    w = 0.190 if up else 0.150
    for x, y in ((0.145, 0.055), (0.225, 0.075), (0.305, 0.070)):
        c = CLAW + CR @ np.array([x, y * s, 0]) * JAW
        k += [Plate([(-0.030, 0.02), (0.030, 0.02), (0.012, -0.046), (-0.012, -0.046)], w, c, CR @ np.diag([1, s, s * 1.0]), e=0.003, ch=0.004)]
    k += [Cone(CLAW + CR @ np.array([0.43, 0.06 * s, 0]) * JAW, CLAW + CR @ np.array([0.485, -0.025 * s, 0]) * JAW, 0.040, 0.012, (1.6 if up else 1.1, 1), CR[:, 0])]
    k += [Box(CLAW + CR @ np.array([0.16, 0.150 * s, 0]) * JAW, (0.22, 0.06, w * 0.9), 0.006, CR, ch=0.012)]
    return Union(k)


# --- what it sheds -----------------------------------------------------------------------------------

def dozer():
    """The plate: a slab off a dozer blade bolted over the cage, slotted for the driver to see out."""
    p = [(0.0, -0.50), (0.40, -0.50), (0.56, -0.34), (0.60, 0.10), (0.52, 0.34), (0.36, 0.42), (0.0, 0.42)]
    c = np.array([0, 1.97, 0.60])
    b = Plate(p, 0.062, c, euler(-5), e=0.006, bend_x=1.05, bend_y=2.4, ch=0.014, sym=True)
    k = [b]
    for x in (-0.36, 0.0, 0.36):
        k.append(Plate([(-0.030, -0.42), (0.030, -0.42), (0.030, 0.07), (-0.030, 0.07)], 0.050, c + [x, 0, 0.036 - x * x / 2.1], euler(-5, x * 50), e=0.004, bend_y=2.4, ch=0.012))
    k.append(Plate(rect(1.02, 0.060, 0.012), 0.046, c + [0, 0.095, 0.034], euler(-5), e=0.004, bend_x=1.05, ch=0.012))
    k.append(Plate(rect(0.92, 0.075, 0.015), 0.080, c + [0, -0.455, 0.030], euler(8), e=0.005, bend_x=1.05, ch=0.018))     # cutting lip
    d = Union(k).cut(Plate(rect(0.52, 0.052, 0.012), 0.3, c + [0, 0.225, 0], None, e=0.003))

    def dents(P):
        return -np.maximum(0, fbm(P, 5.5, 2, off=3) - 0.60) * 0.16
    return d.disp(dents, 0.002)


def dozer_steel():
    c = np.array([0, 1.97, 0.60])
    k = []
    for sx in (-1, 1):
        for x, y in ((0.50, 0.27), (0.54, 0.05), (0.52, -0.25), (0.30, 0.355), (0.12, 0.355), (0.20, -0.30)):
            z = 0.030 - x * x / 2.1 - y * 0.087
            k.append(Rod(c + [sx * x, y, z - 0.01], c + [sx * (x + 0.012 * x), y, z + 0.022], 0.019, 0.003, sides=6))
        k += [Box((sx * 0.37, 2.20, 0.485), (0.07, 0.09, 0.20), 0.005, ch=0.012), Box((sx * 0.37, 1.70, 0.495), (0.07, 0.09, 0.19), 0.005, ch=0.012)]
    return Union(k)


def skirts():
    k = []
    for sx in (-1, 1):
        p = [(-0.36, 0.10), (-0.39, -0.14), (-0.24, -0.34), (0.21, -0.34), (0.39, -0.12), (0.36, 0.10)]
        R = euler(0, 90) @ euler(0, 0, 0)
        side = Plate(p, 0.036, (sx * 0.635, 1.37, 0.0), euler(0, 0, sx * 6) @ euler(0, sx * 90), e=0.005, ch=0.011)
        rib = Plate([(-0.22, 0.018), (-0.22, -0.018), (0.22, -0.018), (0.22, 0.018)], 0.034, (sx * 0.658, 1.335, 0.0), euler(0, 0, sx * 6) @ euler(0, sx * 90), e=0.004, ch=0.010)
        k += [side, rib]
    k += [Plate([(-0.20, 0.10), (-0.22, -0.14), (-0.12, -0.24), (0.12, -0.24), (0.22, -0.14), (0.20, 0.10)], 0.036, (0, 1.36, 0.315), euler(-9), e=0.005, ch=0.011)]
    k += [Plate([(-0.24, 0.10), (-0.26, -0.14), (-0.15, -0.25), (0.15, -0.25), (0.26, -0.14), (0.24, 0.10)], 0.036, (0, 1.37, -0.395), euler(9), e=0.005, ch=0.011)]
    return Union(k).disp(lambda P: -np.maximum(0, fbm(P, 7, 2, off=9) - 0.62) * 0.12, 0.002)


def skirts_steel():
    k = []
    for sx in (-1, 1):
        k += [Box((sx * 0.45, 1.44, z), (0.34, 0.036, 0.050), 0.004) for z in (-0.19, 0.17)]
        k += bolts([(sx * 0.632, 1.43, z) for z in (-0.25, -0.12, 0.0, 0.12, 0.25)], (sx, 0.15, 0), 0.016, 0.028)
    k += [Box((0, 1.44, 0.245), (0.10, 0.04, 0.12), 0.004), Box((0, 1.45, -0.32), (0.12, 0.04, 0.13), 0.004)]
    k += bolts([(x, 1.42, 0.322) for x in (-0.14, 0.14)], (0, 0.1, 1), 0.016, 0.022) + bolts([(x, 1.42, -0.402) for x in (-0.17, 0.17)], (0, 0.1, -1), 0.016, 0.022)
    return Union(k)


# --- paint --------------------------------------------------------------------------------------------

def hazard(where, w=0.115, skew=1.0):
    """Black and yellow diagonals where where(P) is 1."""
    def f(c):
        P = c.P
        h = np.where(np.abs(c.N[:, 0]) > 0.8, P[:, 2], P[:, 0])
        s = ((h * skew + P[:, 1]) / w) % 1.0
        on = smooth(0.0, 0.03, s) * smooth(0.52, 0.49, s)
        k = where(P)
        c.col = M.mix(c.col, M.rgb("d8a526") * (0.85 + 0.2 * fbm(P, 9))[:, None], k)
        c.col = M.mix(c.col, F([0.045, 0.045, 0.048]), on * k)
    return f


DIGIT = {"0": ["111", "101", "101", "101", "111"], "7": ["111", "001", "010", "010", "010"], "1": ["010", "110", "010", "010", "111"], "2": ["111", "001", "111", "100", "111"], "3": ["111", "001", "111", "001", "111"],
         "4": ["101", "101", "111", "001", "001"], "5": ["111", "100", "111", "001", "111"], "6": ["111", "100", "111", "101", "111"], "8": ["111", "101", "111", "101", "111"], "9": ["111", "101", "111", "001", "111"]}


def stencil(text, at, right, up, h, col="d8d2c2"):
    """Unit number sprayed on through a stencil."""
    at, right, up = F(at), F(right), F(up)
    n = np.cross(right, up)

    def f(c):
        q = c.P - at
        x, y = q @ right / (h / 5), q @ up / (h / 5)
        on = np.zeros(len(q), F)
        for i, ch in enumerate(text):
            for r, row in enumerate(DIGIT[ch]):
                for k, b in enumerate(row):
                    if b == "1":
                        on = np.maximum(on, smooth(0.55, 0.47, np.abs(x - i * 4 - k)) * smooth(0.55, 0.47, np.abs(y - (2 - r))))
        on = on * (c.N @ n > 0.5) * smooth(0.36, 0.50, fbm(c.P, 45, 3, off=6))
        c.col = M.mix(c.col, M.rgb(col), on * 0.92)
    return f


def both(*fns):
    def f(c):
        for g in fns:
            g(c)
    return f


def soot(c):
    M.metal("4b4038", 0.7, heat=0.9)(c)
    c.col *= (1 - 0.85 * smooth(2.62, 2.80, c.P[:, 1]))[:, None]


def yellow(wear=0.85, stripes=None, col=YEL):
    return M.painted(col, wear, primer="4c3320", steel="77736b", rough=0.52, dust=0.4, top=0.7, stripes=stripes, streaks=0.35)


def parts():
    steel, dark = M.metal(GUN, 0.45, edge="98948c", heat=0.35, dust=0.4), M.painted("2f3236", 0.9, primer="4c3320", steel="77736b", dust=0.4, top=0.6)
    chrome, rub = M.metal("8f9296", 0.22, edge="c9c7c0", m=0.95, dust=0.12), M.rubber("191a1b", dust=0.4)
    ram_paint = M.metal("77746d", 0.5, edge="cbc7bd", heat=0.35, dust=0.3)
    out = [
        Part("thigh", thigh(), yellow(), "thigh_l", 0.008, 900, mirror=True),
        Part("thigh_steel", thigh_steel(), steel, "thigh_l", 0.006, 1500, mirror=True, uv=0.8),
        Part("calf", calf(), dark, "calf_l", 0.008, 700, mirror=True, uv=0.8),
        Part("shin", shin_plate(), yellow(1.1, hazard(lambda P: smooth(0.70, 0.695, P[:, 1]))), "calf_l", 0.006, 900, mirror=True),
        Part("calf_steel", calf_steel(), steel, "calf_l", 0.006, 700, mirror=True, uv=0.8),
        Part("foot", foot(), dark, "foot_l", 0.007, 500, mirror=True, uv=0.8),
        Part("pad", _big(pad()), M.painted("5e4a26", 1.2, primer="33291f", steel="77736b", dust=0.22, top=0.5), "ball_l", 0.007, 800, mirror=True),
        Part("treads", _big(treads()), rub, "ball_l", 0.006, 900, mirror=True, uv=0.7),
        Part("pad_steel", pad_steel(), steel, "ball_l", 0.006, 500, mirror=True, uv=0.7),
        Part("pelvis", pelvis(), dark, "pelvis", 0.009, 500, uv=0.8),
        Part("pelvis_steel", pelvis_steel(), steel, "pelvis", 0.007, 1500, uv=0.7),
        Part("deck", deck(), yellow(), "spine_03", 0.009, 900),
        Part("engine", engine_cover(), yellow(0.9, stencil("07", (0.395, 2.13, -0.30), (0, 0, -1), (0, 1, 0), 0.17)), "spine_03", 0.008, 2200),
        Part("engine_steel", engine_steel(), steel, "spine_03", 0.007, 3000, uv=0.8),
        Part("cage", cage(), dark, "spine_03", 0.007, 1700, uv=0.8),
        Part("roof", roof(), yellow(1.0, stencil("07", (-0.10, 2.41, 0.17), (1, 0, 0), (0, 0, -1), 0.20)), "spine_03", 0.008, 500),
        Part("seat", seat(), M.leather("3b2f27", dust=0.7), "spine_03", 0.007, 1000, uv=0.8),
        Part("seat_steel", seat_steel(), dark, "spine_03", 0.006, 900, uv=0.8),
        Part("harness", harness(), M.cloth("6d5a34", var=0.4), "harness", 0.005, 300, hide=False),
        Part("stacks", stacks(), soot, "spine_03", 0.005, 2600, uv=0.8),
        Part("hoses", hoses(), rub, "spine_03", 0.006, 1500, uv=0.7),
        Part("head", head(), yellow(0.8, col="8d6a26"), "Head", 0.005, 1100, uv=1.1),
        Part("eye", eye(), M.glowing("ff9a3c", 2, 1.0), "Head", 0.004, 240, uv=0.6, hide=False),
        Part("lamps", lamps(), dark, "spine_03", 0.005, 700, uv=0.7),
        Part("lamp_glass", lamp_glass(), M.glowing("ffd9a0", 2, 0.85), "spine_03", 0.005, 240, uv=0.6, hide=False),
        Part("beacon", beacon(), M.glowing("d8641c", 2, 0.7), "beacon", 0.005, 160, uv=0.6, hide=False),
        Part("upper_arm", upper_arm(), dark, "upperarm_l", 0.007, 700, mirror=True, uv=0.8),
        Part("shoulder", shoulder_guard(), yellow(1.1, hazard(lambda P: smooth(1.985, 1.98, P[:, 1]) * (P[:, 0] > 0.9))), "upperarm_l", 0.007, 700, mirror=True),
        Part("arm_steel", arm_steel(), steel, "upperarm_l", 0.006, 1100, mirror=True, uv=0.8),
        Part("driver", driver(), steel, "lowerarm_r", 0.006, 2600, uv=0.9),
        Part("driver_cover", driver_cover(), yellow(1.2, hazard(lambda P: smooth(0.30, 0.31, (P - F(ELR)) @ F(RD)), 0.105, 0.0)), "lowerarm_r", 0.006, 900),
        Part("ram", ram(), ram_paint, "ram", 0.006, 2000, uv=1.1),
        Part("crusher_arm", crusher_arm(), yellow(1.0), "lowerarm_l", 0.007, 600),
        Part("crusher_steel", crusher_steel(), steel, "hand_l", 0.006, 1300, uv=0.8),
        Part("jaw_a", jaw(True), ram_paint, "jaw_a", 0.006, 1200),
        Part("jaw_b", jaw(False), ram_paint, "jaw_b", 0.006, 1000),
        Part("dozer", dozer(), yellow(1.3, both(hazard(lambda P: smooth(1.80, 1.795, P[:, 1]), 0.20))), "spine_03", 0.008, 2200, mesh="plate_front", uv=1.1),
        Part("dozer_steel", dozer_steel(), steel, "spine_03", 0.006, 900, mesh="plate_front", uv=0.7),
        Part("skirts", skirts(), yellow(1.2, hazard(lambda P: smooth(1.205, 1.20, P[:, 1]), 0.12)), "pelvis", 0.008, 1400, mesh="skirts"),
        Part("skirts_steel", skirts_steel(), steel, "pelvis", 0.006, 800, mesh="skirts", uv=0.7),
    ]
    return out + piston_parts(dark, chrome)


# --- movement ------------------------------------------------------------------------------------------
# Heavy and exact: nothing eases that a valve would not ease. The weight drops into the legs a beat
# after the foot lands, the turret starts late and stops hard, and the engine shakes everything.

SPR = {"harness": (90, 3.0, 1.0)}
SIDE = {"l": np.array([1.0, 1, 1]), "r": MX}


def leg(p, s, toe, pitch=0.0, yaw=0.0, lift=0.0):
    """Stands a foot pad at `toe` (the ankle pin), tipped `pitch` toe-down; `lift` peels the shank
    forward over it."""
    m = SIDE[s]
    toe = np.asarray(toe, float)
    R = euler(0, yaw) @ euler(lift)
    p.reach("thigh_" + s, "calf_" + s, "foot_" + s, toe + R @ ((HOK - TOE) * m), norm((m[0] * 0.10, 0.12, 1)))
    p.aim("foot_" + s, R)
    p.aim("ball_" + s, euler(0, yaw) @ euler(pitch))


def arm(p, s, hand, pole, twist=None):
    p.reach("upperarm_" + s, "lowerarm_" + s, "hand_" + s, hand, pole, rest_pole=(0, 0, -1))


def swing(p, s, up=0.0, out=0.0, elbow=0.0, yaw=0.0):
    """Arms by their joints: `up` lifts forward, `out` away from the hull, `elbow` folds."""
    m = 1 if s == "l" else -1
    p.turn("upperarm_" + s, x=-up, z=m * out, y=m * yaw)
    p.turn("lowerarm_" + s, x=-elbow)


def ram_out(p, d):
    p.move("ram", RD * d)


def jaws(p, a):
    R = CR
    for b, s in (("jaw_a", 1), ("jaw_b", -1)):
        i = p.i(b)
        p.D[i] = R @ euler(0, 0, a * s) @ R.T
    p.fk()


def pistons(p):
    from anim import rot_between
    for nm, (ba, a, bb, b, r) in PIST.items():
        for s in "lr":
            ca, cb = "cyl_%s_%s" % (nm, s), "rod_%s_%s" % (nm, s)
            pa, pb = p.at(ca), p.at(cb)
            for bone, d, rest in ((ca, pb - pa, (b - a) * SIDE[s]), (cb, pa - pb, (a - b) * SIDE[s])):
                p.aim(bone, rot_between(rest, d))


def engine(p, t, hz=9.0, amp=1.0):
    p.move("spine_03", (0.0018 * amp * math.sin(2 * math.pi * hz * t), 0.0026 * amp * math.sin(2 * math.pi * hz * t + 1.0), 0))
    p.turn("beacon", y=360 * t / 1.0)


def rig(fn, hz=9.0, amp=1.0):
    def f(t, p):
        fn(t, p)
        engine(p, t, hz, amp)
        pistons(p)
    return f


REST = {"l": TOE + [0.02, 0, 0.13], "r": (TOE + [0.02, 0, -0.10]) * MX}


def idle(t, p):
    L = 5.0
    w = 2 * math.pi * t / L
    scan = keys({0: 0, 0.5: 0, 0.95: 13, 1.05: 12.2, 2.0: 12, 2.8: -15, 2.92: -14, 4.0: -14, 4.7: 0}, L)(t)
    head = keys({0: 0, 0.35: 0, 0.6: 26, 1.4: 22, 1.6: 6, 2.2: 8, 2.45: -30, 3.4: -24, 3.6: -6, 4.6: 0}, L)(t)
    sag = keys({0: 0, 0.95: 0.0, 1.1: 1, 1.9: 0.4, 2.8: 0, 2.95: 1, 3.9: 0.3}, L)(t)
    p.move("pelvis", (0.012 * math.sin(w), -0.045 - 0.010 * sag, 0.0))
    p.turn("pelvis", x=3, z=-0.8 * math.sin(w))
    p.turn("spine_01", y=scan)
    p.turn("spine_03", x=3 + 0.8 * sag)
    p.turn("Head", y=head, x=4)
    leg(p, "l", REST["l"], yaw=9)
    leg(p, "r", REST["r"], yaw=-12)
    snap = keys({0: 0, 1.55: 0, 1.68: 1, 1.85: 0.1, 1.98: 0.9, 2.2: 0.35, 4.6: 0}, L)(t)
    swing(p, "l", up=6 + 5 * snap - 1.5 * sag, out=5, elbow=4 + 8 * snap)
    swing(p, "r", up=-4 - 1.5 * sag, out=5, elbow=-5 + 2 * sag)
    jaws(p, 16 - 13 * snap)
    ram_out(p, keys({0: 0.02, 3.1: 0.02, 3.22: -0.05, 3.5: -0.05, 3.62: 0.06, 3.75: 0.02}, L)(t))


RUN = 0.80      # 7.85 rad/s in the unit view


def run(t, p):
    """A pounding stride, plate first: each landing drives the hull down onto its legs."""
    u = t / RUN
    w = 2 * math.pi * u
    k = keys({0.0: 0.0, 0.09: 1.0, 0.27: 0.10, 0.40: -0.45, 0.5: 0.0, 0.59: 1.0, 0.77: 0.10, 0.90: -0.45}, 1.0)(u)      # squash
    p.move("pelvis", (0.045 * math.sin(w), -0.12 - 0.085 * k, 0.04))
    p.turn("pelvis", x=11 + 4 * k, y=8 * math.sin(w), z=4.5 * math.sin(w))
    p.turn("spine_01", y=-13 * math.sin(w))
    p.turn("spine_03", x=11 + 5 * k, z=-3 * math.sin(w))
    p.turn("Head", x=-12 - 5 * k, y=4 * math.sin(w))
    hip = p.at("pelvis")
    for s, off in (("l", 0.0), ("r", 0.5)):
        sx = SIDE[s][0]
        q = (u + off) % 1.0
        z = keys({0.0: 0.50, 0.12: 0.26, 0.30: -0.26, 0.42: -0.52, 0.56: -0.42, 0.78: 0.28, 0.92: 0.58}, 1.0)(q)
        y = keys({0.0: 0.0, 0.10: 0.0, 0.30: 0.0, 0.42: 0.10, 0.58: 0.36, 0.76: 0.34, 0.92: 0.10}, 1.0)(q)
        pt = keys({0.0: 0, 0.30: 2, 0.42: 34, 0.58: 46, 0.78: 4, 0.92: -13}, 1.0)(q)
        lf = keys({0.0: -10, 0.12: 0, 0.30: 20, 0.42: 34, 0.62: 22, 0.80: -16, 0.92: -18}, 1.0)(q)
        leg(p, s, (sx * 0.36, TOE[1] + y, hip[2] + 0.09 + z), pitch=pt, lift=lf, yaw=sx * 4)
    swing(p, "l", up=16 + 24 * math.sin(w + 0.4) - 4 * k, out=6 + 3 * k, elbow=16 + 7 * k)
    swing(p, "r", up=2 - 15 * math.sin(w + 0.4) - 4 * k, out=6 + 3 * k, elbow=8 + 6 * k)
    jaws(p, 20 + 5 * k)
    ram_out(p, 0.02 * k)


def brace(t, p):
    """Wound up for a run: sunk on its legs, plate down, the driver cocked, the engine revving."""
    L = 1.2
    w = 2 * math.pi * t / L
    p.move("pelvis", (0, -0.30 + 0.012 * math.sin(w), -0.10))
    p.turn("pelvis", x=13)
    p.turn("spine_03", x=17 + 1.2 * math.sin(w))
    p.turn("Head", x=-22)
    leg(p, "l", TOE + [0.04, 0, 0.30], yaw=8)
    leg(p, "r", (TOE + [0.06, 0, -0.34]) * MX, yaw=-16, lift=10)
    swing(p, "l", up=26, out=14, elbow=22)
    swing(p, "r", up=-34, out=14, elbow=26)
    jaws(p, 24 + 3 * math.sin(w))
    ram_out(p, -0.10)


def attack(t, p):
    """Turns the hull away, steps in behind the driver and fires it on contact at 0.50 s."""
    wd = keys({0: 0, 0.30: 1, 0.40: 1, 0.50: 0, 1.5: 0})(t)
    h = keys({0: 0, 0.38: 0, 0.49: 1, 0.80: 0.95, 1.5: 0})(t)
    fire = keys({0: 0, 0.22: -0.16, 0.465: -0.16, 0.515: 0.40, 0.75: 0.38, 1.1: 0.0, 1.5: 0.0})(t)
    kick = keys({0: 0, 0.50: 0, 0.56: 1, 0.70: 0.2, 0.9: 0})(t)
    p.move("pelvis", (0, -0.045 - 0.10 * wd - 0.17 * h, -0.13 * wd + 0.30 * h - 0.05 * kick))
    p.turn("pelvis", x=3 - 5 * wd + 11 * h, y=-10 * wd + 10 * h)
    p.turn("spine_01", y=-34 * wd + 30 * h)
    p.turn("spine_03", x=3 - 6 * wd + 15 * h - 6 * kick, z=5 * wd - 6 * h)
    p.turn("Head", y=36 * wd - 30 * h, x=4 - 12 * h)
    st = keys({0: 0, 0.28: 0, 0.40: 1, 0.49: 0, 1.05: 0, 1.2: 0.6, 1.4: 0})(t)
    leg(p, "l", REST["l"] + [0.02, 0.16 * st, 0.30 * h], yaw=9, pitch=-14 * st, lift=-10 * st)
    leg(p, "r", REST["r"] + [-0.02, 0, 0], yaw=-14, lift=22 * h, pitch=0)
    swing(p, "r", up=-4 - 46 * wd + 40 * h - 8 * kick, out=5 + 12 * wd, elbow=-5 + 44 * wd + 2 * h)
    swing(p, "l", up=6 + 26 * wd - 26 * h, out=5 + 14 * h, elbow=4 + 22 * wd)
    jaws(p, 16 + 14 * wd)
    ram_out(p, fire)


def hit(t, p):
    k = keys({0: 0, 0.06: 1, 0.17: -0.25, 0.28: 0.1, 0.45: 0})(t)
    p.move("pelvis", (0, -0.045 - 0.03 * abs(k), -0.05 * k))
    p.turn("pelvis", x=3 - 4 * k)
    p.turn("spine_01", y=-7 * k)
    p.turn("spine_03", x=3 - 8 * k, z=3 * k)
    p.turn("Head", x=4 + 14 * k, y=9 * k)
    leg(p, "l", REST["l"], yaw=9)
    leg(p, "r", REST["r"], yaw=-12)
    swing(p, "l", up=6 + 12 * k, out=5 + 5 * k, elbow=4 + 6 * k)
    swing(p, "r", up=-4 + 10 * k, out=5 + 5 * k, elbow=-5 + 6 * k)
    jaws(p, 16 - 8 * k)


def debris(t, p):
    """Reaches up with the crusher, bites, and tears down whatever it caught at 0.75 s."""
    up = keys({0: 0, 0.40: 1, 0.60: 1, 0.78: 0, 1.5: 0})(t)
    pull = keys({0: 0, 0.58: 0, 0.76: 1, 1.0: 0.9, 1.5: 0})(t)
    p.move("pelvis", (0, -0.045 + 0.05 * up - 0.18 * pull, 0.05 * up - 0.06 * pull))
    p.turn("pelvis", x=3 - 5 * up + 8 * pull)
    p.turn("spine_01", y=-18 * up + 26 * pull)
    p.turn("spine_03", x=3 - 12 * up + 16 * pull, z=-7 * up + 5 * pull)
    p.turn("Head", x=4 - 34 * up + 6 * pull, y=12 * up - 20 * pull)
    leg(p, "l", REST["l"], yaw=9)
    leg(p, "r", REST["r"], yaw=-12)
    swing(p, "l", up=6 + 124 * up - 2 * pull, out=5 + 4 * up + 10 * pull, elbow=4 - 26 * up + 30 * pull)
    swing(p, "r", up=-4 - 14 * up + 12 * pull, out=5 + 6 * up, elbow=-5 + 12 * up)
    jaws(p, keys({0: 16, 0.35: 34, 0.48: 34, 0.56: 2, 0.80: 2, 1.0: 34, 1.5: 16})(t))
    ram_out(p, 0.02)


def death(t, p):
    """Loses a leg's pressure, catches itself, loses the rest: the hull goes down on its side and the
    arms land after it. Lands at 1.75 s."""
    a = keys({0: 0, 0.10: 1, 0.30: 0.35, 0.55: 0.45, 0.85: 0.40, 1.1: 0.5, 3.0: 0.5})(t)          # the blow, and the stagger it leaves
    one = keys({0: 0, 0.30: 0, 0.62: 1, 0.78: 0.86, 1.05: 0.9, 3.0: 0.9})(t)                        # right leg vents
    go = keys({0: 0, 1.02: 0, 1.40: 0.45, 1.72: 1.03, 1.83: 0.965, 1.96: 1.0, 3.0: 1.0})(t)         # and the rest
    p.off[p.i("pelvis")] = np.array([-0.10 * one - 0.38 * go, -0.045 - 0.20 * one - 0.70 * go, -0.08 * a + 0.12 * go])
    p.fk()
    p.turn("pelvis", x=3 - 6 * a + 12 * one * (1 - go) + 14 * go, z=15 * one + 52 * go, y=-6 * one + 16 * go)
    p.turn("spine_01", y=-14 * a - 6 * go)
    p.turn("spine_03", x=3 - 7 * a + 16 * one + 6 * go, z=4 * one + 6 * go)
    p.turn("Head", x=4 + 24 * one + 10 * go, y=-10 * a + 26 * go, z=8 * go)
    h = p.at("pelvis")
    leg(p, "l", REST["l"] * (1 - go) + np.array([0.52, 0.17, h[2] + 0.50]) * go, yaw=9 + 24 * go, lift=-6 * one - 24 * go, pitch=-20 * go)
    leg(p, "r", REST["r"] * (1 - go) + np.array([-0.62, 0.19, h[2] + 0.36]) * go, yaw=-12 - 30 * go, lift=26 * one - 10 * go, pitch=16 * go)
    late = keys({0: 0, 1.45: 0, 1.92: 1.05, 2.02: 0.96, 2.14: 1, 3.0: 1})(t)
    swing(p, "l", up=6 + 18 * a + 12 * one - 6 * late, out=5 + 24 * go * (1 - late) - 26 * late, elbow=4 + 24 * one - 10 * late)
    swing(p, "r", up=-4 + 14 * a + 30 * go, out=5 + 10 * one + 20 * go, elbow=-5 + 16 * one - 16 * go)
    jaws(p, 16 + 18 * late)
    ram_out(p, keys({0: 0, 0.5: -0.1, 1.7: -0.1, 1.85: 0.22, 3.0: 0.24})(t))


def clips(sk):
    return [Clip("Breaker_Idle", sk, 5.0, rig(idle), loop=True, springs=SPR), Clip("Breaker_Run", sk, RUN, rig(run, 5 / RUN, 1.5), loop=True, springs=SPR),
            Clip("Breaker_Brace", sk, 1.2, rig(brace, 10.0, 3.0), loop=True, springs=SPR), Clip("Breaker_Attack", sk, 1.5, rig(attack), springs=SPR),
            Clip("Breaker_HitReact", sk, 0.45, rig(hit), springs=SPR), Clip("Breaker_Debris", sk, 1.5, rig(debris), springs=SPR),
            Clip("Breaker_Death", sk, 3.0, rig(death, 6.0, 0.6), springs=SPR)]
