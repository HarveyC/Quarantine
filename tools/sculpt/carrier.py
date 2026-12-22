"""The Carrier: a kennel. A hauler's box dropped on four jacks and left where the shift ended, with two
Hounds racked behind the shutters and more on the belt behind them. It opens every few minutes, because
that is the last thing it was asked to do."""
import math

import numpy as np

import hound
import machine as X
import paint as M
from anim import Clip, keys
from build import Part, Skeleton
from machine import V, block, bolts
from sdf import Ball, Box, Plate, Ring, Rod, Union, euler, fbm, frame, smooth, tube

YEL = "7b5f22"
BX = 0.280                                        # middle of each bay
Y0, Y1 = 0.500, 1.010                             # floor and lintel
ZF = 0.470                                        # the front face
ARM = [(1, 1), (1, -1), (-1, -1), (-1, 1)]


def pin(q):
    return V(q[0] * 0.560, 0.560, q[1] * 0.330 - 0.020)


def pad_at(q):
    return V(q[0] * 0.660, 0.030, q[1] * 0.440 - 0.020)


def skeleton():
    sk = Skeleton()
    sk.add("root", None, (0, 0, 0))
    sk.add("pelvis", "root", (0, 0.50, -0.02), tail=(0, 0.6, -0.02))
    sk.add("spine_03", "pelvis", (0, 0.860, 0.0), tail=(0, 1.15, 0))
    for i, q in enumerate(ARM):
        a, b = pin(q), pad_at(q)
        sk.add("leg%d" % i, "root", b, tail=b + [0, 0.5, 0])
        sk.add("arm%d" % i, "pelvis", a, tail=V(b[0], a[1], b[2]))
    for s in "lr":
        x = BX if s == "l" else -BX
        sk.add("door_" + s, "spine_03", (x, Y1, ZF), tail=(x, Y1 - 0.3, ZF))
        sk.add("ramp_" + s, "spine_03", (x, Y0, ZF), tail=(x, Y0 + 0.2, ZF))
        sk.add("rack_" + s, "spine_03", (x, 0.60, -0.10), tail=(x, 0.70, 0.15))
        sk.add("dog_" + s, "rack_" + s, (x, 0.740, 0.020), tail=(x, 0.76, 0.20))
    sk.add("Head", "spine_03", (0, 1.330, 0.200), tail=(0, 1.33, 0.34))
    sk.add("beacon", "spine_03", (-0.420, 1.260, -0.330), tail=(-0.42, 1.36, -0.33))
    sk.add("fan", "spine_03", (0.250, 1.215, -0.240), tail=(0.25, 1.26, -0.24))
    sk.add("aer", "spine_03", (0.500, 1.215, -0.400), frame((0, 1, 0)), tail=(0.52, 1.78, -0.42))
    return sk


# --- sculpt --------------------------------------------------------------------------------------

def body():
    """A freight box with the corners knocked off, two mouths in the front of it."""
    b = block(side=[(-0.490, 0.430), (-0.520, 0.520), (-0.520, 1.080), (-0.440, 1.195), (0.340, 1.195), (0.470, 1.080), (0.470, 0.430)], front=[(0, 0.40), (0.560, 0.430), (0.590, 0.480), (0.590, 1.100), (0.500, 1.200), (0, 1.22)], w=2.0, k=0.010)
    for x in (-BX, BX):
        b = b.cut(Box((x, (Y0 + Y1) / 2, 0.12), (0.440, Y1 - Y0, 0.84), 0.012))
    for x in (-1, 1):                                            # pressed ribs down the flanks
        for z in np.linspace(-0.40, 0.34, 6):
            b = b.cut(Box((x * 0.598, 0.800, z), (0.036, 0.46, 0.052), 0.008))
    for i in range(7):
        b = b.cut(Box((0, 0.640 + i * 0.050, -0.525), (0.700, 0.022, 0.050), 0.004, euler(20)))
    b = b.cut(Box((0, 1.205, -0.060), (1.4, 0.006, 0.006), 0.001))
    return b


