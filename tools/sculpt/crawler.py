"""Low bodies on many legs: the Lurker, the Burrower, the Broodling. A Crawler is a spine held along
the ground with pairs of three-jointed legs; the front pair can strike. Each creature gives its joints
(left side) and sculpts its own flesh; this gives the skeleton, the limbs and the gaits."""
import math

import numpy as np
from scipy.spatial.transform import Rotation as Ro

from anim import keys
from build import Skeleton
from sdf import Ball, Cone, F, Union, euler, frame, norm, tube

MID = ["pelvis", "spine_01", "spine_02", "spine_03", "neck_01", "Head"]
SPINE = MID[1:4]


class Crawler:
    def __init__(self, spine, legs, girth, on, lean=None):
        """spine: the six joints of MID. legs: [(hip, knee, foot)] front to back. girth: one per
        leg. on: the spine joint each leg hangs from. lean: {(leg, side): shift of the foot}."""
        self.mid = {n: np.array(p, float) for n, p in zip(MID, spine)}
        self.n, self.g, self.on = len(legs), girth, on
        self.leg = {}
        for i, (a, b, c) in enumerate(legs):
            for s, x in (("l", 1), ("r", -1)):
                m = np.array([x, 1, 1.0])
                self.leg[i, s] = [np.array(a) * m, np.array(b) * m, np.array(c) * m]
        for (i, s), d in (lean or {}).items():
            self.leg[i, s][2] = self.leg[i, s][2] + d
            self.leg[i, s][1] = self.leg[i, s][1] + np.array(d) * 0.4

    def __getitem__(self, k):
        return self.mid[k]

    def pairs(self):
        return [(i, s) for i in range(self.n) for s in "lr"]

    def skeleton(self):
        J, sk = self.mid, Skeleton()
        sk.add("root", None, (0, 0, 0))
        for a, b, par in zip(MID[:-1], MID[1:], ["root"] + MID[:-2]):
            sk.add(a, par, J[a], frame(J[b] - J[a], (0, 1, 0)), tail=J[b])
        sk.add("Head", "neck_01", J["Head"], np.eye(3), tail=J["Head"] + [0, 0, 0.14])
        sk.add("muzzle", "Head", J["Head"] + [0, 0, 0.14])
        for i, s in self.pairs():
            a, b, c = self.leg[i, s]
            up = (0, 1, 0)
            sk.add("femur%d_%s" % (i, s), self.on[i], a, frame(b - a, up), tail=b)
            sk.add("tibia%d_%s" % (i, s), "femur%d_%s" % (i, s), b, frame(c - b, up), tail=c)
            o = self.out(i, s)
            sk.add("Foot%d_%s" % (i, s), "tibia%d_%s" % (i, s), c, frame(o, up), tail=c + o * 0.08)
        return sk

    def bones(self, i, s):
        return [self.on[i]] + [n + "%d_%s" % (i, s) for n in ("femur", "tibia", "Foot")]

    def out(self, i, s):
        """The way a foot points: away from the body."""
        a, _, c = self.leg[i, s]
        return norm((c - a) * [1, 0, 1])

    # --- limbs ---

    def arm(self, i, s, hand=1.0, fingers=4):
        """A human arm that carries weight: knots of muscle, a hand flat on the ground."""
        a, b, c = self.leg[i, s]
        g = self.g[i]
        d1, d2, L1, L2 = norm(b - a), norm(c - b), np.linalg.norm(b - a), np.linalg.norm(c - b)
        up = norm(np.cross(np.cross(d1, (0, 1, 0)), d1))
        side = norm(np.cross(d1, up))
        k = [Cone(a, b, 0.040 * g, 0.022 * g), (Ball(a + d1 * 0.02 + up * 0.01, (0.056 * g, 0.062 * g, 0.056 * g), frame(d1)), 0.03)]
        k += [(Cone(a + d1 * L1 * 0.22 + up * 0.020 * g, a + d1 * L1 * 0.72 + up * 0.016 * g, 0.038 * g, 0.014 * g), 0.010)]
        k += [(Cone(a + d1 * L1 * 0.20 - up * 0.022 * g, b - d1 * 0.03 - up * 0.012 * g, 0.038 * g, 0.011 * g), 0.010)]
        k += [(Ball(b + up * 0.008, (0.029 * g, 0.032 * g, 0.032 * g)), 0.014)]
        k += [(Cone(b, c, 0.025 * g, 0.018 * g), 0.018)]
        for q, w in ((side, 1.0), (-side, 0.85), (np.cross(d2, side), 0.8)):
            k += [(Cone(b + d2 * L2 * 0.10 + q * 0.019 * g, b + d2 * L2 * 0.52 + q * 0.010 * g, 0.030 * g * w, 0.009 * g), 0.008)]
        k += [(Cone(b + d2 * L2 * 0.6 + side * 0.012 * g, c, 0.006 * g, 0.006 * g), 0.006), (Cone(b + d2 * L2 * 0.6 - side * 0.012 * g, c, 0.006 * g, 0.006 * g), 0.006)]
        o = self.out(i, s)
        k += [(Ball(c + o * 0.028 * hand + [0, -0.006, 0], (0.036 * hand, 0.018 * hand, 0.045 * hand), frame((0, 1, 0), o)), 0.02)]
        for r, m, _ in self.digits(i, s, hand, fingers):
            k += [(Cone(c, r, 0.013 * hand, 0.013 * hand), 0.012), (Cone(r, m, 0.0125 * hand, 0.0100 * hand), 0.006), (Ball(r, 0.0155 * hand), 0.007), (Ball(m, 0.0122 * hand), 0.005)]
        return Union(k, 0.018)

    def digits(self, i, s, hand, fingers=4, spread=30):
        o, c = self.out(i, s), self.leg[i, s][2]
        out = []
        for j in range(fingers):
            a = (j - (fingers - 1) / 2) * spread
            d = euler(0, a, 0) @ o
            L = hand * (1.0 - 0.10 * abs(j - (fingers - 1) / 2))
            r = c + d * 0.060 * L + [0, 0.012 * hand, 0]
            m = c + d * 0.118 * L + [0, 0.026 * hand, 0]
            out.append((r, m, np.array([m[0] + d[0] * 0.085 * L, 0.004, m[2] + d[2] * 0.085 * L])))
        return out

    def nails(self, i, s, hand=1.0, fingers=4, thick=1.0):
        k = []
        for r, m, t in self.digits(i, s, hand, fingers):
            c = m * 0.45 + t * 0.55 + [0, 0.014 * hand, 0]
            k.append(tube([m, c, t], [0.0115 * hand * thick, 0.0092 * hand * thick, 0.0012], n=6, k=0.002))
        return Union(k)

    def spike(self, i, s, knee=1.0, tip=0.006):
        """An insect's leg: a swollen thigh, a thin shin ending in a point."""
        a, b, c = self.leg[i, s]
        g = self.g[i]
        d1, L1, d2, L2 = norm(b - a), np.linalg.norm(b - a), norm(c - b), np.linalg.norm(c - b)
        e = np.array([c[0], 0.0, c[2]])
        return Union([tube([a, a + d1 * L1 * 0.35, b], [0.030 * g, 0.040 * g, 0.022 * g], n=6), (Ball(b, 0.027 * g * knee), 0.01), (tube([b, b + d2 * L2 * 0.3, c, e], [0.022 * g, 0.026 * g, 0.012 * g, tip], n=8), 0.01)], 0.02)


