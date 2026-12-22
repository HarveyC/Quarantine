"""The Brood Mother: the first colonist the nest kept for itself. A woman's body rides at the front of
something the size of a truck cab: six limbs grown from hands, and behind them an abdomen swollen like
a termite queen's, its old plates left as islands on skin stretched so thin that the eggs show. Two of
her arms have grown into scythes. The two she was born with still hold the first egg to her chest."""
import math

import numpy as np

import paint as M
from anim import Clip, keys, rot_between
from build import Part
from crawler import SPINE, Crawler, Gait
from infected import cloth_detail, clumps, garment, membrane, near, sac_balls, shelf, skin_detail
from sdf import Ball, Cone, F, Plate, Union, cells, curve, euler, fbm, frame, noise, norm, ridge, smooth, tube

B = Crawler([(0, 0.98, -0.42), (0, 1.02, -0.10), (0, 1.20, 0.22), (0, 1.60, 0.38), (0, 1.96, 0.46), (0, 2.12, 0.56)],
            [((0.250, 1.76, 0.36), (0.720, 1.66, 0.40), (0.640, 0.98, 0.92)), ((0.260, 0.98, 0.12), (0.700, 1.24, 0.42), (0.860, 0.085, 0.66)),
             ((0.290, 0.98, -0.16), (0.820, 1.28, -0.16), (1.060, 0.085, -0.12)), ((0.260, 0.98, -0.44), (0.760, 1.26, -0.74), (0.900, 0.085, -0.98))],
            girth=[1.95, 3.0, 3.1, 3.3], on=["spine_03", "spine_01", "spine_01", "pelvis"],
            lean={(0, "r"): (0.05, 0.03, -0.06), (1, "l"): (0.0, 0, 0.10), (2, "r"): (0.02, 0, -0.10), (3, "l"): (0, 0, 0.09)})
HANDS = (0, 2.05, 2.15, 2.25)
AB = [np.array(p) for p in ((0, 1.06, -0.62), (0, 1.32, -0.98), (0, 1.24, -1.42), (0, 0.80, -1.66))]
ABD = ["abdomen0", "abdomen1", "abdomen2"]
HR, HS = euler(14), 1.42
C = B["Head"]


def at(*p):
    return C + HR @ (np.array(p, float) * HS)


def tip(s):
    """The point of a scythe at rest: just clear of the ground in front of her."""
    w = B.leg[0, s][2]
    return np.array([w[0] * 0.86, 0.02, w[2] + 0.26])


HAIR = [(a, r) for a, r in ((100, 1.0), (128, 1.15), (152, 1.05), (180, 1.2), (208, 1.05), (232, 1.15), (260, 0.95))]


def lock(i):
    """A rope of hair: root, middle, end."""
    a, L = HAIR[i]
    a = math.radians(a)
    o = np.array([math.sin(a), 0, math.cos(a)])
    r = at(*(o * 0.074 + [0, 0.085, -0.012]))
    m = r + o * 0.10 + [0, -0.30 * L, -0.02]
    return r, m, m + o * 0.03 + [0, -0.40 * L, 0.02]


def skeleton():
    sk = B.skeleton()
    for i, n in enumerate(ABD):
        sk.add(n, "pelvis" if i == 0 else ABD[i - 1], AB[i], frame(AB[i + 1] - AB[i]), tail=AB[i + 1])
    for s, x in (("l", 1), ("r", -1)):
        sk.add("mandible_" + s, "Head", at(x * 0.062, -0.012, 0.030), tail=at(x * 0.030, -0.095, 0.145))
        i = sk.names.index("Foot0_" + s)
        w = B.leg[0, s][2]
        sk.add("blade_" + s, "Foot0_" + s, w, frame(tip(s) - w), tail=tip(s))
    sk.add("cradle", "spine_03", (0, 1.62, 0.56), tail=(0, 1.46, 0.76))
    for i in range(len(HAIR)):
        r, m, t = lock(i)
        sk.add("hair%da" % i, "Head", r, frame(m - r), tail=m)
        sk.add("hair%db" % i, "hair%da" % i, m, frame(t - m), tail=t)
    return sk


# --- the body ------------------------------------------------------------------------------------

def thorax():
    k = [Ball((0, 1.02, -0.12), (0.335, 0.285, 0.440)), (Ball((0, 1.10, 0.14), (0.290, 0.260, 0.260)), 0.12), (Cone((0, 1.04, -0.42), (0, 1.12, -0.68), 0.215, 0.150), 0.12)]
    k += [(Cone((0, 1.14, 0.18), (0, 1.50, 0.33), 0.200, 0.150, (1.05, 0.85)), 0.12)]                     # the waist of a woman's body
    k += [(Ball((0, 1.62, 0.375), (0.225, 0.225, 0.165), euler(8)), 0.09), (Ball((0, 1.78, 0.36), (0.270, 0.110, 0.140)), 0.07)]
    k += [(Cone((0, 1.86, 0.40), at(0, 0.0, -0.015), 0.092, 0.070), 0.07)]
    for i, s in B.pairs():
        x = 1 if s == "l" else -1
        a, b = B.leg[i, s][0], B.leg[i, s][1]
        r = (0.125, 0.165, 0.180, 0.175)[i]
        k += [(Ball(a + (b - a) * 0.08, (r, r * 0.95, r)), 0.07)]
        if i == 0:
            k += [(Cone(a, (x * 0.05, 1.93, 0.42), 0.075, 0.045), 0.06), (Cone(a + [0, -0.05, 0.02], (x * 0.10, 1.50, 0.30), 0.085, 0.050), 0.07), (Ball((x * 0.115, 1.665, 0.490), (0.108, 0.095, 0.062), euler(18, x * 12)), 0.05)]
            k += [(Cone((x * 0.028, 1.80, 0.52), (x * 0.060, 2.03, 0.50), 0.020, 0.022), 0.025), (Cone((x * 0.02, 1.80, 0.525), (x * 0.20, 1.835, 0.44), 0.017, 0.020), 0.022)]
            k += [(Cone((x * 0.12, 1.47, 0.42), (x * 0.16, 1.20, 0.30), 0.045, 0.060), 0.06)]
    B.spine_line = [np.array(p) for p in ((0, 1.20, -0.74), (0, 1.29, -0.42), (0, 1.33, -0.08), (0, 1.38, 0.10), (0, 1.62, 0.205), (0, 1.86, 0.24), (0, 2.06, 0.40))]
    for i, p in enumerate(curve(B.spine_line, 17)):
        k += [(Ball(p, (0.034, 0.036, 0.046), euler(-40 + 5 * i)), 0.03)]

    def rib(P):
        q = P - F([0, 1.62, 0.375])
        r = 0.5 + 0.5 * np.cos((q[:, 1] + np.abs(q[:, 0]) * 0.55 - q[:, 2] * 0.35) * 2 * math.pi / 0.062)
        m = smooth(0.25, 0.6, np.abs(q[:, 0]) / 0.225) * smooth(-0.30, -0.18, q[:, 1]) * smooth(0.10, 0.02, q[:, 1])
        return (r ** 1.5 - 0.5) * 0.018 * m + (fbm(P, 7, 3) - 0.5) * 0.026
    return Union(k, 0.08).disp(rib, 0.03)