def inside():
    """The dark behind the doors, with the rails the racks run on."""
    k = []
    for x in (-BX, BX):
        k += [Box((x + s * 0.150, Y0 + 0.016, 0.08), (0.034, 0.032, 0.72), 0.003) for s in (-1, 1)]
        k += [Rod((x - 0.2, Y1 - 0.045, 0.40), (x + 0.2, Y1 - 0.045, 0.40), 0.014, 0.002)]
        k += [Box((x, 0.760, -0.290), (0.42, 0.50, 0.020), 0.003)]
        k += [Rod((x + s * 0.13, 0.560, -0.265), (x + s * 0.13, 0.960, -0.265), 0.022, 0.003) for s in (-1, 1)]
    return Union(k)


def frame_steel():
    """Door surround, corner castings, the skid rails it stands off on."""
    k = []
    for x in (-1, 0, 1):
        k += [Box((x * 0.535, 0.755, 0.476), (0.076 if x else 0.110, 0.600, 0.026), 0.004, ch=0.008)]
    k += [Box((0, 1.040, 0.476), (1.140, 0.054, 0.030), 0.004, ch=0.008), Box((0, 0.474, 0.476), (1.140, 0.046, 0.030), 0.004, ch=0.008)]
    for x in (-1, 1):
        k += [Box((x * 0.300, 0.415, -0.02), (0.090, 0.075, 0.900), 0.006, ch=0.014)]
        for z in (-0.480, 0.425):
            k += [Box((x * 0.555, 0.470, z), (0.105, 0.110, 0.110), 0.006, ch=0.016)]
    k += bolts([(x, 1.040, 0.490) for x in np.linspace(-0.50, 0.50, 9)], (0, 0, 1), 0.012, 0.010)
    return Union(k)


def roof_kit():
    k = [Ring((0.250, 1.215, -0.240), (0, 1, 0), 0.135, 0.014), Rod((0.250, 1.19, -0.240), (0.250, 1.238, -0.240), 0.024, 0.003)]
    k += [Rod((0.250 + s * 0.045, 1.232, -0.240 - math.sqrt(0.135 ** 2 - 0.045 ** 2)), (0.250 + s * 0.045, 1.232, -0.240 + math.sqrt(0.135 ** 2 - 0.045 ** 2)), 0.005, 0.001) for s in (-2, -1, 0, 1, 2)]
    k += [Rod((0, 1.19, 0.200), (0, 1.260, 0.200), 0.085, 0.005), Rod((0, 1.235, 0.200), (0, 1.262, 0.200), 0.098, 0.004)]
    k += [Rod((-0.420, 1.19, -0.330), (-0.420, 1.262, -0.330), 0.045, 0.004), Rod((0.500, 1.19, -0.400), (0.500, 1.245, -0.400), 0.020, 0.003)]
    for x in (-0.500, 0.500):                                      # lifting rails
        k += [tube([(x, 1.150, 0.290), (x, 1.245, 0.270), (x, 1.245, -0.05), (x, 1.180, -0.07)], 0.014, n=16)]
    k += [Box((-0.160, 1.225, -0.250), (0.300, 0.060, 0.250), 0.006, ch=0.016)]
    k += [tube([(-0.02, 1.225, -0.20), (0.03, 1.215, -0.08), (0.04, 1.215, 0.06), (0.02, 1.225, 0.13)], 0.014, n=12)]
    return Union(k)


def fan():
    c = V(0.250, 1.212, -0.240)
    k = [Rod(c + [0, -0.010, 0], c + [0, 0.012, 0], 0.030, 0.003)]
    for a in range(5):
        R = euler(0, a * 72)
        k.append(Plate([(-0.022, 0.02), (0.022, 0.02), (0.034, 0.118), (-0.030, 0.118)], 0.005, c, R @ euler(90) @ euler(0, 24), e=0.001))
    return Union(k)


