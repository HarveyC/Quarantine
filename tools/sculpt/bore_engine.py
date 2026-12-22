"""The Bore Engine: the machine that dug the shaft, and remembers the way down. A cutterhead the width
of a room on a turntable, looking for more ground. Eight jaws round the collar grip the lip of the
shaft; four rams stand between them; and behind the iris in the middle of the wheel is the core."""
import math

import numpy as np

import machine as X
import paint as M
from anim import Clip, keys
from breaker import DIGIT  # noqa: F401
from build import Part, Skeleton
from machine import V, beam, bolts, both, drum, hazard, stencil
from sdf import Ball, Box, Cone, F, Half, Plate, Ring, Rod, Union, euler, fbm, frame, mix, norm, smooth, tube

YEL = "7a5a1c"
PIV = V(0, 2.300, -0.150)               # the trunnions
FACE = V(0, 2.300, 0.900)               # middle of the wheel
WR = 1.420
NJ, NI = 8, 6
CORE = FACE + [0, 0, -0.170]


def polar(r, a, y=0.0):
    a = math.radians(a)
    return V(r * math.sin(a), y, r * math.cos(a))


def turn(a):
    """Rest axes for something standing at bearing `a` and facing out."""
    return euler(0, a)


JAW = [22.5 + 45 * i for i in range(NJ)]


def skeleton():
    sk = Skeleton()
    sk.add("root", None, (0, 0, 0))
    sk.add("pelvis", "root", (0, 0.30, 0), tail=(0, 0.6, 0))
    for i, a in enumerate(JAW):
        c = polar(1.360, a, 0.430)
        sk.add("jaw%d" % i, "pelvis", c, turn(a), tail=c + turn(a) @ V(0, 0.8, 0.3))
    for i in range(4):
        c = polar(1.10, 90 * i, 0.360)
        sk.add("ram%d" % i, "pelvis", c, turn(90 * i), tail=c + polar(0.6, 90 * i))
    sk.add("spine_03", "pelvis", (0, 0.900, 0), tail=(0, 1.6, 0))
    sk.add("Head", "spine_03", PIV, tail=PIV + [0, 0, 0.6])
    sk.add("cutter", "Head", FACE, tail=FACE + [0, 0, 0.3])
    for i in range(NI):
        a = i * 360 / NI
        c = FACE + euler(0, 0, a) @ V(0, 0.400, 0.105)
        sk.add("iris%d" % i, "Head", c, euler(0, 0, a), tail=c + euler(0, 0, a) @ V(0, -0.3, 0))
    sk.add("core", "Head", CORE, tail=CORE + [0, 0, 0.2])
    sk.add("muzzle", "Head", FACE + [0, 0, 0.3])
    sk.add("fan", "Head", PIV + [0, 0, -1.300], tail=PIV + [0, 0, -1.5])
    for s, x in (("l", 1), ("r", -1)):
        sk.add("cap_" + s, "Head", PIV + [x * 0.420, 1.480, -0.700], tail=PIV + [x * 0.42, 1.48, -0.80])
    X.piston_bones(sk, PIST)
    return sk


PIST = {"tilt": ("spine_03", V(0.560, 0.960, -0.680), "Head", PIV + V(0.560, -0.420, -0.980), 0.085), "tilt2": ("spine_03", V(-0.560, 0.960, -0.680), "Head", PIV + V(-0.560, -0.420, -0.980), 0.085)}


# --- the collar ----------------------------------------------------------------------------------------

def collar():
    """A ring of cast segments bolted to the lip of the shaft."""
    k = [Rod((0, 0.0, 0), (0, 0.200, 0), 1.560, 0.025), Rod((0, 0.18, 0), (0, 0.430, 0), 1.330, 0.030, 1.220), Rod((0, 0.40, 0), (0, 0.560, 0), 1.050, 0.020)]
    k = [Union(k, 0.01).cut(Rod((0, -0.2, 0), (0, 0.7, 0), 0.60, 0.01))]
    for a in JAW:                # the ears each jaw hangs between
        T = turn(a)
        for s in (1, -1):
            k.append(Plate([(-0.17, 0.10), (0.17, 0.10), (0.10, 0.52), (-0.02, 0.52)], 0.060, polar(1.330, a) + T @ V(s * 0.255, 0, 0), T @ euler(0, -90), e=0.006))
    return Union(k)


