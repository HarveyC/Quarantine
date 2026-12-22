"""What the infected have in common: a starved human body built from a table of joints, and the
stances and gaits it moves with. Each creature (spitter.py, leaper.py, ...) gives its own joints and
girths, then sculpts what the Source did to it over the top.

A Body is described by its left side; `right` overrides joints that differ on the right."""
import math

import numpy as np

import paint as M
from anim import keys
from build import Part, Skeleton
from runner import garment, shelf  # noqa: F401  (used by the creatures)
from sdf import Ball, Cone, F, Plate, Union, cells, curve, euler, fbm, frame, noise, norm, ridge, smooth, tube

MID = ("pelvis", "spine_01", "spine_02", "spine_03", "neck_01", "Head")
SPINE = ["spine_01", "spine_02", "spine_03"]
LIMB = ("clavicle", "upperarm", "lowerarm", "hand", "thigh", "calf", "foot", "ball")


def side(s):
    return 1 if s == "l" else -1


class Body:
    def __init__(self, joints, right=None, arm=1.0, leg=1.0, hand=1.0, hand_r=None, arm_r=None, claw=1.0, toes=1.0, fingers=3):
        """arm, leg: girth of the limbs; hand: size of the hands; claw: length of the nails."""
        J = {}
        for k, p in joints.items():
            if k in MID:
                J[k] = np.array(p, float)
            else:
                J[k + "_l"] = np.array(p, float)
                J[k + "_r"] = np.array((right or {}).get(k, p), float) * [-1, 1, 1]
        self.J = J
        self.arm_g = {"l": arm, "r": arm if arm_r is None else arm_r}
        self.leg_g = leg
        self.hand_g = {"l": hand, "r": hand if hand_r is None else hand_r}
        self.claw, self.toes, self.fingers = claw, toes, fingers

    def __getitem__(self, k):
        return self.J[k]

    # --- skeleton ---

    def finger(self, s, i):
        """Root, middle and tip of finger `i`; the last one is the thumb."""
        x, h = side(s), self["hand_" + s]
        d = norm(h - self["lowerarm_" + s])
        big, n = self.hand_g[s], self.fingers
        ac = norm(np.cross(d, (x, 0, 0)))
        o = np.array([x, 0, 0.0])
        if i == n:
            r = h + d * 0.035 * big + ac * 0.03 * big - o * 0.012
            m = r + (d * 0.045 + ac * 0.03 - o * 0.02) * big
            return r, m, m + (d * 0.075 + ac * 0.005 - o * 0.03) * big * self.claw
        c = ((n - 1) / 2 - i) * 0.026 * big
        r = h + d * 0.085 * big + ac * c
        m = r + (d * 0.062 + o * 0.022) * big + ac * c * 0.45
        return r, m, m + (d * 0.115 - o * 0.052) * big * self.claw + ac * c * 0.5

    def skeleton(self):
        J, sk = self.J, Skeleton()
        sk.add("root", None, (0, 0, 0))

        def ax(a, b, z=(0, 0, 1)):
            return frame(J[b] - J[a], z)
        for a, b, par in (("pelvis", "spine_01", "root"), ("spine_01", "spine_02", "pelvis"), ("spine_02", "spine_03", "spine_01"), ("spine_03", "neck_01", "spine_02"), ("neck_01", "Head", "spine_03")):
            sk.add(a, par, J[a], ax(a, b), tail=J[b])
        sk.add("Head", "neck_01", J["Head"], np.eye(3), tail=J["Head"] + [0, 0.12, 0.05])
        sk.add("muzzle", "Head", J["Head"] + [0, 0, 0.12])
        for s in "lr":
            up = [n + "_" + s for n in LIMB]
            sk.add(up[0], "spine_03", J[up[0]], ax(up[0], up[1]))
            sk.add(up[1], up[0], J[up[1]], ax(up[1], up[2]))
            sk.add(up[2], up[1], J[up[2]], ax(up[2], up[3]))
            d = J[up[3]] - J[up[2]]
            sk.add(up[3], up[2], J[up[3]], frame(d), tail=J[up[3]] + norm(d) * 0.09 * self.hand_g[s])
            for i in range(self.fingers + 1):
                r, m, t = self.finger(s, i)
                sk.add("claw%da_%s" % (i, s), up[3], r, frame(m - r), tail=m)
                sk.add("claw%db_%s" % (i, s), "claw%da_%s" % (i, s), m, frame(t - m), tail=t)
            sk.add(up[4], "pelvis", J[up[4]], ax(up[4], up[5]))
            sk.add(up[5], up[4], J[up[5]], ax(up[5], up[6]))
            sk.add(up[6], up[5], J[up[6]], ax(up[6], up[7], (0, 1, 0)))
            sk.add(up[7], up[6], J[up[7]], frame((0, 0, 1), (0, 1, 0)), tail=J[up[7]] + [0, 0, 0.09 * self.toes])
        return sk

    def arm_bones(self, s):
        return ["spine_03"] + [n + "_" + s for n in LIMB[:4]] + ["claw%d%s_%s" % (i, k, s) for i in range(self.fingers + 1) for k in "ab"]

    def leg_bones(self, s):
        return ["pelvis"] + [n + "_" + s for n in LIMB[4:]]

    # --- anatomy ---

    def arm(self, s, k=0.02):
        x, g = side(s), self.arm_g[s]
        sh, el, wr = self["upperarm_" + s], self["lowerarm_" + s], self["hand_" + s]
        L1, L2 = np.linalg.norm(el - sh), np.linalg.norm(wr - el)
        d1, d2 = norm(el - sh), norm(wr - el)
        o = np.array([x, 0, 0.0])
        f = np.array([0, 0, 1.0]) * g
        hg = self.hand_g[s]
        u = [Cone(sh, el, 0.037 * g, 0.027 * g)]
        u += [(Ball(sh + d1 * 0.02 + o * 0.008 * g, (0.046 * g, 0.058 * g, 0.05 * g), frame(d1)), 0.03)]
        u += [(Cone(sh + d1 * L1 * 0.25 + f * 0.018, sh + d1 * L1 * 0.74 + f * 0.016, 0.029 * g, 0.020 * g), 0.018)]
        u += [(Cone(sh + d1 * L1 * 0.22 - f * 0.02, el - d1 * 0.03 - f * 0.012, 0.029 * g, 0.014 * g), 0.014)]
        u += [(Ball(el - f * 0.010, (0.025 * g, 0.027 * g, 0.028 * g)), 0.015)]
        u += [(Cone(el, wr, 0.024 * g, 0.019 * (g + hg) / 2), 0.02)]
        u += [(Cone(el + d2 * L2 * 0.14 + o * 0.012 * g, el + d2 * L2 * 0.5 + o * 0.008 * g, 0.034 * g, 0.016 * g), 0.016)]
        u += [(Cone(el + d2 * 0.03 - o * 0.010 * g, wr - d2 * 0.03 - o * 0.008 * g, 0.016 * g, 0.009 * g), 0.012)]
        u += [(Cone(el + d2 * 0.02 + f * 0.024, el + d2 * L2 * 0.6 + f * 0.016, 0.022 * g, 0.010 * g), 0.010)]
        u += [(Cone(el + d2 * 0.04 - f * 0.022, wr - d2 * 0.02 - f * 0.012, 0.017 * g, 0.008 * g), 0.008)]
        u += [(Ball(wr + d2 * 0.048 * hg, (0.021 * hg, 0.055 * hg, 0.037 * hg), frame(d2)), 0.02)]
        for i in range(self.fingers + 1):
            r, m, t = self.finger(s, i)
            u += [(Cone(wr + d2 * 0.03 * hg, r, 0.012 * hg, 0.0125 * hg), 0.012), (Cone(r, m, 0.0118 * hg, 0.0098 * hg), 0.006), (Ball(r, 0.0145 * hg), 0.008), (Ball(m, 0.0115 * hg), 0.006)]
        return Union(u, k)

    def claws(self, s, thick=1.0):
        k, g = [], self.hand_g[s] * thick
        for i in range(self.fingers + 1):
            r, m, t = self.finger(s, i)
            d = norm(t - m)
            c = m + (t - m) * 0.55 + norm(m - r) * 0.022 * g
            k.append(tube([m - d * 0.01, c, t], [0.0105 * g, 0.009 * g, 0.0012], flat=(0.55, 1.15), k=0.002, n=6))
        return Union(k)

    def leg(self, s, toe_len=(0.086, 0.078, 0.07, 0.06, 0.05)):
        x, g = side(s), self.leg_g
        hp, kn, an, ba = (self[n + "_" + s] for n in LIMB[4:])
        L1, L2 = np.linalg.norm(kn - hp), np.linalg.norm(an - kn)
        d1, d2 = norm(kn - hp), norm(an - kn)
        f = np.array([0, 0, 1.0]) * g
        u = [Cone(hp, kn, 0.062 * g, 0.036 * g)]
        u += [(Cone(hp + d1 * L1 * 0.2 + f * 0.022, kn - d1 * L1 * 0.21 + f * 0.012, 0.044 * g, 0.026 * g), 0.03)]
        u += [(Cone(hp + d1 * L1 * 0.24 - f * 0.03, kn - d1 * 0.05 - f * 0.02, 0.036 * g, 0.016 * g), 0.03)]
        u += [(Ball(kn + f * 0.016 + [0, 0.004, 0], np.array((0.031, 0.037, 0.028)) * g), 0.015)]
        u += [(Cone(kn, an, 0.031 * g, 0.023 * g), 0.02), (Cone(kn + d2 * 0.03 + f * 0.014, an - d2 * 0.05 + f * 0.012, 0.018 * g, 0.010 * g, (0.7, 1)), 0.01)]
        u += [(Cone(kn + d2 * L2 * 0.12 - f * 0.020, kn + d2 * L2 * 0.47 - f * 0.016, 0.043 * g, 0.016 * g), 0.018)]
        u += [(Cone(kn + d2 * L2 * 0.5 - f * 0.018, an + [0, -0.015, -0.024], 0.010 * g, 0.011 * g), 0.012)]
        u += [(Ball(an + [0, -0.022, -0.020], np.array((0.020, 0.028, 0.024)) * g), 0.035)]
        u += [(Ball(an + [x * 0.018 * g, 0, 0.005], 0.014 * g), 0.012), (Ball(an + [-x * 0.018 * g, 0.005, 0.005], 0.014 * g), 0.012)]
        u += [(Cone(an + [0, -0.015, 0.0], ba + [0, 0.008, 0], 0.026 * g, 0.021 * g, (1.25, 0.9)), 0.02)]
        for i in range(5):
            o = (i - 2) * 0.0185 * x * g
            L = toe_len[i if x < 0 else i] * self.toes
            r = [0.0135, 0.0105, 0.010, 0.0095, 0.009][i] * g
            a = ba + [-o, 0.004, 0.0]
            u += [(Cone(a, a + [-o * 0.25, -0.004, L * 0.55], r * 1.05, r), 0.012), (Cone(a + [-o * 0.25, -0.004, L * 0.55], a + [-o * 0.35, -0.018, L], r, r * 0.6), 0.004)]
        return Union(u, 0.025)

    def trunk(self, chest=(0.150, 0.185, 0.112), waist=0.08, hips=0.135, g=1.0, knuckles=0.014, blades=True, ribs=0.0105):
        """Ribcage, sunken belly, pelvis, the sinews to the shoulders, and the knots of the spine."""
        J = self.J
        up = norm(J["neck_01"] - J["spine_02"])
        back = norm(np.cross(up, (1, 0, 0)))
        back = back if back[2] < 0 else -back
        c = J["spine_02"] * 0.35 + J["spine_03"] * 0.65 - back * 0.03
        w, h, dp = chest
        R = frame(up)
        k = [Ball(c, chest, R), (Ball(c + up * h * 0.45, (w * 1.08, h * 0.55, dp * 0.9), R), 0.06)]
        k += [(Cone(J["pelvis"] + [0, 0.03, 0], J["spine_02"] - back * 0.015, waist, waist * 1.03, (1.12, 0.82)), 0.09)]
        k += [(Ball(J["pelvis"] + [0, 0, 0.01], (hips, 0.085 * g, hips * 0.68), euler(15)), 0.05)]
        for x in (1, -1):
            s = "l" if x > 0 else "r"
            sh, ne = J["upperarm_" + s], J["neck_01"]
            k += [(Ball(J["pelvis"] + [x * hips * 0.73, 0.055, 0.035], np.array((0.038, 0.055, 0.055)) * g, euler(10, 0, x * -25)), 0.03)]
            k += [(Ball(J["pelvis"] + [x * hips * 0.44, -0.04, -0.055 * g], np.array((0.062, 0.075, 0.055)) * g), 0.05)]
            k += [(Cone(sh + up * 0.03, ne + up * 0.03, 0.03 * g, 0.022 * g), 0.05)]
            k += [(Cone(sh - back * 0.02 * g, c - back * dp * 0.85 + up * h * 0.25 + [x * w * 0.3, 0, 0], 0.032 * g, 0.02 * g, (1, 0.6)), 0.04)]
            k += [(Cone(sh - up * 0.03, c + [x * w * 0.72, 0, 0] - up * h * 0.5 + back * dp * 0.4, 0.034 * g, 0.016 * g), 0.05)]
            k += [(Cone(ne - up * 0.02 - back * 0.02 + [x * 0.03, 0, 0], sh + up * 0.03 - back * 0.03, 0.012 * g, 0.014 * g), 0.018)]
            k += [(Cone(J["pelvis"] + back * hips * 0.45 + [x * 0.03, 0.04, 0], J["spine_03"] + back * dp * 0.8 + [x * 0.03, 0, 0], 0.022 * g, 0.026 * g), 0.03)]
            if blades:
                b = c + back * dp * 0.92 + up * h * 0.32 + np.array([x * w * 0.62, 0, 0])
                k += [(Plate([(-0.035, 0.09), (0.05, 0.075), (0.012, -0.085)], 0.018, b, frame(up, back) @ euler(-12, 0, 0) @ np.diag([-x, 1, 1]), e=0.008, rc=0.012), 0.035)]
        spine = [J["pelvis"] + back * hips * 0.55, J["spine_01"] + back * (waist * 0.95), J["spine_02"] + back * dp * 0.9, J["spine_03"] + back * dp * 0.92, J["neck_01"] + back * dp * 0.75, J["neck_01"] * 0.4 + J["Head"] * 0.6 + back * 0.05]
        self.spine_line = spine
        for i, p in enumerate(curve(spine, 15)):
            k += [(Ball(p, np.array((0.013, 0.0145, 0.02)) * knuckles / 0.014, euler(20 + i * 6)), 0.016)]
        self.chest_c, self.up, self.back = c, up, back
        body = Union(k, 0.05)
        if not ribs:
            return body
        a, fr = up.astype(F), (-back).astype(F)

        def rib(P):
            q = P - F(c)
            u, z = q @ a, q @ fr
            r = 0.5 + 0.5 * np.cos((u + np.abs(q[:, 0]) * 0.55 + z * 0.35) * 2 * math.pi / (0.043 * h / 0.185))
            m = smooth(0.2, 0.5, np.abs(q[:, 0]) / F(w)) * smooth(-0.85, -0.45, u / F(h)) * smooth(0.85, 0.45, u / F(h))
            return (r ** 1.5 - 0.5) * ribs * m
        return body.disp(rib, ribs * 1.2)

    def skull(self, R=None, s=1.0, eyes=True, mouth=True):
        c = self["Head"]
        R = euler(12) if R is None else R

        def at(*p):
            return c + R @ (np.array(p, float) * s)
        k = [Ball(at(0, 0.055, 0.005), np.array((0.077, 0.088, 0.098)) * s, R), (Ball(at(0, 0.005, 0.07), np.array((0.052, 0.055, 0.05)) * s, R), 0.04)]
        for x in (1, -1):
            k += [(Cone(at(x * 0.058, 0.02, 0.05), at(x * 0.03, 0.005, 0.105), 0.018 * s, 0.013 * s), 0.018)]
            k += [(Cone(at(x * 0.045, 0.062, 0.085), at(x * 0.006, 0.05, 0.103), 0.013 * s, 0.012 * s), 0.015)]
            k += [(Cone(at(x * 0.045, -0.04, 0.005), self["neck_01"] + [x * 0.03, 0, 0], 0.02 * s, 0.022 * s), 0.03)]
        k += [(Cone(self["neck_01"] + self.back * 0.03, at(0, 0, 0), 0.052 * s, 0.05 * s), 0.05)]
        h = Union(k, 0.04)
        for x in (1, -1):
            if eyes:
                h = h.cut(Ball(at(x * 0.03, 0.033, 0.103), np.array((0.0225, 0.018, 0.026)) * s, R @ euler(0, 0, x * 18)), 0.007)
            h = h.cut(Ball(at(x * 0.007, 0.006, 0.122), np.array((0.0055, 0.013, 0.014)) * s), 0.004)
        if mouth:
            h = h.cut(Ball(at(0, -0.048, 0.085), np.array((0.044, 0.034, 0.075)) * s, R), 0.01)
        self.at = at
        return h

    def trousers(self, s, hem=0.30, loose=1.0, tears=1.0, waist=None):
        """What is left of a coverall below the belt, ragged from height `hem` down."""
        x, g = side(s), self.leg_g * loose
        hp, kn, an = (self[n + "_" + s] for n in ("thigh", "calf", "foot"))
        d1 = norm(kn - hp)
        pe = self["pelvis"]
        top = waist if waist is not None else pe[1] + 0.075
        base = Union([Cone(hp + [-x * 0.012, 0.05, 0], kn, 0.092 * g, 0.060 * g), (Cone(hp + d1 * 0.06 - [0, 0, 0.02 * g], kn - d1 * 0.1 - [0, 0, 0.01], 0.075 * g, 0.05 * g), 0.04), (Cone(kn, an, 0.058 * g, 0.066 * g), 0.03),
                      (Ball(pe + [0, 0.005, 0.005], np.array((0.155, 0.10, 0.122)) * g, euler(15)), 0.04), (Ball(pe + [x * 0.062, -0.04, -0.06 * g], np.array((0.082, 0.095, 0.074)) * g), 0.04)], 0.03)

        def folds(P):
            q = P - F(kn)
            r = np.linalg.norm(q, axis=1)
            return ridge(P, 11, 2, s=(0.6, 1.9, 0.6), off=3 + x) ** 3 * 0.017 + np.cos(q[:, 1] * 125 + P[:, 0] * 40 + noise(P, 12) * 5) * 0.0065 * smooth(0.15, 0.03, r) - 0.007

        def keep(P):
            h = hem + (fbm(P, 22, 3, s=(1, 0.12, 1), off=x) - 0.5) * 0.22
            hole = smooth(0.60, 0.68, fbm(P, 13, 3, off=11 + x)) * 0.02 * tears
            return np.maximum(np.maximum(h - P[:, 1], hole - 0.004), np.maximum(-x * P[:, 0] - 0.004, P[:, 1] - top))
        return garment(base.disp(folds, 0.018), keep)

    def parts(self, trunk, skin, cloth=None, hem=(0.30, 0.45), nails=("6b5f4c", "1d1814"), detail=None, tris=1.0, toe_len=(0.086, 0.078, 0.07, 0.06, 0.05), loose=1.0, waist=None):
        """The shells every body has: trunk, limbs, nails, trousers."""
        det = detail or skin_detail
        n = lambda v: int(v * tris)
        out = [Part("torso", trunk, skin, ["pelvis"] + SPINE + ["neck_01", "clavicle_l", "clavicle_r"], 0.006, n(4000), detail=det, soft=0.045)]
        for i, s in enumerate("lr"):
            out += [Part("arm_" + s, self.arm(s), skin, self.arm_bones(s), 0.0045, n(2800), detail=det, uv=1.1, soft=0.018),
                    Part("claws_" + s, self.claws(s), M.bone(*nails), ["claw%db_%s" % (j, s) for j in range(self.fingers + 1)], 0.0025, 650, uv=1.1, soft=0.004),
                    Part("leg_" + s, self.leg(s, toe_len), skin, self.leg_bones(s), 0.005, n(2400), detail=det, soft=0.03)]
            if cloth is not None:
                tr, lining = self.trousers(s, hem[i], loose, waist=waist)
                out.append(Part("trousers_" + s, tr, cloth, self.leg_bones(s)[:4], 0.0045, n(2600), detail=cloth_detail, soft=0.035, hide=False, drop=lining))
        return out