def head():
    """A gimballed camera, one big eye and two small, under a visor."""
    c = V(0, 1.330, 0.200)
    b = block(side=[(0.090, 1.290), (0.085, 1.370), (0.150, 1.408), (0.290, 1.392), (0.325, 1.350), (0.315, 1.285), (0.200, 1.268)], front=[(0, 1.26), (0.105, 1.280), (0.125, 1.320), (0.115, 1.375), (0.070, 1.41), (0, 1.41)], w=0.5, k=0.006)
    b = b.cut(Rod((0, 1.330, 0.28), (0, 1.330, 0.40), 0.036, 0.002))
    for x in (-1, 1):
        b = b.cut(Rod((x * 0.075, 1.322, 0.28), (x * 0.075, 1.322, 0.40), 0.017, 0.002))
    k = [b, Box((0, 1.398, 0.315), (0.200, 0.010, 0.090), 0.002, euler(10))]
    return Union(k)


def head_steel():
    return Union([Rod((0, 1.255, 0.200), (0, 1.300, 0.200), 0.050, 0.004), Ring((0, 1.330, 0.318), (0, 0, 1), 0.037, 0.007), Ring((0.075, 1.322, 0.316), (0, 0, 1), 0.018, 0.004), Ring((-0.075, 1.322, 0.316), (0, 0, 1), 0.018, 0.004)])


def eyes():
    return Union([Ball((0, 1.330, 0.296), 0.032), Ball((0.075, 1.322, 0.300), 0.014), Ball((-0.075, 1.322, 0.300), 0.014)])


def beacon():
    return Rod((-0.420, 1.262, -0.330), (-0.420, 1.325, -0.330), 0.036, 0.014)


def aer():
    return tube([(0.500, 1.240, -0.400), (0.505, 1.50, -0.405), (0.52, 1.78, -0.42)], [0.008, 0.006, 0.0045], n=8)


def shutter():
    """The upper leaf: five slats and a handle, dented from inside."""
    x = BX
    h = 0.300
    k = [Box((x, Y1 - 0.012 - (i + 0.5) * h / 5, ZF + 0.012), (0.428, h / 5 - 0.004, 0.022), 0.003, euler(6), ch=0.005) for i in range(5)]
    k += [Box((x + s * 0.190, Y1 - 0.16, ZF + 0.002), (0.030, 0.290, 0.016), 0.002) for s in (-1, 1)]
    b = Union(k)
    return b.disp(lambda P: 0.018 * np.exp(-((P[:, 0] - x - 0.05) ** 2 + (P[:, 1] - 0.86) ** 2) / 0.006), 0.018)


def shutter_steel():
    x = BX
    return Union([Rod((x - 0.215, Y1 - 0.004, ZF + 0.012), (x + 0.215, Y1 - 0.004, ZF + 0.012), 0.014, 0.002), tube([(x - 0.05, 0.735, ZF + 0.02), (x - 0.05, 0.735, ZF + 0.055), (x + 0.05, 0.735, ZF + 0.055), (x + 0.05, 0.735, ZF + 0.02)], 0.008, n=12)])


def ramp():
    """The lower leaf drops and is the ramp: chequer plate, scored by claws."""
    x = BX
    b = Box((x, Y0 + 0.100, ZF + 0.012), (0.428, 0.188, 0.022), 0.003, ch=0.005)
    k = [b] + [Box((x + s * 0.17, Y0 + 0.100, ZF + 0.028), (0.034, 0.180, 0.014), 0.002, ch=0.004) for s in (-1, 1)]
    k += [Box((x, Y0 + 0.040 + i * 0.045, ZF - 0.002), (0.380, 0.012, 0.012), 0.002) for i in range(4)]
    return Union(k)


def rack():
    """A cradle on the rails with a clamp each side of what it holds."""
    x = BX
    k = [Box((x, 0.548, 0.00), (0.340, 0.030, 0.300), 0.004, ch=0.008), Box((x, 0.548, 0.158), (0.340, 0.050, 0.020), 0.004)]
    for s in (-1, 1):
        k += [Box((x + s * 0.158, 0.640, -0.015), (0.022, 0.190, 0.070), 0.004, ch=0.008), Box((x + s * 0.148, 0.720, -0.015), (0.030, 0.040, 0.110), 0.004, ch=0.008)]
    return Union(k)


# where a Hound's chest and head sit when it is racked: nose down a little, chin on the clamp
DOG = V(BX, 0.020, -0.285)


def skull_of(fn, *a):
    return fn(*a).at(DOG + [0, -0.045, -0.105])


