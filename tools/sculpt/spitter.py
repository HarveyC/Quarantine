"""The Spitter: its throat swelled shut years ago and the rest still works. A goitre the size of a
man's chest has pushed the head back until the mouth points at the sky; it wades about holding the
thing up with both hands, and when it has something to aim at it heaves the head down and empties it."""
import math

import numpy as np

import paint as M
from anim import Clip, keys
from build import Part
from infected import (SPINE, Body, Mover, cloth_detail, clumps, garment, membrane, near, sac_balls, shelf, skin_detail)
from sdf import Ball, Cone, F, Union, curve, euler, fbm, noise, norm, ridge, smooth, tube

B = Body({
    "pelvis": (0, 0.86, -0.06), "spine_01": (0, 0.97, -0.085), "spine_02": (0, 1.10, -0.10), "spine_03": (0, 1.24, -0.085), "neck_01": (0, 1.37, -0.05), "Head": (0, 1.475, -0.03),
    "clavicle": (0.04, 1.35, -0.04), "upperarm": (0.185, 1.325, -0.06), "lowerarm": (0.285, 1.075, -0.10), "hand": (0.225, 0.985, 0.135),
    "thigh": (0.10, 0.84, -0.05), "calf": (0.15, 0.475, 0.045), "foot": (0.165, 0.10, -0.075), "ball": (0.175, 0.03, 0.055),
}, right={"calf": (0.17, 0.475, 0.03), "foot": (0.19, 0.10, -0.085), "ball": (0.21, 0.03, 0.04)}, arm=0.95, leg=1.05, hand=1.0, claw=0.55)
J = B.J
HEAD_R = euler(-38)
SAC = {"sac_f": (0, 1.24, 0.215), "sac_l": (0.095, 1.29, 0.165), "sac_r": (-0.105, 1.255, 0.165)}
SAC = {k: np.array(p, float) for k, p in SAC.items()}


def skeleton():
    sk = B.skeleton()
    for k, p in SAC.items():
        sk.add(k, "spine_03", (p[0] * 0.5, 1.30, 0.03), tail=p + [0, -0.05, 0.05])
    sk.add("jaw", "Head", B.at(0, -0.015, 0.02), tail=B.at(0, -0.10, 0.10))
    return sk


TRUNK = B.trunk(chest=(0.142, 0.170, 0.105), waist=0.082, hips=0.135)
SKULL = B.skull(HEAD_R, 1.02, mouth=False)


def head():
    at = B.at
    h = SKULL.cut(Ball(at(0, -0.030, 0.085), (0.045, 0.040, 0.075), HEAD_R), 0.012)
    return h


def jaw():
    """Unhinged and dragged down by the weight below it: a scoop with teeth."""
    at = B.at
    pts = [at(0.056, -0.005, 0.005), at(0.056, -0.055, 0.05), at(0.036, -0.105, 0.105), at(0, -0.118, 0.122), at(-0.036, -0.105, 0.105), at(-0.056, -0.055, 0.05), at(-0.056, -0.005, 0.005)]
    return Union([tube(pts, 0.0135, flat=(1, 1), n=18, k=0.01), (Ball(at(0, -0.085, 0.045), (0.050, 0.018, 0.065), HEAD_R @ euler(38)), 0.03)], 0.012)


def teeth(upper):
    at = B.at
    k = []
    for x in (1, -1):
        for i in range(5):
            t = i / 4
            if upper:
                p, q = at(x * (0.008 + 0.034 * math.sin(t * 1.35)), -0.004, 0.115 - 0.055 * t * t), (0, -0.022, 0.006)
            else:
                p, q = at(x * (0.008 + 0.036 * math.sin(t * 1.35)), -0.112 + 0.045 * t * t, 0.118 - 0.055 * t * t), (0, 0.022, 0.004)
            k.append(Cone(p, p + HEAD_R @ np.array(q), 0.0058, 0.0014))
    return Union(k)


