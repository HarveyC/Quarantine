"""The Runner: a Harrow resident the Source ran out of patience with. Starved to sinew, bent
forward onto long arms, the right one grown into a rake of bone. The Bloom has split its head
open and marches down its spine. Runs on all fours."""
import math

import numpy as np

import paint as M
from build import Part, Skeleton
from sdf import (Ball, Both, Box, Cone, Cut, F, Half, Plate, Ring, Rod, Union, cells, curve, euler, fbm, frame, noise, norm,
                 ridge, smooth, tube, v)

# --- skeleton: rest is its standing hunch -------------------------------------------------
J = {
    "pelvis": (0, 0.90, -0.13), "spine_01": (0, 1.01, -0.16), "spine_02": (0, 1.15, -0.14), "spine_03": (0, 1.28, -0.05),
    "neck_01": (0, 1.385, 0.10), "Head": (0, 1.43, 0.20), "jaw_l": (0.012, 1.41, 0.235), "jaw_r": (-0.012, 1.41, 0.235),
    "clavicle_l": (0.04, 1.36, 0.05), "upperarm_l": (0.205, 1.345, 0.03), "lowerarm_l": (0.325, 1.055, -0.045), "hand_l": (0.385, 0.755, 0.115),
    "clavicle_r": (-0.04, 1.36, 0.05), "upperarm_r": (-0.215, 1.35, 0.03), "lowerarm_r": (-0.365, 1.04, -0.05), "hand_r": (-0.435, 0.73, 0.12),
    "thigh_l": (0.105, 0.885, -0.10), "calf_l": (0.165, 0.50, 0.075), "foot_l": (0.165, 0.155, -0.12), "ball_l": (0.175, 0.03, 0.035),
    "thigh_r": (-0.105, 0.885, -0.10), "calf_r": (-0.165, 0.50, 0.075), "foot_r": (-0.165, 0.155, -0.12), "ball_r": (-0.175, 0.03, 0.035),
}
J = {k: np.array(p, float) for k, p in J.items()}


def finger(side, i):
    """Root, middle and tip of claw finger `i` (0..2; 3 is the thumb), as world points."""
    s = 1 if side == "l" else -1
    h = J["hand_" + side]
    d = norm(h - J["lowerarm_" + side])
    big = 1.55 if side == "r" else 1.0
    across = norm(np.cross(d, (s, 0, 0)))      # towards the front of the hand
    if i == 3:
        r = h + d * 0.035 + across * 0.03 * big - np.array([s, 0, 0]) * 0.012
        m = r + (d * 0.045 + across * 0.03 - np.array([s, 0, 0]) * 0.02) * big
        t = m + (d * 0.075 + across * 0.005 - np.array([s, 0, 0]) * 0.03) * big
        return r, m, t
    o = (1 - i) * 0.026 * big
    r = h + d * 0.085 + across * o
    m = r + (d * 0.062 + across * o * 0.45 + np.array([s, 0, 0]) * 0.022) * big
    t = m + (d * 0.115 + across * o * 0.5 - np.array([s, 0, 0]) * 0.052) * big
    return r, m, t


def skeleton():
    sk = Skeleton()
    sk.add("root", None, (0, 0, 0))

    def ax(a, b, z=(0, 0, 1)):
        return frame(J[b] - J[a] if isinstance(b, str) else np.asarray(b) - J[a], z)
    sk.add("pelvis", "root", J["pelvis"], ax("pelvis", "spine_01"))
    sk.add("spine_01", "pelvis", J["spine_01"], ax("spine_01", "spine_02"))
    sk.add("spine_02", "spine_01", J["spine_02"], ax("spine_02", "spine_03"))
    sk.add("spine_03", "spine_02", J["spine_03"], ax("spine_03", "neck_01"), tail=J["neck_01"])
    sk.add("neck_01", "spine_03", J["neck_01"], ax("neck_01", "Head"))
    sk.add("Head", "neck_01", J["Head"], np.eye(3), tail=J["Head"] + [0, 0.12, 0.06])
    sk.add("muzzle", "Head", J["Head"] + [0, 0, 0.12])
    for s in "lr":
        sx = 1 if s == "l" else -1
        sk.add("jaw_" + s, "Head", J["jaw_" + s], frame((sx * 0.25, -0.5, 0.85), (0, 1, 0)), tail=J["jaw_" + s] + [sx * 0.03, -0.075, 0.10])
        sk.add("clavicle_" + s, "spine_03", J["clavicle_" + s], ax("clavicle_" + s, "upperarm_" + s))
        sk.add("upperarm_" + s, "clavicle_" + s, J["upperarm_" + s], ax("upperarm_" + s, "lowerarm_" + s))
        sk.add("lowerarm_" + s, "upperarm_" + s, J["lowerarm_" + s], ax("lowerarm_" + s, "hand_" + s))
        d = J["hand_" + s] - J["lowerarm_" + s]
        sk.add("hand_" + s, "lowerarm_" + s, J["hand_" + s], frame(d), tail=J["hand_" + s] + norm(d) * 0.09)
        for i in range(4):
            r, m, t = finger(s, i)
            sk.add("claw%da_%s" % (i, s), "hand_" + s, r, frame(m - r), tail=m)
            sk.add("claw%db_%s" % (i, s), "claw%da_%s" % (i, s), m, frame(t - m), tail=t)
        sk.add("thigh_" + s, "pelvis", J["thigh_" + s], ax("thigh_" + s, "calf_" + s))
        sk.add("calf_" + s, "thigh_" + s, J["calf_" + s], ax("calf_" + s, "foot_" + s))
        sk.add("foot_" + s, "calf_" + s, J["foot_" + s], ax("foot_" + s, "ball_" + s, (0, 1, 0)))
        sk.add("ball_" + s, "foot_" + s, J["ball_" + s], frame((0, 0, 1), (0, 1, 0)), tail=J["ball_" + s] + [0, 0, 0.09])
    return sk


# --- sculpt ----------------------------------------------------------------------------------

def mx(p):
    return np.asarray(p, float) * [-1, 1, 1]


