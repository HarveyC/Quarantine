"""Colony Security: the cordon. Navy cloth under moulded off-white plate with a dull red stripe, a round
helmet and a dark face shield. The Fallen and the Sharpshooter wear what is left of it."""
import math

import numpy as np

import paint as M
import people as H
import soldier as S
import trooper as T
from build import Part
from people import ELB, HEAD, HIP, KNE, SHO, WRI
from runner import garment
from sdf import Ball, Box, Cone, F, Half, Plate, Ring, Rod, Union, euler, fbm, frame, mix, noise, norm, ridge, smooth, tube

skeleton = S.skeleton
NAVY, WHITE, RED = "20283a", "aaa79b", "76201a"
BACK, FRONT = -0.16, 0.16


def cloth(c):
    M.cloth(NAVY, var=0.4, fade="5c6675", dust=0.5, top=0.7)(c)


def armour(stripe=None, wear=0.7, col=WHITE, dust=0.3, blood=0.0):
    """White enamel over grey steel; `stripe(P)` 0..1 is where the red goes."""
    base = M.painted(col, wear=wear, steel="6f6c66", primer="4c4e50", rough=0.45, dust=dust)

    def f(c):
        base(c)
        if stripe is not None:
            on = np.clip(stripe(c.P), 0, 1) * smooth(0.30, 0.42, fbm(c.P, 26, 3, off=3) + 0.10) * (1 - 0.8 * smooth(0.4, 0.8, c.edge * wear))
            c.col = mix(c.col, M.rgb(RED) * (0.8 + 0.4 * fbm(c.P, 18, 3))[:, None], on * 0.95)
        c.col = mix(c.col, c.col * F([0.42, 0.37, 0.30]), smooth(0.50, 0.85, ridge(c.P, 6, 3, s=(1, 0.22, 1), off=8) * 0.6 + c.cavity * 0.6) * 0.55)
        if blood:
            c.col = mix(c.col, M.rgb("33100d"), smooth(0.60 - 0.2 * blood, 0.72, fbm(c.P, 9, 4, off=14)) * 0.85)
    return f


def band(x, w):
    e = 0.0012
    return lambda P: smooth(w + e, w - e, np.abs(P[:, 0] - x))


def cuirass(keep_extra=None):
    """One moulded shell, front and back, with a raised breast."""
    k = [Ball((0, 1.345, -0.010), (0.176, 0.190, 0.128)), (Ball((0, 1.385, 0.050), (0.132, 0.092, 0.082)), 0.03), (Ball((0, 1.380, -0.085), (0.120, 0.100, 0.066)), 0.03)]

    def lines(P):
        a = smooth(0.0045, 0.0015, np.abs(np.abs(P[:, 0]) - 0.104 + 0.18 * (P[:, 1] - 1.36))) + smooth(0.0045, 0.0015, np.abs(P[:, 1] - 1.292 - np.abs(P[:, 0]) * 0.28))
        return (-0.0042 * np.clip(a, 0, 1)).astype(F)

    def keep(P):
        low = 1.208 + 0.030 * smooth(0.02, 0.12, np.abs(P[:, 0])) - P[:, 1]
        neck = 0.098 - np.hypot(P[:, 0], P[:, 2] + 0.020 - 0.3 * np.maximum(1.50 - P[:, 1], 0)) + np.where(P[:, 1] < 1.43, -1, 0)
        arm = 0.104 - np.linalg.norm((np.abs(P * [1, 0, 0]) + P * [0, 1, 1] - F(SHO + [0.045, -0.02, 0])) * F([1, 0.88, 1]), axis=1)
        side = 0.010 - np.abs(P[:, 2] + 0.012) - np.where(np.abs(P[:, 0]) > 0.12, 0, 1)
        r = [low, neck, arm, side]
        if keep_extra is not None:
            r.append(keep_extra(P))
        return np.maximum.reduce(r).astype(F)
    return garment(Union(k, 0.03).disp(lines, 0.005), keep, 0.014)


def collar():
    """The rim the helmet turns on."""
    return Union([Ring((0, 1.522, -0.026), norm((0, 1, 0.22)), 0.092, 0.015, 1.8, (1.12, 1.08)), Ring((0, 1.548, -0.028), norm((0, 1, 0.22)), 0.082, 0.007, 1.4, (1.12, 1.08))])


