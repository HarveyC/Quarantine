"""The Lurker: it went into the walls and the walls grew onto it. Six arms' worth of limbs, not all
of them its own, a body gone flat from years behind the plasterboard, and a back still wearing the
room it came out of: plaster, a few green tiles, a strip of lath. No eyes. It never needed them."""
import math

import numpy as np

import paint as M
from anim import Clip, keys
from build import Part
from crawler import SPINE, Crawler, Gait
from infected import clumps, near, sac_balls, shelf, skin_detail
from sdf import Ball, Box, Cone, F, Plate, Union, cells, curve, euler, fbm, frame, noise, norm, ridge, smooth, tube

B = Crawler([(0, 0.40, -0.44), (0, 0.46, -0.27), (0, 0.50, -0.06), (0, 0.51, 0.16), (0, 0.53, 0.34), (0, 0.55, 0.47)],
            [((0.150, 0.49, 0.24), (0.400, 0.70, 0.46), (0.500, 0.055, 0.70)), ((0.165, 0.46, 0.02), (0.480, 0.72, 0.06), (0.640, 0.055, 0.10)), ((0.115, 0.40, -0.40), (0.380, 0.66, -0.52), (0.520, 0.055, -0.80))],
            girth=[1.12, 0.95, 1.25], on=["spine_03", "spine_02", "pelvis"],
            lean={(0, "r"): (0.04, 0, -0.13), (1, "l"): (0.02, 0, -0.08), (2, "l"): (-0.05, 0, 0.12)})
skeleton = B.skeleton
HAND = [1.25, 1.0, 1.15]


def trunk():
    """A ribcage pressed flat, a waist you could close a hand round, hips."""
    k = [Ball((0, 0.485, 0.10), (0.165, 0.092, 0.215)), (Ball((0, 0.505, 0.22), (0.170, 0.075, 0.110)), 0.05), (Cone(B["pelvis"], (0, 0.47, -0.06), 0.062, 0.070, (1.25, 0.8)), 0.07), (Ball(B["pelvis"] + [0, 0.005, 0.02], (0.118, 0.068, 0.105)), 0.05)]
    for i, s in B.pairs():
        a, b, _ = B.leg[i, s]
        x = 1 if s == "l" else -1
        k += [(Ball(a, (0.062, 0.058, 0.062)), 0.05), (Cone(a + [0, 0.03, 0], [x * 0.045, 0.575 if i < 2 else 0.475, a[2] - 0.05], 0.038, 0.026), 0.04), (Cone(a - [0, 0.02, 0], [x * 0.06, 0.425 if i < 2 else 0.365, a[2] - 0.04], 0.036, 0.018), 0.04)]
    k += [(Cone((0, 0.515, 0.26), (0, 0.55, 0.42), 0.058, 0.050), 0.05)]
    sp = [(0, 0.460, -0.52), (0, 0.515, -0.36), (0, 0.555, -0.17), (0, 0.590, 0.03), (0, 0.590, 0.22), (0, 0.605, 0.40)]
    B.spine_line = [np.array(p) for p in sp]
    for i, p in enumerate(curve(sp, 16)):
        k += [(Ball(p, (0.015, 0.024, 0.016), euler(-14)), 0.016)]

    def rib(P):
        q = np.cos((P[:, 2] + np.abs(P[:, 0]) * 0.4 - (P[:, 1] - 0.5) * 0.5) * 2 * math.pi / 0.046)
        m = smooth(0.03, 0.09, np.abs(P[:, 0])) * smooth(-0.13, -0.07, P[:, 2]) * smooth(0.28, 0.20, P[:, 2]) * smooth(0.56, 0.50, P[:, 1])
        return ((0.5 + 0.5 * q) ** 1.5 - 0.5) * 0.015 * m
    return Union(k, 0.05).disp(rib, 0.012)


TRUNK = trunk()
HR = euler(-6)


def at(*p):
    return B["Head"] + HR @ np.array(p, float)


GRIN = [at(0.092, 0.012, 0.010), at(0.080, -0.010, 0.070), at(0.044, -0.024, 0.128), at(0, -0.028, 0.146), at(-0.044, -0.024, 0.128), at(-0.080, -0.010, 0.070), at(-0.092, 0.012, 0.010)]