def torso():
    ch = J["spine_03"]
    lean = euler(48)       # the ribcage tips forward with the hunch
    k = []
    # ribcage, sunken belly, pelvis
    k += [Ball((0, 1.245, -0.02), (0.150, 0.185, 0.112), lean), (Ball((0, 1.325, 0.025), (0.165, 0.10, 0.10), euler(40)), 0.06)]
    k += [(Cone((0, 0.93, -0.125), (0, 1.12, -0.12), 0.078, 0.082, (1.12, 0.82)), 0.09)]
    k += [(Ball((0, 0.90, -0.12), (0.135, 0.085, 0.092), euler(15)), 0.05)]
    for s in (1, -1):
        k += [(Ball((s * 0.098, 0.955, -0.095), (0.038, 0.055, 0.055), euler(10, 0, s * -25)), 0.03)]      # hip crests
        k += [(Ball((s * 0.06, 0.86, -0.185), (0.062, 0.075, 0.055)), 0.05)]                                 # seat
        # shoulder blades standing off the back
        k += [(Plate([(-0.035, 0.09), (0.05, 0.075), (0.012, -0.085)], 0.018, (s * 0.098, 1.325, -0.078), euler(-128, s * 24, 0) @ np.diag([s, 1, 1]), e=0.008, rc=0.012), 0.035)]
        # sinews: shoulder to neck, shoulder to ribs
        k += [(Cone((s * 0.17, 1.375, 0.02), (s * 0.03, 1.42, 0.10), 0.03, 0.022), 0.05)]
        k += [(Cone((s * 0.185, 1.33, 0.05), (s * 0.05, 1.285, 0.115), 0.032, 0.02, (1, 0.6)), 0.04)]
        k += [(Cone((s * 0.175, 1.30, -0.01), (s * 0.115, 1.16, -0.085), 0.034, 0.016), 0.05)]
        k += [(Cone((s * 0.035, 1.372, 0.10), (s * 0.19, 1.378, 0.055), 0.012, 0.014), 0.018)]              # collarbones
        k += [(Cone((s * 0.032, 0.94, -0.18), (s * 0.03, 1.17, -0.185), 0.022, 0.026), 0.03)]                # back muscles
    # knuckled spine
    for i, p in enumerate(curve([(0, 0.92, -0.205), (0, 1.05, -0.235), (0, 1.19, -0.215), (0, 1.32, -0.125), (0, 1.41, 0.005), (0, 1.445, 0.10)], 15)):
        k += [(Ball(p, (0.013, 0.0145, 0.02), euler(20 + i * 6)), 0.016)]
    body = Union(k, 0.05)
    a = norm((0, math.cos(math.radians(48)), math.sin(math.radians(48))))

    def ribs(P):
        q = P - F([0, 1.245, -0.02])
        u = q @ a.astype(F) + np.abs(P[:, 0]) * 0.55 + (P[:, 2] * a[1] - P[:, 1] * a[2] + 0.95) * 0.05
        r = 0.5 + 0.5 * np.cos(u * 2 * math.pi / 0.043)
        side = smooth(0.03, 0.075, np.abs(P[:, 0])) * smooth(1.10, 1.17, P[:, 1] + P[:, 2] * 0.25) * smooth(1.40, 1.33, P[:, 1])
        return (r ** 1.5 - 0.5) * 0.0105 * side

    return body.disp(ribs, 0.012)


def head():
    c = J["Head"]
    R = euler(12)
    k = [Ball(c + [0, 0.055, 0.005], (0.077, 0.088, 0.098), R)]
    k += [(Ball(c + [0, 0.005, 0.07], (0.052, 0.055, 0.05), R), 0.04)]             # muzzle of the face
    for s in (1, -1):
        k += [(Cone(c + [s * 0.058, 0.02, 0.05], c + [s * 0.03, 0.005, 0.105], 0.018, 0.013), 0.018)]     # cheekbones
        k += [(Cone(c + [s * 0.045, 0.062, 0.085], c + [s * 0.006, 0.05, 0.103], 0.013, 0.012), 0.015)]   # brow
        k += [(Cone(c + [s * 0.045, -0.04, 0.005], c + [s * 0.02, -0.12, -0.06], 0.02, 0.022), 0.03)]     # neck cords
    k += [(Cone(J["neck_01"] + [0, -0.03, -0.04], c + [0, 0.0, 0.0], 0.052, 0.05), 0.05)]
    h = Union(k, 0.04)
    for s in (1, -1):
        h = h.cut(Ball(c + [s * 0.03, 0.033, 0.103], (0.0225, 0.018, 0.026), euler(0, 0, s * 18)), 0.007)   # eye pits
        h = h.cut(Ball(c + [s * 0.007, 0.006, 0.122], (0.0055, 0.013, 0.014)), 0.004)                      # nose holes
    # the mouth: torn back to the ears, open down to the throat
    h = h.cut(Ball(c + [0, -0.048, 0.085], (0.044, 0.034, 0.075), euler(10)), 0.01)
    return h


def jaw(s):
    """Half of the split lower jaw, hanging open."""
    sx = 1 if s == "l" else -1
    a = J["jaw_" + s]
    pts = [a + [sx * 0.040, 0.0, -0.035], a + [sx * 0.056, -0.055, 0.0], a + [sx * 0.056, -0.115, 0.045], a + [sx * 0.036, -0.155, 0.075]]
    k = [tube(pts, [0.0095, 0.010, 0.008, 0.003], flat=(0.6, 1.3), k=0.02, n=8)]
    k += [(Cone(a + [sx * 0.052, 0.0, -0.02], a + [sx * 0.05, -0.05, 0.03], 0.012, 0.006, (0.5, 1.6)), 0.015)]
    return Union(k, 0.01)


def teeth():
    c = J["Head"]
    k = []
    for s in (1, -1):
        for i in range(5):
            t = i / 4
            p = c + [s * (0.008 + 0.032 * math.sin(t * 1.35)), -0.022 - 0.004 * t, 0.112 - 0.055 * t * t]
            k.append(Cone(p + [0, 0.008, 0], p + [s * 0.002, -0.017 - 0.010 * ((i * 7) % 3 == 1), 0.004], 0.0052, 0.0012))
    return Union(k)


def jaw_teeth(s):
    sx = 1 if s == "l" else -1
    a = J["jaw_" + s]
    k = []
    for i, p in enumerate(curve([a + [sx * 0.052, -0.045, 0.012], a + [sx * 0.050, -0.105, 0.056], a + [sx * 0.034, -0.148, 0.084]], 5)):
        k.append(Cone(p, p + [-sx * 0.012, 0.012 + 0.006 * (i % 2), 0.022], 0.0055, 0.001))
    return Union(k)