def skin_detail(P):
    return ridge(P, 60, 3, off=1) ** 4 * 0.0011 + (fbm(P, 230, 2) - 0.5) * 0.0009 + ridge(P, 15, 2, off=2) ** 14 * 0.0022


def cloth_detail(P):
    return (fbm(P, 190, 3, s=(1, 0.5, 1)) - 0.5) * 0.0016 + ridge(P, 34, 2, off=6) ** 5 * 0.0016


def near(points, r0=0.13, r1=0.05):
    """1 at the points, fading to 0 at distance r0: how close skin is to a growth."""
    pts = [F(p) for p in points]

    def f(P):
        d = np.full(len(P), 9.0, F)
        for p in pts:
            d = np.minimum(d, np.linalg.norm(P - p, axis=1))
        return smooth(r0, r1, d)
    return f


def clumps(pts, rough=0.005):
    """Lumpy Bloom tissue: [(centre, radius)], run together."""
    return Union([Ball(p, (r, r * 0.88, r)) for p, r in pts], 0.018).disp(lambda P: (0.5 - cells(P, 70)[0]) * rough, rough)


def sac_balls(pts, k=0.006):
    """Spore sacs: [(centre, radius)] or [(centre, radius, axis)]."""
    return Union([Ball(q[0], (q[1] * 0.92, q[1] * 1.12, q[1] * 0.92), frame(q[2]) if len(q) > 2 else None) for q in pts], k).disp(lambda P: (fbm(P, 45, 2) - 0.5) * 0.006, 0.004)


