"""The Relay: a field mast on three jacked legs, red and white so the cranes would see it. The rotor on
top still turns to whichever machine it is talking to. Everything on the mast hums and nothing on it is
for people."""
import math

import numpy as np
from scipy.spatial.transform import Rotation as Ro

import machine as X
import paint as M
from anim import Clip, keys
from build import Part, Skeleton
from machine import V, block, bolts
from sdf import Ball, Box, Cone, Plate, Ring, Rod, Union, euler, fbm, frame, norm, smooth, tube

FEET = [V(0.44 * math.sin(a), 0.03, 0.44 * math.cos(a)) for a in (math.radians(40), math.radians(160), math.radians(280))]
HIPS = [V(0.135 * math.sin(a), 0.560, 0.135 * math.cos(a)) for a in (math.radians(40), math.radians(160), math.radians(280))]
S = [0.74, 1.24, 1.74, 2.16]                       # where the mast's sections meet
WID = [0.088, 0.070, 0.054]
ROT = V(0, 2.215, 0)
DISH = V(0, 2.300, 0.110)
TOPS = [V(0.055 * math.sin(a), 1.735, 0.055 * math.cos(a)) for a in (math.radians(100), math.radians(220), math.radians(340))]
ANCH = [FEET[i] * [0.98, 0, 0.98] + [0, 0.115, 0] for i in range(3)]


def skeleton():
    sk = Skeleton()
    sk.add("root", None, (0, 0, 0))
    sk.add("pelvis", "root", (0, 0.56, 0), tail=(0, 0.72, 0))
    for i in range(3):
        sk.add("leg%d" % i, "pelvis", HIPS[i], tail=FEET[i])
        sk.add("jack%d" % i, "leg%d" % i, FEET[i] + [0, 0.14, 0], tail=FEET[i])
    sk.add("spine_01", "pelvis", (0, S[0], 0), tail=(0, S[1], 0))
    sk.add("spine_02", "spine_01", (0, S[1], 0), tail=(0, S[2], 0))
    sk.add("spine_03", "spine_02", (0, S[2], 0), tail=(0, S[3], 0))
    sk.add("Head", "spine_03", ROT, tail=ROT + [0, 0.1, 0])
    sk.add("dish", "Head", DISH, tail=DISH + [0, 0, 0.2])
    sk.add("whip", "Head", ROT + [0.05, 0.10, -0.10], frame((0, 1, 0)), tail=ROT + [0.06, 0.56, -0.12])
    sk.add("tag", "spine_02", (0.075, 1.500, 0.030), frame((0.1, -1, 0)), tail=(0.095, 1.360, 0.035))
    return sk


# --- sculpt --------------------------------------------------------------------------------------

def leg(i):
    a, b = HIPS[i], FEET[i] + [0, 0.135, 0]
    d = b - a
    k = [X.beam(a, b, 0.050, 0.062, z=norm(FEET[i] * [1, 0, 1]), ch=0.010, w2=0.044)]
    # a flat brace back to the foot of the box
    k += [Rod(a + d * 0.62, V(0, 0.400, 0) + norm(FEET[i] * [1, 0, 1]) * 0.125, 0.012, 0.002)]
    return Union(k)


def jack(i):
    f = FEET[i]
    o = norm(f * [1, 0, 1])
    k = [Rod(f + [0, 0.150, 0], f + [0, 0.02, 0], 0.017, 0.002), Rod(f + [0, 0.145, 0], f + [0, 0.215, 0], 0.030, 0.004), Rod(f + [0, 0.212, 0], f + [0, 0.225, 0], 0.036, 0.003, sides=6)]
    k += [Rod(f + [0, 0.200, 0] + o * 0.02, f + [0, 0.200, 0] + o * 0.085, 0.007, 0.002), Rod(f + [0, 0.198, 0] + o * 0.082, f + [0, 0.240, 0] + o * 0.082, 0.009, 0.003)]
    k += [Rod(f + [0, -0.030, 0], f + [0, -0.012, 0], 0.085, 0.005), Rod(f + [0, -0.014, 0], f + [0, 0.012, 0], 0.040, 0.006), Ring(f + [0, 0.085, 0], o, 0.022, 0.005)]
    return Union(k, 0.003)