def arm(s):
    sx = 1 if s == "l" else -1
    sh, el, wr = J["upperarm_" + s], J["lowerarm_" + s], J["hand_" + s]
    big = 1.0 if s == "l" else 1.3
    d1, d2 = norm(el - sh), norm(wr - el)
    out = np.array([sx, 0, 0.0])
    f1 = norm(np.cross(d1, out)) * sx      # front of the limb
    k = [Cone(sh, el, 0.037, 0.027)]
    k += [(Ball(sh + d1 * 0.02 + out * 0.008, (0.046, 0.058, 0.05), frame(d1)), 0.03)]                      # shoulder cap
    k += [(Cone(sh + d1 * 0.08 + [0, 0, 0.018], sh + d1 * 0.23 + [0, 0, 0.016], 0.029 * big, 0.020), 0.018)]   # biceps
    k += [(Cone(sh + d1 * 0.07 - [0, 0, 0.02], el - d1 * 0.03 - [0, 0, 0.012], 0.029, 0.014), 0.014)]        # triceps
    k += [(Ball(el - [0, 0, 0.010], (0.025, 0.027, 0.028)), 0.015)]                                          # elbow
    k += [(Cone(el, wr, 0.024 * big, 0.019 * big), 0.02)]
    k += [(Cone(el + d2 * 0.05 + out * 0.012, el + d2 * 0.17 + out * 0.008, 0.034 * big, 0.016 * big), 0.016)]   # forearm belly
    k += [(Cone(el + d2 * 0.03 - out * 0.010, wr - d2 * 0.03 - out * 0.008, 0.016 * big, 0.009 * big), 0.012)]   # tendon
    k += [(Cone(el + d2 * 0.02 + [0, 0, 0.024], el + d2 * 0.20 + [0, 0, 0.016], 0.022 * big, 0.010 * big), 0.010)]
    k += [(Cone(el + d2 * 0.04 - [0, 0, 0.022], wr - d2 * 0.02 - [0, 0, 0.012], 0.017 * big, 0.008 * big), 0.008)]
    hd = frame(d2)
    k += [(Ball(wr + d2 * 0.048, (0.021 * big, 0.055, 0.037 * big), hd), 0.02)]
    for i in range(4):
        r, m, t = finger(s, i)
        k += [(Cone(wr + d2 * 0.03, r, 0.012 * big, 0.0125 * big), 0.012), (Cone(r, m, 0.0118 * big, 0.0098 * big), 0.006), (Ball(r, 0.0145 * big), 0.008), (Ball(m, 0.0115 * big), 0.006)]
    return Union(k, 0.02)


def claws(s):
    big = 1.0 if s == "l" else 1.6
    k = []
    for i in range(4):
        r, m, t = finger(s, i)
        d = norm(t - m)
        c = m + (t - m) * 0.55 + norm(m - r) * 0.022 * big
        k.append(tube([m - d * 0.01, c, t], [0.0105 * big, 0.009 * big, 0.0012], flat=(0.55, 1.15), k=0.002, n=6))
    return Union(k)


def arm_plates():
    """Bone breaking out along the right forearm and shoulder."""
    el, wr = J["lowerarm_r"], J["hand_r"]
    d = norm(wr - el)
    k = []
    for i in range(5):
        p = el + d * (0.005 + 0.062 * i) + np.array([-0.028, 0, -0.012])
        L = 0.105 - 0.012 * i
        q = p - d * L * 0.55 + np.array([-0.055 + 0.006 * i, 0.012, -0.045 + 0.006 * i])
        k.append(tube([p, (p + q) / 2 + np.array([-0.012, -0.006, 0]), q], [0.019 - 0.0016 * i, 0.012, 0.001], flat=(0.6, 1.4), k=0.004, n=5))
    k.append(Cone(el + d * 0.02 + [-0.026, 0, -0.008], wr - d * 0.03 + [-0.020, 0, -0.006], 0.016, 0.010, (0.7, 1.4)))
    sh = J["upperarm_r"]
    for i, (dx, dy, dz, L) in enumerate([(-0.02, 0.03, -0.02, 0.10), (-0.045, 0.01, 0.005, 0.075), (0.02, 0.035, -0.04, 0.085)]):
        p = sh + [dx, dy, dz]
        k.append(tube([p, p + np.array([-0.03, 0.045, -0.035]) * (L / 0.07), p + np.array([-0.05, 0.075, -0.075]) * (L / 0.07)], [0.017, 0.010, 0.001], k=0.003, n=5))
    return Union(k, 0.012)


def leg(s):
    sx = 1 if s == "l" else -1
    hp, kn, an, ba = (J[n + s] for n in ("thigh_", "calf_", "foot_", "ball_"))
    d1, d2 = norm(kn - hp), norm(an - kn)
    k = [Cone(hp, kn, 0.062, 0.036)]
    k += [(Cone(hp + d1 * 0.08 + [0, 0, 0.022], kn - d1 * 0.09 + [0, 0, 0.012], 0.044, 0.026), 0.03)]     # front of thigh
    k += [(Cone(hp + d1 * 0.10 - [0, 0, 0.03], kn - d1 * 0.05 - [0, 0, 0.02], 0.036, 0.016), 0.03)]
    k += [(Ball(kn + [0, 0.004, 0.016], (0.031, 0.037, 0.028)), 0.015)]
    k += [(Cone(kn, an, 0.031, 0.023), 0.02), (Cone(kn + [0, -0.03, 0.014], an + [0, 0.05, 0.012], 0.018, 0.010, (0.7, 1)), 0.01)]
    k += [(Cone(kn + d2 * 0.05 - [0, 0, 0.020], kn + d2 * 0.19 - [0, 0, 0.016], 0.043, 0.016), 0.018)]      # calf
    k += [(Cone(kn + d2 * 0.2 - [0, 0, 0.018], an - [0, 0.015, 0.024], 0.010, 0.011), 0.012)]              # heel tendon
    k += [(Ball(an + [0, -0.022, -0.020], (0.020, 0.028, 0.024)), 0.035)]                                    # heel, off the ground
    k += [(Ball(an + [sx * 0.018, 0, 0.005], 0.014), 0.012), (Ball(an + [-sx * 0.018, 0.005, 0.005], 0.014), 0.012)]
    k += [(Cone(an + [0, -0.015, 0.0], ba + [0, 0.008, 0], 0.026, 0.021, (1.25, 0.9)), 0.02)]
    for i in range(5):
        o = (i - 2) * 0.0185 * sx
        L = [0.086, 0.078, 0.07, 0.06, 0.05][i if sx < 0 else i]
        r = [0.0135, 0.0105, 0.010, 0.0095, 0.009][i]
        a = ba + [-o, 0.004, 0.0]
        k += [(Cone(a, a + [-o * 0.25, -0.004, L * 0.55], r * 1.05, r), 0.012), (Cone(a + [-o * 0.25, -0.004, L * 0.55], a + [-o * 0.35, -0.018, L], r, r * 0.6), 0.004)]
    return Union(k, 0.025)


# clothes: what is left of a colony coverall
HEM = {"l": 0.30, "r": 0.56}


def trousers(s):
    sx = 1 if s == "l" else -1
    hp, kn, an = (J[n + s] for n in ("thigh_", "calf_", "foot_"))
    d1, d2 = norm(kn - hp), norm(an - kn)
    base = Union([Cone(hp + [-sx * 0.012, 0.05, 0], kn, 0.092, 0.060), (Cone(hp + d1 * 0.06 - [0, 0, 0.02], kn - d1 * 0.1 - [0, 0, 0.01], 0.075, 0.05), 0.04), (Cone(kn, an, 0.058, 0.066), 0.03),
                  (Ball((0, 0.905, -0.125), (0.155, 0.10, 0.122), euler(15)), 0.04), (Ball((sx * 0.062, 0.86, -0.19), (0.082, 0.095, 0.074)), 0.04)], 0.03)

    def folds(P):
        q = P - F(kn)
        r = np.linalg.norm(q, axis=1)
        a = ridge(P, 11, 2, s=(0.6, 1.9, 0.6), off=3 + sx) ** 3 * 0.017
        b = np.cos(q[:, 1] * 125 + P[:, 0] * 40 + noise(P, 12) * 5) * 0.0065 * smooth(0.15, 0.03, r)
        return a + b - 0.007
    hem = HEM[s]

    def keep(P):      # below the ragged hem there is no cloth; tears open the thigh
        h = hem + (fbm(P, 22, 3, s=(1, 0.12, 1), off=sx) - 0.5) * 0.22
        hole = smooth(0.60, 0.68, fbm(P, 13, 3, off=11 + sx)) * 0.02
        side = -sx * P[:, 0] - 0.004                     # only this leg's half of the seat
        return np.maximum(np.maximum(h - P[:, 1], hole - 0.004), np.maximum(side, P[:, 1] - 0.975))
    return garment(base.disp(folds, 0.018), keep)