def goitre():
    """Three lobes slung from jaw to breastbone, ribbed where the skin has torn and healed."""
    k = [Ball((0.0, 1.215, 0.165), (0.150, 0.150, 0.140)), (Ball((0.098, 1.300, 0.110), (0.105, 0.110, 0.105)), 0.03), (Ball((-0.105, 1.265, 0.115), (0.115, 0.125, 0.110)), 0.03),
         (Ball((0.045, 1.115, 0.165), (0.085, 0.080, 0.085)), 0.03), (Ball((-0.05, 1.135, 0.195), (0.075, 0.07, 0.07)), 0.025), (Cone((0, 1.32, 0.04), B.at(0, -0.075, 0.05), 0.105, 0.052), 0.07)]
    for x in (1, -1):      # cords that still hold it to the skull and collarbones
        k += [(tube([B.at(x * 0.05, -0.02, 0.0), (x * 0.125, 1.36, 0.10), (x * 0.09, 1.22, 0.275)], [0.013, 0.010, 0.004], n=9), 0.02)]
        k += [(tube([(x * 0.12, 1.345, 0.0), (x * 0.185, 1.26, 0.12), (x * 0.10, 1.12, 0.24)], [0.014, 0.010, 0.004], n=9), 0.02)]
    k += [(tube([B.at(0, -0.10, 0.09), (0.01, 1.35, 0.20), (-0.01, 1.20, 0.307), (0.0, 1.07, 0.235)], [0.015, 0.012, 0.009, 0.004], n=12), 0.02)]
    return Union(k, 0.05).disp(lambda P: (fbm(P, 26, 3) - 0.5) * 0.012 + ridge(P, 12, 2, off=8) ** 8 * 0.005, 0.012)


def bubbles():
    r = np.random.default_rng(4)
    out = []
    for i in range(15):
        a, b = r.uniform(-1.25, 1.25), r.uniform(-0.75, 0.6)
        d = np.array([math.sin(a) * math.cos(b), math.sin(b), math.cos(a) * math.cos(b)])
        out.append((np.array([0, 1.225, 0.145]) + d * [0.158, 0.155, 0.152], r.uniform(0.012, 0.024), d))
    return sac_balls(out)


def vest():
    """An undershirt stretched to a rag by what grew under it."""
    loose = Union([TRUNK, (Cone((0, 1.10, -0.09), (0, 0.92, -0.06), 0.135, 0.130, (1.05, 0.85)), 0.06)], 0.04)

    def folds(P):
        return ridge(P, 10, 2, s=(1.4, 0.6, 1.0), off=5) ** 3 * 0.012 + 0.006

    def keep(P):
        n = fbm(P, 14, 3, off=2) - 0.5
        front = (P[:, 2] - 0.02) * 1.0 - (1.16 - P[:, 1]) * 0.9 + n * 0.10
        low = 0.90 - P[:, 1] + (fbm(P, 24, 3, s=(1, 0.12, 1), off=15) - 0.5) * 0.16
        arms = np.hypot((P[:, 1] - 1.31) * 0.8, P[:, 2] + 0.06) - 0.085
        arms = np.where(np.abs(P[:, 0]) > 0.135, 0.05 - np.abs(arms) * 0 , -1.0)
        neck = 0.085 - np.linalg.norm((P - F([0, 1.41, -0.03])) * F([0.8, 1, 0.8]), axis=1)
        hole = smooth(0.62, 0.7, fbm(P, 12, 3, off=33)) * 0.03 - 0.006
        return np.maximum.reduce([front, low, arms, neck, hole])
    return garment(loose.disp(folds, 0.02), keep)


def tissue():
    sp = B.spine_line
    k = [clumps([((0.10, 1.355, -0.13), 0.040), ((0.045, 1.385, -0.125), 0.034), ((0.14, 1.315, -0.12), 0.030), ((-0.02, 1.33, -0.165), 0.032), ((0.075, 1.29, -0.165), 0.028)])]
    for c, up, out, r in (((0.105, 1.375, -0.135), (0.2, 1, -0.2), (0.4, 0.3, -1), 0.070), ((0.03, 1.345, -0.165), (0, 1, -0.3), (-0.1, 0.1, -1), 0.062), ((0.13, 1.30, -0.14), (0.3, 1, -0.2), (0.7, 0, -1), 0.050), ((-0.04, 1.265, -0.18), (-0.1, 1, -0.2), (-0.3, 0, -1), 0.046)):
        k.append((shelf(c, up, out, r, 0.009), 0.01))
    k.append((tube([sp[4], sp[3], sp[2] + [0.02, 0, 0], sp[1]], [0.03, 0.028, 0.018, 0.008], n=10), 0.02))
    return Union(k, 0.014)