def abdomen_shape():
    k = [Ball((0, 1.36, -1.08), (0.600, 0.570, 0.560)), (Ball((0, 1.20, -1.30), (0.520, 0.500, 0.460)), 0.14), (Ball((0, 1.16, -0.80), (0.400, 0.380, 0.330)), 0.12), (Ball((0.10, 1.05, -1.10), (0.480, 0.380, 0.440)), 0.12)]
    k += [(Cone((0, 1.0, -1.50), (0, 0.66, -1.72), 0.270, 0.130), 0.10), (Cone((0, 0.72, -1.70), (0, 0.46, -1.70), 0.120, 0.070), 0.05)]
    return Union(k, 0.12)


SACK = abdomen_shape()
AXIS = curve([(0, 1.10, -0.66), (0, 1.30, -1.0), (0, 1.16, -1.38), (0, 0.80, -1.64), (0, 0.46, -1.70)], 60)
AXP = np.array(AXIS, F)
SEG = 6.0


def along(P):
    """0..1 from the waist to the tail, measured on the abdomen's own axis."""
    d = np.linalg.norm(P[:, None, :] - AXP[None, ::3, :], axis=2)
    i = d.argmin(1)
    a = AXP[::3][i]
    n = AXP[::3][np.minimum(i + 1, len(AXP[::3]) - 1)] - AXP[::3][np.maximum(i - 1, 0)]
    n /= np.linalg.norm(n, axis=1, keepdims=True)
    return (i + np.clip(((P - a) * n).sum(1) / 0.10, -0.6, 0.6)) / (len(AXP[::3]) - 1)


def eggs(P):
    """1 at the middle of an egg pressed against the skin, 0 between them."""
    return cells(P * F([1, 1.0, 1]), 5.6)[0]


def swell(P):
    f = along(P) * SEG
    band = np.abs((f % 1.0) - 0.5) * 2                       # 1 at a crease
    return -smooth(0.72, 1.0, band) * 0.045 + smooth(0.62, 0.15, eggs(P)) * 0.040 - 0.012 + (fbm(P, 5, 3) - 0.5) * 0.03


ABDOMEN = SACK.disp(swell, 0.055)


def belly_paint(c):
    P = c.P
    e = eggs(P)
    low = smooth(0.62, 0.95, P[:, 1])
    side = np.clip(0.35 + 0.65 * smooth(0.10, 0.45, np.abs(P[:, 0])) + 0.5 * smooth(-1.35, -1.55, P[:, 2]), 0, 1)
    n = fbm(P, 9, 4)
    f = along(P) * SEG
    crease = smooth(0.70, 0.95, np.abs((f % 1.0) - 0.5) * 2)
    thin = np.clip(smooth(0.60, 0.36, e + (n - 0.5) * 0.7) * side - crease * 0.8, 0, 1)
    vein = np.maximum(smooth(0.90, 0.975, ridge(P, 7, 3, off=8)), smooth(0.92, 0.985, ridge(P, 17, 2, off=3)) * 0.7)
    a = M.rgb("a08a72") * (0.72 + 0.56 * n)[:, None]
    c.col = M.mix(a, M.rgb("6b3a38"), np.clip(crease * 0.75 + (1 - c.ao) * 0.6, 0, 1)).astype(F)
    c.col = M.mix(c.col, M.rgb("39826f") * (0.8 + 0.5 * n)[:, None], thin * 0.75)
    embryo = smooth(0.27, 0.17, e + (fbm(P, 22, 2, off=4) - 0.5) * 0.28) * thin       # something curled up in each
    c.col = M.mix(c.col, M.rgb("14201c"), embryo * 0.85)
    c.col = M.mix(c.col, M.rgb("4a1f22"), vein * 0.75)
    c.glow[:, 1] = np.clip(thin * (1 - embryo * 0.92) * (1 - vein * 0.85) * (0.10 + 0.34 * smooth(0.5, 0.22, e)) * (0.6 + 0.4 * low), 0, 1)
    c.rough = (0.30 + 0.25 * n * (1 - thin)).astype(F)
    M.finish(c, 0.12, top=0.95)


def scutes():
    """The plates she had before she swelled: they never grew, so they sit apart like islands."""
    rows = [(0.95, (0.0,)), (0.62, (0.0, 1.45, -1.45)), (0.50, (0.0, 1.20, -1.20)), (0.52, (0.0, 1.25, -1.25)), (0.80, (0.0,)), (1.1, (0.0,))]

    def keep(P):
        f = along(P) * SEG
        i = np.clip(f.astype(int), 0, 5)
        j = np.clip((along(P) * 60).astype(int), 1, 59)
        fwd = AXP[j + 1] - AXP[j - 1]
        up = np.stack([np.zeros(len(P), F), fwd[:, 2] * -1, fwd[:, 1]], 1)
        up /= np.linalg.norm(up, axis=1, keepdims=True) + 1e-6
        q = P - AXP[j]
        r = np.linalg.norm(q, axis=1)
        a = np.arctan2(q[:, 0], (q * up).sum(1))
        n = (fbm(P, 9, 3, off=12) - 0.5) * 0.34
        best = np.full(len(P), 9.0, F)
        for k, (w, at_) in enumerate(rows):
            for c in at_:
                m = 1.0 if c == 0 else 0.55
                da = np.abs(a - c) / (w * m)
                dz = np.abs(f % 1.0 - 0.52) / (0.36 if c == 0 else 0.28)
                best = np.where(i == k, np.minimum(best, (da ** 3 + dz ** 3) ** (1 / 3)), best)
        return (best - 1.0 + n) * r * 0.45
    plate = garment(SACK.disp(lambda P: 0.030 + (1 - np.minimum(1, np.abs((along(P) * SEG) % 1.0 - 0.52) / 0.36)) * 0.022, 0.055), keep, 0.050)[0]
    return plate.disp(lambda P: ridge(P, 11, 2, off=4) ** 3 * 0.012 - smooth(0.62, 0.85, fbm(P, 12, 3, off=8)) * 0.016, 0.016)