def collar_steel():
    k = [Ring((0, 0.480, 0), (0, 1, 0), 1.070, 0.030)]
    for i in range(48):
        k += bolts([polar(1.460, i * 7.5, 0.200)], (0, 1, 0), 0.030, 0.026)
    for i in range(72):          # the slew ring's teeth
        a = i * 5.0
        k.append(Box(polar(1.075, a, 0.520), (0.048, 0.080, 0.070), 0.005, turn(a)))
    for a in JAW:
        T = turn(a)
        k.append(Rod(polar(1.360, a, 0.430) - T @ V(0.33, 0, 0), polar(1.360, a, 0.430) + T @ V(0.33, 0, 0), 0.062, 0.008))
    for i in range(4):           # housings of the four rams
        a = 90 * i
        T = turn(a)
        c = polar(1.0, a, 0.360)
        k.append(Union([Rod(c, c + T @ V(0, 0, 0.560), 0.205, 0.015), Ring(c + T @ V(0, 0, 0.540), T @ V(0, 0, 1), 0.200, 0.028), Ring(c + T @ V(0, 0, 0.30), T @ V(0, 0, 1), 0.200, 0.020)]).cut(Rod(c + T @ V(0, 0, 0.2), c + T @ V(0, 0, 0.8), 0.150, 0.004)))
        for j in range(8):
            t = j * math.pi / 4
            k += bolts([c + T @ V(0.200 * math.cos(t), 0.200 * math.sin(t), 0.560)], T @ V(0, 0, 1), 0.020, 0.018)
    return Union(k)


def jaw(i):
    """A grab as tall as a man's chest, standing open."""
    a = JAW[i]
    T = turn(a)
    c = polar(1.360, a, 0.430)
    pts = [(-0.10, -0.14), (0.13, -0.10), (0.24, 0.20), (0.36, 0.52), (0.27, 0.86), (0.08, 1.06), (0.10, 0.80), (0.02, 0.50), (-0.12, 0.22)]
    k = [Plate([(-z, y) for z, y in pts][::-1], 0.290, c, T @ euler(0, 90) @ np.diag([1, 1, 1]), e=0.012, ch=0.030)]
    n = Union(k)
    for s in (1, -1):
        n = n.cut(Box(c + T @ V(s * 0.150, 0.34, 0.14), (0.08, 0.34, 0.12), 0.02, T @ euler(18)), 0.006)
    return n


def jaw_steel(i):
    """Three teeth to a jaw, and the wear plate behind them."""
    a = JAW[i]
    T = turn(a)
    c = polar(1.360, a, 0.430)
    k = [Rod(c - T @ V(0.195, 0, 0), c + T @ V(0.195, 0, 0), 0.115, 0.012)]
    for x in (-0.125, 0.0, 0.125):
        p, q = c + T @ V(x, 0.86, 0.20), c + T @ V(x * 1.12, 1.24, -0.06)
        k += [Cone(p, (p + q) / 2 + T @ V(0, 0.03, 0.035), 0.062, 0.050), Cone((p + q) / 2 + T @ V(0, 0.03, 0.035), q, 0.050, 0.012)]
    for y, z in ((0.26, 0.265), (0.42, 0.330), (0.58, 0.370)):
        k.append(Box(c + T @ V(0, y, z), (0.300, 0.050, 0.050), 0.006, T @ euler(-20)))
    return Union(k)


def ram(i):
    a = 90 * i
    T = turn(a)
    c = polar(1.0, a, 0.360)
    return Rod(c - T @ V(0, 0, 0.62 - 0.03 * (i % 2)), c + T @ V(0, 0, 0.640), 0.112, 0.008)


def ram_head(i):
    a = 90 * i
    T = turn(a)
    c = polar(1.0, a, 0.360) + T @ V(0, 0, 0.640)
    k = [Rod(c, c + T @ V(0, 0, 0.130), 0.235, 0.020, sides=8), Rod(c - T @ V(0, 0, 0.05), c + T @ V(0, 0, 0.02), 0.150, 0.008)]
    for x in (-1, 0, 1):
        for y in (-1, 0, 1):
            k.append(Cone(c + T @ V(x * 0.105, y * 0.105, 0.12), c + T @ V(x * 0.105, y * 0.105, 0.185), 0.045, 0.012))
    return Union(k)


# --- the turret --------------------------------------------------------------------------------------------

