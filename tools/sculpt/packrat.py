"""The Packrat: wears everything it has ever taken. Two coats, a stop sign, number plates, a pot for a
helmet, a hubcap for each shoulder, and the rest of it on a frame on the back, higher than its head."""
import math

import numpy as np

import paint as M
import people as H
import soldier as S
from anim import Clip, keys
from build import Part
from people import ELB, FIST, HEAD, HIP, KNE, SHO, WRI
from sdf import Ball, Box, Cone, F, Half, Plate, Ring, Rod, Union, euler, fbm, mix, noise, norm, ridge, smooth, tube

PACK = np.array([0, 1.42, -0.300])


def skeleton():
    return H.skeleton(extra=[("load", "spine_03", (0, 1.25, -0.17), (0, 1.62, -0.33)), ("pan", "load", (0.225, 1.33, -0.30), (0.235, 1.10, -0.30)), ("cups", "load", (-0.225, 1.28, -0.30), (-0.235, 1.10, -0.30)), ("apron_f", "pelvis", (0, 0.98, 0.12), (0, 0.74, 0.16)), ("apron_b", "pelvis", (0, 0.98, -0.15), (0, 0.72, -0.19))])


def rust(col, wear=1.0, dust=0.5):
    base = M.painted(col, wear=wear, steel="77675a", rough=0.6, dust=dust)

    def f(c):
        base(c)
        r = smooth(0.52, 0.70, fbm(c.P, 13, 4, off=9) + 0.22 * c.edge)
        c.col = mix(c.col, M.rgb("5a2c16") * (0.6 + 0.8 * fbm(c.P, 50, 3))[:, None], r * 0.9)
        c.rough = mix(c.rough, 0.9, r)
        c.metal = c.metal * (1 - r)
    return f


def padding():
    """The coats: far too thick, tied round with rope."""
    k = [Ball((0, 1.31, -0.012), (0.206, 0.215, 0.158)), (Cone((0, 1.15, -0.01), (0, 0.80, -0.015), 0.182, 0.225, (1.08, 0.86)), 0.06), (Cone((-0.17, 1.465, -0.045), (0.17, 1.465, -0.045), 0.094, 0.094, (1, 1)), 0.05), (Cone((0, 1.49, -0.03), (0, 1.57, -0.03), 0.110, 0.120), 0.04)]

    def folds(P):
        t = -0.022 * smooth(0.028, 0.0, np.abs(P[:, 1] - 1.115)) - 0.016 * smooth(0.024, 0.0, np.abs(P[:, 1] - 1.235))
        return S.drape(P, 6, (1, 0.6, 1), 0.026, 3) + t + S.creases(P, (0, 1.11, 0), 0.12, 2.0, 0.009, off=6)

    def keep(P):
        return np.maximum.reduce([0.790 + H.ragged(P, 0.12) - P[:, 1], 0.012 + 0.03 * smooth(0.98, 0.8, P[:, 1]) - np.abs(P[:, 0] - 0.03) - np.where(P[:, 2] > 0, 0, 1), P[:, 1] - 1.61, smooth(0.70, 0.76, fbm(P, 10, 3, off=3)) * 0.03 - 0.006]).astype(F)
    return H.garment(Union(k, 0.04).disp(folds, 0.05), keep, 0.018)


def patches(c):
    """Four coats' worth of cloth."""
    P = c.P
    M.cloth("4b4636", var=0.5, fade="82775c", dust=0.0)(c)
    n = noise(P, 5.5, off=4)
    m = noise(P, 5.5, off=31)
    for on, col in ((smooth(0.60, 0.61, n), "59402e"), (smooth(0.36, 0.35, n), "38414a"), (smooth(0.66, 0.67, m), "6a5a3a")):
        c.col = mix(c.col, M.rgb(col) * (0.6 + 0.8 * fbm(P, 60, 3))[:, None], on)
    st = np.minimum.reduce([np.abs(n - 0.605), np.abs(n - 0.355), np.abs(m - 0.665)])
    c.col = mix(c.col, M.rgb("b5a888"), smooth(0.010, 0.006, st) * (np.sin(P[:, 0] * 420 + P[:, 1] * 420) > 0) * 0.8)
    c.col = mix(c.col, M.rgb("1c1814"), smooth(0.52, 0.8, fbm(P, 5, 4, off=12)) * 0.7)
    M.finish(c, 0.5)