def carapace():
    """Horn over the thorax and the hips of the big legs, split along the back."""
    k = []
    for z, w in ((0.06, 0.20), (-0.16, 0.235), (-0.38, 0.215)):
        for x in (1, -1):
            o = norm((x * 0.50, 1, 0))
            k.append(Plate([(-w * 0.55, -w * 0.62), (w * 0.62, -w * 0.55), (w * 0.72, w * 0.25), (w * 0.10, w * 0.80), (-w * 0.50, w * 0.45)] if x > 0 else [(-w * 0.62, -w * 0.55), (w * 0.55, -w * 0.62), (w * 0.50, w * 0.45), (-w * 0.10, w * 0.80), (-w * 0.72, w * 0.25)], 0.045, np.array([x * 0.165, 1.270, z]), frame(norm((x * 0.1, 0.22, -1)), o), e=0.008, rc=0.02, bend_x=0.26))
    for i, s in B.pairs():
        x = 1 if s == "l" else -1
        a, b, c = B.leg[i, s]
        d, o = norm(b - a), None
        L = np.linalg.norm(b - a)
        o = norm(np.array([0, 1, 0]) - d * d[1])
        g = B.g[i] / 2.6
        for t, r in ((0.14, 0.155), (0.52, 0.125)) if i else ((0.10, 0.150), (0.45, 0.115), (0.80, 0.095)):
            r *= g if i else 1.0
            k.append(Plate([(-r * 0.62, -r * 0.8), (r * 0.62, -r * 0.8), (r * 0.85, r * 0.1), (r * 0.3, r * 1.0), (0, r * 1.25), (-r * 0.3, r * 1.0), (-r * 0.85, r * 0.1)], 0.036, a + d * L * t + o * (0.088 if i else 0.075) * (1.25 - 0.45 * t), frame(norm(d + o * 0.12), o), e=0.007, rc=0.015, bend_x=r * 0.95))
        if i:      # a spur at the knee
            up = norm(norm(b - a) - norm(c - b) + [0, 0.2, 0])
            k.append(tube([b + up * 0.01, b + up * 0.10, b + up * 0.17 + d * 0.04], [0.060 * g, 0.036 * g, 0.003], n=8))
    return Union(k).disp(lambda P: ridge(P, 18, 2, s=(1, 1, 0.4), off=4) ** 3 * 0.008 - smooth(0.66, 0.85, fbm(P, 16, 3, off=8)) * 0.013, 0.012)


def horn(c):
    n = fbm(c.P, 13, 4)
    c.col = (M.rgb("3a2a22") * (0.55 + 0.9 * n)[:, None]).astype(F)
    c.col = M.mix(c.col, M.rgb("9a7f5c"), smooth(0.25, 0.8, c.edge * (0.45 + n)) * 0.8)
    c.col = M.mix(c.col, M.rgb("140d0a"), smooth(0.93, 0.985, ridge(c.P, 16, 2, s=(1, 1, 0.4), off=7)) * 0.7)
    c.rough = (0.34 + 0.3 * n).astype(F)
    M.finish(c, 0.25, top=1.6)


# --- the head ------------------------------------------------------------------------------------

def head():
    """The face is still hers down to the cheekbones."""
    s = HS
    k = [Ball(at(0, 0.055, 0.000), np.array((0.075, 0.090, 0.098)) * s, HR), (Ball(at(0, 0.018, 0.058), np.array((0.054, 0.056, 0.050)) * s, HR), 0.05), (Cone(at(0, 0.052, 0.094), at(0, 0.012, 0.122), 0.0085 * s, 0.0125 * s), 0.018)]
    for x in (1, -1):
        k += [(Cone(at(x * 0.056, 0.018, 0.050), at(x * 0.032, 0.006, 0.096), 0.017 * s, 0.013 * s), 0.02), (Cone(at(x * 0.050, 0.060, 0.076), at(x * 0.010, 0.056, 0.100), 0.0095 * s, 0.0085 * s), 0.018)]
        k += [(Cone(at(x * 0.048, -0.012, 0.008), (x * 0.055, 1.95, 0.44), 0.020 * s, 0.024 * s), 0.03), (Ball(at(x * 0.0085, 0.010, 0.113), 0.0068 * s), 0.008)]
    h = Union(k, 0.045)
    for x in (1, -1):
        h = h.cut(Ball(at(x * 0.0305, 0.036, 0.104), np.array((0.0195, 0.0125, 0.022)) * s, HR @ euler(0, 0, x * -10)), 0.010).cut(Ball(at(x * 0.006, 0.002, 0.122), np.array((0.004, 0.006, 0.010)) * s), 0.004)
    return h.cut(Ball(at(0, -0.045, 0.085), np.array((0.042, 0.036, 0.075)) * s, HR), 0.015)


def lids():
    """Heavy lids: she looks down at what she carries."""
    k = []
    for x in (1, -1):
        c = np.array([x * 0.0305, 0.036, 0.090])
        k.append(Ball(at(*c), 0.0195 * HS).cut(Ball(at(*(c + [0, -0.016, 0.018])), np.array((0.026, 0.0135, 0.026)) * HS, HR), 0.002))
    return Union(k)


def throat():
    k = [Ball(at(0, -0.030, 0.045), np.array((0.040, 0.034, 0.040)) * HS, HR)]
    for i in range(7):
        a = math.radians(-150 + i * 50)
        k.append((tube([at(0.034 * math.sin(a), -0.036 + 0.026 * math.cos(a), 0.060), at(0.022 * math.sin(a), -0.040 + 0.018 * math.cos(a), 0.100), at(0.030 * math.sin(a), -0.050 + 0.020 * math.cos(a), 0.128 + 0.012 * (i % 2))], [0.0085, 0.0065, 0.0015], n=7), 0.004))
    return Union(k)


