"""The Broodling: all it is, is a bladder of spores with enough legs to carry it to you. The front
half is hard and black and mostly jaw; the back half is stretched so thin you can see it working."""
import math

import numpy as np

import paint as M
from anim import Clip, keys
from build import Part
from crawler import SPINE, Crawler, Gait
from infected import membrane, sac_balls, skin_detail, spikes
from sdf import Ball, Cone, F, Union, euler, fbm, frame, noise, norm, ridge, smooth, tube

SIZE = 1024
B = Crawler([(0, 0.235, -0.10), (0, 0.240, -0.02), (0, 0.240, 0.05), (0, 0.235, 0.11), (0, 0.225, 0.17), (0, 0.215, 0.21)],
            [((0.055, 0.225, 0.13), (0.170, 0.380, 0.24), (0.250, 0.02, 0.36)), ((0.065, 0.220, 0.06), (0.225, 0.400, 0.08), (0.340, 0.02, 0.10)), ((0.055, 0.225, -0.01), (0.200, 0.400, -0.12), (0.300, 0.02, -0.24))],
            girth=[0.75, 0.75, 0.85], on=["spine_03", "spine_02", "spine_01"], lean={(0, "r"): (0.02, 0, -0.05), (1, "l"): (0.01, 0, -0.04), (2, "r"): (-0.02, 0, 0.05)})
AB = np.array([0, 0.300, -0.265])


def skeleton():
    sk = B.skeleton()
    sk.add("sac", "pelvis", (0, 0.245, -0.12), frame((0, 0.35, -1)), tail=AB + [0, 0.04, -0.12])
    for k, d in SWELL.items():
        sk.add(k, "sac", AB, frame(d), tail=AB + norm(d) * 0.1)
    for s, x in (("l", 1), ("r", -1)):
        sk.add("fang_" + s, "Head", B["Head"] + [x * 0.036, -0.012, 0.045], frame((x * 0.1, -0.1, 1)), tail=B["Head"] + [x * 0.01, -0.03, 0.14])
    return sk


SWELL = {"sac_t": (0, 1, -0.2), "sac_b": (0, -1, -0.2), "sac_l": (1, 0.1, 0), "sac_r": (-1, 0.1, 0), "sac_e": (0, 0.2, -1)}


def sack():
    k = [Ball(AB, (0.165, 0.150, 0.195), euler(18)), (Ball(AB + [0.05, 0.055, -0.06], (0.105, 0.095, 0.115)), 0.04), (Ball(AB + [-0.065, -0.005, -0.09], (0.095, 0.095, 0.095)), 0.04), (Cone((0, 0.24, -0.11), AB, 0.036, 0.09), 0.05)]
    return Union(k, 0.04).disp(lambda P: (fbm(P, 16, 3) - 0.5) * 0.022, 0.012)


def seams(P):
    """Bands of hide run round it like the staves of a barrel."""
    q = P - F(AB)
    a = np.arctan2(q[:, 0], q[:, 1])
    band = smooth(0.80, 0.94, np.abs(np.cos(a * 3 + noise(P, 9) * 1.4)))
    return band * 0.9 + smooth(-0.18, -0.08, P[:, 2]) * 1.2


def fore():
    """The hard half: a shield over the shoulders, ridged like a beetle's."""
    k = [Ball((0, 0.235, 0.05), (0.078, 0.055, 0.110)), (Ball((0, 0.265, 0.085), (0.086, 0.040, 0.085), euler(10)), 0.02), (Cone((0, 0.24, -0.02), (0, 0.24, -0.12), 0.045, 0.032), 0.03)]
    for i in range(3):
        k.append((Ball((0, 0.268 - 0.006 * i, 0.010 - 0.045 * i), (0.070 - 0.012 * i, 0.028, 0.030), euler(-18)), 0.006))
    for i, s in B.pairs():
        k.append((Ball(B.leg[i, s][0], 0.030), 0.015))
    return Union(k, 0.02)


HR = euler(10)


def at(*p):
    return B["Head"] + HR @ np.array(p, float)