def spikes(pts):
    """Crooked crystals or spurs: [(root, direction, length, radius)]."""
    from sdf import Rod
    k = []
    for p, d, L, r in pts:
        d = norm(d)
        p, L = np.asarray(p, float) - d * L * 0.15, L * 1.15
        k += [Rod(p, p + d * L * 0.62, r, 0.0008, r * 0.8, sides=5), Rod(p + d * L * 0.6, p + d * L, r * 0.82, 0.0004, 0.0006, sides=5)]
    return Union(k)


def membrane(thin="2a8f7c", thick="7d6a55", glow=0.55, seams=None):
    """Skin stretched thin over something lit: flesh where it is thick, glowing where it is not.
    `seams(P)` 0..1 thickens it."""
    a, b = M.rgb(thin), M.rgb(thick)

    def f(c):
        P = c.P
        n = fbm(P, 12, 4)
        web = np.maximum(smooth(0.86, 0.965, ridge(P, 13, 3, off=8)), smooth(0.90, 0.98, ridge(P, 30, 2, off=3)) * 0.7)
        th = np.clip(smooth(0.42, 0.66, n) + (seams(P) if seams is not None else 0) + (1 - c.ao) * 0.8, 0, 1)
        c.col = M.mix(a * (0.7 + 0.6 * n)[:, None], b * (0.7 + 0.6 * n)[:, None], th).astype(F)
        c.col = M.mix(c.col, M.rgb("26100f"), web * 0.8)
        c.col = M.mix(c.col, M.rgb("6e2f2a"), smooth(0.55, 0.75, fbm(P, 9, 3, off=14)) * 0.35)
        c.glow[:, 1] = np.clip((1 - th) * (1 - 0.85 * web) * glow * (0.6 + 0.8 * noise(P, 30)), 0, 1)
        c.rough = (0.22 + 0.25 * th).astype(F)
        M.finish(c, 0.1)
    return f