def big_sleeve():
    k = [Cone(SHO + [-0.03, 0, 0], ELB, 0.098, 0.082), (Ball(SHO + [0, 0.004, 0], 0.100), 0.03), (Cone(ELB, WRI + [-0.040, 0, 0], 0.082, 0.064), 0.02)]
    return Union(k, 0.03).disp(lambda P: S.creases(P, ELB, 0.14, 3.0, 0.011, 0, 2) + S.drape(P, 7, (0.45, 1, 1), 0.016, 5), 0.026)


def rope():
    k = [Ring((0, 1.115, -0.012), norm((0.05, 1, 0)), 0.182, 0.011, 1.0, (1.08, 0.90)), Ring((0, 1.137, -0.012), norm((-0.05, 1, 0.02)), 0.182, 0.011, 1.0, (1.08, 0.90)), Ring((0, 1.235, -0.012), norm((0.03, 1, 0)), 0.196, 0.010, 1.0, (1.05, 0.80))]
    k += [tube([(0.03, 1.12, 0.160), (0.05, 1.05, 0.185), (0.045, 0.97, 0.190)], 0.010, n=8), Ball((0.045, 0.960, 0.190), 0.015), Ball((0.03, 1.125, 0.164), 0.020)]
    return Union(k).disp(lambda P: (np.sin((P[:, 0] + P[:, 1] * 2 + P[:, 2]) * 330) * 0.0020).astype(F), 0.003)


def octagon(r, t, c, Rr, **kw):
    a = np.radians(np.arange(8) * 45 + 22.5)
    return Plate([(r * math.cos(x), r * math.sin(x)) for x in a], t, c, Rr, e=0.0012, **kw)


SIGN = np.array([0.012, 1.318, 0.176])
SR = euler(-5, 0, 9)


def sign():
    s = octagon(0.150, 0.007, SIGN, SR, bend_x=0.42)
    for a, b, r in ((0.055, 0.03, 0.006), (-0.07, -0.05, 0.006), (0.03, -0.085, 0.009), (-0.045, 0.080, 0.005)):
        p = SIGN + SR @ np.array([a, b, 0])
        s = s.cut(Rod(p - [0, 0, 0.05], p + [0, 0, 0.05], r, 0.001))
    return s


def sign_paint(c):
    rust("7c1f16", 0.9)(c)
    q = (c.P - F(SIGN)) @ F(SR)
    a = np.arctan2(q[:, 1], q[:, 0])
    oc = np.hypot(q[:, 0], q[:, 1]) * np.cos((a % (math.pi / 4)) - math.pi / 8)
    w = smooth(0.1255, 0.1270, oc) * smooth(0.1355, 0.1340, oc)
    bar = smooth(0.026, 0.024, np.abs(q[:, 1])) * smooth(0.088, 0.086, np.abs(q[:, 0]))      # a no-entry bar
    keep = smooth(0.62, 0.50, fbm(c.P, 13, 4, off=9))
    c.col = mix(c.col, M.rgb("b9b3a2"), np.maximum(w, bar) * keep * 0.95)


def hubcaps():
    k = []
    for s, y in ((1, 0.0), (-1, 0.010)):
        c, d = SHO * [s, 1, 1] + [s * 0.030, 0.076 + y, 0.0], norm((s * 0.42, 1, 0.05))
        dish = Ball(c - d * 0.105, 0.150).shell(-0.006, 0).both(Half(c - d * 0.022, -d), 0.002)
        k += [dish, Ring(c - d * 0.020, d, 0.121, 0.0065), Rod(c + d * 0.035, c + d * 0.055, 0.034, 0.006)]
        X = S.frame(d)
        for i in range(7):
            a = i * 2 * math.pi / 7
            e = X @ np.array([math.cos(a), 0, math.sin(a)])
            k.append(Rod(c + e * 0.040 + d * 0.040, c + e * 0.100 + d * 0.004, 0.009, 0.003))
    return Union(k, 0.003)


