"""What the colony's machines share: cut plate and girders, joints, pistons that follow both their
pins, paint schemes, and legs that stand where they are told. The same yard built the Breaker, so the
hard-surface pieces come from there."""
import math

import numpy as np

import paint as M
from anim import rot_between
from breaker import MX, beam, bolts, both, drum, hazard, hull, side_plate, stencil  # noqa: F401
from build import Part
from sdf import Box, F, Plate, Ring, Rod, Union, euler, fbm, frame, norm, smooth  # noqa: F401

GUN = "3c3f43"
steel = M.metal(GUN, 0.45, edge="98948c", heat=0.30, dust=0.4)
bare = M.metal("77746d", 0.5, edge="cbc7bd", heat=0.35, dust=0.3)
chrome = M.metal("8f9296", 0.22, edge="c9c7c0", m=0.95, dust=0.12)
dark = M.painted("2f3236", 0.9, primer="4c3320", steel="77736b", dust=0.4, top=0.6)
rub = M.rubber("191a1b", dust=0.4)


def paint(col, wear=0.9, stripes=None):
    return M.painted(col, wear, primer="4c3320", steel="77736b", rough=0.52, dust=0.4, top=0.7, stripes=stripes, streaks=0.35)


def V(*a):
    return np.array(a, float)


def block(side=None, top=None, front=None, w=0.5, k=0.012, c=(0, 0, 0)):
    """What is left of a billet cut to a side view (z, y), a view from above (x, z) and one from the
    front (x, y); the last two are mirrored left to right, given for x >= 0."""
    def full(p):
        return [(x, y) for x, y in p] + [(-x, y) for x, y in reversed(p) if x > 1e-6]
    n = None
    if side is not None:
        n = side_plate(side, w, 0.0, e=0.004, ch=0.012)
    if front is not None:
        f = Plate(full(front), 6.0, (0, 0, 0), None, e=0.004)
        n = f if n is None else n.both(f, k)
    if top is not None:
        # local x, y, z = world x, z, -y
        t = Plate(full(top), 6.0, (0, 0, 0), np.array([[1.0, 0, 0], [0, 0, -1], [0, 1, 0]]), e=0.004)
        n = t if n is None else n.both(t, k)
    return n.at(c) if any(c) else n