def lames():
    """Black segments between breastplate and belt."""
    k = [Ring((0, 1.082 + 0.042 * i, -0.012), (0, 1, 0), 0.149 + 0.002 * i, 0.011, 2.3, (1.10, 0.84)) for i in range(4)]
    return Union(k)


def cap(n=3):
    """Overlapping shoulder shells."""
    k = []
    for i in range(n):
        r = 0.106 - 0.010 * i
        c = SHO + [0.000 + 0.050 * i, -0.004 - 0.012 * i, 0]
        s = Ball(c, (r * 0.86, r, r * 1.02)).shell(-0.008, 0).cut(Half(c + [0, -0.022 - 0.004 * i, 0], (0, 1, 0)), 0.004).cut(Half(c + [-0.052 + 0.03 * (i > 0), 0, 0], (1, 0.2, 0)), 0.004)
        k.append(s)
    return Union(k)


def forearm():
    a, b = ELB + [0.035, 0, 0], WRI + [-0.045, 0, 0]
    s = Cone(a, b, 0.069, 0.056, (1.0, 1.0)).shell(-0.008, 0).cut(Half((0, SHO[1] - 0.032, 0), (0, 1, 0)), 0.003)
    k = [s] + [Box(a * (1 - t) + b * t + [0, 0.062 - 0.012 * t, 0], (0.050, 0.012, 0.045), 0.005) for t in (0.30, 0.68)]
    return Union(k, 0.004)


def thigh():
    c = HIP + [0.030, -0.200, 0.112]
    return Plate([(-0.058, -0.095), (0.050, -0.095), (0.068, 0.070), (0.030, 0.100), (-0.050, 0.092)], 0.011, c, euler(3, 10, 0), e=0.003, rc=0.012, bend_x=0.115)


def shin():
    """Knee cup and shin in one."""
    k = [Ball(KNE + [0, 0.006, 0.030], (0.070, 0.076, 0.070)).shell(-0.009, 0).cut(Half(KNE + [0, 0, 0.040], (0, 0, 1)), 0.003)]
    c = KNE + [0, -0.185, 0.0]
    k += [Cone(c + [0, 0.115, 0.004], c + [0, -0.115, -0.010], 0.094, 0.080, (0.95, 1.0)).shell(-0.009, 0).cut(Half(c + [0, 0, 0.026], (0, 0, 1)), 0.003)]
    return Union(k)


def helmet():
    """A bowl with a flared guard over the neck and a hinge at each temple."""
    c = HEAD + [0, 0.030, -0.012]
    dome = Union([Ball(c, (0.133, 0.136, 0.152)), (Cone(c + [0, -0.02, -0.020], c + [0, -0.105, -0.040], 0.128, 0.146, (1.0, 1.02)), 0.02)], 0.02)
    dome = dome.cut(Box(HEAD + [0, -0.090, 0.130], (0.6, 0.206, 0.215), 0.030), 0.004).cut(Half(HEAD + [0, -0.080, -0.12], norm((0, 1, -0.2))), 0.003).cut(Union([Ball(c, (0.119, 0.122, 0.138)), Cone(c + [0, -0.02, -0.020], c + [0, -0.125, -0.040], 0.114, 0.132)]))
    k = [dome, (Box(c + [0, 0.129, -0.010], (0.046, 0.016, 0.092), 0.007), 0.010)]
    for s in (1, -1):
        k += [Rod(HEAD + [s * 0.118, 0.012, 0.018], HEAD + [s * 0.146, 0.012, 0.018], 0.026, 0.004), Rod(HEAD + [s * 0.140, 0.012, 0.018], HEAD + [s * 0.152, 0.012, 0.018], 0.013, 0.002, sides=6)]
    return Union(k)


def shield_shape():
    c = HEAD + [0, -0.012, 0.006]
    s = Ball(c, (0.139, 0.190, 0.156)).shell(-0.0055, 0)
    return s.cut(Half(HEAD + [0, 0, 0.022], (0, 0, 1)), 0.002).cut(Half(HEAD + [0, 0.052, 0], (0, -1, 0)), 0.002).cut(Half(HEAD + [0, -0.098, 0], norm((0, 1, 0.12))), 0.002)