def head():
    k = [Ball(at(0, 0.010, 0.000), (0.060, 0.044, 0.066), HR), (Ball(at(0, 0.030, 0.030), (0.052, 0.022, 0.050), HR), 0.012), (Cone(B["neck_01"], at(0, 0, -0.02), 0.045, 0.042), 0.02)]
    for x in (1, -1):
        k += [(Cone(at(x * 0.040, 0.034, 0.020), at(x * 0.026, 0.022, 0.078), 0.013, 0.007), 0.010)]
    h = Union(k, 0.02)
    for x in (1, -1):
        h = h.cut(Ball(at(x * 0.038, 0.012, 0.050), 0.0125), 0.003).cut(Ball(at(x * 0.050, 0.014, 0.022), 0.008), 0.003)
    return h.cut(Ball(at(0, -0.026, 0.050), (0.030, 0.016, 0.036), HR), 0.006)


def fang(s):
    x = 1 if s == "l" else -1
    k = [tube([at(x * 0.034, -0.014, 0.030), at(x * 0.062, -0.026, 0.072), at(x * 0.050, -0.040, 0.118), at(x * 0.010, -0.044, 0.136)], [0.013, 0.013, 0.009, 0.0012], n=10, k=0.003)]
    k += [Cone(at(x * 0.056, -0.032, 0.090 + 0.012 * i), at(x * 0.040, -0.036, 0.098 + 0.012 * i), 0.0045, 0.0008) for i in range(3)]
    return Union(k)


def chitin(c):
    n = fbm(c.P, 30, 4)
    c.col = (M.rgb("2b2624") * (0.6 + 0.8 * n)[:, None]).astype(F)
    c.col = M.mix(c.col, M.rgb("7c6a52"), smooth(0.3, 0.85, c.edge * (0.5 + n)) * 0.8)
    c.col = M.mix(c.col, M.rgb("8a7a60"), smooth(0.10, 0.02, c.P[:, 1]) * 0.5)
    c.rough = (0.28 + 0.3 * n).astype(F)
    M.finish(c, 0.3, top=0.12)


def parts():
    mid = ["pelvis"] + SPINE
    sac_b = ["pelvis", "sac"] + list(SWELL)
    r = np.random.default_rng(4)
    spores = []
    s = sack()
    for i in range(15):
        d = norm(r.normal(size=3) * [1, 0.9, 1] + [0, 0.15, -0.25])
        p = AB + d * 0.13
        for _ in range(5):
            p = p - d * float(s.d(p.astype(F)[None])[0])
        spores.append((p, r.uniform(0.010, 0.024), d))
    det = lambda P: skin_detail(P * 1.5)
    out = [
        Part("sac", s, membrane("2f9c87", "6b4a3c", glow=0.8, seams=seams), sac_b, 0.0045, 3000, soft=0.07, uv=1.1, detail=lambda P: smooth(0.86, 0.97, ridge(P, 26, 3, off=8)) * 0.003),
        Part("spores", sac_balls(spores), M.sac(), sac_b, 0.0035, 1300, uv=0.8, soft=0.07),
        Part("fore", fore(), chitin, mid, 0.0032, 2400, soft=0.02, uv=1.5, detail=det),
        Part("head", head(), chitin, "Head", 0.0025, 1700, uv=1.8, detail=det),
        Part("eyes", Union([Ball(at(x * 0.037, 0.012, 0.047), 0.0112) for x in (1, -1)] + [Ball(at(x * 0.049, 0.014, 0.021), 0.0070) for x in (1, -1)]), M.glowing("a8ffe9", 1, 1.0), "Head", 0.002, 260, hide=False),
        Part("spines", spikes([((0.03 * (-1) ** i, 0.292 - 0.004 * i, 0.10 - 0.036 * i), (0.35 * (-1) ** i, 1, -0.7), 0.055 + 0.012 * (i % 2), 0.008) for i in range(5)]), M.bone("a28d68", "2a2119"), mid, 0.0025, 300, soft=0.01),
    ]
    for s_ in "lr":
        out.append(Part("fang_" + s_, fang(s_), M.bone("9a8258", "1f1712"), "fang_" + s_, 0.0018, 420, uv=1.4))
    for i, s_ in B.pairs():
        out.append(Part("leg%d_%s" % (i, s_), B.spike(i, s_, 1.1).disp(lambda P: ridge(P, 60, 2, off=i) ** 4 * 0.003, 0.003), chitin, B.bones(i, s_)[1:], 0.0028, 850, soft=0.01, uv=1.2, hide=False))
    return out