def plates():
    """Number plates for a skirt, two in front and two behind."""
    k = []
    for x, y, z, ry, rz, back in ((0.075, 0.865, 0.198, 12, 5, 0), (-0.085, 0.880, 0.194, -14, -7, 0), (0.080, 0.850, -0.222, 168, 6, 1), (-0.080, 0.865, -0.222, 192, -4, 1)):
        Rr = euler(0, ry, rz)
        c = np.array([x, y, z])
        k.append(Box(c, (0.150, 0.090, 0.004), 0.0012, Rr))
        k.append(Box(c, (0.142, 0.082, 0.0065), 0.002, Rr).cut(Box(c, (0.134, 0.074, 0.02), 0.002, Rr)))
        for i in range(5):
            k.append(Box(c + Rr @ np.array([(i - 2) * 0.026, -0.004, 0.002]), (0.017, 0.046, 0.0055), 0.003, Rr).cut(Box(c + Rr @ np.array([(i - 2) * 0.026 + 0.002, 0.004 * (-1) ** i, 0.003]), (0.008, 0.020, 0.012), 0.002, Rr)))
        for e in (0.055, -0.055):
            k.append(tube([c + Rr @ np.array([e, 0.036, 0]), c * [0.98, 1, 0.92] + [0, 0.12, 0] + Rr @ np.array([e, 0, 0])], 0.004, n=5))
    return Union(k)


def pot():
    """A cooking pot, handle and all."""
    c = HEAD + [0, 0.045, -0.010]
    Rr = euler(8, 0, -5)
    s = Rod(c + Rr @ np.array([0, -0.030, 0]), c + Rr @ np.array([0, 0.105, 0]), 0.128, 0.022).cut(Rod(c + Rr @ np.array([0, -0.2, 0]), c + Rr @ np.array([0, 0.098, 0]), 0.121, 0.016))
    k = [s, Ring(c + Rr @ np.array([0, -0.024, 0]), Rr @ np.array([0, 1.0, 0]), 0.129, 0.0055)]
    a = c + Rr @ np.array([0.128, 0.040, 0.0])
    k += [(tube([a, a + Rr @ np.array([0.05, 0.012, 0]), a + Rr @ np.array([0.215, 0.030, 0])], [0.014, 0.012, 0.014], n=8, flat=(0.6, 1.3)), 0.004)]
    for x in (0.025, -0.025):
        k.append(Ball(a + Rr @ np.array([0.004, 0.0, x]), 0.007))
    dent = Ball(c + Rr @ np.array([-0.075, 0.120, 0.105]), 0.055)
    return Union(k, 0.002).cut(dent, 0.012)


def straw():
    """Pack frame, crates, bedding: everything that fits and some that does not."""
    c = PACK
    k = [Box(c + [0, -0.150, 0.0], (0.340, 0.250, 0.200), 0.008), Box(c + [0.030, 0.085, 0.005], (0.260, 0.190, 0.180), 0.006, euler(0, 9, -4))]
    for y in (-0.245, -0.150, -0.055):
        k.append(Box(c + [0, y, -0.102], (0.350, 0.062, 0.012), 0.002))
    return Union(k)


def cloth_load():
    c = PACK
    k = [H.bedroll(c + [0.0, 0.245, 0.010], 0.46, 0.078), H.bedroll(c + [-0.02, -0.335, 0.010], 0.42, 0.066)]
    k += [(Ball(c + [-0.150, 0.070, 0.0], (0.085, 0.120, 0.085)).disp(lambda P: S.drape(P, 9, (1, 1, 1), 0.02, 2), 0.012), 0.01)]
    return Union(k)