def shield_rim():
    """What frames the glass."""
    s = Ball(HEAD + [0, -0.012, 0.006], (0.1415, 0.193, 0.1585)).shell(-0.011, 0)
    return s.cut(Half(HEAD + [0, 0, 0.018], (0, 0, 1))).cut(Half(HEAD + [0, 0.058, 0], (0, -1, 0))).cut(Half(HEAD + [0, -0.106, 0], norm((0, 1, 0.12)))).cut(Box(HEAD + [0, -0.021, 0.25], (0.235, 0.126, 0.44), 0.020), 0.002)


def glass(starred=0.0):
    """Smoked, nearly black, a pale band along the top; `starred` cracks it."""
    def f(c):
        P = c.P
        c.col = (M.rgb("12171d") * (0.8 + 0.5 * fbm(P, 20, 3))[:, None]).astype(F)
        c.col = mix(c.col, M.rgb("5e6c78"), smooth(HEAD[1] + 0.020, HEAD[1] + 0.052, P[:, 1]) * 0.5)
        c.rough[:] = 0.10
        dirt = smooth(0.5, 0.8, fbm(P, 12, 4, off=5))
        c.col = mix(c.col, M.rgb("4a453b"), dirt * 0.45)
        c.rough = mix(c.rough, 0.6, dirt)
        if starred:
            q = P - F(HEAD + [-0.045, -0.010, 0.13])
            a, r = np.arctan2(q[:, 1], q[:, 0]), np.hypot(q[:, 0], q[:, 1])
            ln = np.minimum(np.abs(np.sin(a * 4.5 + noise(P, 22) * 3)) * r, np.abs((r / 0.026 + noise(P, 30) * 0.8) % 1.0 - 0.5) * 0.03 + 0.001)
            on = smooth(0.0032, 0.0012, ln) * smooth(0.12, 0.03, r) * starred
            c.col = mix(c.col, M.rgb("b8c0c2"), on)
            c.rough = mix(c.rough, 0.7, on)
    return f


def respirator():
    k = [Ball(HEAD + [0, -0.055, 0.032], (0.078, 0.070, 0.088)), (Box(HEAD + [0, -0.086, 0.100], (0.070, 0.044, 0.044), 0.012, euler(14)), 0.015)]
    for s in (1, -1):
        a, d = HEAD + [s * 0.045, -0.090, 0.085], norm((s * 0.9, -0.25, 0.45))
        k += [Rod(a, a + d * 0.045, 0.027, 0.004)]
    return Union(k, 0.004)


def belt():
    k = [Ring((0, 1.012, -0.022), (0, 1, 0), 0.158, 0.012, 2.4, (1.14, 0.90)), Box((0, 1.012, 0.126), (0.070, 0.050, 0.022), 0.005, ch=0.006)]
    for x, z, ry in ((0.105, 0.098, 40), (-0.105, 0.098, -40), (0.178, 0.010, 84), (-0.095, -0.148, 205), (0.0, -0.165, 180), (0.095, -0.148, 155)):
        Rr = euler(0, ry, 0)
        k += [Box((x, 0.985, z), (0.064, 0.088, 0.036), 0.007, Rr), Box(np.array([x, 1.018, z]) + Rr @ np.array([0, 0, 0.005]), (0.068, 0.034, 0.038), 0.006, Rr)]
    return Union(k)