# --- movement ------------------------------------------------------------------------------------

G = Gait(B, pole=(0.5, 1.0, 0), radii={"pelvis": 0.05, "spine_03": 0.05, "Head": 0.04})
SPR = {"sac": (170, 8, 0.8)}


def swell(p, k):
    for b, d in SWELL.items():
        p.move(b, norm(d) * 0.028 * k)


def fangs(p, k):
    for s, x in (("l", 1), ("r", -1)):
        p.turn("fang_" + s, y=x * k)


def idle(t, p):
    L = 2.0
    w = 2 * math.pi * t / L
    beat = keys({0: 0, 0.12: 1, 0.35: 0, 1.0: 0, 1.12: 1, 1.35: 0}, L)(t)
    swell(p, beat * 0.9)
    p.move("pelvis", (0.008 * math.sin(w), 0.008 * math.sin(2 * w), 0))
    p.turn("pelvis", y=5 * math.sin(w))
    look = keys({0: 0, 0.4: 22, 0.8: 20, 0.9: -18, 1.5: -20, 1.6: 0}, L)(t)
    p.turn("Head", y=look, z=look * 0.5)
    fangs(p, 9 + 9 * math.sin(6 * w))
    tap = max(0, math.sin(8 * w)) * keys({0: 0, 1.3: 0, 1.4: 1, 1.8: 1, 1.9: 0}, L)(t)
    for i, s in B.pairs():
        G.step(p, i, s, G.home[i, s] + [0, 0.035 * tap * (i == 0 and s == "r"), 0])


T_RUN = 0.24


def run(t, p):
    G.run(t, p, T_RUN, reach=0.32, duty=0.36, lift=0.075, bob=0.012, sway=12)
    w = 2 * math.pi * t / T_RUN
    p.turn("sac", x=9 * math.sin(2 * w), y=10 * math.sin(w))
    swell(p, 0.3 * math.sin(2 * w))
    fangs(p, 16)


def brace(t, p):
    """Swelling up to go."""
    w = 2 * math.pi * t / 0.4
    p.turn("pelvis", x=16)
    p.turn("sac", x=-24 + 4 * math.sin(w))
    swell(p, 1.5 + 0.6 * math.sin(w))
    fangs(p, 26)
    p.move("pelvis", (0, 0.02, 0))
    G.stand(p)


def attack(t, p):
    k = keys({0: 0, 0.14: -1, 0.26: 1, 0.4: 0.7, 0.6: 0})(t)
    p.move("pelvis", (0, 0.03 * abs(k), 0.14 * k))
    p.turn("pelvis", x=-14 * k)
    p.turn("Head", x=-14 * k)
    fangs(p, 34 * max(-k, 0) - 14 * max(k, 0))
    swell(p, 0.8 * abs(k))
    G.stand(p)


def hit(t, p):
    k, late = G.flinch(t, p)
    p.move("pelvis", (0, 0.05 * k, 0.05 * k))
    swell(p, 1.2 * late)


def death(t, p):
    """The sac goes first; the rest is blown over by it."""
    up = keys({0: 0, 0.09: 1.8, 0.14: 2.2, 0.20: -1.0, 0.4: -2.6, 0.9: -3.2})(t)
    G.flip(t, p, {"pelvis": 0.055, "spine_02": 0.06, "spine_03": 0.07, "Head": 0.05}, land=0.36, end=0.9)
    swell(p, up)
    p.turn("sac", x=-26 * keys({0: 0, 0.2: 1, 0.5: 0.6, 0.9: 0.5})(t))
    fangs(p, 24)


def clips(sk):
    return [Clip("Broodling_Idle", sk, 2.0, idle, loop=True), Clip("Broodling_Run", sk, T_RUN, run, loop=True, springs=SPR), Clip("Broodling_Brace", sk, 0.4, brace, loop=True), Clip("Broodling_Attack", sk, 0.6, attack, springs=SPR),
            Clip("Broodling_HitReact", sk, 0.45, hit, springs=SPR), Clip("Broodling_Death", sk, 0.9, death)]