def turret():
    k = [Rod((0, 0.565, 0), (0, 0.840, 0), 0.960, 0.030), Rod((0, 0.82, 0), (0, 1.120, 0), 0.900, 0.05, 0.660)]
    for s in (1, -1):            # cheeks that carry the trunnions
        pts = [(-0.62, 0.80), (0.62, 0.80), (0.44, 1.55), (0.30, 2.42), (-0.28, 2.42), (-0.52, 1.50)]
        c = Plate([(-z, y) for z, y in pts][::-1], 0.150, (s * 1.115, 0, PIV[2] + 0.02), euler(0, 90), e=0.010, ch=0.030)
        c = c.cut(Plate([(-z, y) for z, y in ((-0.26, 1.10), (0.26, 1.10), (0.18, 1.70), (-0.22, 1.70))][::-1], 0.5, (s * 1.115, 0, PIV[2] + 0.02), euler(0, 90), rc=0.05), 0.008)
        k += [c, Box((s * 0.98, 0.86, PIV[2] + 0.02), (0.42, 0.16, 1.05), 0.02, ch=0.03)]
    return Union(k)


def turret_steel():
    k = []
    for s in (1, -1):
        k.append(drum((s * 1.120, PIV[1], PIV[2]), 0.255, 0.230, 0.015))
        for i in range(4):       # rungs, for whoever greased it
            k.append(tube([(s * 1.20, 1.02 + 0.2 * i, PIV[2] - 0.14), (s * 1.265, 1.02 + 0.2 * i, PIV[2] - 0.14), (s * 1.265, 1.02 + 0.2 * i, PIV[2] + 0.14), (s * 1.20, 1.02 + 0.2 * i, PIV[2] + 0.14)], 0.014))
    for i in range(24):
        k += bolts([polar(0.880, 15 * i, 0.835)], (0, 1, 0), 0.024, 0.022)
    return Union(k)


# --- the head -------------------------------------------------------------------------------------------------

def shield():
    """The barrel behind the wheel."""
    a = lambda z: PIV + V(0, 0, z)
    k = [Rod(a(0.480), a(0.880), 1.260, 0.03, 1.330), Rod(a(-0.420), a(0.520), 0.900, 0.04, 1.000), Rod(a(-1.040), a(-0.380), 0.800, 0.05, 0.900), Rod(a(-1.220), a(-1.0), 0.640, 0.03, 0.780)]
    n = Union(k, 0.012)
    for i in range(12):          # access hatches round the rim
        t = math.radians(15 + 30 * i)
        d = V(math.sin(t), math.cos(t), 0)
        n = n.cut(Box(a(0.700) + d * 1.325, (0.30, 0.060, 0.20), 0.02, euler(0, 0, -math.degrees(t))), 0.004)
    for s in (1, -1):
        n = Union([n, (Box(a(0.02) + [s * 0.90, 0, 0], (0.24, 0.62, 0.66), 0.03, ch=0.05), 0.01)])
    return n.cut(Rod(a(-1.4), a(-1.10), 0.560, 0.01), 0.004).cut(Rod(FACE - [0, 0, 0.30], FACE + [0, 0, 0.3], 0.560, 0.01), 0.004)


def shield_steel():
    a = lambda z: PIV + V(0, 0, z)
    k = [Ring(a(0.870), (0, 0, 1), 1.315, 0.034), Ring(a(0.490), (0, 0, 1), 1.255, 0.026), Ring(a(-0.395), (0, 0, 1), 0.905, 0.030), Ring(a(-1.120), (0, 0, 1), 0.630, 0.040)]
    for i in range(10):          # thrust jacks along the barrel
        t = math.radians(18 + 36 * i)
        d = V(math.sin(t), math.cos(t), 0)
        if abs(d[0]) > 0.9:
            continue
        k += [Rod(a(-0.30) + d * 0.985, a(0.18) + d * 1.055, 0.058, 0.008), Rod(a(0.16) + d * 1.050, a(0.50) + d * 1.100, 0.034, 0.004), Rod(a(-0.36) + d * 0.980, a(-0.27) + d * 0.990, 0.072, 0.008)]
    for x in (-0.42, 0.42):      # stacks
        k += [Rod(a(-0.70) + [x, 0.70, 0], a(-0.70) + [x, 1.440, 0], 0.092, 0.008), Rod(a(-0.70) + [x, 0.92, 0], a(-0.70) + [x, 1.24, 0], 0.128, 0.012)]
    k += [Rod(a(-1.105), a(-1.085), 0.10, 0.01)] + [Rod(a(-1.13) + V(0.55 * math.cos(t), 0.55 * math.sin(t), 0), a(-1.13) - V(0.55 * math.cos(t), 0.55 * math.sin(t), 0), 0.014) for t in (0.0, 1.047, 2.094)]
    # the hub the wheel turns on, and the iris sits in
    k += [Union([Rod(FACE - [0, 0, 0.22], FACE + [0, 0, 0.090], 0.500, 0.012)]).cut(Rod(FACE - [0, 0, 0.18], FACE + [0, 0, 0.2], 0.395, 0.006))]
    for i in range(12):
        t = math.radians(30 * i + 15)
        k += bolts([FACE + V(0.448 * math.sin(t), 0.448 * math.cos(t), 0.088)], (0, 0, 1), 0.022, 0.02)
    return Union(k)