def box():
    """The set itself: a finned case, chamfered to shed rain, hung between the legs."""
    b = block(side=[(-0.150, 0.345), (-0.165, 0.600), (-0.115, 0.690), (0.105, 0.690), (0.160, 0.600), (0.145, 0.345)], front=[(0, 0.33), (0.120, 0.335), (0.155, 0.375), (0.165, 0.600), (0.120, 0.690), (0, 0.70)], w=0.6, k=0.008)
    b = b.cut(Box((0, 0.500, 0.170), (0.215, 0.150, 0.045), 0.006, euler(-4)))
    for x in (-1, 1):
        for i in range(8):
            b = b.cut(Box((x * 0.166, 0.480, -0.115 + i * 0.033), (0.050, 0.170, 0.015), 0.002))
    return b


def box_steel():
    k = [Rod((0, 0.685, 0), (0, 0.745, 0), 0.105, 0.006), Rod((0, 0.690, 0), (0, 0.705, 0), 0.128, 0.004)]
    k += bolts([(math.cos(a) * 0.116, 0.704, math.sin(a) * 0.116) for a in np.linspace(0, 2 * math.pi, 9, endpoint=False)], (0, 1, 0), 0.008, 0.008)
    for h, f in zip(HIPS, FEET):
        o = norm(f * [1, 0, 1])
        t = np.cross(o, [0, 1, 0])
        k += [Rod(h - t * 0.045, h + t * 0.045, 0.030, 0.004), Box(h - o * 0.02, (0.075, 0.07, 0.05), 0.004, frame((0, 1, 0), o), ch=0.012)]
    # switchgear in the recess
    k += [Rod((x, 0.535, 0.140), (x, 0.535, 0.168), 0.014, 0.003) for x in (0.030, 0.070)] + [Box((0.050, 0.475, 0.150), (0.080, 0.050, 0.014), 0.003, euler(-4))]
    k += [tube([(-0.060, 0.375, 0.150), (-0.060, 0.375, 0.200), (0.060, 0.375, 0.200), (0.060, 0.375, 0.150)], 0.009, n=14)]
    return Union(k)


def screen():
    return Union([Box((-0.050, 0.515, 0.151), (0.085, 0.060, 0.008), 0.003, euler(-4))] + [Box((-0.080 + i * 0.024, 0.455, 0.150), (0.010, 0.010, 0.010), 0.002) for i in range(4)])


def horns():
    """Two sirens under the case. They sound when it thinks somebody has come to repair it."""
    k = []
    for a in (0, 180):
        R = euler(0, a + 100)
        c = V(0, 0.800, 0)
        k += [Cone(c + R @ V(0, 0, 0.090), c + R @ V(0, 0.005, 0.190), 0.018, 0.060).cut(Cone(c + R @ V(0, 0, 0.130), c + R @ V(0, 0.005, 0.215), 0.016, 0.062)), Rod(c + R @ V(0, 0, 0.060), c + R @ V(0, 0, 0.100), 0.026, 0.004)]
    return Union(k)


def lattice(i):
    """A section of mast: four tubes and their lacing, a flange at each end."""
    y0, y1, w0 = S[i], S[i + 1], WID[i]
    w1 = WID[i + 1] if i < 2 else 0.042
    n = 4 if i < 2 else 3
    k = []
    P = lambda q, u: V(q[0] * (w0 + (w1 - w0) * u), y0 + (y1 - y0) * u, q[1] * (w0 + (w1 - w0) * u))      # noqa: E731
    Q = [(1, 1), (1, -1), (-1, -1), (-1, 1)]
    for q in Q:
        k.append(Rod(P(q, 0), P(q, 1), 0.0095, 0.001))
    for j in range(n):
        for a in range(4):
            q, r = Q[a], Q[(a + 1) % 4]
            u0, u1 = j / n, (j + 1) / n
            k.append(Rod(P(q, u0) if (j + a) % 2 else P(r, u0), P(r, u1) if (j + a) % 2 else P(q, u1), 0.0055, 0.0005))
            if j:
                k.append(Rod(P(q, u0), P(r, u0), 0.0055, 0.0005))
    k += [Box((0, y0 + 0.008, 0), (w0 * 2 + 0.036, 0.016, w0 * 2 + 0.036), 0.003, ch=0.010).cut(Box((0, y0, 0), (w0 * 1.5, 0.1, w0 * 1.5), 0.003))]
    k += [Box((0, y1 - 0.008, 0), (w1 * 2 + 0.036, 0.016, w1 * 2 + 0.036), 0.003, ch=0.010).cut(Box((0, y1, 0), (w1 * 1.5, 0.1, w1 * 1.5), 0.003))]
    return Union(k)