def garment(loose, keep, t=0.012):
    """Cloth of thickness `t` inside the surface `loose`, removed where keep(P) > 0. Returns the
    shape and a test for the lining far from any edge, which nobody sees."""
    inner = loose.grow(-t * 0.5)
    return _clip(loose.shell(-t, 0.0), keep), lambda P, N: (inner.d(P) < 0) & (keep(P) < -0.05)


class _clip(Cut):
    """Cuts a shape by a plain function of the point (positive = removed)."""

    def __init__(self, a, fn):
        self.a, self.fn, self.bb = a, fn, a.bb

    def d(self, P):
        return np.maximum(self.a.d(P), self.fn(P).astype(F))


def shirt(body):
    """A rag of the jacket, still hanging from the left shoulder across the chest and back."""
    loose = Union([body, (Cone(J["upperarm_l"] + [-0.03, 0.004, 0], J["upperarm_l"] + (J["lowerarm_l"] - J["upperarm_l"]) * 0.75, 0.058, 0.060), 0.04), (Cone((0, 1.2, -0.03), (0.0, 1.03, -0.13), 0.155, 0.115, (1.05, 0.82)), 0.06)], 0.05)

    def folds(P):
        return ridge(P, 10, 2, s=(1.5, 0.7, 1.0), off=21) ** 3 * 0.013 + 0.008

    def keep(P):
        n = fbm(P, 14, 3, off=9) - 0.5
        diag = (-P[:, 0] * 0.75 + (P[:, 1] - 1.30) * 0.62 - 0.045) + n * 0.10                # off the right shoulder
        low = 1.0 - P[:, 1] + (fbm(P, 24, 3, s=(1, 0.12, 1), off=5) - 0.5) * 0.26             # ragged bottom
        hole = (0.0 + smooth(0.6, 0.7, fbm(P, 12, 3, off=33))) * 0.03 - 0.006
        neck = 0.075 - np.linalg.norm((P - F([0, 1.425, 0.09])) * F([0.9, 1, 0.9]), axis=1)
        cuff = (P - F(J["upperarm_l"])) @ F(norm(J["lowerarm_l"] - J["upperarm_l"])) - 0.155 + (fbm(P, 26, 3, s=(1, 0.15, 1), off=2) - 0.5) * 0.22
        cuff = np.where(P[:, 0] > 0.14, cuff, -1.0)
        return np.maximum.reduce([diag, low, hole, neck, cuff])
    return garment(loose.disp(folds, 0.022), keep)


# the Bloom
SPINE = [(0.02, 1.02, -0.225), (0.035, 1.15, -0.225), (-0.03, 1.26, -0.165), (-0.055, 1.355, -0.075), (-0.03, 1.43, 0.02)]


def shelf(c, up, out, r, t=0.010):
    """A bracket fungus: a thin ruffled half-dish standing out of the body."""
    c = np.asarray(c, float)
    R = frame(up, out)

    def ruffle(P):
        return (np.sin(np.arctan2(*((P - F(c)) @ R.astype(F))[:, [0, 2]].T) * 7 + noise(P, 30) * 5) * 0.004).astype(F)
    dish = Ball(c + norm(out) * r * 0.55, (r, t, r * 0.85), R)
    cup = Ball(c + norm(out) * r * 0.55 + norm(up) * t * 1.25, (r * 0.9, t, r * 0.78), R)
    return dish.cut(cup, 0.004).disp(ruffle, 0.004)


def bloom_back():
    k = []
    sizes = [0.045, 0.06, 0.075, 0.085, 0.058]
    for i, p in enumerate(SPINE):
        t = i / 4
        out = norm((0.25 * (-1) ** i, 0.25 + 0.5 * t, -1.0 + 0.5 * t))
        k.append(shelf(p, norm((0.1 * (-1) ** i, 1, 0.35 + 0.6 * t)), out, sizes[i]))
        k.append(shelf(np.array(p) + [0.035 * (-1) ** (i + 1), -0.045, 0.0], norm((-0.2, 1, 0.3)), norm(out + [0.5 * (-1) ** (i + 1), 0, 0]), sizes[i] * 0.62, 0.008))
    k.append(tube([(0.015, 0.97, -0.205), (0.02, 1.1, -0.235), (-0.02, 1.25, -0.185), (-0.045, 1.37, -0.07), (-0.02, 1.45, 0.05), (0.0, 1.49, 0.14)], [0.014, 0.024, 0.032, 0.034, 0.028, 0.03], k=0.02, n=14))
    return Union(k, 0.014)


def bloom_head():
    """The skull has split along one side; lumpy tissue and bracket shelves spill out of the crack."""
    h = J["Head"]
    k = [tube([h + [0.020, 0.095, 0.085], h + [-0.002, 0.132, 0.035], h + [-0.022, 0.128, -0.035], h + [-0.030, 0.075, -0.095], h + [-0.02, 0.0, -0.105]],
              [0.010, 0.027, 0.036, 0.034, 0.024], k=0.015, n=10)]
    for i, (x, y, z, r) in enumerate([(-0.050, 0.112, 0.012, 0.026), (-0.066, 0.075, -0.030, 0.029), (0.022, 0.128, -0.045, 0.024), (-0.040, 0.142, -0.030, 0.027),
                                      (-0.070, 0.040, -0.065, 0.022), (0.010, 0.085, -0.095, 0.026), (-0.034, 0.118, 0.052, 0.018)]):
        k.append((Ball(h + [x, y, z], (r, r * 0.85, r)), 0.012))
    k.append((shelf(h + [-0.066, 0.082, 0.015], (-0.35, 1, 0.1), (-1, 0.25, 0.1), 0.044, 0.008), 0.008))
    k.append((shelf(h + [-0.055, 0.128, -0.045], (-0.3, 1, -0.3), (-0.8, 0.5, -0.7), 0.052, 0.008), 0.008))
    k.append((shelf(h + [-0.066, 0.036, -0.04], (-0.2, 1, 0), (-1, -0.1, -0.4), 0.036, 0.007), 0.008))
    k.append((shelf(h + [0.01, 0.070, -0.105], (0.2, 1, -0.3), (0.2, 0.2, -1), 0.045, 0.008), 0.008))
    lump = Union(k, 0.01)
    return lump.disp(lambda P: (0.5 - cells(P, 70)[0]) * 0.005, 0.004)