def raw(col="4c2a25", dark="1f0d0c"):
    """Muscle with no skin on it: wet fibres."""
    a, b = M.rgb(col), M.rgb(dark)

    def f(c):
        n = fbm(c.P, 20, 3)
        c.col = M.mix(a * (0.7 + 0.7 * n)[:, None], b, np.clip(c.cavity + (1 - c.ao) * 0.5, 0, 1)).astype(F)
        c.col = M.mix(c.col, M.rgb("b08a78"), smooth(0.4, 0.9, c.edge * (0.5 + n)) * 0.5)
        c.rough = (0.28 + 0.2 * n).astype(F)
        M.finish(c, 0.15)
    return f


# --- movement ----------------------------------------------------------------------------------

class Mover:
    """Poses a Body. Feet and hands are placed by position; everything is measured from the body's
    own proportions, so the same gait fits a Leaper and a Brute."""

    def __init__(self, body, stance=None, arms=None, elbow=(0.8, 0.1, -1), knee=(0.25, 0, 1), foot_yaw=8, floor=0.13):
        self.B = body
        J = body.J
        self.foot = {s: J["foot_" + s] + np.array((stance or {}).get(s, (0, 0, 0)), float) for s in "lr"}
        self.hand = {s: J["hand_" + s] + np.array((arms or {}).get(s, (0, 0, 0)), float) for s in "lr"}
        self.elbow, self.knee, self.yaw, self.floor = elbow, knee, foot_yaw, floor

    def feet(self, p, s, pos=None, pitch=0.0, toe=0.0, yaw=None, knee=None):
        x = side(s)
        k = knee if knee is not None else self.knee
        p.reach("thigh_" + s, "calf_" + s, "foot_" + s, self.foot[s] if pos is None else pos, (x * k[0], k[1], k[2]), rest_pole=self.B["calf_" + s] - (self.B["thigh_" + s] + self.B["foot_" + s]) / 2)
        y = self.yaw if yaw is None else yaw
        p.aim("foot_" + s, euler(pitch, x * y))
        p.aim("ball_" + s, euler(pitch + toe, x * y))

    def hands(self, p, s, pos, wrist=None, curl=0.0, spread=0.0, elbow=None):
        x = side(s)
        e = elbow if elbow is not None else self.elbow
        J = self.B
        p.reach("upperarm_" + s, "lowerarm_" + s, "hand_" + s, pos, (x * e[0], e[1], e[2]), rest_pole=J["lowerarm_" + s] - (J["upperarm_" + s] + J["hand_" + s]) / 2)
        if wrist is not None:
            p.aim("hand_" + s, euler(*wrist))
        n = self.B.fingers
        for i in range(n + 1):
            k = -1 if i == n else 1
            p.turn("claw%da_%s" % (i, s), z=-x * curl * k, x=(i - (n - 1) / 2) * spread if i < n else 0)
            p.turn("claw%db_%s" % (i, s), z=-x * curl * 0.9 * k)

    def rest_hand(self, p, s, k=1.0):
        """Where a hanging hand is, carried along by the chest."""
        ch = self.B["spine_03"]
        d = p.at("spine_03") - ch
        q = p.G[p.i("spine_03")] @ (self.hand[s] - ch) + p.at("spine_03")
        return (self.hand[s] + d) * (1 - k) + q * k

    def sway(self, p, w, amt=1.0):
        """Weight rolling from foot to foot. `w` is the phase; returns it as -1..1."""
        a = math.sin(w)
        p.move("pelvis", (0.028 * amt * a, -0.012 * amt * abs(a), 0))
        p.turn("pelvis", y=4 * amt * a, z=-2.5 * amt * a)
        p.spread(SPINE, x=2.0 * math.sin(w * 2), y=-7 * amt * a, z=3 * amt * a)
        return a

    def run(self, t, p, T, crouch=0.08, lean=14, lift=0.20, reach=0.62, duty=0.24, bob=0.05, twist=9, hips=6, wide=1.0, limp=0.0, foot_pitch=60):
        """Two-legged run at the pace the board moves units (5 m/s). One loop is T seconds, two
        steps. Leaves the arms to the caller; returns the phase in turns."""
        J, u = self.B.J, t / T
        w = 2 * math.pi * u
        H = J["pelvis"][1]
        up = -math.cos(2 * w + 0.9) * bob
        p.move("pelvis", (0.02 * math.sin(w), -crouch + up - limp * max(0, math.sin(w)) * 0.05, 0))
        p.turn("pelvis", x=lean * 0.4, y=-hips * math.cos(w), z=-3 * math.sin(w))
        p.spread(SPINE, x=lean * 0.6 + 3 * math.sin(2 * w), y=(hips + twist) * math.cos(w), z=4 * math.sin(w))
        hz = p.at("pelvis")[2]
        for s, off in (("l", 0.0), ("r", 0.5)):
            q = (u - off) % 1.0
            an = J["foot_" + s]
            r = reach * (1 - limp * (s == "r") * 0.4)
            d = duty
            z = keys({0.0: r * 0.5, d: -r * 0.5, d + 0.12: -r * 0.62, 0.62: r * 0.1, 0.88: r * 0.62}, 1.0)(q)
            y = keys({0.0: 0.0, d * 0.5: 0.0, d: 0.03, d + 0.16: lift, 0.62: lift * 0.9, 0.86: lift * 0.35}, 1.0)(q)
            pt = keys({0.0: -10, d * 0.4: 0, d: foot_pitch * 0.6, d + 0.14: foot_pitch, 0.66: foot_pitch * 0.3, 0.9: -16}, 1.0)(q)
            toe = keys({0.0: 4, d * 0.4: 0, d: -foot_pitch * 0.5, d + 0.14: -6, 0.7: 6}, 1.0)(q)
            self.feet(p, s, np.array([an[0] * wide, an[1] + y, hz + 0.04 + z]), pitch=pt, toe=toe)
        return u

    def flinch(self, t, p, L=0.5):
        """Struck from the front: returns (now, late), the shove and the whip that follows it."""
        k = keys({0: 0, 0.07: 1, 0.16: 0.75, 0.34: 0.18, L: 0})(t)
        late = keys({0: 0, 0.05: 0, 0.14: 1, 0.27: 0.35, L: 0})(t)
        p.move("pelvis", (0.02 * k, -0.06 * k, -0.11 * k))
        p.turn("pelvis", x=-9 * k, y=-10 * k)
        p.spread(SPINE, x=-26 * k + 11 * late, y=-22 * k, z=9 * k)
        p.turn("Head", x=24 * late - 14 * k, y=18 * late, z=-14 * late)
        step = keys({0: 0, 0.05: 0, 0.16: 1, 0.34: 1, L: 0})(t)
        self.feet(p, "l", pitch=-8 * k)
        self.feet(p, "r", self.foot["r"] + [0, 0.05 * math.sin(math.pi * step), -0.13 * step])
        return k, late

    def settle(self, p, radii, k=1.0):
        """Lifts or drops the body so the lowest of `radii` {bone: thickness} rests on the floor."""
        gap = min(p.at(b)[1] - r for b, r in radii.items())
        p.move("pelvis", (0, -gap * k, 0))

    def collapse(self, t, p, radii, twist=14, head=50, back=False, slow=1.0):
        """The strings are cut: the knees go, then the body pitches over them (or falls back over
        its heels). Returns (drop, fall, snap) for the arms and whatever else hangs on it."""
        t = t / slow
        J = self.B.J
        drop = keys({0: 0, 0.10: 0.05, 0.42: 1.0, 1.6: 1.0})(t)
        fall = keys({0: 0, 0.30: 0.06, 0.74: 1.02, 0.84: 0.97, 0.95: 1.0, 1.6: 1.0})(t)
        snap = keys({0: 0, 0.07: 1, 0.30: 0.35, 0.6: 0})(t)
        H = J["pelvis"][1]
        hip = J["thigh_l"]
        L1, L2 = np.linalg.norm(J["calf_l"] - hip), np.linalg.norm(J["foot_l"] - J["calf_l"])
        d = J["neck_01"] - J["pelvis"]
        lean = math.degrees(math.atan2(d[2], d[1]))
        dirn = -1 if back else 1
        kneel = L1 * 0.88 + 0.06
        p.move("pelvis", (0.03 * fall, (kneel - H) * drop, 0.08 * drop - 0.10 * snap))
        p.turn("pelvis", x=-14 * snap + 10 * drop * (1 - fall) + ((90 - lean) if not back else -(88 + lean)) * fall, y=twist * fall, z=6 * fall)
        p.spread(SPINE, x=-24 * snap + 16 * drop * (1 - fall), y=-20 * snap)
        p.turn("Head", x=20 * snap + 16 * drop * (1 - fall) - 12 * fall * dirn, y=head * fall, z=-10 * fall)
        if fall > 0:
            self.settle(p, radii, min(1.0, fall))
        h = p.at("pelvis")
        for s in "lr":
            x = side(s)
            kn = np.array([x * (abs(hip[0]) + 0.08), 0.085, h[2] - L2 * 0.86 + 0.05 * x])
            if back:
                out = np.array([x * (abs(hip[0]) + 0.16), 0.10, h[2] + (L1 + L2) * (0.72 if s == "l" else 0.55)])
            else:
                out = np.array([x * (abs(hip[0]) + 0.12) + 0.03, 0.075, h[2] - (L1 + L2) * (0.94 if s == "l" else 0.80)])
            e = self.foot[s] * (1 - drop) + kn * drop * (1 - fall) + out * drop * fall
            e[1] = max(e[1], 0.07)
            pitch = 70 * drop * (1 - fall) + (78 if not back else -50) * fall
            self.feet(p, s, e, pitch=pitch, toe=-10 * drop * (1 - fall), yaw=8 + 14 * fall, knee=(0.5, -0.25 * drop if not back else 0.6 * fall, 1 - 0.55 * fall))
        return drop, fall, snap

    def limp_arms(self, p, t, drop, fall, snap, back=False, out=(0.36, 0.30), fwd=(0.10, 0.46), grope=True, slow=1.0, floor=0.055):
        """Arms for collapse(): flung by the blow, then lying where they land; one hand scrabbles."""
        ch = p.at("spine_03")
        g = keys({0: 0, 0.85: 0, 1.02: 1, 1.22: 0.25, 1.45: 0})(t / slow) if grope else 0.0
        reach = sum(np.linalg.norm(self.B[b] - self.B[a]) for a, b in (("upperarm_l", "lowerarm_l"), ("lowerarm_l", "hand_l"))) / 0.65
        for i, s in enumerate("lr"):
            x = side(s)
            e = self.rest_hand(p, s, 0) * (1 - snap) + (ch + [x * 0.42 * reach, 0.10, 0.18]) * snap
            lie = np.array([ch[0] + x * out[i] * reach, floor, ch[2] + fwd[i] * reach * (1 if not back else -0.6)])
            e = e * (1 - fall) + (lie + np.array([0, 0.05, 0.05]) * g * (s == "r")) * fall
            e[1] = max(e[1], floor)
            self.hands(p, s, e, elbow=(1.0, 0.35, -0.4), curl=14 * (1 - fall) + (10 - 26 * g * (s == "r")) * fall, spread=5, wrist=(-14 - 72 * fall, x * 8 * fall, 0))