def feeders():
    """Coax up the inside of the mast, clipped every so often, badly."""
    k = []
    for x, z, p in ((0.012, 0.014, 0.0), (-0.016, 0.004, 1.3), (0.004, -0.018, 2.6)):
        k.append(tube([(x + 0.010 * math.sin(y * 9 + p), y, z + 0.010 * math.cos(y * 7 + p)) for y in np.linspace(0.70, 2.20, 13)], 0.0085, n=40))
    return Union(k)


def drums():
    """Microwave drums bolted to the side of the mast."""
    k = []
    for y, a, r in ((1.565, 60, 0.090), (1.400, 200, 0.072)):
        R = euler(0, a)
        c = V(0, y, 0)
        k += [Rod(c + R @ V(0, 0, 0.115), c + R @ V(0, 0, 0.175), r, 0.008), Rod(c + R @ V(0, 0, 0.172), c + R @ V(0, 0, 0.180), r * 0.90, 0.004)]
    return Union(k)


def drum_steel():
    k = []
    for y, a, r in ((1.565, 60, 0.090), (1.400, 200, 0.072)):
        R = euler(0, a)
        c = V(0, y, 0)
        k += [Rod(c + R @ V(0, 0, 0.055), c + R @ V(0, 0, 0.120), 0.017, 0.002), Box(c + R @ V(0, 0, 0.066), (0.110, 0.030, 0.018), 0.003, R)]
    return Union(k)


def rotor():
    c = ROT
    k = [Rod(c + [0, -0.055, 0], c + [0, 0.015, 0], 0.048, 0.005), Rod(c + [0, 0.012, 0], c + [0, 0.040, 0], 0.066, 0.005), Box(c + [0, 0.070, -0.010], (0.075, 0.070, 0.190), 0.006, ch=0.012)]
    for x in (-1, 1):
        k += [Plate([(-0.030, -0.06), (0.040, -0.05), (0.028, 0.040), (-0.018, 0.040)], 0.010, DISH + [x * 0.044, 0, -0.02], euler(0, 90), e=0.002)]
    k += [Rod(DISH + [-0.055, 0, 0], DISH + [0.055, 0, 0], 0.012, 0.002, sides=6)]
    # the yagi on the back
    a, b = c + V(0, 0.080, -0.09), c + V(0, 0.120, -0.420)
    k += [Rod(a, b, 0.008, 0.001)]
    for i in range(7):
        q = a + (b - a) * (0.12 + i * 0.14)
        L = 0.105 - i * 0.009
        k.append(Rod(q - [L, 0, 0], q + [L, 0, 0], 0.0042, 0.0005))
    k += [Rod(c + [0, 0.10, -0.03], c + [0, 0.165, -0.03], 0.014, 0.002), Rod(c + [0, 0.158, -0.03], c + [0, 0.172, -0.03], 0.034, 0.003)]
    return Union(k)


def beacon():
    return Rod(ROT + [0, 0.170, -0.03], ROT + [0, 0.222, -0.03], 0.027, 0.012)


def whip():
    a = ROT + V(0.05, 0.095, -0.10)
    return Union([tube([a, a + [0.0, 0.22, 0], ROT + [0.06, 0.56, -0.12]], [0.0055, 0.0045, 0.0035], n=8), Rod(a, a + [0, 0.045, 0], 0.012, 0.002)])