def shards():
    """Crooked crystals where the Bloom has hardened."""
    h = J["Head"]
    k = []
    for p, d, L, r in [(h + [-0.030, 0.140, -0.02], (-0.45, 1, -0.55), 0.105, 0.0125), (h + [-0.004, 0.140, -0.045], (0.12, 1, -0.9), 0.075, 0.010), (h + [-0.055, 0.115, 0.0], (-1, 0.7, -0.1), 0.060, 0.009),
                       (np.array(SPINE[3]) + [-0.02, 0.0, 0.0], (-0.5, 0.8, -0.7), 0.13, 0.015), (np.array(SPINE[3]) + [0.03, -0.01, -0.02], (0.35, 0.7, -0.9), 0.085, 0.011), (np.array(SPINE[2]) + [0.0, 0.01, -0.02], (-0.3, 0.55, -1), 0.10, 0.012),
                       (np.array(SPINE[1]) + [0.0, 0.0, -0.01], (0.4, 0.35, -1), 0.075, 0.010)]:
        d = norm(d)
        k.append(Rod(p, p + d * L * 0.62, r, 0.0008, r * 0.8, sides=5) | Rod(p + d * L * 0.6, p + d * L, r * 0.82, 0.0004, 0.0006, sides=5))
    return Union(k)


def sacs():
    """Lit spore sacs swelling out of the tissue: the dots that read from the tactical camera."""
    k = []
    for x, y, z, r in [(-0.005, 1.085, -0.250, 0.022), (0.022, 1.195, -0.232, 0.029), (-0.040, 1.165, -0.232, 0.018), (-0.062, 1.225, -0.195, 0.021), (0.0, 1.325, -0.155, 0.036), (0.045, 1.300, -0.155, 0.021),
                       (-0.095, 1.375, -0.050, 0.028), (-0.060, 1.395, -0.030, 0.020), (0.018, 1.415, -0.050, 0.025), (-0.128, 1.398, 0.005, 0.018)]:
        o = norm((x * 1.5, (y - 1.1) * 1.4, -0.12))
        k.append(Ball(np.array((x, y, z)) + o * 0.008, (r * 0.92, r * 1.12, r * 0.92), frame(o)))
    h = J["Head"]
    k += [Ball(h + [0.002, 0.140, 0.050], 0.017), Ball(h + [-0.030, 0.158, 0.012], 0.022), Ball(h + [-0.088, 0.075, -0.035], 0.019), Ball(h + [0.028, 0.140, -0.058], 0.018)]
    return Union(k, 0.006).disp(lambda P: (fbm(P, 45, 2) - 0.5) * 0.006, 0.004)


def eyes():
    c = J["Head"]
    return Union([Ball(c + [s * 0.029, 0.033, 0.084], 0.0085) for s in (1, -1)])


def throat():
    c = J["Head"]
    k = [Ball(c + [0, -0.045, 0.045], (0.032, 0.024, 0.03))]
    for s in (1, -1):      # torn cheek strings between skull and jaw
        for i in range(3):
            a = c + [s * (0.050 - 0.004 * i), -0.012 - 0.004 * i, 0.030 + 0.022 * i]
            k.append(tube([a, a + [s * 0.008, -0.03, 0.004], a + [s * 0.006, -0.062 - 0.008 * i, -0.004]], [0.0042, 0.0022, 0.0038], n=5))
    return Union(k)


def skin_detail(P):
    return ridge(P, 60, 3, off=1) ** 4 * 0.0011 + (fbm(P, 230, 2) - 0.5) * 0.0009 + ridge(P, 15, 2, off=2) ** 14 * 0.0022


def cloth_detail(P):
    return (fbm(P, 190, 3, s=(1, 0.5, 1)) - 0.5) * 0.0016 + ridge(P, 34, 2, off=6) ** 5 * 0.0016


def black_hands(P):
    """How far down the arms and legs the rot has climbed."""
    out = np.zeros(len(P), F)
    for s, reach in (("l", 0.30), ("r", 0.62)):
        for a, b in ((J["lowerarm_" + s], J["hand_" + s]),):
            d = norm(b - a).astype(F)
            t = (P - F(b)) @ d
            m = (np.abs(P[:, 0]) > 0.24) & ((P[:, 0] > 0) == (s == "l"))
            out = np.where(m, smooth(-reach, 0.03, t), out)
    return np.maximum(out, smooth(0.42, 0.10, P[:, 1]) * 0.9)


def near_bloom(P):
    d = np.full(len(P), 1.0, F)
    for p in SPINE + [tuple(J["Head"] + [-0.035, 0.11, -0.03]), tuple(J["upperarm_r"] + [0.02, 0.02, -0.03])]:
        d = np.minimum(d, np.linalg.norm(P - F(p), axis=1))
    return smooth(0.13, 0.05, d)


def gore(c):
    c.col[:] = M.rgb("4a1714") * (0.6 + 0.8 * fbm(c.P, 60, 3))[:, None]
    c.rough[:] = 0.25


def head_paint(c):
    M.flesh("9a9482", limb=lambda P: smooth(0.10, 0.0, np.linalg.norm((P - F(J["Head"] + [0, -0.05, 0.10])) * F([1, 1, 0.8]), axis=1)) * 0.75, bloom=near_bloom)(c)


def oxblood(c):
    M.cloth("4c2622", var=0.6, fade="7d6656", dust=0.6)(c)
    # a worn reflective band round the shin and the chest
    P = c.P
    band = smooth(0.012, 0.009, np.abs(P[:, 1] - 0.415 - 0.02 * P[:, 2])) * (P[:, 0] > 0) + smooth(0.014, 0.011, np.abs(P[:, 1] - 1.19 + 0.15 * P[:, 2])) * (P[:, 1] > 0.9)
    c.col = M.mix(c.col, M.rgb("a89f7c") * (0.6 + 0.5 * fbm(P, 50, 3))[:, None], band * smooth(0.36, 0.5, fbm(P, 28, 3, off=3)) * 0.9)