class Gait:
    def __init__(self, body, pole=(1.0, 1.0, 0.0), radii=None):
        self.B, self.pole = body, pole
        self.radii = radii or {}
        self.home = {k: v[2].copy() for k, v in body.leg.items()}

    def step(self, p, i, s, pos=None, pitch=0.0, yaw=0.0, pole=None):
        a, b, c = self.B.leg[i, s]
        x = 1 if s == "l" else -1
        q = pole if pole is not None else self.pole
        o = self.B.out(i, s)
        q = np.array([x * abs(o[0]) * q[0], q[1], o[2] * q[0] + q[2]])
        p.reach("femur%d_%s" % (i, s), "tibia%d_%s" % (i, s), "Foot%d_%s" % (i, s), self.home[i, s] if pos is None else pos, q, rest_pole=b - (a + c) / 2)
        ax = np.cross((0, 1, 0), o)
        p.aim("Foot%d_%s" % (i, s), Ro.from_rotvec(ax * math.radians(pitch)).as_matrix() @ euler(0, x * yaw, 0))

    def stand(self, p, skip=()):
        for i, s in self.B.pairs():
            if (i, s) not in skip:
                self.step(p, i, s)

    def run(self, t, p, T, reach=0.6, duty=0.35, lift=0.12, bob=0.02, sway=6, low=0.0, skip=(), wide=1.0):
        """Scuttling: legs in two alternating sets, the spine snaking between them."""
        u = t / T
        w = 2 * math.pi * u
        p.move("pelvis", (0.02 * math.sin(w), -low + bob * math.cos(2 * w + 0.6), 0))
        p.turn("pelvis", y=sway * 0.6 * math.sin(w), z=-sway * 0.5 * math.cos(w), x=2 * math.sin(2 * w))
        p.spread(SPINE, y=-sway * 1.6 * math.sin(w - 0.4), z=sway * 0.6 * math.cos(w), x=2 * math.sin(2 * w + 1))
        p.turn("Head", y=sway * 0.8 * math.sin(w - 0.4), z=-sway * 0.4 * math.cos(w))
        for i, s in self.B.pairs():
            if (i, s) in skip:
                continue
            q = (u + 0.5 * ((i + (s == "r")) % 2) + 0.05 * i) % 1.0
            h = self.home[i, s]
            z = keys({0: reach * 0.5, duty: -reach * 0.5, duty + 0.15: -reach * 0.58, 0.88: reach * 0.60}, 1.0)(q)
            y = keys({0: 0, duty: 0, duty + 0.22: lift, 0.86: lift * 0.5}, 1.0)(q)
            pt = keys({0: -6, duty * 0.5: 0, duty: 22, duty + 0.16: 40, 0.85: -20}, 1.0)(q)
            self.step(p, i, s, np.array([h[0] * wide, h[1] + y, h[2] + z]), pitch=pt)
        return u

    def flinch(self, t, p, L=0.45):
        k = keys({0: 0, 0.06: 1, 0.15: 0.7, 0.3: 0.15, L: 0})(t)
        late = keys({0: 0, 0.05: 0, 0.14: 1, 0.28: 0.3, L: 0})(t)
        p.move("pelvis", (0.02 * k, -0.07 * k, -0.12 * k))
        p.turn("pelvis", x=-8 * k, y=12 * k, z=-8 * late)
        p.spread(SPINE, x=-18 * k + 10 * late, y=-20 * k)
        p.turn("Head", x=-14 * k + 20 * late, y=24 * late)
        for i, s in self.B.pairs():
            j = late * (1 if (i + (s == "r")) % 2 else 0)
            self.step(p, i, s, self.home[i, s] + [0, 0.10 * j, -0.08 * j])
        return k, late

    def flip(self, t, p, top, land=0.5, end=1.3, curl=0.7, roll=1):
        """Shot out of its footing it goes over on its back, and the legs draw in. `top` is how
        thick the body is above each spine joint."""
        snap = keys({0: 0, 0.07: 1, land * 0.8: 0.3, land: 0})(t)
        r = keys({0: 0, 0.06: 0.02, land: 1.04, land + 0.1: 0.97, land + 0.2: 1.0, end: 1.0})(t)
        hop = keys({0: 0, land * 0.45: 1, land: 0})(t)
        c = keys({0: 0, land * 0.4: 0.15, land + 0.15: 0.45, end: 1})(t)
        kick = keys({0: 0, land + 0.12: 0, land + 0.2: 1, land + 0.32: 0.1, land + 0.42: 0.5, land + 0.55: 0, end + 1: 0})(t)
        p.turn("pelvis", z=-180 * r * roll, x=-10 * snap)
        p.spread(SPINE, x=-14 * snap - 10 * r + 20 * c, y=8 * r)
        p.turn("Head", x=-20 * r + 10 * c, y=20 * r)
        low = min(p.at(b)[1] - (rr * r + self.radii.get(b, rr) * (1 - r)) for b, rr in top.items())
        p.move("pelvis", (0, -low * min(1.0, r * 1.5 + 0.0) + 0.18 * hop, 0))
        for i, s in self.B.pairs():
            x = 1 if s == "l" else -1
            nm = self.B.on[i]
            root = p.at("femur%d_%s" % (i, s))
            G = p.G[p.i(nm)]
            h = self.home[i, s]
            a, b, f = self.B.leg[i, s]
            L = np.linalg.norm(b - a) + np.linalg.norm(f - b)
            splay = root + G @ (norm(f - a) * L * 0.8)                              # carried round with the body
            fold = root + G @ np.array([-x * 0.20 * L + 0.03 * i, -L * (0.22 + 0.07 * ((i + (s == 'r')) % 2)), (f - a)[2] * 0.12])       # drawn in over the belly
            e = h * (1 - min(1, r * 2.2)) + splay * min(1, r * 2.2)
            m = c * curl
            e = e * (1 - m) + fold * m + G @ np.array([x * 0.08, -0.05, 0.05 * (i - 1)]) * kick * (1 if (i + (s == "r")) % 2 else -0.4)
            pole = G @ (np.array([x, 0.2, 0.0]) * (1 - m) + np.array([x * 0.7, -1.0, 0.1 * (1 - i)]) * m)
            p.reach("femur%d_%s" % (i, s), "tibia%d_%s" % (i, s), "Foot%d_%s" % (i, s), e, pole, rest_pole=b - (a + f) / 2)
            ax = np.cross((0, 1, 0), self.B.out(i, s))
            p.D[p.i("Foot%d_%s" % (i, s))] = Ro.from_rotvec(ax * math.radians(62 * m)).as_matrix()      # wrists hang
            p.fk()
        return r, c