def metal_load():
    """What sticks out: an umbrella, a car's wing mirror, a radiator grille, a kettle, frame tubes."""
    c = PACK
    k = []
    for x in (0.165, -0.165):
        k += [Rod(c + [x, -0.40, 0.105], c + [x, 0.33, 0.105], 0.012, 0.003)]
    k += [Rod(c + [-0.165, 0.32, 0.105], c + [0.165, 0.32, 0.105], 0.012, 0.003), Rod(c + [-0.165, -0.28, 0.105], c + [0.165, -0.28, 0.105], 0.012, 0.003)]
    k += [Rod(c + [0.135, -0.02, 0.050], c + [0.185, 0.560, 0.030], 0.0075, 0.002), Rod(c + [0.150, 0.150, 0.045], c + [0.176, 0.440, 0.034], 0.026, 0.010, 0.012), (tube([c + [0.185, 0.555, 0.030], c + [0.190, 0.610, 0.030], c + [0.165, 0.630, 0.030], c + [0.145, 0.600, 0.030]], 0.009, n=8), 0.0)]
    m = c + [-0.190, 0.330, 0.030]
    k += [Rod(c + [-0.140, 0.10, 0.03], m, 0.009, 0.002), (Ball(m + [-0.03, 0.045, 0.0], (0.062, 0.045, 0.030), euler(0, 0, 14)), 0.006)]
    g = c + [0, -0.145, -0.118]
    for i in range(9):
        k.append(Box(g + [(i - 4) * 0.030, 0, 0], (0.007, 0.190, 0.016), 0.002))
    k += [Box(g + [0, 0.098, 0], (0.270, 0.016, 0.022), 0.003), Box(g + [0, -0.098, 0], (0.270, 0.016, 0.022), 0.003), Rod(g + [0, 0, 0.004], g + [0, 0, -0.018], 0.034, 0.004)]
    return Union(k)


def mirror():
    m = PACK + [-0.190, 0.330, 0.030] + np.array([-0.03, 0.045, 0.0])
    return Ball(m + [0, 0, 0.006], (0.052, 0.036, 0.0265), euler(0, 0, 14)).both(Half(m + [0, 0, 0.021], (0, 0, -1)))


def pan():
    c = np.array([0.235, 1.13, -0.30])
    k = [Rod(c + [0.0, 0, 0], c + [0.030, 0, 0], 0.082, 0.006).cut(Rod(c + [0.007, 0, 0], c + [0.05, 0, 0], 0.074, 0.004)), Rod(c + [0.016, 0.075, 0], c + [0.0, 0.215, 0], 0.0095, 0.003)]
    return Union(k, 0.003)


def cups():
    c = np.array([-0.240, 1.20, -0.30])
    k = [tube([c + [0.02, 0.09, 0], c + [0, 0.02, 0]], 0.003)]
    for i, (dy, dz) in enumerate(((0, 0.03), (-0.045, -0.025), (-0.09, 0.02))):
        q = c + [0, dy, dz]
        k += [Rod(q + [0, -0.028, 0], q + [0, 0.028, 0], 0.028, 0.004).cut(Rod(q + [0, -0.024, 0], q + [0, 0.05, 0], 0.024, 0.003)), Ring(q + [0, 0, 0.033], (1, 0, 0), 0.015, 0.0035)]
    return Union(k)


def club():
    """A length of pipe with a gear jammed on the end."""
    a = FIST
    k = [Rod(a + [0, 0, -0.26], a + [0, 0, 0.62], 0.0175, 0.002), Rod(a + [0, 0, 0.44], a + [0, 0, 0.475], 0.027, 0.003), Rod(a + [0, 0, 0.590], a + [0, 0, 0.625], 0.027, 0.003), Ring(a + [0, 0, -0.26], (0, 0, 1), 0.0185, 0.004)]
    g = a + [0, 0, 0.532]
    k.append(Rod(g - [0, 0, 0.034], g + [0, 0, 0.034], 0.078, 0.003))
    for i in range(12):
        t = i * math.pi / 6
        k.append(Box(g + [0.088 * math.cos(t), 0.088 * math.sin(t), 0], (0.030, 0.021, 0.064), 0.003, euler(0, 0, math.degrees(t))))
    m = Union(k)
    for i in range(5):
        t = i * 2 * math.pi / 5
        q = g + [0.048 * math.cos(t), 0.048 * math.sin(t), 0]
        m = m.cut(Rod(q - [0, 0, 0.06], q + [0, 0, 0.06], 0.0135, 0.002), 0.001)
    return m