def bowl():
    """The dish: a shallow spun bowl, one edge folded by whatever fell on it."""
    c = DISH + [0, 0.0, 0.200]
    R = 0.330
    b = Ball(c + [0, 0, R - 0.140], R).cut(Ball(c + [0, 0, R - 0.140], R - 0.011)).cut(Box(c + [0, 0, 0.50], (1, 1, 1.0), 0.0))
    b = b.cut(Box(c + V(0.30, 0.265, 0), (0.2, 0.17, 0.6), 0.01, euler(0, 0, 35)))
    return b.disp(lambda P: 0.003 * np.cos(np.arctan2(P[:, 1] - np.float32(c[1]), P[:, 0] - np.float32(c[0])) * 12), 0.003)


def bowl_steel():
    c = DISH + [0, 0, 0.200]
    k = [Rod(DISH + [0, 0, -0.01], c + [0, 0, -0.130], 0.026, 0.004), Rod(c + [0, 0, -0.145], c + [0, 0, -0.125], 0.060, 0.004)]
    f = c + V(0, 0, 0.150)
    for a in (90, 210, 330):
        o = V(math.cos(math.radians(a)), math.sin(math.radians(a)), 0)
        k.append(Rod(c + o * 0.205 + [0, 0, -0.045], f, 0.0045, 0.0005))
    k += [Rod(f + [0, 0, -0.03], f + [0, 0, 0.020], 0.022, 0.004)]
    return Union(k)


def wires(i):
    a, b = ANCH[i], TOPS[i]
    k = [Rod(a, b, 0.0042, 0.0005)]
    d = norm(b - a)
    k += [Rod(a + d * 0.06, a + d * 0.13, 0.010, 0.002), Ball(a + d * 0.55, 0.014)]
    return Union(k)


def wire_w(i):
    a, b = ANCH[i], TOPS[i]

    def f(P):
        u = np.clip((P - a) @ (b - a) / (b - a).dot(b - a), 0, 1)
        return np.stack([1 - u, u], 1)
    return f


def mast_w(P):
    """Bends the feeders with whichever section they are in."""
    y = P[:, 1]
    j1, j2, j3 = smooth(S[0] - 0.03, S[0] + 0.03, y), smooth(S[1] - 0.05, S[1] + 0.05, y), smooth(S[2] - 0.05, S[2] + 0.05, y)
    return np.stack([1 - j1, j1 * (1 - j2), j2 * (1 - j3), j3], 1) + 1e-6


def tag():
    return Union([Plate([(-0.028, -0.115), (0.028, -0.115), (0.030, 0.0), (-0.030, 0.0)], 0.004, (0.090, 1.480, 0.034), euler(0, 70), e=0.001), tube([(0.075, 1.505, 0.030), (0.090, 1.480, 0.034)], 0.003, n=3)])


def pool():
    """Spare feeder dropped in a heap at the foot of it."""
    rng = np.random.default_rng(4)
    pts = [(0.10, 0.350, -0.10), (0.16, 0.20, -0.16), (0.12, 0.03, -0.22)]
    for i in range(26):
        a = i * 0.62
        r = 0.095 + 0.030 * math.sin(i * 1.7) + 0.008 * rng.random()
        pts.append((0.02 + r * math.cos(a), 0.014 + 0.0016 * i, -0.215 + r * math.sin(a)))
    return tube(pts, 0.0105, n=110)


def bands(c):
    """Red and white by the section, both of them long past it."""
    P = c.P
    i = np.floor((P[:, 1] - S[0]) / 0.25)
    red = (i % 2 == 0)
    c.col = np.where(red[:, None], M.rgb("7e2a1c"), M.rgb("a59d8c")) * (0.82 + 0.36 * fbm(P, 9, 3))[:, None]
    c.col = c.col.astype(np.float32)