def head():
    """A skull like a worn stone, open from ear to ear."""
    k = [Ball(at(0, 0.030, 0.035), (0.088, 0.066, 0.118), HR), (Ball(at(0, -0.022, 0.070), (0.066, 0.042, 0.078), HR), 0.03), (Cone(B["neck_01"], at(0, 0, -0.02), 0.055, 0.058), 0.05)]
    for x in (1, -1):
        k += [(Cone(at(x * 0.080, 0.010, 0.01), at(x * 0.055, -0.045, 0.085), 0.018, 0.016), 0.02), (Ball(at(x * 0.040, 0.052, 0.105), (0.026, 0.010, 0.020), HR @ euler(20, 0, x * -10)), 0.02)]
    h = Union(k, 0.03)
    for x in (1, -1):       # where eyes would be: skin sunk over nothing
        h = h.cut(Ball(at(x * 0.040, 0.030, 0.138), (0.020, 0.013, 0.012), HR), 0.014).cut(Ball(at(x * 0.009, 0.006, 0.156), (0.005, 0.011, 0.012), HR), 0.004)
    return h.cut(tube(GRIN, [0.012, 0.022, 0.030, 0.033, 0.030, 0.022, 0.012], n=18, flat=(1, 1)), 0.008)


def teeth():
    k = []
    for j, p in enumerate(curve(GRIN[1:-1], 17)):
        c = np.array(at(0, -0.02, 0.02))
        o = norm((p - c) * [1, 0, 1])
        L = 0.021 + 0.010 * ((j * 7) % 5) / 4
        k += [Cone(p + HR @ np.array([0, 0.027, 0]) - o * 0.010, p + HR @ np.array([0, 0.027 - L, 0]) - o * 0.004, 0.0062, 0.0012, z=o)]
        if j % 2 or j in (4, 12):
            k += [Cone(p + HR @ np.array([0.004, -0.029, 0]) - o * 0.012, p + HR @ np.array([0.004, -0.029 + L * 0.9, 0]) - o * 0.006, 0.0060, 0.0012, z=o)]
    return Union(k)


def shell():
    """The wall on its back: slabs of plaster that have cracked to let it bend."""
    k = []
    for (x, y, z), (rx, ry, rz), (w, d), sd in (((0.055, 0.612, 0.13), (6, 12, -14), (0.20, 0.24), 1), ((-0.100, 0.592, 0.05), (4, -8, 20), (0.17, 0.27), 2), ((0.080, 0.580, -0.11), (-6, -14, -16), (0.18, 0.18), 3), ((-0.055, 0.545, -0.23), (-16, 9, 12), (0.17, 0.19), 4), ((0.055, 0.508, -0.37), (-24, 16, -14), (0.15, 0.17), 5), ((-0.115, 0.600, 0.25), (12, 20, 22), (0.13, 0.12), 6)):
        r = np.random.default_rng(sd)
        n = 7
        an = np.sort((np.arange(n) + r.uniform(-0.3, 0.3, n)) / n * 2 * math.pi)
        poly = [(math.cos(a) * w * 0.72 * r.uniform(0.82, 1.15), math.sin(a) * d * 0.66 * r.uniform(0.82, 1.15)) for a in an]
        R = euler(rx, ry, rz) @ np.stack([(1, 0, 0), (0, 0, -1), (0, 1, 0)], 1).astype(float)
        k.append(Plate(poly, 0.036, (x, y, z), R, e=0.003))
    return Union(k).disp(lambda P: -smooth(0.6, 0.85, fbm(P, 24, 3, off=3)) * 0.007 - (cells(P, 30)[2] - 0.5) * 0.002, 0.008)