def shin_guards():
    """Halves of drainpipe."""
    c = KNE + [0, -0.20, -0.012]
    k = [Rod(c + [0, -0.150, 0.012], c + [0, 0.150, 0.006], 0.096, 0.004).shell(-0.007, 0).both(Half(c + [0, 0, 0.030], (0, 0, -1)))]
    k += [Ring(c + [0, y, 0], (0, 1, 0), 0.092, 0.006, 2.0) for y in (0.10, -0.08)]
    return Union(k)


def parts():
    k = H.base({"trousers": M.cloth("3c3a33", var=0.6, fade="7b745f", dust=0.8), "glove": M.leather("4a3a28", dust=0.4, top=0), "boot": M.leather("35281c", dust=0.6)}, 0.65, ("trousers", "glove", "boot", "boot_hard"))
    k["trousers"].node = k["trousers"].node.grow(0.012)
    pd, pd_in = padding()
    rub, met, glass = H.gasmask(0.030, 1, x=0.040, r=0.036)
    arm = ["spine_03", "clavicle_l", "upperarm_l", "lowerarm_l"]
    wood = M.cloth("5a4630", var=0.7, fade="8e7550", rough=0.85, dust=0.5)
    steel = M.metal("5a564e", rough=0.45, dust=0.35)
    return list(k.values()) + [
        Part("coats", pd, patches, H.SP + ["pelvis", "apron_f", "apron_b", "clavicle_l", "clavicle_r"], 0.0070, 4000, detail=S.weave, soft=0.05, hide=False, drop=pd_in),
        Part("sleeves", big_sleeve(), patches, arm, 0.0065, 1500, mirror=True, detail=S.weave, soft=0.035),
        Part("rope", rope(), M.cloth("8a7a58", var=0.5, dust=0.3), H.SP + ["pelvis"], 0.0038, 1500, soft=0.04, hide=False),
        Part("sign", sign(), sign_paint, "spine_03", 0.0034, 620, hide=False, uv=1.4),
        Part("hubcaps", hubcaps(), rust("7d7c76", 0.5), ["upperarm_l", "upperarm_r"], 0.0038, 2300, soft=0.001, hide=False),
        Part("plates", plates(), rust("8f8a72", 0.7), ["apron_f", "apron_b"], 0.0030, 1900, soft=0.001, hide=False, uv=1.1),
        Part("head", H.skull_cap(), M.cloth("2a2620", var=0.3), ["neck_01", "Head"], 0.005, 450, soft=0.03),
        Part("mask", rub, M.leather("4a3724", dust=0.3), "Head", 0.0032, 1500, uv=1.4),
        Part("mask_metal", met, steel, "Head", 0.0026, 1300, hide=False),
        Part("lens", glass, M.metal("1a1c18", rough=0.1, edge="4a4c42", m=0.6, dust=0.1), "Head", 0.0024, 220, uv=1.2),
        Part("pot", pot(), rust("6c6d6a", 0.7), "Head", 0.0036, 1700, hide=False, uv=1.2),
        Part("crates", straw(), wood, "load", 0.0050, 900, hide=False, detail=lambda P: ridge(P, 40, 2, s=(0.1, 1, 1)) ** 3 * 0.002),
        Part("bedding", cloth_load(), M.cloth("5d5340", var=0.6, fade="94866a", dust=0.6), "load", 0.0058, 2000, detail=S.weave, hide=False),
        Part("junk", metal_load(), rust("5b6460", 0.7), "load", 0.0036, 3100, hide=False),
        Part("mirror", mirror(), M.metal("9fb0b6", rough=0.05, m=1.0, dust=0.05), "load", 0.003, 100, hide=False),
        Part("pan", pan(), rust("2b2a28", 0.5), "pan", 0.0034, 700, hide=False),
        Part("cups", cups(), rust("5c7480", 0.8), "cups", 0.0026, 900, hide=False),
        Part("club", club(), rust("4c4a46", 1.0, 0.2), "hand_r", 0.0034, 2100, hide=False, uv=1.2, ao=False),
        Part("shins", shin_guards(), rust("6b6256", 0.8), "calf_l", 0.0042, 600, mirror=True, hide=False),
    ]