def pipes():
    """Coolant, in and out; three of these go to the valves."""
    a = lambda z: PIV + V(0, 0, z)
    k = []
    for x in (-0.24, 0.0, 0.24):
        k.append(tube([a(0.30) + [x, 0.96, 0], a(0.24) + [x, 1.16, 0], a(-0.20) + [x * 1.1, 1.18, 0], a(-0.62) + [x * 0.9, 1.10, 0], a(-1.02) + [x * 0.8, 0.94, 0], a(-1.12) + [x * 0.7, 0.62, 0]], 0.062, n=22))
    for s in (1, -1):
        k.append(tube([a(-0.55) + [s * 0.80, -0.20, 0], a(-0.75) + [s * 1.02, -0.50, 0], (s * 0.96, 1.30, -0.78), (s * 0.62, 0.90, -0.62)], 0.055, n=18))
        k.append(tube([a(-0.45) + [s * 0.84, 0.05, 0], a(-0.72) + [s * 1.16, -0.30, 0], (s * 1.08, 1.20, -0.88), (s * 0.70, 0.86, -0.56)], 0.038, n=18))
    return Union(k)


def fan():
    c = PIV + V(0, 0, -1.300 + 0.23)
    k = [Rod(c - [0, 0, 0.05], c + [0, 0, 0.03], 0.110, 0.01)]
    for i in range(7):
        t = i * 2 * math.pi / 7
        d = V(math.cos(t), math.sin(t), 0)
        k.append(Box(c + d * 0.30, (0.42, 0.150, 0.016), 0.005, euler(0, 0, math.degrees(t)) @ euler(32)))
    return Union(k)


# --- the wheel ------------------------------------------------------------------------------------------------

def cutters():
    """(place, tilt outward, bearing) of every disc: a double spiral, so each cuts its own groove."""
    out = []
    for arm in range(6):
        for j in range(4):
            r = 0.640 + 0.205 * j + 0.034 * arm
            a = arm * 60 + (0 if j % 2 else 0)
            if r > WR - 0.05:
                continue
            out.append((r, a))
    return out


def wheel():
    """Six spokes and the plate between them, open where the spoil goes through."""
    z = V(0, 0, 1)
    n = Union([Rod(FACE - z * 0.02, FACE + z * 0.120, WR, 0.035)]).cut(Rod(FACE - z, FACE + z, 0.512, 0.004))
    for i in range(6):           # muck slots
        for r0, r1, w0, w1 in ((0.640, 1.260, 0.10, 0.26),):
            a = 30 + 60 * i
            T = euler(0, 0, -a)
            n = n.cut(Plate([(-w0, r0), (w0, r0), (w1, r1), (-w1, r1)], 0.6, FACE, T, rc=0.03), 0.010)
    k = [n]
    for i in range(6):
        T = euler(0, 0, -60 * i)
        k.append((Box(FACE + T @ V(0, 0.97, 0.125), (0.300, 0.86, 0.120), 0.02, T, ch=0.035), 0.004))
    k.append((Ring(FACE + z * 0.060, z, WR - 0.02, 0.055, 1.6), 0.02))
    return Union(k)