def mandible(s):
    """Half of a jaw, hinged at the ear and grown into a hook."""
    x = 1 if s == "l" else -1
    k = [tube([at(x * 0.064, -0.006, 0.026), at(x * 0.080, -0.055, 0.052), at(x * 0.074, -0.088, 0.105), at(x * 0.042, -0.092, 0.160), at(x * 0.008, -0.078, 0.182)], [0.024, 0.026, 0.022, 0.014, 0.002], n=16, k=0.005)]
    for i in range(6):
        t = i / 5
        p = np.array([x * (0.074 - 0.036 * t ** 1.5), -0.082 + 0.010 * t, 0.088 + 0.066 * t])
        k.append(Cone(at(*p), at(*(p + [-x * (0.024 + 0.006 * (i % 2)), 0.022, 0.008])), 0.0095, 0.0015))
    return Union(k, 0.004).disp(lambda P: ridge(P, 60, 1, off=2) ** 4 * 0.003, 0.003)


def crown():
    """Bracket fungus fanned out behind the skull, and the bone spines it grew along."""
    k = []
    for i in range(9):
        a = -84 + 21 * i
        r = math.radians(a)
        o = np.array([math.sin(r), math.cos(r), -0.28])
        L = 0.200 + 0.085 * math.cos(r * 1.1) + 0.028 * (i % 2)
        p = at(o[0] * 0.060, 0.060 + o[1] * 0.060, -0.030)
        d = HR @ norm(o)
        q = p + d * L + [0, 0, -0.03]
        k.append(tube([p, p + d * L * 0.55 + [0, 0, 0.030], q, q + d * L * 0.30 + [0, 0, 0.035]], [0.030, 0.023, 0.014, 0.0015], n=12))
    return Union(k, 0.01).disp(lambda P: ridge(P, 45, 1, off=6) ** 4 * 0.003, 0.003)


def frill():
    k = []
    for i in range(8):
        a = math.radians(-73.5 + 21 * i)
        o = np.array([math.sin(a), math.cos(a), -0.25])
        d = HR @ norm(o)
        c = at(o[0] * 0.070, 0.060 + o[1] * 0.070, -0.040)
        k.append(shelf(c, HR @ np.array([0, 0.15, 1.0]), d, 0.108 + 0.022 * math.cos(a), 0.012))
    return Union(k, 0.012)


def hair(i):
    r, m, t = lock(i)
    g = np.random.default_rng(40 + i)
    side = norm(np.cross(m - r, (0, 1, 0.3)))
    k = [(tube([r, (r + m) / 2 + [0, 0.05, 0], m, t], [0.030, 0.036, 0.028, 0.006], n=12, flat=(1.0, 0.7)), 0.01)]
    for j in range(7):
        o = side * g.uniform(-0.038, 0.038) + norm(np.cross(side, m - r)) * g.uniform(-0.02, 0.028)
        k.append((tube([r + o * 0.6, (r + m) / 2 + o * 1.3 + [0, 0.05, 0], m + o * 1.2, t + o * 1.6 + [0, g.uniform(-0.05, 0.10), 0]], [0.012, 0.014, 0.011, 0.0012], n=12), 0.004))
    return Union([a for a in k], 0.004)


def scalp():
    """Hair dragged back off the forehead into the ropes."""
    cap = Ball(at(0, 0.062, -0.012), np.array((0.083, 0.095, 0.100)) * HS, HR)
    face = Ball(at(0, 0.005, 0.115), np.array((0.070, 0.105, 0.090)) * HS, HR)
    return cap.shell(-0.02, 0.0).cut(face, 0.01).cut(Ball(at(0, -0.09, 0.03), np.array((0.12, 0.10, 0.14)) * HS, HR), 0.01).disp(lambda P: ridge(P - F(C), 40, 2, s=(1.0, 0.25, 0.25), off=3) ** 2 * 0.007, 0.007)


def hair_paint(c):
    n = ridge(c.P, 90, 2, s=(1, 0.15, 1), off=5)
    c.col = (M.rgb("2b2320") * (0.45 + 1.1 * n ** 2)[:, None]).astype(F)
    c.col = M.mix(c.col, M.rgb("5d5347"), smooth(0.55, 0.8, fbm(c.P, 11, 3, off=9)) * 0.5)
    c.rough = (0.42 + 0.3 * (1 - n)).astype(F)
    M.finish(c, 0.25, top=1.0)


# --- arms ----------------------------------------------------------------------------------------

def scythe(s):
    """The bones of a hand fused into one blade, longer than she is wide."""
    w, t = B.leg[0, s][2], tip(s)
    x = 1 if s == "l" else -1
    d = norm(t - w)
    out = norm(np.array([x * 0.25, 0.15, 1.0]) - d * d.dot((x * 0.25, 0.15, 1.0)))
    L = np.linalg.norm(t - w)
    pts = [w - d * 0.10 + out * 0.01, w + d * L * 0.20 + out * 0.075, w + d * L * 0.50 + out * 0.085, w + d * L * 0.80 + out * 0.045, t]
    blade = tube(pts, [0.050, 0.066, 0.058, 0.036, 0.0015], n=22, flat=(0.34, 1.35), z=out, k=0.004)
    k = [blade, (tube([p + out * r for p, r in zip(pts, (0.03, 0.055, 0.050, 0.028, 0.0))], [0.024, 0.026, 0.020, 0.012, 0.001], n=18), 0.012)]
    for i in range(6):       # finger bones, still countable along the back of it
        q = w + d * L * (0.12 + 0.11 * i) + out * (0.118 - 0.010 * i)
        k.append((tube([q, q + out * 0.045 - d * 0.035, q + out * 0.060 - d * 0.085], [0.020 - 0.0018 * i, 0.013 - 0.001 * i, 0.0015], n=6), 0.008))

    def nick(P):
        u = (P - F(w)) @ F(d)
        v = (P - F(w)) @ F(out)
        return -smooth(0.55, 0.8, noise(P, 34, off=2)) * smooth(0.02, -0.02, v) * smooth(0.05, 0.2, u) * 0.012 + ridge(P, 30, 1, s=(1, 0.25, 1), off=3) ** 4 * 0.003
    return Union(k, 0.006).disp(nick, 0.010)


def scythe_paint(c):
    M.bone("7d6b4f", "1f1610", dust=0.1)(c)
    low = smooth(0.62, 0.10, c.P[:, 1])
    c.col = M.mix(c.col, M.rgb("33130f"), low * (0.45 + 0.4 * fbm(c.P, 14, 3)))
    c.rough = np.clip(c.rough - low * 0.25, 0.15, 1).astype(F)