# --- movement -------------------------------------------------------------------------------------------

SPR = {"load": (150, 11, 0.35), "pan": (55, 2.6, 1.0), "cups": (70, 2.4, 1.0), "apron_f": (80, 5, 0.6), "apron_b": (80, 5, 0.6)}
REST = ((0.30, -0.42, 0.85), (-0.35, -0.85, -0.30))


def body(p, drop=0.075):
    p.move("pelvis", (0, -drop, 0.0))
    p.turn("pelvis", x=5, y=-8)
    p.spread(H.SP, x=20, y=6)
    p.turn("Head", x=-14)


def skirt(p):
    a, b = 0.0, 0.0
    for s in "lr":
        d = p.G[p.i("pelvis")].T @ (p.at("calf_" + s) - p.at("thigh_" + s))
        q = math.degrees(math.atan2(d[2], -d[1]))
        a, b = max(a, q), min(b, q)
    p.turn("apron_f", x=-a * 0.8)
    p.turn("apron_b", x=-b * 0.8)


FL, FR = (0.185, 0.075), (-0.185, -0.090)


def idle(t, p):
    """Bent under it. Hitches the load up; it all rattles."""
    L = 4.4
    w = 2 * math.pi * t / L
    b = math.sin(2 * w)
    h = keys({0: 0, 2.4: 0, 2.62: -0.6, 2.80: 1, 3.05: 0.2, 3.3: 0}, L)(t)
    body(p, 0.075 + 0.008 * b - 0.045 * h)
    p.move("pelvis", (0.030 * math.sin(w), 0, 0))
    p.spread(H.SP, x=2 * b - 7 * h, z=3 * math.sin(w))
    p.turn("Head", y=keys({0: 0, 0.6: 0, 1.0: 28, 1.7: 25, 2.1: -10, 2.5: 0}, L)(t))
    H.feet(p, FL, FR, 20, -28)
    H.hold(p, (-0.330, -0.345 + 0.01 * b, 0.140), *REST, pole=(-1, -0.1, -0.6))
    H.free(p, "l", (0.180, 0.005 + 0.02 * h, 0.215), (-0.35, 0.90, -0.05), (0, 0.1, -1), 58, pole=(1, -0.9, 0))      # a fist on the pack strap
    skirt(p)


T_RUN = 0.62


def run(t, p):
    w, b = H.gait(t, p, T_RUN, lean=11, crouch=0.110, twist=12, high=0.72, bob=0.045, wide=0.130, head=-20, roll=10)
    sw = math.sin(w)
    H.hold(p, (-0.360, -0.190 + 0.03 * b, 0.110 - 0.12 * sw), (0.20, 0.70 + 0.1 * b, 0.68), (-0.10, -0.68, 0.72), pole=(-1, -0.4, -0.7))
    H.free(p, "l", (0.180, 0.010, 0.215), (-0.35, 0.90, -0.05), (0, 0.1, -1), 58, pole=(1, -0.9 + 0.2 * b, 0))
    skirt(p)


def brace(t, p):
    b = math.sin(2 * math.pi * t / 1.0)
    body(p, 0.12 + 0.01 * b)
    p.spread(H.SP, y=-20)
    p.turn("Head", y=20)
    H.feet(p, (0.190, 0.150), (-0.190, -0.200), 14, -40, pr=10)
    H.hold(p, (-0.330, 0.180 + 0.01 * b, -0.020), (-0.15, 0.72, -0.68), (0.05, 0.60, 0.75), pole=(-1, 0, -0.3))
    H.free(p, "l", (0.200, 0.0, 0.330), (-0.35, 0.90, 0.05), (0, 0.1, -1), 50, pole=(1, -0.9, 0))
    skirt(p)