def plaster(c):
    """Old gypsum: chalk white where it broke, two coats of paint on the face of it."""
    P = c.P
    n = fbm(P, 14, 4)
    c.col = (M.rgb("9c968a") * (0.75 + 0.4 * n)[:, None]).astype(F)
    face = smooth(0.55, 0.8, c.N[:, 1]) * smooth(0.40, 0.50, fbm(P, 9, 4, off=21) + 0.06)
    coat = M.mix(M.rgb("5f7468") * (0.8 + 0.4 * n)[:, None], M.rgb("8a7f62") * (0.8 + 0.4 * n)[:, None], smooth(0.52, 0.55, fbm(P, 7, 4, off=2)))
    c.col = M.mix(c.col, coat, face)
    crack = smooth(0.945, 0.985, ridge(P, 11, 3, off=5))
    c.col = M.mix(c.col, M.rgb("1d1b18"), crack * 0.85)
    c.col = M.mix(c.col, M.rgb("4a3b28"), smooth(0.5, 0.75, fbm(P, 6, 4, s=(1, 1, 0.4), off=11)) * 0.55)     # damp
    c.rough = (0.92 - 0.2 * face).astype(F)
    M.finish(c, 0.15)


def tiles():
    """A few of them held on."""
    k = []
    base = np.array([0.050, 0.637, 0.135])
    R = euler(6, 12, -14)
    for i, j, tilt in ((0, 0, 0), (1, 0, 0), (0, 1, 0), (1, 1, 3), (0, 2, 0), (2, 0, 7)):
        k.append(Box(base + R @ np.array([(i - 0.6) * 0.066, 0.002 * i, (j - 0.9) * 0.066]), (0.061, 0.009, 0.061), 0.002, R @ euler(tilt, 0, tilt)))
    base, R = np.array([-0.060, 0.567, -0.245]), euler(-16, 9, 12)
    for i, j in ((0, 0), (1, 0), (0, 1)):
        k.append(Box(base + R @ np.array([(i - 0.5) * 0.066, 0, (j - 0.4) * 0.066]), (0.061, 0.009, 0.061), 0.002, R))
    return Union(k)


def tile_paint(c):
    n = fbm(c.P, 12, 4)
    c.col = (M.rgb("4d6f61") * (0.8 + 0.4 * n)[:, None]).astype(F)
    c.col = M.mix(c.col, M.rgb("b9b4a4"), smooth(0.35, 0.8, c.edge * (0.6 + n)))
    c.col = M.mix(c.col, M.rgb("23211d"), smooth(0.95, 0.985, ridge(c.P, 16, 2, off=3)))
    c.rough = (0.22 + 0.4 * n).astype(F)
    M.finish(c, 0.25)


def laths():
    k = []
    for a, b in (((-0.17, 0.585, 0.20), (-0.10, 0.635, -0.14)), ((-0.135, 0.605, 0.28), (-0.06, 0.640, -0.02)), ((0.150, 0.590, -0.02), (0.075, 0.560, -0.33)), ((0.10, 0.535, -0.24), (0.075, 0.485, -0.52))):
        a, b = np.array(a), np.array(b)
        k.append(Box((a + b) / 2, (0.030, np.linalg.norm(b - a), 0.008), 0.0015, frame(b - a, (0, 1, 0))))
    return Union(k).disp(lambda P: -smooth(0.6, 0.8, fbm(P, 40, 2)) * 0.003, 0.003)


def wood(c):
    n = fbm(c.P, 60, 3, s=(1, 1, 0.12))
    c.col = (M.rgb("6b5234") * (0.55 + 0.9 * n)[:, None]).astype(F)
    c.rough[:] = 0.85
    M.finish(c, 0.3)


def bloom():
    sp = B.spine_line
    k = [(tube([p + [0, 0.004, 0] for p in sp[:5]], [0.012, 0.022, 0.028, 0.030, 0.020], n=14), 0.02), clumps([((0.10, 0.575, 0.28), 0.040), ((-0.02, 0.600, -0.10), 0.040), ((0.02, 0.545, -0.30), 0.036), ((-0.13, 0.565, -0.10), 0.034)])]
    for c, o, r in (((0.135, 0.575, 0.24), (1, 0.4, 0.4), 0.060), ((-0.15, 0.555, -0.10), (-1, 0.3, -0.2), 0.062), ((0.13, 0.545, -0.22), (1, 0.3, -0.4), 0.055), ((-0.09, 0.485, -0.42), (-0.7, 0.3, -1), 0.055)):
        k.append((shelf(c, (0, 1, 0.1), o, r, 0.009), 0.012))
    return Union(k, 0.015)