def spit():
    """Ropes of it, always running from the corners of the mouth."""
    at = B.at
    k = []
    for x, l in ((0.040, 0.16), (-0.030, 0.24), (0.006, 0.12)):
        a = at(x, -0.10, 0.108)
        k.append(tube([a, a + [x * 0.3, -l * 0.35, 0.040], a + [x * 0.4, -l, 0.050]], [0.006, 0.0032, 0.007], n=8))
    k.append(Ball(at(0, -0.055, 0.055), (0.042, 0.022, 0.05), HEAD_R))
    return Union(k)


def parts():
    dark = lambda P: np.maximum(smooth(0.11, 0.03, np.abs(P[:, 1] - 0.985)) * (np.abs(P[:, 0]) > 0.17), smooth(0.40, 0.10, P[:, 1]) * 0.8)
    skin = M.flesh("8d8f70", limb=dark, bloom=near([(0.08, 1.35, -0.13), (0, 1.28, -0.16), (0.10, 1.30, 0.02), (-0.10, 1.30, 0.02), (0, 1.12, 0.02)], 0.16, 0.05), wet=0.3)
    cloth = M.cloth("575233", var=0.6, fade="8d8262", dust=0.6)
    v, v_in = vest()
    sacs = ["spine_03"] + list(SAC)
    return B.parts(TRUNK, skin, cloth, hem=(0.12, 0.33)) + [
        Part("head", head(), M.flesh("8d8f70", wet=0.4, bloom=near([B.at(0, -0.07, 0.05)], 0.11, 0.04)), ["neck_01", "Head"], 0.0035, 2300, detail=skin_detail, uv=1.6, soft=0.02),
        Part("jaw", jaw(), M.flesh("84694f", wet=0.7), "jaw", 0.003, 800, detail=skin_detail, uv=1.5),
        Part("teeth_u", teeth(True), M.bone(), "Head", 0.002, 260, uv=1.2),
        Part("teeth_l", teeth(False), M.bone(), "jaw", 0.002, 260, uv=1.2),
        Part("eyes", Union([Ball(B.at(x * 0.029, 0.033, 0.086), 0.0085) for x in (1, -1)]), M.glowing("8ff5dc", 1, 0.6), "Head", 0.003, 120, hide=False),
        Part("goitre", goitre(), membrane(glow=0.75, seams=lambda P: smooth(1.36, 1.44, P[:, 1])), sacs + ["neck_01", "jaw"], 0.005, 4200, detail=skin_detail, uv=1.3, soft=0.05, hide=False),
        Part("bubbles", bubbles(), M.sac(), sacs, 0.004, 900, uv=0.7, soft=0.05),
        Part("vest", v, M.cloth("8f8a76", var=0.6, fade="a8a188", dust=0.7), ["pelvis"] + SPINE, 0.0045, 2600, detail=cloth_detail, soft=0.04, hide=False, drop=v_in),
        Part("tissue", tissue(), M.growth(), SPINE + ["neck_01", "clavicle_l"], 0.004, 2600, soft=0.04),
        Part("spit", spit(), M.glowing("7fe9d0", 1, 0.55), "jaw", 0.0025, 500, uv=0.6),
    ]


# --- movement ------------------------------------------------------------------------------------

G = Mover(B, stance={"l": (0.03, 0, 0.05), "r": (-0.02, 0, -0.05)}, elbow=(1, -0.1, -0.6))
SPR = {"sac_f": (120, 7, 1.0), "sac_l": (140, 8, 1.0), "sac_r": (110, 7, 1.0), "jaw": (200, 11, 0.8)}


def swell(p, k):
    for b, d in (("sac_f", (0, -0.02, 0.055)), ("sac_l", (0.045, 0, 0.02)), ("sac_r", (-0.05, -0.01, 0.02))):
        p.move(b, np.array(d) * k)


def cradle(p, k=1.0, lift=0.0):
    """Both hands under the weight."""
    c = p.at("spine_03") + p.G[p.i("spine_03")] @ np.array([0, -0.155, 0.205])
    for s in "lr":
        x = 1 if s == "l" else -1
        G.hands(p, s, G.rest_hand(p, s) * (1 - k) + (c + [x * 0.155, 0.005 * x + lift, -0.02]) * k, wrist=(-30, x * -38, x * 38), curl=8, spread=9)