def parts():
    b = torso()
    arm_b = lambda s: ["spine_03", "clavicle_" + s, "upperarm_" + s, "lowerarm_" + s, "hand_" + s] + ["claw%d%s_%s" % (i, k, s) for i in range(4) for k in "ab"]
    leg_b = lambda s: ["pelvis", "thigh_" + s, "calf_" + s, "foot_" + s, "ball_" + s]
    skin = M.flesh("9a9482", limb=black_hands, bloom=near_bloom)
    shirt_, shirt_in = shirt(b)
    out = [
        Part("torso", b, skin, ["pelvis", "spine_01", "spine_02", "spine_03", "neck_01", "clavicle_l", "clavicle_r"], 0.006, 4200, detail=skin_detail, soft=0.045),
        Part("head", head(), head_paint, ["neck_01", "Head"], 0.0035, 2600, detail=skin_detail, uv=1.7, soft=0.02),
        Part("teeth", teeth(), M.bone(), "Head", 0.002, 420, uv=1.2),
        Part("eyes", eyes(), M.glowing("8ff5dc", 1, 0.75), "Head", 0.003, 120, hide=False),
        Part("throat", throat(), gore, "Head", 0.0025, 420),
        Part("shirt", shirt_, oxblood, ["pelvis", "spine_01", "spine_02", "spine_03", "clavicle_l", "upperarm_l"], 0.0045, 3400, detail=cloth_detail, soft=0.04, hide=False, drop=shirt_in),
        Part("bloom_back", bloom_back(), M.growth(), ["pelvis", "spine_01", "spine_02", "spine_03", "neck_01"], 0.004, 3600, soft=0.04),
        Part("bloom_head", bloom_head(), M.growth(glow=0.5), "Head", 0.0035, 2400, uv=1.3),
        Part("shards", shards(), M.crystal(0.7), ["spine_01", "spine_02", "spine_03", "Head"], 0.0025, 500, soft=0.004),
        Part("sacs", sacs(), M.sac(), ["spine_01", "spine_02", "spine_03", "neck_01", "Head"], 0.004, 900, uv=0.6, soft=0.01),
        Part("arm_plates", arm_plates(), M.bone("a89a7c"), ["upperarm_r", "lowerarm_r"], 0.0035, 1500, soft=0.01),
    ]
    for s in "lr":
        tr, tr_in = trousers(s)
        out += [
            Part("arm_" + s, arm(s), skin, arm_b(s), 0.0045, 3000, detail=skin_detail, uv=1.1, soft=0.018),
            Part("claws_" + s, claws(s), M.bone("6b5f4c", "1d1814"), ["claw%db_%s" % (i, s) for i in range(4)], 0.0025, 700, uv=1.1, soft=0.004),
            Part("jaw_" + s, jaw(s), M.flesh("7d5a4c", limb=lambda P: smooth(-0.04, 0.12, F(J["Head"][1] - 0.10) - P[:, 1]) * 0.8, wet=0.6), "jaw_" + s, 0.0035, 420, detail=skin_detail, uv=1.4),
            Part("jaw_teeth_" + s, jaw_teeth(s), M.bone(), "jaw_" + s, 0.002, 220, uv=1.2),
            Part("leg_" + s, leg(s), skin, leg_b(s), 0.005, 2600, detail=skin_detail, soft=0.03),
            Part("trousers_" + s, tr, oxblood, leg_b(s)[:4], 0.0045, 2800, detail=cloth_detail, soft=0.035, hide=False, drop=tr_in),
        ]
    return out


# --- movement ----------------------------------------------------------------------------------
# It never stands still: the weight rolls from foot to foot, the head ticks towards sounds. It
# runs like an animal, hands and feet, and strikes by hurling the big arm over the top.

from anim import Clip, keys  # noqa: E402

SPINE_B = ["spine_01", "spine_02", "spine_03"]
SPR = {"jaw_l": (260, 14, 1.0), "jaw_r": (230, 13, 1.0)}
FOOT = {s: J["foot_" + s] for s in "lr"}
HAND = {s: J["hand_" + s] for s in "lr"}


def feet(p, s, pos, pitch=0.0, toe=0.0, yaw=0.0, knee=None):
    """Plants a leg: `pos` is the ankle, `pitch` tips the foot toe-down, `toe` bends the toes back."""
    sx = 1 if s == "l" else -1
    p.reach("thigh_" + s, "calf_" + s, "foot_" + s, pos, knee if knee is not None else (sx * 0.25, 0, 1))
    p.aim("foot_" + s, euler(pitch, yaw + sx * 6))
    p.aim("ball_" + s, euler(pitch + toe, yaw + sx * 6))


def hands(p, s, pos, elbow=None, wrist=None, curl=0.0, spread=0.0):
    sx = 1 if s == "l" else -1
    p.reach("upperarm_" + s, "lowerarm_" + s, "hand_" + s, pos, elbow if elbow is not None else (sx * 0.8, 0.1, -1), rest_pole=(0, 0, -1))
    if wrist is not None:
        p.aim("hand_" + s, wrist)
    for i in range(4):
        k = -1 if i == 3 else 1
        p.turn("claw%da_%s" % (i, s), z=-sx * curl * k, x=(i - 1) * spread if i < 3 else 0)
        p.turn("claw%db_%s" % (i, s), z=-sx * curl * 0.9 * k)


def claw_wrist(s, bow=0.0, roll=0.0, yaw=0.0):
    return euler(bow, yaw, roll)


def crouched(p, t, breath=1.0):
    """The hunting stance every clip starts from: low, wide, the big arm hanging."""
    p.move("pelvis", (0, -0.075, -0.03))
    p.turn("pelvis", x=8)
    p.spread(SPINE_B, x=10)
    p.turn("Head", x=-14)


def idle(t, p):
    L = 3.2
    w = 2 * math.pi * t / L
    sway = math.sin(w)
    br = math.sin(w * 2)
    crouched(p, t)
    p.move("pelvis", (0.028 * sway, -0.012 * abs(sway) + 0.004 * br, 0))
    p.turn("pelvis", y=5 * sway, z=-2.5 * sway)
    p.spread(SPINE_B, x=2.2 * br, y=-9 * sway, z=3 * sway)
    p.turn("clavicle_l", z=3 * br)
    p.turn("clavicle_r", z=-3 * br)
    tick = keys({0: 0, 0.55: 0, 0.66: 17, 1.3: 15, 1.42: -4, 2.1: -6, 2.2: -20, 2.75: -18, 2.88: 0}, L)(t)      # quick bird-like looks
    roll = keys({0: 0, 0.55: 0, 0.7: -14, 1.35: -11, 1.45: 5, 2.1: 4, 2.22: 13, 2.8: 10, 2.95: 0}, L)(t)
    p.turn("neck_01", y=tick * 0.4 + 5 * sway)
    p.turn("Head", y=tick, z=roll)
    gape = keys({0: 0, 1.42: 0, 1.55: 1, 1.9: 0.7, 2.2: 0}, L)(t)
    p.turn("jaw_l", y=7 * gape, x=-6 * gape)
    p.turn("jaw_r", y=-7 * gape, x=-6 * gape)
    feet(p, "l", FOOT["l"] + [0.06, 0, 0.13], yaw=8)
    feet(p, "r", FOOT["r"] + [-0.05, 0, -0.07], yaw=-10)
    b = p.at("spine_03") - J["spine_03"]
    twitch = keys({0: 0, 0.9: 0, 0.98: 1, 1.1: 0.2, 1.2: 0.9, 1.4: 0, 2.5: 0}, L)(t)
    hands(p, "l", HAND["l"] + b * [1, 1, 0.8] + [0.03, 0.10 + 0.012 * br, 0.12], curl=16 + 6 * br, wrist=euler(-10, 0, 0))
    hands(p, "r", HAND["r"] + b * [1, 1, 0.8] + [-0.05, -0.05 + 0.008 * br, 0.05 + 0.02 * sway], curl=6 + 14 * twitch, spread=5 + 4 * twitch, wrist=euler(-14, 0, 4))