def head():
    """What the mask was hiding: no lips, one eye, the skin gone tight on the skull."""
    c = HEAD
    k = [Ball(c + [0, 0.018, -0.008], (0.090, 0.108, 0.112)), (Ball(c + [0, -0.045, 0.046], (0.054, 0.052, 0.050)), 0.03)]
    for s in (1, -1):
        k += [(Cone(c + [s * 0.066, -0.014, 0.058], c + [s * 0.034, -0.032, 0.098], 0.020, 0.014), 0.018), (Cone(c + [s * 0.056, 0.026, 0.084], c + [s * 0.008, 0.012, 0.106], 0.014, 0.013), 0.014)]
        k += [(Cone(c + [s * 0.052, -0.060, 0.010], c + [s * 0.030, -0.103, 0.060], 0.016, 0.014), 0.02)]
    k += [(Ball(c + [0, -0.105, 0.066], (0.030, 0.018, 0.022)), 0.02), (Cone(c + [0, -0.07, -0.02], (0, 1.50, -0.035), 0.058, 0.062), 0.03)]
    h = Union(k, 0.03)
    for s in (1, -1):
        h = h.cut(Ball(c + [s * 0.034, -0.004, 0.104], (0.022, 0.017, 0.026), euler(0, 0, s * 12)), 0.006).cut(Ball(c + [s * 0.007, -0.034, 0.118], (0.005, 0.012, 0.014)), 0.003)
    return h.cut(Ball(c + [0, -0.074, 0.100], (0.034, 0.015, 0.040)), 0.004)


def teeth():
    k = []
    for s in (1, -1):
        for i in range(4):
            x = s * (0.0045 + 0.0085 * i)
            z = 0.099 - 0.020 * (i / 3) ** 2
            k += [Cone(HEAD + [x, -0.059, z], HEAD + [x, -0.071, z + 0.001], 0.0048, 0.0032), Cone(HEAD + [x, -0.090, z - 0.002], HEAD + [x, -0.077, z], 0.0046, 0.0030)]
    return Union(k)


def eye(s=1, r=0.0105):
    return Ball(HEAD + [s * 0.034, -0.004, 0.090], r)


def kit(tris=0.62, stripe=0.045, slim=False):
    """The whole uniform by part name."""
    k = H.base({"trousers": cloth, "jacket": cloth, "sleeve": cloth, "glove": M.leather("1d1d1f", dust=0.3, top=0), "boot": M.leather("1c1b1c", dust=0.35)}, tris, slim=slim)
    cu, cu_in = cuirass()
    black = M.rubber("1d1f22", rough=0.65, dust=0.3)
    pl = armour()
    for p in (
        Part("cuirass", cu, armour(lambda P: band(stripe + 0.02, 0.0135)(P) + band(stripe - 0.008, 0.004)(P)), "spine_03", 0.0042, 2600, uv=1.2, drop=cu_in),
        Part("lames", lames(), black, ["pelvis", "spine_01", "spine_02"], 0.0040, 900, soft=0.04),
        Part("collar", collar(), black, ["spine_03", "neck_01"], 0.0038, 600, soft=0.02),
        Part("cap", cap(), armour(lambda P: smooth(0.012, 0.010, np.abs(np.abs(P[:, 0]) - SHO[0] - 0.088))), "upperarm_l", 0.0036, 1200, mirror=True, uv=1.1),
        Part("forearm", forearm(), pl, "lowerarm_l", 0.0036, 760, mirror=True),
        Part("thigh", thigh(), pl, "thigh_l", 0.0036, 420, mirror=True),
        Part("shin", shin(), pl, "calf_l", 0.0038, 900, mirror=True),
        Part("belt", belt(), M.leather("232021", dust=0.4), "pelvis", 0.0036, 1700, hide=False),
        Part("head", H.skull_cap(), M.cloth("18191c", var=0.3), ["neck_01", "Head"], 0.005, 450, soft=0.03),
        Part("respirator", respirator(), M.rubber("222427", rough=0.55, dust=0.2), "Head", 0.0030, 1200, uv=1.3),
        Part("helmet", helmet(), armour(lambda P: band(0, 0.017)(P) * smooth(HEAD[1] + 0.04, HEAD[1] + 0.05, P[:, 1])), "Head", 0.0034, 2300, uv=1.35),
        Part("shield", shield_shape(), glass(), "Head", 0.0030, 700, uv=1.2, hide=False),
        Part("shield_rim", shield_rim(), black, "Head", 0.0032, 900, hide=False),
    ):
        k[p.name] = p
    return k


def bloom(points, seed=0, shelves=(), sacs=()):
    """A fungus breaking out of the armour: tissue, bracket shelves and lit sacs."""
    from runner import shelf
    k = [S.tumour([p for p, _ in points], [r for _, r in points], seed)]
    k += [shelf(*s) for s in shelves]
    return Union(k, 0.006), Union([Ball(p, r) for p, r in sacs]) if sacs else None