def parts():
    grey = X.paint("575c55", 1.0)
    mast = M.painted("a59d8c", 0.8, primer="4c3320", steel="77736b", rough=0.55, dust=0.35, stripes=bands, streaks=0.5)
    out = [Part("leg%d" % i, leg(i), X.dark, "leg%d" % i, 0.0045, 320, uv=0.8) for i in range(3)]
    out += [Part("jack%d" % i, jack(i), X.steel, "jack%d" % i, 0.0035, 620, uv=0.7) for i in range(3)]
    out += [Part("mast%d" % i, lattice(i), mast, "spine_0%d" % (i + 1), 0.0032, (3300, 3200, 2400)[i], uv=0.75, hide=False) for i in range(3)]
    out += [Part("wire%d" % i, wires(i), X.steel, ["jack%d" % i, "spine_03"], 0.003, 150, uv=0.5, weights=wire_w(i), hide=False) for i in range(3)]
    out += [
        Part("box", box(), X.paint("575c55", 1.0, X.stencil("9", (-0.110, 0.420, 0.165), (1, 0, 0), (0, 1, 0), 0.055)), "pelvis", 0.0045, 1700, uv=1.1),
        Part("box_steel", box_steel(), X.steel, "pelvis", 0.004, 1300, uv=0.8),
        Part("screen", screen(), M.glowing("ffb060", 2, 0.7), "pelvis", 0.0025, 160, uv=0.7, hide=False),
        Part("horns", horns(), grey, "spine_01", 0.0035, 900, uv=0.9),
        Part("feeders", feeders(), X.rub, ["pelvis", "spine_01", "spine_02", "spine_03"], 0.0035, 900, uv=0.5, weights=mast_w, hide=False),
        Part("drums", drums(), X.paint("a59d8c", 0.8), "spine_02", 0.004, 700, uv=0.9),
        Part("drum_steel", drum_steel(), X.steel, "spine_02", 0.0035, 240, uv=0.7),
        Part("rotor", rotor(), X.steel, "Head", 0.003, 1700, uv=0.8),
        Part("beacon", beacon(), M.glowing("d8641c", 2, 0.8), "Head", 0.003, 140, uv=0.7, hide=False),
        Part("whip", whip(), X.dark, "whip", 0.003, 160, uv=0.5),
        Part("bowl", bowl(), X.paint("a59d8c", 1.0), "dish", 0.0035, 1800, uv=1.0),
        Part("bowl_steel", bowl_steel(), X.steel, "dish", 0.003, 520, uv=0.8),
        Part("tag", tag(), X.paint("8a5f1c", 0.8), "tag", 0.0022, 120, uv=0.9, hide=False),
        Part("pool", pool(), X.rub, ["root", "pelvis"], 0.004, 1500, uv=0.6, weights=lambda P: np.stack([1 - smooth(0.05, 0.32, P[:, 1]), smooth(0.05, 0.32, P[:, 1])], 1)),
    ]
    return out


# --- movement ------------------------------------------------------------------------------------

SPR = {"whip": (120, 1.6, 1.0), "tag": (60, 1.0, 1.0)}


def tip_over(p, bone, pivot, toward, deg):
    """Turns a joint about a point on the floor."""
    R = Ro.from_rotvec(np.cross([0, 1, 0], norm(toward)) * math.radians(deg)).as_matrix()
    i = p.i(bone)
    p.D[i] = R @ p.D[i]
    p.off[i] += pivot + R @ (p.rp[i] - pivot) - p.rp[i]
    p.fk()
    return R


def sway(p, x, z):
    for b, k in (("spine_01", 0.3), ("spine_02", 0.6), ("spine_03", 1.0)):
        p.turn(b, x=x * k, z=z * k)