def limb(i, s):
    """One of the great hands, roped with sinew from the knee to the knuckles."""
    a, b, c = B.leg[i, s]
    d, g = norm(c - b), B.g[i]
    L = np.linalg.norm(c - b)
    u = norm(np.cross(d, (0, 0, 1)))
    w = np.cross(d, u)
    k = [B.arm(i, s, HANDS[i] or 0.02, 5 if i else 1)]
    for j in range(5):
        q = math.radians(72 * j + 20)
        o, o2 = u * math.cos(q) + w * math.sin(q), u * math.cos(q + 0.9) + w * math.sin(q + 0.9)
        k.append((tube([b + d * 0.02 + o * 0.022 * g, b + d * L * 0.30 + o * 0.034 * g, b + d * L * 0.62 + o2 * 0.024 * g, c - d * 0.02 + o2 * 0.020 * g], [0.010 * g, 0.012 * g, 0.0062 * g, 0.0055 * g], n=10), 0.014))
    return Union(k, 0.02)


def little_arms():
    """A woman's arms, thin as sticks now, folded round the egg."""
    k = []
    for x, (e, h) in ((1, ((0.262, 1.485, 0.520), (0.045, 1.425, 0.800))), (-1, ((-0.255, 1.500, 0.525), (-0.060, 1.520, 0.815)))):
        sh = np.array([x * 0.185, 1.745, 0.455])
        e, h = np.array(e), np.array(h)
        k += [Cone(sh, e, 0.036, 0.024), (Ball(sh, 0.046), 0.03), (Ball(e, 0.030), 0.012), (Cone(e, h, 0.027, 0.018), 0.012), (Ball(h + [-x * 0.030, 0, 0.004], (0.046, 0.034, 0.020), euler(0, x * -20)), 0.015)]
        for j in range(4):
            r = h + np.array([-x * 0.062, 0.026 - 0.018 * j, 0.004])
            m = r + [-x * 0.036, 0.001 - 0.004 * j, -0.004]
            k += [(Cone(h + [-x * 0.03, 0.015 - 0.010 * j, 0.004], r, 0.011, 0.010), 0.006), (Cone(r, m, 0.0098, 0.0085), 0.004), (Cone(m, m + [-x * 0.028, -0.006, -0.024], 0.0085, 0.0055), 0.003)]
    return Union(k, 0.015)


EGG = np.array([0.0, 1.475, 0.680])


def egg_paint(c):
    P = c.P
    v = smooth(0.90, 0.98, ridge(P, 20, 3, off=6))
    q = (P - F(EGG)) / F([0.085, 0.11, 0.085])
    dark = smooth(0.62, 0.42, np.linalg.norm((q - F([0.15, 0.05, 0.75])) * F([1, 0.8, 0.6]), axis=1) + (fbm(P, 24, 2) - 0.5) * 0.4)
    c.col = (M.rgb("63c4ab") * (0.7 + 0.5 * fbm(P, 14, 3))[:, None]).astype(F)
    c.col = M.mix(M.mix(c.col, M.rgb("10201b"), dark * 0.85), M.rgb("5a2528"), v * 0.7)
    c.glow[:, 1] = np.clip(0.36 * (1 - dark * 0.9) * (1 - v * 0.8), 0, 1)
    c.rough[:] = 0.18
    M.finish(c, 0.0)


def gown():
    """The front of a colony gown, still tied behind the neck; it hangs in strips over the legs."""
    loose = Union([TRUNK, (Cone((0, 1.30, 0.34), (0, 0.86, 0.50), 0.225, 0.300, (1.1, 0.75)), 0.10)], 0.05).grow(0.022)

    def folds(P):
        return ridge(P, 7, 2, s=(1.5, 0.35, 1.5), off=5) ** 3 * 0.030 + 0.004

    def keep(P):
        n = fbm(P, 10, 3, off=2) - 0.5
        a = np.abs(np.arctan2(P[:, 0], P[:, 2] - 0.18))
        width = np.where(P[:, 1] > 1.70, 0.65 - (P[:, 1] - 1.70) * 0.6, 1.25)
        low = 0.93 - P[:, 1] + (fbm(P, 9, 3, s=(1, 0.1, 1), off=15) - 0.5) * 0.62
        neck = P[:, 1] - 1.80 - np.abs(P[:, 0]) * 0.5
        slit = smooth(0.62, 0.72, fbm(P, 9, 3, s=(1.3, 0.35, 1.3), off=31)) * 0.04 - 0.010
        return np.maximum.reduce([(a - width + n * 0.4) * 0.22, low, neck, slit])
    return garment(loose.disp(folds, 0.032), keep, 0.013)


def on_skin(node, p):
    p = np.array(p, float)
    for _ in range(5):
        g = np.array([(node.d((p + e).astype(F)[None])[0] - node.d((p - e).astype(F)[None])[0]) / 0.02 for e in np.eye(3) * 0.01])
        p = p - norm(g) * float(node.d(p.astype(F)[None])[0])
    return p, norm(g)


def clutch():
    """Eggs that have worked their way out through the skin, in bunches."""
    r, out = np.random.default_rng(5), []
    for c, n, w in (((0.55, 1.10, -1.15), 9, 0.17), ((-0.56, 1.30, -1.20), 8, 0.16), ((0.30, 0.78, -1.45), 7, 0.13), ((-0.34, 0.80, -1.30), 9, 0.15), ((0.10, 1.75, -1.32), 6, 0.12)):
        for _ in range(n):
            p, g = on_skin(SACK, np.array(c) + r.normal(0, 0.5, 3) * w)
            out.append((p + g * 0.022, r.uniform(0.034, 0.066), g))
    return out


TRUNK = thorax()