def idle(t, p):
    L = 3.4
    w = 2 * math.pi * t / L
    p.move("pelvis", (0, -0.04, 0))
    a = G.sway(p, w, 1.1)
    b = 0.5 - 0.5 * math.cos(2 * w)
    p.spread(SPINE, x=-4 + 5 * b)
    swell(p, 0.9 * b - 0.1)
    gulp = keys({0: 0, 1.9: 0, 2.05: 1, 2.25: -0.4, 2.5: 0.3, 2.8: 0}, L)(t)
    p.turn("Head", x=6 * b - 14 * gulp, z=6 * a, y=9 * a)
    p.turn("jaw", x=6 * b + 12 * gulp)
    for s in "lr":
        G.feet(p, s)
    cradle(p, lift=0.008 * b)


T_RUN = 0.6


def run(t, p):
    u = G.run(t, p, T_RUN, crouch=0.07, lean=2, lift=0.17, reach=0.58, bob=0.045, twist=4, limp=0.5)
    w = 2 * math.pi * u
    swell(p, 0.35 * math.sin(2 * w + 1.0))
    p.turn("Head", x=8 * math.sin(2 * w + 0.6), z=7 * math.sin(w))
    p.turn("jaw", x=5 + 7 * math.sin(2 * w))
    cradle(p, lift=0.012 * math.sin(2 * w))


def brace(t, p):
    """Something to aim at: planted wide, filling."""
    w = 2 * math.pi * t / 1.2
    p.move("pelvis", (0, -0.09 + 0.006 * math.sin(w), -0.03))
    p.spread(SPINE, x=-14 + 2 * math.sin(w))
    p.turn("Head", x=16 + 2 * math.sin(2 * w))
    p.turn("jaw", x=10)
    swell(p, 1.5 + 0.35 * math.sin(2 * w))
    G.feet(p, "l", G.foot["l"] + [0.06, 0, 0.08])
    G.feet(p, "r", G.foot["r"] + [-0.06, 0, -0.08])
    cradle(p, lift=0.02)


def attack(t, p):
    """The round leaves at the start of the clip: the heave is already on its way out."""
    out = keys({0: 0.35, 0.07: 1, 0.24: 0.9, 0.5: 0.25, 0.9: 0})(t)
    fill = keys({0: 1.0, 0.10: -0.9, 0.35: -1.2, 0.9: 0})(t)
    p.move("pelvis", (0, -0.09 + 0.05 * (1 - out) * 0.4, -0.03 + 0.12 * out))
    p.turn("pelvis", x=10 * out)
    p.spread(SPINE, x=-14 * (1 - out) * keys({0: 1, 0.9: 0})(t) + 26 * out)
    p.turn("neck_01", x=16 * out)
    p.turn("Head", x=28 * out, z=5 * math.sin(t * 40) * out)
    p.turn("jaw", x=26 * out)
    swell(p, 1.4 * fill)
    k = keys({0: 1, 0.5: 1, 0.9: 0})(t)
    G.feet(p, "l", G.foot["l"] + np.array([0.06, 0, 0.08]) * k)
    G.feet(p, "r", G.foot["r"] + np.array([-0.06, 0, -0.08]) * k, pitch=14 * out)
    cradle(p, lift=0.03 * out)


def hit(t, p):
    k, late = G.flinch(t, p)
    swell(p, 1.3 * late - 0.8 * k)
    p.turn("jaw", x=22 * late)
    cradle(p, 1 - 0.8 * late, lift=-0.04 * late)


def death(t, p):
    """It goes over on its back and the sac runs out through the mouth."""
    drop, fall, snap = G.collapse(t, p, {"pelvis": 0.105, "spine_02": 0.12, "spine_03": 0.13, "Head": 0.10}, twist=-16, head=34, back=True)
    empty = keys({0: 0, 0.5: 0.2, 0.8: -0.9, 0.95: 0.2, 1.7: -2.0})(t)
    swell(p, empty)
    p.move("sac_f", np.array([0.03, -0.01, -0.05]) * smooth(0.8, 1.7, t))
    p.turn("jaw", x=20 * snap + 24 * fall)
    G.limp_arms(p, t, drop, fall, snap, back=True, out=(0.44, 0.40), fwd=(-0.12, 0.35), grope=False)


def clips(sk):
    return [Clip("Spitter_Idle", sk, 3.4, idle, loop=True, springs=SPR), Clip("Spitter_Run", sk, T_RUN, run, loop=True, springs=SPR),
            Clip("Spitter_Brace", sk, 1.2, brace, loop=True, springs=SPR), Clip("Spitter_Attack", sk, 0.9, attack, springs=SPR),
            Clip("Spitter_HitReact", sk, 0.5, hit, springs=SPR), Clip("Spitter_Death", sk, 1.7, death, springs=SPR)]