STRIDE = 0.483      # two footfalls of the unit view at 13 rad/s


def run(t, p):
    """A bounding gallop: both hands land, the back coils, the legs swing through past them."""
    u = t / STRIDE
    w = 2 * math.pi * u
    c = keys                                       # phase tables, looped over one stride
    air = c({0.0: 0.02, 0.18: -0.085, 0.42: 0.045, 0.62: 0.085, 0.86: 0.02}, 1.0)(u)
    pitch = c({0.0: 40, 0.2: 48, 0.5: 32, 0.75: 27}, 1.0)(u)          # hips up over the arms, then chest up
    coil = c({0.0: -6, 0.25: 16, 0.5: 24, 0.78: -14}, 1.0)(u)
    p.move("pelvis", (0.0, -0.20 + air, -0.05 + 0.04 * math.sin(w)))
    p.turn("pelvis", x=pitch, y=6 * math.sin(w), z=3 * math.cos(w))
    p.spread(SPINE_B, x=coil + 6, y=-10 * math.sin(w))
    p.turn("neck_01", x=-26 - coil * 0.4)
    p.turn("Head", x=-28 - (pitch - 36) * 0.8 - coil * 0.3, z=5 * math.sin(w))
    p.turn("jaw_l", y=9, x=-10)
    p.turn("jaw_r", y=-9, x=-10)
    hip = p.at("pelvis")
    chest = p.at("spine_03")
    for s, off in (("r", 0.0), ("l", 0.11)):       # arms: contact, pull back, recover forward
        sx = 1 if s == "l" else -1
        q = (u - off) % 1.0
        z = c({0.0: 0.52, 0.30: -0.12, 0.42: -0.20, 0.72: 0.22, 0.92: 0.60}, 1.0)(q)
        y = c({0.0: 0.135, 0.12: 0.12, 0.30: 0.17, 0.48: 0.46, 0.72: 0.56, 0.92: 0.27}, 1.0)(q)
        cur = c({0.0: -14, 0.15: -20, 0.35: 26, 0.6: 34, 0.9: -8}, 1.0)(q)
        tip = c({0.0: -62, 0.2: -40, 0.36: 22, 0.6: 34, 0.88: -46}, 1.0)(q)
        hands(p, s, (sx * 0.21, y, chest[2] + z), elbow=(sx * 1.0, 0.25, -0.7), curl=cur, spread=5, wrist=euler(tip, 0, 0))
    for s, off in (("l", 0.42), ("r", 0.53)):      # legs: land under the chest, drive back, tuck
        sx = 1 if s == "l" else -1
        q = (u - off) % 1.0
        z = c({0.0: 0.36, 0.30: -0.38, 0.42: -0.52, 0.68: -0.05, 0.90: 0.42}, 1.0)(q)
        y = c({0.0: 0.155, 0.12: 0.15, 0.30: 0.22, 0.46: 0.44, 0.70: 0.40, 0.90: 0.24}, 1.0)(q)
        pt = c({0.0: -6, 0.12: 0, 0.30: 38, 0.44: 66, 0.70: 30, 0.90: -14}, 1.0)(q)
        toe = c({0.0: 4, 0.15: 0, 0.30: -34, 0.42: -10, 0.7: 10}, 1.0)(q)
        feet(p, s, (sx * 0.155, y, hip[2] + 0.06 + z), pitch=pt, toe=toe, knee=(sx * 0.35, 0.25, 1))


def attack(t, p):
    """Over-the-top rake: rears back off the front foot, throws the whole body behind the claw at
    0.34 s, drags it through and is left hanging over it."""
    wind = keys({0: 0, 0.22: 1, 0.30: 0.95, 0.38: 0, 0.9: 0})(t)
    hit = keys({0: 0, 0.27: 0, 0.36: 1, 0.52: 1, 0.95: 0})(t)
    thru = keys({0: 0, 0.33: 0, 0.46: 1, 0.62: 0.9, 0.95: 0})(t)
    crouched(p, t)
    p.move("pelvis", (0, 0.03 * wind - 0.09 * hit, -0.14 * wind + 0.27 * hit))
    p.turn("pelvis", x=-12 * wind + 14 * hit, y=-26 * wind + 24 * hit)
    p.spread(SPINE_B, x=-34 * wind + 30 * hit + 10 * thru, y=-34 * wind + 44 * hit, z=-10 * wind + 12 * hit)
    p.turn("Head", x=20 * wind - 30 * hit, y=34 * wind - 38 * hit)
    g = max(wind, hit)
    p.turn("jaw_l", y=20 * g, x=-22 * g)
    p.turn("jaw_r", y=-20 * g, x=-22 * g)
    feet(p, "l", FOOT["l"] + [0.06, 0.05 * keys({0: 0, 0.2: 0, 0.29: 1, 0.36: 0, 0.72: 0, 0.82: 0.7, 0.95: 0})(t), 0.13 + 0.26 * hit], yaw=8, pitch=-10 * keys({0: 0, 0.29: 1, 0.36: 0})(t))
    feet(p, "r", FOOT["r"] + [-0.05, 0.05 * hit, -0.07 + 0.03 * hit], yaw=-22, pitch=34 * hit, toe=-34 * hit)
    ch = p.at("spine_03")
    rest = HAND["r"] + (ch - J["spine_03"]) * [1, 1, 0.8] + [-0.05, -0.05, 0.05]
    path = keys({0: rest, 0.13: ch + [-0.46, 0.02, -0.22], 0.25: ch + [-0.36, 0.52, -0.30], 0.31: ch + [-0.24, 0.62, 0.10], 0.36: ch + [-0.06, 0.12, 0.62],
                 0.43: ch + [0.20, -0.38, 0.46], 0.55: ch + [0.26, -0.52, 0.24], 0.95: rest})(t)
    curl = keys({0: 6, 0.22: -22, 0.34: -12, 0.42: 34, 0.6: 30, 0.95: 6})(t)
    tip = keys({0: -14, 0.2: -60, 0.31: -120, 0.37: -70, 0.45: 4, 0.6: 10, 0.95: -14})(t)
    hands(p, "r", path, elbow=(-1, 0.4, -0.5), curl=curl, spread=5 + 7 * wind, wrist=euler(tip, 24 * thru, 4))
    left = HAND["l"] + (ch - J["spine_03"]) * [1, 1, 0.8] + [0.03, 0.10, 0.12]
    hands(p, "l", left + np.array([0.10, 0.16, 0.18]) * wind + np.array([0.14, 0.06, -0.38]) * hit, curl=16 + 20 * hit, wrist=euler(-10 + 30 * hit))