def wheel_steel():
    k = []
    for r, a in cutters():       # the discs
        T = euler(0, 0, -a)
        tip = euler(-16 * smooth(1.05, 1.40, np.array([r]))[0])
        c = FACE + T @ V(0, r, 0.205)
        ax = T @ tip @ V(0, 1, 0)
        k += [Rod(c - ax * 0.026, c + ax * 0.026, 0.108, 0.018), Rod(c - ax * 0.012, c + ax * 0.012, 0.122, 0.010), Rod(c - ax * 0.062, c + ax * 0.062, 0.055, 0.006)]
        for s in (1, -1):
            k.append(Box(c + T @ V(s * 0.0, 0, 0) + ax * s * 0.062 - [0, 0, 0.045], (0.140, 0.022, 0.110), 0.005, T))
    for i in range(6):           # scrapers along the muck slots
        for s in (1, -1):
            for j in range(4):
                a = 30 + 60 * i
                r = 0.70 + 0.155 * j
                w = 0.10 + 0.16 * (r - 0.64) / 0.62
                T = euler(0, 0, -a)
                k.append(Plate([(-0.030, -0.055), (0.050, -0.055), (0.050, 0.055), (-0.030, 0.055)], 0.075, FACE + T @ V(s * (w + 0.045), r, 0.145), T @ euler(0, s * 22), e=0.004, ch=0.012))
    for i in range(24):          # teeth on the rim
        T = euler(0, 0, -15 * i - 7.5)
        c = FACE + T @ V(0, WR + 0.005, 0.090)
        k.append(Plate([(-0.055, -0.06), (0.055, -0.06), (0.062, 0.035), (0.020, 0.075), (-0.055, 0.020)], 0.120, c + [0, 0, 0.01], T @ euler(-14), e=0.004, ch=0.012))
    return Union(k)


def iris(i):
    """One leaf of the shutter over the core."""
    T = euler(0, 0, i * 360 / NI)
    c = FACE + V(0, 0, 0.040 + 0.006 * (i % 3))
    return Plate([(-0.225, 0.392), (0.225, 0.392), (0.215, 0.240), (0.018, -0.012), (-0.018, -0.012), (-0.215, 0.240)][::-1], 0.018, c, T @ euler(-9), e=0.003)


def core():
    k = [Ball(CORE - [0, 0, 0.06], (0.290, 0.290, 0.20))]
    return Union(k).disp(lambda P: (fbm(P, 9, 3) - 0.5) * 0.05, 0.03)


def core_paint(c):
    P = c.P
    r = np.hypot(P[:, 0] - FACE[0], P[:, 1] - FACE[1])
    n = fbm(P, 11, 3)
    h = np.clip(smooth(0.30, 0.02, r) * 0.8 + (n - 0.45) * 1.3, 0, 1)
    c.col = mix(np.tile(M.rgb("7a1e08"), (len(P), 1)).astype(F), M.rgb("ffd58a"), h)
    c.glow[:, 2] = np.clip(0.45 + 0.6 * h, 0, 1)
    c.rough[:] = 0.6


def core_cage():
    k = [Ring(CORE + [0, 0, 0.09], (0, 0, 1), 0.340, 0.034)]
    for i in range(6):
        t = math.radians(60 * i)
        d = V(math.sin(t), math.cos(t), 0)
        k.append(tube([CORE + d * 0.34 + [0, 0, 0.09], CORE + d * 0.27 + [0, 0, 0.135], CORE + d * 0.16 + [0, 0, 0.155]], [0.022, 0.017, 0.010], n=8))
    return Union(k)


def lamps(glass=False):
    k = []
    for s in (1, -1):
        for y in (1.02, 0.74):
            t = math.asin(min(1, 0.0)) + s * (0.62 if y > 0.9 else 1.0)
            d = V(math.sin(t), math.cos(t), 0)
            c = PIV + d * 1.350 + [0, 0, 0.640]
            if glass:
                k.append(Rod(c + [0, 0, 0.110], c + [0, 0, 0.128], 0.074, 0.006))
            else:
                k += [Rod(c, c + [0, 0, 0.125], 0.092, 0.012), Ring(c + [0, 0, 0.122], (0, 0, 1), 0.084, 0.012), Box(c - d * 0.08, (0.07, 0.12, 0.10), 0.01, euler(0, 0, -math.degrees(t)))]
    return Union(k)


def beacons():
    return Union([Union([Rod((s * 1.115, 2.560, PIV[2]), (s * 1.115, 2.640, PIV[2]), 0.052, 0.01), Ball((s * 1.115, 2.645, PIV[2]), (0.050, 0.040, 0.050))]) for s in (1, -1)])


def dug(c):
    """Rock flour, packed into everything that faced the ground."""
    P = c.P
    n = fbm(P, 5, 4, off=3)
    k = smooth(0.40, 0.66, n + (1 - c.ao) * 0.5 - c.edge * 0.4)
    c.col = mix(c.col, M.rgb("6f6455") * (0.7 + 0.5 * fbm(P, 30, 3))[:, None], k * 0.75)
    c.rough = mix(c.rough, 0.95, k)
    if hasattr(c, "metal"):
        c.metal = (c.metal * (1 - k)).astype(F)


