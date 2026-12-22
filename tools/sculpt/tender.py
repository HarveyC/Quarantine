"""The Tender: the yard's repair cart. A pair of rubber tracks, a stalk of a body that stoops over the
work, one round lamp for an eye with a shade over it, and four arms with a tool on each. Nobody taught it
which machines are worth saving, so it saves all of them."""
import math

import numpy as np

import machine as X
import paint as M
from anim import Clip, keys, rot_between
from build import Part, Skeleton
from machine import V, block, bolts, drum
from sdf import Ball, Box, Cone, Plate, Ring, Rod, Union, euler, frame, norm, tube

CRM = "9c9077"
TX = 0.235                                      # track centre line
CHN = V(0, 1.000, 0.050)
HD = V(0, 1.340, 0.130)
# big arms from the shoulders, small ones from the belt
SHO, ELB, WRI = V(0.190, 1.085, 0.020), V(0.345, 1.215, -0.110), V(0.330, 0.960, 0.195)
SH2, EL2, WR2 = V(0.135, 0.780, 0.075), V(0.275, 0.660, 0.120), V(0.190, 0.665, 0.345)


WHEELS = [(0.205, 0.245, 0.100), (-0.235, 0.165, 0.112), (0.225, 0.110, 0.062), (-0.005, 0.098, 0.062)]


def path(n=400):
    """The track's centre line, a taut belt round the wheels, as (z, y) by arc length."""
    from scipy.spatial import ConvexHull
    pts = []
    for z, y, r in WHEELS:
        for a in np.linspace(0, 2 * math.pi, 120, endpoint=False):
            pts.append((z + (r + 0.014) * math.cos(a), y + (r + 0.014) * math.sin(a)))
    pts = np.array(pts)
    h = pts[ConvexHull(pts).vertices]
    h = np.concatenate([h, h[:1]])
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(h, axis=0), axis=1))])
    u = np.linspace(0, s[-1], n, endpoint=False)
    return np.stack([np.interp(u, s, h[:, 0]), np.interp(u, s, h[:, 1])], 1), s[-1]


PATH, PLEN = path()
LUGS = 30


def along(u):
    """The belt `u` of the way round: a point and which way it runs there, as (z, y)."""
    j = int(round((u % 1.0) * len(PATH))) % len(PATH)
    d = PATH[(j + 3) % len(PATH)] - PATH[j - 3]
    return PATH[j], d / np.linalg.norm(d)