def lights():
    return sac_balls([((0.012, 0.628, 0.02), 0.017), ((-0.018, 0.612, -0.115), 0.021), ((0.020, 0.600, -0.09), 0.013), ((0.015, 0.572, -0.29), 0.018), ((0.105, 0.605, 0.285), 0.019), ((0.075, 0.610, 0.29), 0.012), ((-0.145, 0.590, -0.10), 0.016), ((0.0, 0.525, -0.435), 0.014), ((-0.03, 0.628, 0.16), 0.012)])


def parts():
    mid = ["pelvis"] + SPINE + ["neck_01"]
    limb = lambda P: smooth(0.30, 0.10, P[:, 1]) * 0.95
    skin = M.flesh("847f74", bruise="54474f", limb=limb, bloom=near(B.spine_line[1:5], 0.12, 0.045), wet=0.2)
    out = [
        Part("torso", TRUNK, skin, mid, 0.005, 4000, detail=skin_detail, soft=0.05),
        Part("head", head(), M.flesh("8d867a", bruise="54474f", wet=0.35), ["neck_01", "Head"], 0.0035, 2400, detail=skin_detail, uv=1.6, soft=0.03),
        Part("teeth", teeth(), M.bone("b3a583", "4a3a26"), "Head", 0.002, 900, uv=1.4),
        Part("gullet", Ball(at(0, -0.014, 0.062), (0.066, 0.030, 0.060), HR), M.glowing("56cdb6", 1, 0.55), "Head", 0.004, 260, hide=False),
        Part("shell", shell(), plaster, mid, 0.0045, 2200, soft=0.03, detail=lambda P: (fbm(P, 140, 3) - 0.5) * 0.003, uv=1.2),
        Part("tiles", tiles(), tile_paint, ["pelvis"] + SPINE, 0.0035, 700, soft=0.01, uv=1.2),
        Part("laths", laths(), wood, ["pelvis"] + SPINE, 0.0035, 360, soft=0.02),
        Part("bloom", bloom(), M.growth(), mid, 0.0045, 3000, soft=0.03),
        Part("lights", lights(), M.sac(), mid, 0.004, 600, uv=0.7, soft=0.02),
    ]
    for i, s in B.pairs():
        out += [Part("arm%d_%s" % (i, s), B.arm(i, s, HAND[i]), skin, B.bones(i, s), 0.0045, 2400, detail=skin_detail, soft=0.02, hide=False),
                Part("nails%d_%s" % (i, s), B.nails(i, s, HAND[i]), M.bone("5f5444", "1a1612"), "Foot%d_%s" % (i, s), 0.0025, 380)]
    return out


# --- movement ------------------------------------------------------------------------------------

G = Gait(B, pole=(0.55, 1.0, 0), radii={"pelvis": 0.07, "spine_02": 0.09, "spine_03": 0.09, "Head": 0.08})
SPR = {}


def idle(t, p):
    L = 3.6
    w = 2 * math.pi * t / L
    p.move("pelvis", (0.03 * math.sin(w), 0.014 * math.sin(2 * w), 0.02 * math.cos(w)))
    p.turn("pelvis", y=5 * math.sin(w), z=3 * math.cos(w))
    p.spread(SPINE, y=-10 * math.sin(w - 0.5), x=3 * math.sin(2 * w))
    look = keys({0: 0, 0.5: 0, 0.62: 38, 1.3: 40, 1.4: -10, 2.1: -14, 2.2: -46, 2.9: -44, 3.05: 0}, L)(t)
    p.turn("neck_01", y=look * 0.4)
    p.turn("Head", y=look * 0.4, z=look * 1.3, x=-8)
    feel = keys({0: 0, 1.45: 0, 1.65: 1, 1.8: 0.5, 1.95: 1, 2.15: 0}, L)(t)
    for i, s in B.pairs():
        q = G.home[i, s].copy()
        if (i, s) == (0, "l"):       # one hand patting the ground ahead
            q += [-0.08 * feel, 0.12 * feel, 0.10 * feel]
        G.step(p, i, s, q, pitch=-20 * feel if (i, s) == (0, "l") else 0)