def grime(c):
    """Forty years of shaft: rust that has run, oil that has not, dust on every ledge."""
    P = c.P
    a = np.arctan2(P[:, 0], P[:, 2]) * 1.2
    run = fbm(np.stack([a * 7, P[:, 1] * 0.7, P[:, 2] * 3], 1).astype(F), 1.0, 4, off=11)
    big = fbm(P, 1.7, 4, off=5)
    rust = smooth(0.56, 0.70, run * 0.6 + big * 0.5) * smooth(0.6, -0.2, c.N[:, 1] if hasattr(c, "N") else P[:, 1] * 0)
    c.col = mix(c.col, M.rgb("4a2412") * (0.7 + 0.6 * fbm(P, 22, 3))[:, None], rust * 0.72)
    oil = smooth(0.50, 0.68, big + (1 - c.ao) * 0.45)
    c.col = mix(c.col, M.rgb("17130e"), oil * 0.62)
    low = smooth(0.75, 0.05, P[:, 1] + (big - 0.5) * 0.7)
    c.col = mix(c.col, M.rgb("5d5243"), low * 0.32)
    c.rough = mix(c.rough, 0.85, np.maximum(rust, low) * 0.8)


def parts():
    rim = lambda P: smooth(1.215, 1.23, np.hypot(P[:, 0], P[:, 1] - PIV[1])) * (P[:, 2] > PIV[2] + 0.46)
    lip = lambda P: smooth(1.36, 1.38, np.hypot(P[:, 0], P[:, 2])) * (P[:, 1] < 0.24)
    ang = lambda P: np.arctan2(P[:, 0], P[:, 2])

    def ring_hazard(c):
        P = c.P
        s = (ang(P) * 1.5 / 0.26 + P[:, 1] * 2) % 1.0
        on = smooth(0.0, 0.03, s) * smooth(0.52, 0.49, s) * smooth(0.30, 0.42, fbm(P, 14, 3))
        c.col = mix(c.col, M.rgb("16150f"), on * lip(P))

    def rim_hazard(c):
        P = c.P
        a = np.arctan2(P[:, 0], P[:, 1] - PIV[1])
        s = (a * 1.32 / 0.27 + P[:, 2] * 2.4) % 1.0
        on = smooth(0.0, 0.03, s) * smooth(0.52, 0.49, s) * smooth(0.30, 0.42, fbm(P, 14, 3))
        c.col = mix(c.col, M.rgb("16150f"), on * rim(P))
    num = stencil("01", (1.196, 1.92, PIV[2] + 0.02), (0, 0, -1), (0, 1, 0), 0.20)
    num2 = stencil("01", (-1.196, 1.92, PIV[2] - 0.02), (0, 0, 1), (0, 1, 0), 0.20)
    out = [
        Part("collar", collar(), both(X.paint(YEL, 1.3, ring_hazard), grime), "pelvis", 0.020, 3200, uv=0.8),
        Part("collar_steel", collar_steel(), both(X.steel, dug), "pelvis", 0.014, 5200, uv=0.7),
        Part("turret", turret(), both(X.paint(YEL, 1.1, both(num, num2)), grime), "spine_03", 0.018, 2600, uv=0.8),
        Part("turret_steel", turret_steel(), X.steel, "spine_03", 0.012, 2600, uv=0.7),
        Part("shield", shield(), both(X.paint(YEL, 1.1, rim_hazard), grime), "Head", 0.020, 3600, uv=0.8),
        Part("shield_steel", shield_steel(), X.steel, "Head", 0.014, 4600, uv=0.7),
        Part("pipes", pipes(), X.paint("4c5a5e", 1.0), "Head", 0.014, 2600, uv=0.7),
        Part("fan", fan(), X.steel, "fan", 0.010, 420, uv=0.6),
        Part("wheel", wheel(), both(X.paint("5c4a24", 1.6), dug), "cutter", 0.018, 3600, uv=1.0),
        Part("wheel_steel", wheel_steel(), X.bare, "cutter", 0.011, 9000, uv=0.8),
        Part("core", core(), core_paint, "core", 0.014, 700, uv=0.8, hide=False),
        Part("core_cage", core_cage(), M.metal("4b4038", 0.6, heat=0.8), "Head", 0.010, 700, uv=0.7, hide=False),
        Part("lamps", lamps(), X.dark, "Head", 0.010, 900, uv=0.7),
        Part("lamp_glass", lamps(True), M.glowing("ffd9a0", 2, 0.85), "Head", 0.007, 300, uv=0.6, hide=False),
        Part("beacons", beacons(), M.glowing("d8641c", 2, 0.7), "spine_03", 0.009, 260, uv=0.6, hide=False),
    ]
    for i in range(NI):
        out.append(Part("iris%d" % i, iris(i), X.steel, "iris%d" % i, 0.007, 160, uv=0.9, hide=False))
    for i in range(NJ):
        out += [Part("jaw%d" % i, jaw(i), both(X.paint(YEL, 1.5), grime), "jaw%d" % i, 0.016, 520, uv=0.7), Part("jaw_steel%d" % i, jaw_steel(i), both(X.bare, dug), "jaw%d" % i, 0.012, 620, uv=0.6)]
    for i in range(4):
        out += [Part("ram%d" % i, ram(i), X.chrome, "ram%d" % i, 0.012, 160, uv=0.6), Part("ram_head%d" % i, ram_head(i), X.bare, "ram%d" % i, 0.012, 560, uv=0.7)]
    for s, x in (("l", 1), ("r", -1)):
        c = PIV + [x * 0.420, 1.450, -0.700]
        out.append(Part("cap_" + s, Rod(c - [0, 0, 0.0], c + [0, 0.022, 0], 0.104, 0.005), X.steel, "cap_" + s, 0.009, 90, uv=0.6, hide=False))
    return out + X.piston_parts(PIST, 0.011, 420)