def idle(t, p):
    """The rotor hunts: round to one machine, a nod, round to the next."""
    L = 6.0
    w = 2 * math.pi * t / L
    y = keys({0: 0, 0.8: 0, 1.25: 62, 1.35: 59, 2.5: 59, 3.05: -74, 3.15: -71, 4.4: -71, 4.8: 0, 4.9: -2, 6.0: 0}, L)(t)
    n = keys({0: 0, 1.45: 0, 1.65: 1, 2.2: 1, 2.4: 0, 3.3: 0, 3.5: -1, 4.1: -1, 4.3: 0}, L)(t)
    kick = keys({0: 0, 1.25: 0, 1.32: 1, 1.45: -0.4, 1.6: 0, 3.05: 0, 3.12: -1, 3.25: 0.4, 3.4: 0, 4.8: 0, 4.87: 0.7, 5.0: -0.2, 5.15: 0}, L)(t)
    sway(p, 0.5 * math.sin(w), 0.6 * math.sin(2 * w + 1) + 0.9 * kick)
    p.turn("Head", y=y)
    p.turn("dish", x=-8 + 11 * n)


def run(t, p):
    sway(p, 1.0 * math.sin(2 * math.pi * t / 0.8), 0)
    p.turn("dish", x=-8)


def cast(t, p):
    """Calls every machine on the net: the rotor winds right round and the mast shivers with it."""
    k = keys({0: 0, 0.25: 1, 0.75: 1, 1.0: 0})(t)
    sway(p, 0.7 * k * math.sin(t * 60), 0.7 * k * math.sin(t * 53))
    p.turn("Head", y=360 * keys({0: 0, 0.12: -0.05, 0.85: 1.02, 1.0: 1})(t))
    p.turn("dish", x=-8 - 22 * k)


def hit(t, p):
    k = keys({0: 0, 0.06: 1, 0.17: -0.7, 0.28: 0.45, 0.39: -0.25, 0.5: 0.1, 0.6: 0})(t)
    p.turn("pelvis", x=-1.6 * k)
    for i in range(3):
        p.turn("leg%d" % i, x=1.6 * k)
    sway(p, -4.5 * k, 2.5 * k)
    p.turn("Head", y=26 * k)
    p.turn("dish", x=-8 + 18 * k)


def death(t, p):
    """The front jack folds. It goes slowly, then all at once, over that foot; the mast breaks at the
    second flange when it hits and the dish digs in."""
    a = keys({0: 0, 0.08: 1, 0.22: 0.3, 0.40: 0.5, 0.6: 0.5, 2.2: 0.5})(t)
    f = keys({0: 0, 0.10: 0, 0.45: 0.14, 0.75: 0.50, 0.98: 1.0, 1.07: 0.965, 1.17: 1.0, 2.2: 1.0})(t)
    br = keys({0: 0, 0.96: 0, 1.08: 1.1, 1.22: 1, 2.2: 1})(t)
    d = norm(FEET[0] * [1, 0, 1])
    tip_over(p, "pelvis", FEET[0] * [1, 0, 1] * 0.92, d, 101 * f - 3 * a * (1 - f))
    whipk = keys({0: 0, 0.08: -1, 0.25: 0.4, 0.45: 0, 0.8: -1.3, 0.98: -1.6, 1.10: 0.6, 1.25: 0, 2.2: 0})(t)
    q = np.cross([0, 1, 0], d)
    for b, k in (("spine_01", 0.4), ("spine_02", 1.0), ("spine_03", 1.0)):
        i = p.i(b)
        p.D[i] = p.D[i] @ Ro.from_rotvec(q * math.radians(4.5 * k * whipk - {"spine_01": 0, "spine_02": 13, "spine_03": -9}[b] * br)).as_matrix()
    p.fk()
    p.turn("Head", y=-40 * a + 150 * f)
    p.turn("dish", x=-8 + 34 * br)
    i = p.i("leg0")
    p.D[i] = p.D[i] @ Ro.from_rotvec(q * math.radians(-34 * min(f * 1.4, 1))).as_matrix()
    p.fk()


def clips(sk):
    return [Clip("Relay_Idle", sk, 6.0, idle, loop=True, springs=SPR), Clip("Relay_Run", sk, 0.8, run, loop=True, springs=SPR), Clip("Relay_Cast", sk, 1.0, cast, springs=SPR),
            Clip("Relay_HitReact", sk, 0.6, hit, springs=SPR), Clip("Relay_Death", sk, 2.2, death, springs=SPR)]
