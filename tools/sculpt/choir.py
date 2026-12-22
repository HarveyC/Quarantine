"""The Choir: people who heard the Source and stopped wanting anything else. Undyed robes, rope,
bells, and whatever the singing has done to their heads. What Acolyte and Cantor share."""
import math

import numpy as np
from scipy.spatial.transform import Rotation as Ro

import paint as M
from anim import rot_between
from build import Part
from infected import SPINE, garment, side
from sdf import Ball, Cone, F, Rod, Ring, Union, euler, fbm, frame, noise, norm, ridge, smooth, tube

HEMS = 6
RUST = "4d211b"


def add_robe(sk, B, hem, flare):
    """Bones for the skirt of a robe and its sleeves."""
    y = B["pelvis"][1]
    for i in range(HEMS):
        a = math.radians(30 + i * 60)
        c, e = np.array([0.10 * math.sin(a), y - 0.03, 0.09 * math.cos(a) - 0.02]), np.array([flare * math.sin(a), hem, flare * 0.92 * math.cos(a) - 0.03])
        sk.add("robe%d" % i, "pelvis", c, frame(e - c), tail=e)
    for s in "lr":
        el, wr = B["lowerarm_" + s], B["hand_" + s]
        m = el * 0.45 + wr * 0.55
        sk.add("sleeve_" + s, "lowerarm_" + s, m, frame((0, -1, 0)), tail=m + [0, -0.22, 0])


ROBE = SPINE + ["pelvis", "neck_01", "clavicle_l", "clavicle_r", "upperarm_l", "upperarm_r", "lowerarm_l", "lowerarm_r", "sleeve_l", "sleeve_r"] + ["robe%d" % i for i in range(HEMS)]


def robe(B, trunk, hem=0.35, flare=0.27, sleeve=0.62, drop=0.14, chest=0.150, tear=0.70, rag=0.18, neck=0.085, off=0.0):
    """A sack with arms, tied at the waist. `sleeve` is how far down the forearm it comes, `drop` how
    much cloth hangs from the cuff."""
    y, ne = B["pelvis"][1], B["neck_01"]
    k = [trunk, (Cone(B["spine_03"] + [0, 0.08, 0.02], (0, y + 0.10, -0.03), chest, chest * 0.86, (1.12, 0.88)), 0.05), (Cone((0, y + 0.10, -0.03), (0, hem - 0.06, -0.035), chest * 0.86, flare, (1.0, 0.92)), 0.06), (Cone(ne - [0, 0.07, 0], ne + [0, 0.05, 0], 0.115, 0.095), 0.05)]
    for s in "lr":
        x = side(s)
        el, wr = B["lowerarm_" + s], B["hand_" + s]
        m = el * (1 - sleeve) + wr * sleeve
        k += [(Cone(B["upperarm_" + s], el, 0.074, 0.072), 0.05), (Cone(el, m + (wr - el) * 0.08, 0.074, 0.094), 0.03), (Cone(el * 0.4 + m * 0.6, el * 0.3 + m * 0.7 + [0, -drop, 0], 0.070, 0.060, (0.6, 1.25), z=wr - el), 0.05)]

    def folds(P):
        low = smooth(y + 0.12, y - 0.3, P[:, 1])
        a = np.arctan2(P[:, 0], P[:, 2] + 0.03)
        q = P - F([0, y + 0.10, -0.03])
        tied = np.cos(a * 17 + noise(P, 9, off=off) * 5) * 0.007 * smooth(0.10, 0.02, np.abs(q[:, 1])) * (np.hypot(P[:, 0], P[:, 2]) < 0.2)
        return ridge(P, 9, 2, s=(1.3, 0.3, 1.3), off=4 + off) ** 2 * 0.018 + np.cos(a * 11 + noise(P, 3, s=(1, 0.3, 1), off=off) * 6) * 0.015 * low + tied

    def keep(P):
        r = fbm(P, 18, 3, s=(1, 0.10, 1), off=3 + off) - 0.5
        h = hem + r * rag - P[:, 1]
        nk = neck - np.hypot(P[:, 0], P[:, 2] - ne[2] - 0.010) + np.where(P[:, 1] < ne[1] - 0.05, -1, 0)
        nk = np.maximum(nk, P[:, 1] - ne[1] - 0.010 - r * 0.05)
        out = np.maximum(h, nk)
        for s in "lr":
            x = side(s)
            el, wr = B["lowerarm_" + s], B["hand_" + s]
            L = np.linalg.norm(wr - el)
            d = norm(wr - el)
            q = P - F(el)
            t = q @ F(d)
            rad = np.linalg.norm(q[:, [0, 2]] - np.outer(t, d[[0, 2]]), axis=1)
            near_ = (P[:, 0] * x > 0.105) & (rad < 0.17) & (t > L * 0.35)
            out = np.maximum(out, np.where(near_, t - L * sleeve + r * 0.06, -1.0))
        return np.maximum(out, smooth(tear, tear + 0.05, fbm(P, 9, 3, off=27 + off)) * 0.03 - 0.006).astype(F)
    return garment(Union(k, 0.045).disp(folds, 0.034), keep, 0.011)