def outrigger(i):
    q = ARM[i]
    a, b = pin(q), pad_at(q)
    e = V(b[0], a[1], b[2])
    k = [X.beam(a - (e - a) * 0.6, e, 0.110, 0.095, z=(0, 1, 0), ch=0.014), Rod(e + [0, 0.085, 0], e + [0, -0.180, 0], 0.050, 0.005), Rod(e + [0, -0.150, 0], e + [0, -0.180, 0], 0.058, 0.004), Rod(e + [0, 0.080, 0], e + [0, 0.100, 0], 0.040, 0.004, sides=6)]
    return Union(k)


def ram(i):
    f = pad_at(ARM[i])
    return Union([Rod(f + [0, 0.02, 0], f + [0, 0.42, 0], 0.032, 0.002)])


def pad(i):
    f = pad_at(ARM[i])
    return Union([Box(f + [0, -0.016, 0], (0.210, 0.026, 0.210), 0.005, ch=0.028), Box(f + [0, 0.002, 0], (0.130, 0.024, 0.130), 0.005, ch=0.020), Rod(f, f + [0, 0.055, 0], 0.048, 0.006)] + bolts([f + V(x * 0.075, -0.004, z * 0.075) for x in (-1, 1) for z in (-1, 1)], (0, 1, 0), 0.010, 0.010))


def number(c):
    for s in (1, -1):
        X.stencil("08", (s * 0.590, 1.010, 0.300 if s > 0 else 0.160), (0, 0, -s), (0, 1, 0), 0.120)(c)
    X.stencil("08", (-0.230, 1.195, 0.020), (1, 0, 0), (0, 0, -1), 0.150)(c)
    X.hazard(lambda P: smooth(1.075, 1.080, P[:, 1]) * smooth(1.150, 1.145, P[:, 1]) * (P[:, 2] > 0.36), 0.11)(c)


def clawed(c):
    P = c.P
    k = smooth(0.90, 0.95, np.sin(P[:, 0] * 150 + 3 * fbm(P, 9, 2))) * smooth(0.5, 0.62, fbm(P, 11, 3, off=4)) * (c.N[:, 2] < -0.4)
    c.col = M.mix(c.col, M.rgb("8b8780"), k * 0.8)


def parts():
    yel = X.paint(YEL, 1.0)
    org = X.paint(hound.ORG, 0.9)
    org2 = X.paint(hound.ORG, 0.9, racked)
    edge = M.metal("8d8a83", 0.32, edge="e0dcd0", heat=0.45, dust=0.15)
    out = [
        Part("body", body(), X.paint(YEL, 1.0, number), "spine_03", 0.009, 2600, uv=1.15),
        Part("inside", inside(), X.dark, "spine_03", 0.006, 700, uv=0.6),
        Part("frame", frame_steel(), X.dark, "spine_03", 0.006, 1500, uv=0.8),
        Part("roof_kit", roof_kit(), X.steel, "spine_03", 0.005, 1900, uv=0.8),
        Part("fan", fan(), X.steel, "fan", 0.0035, 420, uv=0.7),
        Part("head", head(), yel, "Head", 0.004, 900, uv=1.1),
        Part("head_steel", head_steel(), X.steel, "Head", 0.0035, 420, uv=0.8),
        Part("eyes", eyes(), M.glowing("ff9a3c", 2, 1.0), "Head", 0.003, 220, uv=0.7, hide=False),
        Part("beacon", beacon(), M.glowing("d8641c", 2, 0.7), "beacon", 0.004, 140, uv=0.6, hide=False),
        Part("aer", aer(), X.dark, "aer", 0.0035, 130, uv=0.5),
        Part("shutter", shutter(), X.paint("4a4d46", 1.2), "door_l", 0.004, 900, mirror=True),
        Part("shutter_steel", shutter_steel(), X.steel, "door_l", 0.0035, 260, mirror=True, uv=0.7),
        Part("ramp", ramp(), X.paint("4a4d46", 1.4, clawed), "ramp_l", 0.004, 600, mirror=True),
        Part("rack", rack(), X.steel, "rack_l", 0.0045, 500, mirror=True, uv=0.7),
        Part("dog_chest", hound.chest().at(DOG), org2, "rack_l", 0.0055, 900, mirror=True, uv=0.8),
        Part("dog_skull", skull_of(hound.skull), org, "dog_l", 0.0036, 900, mirror=True, uv=1.1),
        Part("dog_steel", skull_of(hound.skull_steel), X.steel, "dog_l", 0.0034, 500, mirror=True, uv=0.7),
        Part("dog_blade", Union([skull_of(hound.blade, True), skull_of(hound.blade, False)]), edge, "dog_l", 0.0034, 600, mirror=True, uv=0.7),
        Part("dog_lens", skull_of(lambda: Ball((0.0, 0.838, 0.650), 0.029)), M.glowing("ff8f30", 2, 0.8), "dog_l", 0.003, 100, mirror=True, uv=0.6, hide=False),
    ]
    for i in range(4):
        out += [Part("arm%d" % i, outrigger(i), yel, "arm%d" % i, 0.0055, 500, uv=0.8), Part("ram%d" % i, ram(i), X.chrome, "leg%d" % i, 0.0045, 120, uv=0.6), Part("pad%d" % i, pad(i), X.steel, "leg%d" % i, 0.0045, 400, uv=0.7)]
    return out