def parts():
    mid = ["pelvis"] + SPINE + ["neck_01"]
    dirt = lambda P: np.maximum(smooth(0.42, 0.06, P[:, 1]), smooth(0.45, 0.85, np.abs(P[:, 0])) * 0.4) * 0.95
    skin = M.flesh("85766a", bruise="55363f", limb=dirt, bloom=near([(0, 1.05, -0.62), (0, 1.33, -0.3)], 0.34, 0.1), wet=0.3, dust=0.4)
    face = M.flesh("a79a88", bruise="67484f", wet=0.25, dust=0.15)
    ab = ["pelvis"] + ABD
    cl = clutch()
    out = [
        Part("torso", TRUNK, skin, mid + ["abdomen0"], 0.010, 5200, detail=skin_detail, soft=0.09, hide=False),
        Part("abdomen", ABDOMEN, belly_paint, ab, 0.014, 6500, soft=0.22, hide=False, uv=0.95, detail=lambda P: ridge(P, 26, 3, off=3) ** 5 * 0.003),
        Part("scutes", scutes(), horn, ABD, 0.009, 3200, soft=0.12, uv=0.8, detail=lambda P: ridge(P, 60, 2, off=3) ** 3 * 0.002),
        Part("clutch", sac_balls(cl), M.sac(), ABD, 0.008, 3000, soft=0.10, uv=0.6),
        Part("caul", clumps([(q[0] - q[2] * 0.03, q[1] * 1.10) for q in cl], 0.008), M.growth(glow=0.35), ABD, 0.010, 2200, soft=0.12, uv=0.6),
        Part("carapace", carapace(), horn, mid[:3] + [n % (i, s) for i in range(4) for s in "lr" for n in ("femur%d_%s", "tibia%d_%s")], 0.008, 4600, soft=0.03, uv=0.8),
        Part("head", head(), face, ["neck_01", "Head"], 0.0055, 3200, detail=skin_detail, uv=1.6, soft=0.04, hide=False),
        Part("lids", lids(), face, "Head", 0.0025, 500, uv=1.2, hide=False),
        Part("eyes", Union([Ball(at(x * 0.0305, 0.036, 0.090), 0.0165 * HS) for x in (1, -1)]), M.glowing("9ff5e0", 1, 0.75), "Head", 0.004, 160, hide=False),
        Part("throat", throat(), membrane("37a892", "5e2628", glow=0.6), "Head", 0.005, 900, hide=False),
        Part("crown", crown(), M.bone("8d7a5b", "2a1f17"), "Head", 0.0055, 2600, uv=1.0),
        Part("frill", frill(), M.growth(glow=0.45), "Head", 0.0055, 2400, uv=1.0, hide=False),
        Part("scalp", scalp(), hair_paint, "Head", 0.006, 1300),
        Part("arms", little_arms(), face, ["spine_03", "cradle"], 0.0055, 2600, detail=skin_detail, uv=1.2, soft=0.10, hide=False),
        Part("egg", Ball(EGG, (0.092, 0.122, 0.092), euler(12, 0, 14)).disp(lambda P: (fbm(P, 20, 2) - 0.5) * 0.010, 0.006), egg_paint, "cradle", 0.006, 700, uv=1.4, hide=False),
    ]
    g, lining = gown()
    out.append(Part("gown", g, M.cloth("74817d", var=0.5, dust=0.7, top=1.4), ["spine_01", "spine_02", "spine_03"], 0.008, 4200, detail=cloth_detail, soft=0.08, hide=False, drop=lining))
    for i in range(len(HAIR)):
        out.append(Part("hair%d" % i, hair(i), hair_paint, ["Head", "hair%da" % i, "hair%db" % i], 0.006, 760, soft=0.05, uv=0.8, hide=False))
    for s in "lr":
        out += [Part("mandible_" + s, mandible(s), M.bone("9a8662", "3a2419", dust=0.05), "mandible_" + s, 0.0045, 1000, uv=1.2),
                Part("scythe_" + s, scythe(s), scythe_paint, "blade_" + s, 0.0055, 1800, uv=1.0)]
    for i, s in B.pairs():
        b = B.bones(i, s)
        out.append(Part("limb%d_%s" % (i, s), limb(i, s), skin, b, 0.0085 if i else 0.007, 2300 if i else 1500, detail=skin_detail, soft=0.05, hide=False))
        if i:
            out.append(Part("nails%d_%s" % (i, s), B.nails(i, s, HANDS[i], 5, thick=1.3), M.bone("4f4232", "1a140f"), "Foot%d_%s" % (i, s), 0.005, 460))
    return out


# --- movement ------------------------------------------------------------------------------------

G = Gait(B, pole=(0.6, 1.2, 0))
REST = {s: B.leg[0, s][2] for s in "lr"}
DIR = {s: norm(tip(s) - B.leg[0, s][2]) for s in "lr"}
X = {"l": 1, "r": -1}


def blade(p, s, pos, way, elbow=(1.0, 0.9, -0.5)):
    """Puts the wrist at `pos` with the point of the scythe towards `way`."""
    b, x = B.leg[0, s], X[s]
    p.reach("femur0_" + s, "tibia0_" + s, "Foot0_" + s, pos, (x * elbow[0], elbow[1], elbow[2]), rest_pole=b[1] - (b[0] + b[2]) / 2)
    p.aim("Foot0_" + s, rot_between(DIR[s], norm(way)))


def blades(p, k, up, down=None):
    """Both arms from planted (k=0) to a pose given relative to the chest: `up` = (wrist, way)."""
    ch = p.at("spine_03")
    for s in "lr":
        m = np.array([X[s], 1, 1])
        blade(p, s, REST[s] * (1 - k) + (ch + np.array(up[0]) * m) * k, DIR[s] * (1 - k) + norm(np.array(up[1]) * m) * k)


def legs(p, skip=()):
    G.stand(p, skip=[(0, "l"), (0, "r")] + list(skip))


def jaws(p, k):
    for s, x in X.items():
        p.turn("mandible_" + s, x=14 * k, y=x * 26 * k)


def belly(p, x=0.0, y=0.0, z=0.0):
    p.spread(ABD, x=x, y=y, z=z)