def attack(t, p):
    """Round and down, with the load coming after. Lands at 0.44 s."""
    wd = keys({0: 0, 0.24: 1, 0.32: 1, 0.45: 0, 1.15: 0})(t)
    h = keys({0: 0, 0.32: 0, 0.44: 0.9, 0.54: 1, 0.74: 0.95, 1.15: 0})(t)
    body(p)
    p.move("pelvis", (0, 0.05 * wd - 0.13 * h, -0.09 * wd + 0.27 * h))
    p.turn("pelvis", y=-28 * wd + 34 * h, x=-6 * wd + 10 * h)
    p.spread(H.SP, y=-32 * wd + 36 * h, x=-22 * wd + 24 * h)
    p.turn("Head", y=48 * wd - 48 * h, x=12 * wd - 16 * h)
    go = keys({0: 0, 0.20: 0, 0.42: 1, 0.80: 1, 1.10: 0})(t)
    hop = keys({0: 0, 0.20: 0, 0.32: 1, 0.42: 0, 0.80: 0, 0.95: 0.6, 1.10: 0, 1.15: 0})(t)
    H.feet(p, (FL[0], FL[1] + 0.26 * go, 0.09 * hop), (FR[0], FR[1] + 0.05 * h, 0.02 * h), 14, -34 + 14 * h, pr=26 * h)
    r0 = np.array([-0.330, -0.345, 0.140])
    q = keys({0: r0, 0.24: [-0.330, 0.300, -0.180], 0.32: [-0.300, 0.340, -0.150], 0.38: [-0.260, 0.300, 0.240], 0.44: [-0.080, 0.000, 0.500], 0.52: [0.080, -0.330, 0.380], 0.72: [0.100, -0.350, 0.340], 1.15: r0})(t)
    pt = keys({0: REST[0], 0.24: [-0.1, 0.5, -0.85], 0.32: [0.0, 0.25, -0.95], 0.38: [-0.05, 0.95, 0.3], 0.44: [0.08, 0.05, 1.0], 0.52: [0.35, -0.72, 0.6], 0.72: [0.40, -0.75, 0.5], 1.15: REST[0]})(t)
    kn = keys({0: REST[1], 0.24: [0, 0.85, 0.5], 0.32: [0, 0.95, 0.25], 0.38: [0, -0.3, 0.95], 0.44: [0, -1, 0.05], 0.52: [0, -0.6, -0.75], 0.72: [0, -0.55, -0.8], 1.15: REST[1]})(t)
    H.hold(p, q, pt, kn, pole=(-1, -0.2, -0.3))
    H.free(p, "l", np.array([0.180, 0.005, 0.215]) + np.array([0.06, 0.05, 0.12]) * wd + np.array([0.12, -0.15, -0.20]) * h, (-0.35, 0.90, 0.1), (0, 0.1, -1), 50, pole=(1, -0.9, 0))
    skirt(p)


def hit(t, p):
    k = keys({0: 0, 0.08: 1, 0.22: 0.6, 0.42: 0.12, 0.55: 0})(t)
    late = keys({0: 0, 0.05: 0, 0.16: 1, 0.32: 0.3, 0.55: 0})(t)
    body(p)
    H.jolt(p, k * 0.7, late * 0.7)
    H.feet(p, FL, (FR[0], FR[1] - 0.08 * late, 0.03 * late), 20, -28)
    H.hold(p, (-0.330 - 0.05 * k, -0.345 + 0.12 * k, 0.140), *REST, pole=(-1, -0.1, -0.6))
    H.free(p, "l", (0.180, 0.005, 0.215), (-0.35, 0.90, -0.05), (0, 0.1, -1), 58, pole=(1, -0.9 + 0.4 * k, 0))
    skirt(p)


def death(t, p):
    H.fall_front(t, p, 1, (0.40, 0.26), (-0.46, 0.06), REST, lift=0.050)


def clips(sk):
    fall = {k: v for k, v in SPR.items() if k in ("load", "pan", "cups")}
    return [Clip("Packrat_Idle", sk, 4.4, idle, loop=True, springs=SPR), Clip("Packrat_Run", sk, T_RUN, run, loop=True, springs=SPR), Clip("Packrat_Brace", sk, 1.0, brace, loop=True, springs=SPR), Clip("Packrat_Attack", sk, 1.15, attack, springs=SPR),
            Clip("Packrat_HitReact", sk, 0.55, hit, springs=SPR), Clip("Packrat_Death", sk, 1.8, death, springs=fall)]