# --- movement -----------------------------------------------------------------------------------------------------

def spin(p, deg):
    p.turn("cutter", z=deg)


def shutter(p, k):
    """The iris: 0 shut, 1 open. Every leaf slides out behind the hub and turns as it goes."""
    for i in range(NI):
        T = euler(0, 0, i * 360 / NI)
        p.move("iris%d" % i, T @ V(0.10 * k, 0.300 * k, -0.085 * k))
        p.turn("iris%d" % i, x=-8 * k, own=True)


def jaws(p, f):
    for i in range(NJ):
        p.turn("jaw%d" % i, x=f(i), own=True)


def rams(p, f):
    for i in range(4):
        p.move("ram%d" % i, polar(f(i), 90 * i))


def hum(p, t, a=1.0):
    """It is running, and nothing under it is level."""
    p.move("spine_03", (0.004 * a * math.sin(2 * math.pi * 7 * t), 0.005 * a * math.sin(2 * math.pi * 9 * t), 0))
    p.turn("Head", z=0.15 * a * math.sin(2 * math.pi * 8 * t))
    k = max(0.0, math.sin(2 * math.pi * 3 * t)) * a
    p.turn("cap_l", x=-34 * k)
    p.turn("cap_r", x=-34 * max(0.0, math.sin(2 * math.pi * 3 * t + 2.2)) * a)
    p.turn("fan", z=360 * 3 * t)


def idle(t, p):
    """The wheel goes round once in six seconds. It looks for the way down."""
    L = 6.0
    w = 2 * math.pi * t / L
    p.turn("spine_03", y=12 * math.sin(w))
    p.turn("Head", x=-7 + 7 * math.sin(w + 1.2))
    hum(p, t)
    spin(p, -360 * t / L)
    shutter(p, 0.03 + 0.03 * math.sin(2 * w))
    jaws(p, lambda i: 7 + 5 * math.sin(w * 1 + i * math.pi / 2))
    rams(p, lambda i: 0.025 * math.sin(2 * w + i * 1.6))
    X.pistons(p, PIST)


def run(t, p):
    idle(t, p)


def brace(t, p):
    """The valves are gone: the iris stands open and it cannot get its breath."""
    L = 3.0
    w = 2 * math.pi * t / L
    p.turn("spine_03", y=4 * math.sin(w))
    p.turn("Head", x=-15 + 2.5 * math.sin(2 * w))
    hum(p, t, 2.6)
    spin(p, -360 * t / L)
    shutter(p, 1.0)
    p.move("core", (0, 0, 0.055 + 0.030 * math.sin(4 * w)))
    jaws(p, lambda i: 26 + 7 * math.sin(3 * w + i * 2.0))
    rams(p, lambda i: -0.05)
    X.pistons(p, PIST)