def idle(t, p):
    L = 4.4
    w = 2 * math.pi * t / L
    p.move("pelvis", (0.03 * math.sin(w), 0.022 * math.sin(2 * w), 0.01 * math.cos(w)))
    p.turn("pelvis", z=-1.6 * math.sin(w))
    p.spread(SPINE, x=2.5 * math.sin(2 * w + 0.5), y=6 * math.sin(w), z=2.0 * math.sin(w))
    belly(p, x=4 * math.sin(2 * w - 1.0), y=-8 * math.sin(w - 0.6), z=3 * math.sin(w - 0.4))
    look = keys({0: 0, 1.5: 0, 1.9: 1, 2.9: 1, 3.3: 0}, L)(t)                 # looks up from the egg
    p.turn("neck_01", x=7 - 8 * look, y=-10 * look)
    p.turn("Head", x=12 - 18 * look, y=-14 * look + 4 * math.sin(w), z=7 * (1 - look) + 4 * look)
    p.turn("cradle", x=5 * math.sin(2 * w), y=6 * math.sin(w))
    jaws(p, 0.12 + 0.10 * math.sin(3 * w) + 0.5 * keys({0: 0, 1.9: 0, 2.05: 1, 2.2: 0.1, 2.35: 0.9, 2.6: 0}, L)(t))
    legs(p, skip=[(2, "l")])
    st = keys({0: 0, 3.3: 0, 3.5: 1, 3.72: 0}, L)(t)
    G.step(p, 2, "l", G.home[2, "l"] + [0, 0.16 * st, 0.05 * st], pitch=16 * st)
    tap = keys({0: 0, 0.5: 0, 0.7: 1, 0.86: 0, 1.0: 0.8, 1.14: 0}, L)(t)
    blade(p, "l", REST["l"] + [0, 0.10 * tap, 0.02 * tap], DIR["l"] + [0, 0, 0.18 * tap])
    blade(p, "r", REST["r"] + [0, 0.008 * math.sin(2 * w), 0], DIR["r"])


T_RUN = 0.68


def run(t, p):
    """Six hands and two scythes at a gallop, the abdomen heaving a beat behind."""
    u = G.run(t, p, T_RUN, reach=1.10, duty=0.36, lift=0.26, low=0.05, bob=0.05, sway=5, skip=[(0, "l"), (0, "r")], wide=0.96)
    w = 2 * math.pi * u
    p.spread(SPINE, x=16)
    p.turn("neck_01", x=-10)
    p.turn("Head", x=-10 + 5 * math.sin(2 * w))
    belly(p, x=-6 + 8 * math.sin(2 * w - 1.4), y=-10 * math.sin(w - 0.8), z=4 * math.cos(w - 0.6))
    jaws(p, 0.7 + 0.2 * math.sin(2 * w))
    p.turn("cradle", x=-6)
    ch = p.at("spine_03")
    for s, off in (("l", 0.0), ("r", 0.5)):
        q = (u + off) % 1.0
        z = keys({0: 0.86, 0.40: 0.22, 0.60: 0.30, 0.86: 0.84}, 1.0)(q)
        y = keys({0: -0.62, 0.36: -0.58, 0.60: -0.18, 0.84: -0.16}, 1.0)(q)
        dz = keys({0: 0.55, 0.40: -0.45, 0.62: 0.4, 0.86: 1.0}, 1.0)(q)
        blade(p, s, ch + [X[s] * 0.46, y, z], (-0.10 * X[s], -1.0 + 0.5 * max(dz, 0), dz))


UP = ((0.62, 0.62, 0.34), (-0.10, 0.45, 1.0))


def rear(p, k, deg=20):
    """The front half comes up off its hands."""
    p.move("pelvis", (0, 0.05 * k, -0.12 * k))
    p.turn("pelvis", x=-deg * 0.45 * k)
    p.spread(SPINE, x=-deg * k)
    belly(p, x=14 * k)
    p.turn("Head", x=deg * 0.9 * k)


def brace(t, p):
    w = 2 * math.pi * t / 1.2
    rear(p, 0.9 + 0.04 * math.sin(w))
    p.spread(SPINE, y=5 * math.sin(w))
    p.turn("Head", y=-6 * math.sin(w), z=4 * math.sin(2 * w))
    belly(p, y=5 * math.sin(w - 0.7))
    jaws(p, 0.9 + 0.12 * math.sin(4 * w))
    legs(p)
    blades(p, 1.0, (np.array(UP[0]) + [0, 0.03 * math.sin(2 * w), 0], UP[1]))


def attack(t, p):
    """Both scythes go up and come down crossed."""
    up = keys({0: 0, 0.28: 1, 0.38: 1.04, 0.48: 0, 1.25: 0})(t)
    hit = keys({0: 0, 0.38: 0, 0.48: 1, 0.76: 0.9, 1.25: 0})(t)
    rear(p, up)
    p.move("pelvis", (0, -0.10 * hit, 0.24 * hit))
    p.turn("pelvis", x=6 * hit)
    p.spread(SPINE, x=30 * hit, y=8 * hit)
    p.turn("Head", x=-20 * hit)
    belly(p, x=-12 * hit)
    jaws(p, max(up, hit))
    legs(p)
    ch = p.at("spine_03")
    for s in "lr":
        x, d = X[s], 0.025 if s == "r" else 0.0
        T = t - d
        pos = keys({0: REST[s] - ch, 0.18: (x * 0.66, 0.20, 0.40), 0.30: (x * 0.64, 0.64, 0.26), 0.38: (x * 0.58, 0.66, 0.40), 0.48: (x * 0.14, -0.62, 0.80), 0.60: (-x * 0.02, -0.80, 0.70), 0.78: (0, -0.78, 0.66), 1.0: (x * 0.42, -0.45, 0.62), 1.25: REST[s] - ch})(T)
        way = keys({0: DIR[s], 0.18: (0, -0.2, 1.0), 0.30: (-0.1 * x, 0.9, 0.7), 0.38: (-0.1 * x, 0.7, 1.0), 0.48: (-0.35 * x, -0.75, 0.8), 0.60: (-0.55 * x, -0.9, 0.2), 0.78: (-0.5 * x, -0.9, 0.2), 1.25: DIR[s]})(T)
        blade(p, s, ch + pos, way)


def cast(t, p):
    """The abdomen clenches from the waist down and she screams at the roof; what comes, comes from above."""
    k = keys({0: 0, 0.36: 1, 1.05: 0.95, 1.5: 0})(t)
    sq = keys({0: 0, 0.22: -0.6, 0.44: 1, 0.62: 0.2, 0.78: 0.9, 0.96: 0.2, 1.5: 0})(t)
    shake = k * math.sin(t * 2 * math.pi * 9) * (1 if 0.36 < t < 1.1 else 0)
    rear(p, k, 24)
    p.turn("neck_01", x=-20 * k)
    p.turn("Head", x=-44 * k, z=2.5 * shake)
    p.spread(SPINE, z=1.2 * shake)
    belly(p, x=24 * sq)
    p.move("pelvis", (0, -0.05 * sq, 0))
    jaws(p, 1.3 * k + 0.08 * shake)
    p.turn("cradle", x=-10 * k)
    legs(p)
    blades(p, k, ((0.88, 0.22, 0.02), (0.55, 0.65, 0.35)))