def link(a, b, ra, rb, t, x=0.0, pocket=True, e=0.004, ch=0.008):
    """A leg link cut from plate: round at both pins, with a pocket milled in the outer face."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    cx = (a[0] + b[0]) / 2 + x
    n = side_plate(hull(a, ra, b, rb), t, cx, e, ch)
    if pocket:
        m = a + (b - a) * 0.5
        d = (b - a) * 0.24
        n = n.cut(side_plate(hull(m - d, ra * 0.50, m + d, rb * 0.50), t * 0.5, cx + t * 0.5, 0.003), 0.002)
    return n


def piston_bones(sk, pist, sides="lr"):
    """Two bones a piston, each hanging on its own link. `pist`: name -> (bone, pin, bone, pin, radius)."""
    for nm, (ba, a, bb, b, r) in pist.items():
        for s in (sides if ba.endswith("_l") else "l"):
            m = np.array([1.0 if s == "l" else -1.0, 1, 1])
            f = (lambda n: n[:-1] + s if n.endswith("_l") else n)
            sk.add("cyl_%s_%s" % (nm, s), f(ba), a * m, frame((b - a) * m), tail=b * m)
            sk.add("rod_%s_%s" % (nm, s), f(bb), b * m, frame((a - b) * m), tail=a * m)


def piston_parts(pist, res=0.004, tris=300, cyl=None, rod=None):
    out = []
    for nm, (ba, a, bb, b, r) in pist.items():
        d, L, mir = norm(b - a), np.linalg.norm(b - a), ba.endswith("_l")
        c = Union([Rod(a + d * 0.01, a + d * (L * 0.60), r, r * 0.12), Rod(a + d * (L * 0.60), a + d * (L * 0.60 + r * 0.45), r * 1.18, r * 0.1), Ring(a + d * L * 0.30, d, r, r * 0.12), drum(a, r * 0.95, r * 1.7, r * 0.1)])
        q = Union([Rod(a + d * L * 0.38, b - d * r * 0.3, r * 0.52, r * 0.06), drum(b, r * 0.90, r * 1.6, r * 0.1), Rod(b - d * r * 1.6, b - d * r * 0.6, r * 0.72, r * 0.08)])
        out += [Part("cyl_" + nm, c, cyl or dark, "cyl_%s_l" % nm, res, tris, mirror=mir, uv=0.8), Part("rod_" + nm, q, rod or chrome, "rod_%s_l" % nm, res, int(tris * 0.7), mirror=mir, uv=0.7)]
    return out


def pistons(p, pist, sides="lr"):
    """Points both halves of every piston at each other; call last."""
    for nm, (ba, a, bb, b, r) in pist.items():
        for s in (sides if ba.endswith("_l") else "l"):
            m = np.array([1.0 if s == "l" else -1.0, 1, 1])
            ca, cb = "cyl_%s_%s" % (nm, s), "rod_%s_%s" % (nm, s)
            pa, pb = p.at(ca), p.at(cb)
            p.aim(ca, rot_between((b - a) * m, pb - pa))
            p.aim(cb, rot_between((a - b) * m, pa - pb))


class Leg:
    """Three links and a pad: `up`, `lo` and `ft` are bones ending in _l, J their pins and the toe.
    `pole` is the way the first joint bends."""

    def __init__(self, up, lo, ft, J, pole=(0, 0, 1), pad=""):
        self.b, self.J, self.pole, self.pad = (up, lo, ft), [np.asarray(j, float) for j in J], np.asarray(pole, float), pad

    def bones(self, sk, root):
        for s in "lr":
            m = V(1 if s == "l" else -1, 1, 1)
            prev = root
            for i, b in enumerate(self.b):
                n = b[:-1] + s
                sk.add(n, prev, self.J[i] * m, frame((self.J[i + 1] - self.J[i]) * m), tail=self.J[i + 1] * m)
                prev = n
            if self.pad:
                sk.add(self.pad[:-1] + s, prev, self.J[3] * m, tail=self.J[3] * m + [0, 0, 0.1])

    def stand(self, p, s, toe, tip=0.0, yaw=0.0, roll=0.0, pole=None, pad=0.0):
        """Toe pin at `toe`; the last link tips `tip` degrees forward over it."""
        m = V(1 if s == "l" else -1, 1, 1)
        R = euler(0, yaw) @ euler(tip, 0, roll)
        a, b, c = (n[:-1] + s for n in self.b)
        p.reach(a, b, c, np.asarray(toe, float) + R @ ((self.J[2] - self.J[3]) * m), norm((self.pole if pole is None else np.asarray(pole, float)) * m), rest_pole=self.pole * m)
        p.aim(c, R)
        if self.pad:
            p.aim(self.pad[:-1] + s, euler(pad, yaw))


def gait(q, duty, fore, aft, lift, tip=(0, 0), at=0.35):
    """Where a foot is `q` of the way through its cycle: (z, y, tip). Down at 0, carried back at a
    steady pace, off at `duty`, then through the air."""
    q %= 1.0
    if q < duty:
        u = q / duty
        return fore + (aft - fore) * u, 0.0, tip[0] * (1 - u) ** 2 + tip[1] * u ** 2
    u = (q - duty) / (1 - duty)
    e = u * u * (3 - 2 * u)
    ov = math.sin(math.pi * u)
    z = aft + (fore - aft) * e - 0.10 * (aft - fore) * -math.sin(2 * math.pi * u) * 0.6
    return z, lift * ov ** 0.8 * (1.15 - 0.3 * u if u < at else 1.0), tip[1] * (1 - e) + tip[0] * e + 26 * ov