def cast(t, p):
    """The rams. Drawn back, and out at 0.34 s."""
    back = keys({0: 0, 0.22: 1, 0.30: 1, 0.34: 0, 1.2: 0})(t)
    out = keys({0: 0, 0.29: 0, 0.34: 1.0, 0.40: 0.94, 0.62: 0.94, 1.1: 0, 1.2: 0})(t)
    kick = keys({0: 0, 0.32: 0, 0.37: 1, 0.50: -0.3, 0.62: 0.1, 0.80: 0, 1.2: 0})(t)
    p.move("spine_03", (0, 0.045 * kick, 0))
    p.turn("Head", x=-0.5 + 5 * back - 6 * kick)
    hum(p, t, 1.6)
    spin(p, -60 * t)
    shutter(p, 0.04)
    jaws(p, lambda i: 9 - 6 * back + 7 * kick)
    rams(p, lambda i: -0.10 * back + 1.15 * out)
    X.pistons(p, PIST)


def attack(t, p):
    """The jaws. They rear, and they shut on whatever is standing there, at 0.42 s."""
    up = keys({0: 0, 0.24: 1, 0.33: 1.05, 0.42: 0, 1.4: 0})(t)
    dn = keys({0: 0, 0.33: 0, 0.42: 1.0, 0.47: 0.93, 0.54: 1.0, 0.86: 0.97, 1.34: 0, 1.4: 0})(t)
    kick = keys({0: 0, 0.41: 0, 0.46: 1, 0.60: -0.3, 0.75: 0, 1.4: 0})(t)
    p.move("spine_03", (0, 0.05 * up - 0.06 * kick, 0))
    p.turn("Head", x=-0.5 - 12 * up + 15 * dn)
    hum(p, t, 1.6)
    spin(p, -60 * t - 60 * keys({0: 0, 0.3: 0, 0.8: 1, 1.4: 1})(t))
    shutter(p, 0.04)
    jaws(p, lambda i: 9 - 22 * up + 82 * dn)
    rams(p, lambda i: -0.06 * up)
    X.pistons(p, PIST)


def hit(t, p):
    k = keys({0: 0, 0.06: 1, 0.18: -0.35, 0.32: 0.15, 0.5: 0})(t)
    p.turn("spine_03", y=5 * k)
    p.turn("Head", x=-0.5 - 5 * k, z=2 * k)
    hum(p, t, 1 + 3 * abs(k))
    spin(p, -60 * t - 5 * k)
    shutter(p, 0.04 + 0.12 * abs(k))
    jaws(p, lambda i: 9 + 6 * k * (-1) ** i)
    X.pistons(p, PIST)


def death(t, p):
    """The wheel runs down. The head goes last, and it goes the way it always wanted to."""
    s = 1 - keys({0: 0, 1.8: 1, 3.2: 1})(t)
    j = keys({0: 0, 0.10: 1, 0.22: -0.4, 0.4: 0.5, 0.55: -0.2, 0.8: 0, 3.2: 0})(t)
    dr = keys({0: 0, 0.7: 0, 1.45: 1.06, 1.58: 0.94, 1.72: 1, 3.2: 1})(t)
    d2 = keys({0: 0, 1.40: 0, 1.50: 1, 3.2: 1})(t)
    p.move("spine_03", (0.02 * j, -0.10 * d2 + 0.02 * j, 0))
    p.turn("spine_03", y=7 * j + 9 * dr, z=-4.0 * d2)
    p.turn("Head", x=-0.5 - 10 * j + 27 * dr)
    hum(p, t, 3.0 * s)
    spin(p, -360 * (t - 0.5 * min(t, 1.8) ** 2 / 1.8 if t < 1.8 else 0.9) / 2)
    shutter(p, keys({0: 0.04, 0.3: 0.9, 0.9: 1.0, 1.5: 0.30, 1.6: 0.38, 3.2: 0.38})(t))
    jaws(p, lambda i: 9 + 80 * keys({0: 0, 0.5 + 0.11 * ((i * 3) % 8): 0, 0.85 + 0.11 * ((i * 3) % 8): 1.0, 0.93 + 0.11 * ((i * 3) % 8): 0.90, 1.02 + 0.11 * ((i * 3) % 8): 0.98, 3.2: 0.98})(t))
    rams(p, lambda i: 0.40 * keys({0: 0, 0.4 + 0.2 * i: 0, 0.9 + 0.2 * i: 1, 3.2: 1})(t))
    X.pistons(p, PIST)


def clips(sk):
    c = lambda n, L, f, loop=False: Clip("BoreEngine_" + n, sk, L, f, loop=loop, springs={})
    return [c("Idle", 6.0, idle, True), c("Run", 6.0, run, True), c("Brace", 3.0, brace, True), c("Cast", 1.2, cast), c("Attack", 1.4, attack), c("HitReact", 0.5, hit), c("Death", 3.2, death)]