T_RUN = 0.40


def run(t, p):
    G.run(t, p, T_RUN, reach=0.62, duty=0.36, lift=0.13, low=0.02, bob=0.018, sway=8)
    p.turn("Head", x=-10)


def brace(t, p):
    """Flat to the floor, hips up, everything under it loaded."""
    w = 2 * math.pi * t
    p.move("pelvis", (0.012 * math.sin(w), -0.08, -0.07))
    p.turn("pelvis", x=9)
    p.spread(SPINE, x=8, y=5 * math.sin(w))
    p.turn("Head", x=-26, z=16 * math.sin(w))
    G.stand(p)


def attack(t, p):
    """Rears onto the back four and comes down with the front two, mouth first."""
    up = keys({0: 0, 0.20: 1, 0.27: 0.95, 0.36: 0, 0.9: 0})(t)
    hit = keys({0: 0, 0.26: 0, 0.36: 1, 0.55: 0.9, 0.9: 0})(t)
    p.move("pelvis", (0, 0.05 * up - 0.03 * hit, -0.06 * up + 0.20 * hit))
    p.turn("pelvis", x=-30 * up + 6 * hit)
    p.spread(SPINE, x=-44 * up + 16 * hit)
    p.turn("neck_01", x=26 * up - 6 * hit)
    p.turn("Head", x=16 * up - 24 * hit, z=20 * hit)
    ch = p.at("spine_03")
    for i, s in B.pairs():
        x = 1 if s == "l" else -1
        if i:
            G.step(p, i, s, G.home[i, s] + [0, 0, 0.06 * hit * (i == 1)])
            continue
        h = G.home[0, s]
        q = keys({0: h, 0.10: ch + [x * 0.52, -0.05, 0.36], 0.21: ch + [x * 0.42, 0.50, 0.20], 0.28: ch + [x * 0.28, 0.52, 0.42], 0.36: np.array([x * 0.14, 0.42, 1.02]), 0.44: np.array([x * 0.08, 0.16, 0.92]), 0.58: np.array([x * 0.14, 0.10, 0.80]), 0.9: h})(t - (0.025 if s == "l" else 0))
        G.step(p, 0, s, q, pitch=keys({0: 0, 0.2: -80, 0.28: -100, 0.36: 10, 0.45: 50, 0.6: 20, 0.9: 0})(t), pole=(0.8, 0.8, -0.3))


def leap(t, p):
    k = keys({0: 0, 0.10: 0.6, 0.18: 1, 0.45: 0.8, 0.7: 0.2})(t)
    p.move("pelvis", (0, 0.06 * k, 0))
    p.turn("pelvis", x=-10 * k)
    p.spread(SPINE, x=-20 * k)
    p.turn("Head", x=-6 * k)
    c = p.at("spine_02")
    for i, s in B.pairs():
        h = G.home[i, s]
        far = np.array([h[0] * (1.05 if i else 0.75), c[1] + (0.12, 0.0, -0.12)[i], c[2] + (0.86, 0.1, -0.82)[i]])
        G.step(p, i, s, h * (1 - k) + far * k, pitch=(-50, 10, 60)[i] * k)


def hit(t, p):
    G.flinch(t, p)


def death(t, p):
    G.flip(t, p, {"pelvis": 0.075, "spine_02": 0.13, "spine_03": 0.13, "Head": 0.095}, land=0.48, end=1.4)


def clips(sk):
    return [Clip("Lurker_Idle", sk, 3.6, idle, loop=True), Clip("Lurker_Run", sk, T_RUN, run, loop=True), Clip("Lurker_Brace", sk, 1.0, brace, loop=True), Clip("Lurker_Attack", sk, 0.9, attack),
            Clip("Lurker_Jump", sk, 0.7, leap), Clip("Lurker_HitReact", sk, 0.45, hit), Clip("Lurker_Death", sk, 1.6, death)]