def skeleton():
    sk = Skeleton()
    sk.add("root", None, (0, 0, 0))
    sk.add("pelvis", "root", (0, 0.300, -0.030), tail=(0, 0.42, -0.03))
    sk.add("spine_01", "pelvis", (0, 0.440, -0.060), tail=(0, 0.72, -0.03))
    sk.add("spine_02", "spine_01", (0, 0.735, -0.030), tail=(0, 0.95, 0.03))
    sk.add("spine_03", "spine_02", CHN, tail=CHN + [0, 0.15, 0])
    sk.add("neck_01", "spine_03", (0, 1.150, 0.045), tail=HD)
    sk.add("Head", "neck_01", HD, tail=HD + [0, 0, 0.12])
    sk.add("shade", "Head", HD + [0, 0.062, 0.020], tail=HD + [0, 0.08, 0.14])
    sk.add("cable", "spine_03", (-0.130, 1.030, -0.090), tail=(-0.150, 0.78, -0.13))
    for s in "lr":
        m = V(1 if s == "l" else -1, 1, 1)
        for i, (z, y, r) in enumerate(WHEELS):
            sk.add("wheel%d_%s" % (i, s), "pelvis", V(TX, y, z) * m, tail=V(TX + 0.1, y, z) * m)
        for i in range(LUGS // 2):
            c, d = along((2 * i + 0.5) / LUGS)
            sk.add("lug%d_%s" % (i, s), "pelvis", V(TX, c[1], c[0]) * m, tail=V(TX, c[1] + d[1] * 0.02, c[0] + d[0] * 0.02) * m)
        for a, b, c, par, nm in ((SHO, ELB, WRI, "spine_03", ("upperarm_", "lowerarm_", "hand_")), (SH2, EL2, WR2, "spine_01", ("uparm2_", "loarm2_", "hand2_"))):
            sk.add(nm[0] + s, par, a * m, frame((b - a) * m), tail=b * m)
            sk.add(nm[1] + s, nm[0] + s, b * m, frame((c - b) * m), tail=c * m)
            sk.add(nm[2] + s, nm[1] + s, c * m, frame((c - b) * m), tail=(c + norm(c - b) * 0.15) * m)
        sk.add("tool_" + s, "hand_" + s, (WRI + norm(WRI - ELB) * 0.10) * m, frame((WRI - ELB) * m), tail=(WRI + norm(WRI - ELB) * 0.22) * m)
    return sk


# --- sculpt --------------------------------------------------------------------------------------

def belt():
    P = [tuple(q) for q in PATH[::5]]
    out = X.side_plate(P, 0.130, TX, 0.003).grow(0.012)
    return out.cut(X.side_plate(P, 0.40, TX, 0.003).grow(-0.012))


def lugs():
    k = []
    for i in range(LUGS):
        c, d = along(i / LUGS)
        k.append(Box((TX, c[1], c[0]), (0.140, 0.034, 0.024), 0.004, euler(-math.degrees(math.atan2(d[1], d[0]))), ch=0.004))
    return Union(k)


def wheel(i):
    z, y, r = WHEELS[i]
    k = [Rod((TX - 0.050, y, z), (TX + 0.050, y, z), r, 0.008), Rod((TX - 0.062, y, z), (TX + 0.062, y, z), r * 0.32, 0.004, sides=6)]
    n = Union(k)
    if r > 0.08:
        for a in np.linspace(0, 2 * math.pi, 5, endpoint=False):
            c = V(TX, y + math.sin(a) * r * 0.62, z + math.cos(a) * r * 0.62)
            n = n.cut(Rod(c - [0.1, 0, 0], c + [0.1, 0, 0], r * 0.19, 0.002))
    else:
        n = n.cut(Ring((TX + 0.050, y, z), (1, 0, 0), r * 0.62, 0.008))
    return n


def frame_side():
    """The bogie frame between the wheels, and the guard that keeps fingers out."""
    p = [(-0.215, 0.215), (0.190, 0.285), (0.215, 0.215), (0.190, 0.105), (-0.030, 0.090), (-0.225, 0.130)]
    return Union([X.side_plate(p, 0.028, TX - 0.075, 0.004, 0.006), X.side_plate([(-0.120, 0.150), (0.120, 0.170), (0.125, 0.135), (-0.110, 0.115)], 0.020, TX + 0.062, 0.003, 0.005)])


def fender():
    p = [(-0.395, 0.215), (-0.365, 0.320), (-0.200, 0.362), (0.200, 0.412), (0.345, 0.362), (0.370, 0.270), (0.352, 0.268), (0.330, 0.345), (0.195, 0.390), (-0.200, 0.340), (-0.350, 0.302), (-0.375, 0.212)]
    return X.side_plate(p, 0.172, TX + 0.004, 0.003)


def chassis():
    b = block(side=[(-0.330, 0.200), (-0.345, 0.340), (-0.260, 0.420), (0.140, 0.420), (0.260, 0.340), (0.270, 0.230), (0.200, 0.170), (-0.250, 0.150)], front=[(0, 0.10), (0.110, 0.15), (0.150, 0.21), (0.150, 0.37), (0.110, 0.425), (0, 0.43)], w=0.5, k=0.010)
    b = b.cut(Box((0, 0.430, 0.140), (0.17, 0.05, 0.10), 0.006, euler(28)))
    for i in range(5):
        b = b.cut(Box((0, 0.245 + i * 0.026, -0.350), (0.180, 0.011, 0.05), 0.003))
    return b


def chassis_steel():
    k = [Rod((0, 0.410, -0.060), (0, 0.462, -0.060), 0.098, 0.006), Rod((0, 0.410, -0.060), (0, 0.432, -0.060), 0.122, 0.005), Rod((-0.30, 0.245, 0.205), (0.30, 0.245, 0.205), 0.024, 0.003), Rod((-0.30, 0.165, -0.235), (0.30, 0.165, -0.235), 0.024, 0.003)]
    k += bolts([(math.cos(a) * 0.110, 0.430, -0.060 + math.sin(a) * 0.110) for a in np.linspace(0, 2 * math.pi, 10, endpoint=False)], (0, 1, 0), 0.008, 0.008)
    k += [tube([(-0.085, 0.245, 0.262), (-0.085, 0.250, 0.330), (0.085, 0.250, 0.330), (0.085, 0.245, 0.262)], 0.012, n=16)]
    return Union(k)


def boxes():
    """Toolboxes strapped on over the tracks: a drawer unit one side, a jerrican the other."""
    b = Box((0.235, 0.480, -0.120), (0.150, 0.130, 0.300), 0.006, ch=0.010)
    for y in (0.450, 0.490):
        b = b.cut(Box((0.312, y, -0.120), (0.012, 0.005, 0.28), 0.001))
    k = [b]
    k += [Box((0.315, y, z), (0.012, 0.010, 0.060), 0.002) for y in (0.470, 0.512) for z in (-0.190, -0.050)]
    return Union(k)


def can():
    b = Box((-0.235, 0.500, -0.130), (0.125, 0.180, 0.230), 0.012, ch=0.018)
    for s in (-1, 1):
        for q in (-1, 1):
            b = b.cut(Box((-0.300, 0.497, -0.130), (0.012, 0.012, 0.24), 0.003, euler(q * 38)))
    return Union([b, Rod((-0.235, 0.590, -0.055), (-0.235, 0.622, -0.035), 0.022, 0.004)] + [Rod((-0.235 + x, 0.612, -0.215), (-0.235 + x, 0.612, -0.105), 0.007, 0.002) for x in (-0.036, 0, 0.036)] + [Box((-0.235, 0.598, z), (0.09, 0.034, 0.012), 0.003) for z in (-0.215, -0.105)])


def lower_col():
    """The stalk: a pair of girders with a ram between, jointed half way up."""
    a, b = V(0, 0.480, -0.060), V(0, 0.735, -0.030)
    return Union([X.side_plate(X.hull(a, 0.075, b, 0.058), 0.026, x, 0.004, 0.006).cut(X.side_plate(X.hull(a + (b - a) * 0.42, 0.028, a + (b - a) * 0.72, 0.022), 0.2, x, 0.003)) for x in (-0.066, 0.066)])


def lower_steel():
    a, b = V(0, 0.480, -0.060), V(0, 0.735, -0.030)
    return Union([drum(a, 0.060, 0.170, 0.004), drum(b, 0.050, 0.180, 0.004), Rod(a + [0, 0.03, 0.02], a + (b - a) * 0.6 + [0, 0, 0.02], 0.036, 0.004), Rod(a + (b - a) * 0.55 + [0, 0, 0.02], b, 0.020, 0.002),
                  Box((0, 0.780, 0.075), (0.250, 0.060, 0.060), 0.005, ch=0.012), Box((0, 0.760, 0.02), (0.07, 0.07, 0.11), 0.005, ch=0.012)])


def upper_col():
    a, b = V(0, 0.735, -0.030), CHN
    return Union([X.beam(a + (b - a) * 0.10, b, 0.086, 0.100, ch=0.014), Box(a + (b - a) * 0.5 + [0, 0, 0.056], (0.050, 0.16, 0.020), 0.003, euler(17), ch=0.006)])


def bellows():
    return tube([(0, 0.70, -0.090), (0, 0.80, -0.098), (0, 0.92, -0.060), (0, 1.02, -0.030)], 0.034, n=8).disp(lambda P: np.cos(P[:, 1] * 230) * 0.006, 0.006)


def chest():
    b = block(side=[(-0.090, 0.965), (-0.120, 1.060), (-0.090, 1.150), (0.050, 1.165), (0.145, 1.110), (0.160, 1.010), (0.110, 0.945)], front=[(0, 0.90), (0.110, 0.945), (0.150, 1.020), (0.155, 1.120), (0.100, 1.175), (0, 1.18)], w=0.5, k=0.010)
    b = b.cut(Box((0, 1.040, 0.150), (0.180, 0.060, 0.06), 0.005, euler(8)))
    for x in (-1, 1):
        b = b.cut(Box((x * 0.155, 1.06, -0.060), (0.03, 0.10, 0.006), 0.001))
    return b


def panel():
    """Its instrument panel: three gauges and a row of switches."""
    k = []
    R = euler(8)
    for x in (-0.056, 0.0, 0.056):
        c = V(x, 1.040, 0.130)
        k += [Ring(c, R[:, 2], 0.021, 0.0045), Rod(c - R[:, 2] * 0.006, c + R[:, 2] * 0.002, 0.020, 0.001)]
    return Union(k)


def gauges():
    R = euler(8)
    return Union([Rod(V(x, 1.040, 0.130), V(x, 1.040, 0.130) + R[:, 2] * 0.004, 0.0155, 0.001) for x in (-0.056, 0.0, 0.056)])


def chest_steel():
    k = [drum(SHO, 0.052, 0.090, 0.004), drum(SHO * [-1, 1, 1], 0.052, 0.090, 0.004), Rod((0, 1.140, 0.045), (0, 1.185, 0.045), 0.062, 0.005)]
    k += bolts([(x, 1.100, 0.140) for x in (-0.115, 0.115)], (0, 0.5, 1), 0.008, 0.007)
    # a spool of welding wire on its back
    c = V(0, 1.070, -0.165)
    k += [Rod(c + [x - 0.006, 0, 0], c + [x + 0.006, 0, 0], 0.088, 0.003) for x in (-0.052, 0.052)] + [Rod(c + [-0.07, 0, 0], c + [0.07, 0, 0], 0.020, 0.002), Box((0, 1.070, -0.120), (0.026, 0.05, 0.10), 0.004)]
    return Union(k)


def spool():
    c = V(0, 1.070, -0.165)
    return Rod(c + [-0.048, 0, 0], c + [0.048, 0, 0], 0.070, 0.006).disp(lambda P: np.cos(P[:, 0] * 700) * 0.003, 0.003)


def cable():
    return Union([tube([(-0.130, 1.045, -0.090), (-0.165, 0.95, -0.125), (-0.150, 0.82, -0.140), (-0.115, 0.78, -0.110), (-0.100, 0.86, -0.090), (-0.120, 0.96, -0.105)], 0.011, n=20)])


def neck():
    return tube([(0, 1.165, 0.045), (0, 1.235, 0.040), (0, 1.300, 0.075), HD + [0, 0, -0.035]], [0.034, 0.030, 0.030, 0.034], n=12).disp(lambda P: np.cos(P[:, 1] * 260) * 0.005, 0.005)


def skull():
    """A work lamp in a bowl. The shade over it moves, which is all the face it has."""
    k = [Rod(HD + [0, 0, -0.075], HD + [0, 0, 0.030], 0.076, 0.022), Cone(HD + [0, 0, -0.09], HD + [0, 0, -0.03], 0.040, 0.066)]
    b = Union(k, 0.006)
    b = b.cut(Rod(HD + [0, 0, 0.005], HD + [0, 0, 0.10], 0.060, 0.003))
    for i in range(4):
        b = b.cut(Ring(HD + [0, 0, -0.070 + i * 0.016], (0, 0, 1), 0.078, 0.0035))
    return b


def skull_steel():
    k = [Ring(HD + [0, 0, 0.030], (0, 0, 1), 0.066, 0.0085), Rod(HD + [-0.094, 0, -0.012], HD + [0.094, 0, -0.012], 0.020, 0.003, sides=6)]
    k += [Rod(HD + [x * 0.082, 0.0, -0.030], HD + [x * 0.082, 0.150, -0.075], 0.0045, 0.001) for x in (1,)] + [Ball(HD + [0.082, 0.152, -0.076], 0.009)]
    k += [Rod(HD + [x, -0.062, 0.034], HD + [x, 0.062, 0.034], 0.0035, 0.001) for x in (-0.024, 0.024)]
    k += [Rod(HD + [-0.070, -0.030, -0.03], HD + [-0.105, -0.050, 0.030], 0.020, 0.003), Rod(HD + [-0.105, -0.050, 0.030], HD + [-0.110, -0.053, 0.040], 0.024, 0.002)]
    return Union(k)


def shade():
    c = HD + [0, 0, 0.0]
    n = Rod(c + [0, 0, -0.005], c + [0, 0, 0.115], 0.090, 0.004).cut(Rod(c + [0, 0, -0.1], c + [0, 0, 0.2], 0.082, 0.001))
    n = n.cut(Box(c + [0, -0.075, 0.05], (0.3, 0.20, 0.4), 0.002)).cut(Box(c + [0, 0.05, 0.150], (0.3, 0.09, 0.09), 0.002, euler(35)))
    return Union([n, Box(c + [0, 0.090, 0.012], (0.050, 0.012, 0.034), 0.002)])


def girder(a, b, r0, r1):
    """A round boom between two pins, with a collar and a hose clipped along it."""
    d = norm(b - a)
    side = norm(np.cross(d, V(0.2, 0.1, 1)))
    k = [Cone(a, b, r0, r1), drum(a, r0 * 1.55, r0 * 3.0, 0.003), Rod(a + (b - a) * 0.40, a + (b - a) * 0.40 + d * 0.030, r0 * 1.30, 0.003), Rod(a + (b - a) * 0.78, a + (b - a) * 0.78 + d * 0.018, r0 * 1.2, 0.002)]
    k += [tube([a + side * r0 * 1.7, a + (b - a) * 0.3 + side * r0 * 1.9, a + (b - a) * 0.7 + side * r1 * 2.0, b + side * r1 * 1.6], r0 * 0.30, n=10)]
    return Union(k)


D1, D2 = norm(WRI - ELB), norm(WR2 - EL2)
F1 = frame(D1, (0, 1, 0))


def wrist(c, d, r):
    return Union([Rod(c - d * r * 0.5, c + d * r * 1.1, r, 0.003), Rod(c + d * r * 1.1, c + d * r * 1.8, r * 0.7, 0.002, sides=6)])


def wrench():
    """Left big hand: an adjustable wrench the size of a forearm."""
    c = WRI + D1 * 0.06
    p = [(-0.016, 0.0), (-0.016, 0.115), (-0.050, 0.150), (-0.056, 0.215), (-0.032, 0.232), (-0.026, 0.178), (0.000, 0.162), (0.026, 0.178), (0.026, 0.222), (0.050, 0.212), (0.052, 0.150), (0.018, 0.115), (0.018, 0.0)]
    return Union([Plate(p, 0.026, c, F1, e=0.003, ch=0.005), Rod(c + F1 @ V(0.026, 0.135, -0.02), c + F1 @ V(0.026, 0.135, 0.02), 0.013, 0.002)])


def driver():
    """Right big hand: an impact driver, its socket on a spindle."""
    m = X.MX
    c, d = WRI * m + D1 * m * 0.06, D1 * m
    return Union([Rod(c, c + d * 0.090, 0.040, 0.005), Rod(c + d * 0.030, c + d * 0.040, 0.046, 0.002)])


def socket():
    m = X.MX
    c, d = WRI * m + D1 * m * 0.06, D1 * m
    return Union([Rod(c + d * 0.08, c + d * 0.165, 0.014, 0.002), Rod(c + d * 0.150, c + d * 0.200, 0.028, 0.003).cut(Rod(c + d * 0.170, c + d * 0.25, 0.018, 0.001, sides=6))])


def torch():
    """Left small hand: a welding tip on a goose neck."""
    c, d = WR2, D2
    k = [Rod(c, c + d * 0.06, 0.018, 0.003), tube([c + d * 0.05, c + d * 0.095 + [0, 0.012, 0], c + d * 0.130 + [0, -0.004, 0], c + d * 0.150 + [0, -0.036, 0]], [0.010, 0.009, 0.009, 0.012], n=10)]
    return Union(k)


def pincer():
    """Right small hand: three fingers off a sorting arm, holding the bolt it dropped into them."""
    m = X.MX
    c, d = WR2 * m, D2 * m
    R = frame(d)
    k = [Rod(c + d * 0.01, c + d * 0.034, 0.032, 0.003)]
    for a in (0.3, 0.3 + 2.094, 0.3 + 4.189):
        o = R @ V(math.cos(a), 0, math.sin(a))
        k += [Cone(c + d * 0.030 + o * 0.024, c + d * 0.070 + o * 0.046, 0.011, 0.009), Cone(c + d * 0.070 + o * 0.046, c + d * 0.125 + o * 0.013, 0.009, 0.005)]
    k += [Rod(c + d * 0.095, c + d * 0.118, 0.018, 0.001, sides=6), Rod(c + d * 0.045, c + d * 0.10, 0.009, 0.001)]
    return Union(k)


def parts():
    crm = X.paint(CRM, 1.0)
    out = [
        Part("belt", belt(), X.rub, "pelvis", 0.005, 900, mirror=True, uv=0.6),
        Part("lugs", lugs(), X.rub, ["lug%d_l" % i for i in range(LUGS // 2)], 0.005, 1900, mirror=True, uv=0.6, soft=0.004, hide=False),
        Part("bogie", frame_side(), X.dark, "pelvis", 0.005, 400, mirror=True, uv=0.8),
        Part("fender", fender(), X.paint(CRM, 1.1, X.hazard(lambda P: (P[:, 2] > 0.300) * (np.abs(P[:, 0]) > 0.1), 0.070)), "pelvis", 0.005, 600, mirror=True),
        Part("chassis", chassis(), crm, "pelvis", 0.005, 1100),
        Part("chassis_steel", chassis_steel(), X.steel, "pelvis", 0.0045, 1000, uv=0.7),
        Part("drawers", boxes(), X.paint("6e2f22", 1.1), "pelvis", 0.0045, 500),
        Part("can", can(), X.paint("4c5140", 1.1), "pelvis", 0.0045, 700),
        Part("lower", lower_col(), crm, "spine_01", 0.0045, 700),
        Part("lower_steel", lower_steel(), X.steel, "spine_01", 0.0045, 900, uv=0.8),
        Part("upper", upper_col(), X.dark, "spine_02", 0.0045, 300, uv=0.8),
        Part("bellows", bellows(), X.rub, ["spine_01", "spine_02", "spine_03"], 0.004, 500, soft=0.05, uv=0.7),
        Part("chest", chest(), X.paint(CRM, 1.0, X.stencil("23", (0.050, 1.158, 0.062), (-1, 0, 0), (0, 0.4, -0.9), 0.060, "17171a")), "spine_03", 0.0045, 1000, uv=1.1),
        Part("panel", panel(), X.steel, "spine_03", 0.003, 400, uv=0.7),
        Part("gauges", gauges(), M.glowing("ffb060", 2, 0.45), "spine_03", 0.003, 90, uv=0.6, hide=False),
        Part("chest_steel", chest_steel(), X.steel, "spine_03", 0.0045, 900, uv=0.8),
        Part("spool", spool(), M.metal("8a5a34", 0.4, edge="d29a68", dust=0.2), "spine_03", 0.0035, 420, uv=0.7),
        Part("cable", cable(), X.rub, "cable", 0.004, 400, uv=0.6),
        Part("neck", neck(), X.rub, ["neck_01", "Head"], 0.004, 500, soft=0.05, uv=0.7),
        Part("skull", skull(), crm, "Head", 0.0035, 800, uv=1.2),
        Part("skull_steel", skull_steel(), X.steel, "Head", 0.003, 700, uv=0.8),
        Part("lamp", Rod(HD + [0, 0, 0.0], HD + [0, 0, 0.018], 0.057, 0.010), M.glowing("ffc070", 2, 0.95), "Head", 0.0035, 200, uv=0.7, hide=False),
        Part("shade", shade(), X.paint(CRM, 1.2), "shade", 0.003, 500),
        Part("arm_a", girder(SHO, ELB, 0.027, 0.022), X.dark, "upperarm_l", 0.004, 600, mirror=True, uv=0.8),
        Part("arm_b", girder(ELB, WRI, 0.024, 0.020), crm, "lowerarm_l", 0.004, 600, mirror=True),
        Part("arm2_a", girder(SH2, EL2, 0.019, 0.016), X.dark, "uparm2_l", 0.0035, 480, mirror=True, uv=0.8),
        Part("arm2_b", girder(EL2, WR2, 0.017, 0.014), crm, "loarm2_l", 0.0035, 480, mirror=True),
        Part("wrist", wrist(WRI, D1, 0.030), X.steel, "hand_l", 0.0035, 260, mirror=True, uv=0.8),
        Part("wrist2", wrist(WR2, D2, 0.022), X.steel, "hand2_l", 0.0035, 220, mirror=True, uv=0.8),
        Part("wrench", wrench(), X.bare, "hand_l", 0.003, 500, uv=1.1),
        Part("driver", driver(), X.paint("8c3b1c", 1.0), "hand_r", 0.0035, 260),
        Part("socket", socket(), X.bare, "tool_r", 0.003, 300, uv=0.8),
        Part("torch", torch(), X.steel, "hand2_l", 0.003, 280, uv=0.8),
        Part("pincer", pincer(), X.bare, "hand2_r", 0.003, 600, uv=0.8),
    ]
    return out + [Part("wheel%d" % i, wheel(i), X.steel if i > 1 else X.paint(CRM, 1.2), "wheel%d_l" % i, 0.0045, 420, mirror=True, uv=0.7) for i in range(4)]


# --- movement ------------------------------------------------------------------------------------
# Fussy. It never quite stops; there is always one more thing to tighten.

SPR = {"cable": (50, 2.0, 1.0)}
R1 = {"l": V(0.300, 0.920, 0.270), "r": V(-0.300, 0.940, 0.250)}
R2 = {"l": V(0.170, 0.660, 0.350), "r": V(-0.170, 0.670, 0.340)}


def grab(p, s, at, point, small=False, pole=None):
    """Tool wrist `at` a point (chest axes for the big arms, belt axes for the small ones)."""
    par, base = ("spine_01", V(0, 0.440, -0.060)) if small else ("spine_03", CHN)
    n = ("uparm2_", "loarm2_", "hand2_") if small else ("upperarm_", "lowerarm_", "hand_")
    m = V(1 if s == "l" else -1, 1, 1)
    G, o = p.G[p.i(par)], p.at(par)
    rp = (EL2 - (SH2 + WR2) / 2) if small else (ELB - (SHO + WRI) / 2)
    a, b, c = ((SH2, EL2, WR2) if small else (SHO, ELB, WRI))
    if pole is None:
        pole = V(0.7, -0.7, 0.1) if small else V(0.55, 0.55, -0.7)
    q = o + G @ (np.asarray(at, float) - base)
    # rest poles: the elbow's own offset from the line between its neighbours
    p_a = norm(rp * m)
    p.reach(n[0] + s, n[1] + s, n[2] + s, q, G @ (np.asarray(pole, float) * m), rest_pole=p_a)
    d = (D2 if small else D1) * m
    p.aim(n[2] + s, rot_between(d, G @ norm(V(*point))))


def tracks(p, u):
    """Rolls it on by `u` lug pitches; whole pitches look the same, so the lugs only ever move by the
    fraction."""
    f = u % 1.0
    for s in "lr":
        for i, (z, y, r) in enumerate(WHEELS):
            p.turn("wheel%d_%s" % (i, s), x=u * PLEN / LUGS / (r + 0.014) * 57.3)
        for i in range(LUGS // 2):
            c0, d0 = along((2 * i + 0.5) / LUGS)
            c1, d1 = along((2 * i + 0.5 + WAY * f) / LUGS)
            p.move("lug%d_%s" % (i, s), (0, c1[1] - c0[1], c1[0] - c0[0]))
            p.turn("lug%d_%s" % (i, s), x=-math.degrees(math.atan2(d0[0] * d1[1] - d0[1] * d1[0], d0.dot(d1))))


# the belt has to run forwards over the top
WAY = 1 if along(int(PATH[:, 1].argmax()) / len(PATH))[1][0] > 0 else -1


def stance(p, bow=0.0, twist=0.0, up=0.0, lean=0.0):
    """The stalk folds in two places so the lamp stays over the work."""
    p.turn("spine_01", x=8 + bow * 0.5, z=lean * 0.5)
    p.turn("spine_02", x=-10 + up + bow * 0.2, y=twist * 0.4)
    p.turn("spine_03", x=6 + bow * 0.3, y=twist * 0.6, z=lean * 0.5)


def idle(t, p):
    L = 5.2
    w = 2 * math.pi * t / L
    look = keys({0: 0, 0.55: 0, 0.75: 1, 1.9: 1, 2.1: -0.6, 2.9: -0.6, 3.1: 0.2, 3.9: 0.2, 4.1: 0, 5.0: 0}, L)(t)
    stoop = keys({0: 0, 2.1: 0, 2.5: 1, 3.8: 1, 4.3: 0}, L)(t)
    twd = keys({0: 0, 0.9: 0, 1.0: 1, 1.15: 0, 1.25: 1, 1.40: 0, 1.50: 1, 1.7: 0}, L)(t)
    tap = keys({2.5: 0, 2.62: 1, 2.76: 0, 2.88: 1, 3.02: 0, 3.5: 0, 3.62: 1, 3.76: 0}, L)(t)
    p.move("pelvis", (0, 0.002 * math.sin(2 * w), 0))
    stance(p, 20 * stoop + 1.5 * math.sin(w), 18 * look, 3 * math.sin(w))
    p.turn("neck_01", x=4 + 12 * stoop, y=8 * look)
    p.turn("Head", x=10 + 14 * stoop, y=16 * look, z=keys({0: 0, 0.95: 0, 1.10: 14, 1.8: 14, 2.0: 0, 2.7: 0, 2.85: -12, 3.4: -12, 3.6: 0}, L)(t))
    p.turn("shade", x=keys({0: 0, 0.60: 0, 0.68: 22, 0.76: 0, 1.95: 0, 2.05: -26, 3.4: -26, 3.55: 0, 4.55: 0, 4.62: 26, 4.70: 0}, L)(t))
    grab(p, "l", R1["l"] + [0, 0.02 * math.sin(w), 0.03 * tap], (-0.15, -0.3 - 0.5 * stoop, 0.9))
    grab(p, "r", R1["r"] + V(0.10, 0.06, 0.04) * keys({0: 0, 0.8: 0, 0.95: 1, 1.7: 1, 1.85: 0}, L)(t), (0.25, -0.3, 0.9))
    tw = 720 * keys({0: 0, 0.95: 0, 1.70: 1, 5.2: 1})(t)
    spin(p, tw)
    grab(p, "l", R2["l"] + [0, 0.015 * math.sin(w + 1), 0.0], (-0.2, 0.1, 0.95), True)
    grab(p, "r", R2["r"] + V(0.05, 0.05, 0.02) * twd, (0.2 + 0.3 * twd, 0.1, 0.95), True)


def spin(p, deg):
    """Turns the socket about its own spindle."""
    from scipy.spatial.transform import Rotation as Ro
    i = p.i("tool_r")
    p.D[i] = p.D[i] @ Ro.from_rotvec(math.radians(deg) * D1 * X.MX).as_matrix()
    p.fk()


T_RUN = 0.60


def run(t, p):
    """Flat out on its tracks, arms tucked, the stalk whipping over every join in the floor."""
    w = 2 * math.pi * t / T_RUN
    j = math.sin(2 * w)
    p.move("pelvis", (0.004 * math.sin(w), 0.006 + 0.006 * j, 0))
    p.turn("pelvis", x=-3 + 1.6 * math.sin(2 * w + 0.6), z=1.4 * math.sin(w))
    stance(p, 22 + 3 * math.sin(2 * w - 0.6), 0, 0, 3.0 * math.sin(w - 0.6))
    p.turn("neck_01", x=-6 + 3 * math.sin(2 * w - 1.2))
    p.turn("Head", x=-14 + 3 * math.sin(2 * w - 1.6), z=-3 * math.sin(w - 0.8))
    p.turn("shade", x=-14 + 5 * math.sin(2 * w - 1.6))
    frame_no = round(t * 30)
    tracks(p, frame_no / 3.0)
    for s in "lr":                 # and the wheels a whole number of spokes each time round
        for i in range(4):
            i_ = p.i("wheel%d_%s" % (i, s))
            p.D[i_] = euler(24 * frame_no)
    p.fk()
    for s, m in (("l", 1), ("r", -1)):
        grab(p, s, V(0.300 * m, 0.990, 0.200 + 0.02 * math.sin(2 * w - 1)), (-0.35 * m, 0.25, 0.9))
        grab(p, s, V(0.150 * m, 0.700, 0.300 + 0.012 * math.sin(2 * w - 1.4)), (-0.4 * m, 0.3, 0.85), True)


def cast(t, p):
    """The repair: it rears up, throws all four arms out at once, and works: ratchet, spark, twist."""
    o = keys({0: 0, 0.10: -0.25, 0.30: 1, 0.95: 1, 1.25: 0})(t)
    e = max(o, 0)
    rt = keys({0: 0, 0.34: 0, 0.44: 1, 0.52: 0, 0.62: 1, 0.70: 0, 0.80: 1, 0.90: 0})(t)
    p.move("pelvis", (0, 0, 0.03 * o))
    p.turn("pelvis", x=-2 * o)
    stance(p, 4 * o, 0, -5 * o)
    p.turn("neck_01", x=4 + 5 * o)
    p.turn("Head", x=10 - 4 * o, z=8 * rt)
    p.turn("shade", x=-26 * e)
    for s, m in (("l", 1), ("r", -1)):
        k = rt if s == "l" else 1 - rt
        grab(p, s, R1[s] * (1 - o) + V(0.360 * m, 1.120 + 0.03 * k, 0.420) * o, norm(V(-0.2 * m * (1 - e) + 0.15 * m * e + 0.35 * m * (k - 0.5) * e, -0.3 + 0.35 * e, 0.9)))
        grab(p, s, R2[s] * (1 - o) + V(0.230 * m, 0.730, 0.420 + 0.02 * k) * o, norm(V(-0.2 * m + 0.35 * m * e, 0.1, 0.95)), True)
    spin(p, 1080 * keys({0: 0, 0.28: 0, 0.95: 1})(t))


def attack(t, p):
    """Nothing it owns is a weapon, but the wrench is heavy: round and down at 0.36 s."""
    wd = keys({0: 0, 0.22: 1, 0.28: 1, 0.36: 0, 0.95: 0})(t)
    h = keys({0: 0, 0.28: 0, 0.36: 1, 0.65: 0.9, 0.95: 0})(t)
    r = 1 - wd - h
    p.move("pelvis", (0, 0, -0.05 * wd + 0.10 * h))
    p.turn("pelvis", x=-3 * wd + 3 * h)
    stance(p, -8 * wd + 26 * h, 26 * wd - 26 * h)
    p.turn("Head", x=10 - 10 * h, y=-18 * wd + 18 * h)
    p.turn("shade", x=12 * wd - 20 * h)
    grab(p, "l", R1["l"] * r + V(0.330, 1.330, -0.040) * wd + V(0.080, 1.000, 0.440) * h, norm(V(-0.15, -0.3, 0.9) * r + V(0.2, 0.9, -0.3) * wd + V(-0.35, -0.55, 0.75) * h))
    grab(p, "r", R1["r"] + V(0.05, 0.10, 0.05) * (wd + h), (0.25, 0.1, 0.9))
    for s, m in (("l", 1), ("r", -1)):
        grab(p, s, R2[s] + V(0.03 * m, 0.03, -0.03) * (wd + h), (-0.2 * m, 0.3, 0.9), True)


def hit(t, p):
    k = keys({0: 0, 0.06: 1, 0.18: -0.5, 0.30: 0.25, 0.40: -0.1, 0.5: 0})(t)
    p.move("pelvis", (0, 0, -0.04 * abs(k)))
    p.turn("pelvis", x=-3 * k)
    stance(p, -18 * k, 10 * k, 0, 6 * k)
    p.turn("neck_01", x=4 - 14 * k)
    p.turn("Head", x=10 + 18 * k, z=14 * k)
    p.turn("shade", x=26 * abs(k))
    for s, m in (("l", 1), ("r", -1)):
        grab(p, s, R1[s] + V(0.05 * m, 0.10, -0.04) * abs(k), (-0.2 * m, -0.3 + 0.6 * abs(k), 0.9))
        grab(p, s, R2[s] + V(0.03 * m, 0.05, -0.04) * abs(k), (-0.2 * m, 0.1 + 0.4 * abs(k), 0.95), True)


def death(t, p):
    """The stalk gives at the joint and it folds down over its own tracks, arms last, the shade closing."""
    a = keys({0: 0, 0.07: 1, 0.24: 0.2, 0.5: 0})(t)
    f = keys({0: 0, 0.10: 0, 0.42: 0.45, 0.70: 1.05, 0.80: 0.93, 0.92: 1, 2.0: 1})(t)
    l = keys({0: 0, 0.30: 0, 0.82: 1.06, 0.92: 0.96, 1.05: 1, 2.0: 1})(t)
    tw = keys({0: 0, 1.15: 0, 1.21: 1, 1.29: 0, 1.45: 0, 1.50: 0.6, 1.58: 0, 2.0: 0})(t)
    p.move("pelvis", (0, -0.004 * f, -0.05 * a))
    p.turn("pelvis", x=-4 * a + 2 * f, z=2 * f)
    p.turn("spine_01", x=8 - 14 * a + 30 * f, z=9 * f)
    p.turn("spine_02", x=-10 + 62 * f, y=12 * f)
    p.turn("spine_03", x=6 + 22 * f, y=8 * a + 8 * f, z=-6 * f)
    p.turn("neck_01", x=4 - 16 * a + 6 * f)
    p.turn("Head", x=10 + 22 * l + 8 * tw, z=16 * a - 24 * l, y=14 * l)
    p.turn("shade", x=26 * a + 34 * l)
    for s, m in (("l", 1), ("r", -1)):
        q0 = p.at("spine_03") + p.G[p.i("spine_03")] @ (R1[s] + V(0.05 * m, 0.08, 0) * a - CHN)
        q1 = V((0.43 if s == "l" else -0.40), 0.070, 0.500 + 0.07 * m)
        u = min(max(l, 0), 1)
        q = q0 * (1 - u) + q1 * u
        q[1] = max(q[1], 0.060) + (0.03 * tw if s == "r" else 0)
        G = p.G[p.i("spine_03")]
        grab(p, s, CHN + G.T @ (q - p.at("spine_03")), G.T @ norm(V(-0.2 * m, -0.3, 0.9) * (1 - u) + V(0.35 * m, -0.10, 0.9) * u), pole=G.T @ V(0.8, 0.8, -0.2) if u > 0.3 else None)
        G = p.G[p.i("spine_01")]
        q0 = p.at("spine_01") + G @ (R2[s] - V(0, 0.440, -0.060))
        q = q0 * (1 - u) + V(0.240 * m, 0.420, 0.330) * u
        grab(p, s, V(0, 0.440, -0.060) + G.T @ (q - p.at("spine_01")), G.T @ norm(V(-0.2 * m, 0.1, 0.95) * (1 - u) + V(0.1 * m, -0.8, 0.6) * u), True)


def clips(sk):
    return [Clip("Tender_Idle", sk, 5.2, idle, loop=True, springs=SPR), Clip("Tender_Run", sk, T_RUN, run, loop=True, springs=SPR), Clip("Tender_Cast", sk, 1.25, cast, springs=SPR), Clip("Tender_Attack", sk, 0.95, attack, springs=SPR),
            Clip("Tender_HitReact", sk, 0.5, hit, springs=SPR), Clip("Tender_Death", sk, 2.0, death, springs=SPR)]