def hit(t, p):
    """Snapped back by the round: the chest folds round it, the head whips late, it claws back."""
    k = keys({0: 0, 0.07: 1, 0.16: 0.75, 0.34: 0.18, 0.5: 0})(t)
    late = keys({0: 0, 0.05: 0, 0.14: 1, 0.27: 0.35, 0.5: 0})(t)
    crouched(p, t)
    p.move("pelvis", (0.02 * k, -0.07 * k, -0.13 * k))
    p.turn("pelvis", x=-10 * k, y=-12 * k)
    p.spread(SPINE_B, x=-30 * k + 12 * late, y=-26 * k, z=10 * k)
    p.turn("Head", x=26 * late - 16 * k, y=20 * late, z=-16 * late)
    p.turn("jaw_l", y=16 * late, x=-14 * late)
    p.turn("jaw_r", y=-16 * late, x=-14 * late)
    feet(p, "l", FOOT["l"] + [0.06, 0, 0.13], yaw=8, pitch=-8 * k)
    step = keys({0: 0, 0.05: 0, 0.16: 1, 0.34: 1, 0.5: 0})(t)
    feet(p, "r", FOOT["r"] + [-0.05, 0.05 * math.sin(math.pi * step), -0.07 - 0.13 * step], yaw=-14)
    b = p.at("spine_03") - J["spine_03"]
    hands(p, "l", HAND["l"] + b * [1, 1, 0.8] + [0.03, 0.10, 0.12] + np.array([0.16, 0.20, 0.14]) * late, curl=16 - 26 * late, wrist=euler(-10 - 30 * late))
    hands(p, "r", HAND["r"] + b * [1, 1, 0.8] + [-0.05, -0.05, 0.05] + np.array([-0.16, 0.16, 0.20]) * late, curl=6 - 20 * late, spread=8, wrist=euler(-14 - 30 * late))


def leap(t, p):
    """Airborne, limbs thrown wide, claws out."""
    k = keys({0: 0, 0.16: 1, 0.5: 1, 0.7: 0.3})(t)
    crouched(p, t)
    p.turn("pelvis", x=24 * k)
    p.spread(SPINE_B, x=-22 * k)
    p.turn("Head", x=-12 * k)
    p.turn("jaw_l", y=20 * k, x=-20 * k)
    p.turn("jaw_r", y=-20 * k, x=-20 * k)
    h, ch = p.at("pelvis"), p.at("spine_03")
    feet(p, "l", h + [0.17, -0.42 - 0.1 * (1 - k), -0.38 * k], pitch=60 * k, knee=(0.5, 0, 1))
    feet(p, "r", h + [-0.17, -0.36 - 0.1 * (1 - k), -0.22 * k], pitch=50 * k, knee=(-0.5, 0, 1))
    hands(p, "l", ch + [0.40, 0.18 * k - 0.2, 0.42], curl=-18, wrist=euler(-60 * k))
    hands(p, "r", ch + [-0.42, 0.40 * k - 0.2, 0.36], curl=-20, spread=8, wrist=euler(-80 * k))


def death(t, p):
    """The strings are cut: knees go, it pitches forward over them, one arm gropes and gives up."""
    drop = keys({0: 0, 0.10: 0.05, 0.42: 1.0, 1.6: 1.0})(t)
    fall = keys({0: 0, 0.30: 0.06, 0.74: 1.02, 0.84: 0.97, 0.95: 1.0, 1.6: 1.0})(t)
    snap = keys({0: 0, 0.07: 1, 0.30: 0.35, 0.6: 0})(t)
    crouched(p, t)
    s0 = 1 - drop
    y = 0.90 + (0.375 - 0.90 + 0.075) * drop + (0.125 - 0.375) * fall
    p.off[p.i("pelvis")] = np.array([0.03 * fall, y - 0.90 - 0.075, -0.03 + 0.10 * drop + 0.05 * fall - 0.10 * snap])
    p.fk()
    p.turn("pelvis", x=-16 * snap + 12 * drop + 64 * fall, y=14 * fall, z=6 * fall)
    p.spread(SPINE_B, x=-26 * snap + 18 * drop * (1 - fall) - 26 * fall, y=-24 * snap + 6 * fall)
    p.turn("neck_01", x=10 * drop - 18 * fall)
    p.turn("Head", x=22 * snap + 18 * drop * (1 - fall) - 14 * fall, y=52 * fall, z=-12 * fall)
    p.turn("jaw_l", y=18 * snap + 6 * fall, x=-14 * snap)
    p.turn("jaw_r", y=-18 * snap - 14 * fall, x=-14 * snap)
    h = p.at("pelvis")
    for s in "lr":
        sx = 1 if s == "l" else -1
        a = FOOT[s] + ([0.06, 0, 0.13] if s == "l" else [-0.05, 0, -0.07])
        kneel = np.array([sx * 0.20, 0.085, h[2] - 0.36 + 0.06 * sx])
        out = np.array([sx * 0.22 + 0.03, 0.075, h[2] - 0.74 + (0.12 if s == "r" else 0)])
        e = a * (1 - drop) + kneel * drop * (1 - fall) + out * drop * fall
        e[1] = max(e[1], 0.075)
        feet(p, s, e, pitch=70 * drop + 8 * fall, toe=-10 * drop * (1 - fall), yaw=sx * 14 * fall, knee=(sx * 0.5, -0.25 * drop, 1 - 0.55 * fall))
    ch = p.at("spine_03")
    b = ch - J["spine_03"]
    grope = keys({0: 0, 0.85: 0, 1.02: 1, 1.22: 0.25, 1.45: 0})(t)
    for s in "lr":
        sx = 1 if s == "l" else -1
        idle_h = HAND[s] + b * [1, 1, 0.8] + ([0.03, 0.10, 0.12] if s == "l" else [-0.05, -0.05, 0.05])
        fling = ch + [sx * 0.42, 0.10, 0.18]
        floor = np.array([sx * (0.36 if s == "l" else 0.30), 0.055, ch[2] + (0.10 if s == "l" else 0.46)])
        e = idle_h * (1 - snap) + fling * snap
        e = e * (1 - fall) + (floor + [0, 0.05 * grope * (s == "r"), 0.05 * grope * (s == "r")]) * fall
        e[1] = max(e[1], 0.05)
        hands(p, s, e, elbow=(sx * 1.0, 0.35, -0.4), curl=14 * (1 - fall) + (10 - 26 * grope * (s == "r")) * fall, spread=5, wrist=euler(-14 - 72 * fall, sx * 8 * fall, 0))


def clips(sk):
    return [Clip("Runner_Idle", sk, 3.2, idle, loop=True, springs=SPR), Clip("Runner_Run", sk, STRIDE, run, loop=True, springs=SPR),
            Clip("Runner_Attack", sk, 0.95, attack, springs=SPR), Clip("Runner_HitReact", sk, 0.5, hit, springs=SPR),
            Clip("Runner_Jump", sk, 0.7, leap, springs=SPR), Clip("Runner_Death", sk, 1.6, death, springs=SPR)]