def throw(t, p):
    """Fills her throat, then whips the whole front of the body forward to spit."""
    back = keys({0: 0, 0.26: 1, 0.34: 0, 0.9: 0})(t)
    out = keys({0: 0, 0.26: 0, 0.36: 1, 0.52: 0.8, 0.9: 0})(t)
    p.move("pelvis", (0, 0, -0.08 * back + 0.12 * out))
    p.spread(SPINE, x=-20 * back + 18 * out)
    p.turn("neck_01", x=-14 * back + 16 * out)
    p.turn("Head", x=16 * back - 30 * out)
    belly(p, x=16 * back - 10 * out)
    jaws(p, 0.1 * back + 1.3 * out)
    legs(p)
    blades(p, 0.6 * max(back, out), ((0.66, -0.30, 0.42), (0.1, -0.8, 0.6)))


def jump(t, p):
    """Off every hand at once; at 0.6 s she lands on them and drives both points into the ground."""
    air = keys({0: 0, 0.12: 1, 0.42: 0.8, 0.60: 0, 1.1: 0})(t)
    land = keys({0: 0.3, 0.10: 0, 0.50: 0, 0.66: 1, 0.80: 0.8, 1.1: 0})(t)
    p.move("pelvis", (0, 0.10 * air - 0.30 * land, 0))
    p.turn("pelvis", x=-14 * air + 5 * land)
    p.spread(SPINE, x=-22 * air + 30 * land)
    p.turn("Head", x=14 * air - 26 * land)
    belly(p, x=-14 * air + 12 * land)
    jaws(p, 1.1 * max(air, land))
    for i, s in B.pairs():
        if i:
            G.step(p, i, s, G.home[i, s] + [-0.10 * X[s] * air + 0.12 * X[s] * land, 0.34 * air, -0.62 * air + 0.10 * land], pitch=58 * air - 8 * land)
    ch = p.at("spine_03")
    for s in "lr":
        x = X[s]
        a, w = ch + [x * 0.60, 0.62, 0.30], norm((-0.1 * x, 0.6, 1.0))
        q = min(1.0, air * 1.2)
        d = ch + [x * 0.34, -0.42, 0.72]
        g = REST[s] * (1 - land) + d * land
        blade(p, s, g * (1 - q) + a * q, (DIR[s] * (1 - land) + norm((-0.1 * x, -1, 0.35)) * land) * (1 - q) + w * q)


def hit(t, p):
    k, late = G.flinch(t, p, 0.5)
    belly(p, x=-12 * k + 8 * late, y=10 * late)
    jaws(p, k)
    legs(p)
    blades(p, 0.8 * max(k, late), ((0.60, -0.05, 0.40), (-0.3, 0.6, 0.8)))


def death(t, p):
    """She curls round the egg. The hands give way one side before the other and all that weight
    comes down; the head is last."""
    scream = keys({0: 0, 0.12: 1, 0.46: 0.9, 0.72: 0, 2.4: 0})(t)
    drop = keys({0: 0, 0.42: 0.04, 0.86: 1.0, 0.95: 0.95, 1.06: 1.0, 2.4: 1})(t)
    tilt = keys({0: 0, 0.40: 0.1, 0.84: 1.05, 1.05: 1, 2.4: 1})(t)
    slump = keys({0: 0, 0.70: 0, 1.30: 1.02, 1.5: 1, 2.4: 1})(t)
    last = keys({0: 0, 1.35: 0, 1.50: 1, 1.70: 0, 2.4: 0})(t)
    rear(p, scream, 18)
    p.move("pelvis", (-0.05 * tilt, -0.62 * drop, 0))
    p.turn("pelvis", x=7 * drop, z=13 * tilt)
    p.spread(SPINE, x=44 * slump, y=-16 * slump, z=16 * slump)
    p.turn("neck_01", x=-24 * scream + 12 * slump)
    p.turn("Head", x=-26 * scream + 16 * slump - 14 * last, y=-24 * slump, z=16 * slump)
    belly(p, x=-4 * drop, y=8 * tilt, z=8 * tilt)
    p.turn("cradle", x=-8 * scream + 10 * slump)
    jaws(p, 1.2 * scream + 0.35 * slump + 0.4 * last)
    for i, s in B.pairs():
        if i == 0:
            continue
        x = X[s]
        h = G.home[i, s]
        q = drop if s == "r" else min(1.0, drop * 0.9)
        slide = np.array([h[0] + x * (0.30, 0.42, 0.34)[i - 1] * q, h[1] * (1 - q) + 0.09 * q, h[2] + (0.22, 0.05, -0.20)[i - 1] * q])
        tw = 0.05 * last * (1 if (i + (s == "l")) % 2 else 0)
        G.step(p, i, s, slide + [0, tw, 0], pitch=-14 * q, pole=(0.7, 1.2 - 0.3 * q, 0.2 * (2 - i)))
    ch = p.at("spine_03")
    for s in "lr":
        x = X[s]
        a = ch + np.array([0.70, 0.45, 0.25]) * [x, 1, 1]
        lie = np.array([ch[0] + x * 0.62, 0.10, ch[2] + (0.42 if s == "l" else 0.20)])
        f = keys({0: 0, 0.55: 0, 1.05: 1, 2.4: 1})(t)
        k0 = min(1, scream * 1.2) * (1 - f)
        pos = REST[s] * (1 - k0) * (1 - f) + a * k0 + lie * f * (1 - 0) if f > 0 else REST[s] * (1 - k0) + a * k0
        way = DIR[s] * (1 - k0) * (1 - f) + norm([0.3 * x, 0.6, 0.8]) * k0 + np.array([x * 0.45, -0.06, 0.9]) * f
        blade(p, s, pos, way, elbow=(1.0, 0.9, -0.3))


def clips(sk):
    sp = {}
    for i in range(len(HAIR)):
        sp["hair%da" % i] = (130, 11, 0.7)
        sp["hair%db" % i] = (80, 8, 0.8)
    c = lambda n, L, f, loop=False: Clip("BroodMother_" + n, sk, L, f, loop=loop, springs=sp)
    return [c("Idle", 4.4, idle, True), c("Run", T_RUN, run, True), c("Brace", 1.2, brace, True), c("Attack", 1.25, attack), c("Cast", 1.5, cast), c("Throw", 0.9, throw), c("Jump", 1.1, jump), c("HitReact", 0.5, hit), c("Death", 2.4, death)]