def robe_paint(stain=0.5, low=0.0, collar=None):
    """Undyed wool gone the colour of tallow, black at the hem with everything walked through."""
    base = M.cloth("978c74", var=0.45, fade="bdb398", dust=0.0)

    def f(c):
        base(c)
        P = c.P
        n = fbm(P, 7, 4, off=2)
        c.col = M.mix(c.col, M.rgb("2a241c"), smooth(low + 0.62, low + 0.02, P[:, 1] + (n - 0.5) * 0.7) * 0.88)
        c.col = M.mix(c.col, M.rgb(RUST), smooth(0.60, 0.78, fbm(P, 8, 4, off=12)) * stain)
        if collar is not None:
            c.col = M.mix(c.col, M.rgb("16302c"), np.clip(collar(P) + (fbm(P, 24, 3, off=9) - 0.5) * 0.7, 0, 1) * 0.85)
        M.finish(c, 0.35, top=0.35)
    return f


def rope(B, r=0.135, ends=((0.06, 0.30), (0.09, 0.42))):
    """Two turns round the waist and the ends hanging, knotted."""
    y = B["pelvis"][1] + 0.10
    twist = lambda P: (np.sin(P[:, 1] * 260 + np.arctan2(P[:, 0], P[:, 2]) * 34) * 0.0022).astype(F)
    k = [Ring((0, y + 0.012, -0.03), norm((0.05, 1, 0.06)), r * 1.02, 0.0105, 1.0, (1.12, 0.90)), Ring((0, y - 0.012, -0.03), norm((-0.06, 1, 0.02)), r * 1.03, 0.0105, 1.0, (1.12, 0.90))]
    f = np.array([0.045, y, r * 0.90 - 0.012])
    k += [Ball(f, (0.024, 0.026, 0.020))]
    for x, L in ends:
        e = f + [x - 0.05, -L, 0.045]
        k += [(tube([f, f + [(x - 0.05) * 0.5, -L * 0.4, 0.032], e], 0.0095, n=9), 0.004), Ball(e, (0.016, 0.020, 0.016))]
    return Union(k, 0.004).disp(twist, 0.003)


def bell(c, r=0.020):
    c = np.asarray(c, float)
    return Union([Cone(c + [0, r * 0.7, 0], c - [0, r * 0.9, 0], r * 0.55, r * 1.05).cut(Cone(c + [0, r * 0.3, 0], c - [0, r * 1.6, 0], r * 0.3, r * 0.95)), Ring(c + [0, r * 1.25, 0], (0, 0, 1), r * 0.36, r * 0.13), Ball(c - [0, r * 0.9, 0], r * 0.32), Ring(c - [0, r * 0.9, 0], (0, 1, 0), r * 1.03, r * 0.16)])


def tilt(p, bone, axis, deg):
    """Turns a joint about any axis (rest axes)."""
    i = p.i(bone)
    p.D[i] = p.D[i] @ Ro.from_rotvec(norm(axis) * math.radians(deg)).as_matrix()
    p.fk()


def point(p, B, s, goal, k=1.0, roll=0.0):
    """Bends the wrist until the hand points along `goal`."""
    want = p.G[p.i("hand_" + s)]
    d = norm(want @ norm(B["hand_" + s] - B["lowerarm_" + s]))
    v = Ro.from_matrix(rot_between(d, norm(goal))).as_rotvec() * k
    m = Ro.from_rotvec(v).as_matrix() @ want
    p.aim("hand_" + s, Ro.from_rotvec(norm(goal) * math.radians(roll) * k).as_matrix() @ m)


def lie_flat(p, k):
    """The skirt spreads on the floor."""
    for i in range(HEMS):
        p.turn("robe%d" % i, x=20 * math.cos(math.radians(30 + i * 60)) * k)


def knees(p, k=0.7):
    """The skirt follows the legs: the front goes with whichever knee is up, the back with the heel."""
    G = p.G[p.i("pelvis")].T
    a = {}
    for s in "lr":
        d = G @ (p.at("calf_" + s) - p.at("thigh_" + s))
        a[s] = math.degrees(math.atan2(d[2], -d[1]))
    for i, s, w in ((0, "l", 1), (5, "r", 1), (2, "l", -1), (3, "r", -1), (1, "l", 0), (4, "r", 0)):
        v = max(a[s], 0) if w > 0 else (min(a[s], 0) if w < 0 else a[s] * 0.5)
        p.turn("robe%d" % i, x=-v * k)


SPR = {"robe%d" % i: (55, 6, 0.8) for i in range(HEMS)}
SPR.update({"sleeve_l": (60, 5, 0.8), "sleeve_r": (60, 5, 0.8)})