def racked(c):
    """The rescue band, where the racked chest has it."""
    z = c.P[:, 2] - DOG[2]
    k = smooth(0.128, 0.132, z) * smooth(0.318, 0.314, z)
    c.col = M.mix(c.col, M.rgb("a89f89") * (0.8 + 0.3 * fbm(c.P, 9))[:, None], k)


# --- movement ------------------------------------------------------------------------------------

SPR = {"aer": (90, 1.6, 1.0)}


def doors(p, l, r, ll=None, lr=None):
    """0 shut, 1 open; the ramp follows its shutter unless told otherwise."""
    for s, k, q in (("l", l, ll), ("r", r, lr)):
        p.turn("door_" + s, x=-112 * k)
        p.turn("ramp_" + s, x=128 * (k if q is None else q))


def stand(p, drop=0.0, x=0.0, z=0.0):
    """The box settles; the pads stay on the floor and the rams slide in and out of it."""
    p.move("pelvis", (0, -drop, 0))
    p.turn("pelvis", x=x, z=z)


def machine_on(p, t, L):
    p.turn("beacon", y=360 * round(L) * t / L)
    p.turn("fan", y=-360 * 3 * round(L) * t / L)


def idle(t, p):
    L = 6.0
    w = 2 * math.pi * t / L
    y = keys({0: 0, 0.6: 0, 0.95: 48, 1.05: 45, 2.2: 45, 2.7: -56, 2.8: -53, 4.0: -53, 4.35: 0, 6.0: 0}, L)(t)
    bump = keys({0: 0, 3.10: 0, 3.15: 1, 3.24: -0.4, 3.34: 0, 3.52: 0, 3.57: 0.8, 3.66: -0.3, 3.78: 0}, L)(t)        # something inside wants out
    peek = keys({0: 0, 4.55: 0, 4.70: 0.20, 4.78: 0.17, 5.25: 0.17, 5.36: 0, 5.40: 0.02, 5.46: 0}, L)(t)
    stand(p, 0.004 * math.sin(w), 0.5 * bump, 0.8 * bump)
    p.turn("Head", y=y, x=4 + 3 * math.sin(2 * w))
    doors(p, 0.05 * abs(bump) + peek * 0.4, 0.13 * max(bump, 0), 0.0, 0.02 * abs(bump))
    p.turn("dog_l", x=8 * peek * 5, y=22 * keys({0: 0, 4.7: 0, 4.85: 1, 5.05: -1, 5.25: 0}, L)(t))
    p.move("rack_r", (0, 0, 0.03 * max(bump, 0)))
    machine_on(p, t, L)


def run(t, p):
    stand(p, 0.004 * math.sin(2 * math.pi * t / 0.5), 0.5 * math.sin(2 * math.pi * t / 0.5))
    p.turn("fan", y=-720 * t)


def cast(t, p):
    """Both shutters bang up, the ramps drop, and the racks throw what they are holding forward."""
    o = keys({0: 0, 0.12: 1.06, 0.18: 0.96, 0.24: 1, 1.10: 1, 1.38: 0, 1.43: 0.05, 1.5: 0})(t)
    r = keys({0: 0, 0.03: 0, 0.17: 1.04, 0.22: 0.95, 0.28: 1, 1.0: 1, 1.30: 0, 1.5: 0})(t)
    s = keys({0: 0, 0.14: 0, 0.26: 1, 0.36: 0.96, 0.75: 0.96, 1.05: 0, 1.5: 0})(t)
    j = keys({0: 0, 0.12: 0, 0.17: 1, 0.25: -0.5, 0.34: 0.25, 0.45: 0, 1.36: 0, 1.40: 0.6, 1.5: 0})(t)
    stand(p, 0.018 * abs(j), 2.2 * j + 1.2 * s)
    p.turn("Head", x=4 + 16 * s, y=0)
    doors(p, o, o, r, r)
    for q in "lr":
        p.move("rack_" + q, (0, 0, 0.370 * s))
        p.turn("dog_" + q, x=-14 * s + 6 * j, y=(9 if q == "l" else -9) * s)
    machine_on(p, t, 1.5)


def hit(t, p):
    k = keys({0: 0, 0.05: 1, 0.14: -0.6, 0.23: 0.35, 0.33: -0.15, 0.5: 0})(t)
    stand(p, 0.014 * abs(k), -2.4 * k, 1.4 * k)
    p.turn("Head", x=4 - 14 * k, y=18 * k)
    doors(p, 0.10 * abs(k), 0.14 * abs(k), 0.03 * abs(k), 0.02 * abs(k))
    p.turn("fan", y=-720 * t)


def death(t, p):
    """The jacks go on one side. The box drops on its corner, the doors fall open, the rack slides out and
    hangs there with a Hound still in it."""
    a = keys({0: 0, 0.06: 1, 0.16: -0.6, 0.27: 0.3, 0.40: 0, 2.2: 0})(t)
    f = keys({0: 0, 0.22: 0, 0.50: 0.35, 0.72: 1.0, 0.81: 0.93, 0.92: 1, 2.2: 1})(t)
    d = keys({0: 0, 0.60: 0, 0.80: 1.1, 0.95: 0.85, 1.10: 1, 2.2: 1})(t)
    l = keys({0: 0, 0.78: 0, 1.10: 1, 1.18: 0.94, 1.28: 1, 2.2: 1})(t)
    stand(p, 0.014 * abs(a) + 0.205 * f, -2.4 * a + 11 * f, 1.4 * a - 9 * f)
    for i in range(4):                       # the arms on the low side are shoved up out of level
        q = ARM[i]
        lo = 1 if q[0] > 0 else 0
        p.turn("arm%d" % i, z=9 * f + (16 * f if lo else -4 * f) * q[0])
        p.turn("leg%d" % i, z=(13 if lo else -5) * f * q[0], x=(7 if q[1] > 0 else -4) * f)
    p.turn("Head", x=4 - 14 * a + 34 * l, y=18 * a - 30 * f, z=10 * f)
    doors(p, 0.10 * abs(a) + 0.42 * d, 0.05 * d, 0.78 * d, 0.70 * d)
    p.move("rack_l", (0, 0, 0.340 * l))
    p.turn("dog_l", x=30 * l, z=-12 * l)
    p.turn("beacon", y=360 * keys({0: 0, 0.8: 0.8, 1.4: 1.0, 2.2: 1.0})(t))
    p.turn("fan", y=-720 * keys({0: 0, 0.6: 0.6, 1.8: 1.0, 2.2: 1.0})(t))


def clips(sk):
    return [Clip("Carrier_Idle", sk, 6.0, idle, loop=True, springs=SPR), Clip("Carrier_Run", sk, 0.5, run, loop=True, springs=SPR), Clip("Carrier_Cast", sk, 1.5, cast, springs=SPR),
            Clip("Carrier_HitReact", sk, 0.5, hit, springs=SPR), Clip("Carrier_Death", sk, 2.2, death, springs=SPR)]
