"""The Burrower: a miner the shaft kept. The arms have become two shovels of nail and bone, the back
has closed over in plates like a pangolin's so it can push through broken rock, and the helmet it went
down in is still on, sunk into the skull, its lamp long dead and something else shining in it."""
import math

import numpy as np

import paint as M
from anim import Clip, keys
from build import Part
from crawler import SPINE, Crawler, Gait
from infected import clumps, garment, near, sac_balls, skin_detail
from sdf import Ball, Cone, F, Plate, Ring, Rod, Union, curve, euler, fbm, frame, norm, ridge, smooth, tube

B = Crawler([(0, 0.50, -0.50), (0, 0.59, -0.28), (0, 0.64, 0.00), (0, 0.62, 0.28), (0, 0.55, 0.48), (0, 0.50, 0.60)],
            [((0.255, 0.54, 0.34), (0.500, 0.52, 0.42), (0.420, 0.26, 0.76)), ((0.215, 0.44, -0.04), (0.440, 0.50, 0.00), (0.465, 0.060, 0.06)), ((0.180, 0.44, -0.46), (0.400, 0.46, -0.42), (0.420, 0.060, -0.62))],
            girth=[2.7, 1.5, 1.9], on=["spine_03", "spine_02", "pelvis"], lean={(0, "r"): (0.02, 0.03, -0.09), (2, "l"): (0.02, 0, 0.10)})


def skeleton():
    sk = B.skeleton()
    for s in "lr":
        for j in range(3):
            r, _, t = claw_line(s, j)
            sk.add("shovel%d_%s" % (j, s), "Foot0_" + s, r, frame(t - r), tail=t)
    return sk


def claw_line(s, j):
    """Root, middle, tip of a digging claw; they lie side by side like the tines of a bucket."""
    c, x = B.leg[0, s][2], 1 if s == "l" else -1
    d = norm(np.array([-x * 0.16, -0.30, 1.0]))
    w = norm(np.cross(d, (0, 1, 0)))
    o = (j - 1) * 0.092
    r = c + d * 0.07 + w * o * 0.85
    m = r + d * 0.17 + w * o * 0.18 + [0, 0.012, 0]
    return r, m, m + d * (0.15 - 0.02 * abs(j - 1)) + w * o * 0.05 + [0, -0.115, 0]


def trunk():
    k = [Ball((0, 0.60, 0.17), (0.275, 0.215, 0.285)), (Ball((0, 0.60, -0.12), (0.245, 0.195, 0.260)), 0.10), (Ball(B["pelvis"] + [0, 0.02, 0.03], (0.215, 0.165, 0.205)), 0.09), (Cone((0, 0.60, 0.34), (0, 0.51, 0.55), 0.175, 0.115), 0.08), (Cone(B["pelvis"], (0, 0.33, -0.76), 0.105, 0.030), 0.08)]
    for i, s in B.pairs():
        a = B.leg[i, s][0]
        x = 1 if s == "l" else -1
        r = (0.150, 0.100, 0.120)[i]
        k += [(Ball(a, (r, r, r)), 0.07)]
        if i == 0:
            k += [(Cone(a + [0, 0.06, 0], (x * 0.06, 0.70, 0.30), 0.110, 0.080), 0.07), (Ball((x * 0.12, 0.44, 0.30), (0.120, 0.075, 0.130)), 0.05)]
    for i in range(5):       # belly creases
        k += [(tube([(-0.17, 0.46, 0.10 - i * 0.10), (0, 0.405 + 0.008 * i, 0.12 - i * 0.10), (0.17, 0.46, 0.10 - i * 0.10)], [0.02, 0.045, 0.02], n=6), 0.03)]
    sp = [(0, 0.40, -0.74), (0, 0.66, -0.52), (0, 0.79, -0.24), (0, 0.835, 0.06), (0, 0.79, 0.32), (0, 0.66, 0.52)]
    B.spine_line = [np.array(p) for p in sp]
    return Union(k, 0.08).disp(lambda P: (fbm(P, 7, 3) - 0.5) * 0.03, 0.02)


TRUNK = trunk()
HR = euler(20)


def at(*p):
    return B["Head"] + HR @ np.array(p, float)


def head():
    """A wedge of skull, the mouth full of what it dug."""
    k = [Ball(at(0, 0.030, 0.045), (0.105, 0.088, 0.135), HR), (Cone(at(0, -0.02, 0.10), at(0, -0.050, 0.215), 0.072, 0.036, (1.25, 0.85)), 0.05), (Cone(B["neck_01"], at(0, 0.01, 0), 0.120, 0.105), 0.06)]
    for x in (1, -1):
        k += [(Cone(at(x * 0.085, -0.01, 0.05), at(x * 0.040, -0.045, 0.165), 0.026, 0.020), 0.03), (Ball(at(x * 0.068, 0.018, 0.128), (0.036, 0.018, 0.024), HR), 0.02)]
        for i in range(3):       # ropes of neck
            a = math.radians(40 + i * 42)
            k += [(Cone(at(x * 0.085 * math.sin(a), -0.075 * math.cos(a), 0.0), (x * 0.17 * math.sin(a), 0.56 - 0.15 * math.cos(a), 0.36), 0.022, 0.028), 0.025)]
    h = Union(k, 0.04)
    for x in (1, -1):
        h = h.cut(Ball(at(x * 0.058, -0.004, 0.150), (0.017, 0.012, 0.018), HR), 0.006).cut(Ball(at(x * 0.014, -0.038, 0.250), (0.009, 0.010, 0.014), HR), 0.004)
    return h.cut(tube([at(0.075, -0.066, 0.095), at(0.052, -0.080, 0.185), at(0, -0.084, 0.225), at(-0.052, -0.080, 0.185), at(-0.075, -0.066, 0.095)], [0.014, 0.022, 0.024, 0.022, 0.014], n=12), 0.008)


def jaw():
    """Two broken tusks and a shovel of lower teeth."""
    k = [tube([at(0.074, -0.090, 0.075), at(0.056, -0.108, 0.175), at(0, -0.112, 0.220), at(-0.056, -0.108, 0.175), at(-0.074, -0.090, 0.075)], [0.020, 0.022, 0.024, 0.022, 0.020], n=12)]
    for i, x in enumerate((-0.044, -0.026, -0.009, 0.009, 0.026, 0.044)):
        z = 0.232 - abs(x) * 0.6
        k.append(Cone(at(x, -0.108, z - 0.01), at(x * 1.1, -0.070 + 0.006 * (i % 2), z + 0.028), 0.0098, 0.0042, z=(0, 1, 0)))
    for x, L in ((1, 0.095), (-1, 0.060)):
        k.append((tube([at(x * 0.062, -0.095, 0.165), at(x * 0.088, -0.090, 0.215), at(x * 0.092, -0.090 + L * 0.8, 0.240)], [0.018, 0.015, 0.004 if x > 0 else 0.011], n=7), 0.006))
    return Union(k, 0.006)


def helmet():
    """A hard hat, split down the side by the skull growing under it."""
    c = at(0, 0.045, 0.020)
    dome = Ball(c, (0.136, 0.115, 0.158), HR).shell(-0.008, 0.0)
    q = Union([dome, Ring(c + HR @ np.array([0, 0.004, 0.004]), HR @ np.array([0, 1.0, 0]), 0.148, 0.011, 0.6, (0.93, 1.09))])
    for o in (-0.030, 0, 0.030):       # ribs along the crown
        q = Union([q, tube([c + HR @ np.array([o, 0.040, 0.146]), c + HR @ np.array([o, 0.113, 0.055]), c + HR @ np.array([o, 0.115, -0.050]), c + HR @ np.array([o, 0.050, -0.143])], 0.0075, n=10)], 0.004)
    under = Plate([(-0.3, -0.3), (0.3, -0.3), (0.3, 0.3), (-0.3, 0.3)], 0.30, c + HR @ np.array([0, -0.162, 0]), HR @ euler(90))
    q = q.cut(under, 0.003)
    return q.cut(tube([c + HR @ np.array([0.06, 0.02, 0.16]), c + HR @ np.array([0.075, 0.10, 0.06]), c + HR @ np.array([0.10, 0.09, -0.06])], [0.016, 0.011, 0.002], n=8), 0.002)


LAMP = at(0, 0.108, 0.158)


def lamp():
    d = HR @ norm(np.array([0, 0.10, 1.0]))
    return Union([Rod(LAMP - d * 0.020, LAMP + d * 0.026, 0.040, 0.004).cut(Rod(LAMP + d * 0.012, LAMP + d * 0.04, 0.032, 0.001)), Rod(LAMP - d * 0.04, LAMP - d * 0.015, 0.024, 0.003),
                  tube([LAMP - d * 0.03 + [0.02, 0, 0], at(0.055, 0.155, 0.07), at(0.075, 0.140, -0.04), at(0.05, 0.05, -0.15), (0.05, 0.70, 0.40)], 0.0065, n=16)])


def plates():
    """Scales of horn in rows down the back, each over the one behind."""
    k, sp = [], curve(B.spine_line, 40)
    rows = 9
    for i in range(rows):
        t = i / (rows - 1)
        j = int(3 + t * 32)
        p, q = sp[j], sp[min(j + 1, 40)]
        fwd = norm(np.array(q) - p)
        up = norm(np.cross(fwd, (1, 0, 0)))
        w = 0.045 + 0.215 * math.sin(math.pi * (0.10 + 0.72 * t)) ** 1.0
        n = 5 if 0 < i < rows - 1 else 3
        for c in range(n):
            a = (c - (n - 1) / 2) * (46 if i else 34)
            if abs(a) > 100:
                continue
            o = norm(np.array([math.sin(math.radians(a)), 0, 0]) + up * math.cos(math.radians(a)))
            s = w * (1.0 - 0.12 * abs(c - (n - 1) / 2))
            back = norm(-fwd * 0.97 + o * 0.36)            # free edge lifted, pointing to the tail
            at_ = np.array(p) - up * w * 0.80 + o * w * 0.94 + fwd * 0.015
            R = frame(back, o)
            L = s * 1.0 + 0.045
            k.append(Plate([(-s * 0.46, -L * 0.45), (s * 0.46, -L * 0.45), (s * 0.52, L * 0.10), (s * 0.24, L * 0.52), (0, L * 0.66), (-s * 0.24, L * 0.52), (-s * 0.52, L * 0.10)], 0.026, at_, R, e=0.005, rc=0.010, bend_x=max(0.09, s * 0.95)))
    for s, x in (("l", 1), ("r", -1)):       # shoulder caps
        a = B.leg[0, s][0]
        for i, (dx, dy, dz, r) in enumerate(((0.09, 0.115, 0.02, 0.120), (0.17, 0.060, 0.03, 0.105), (0.05, 0.10, -0.12, 0.100))):
            o = norm((x * (0.4 + i * 0.35), 1, 0))
            k.append(Plate([(-r * 0.7, -r * 0.8), (r * 0.7, -r * 0.8), (r * 0.8, r * 0.1), (0, r * 0.95), (-r * 0.8, r * 0.1)], 0.028, a + [x * dx, dy, dz], frame(norm((x * 0.25, 0.15, -1)), o), e=0.005, rc=0.012, bend_x=r * 1.2))
        el, wr = B.leg[0, s][1], B.leg[0, s][2]
        d = norm(wr - el)
        o = norm(np.array([x * 0.8, 0.9, 0.0]) - d * d.dot((x * 0.8, 0.9, 0)))
        for i, r in enumerate((0.105, 0.098, 0.088)):       # and down the forearms
            k.append(Plate([(-r * 0.7, -r * 0.8), (r * 0.7, -r * 0.8), (r * 0.8, r * 0.1), (0, r * 0.95), (-r * 0.8, r * 0.1)], 0.026, el + d * (0.30 - 0.115 * i) + o * (0.105 + 0.006 * i), frame(norm(o * 0.25 - d), o), e=0.005, rc=0.012, bend_x=r))
    return Union(k).disp(lambda P: ridge(P, 26, 2, s=(1, 1, 0.35), off=4) ** 3 * 0.005 - smooth(0.66, 0.85, fbm(P, 22, 3, off=8)) * 0.008, 0.008)


def horn(c):
    """Horn the colour of the rock it goes through, scraped pale along the edges."""
    n = fbm(c.P, 18, 4)
    c.col = (M.rgb("4b4136") * (0.6 + 0.8 * n)[:, None]).astype(F)
    c.col = M.mix(c.col, M.rgb("8d7d62"), smooth(0.25, 0.8, c.edge * (0.45 + n)) * 0.85)
    c.col = M.mix(c.col, M.rgb("241d17"), smooth(0.93, 0.985, ridge(c.P, 24, 2, s=(1, 1, 0.3), off=7)) * 0.7)
    c.rough = (0.5 + 0.3 * n).astype(F)
    M.finish(c, 0.5, top=0.9)


def paw(s):
    """The broad palm the claws stand in."""
    c, el = B.leg[0, s][2], B.leg[0, s][1]
    k = [B.arm(0, s, 0.01, 1), (Ball(c + [0, 0, 0.02], (0.125, 0.075, 0.100), frame((0, 1, 0.3), claw_line(s, 1)[2] - c)), 0.06), (Cone(el, c, 0.080, 0.095), 0.04)]
    for j in range(3):
        r, m, _ = claw_line(s, j)
        k += [(Cone(c, r + (m - r) * 0.15, 0.048, 0.050), 0.025), (Ball(r + (m - r) * 0.12 + [0, 0.012, 0], (0.053, 0.050, 0.055)), 0.02)]
    return Union(k, 0.03)


def shovels(s, j):
    r, m, t = claw_line(s, j)
    return tube([r + (m - r) * 0.05, r * 0.5 + m * 0.5, m, m * 0.45 + t * 0.55 + [0, 0.018, 0], t], [0.044, 0.045, 0.041, 0.027, 0.003], n=10, flat=(1.05, 0.55), k=0.004, z=(0, 1, 0)).disp(lambda P: ridge(P, 40, 1, s=(1, 1, 0.2), off=j) ** 4 * 0.004, 0.004)


def harness():
    """The haul strap, still buckled, and the ring they lowered it by."""
    def keep(P):
        a = np.abs(P[:, 2] - 0.115 + (P[:, 1] - 0.6) * 0.15) - 0.030
        b = np.abs(P[:, 2] + 0.30 + (P[:, 1] - 0.6) * 0.1) - 0.026
        return np.minimum(a, b)
    return garment(TRUNK.grow(0.045), keep, 0.012)


def parts():
    mid = ["pelvis"] + SPINE + ["neck_01"]
    pts = curve(B.spine_line, 6)
    skin = M.flesh("7a6d62", bruise="4c3c40", limb=lambda P: np.maximum(smooth(0.30, 0.08, P[:, 1]), smooth(0.52, 0.72, P[:, 2]) * (np.abs(P[:, 0]) > 0.25)) * 0.9, bloom=near(pts[1:5], 0.24, 0.12), wet=0.15, dust=0.7)
    out = [
        Part("torso", TRUNK, skin, mid, 0.008, 3800, detail=skin_detail, soft=0.08, hide=False),
        Part("head", head(), M.flesh("7f7267", bruise="4c3c40", wet=0.2, dust=0.4), ["spine_03", "neck_01", "Head"], 0.0045, 2600, detail=skin_detail, uv=1.4, soft=0.05),
        Part("eyes", Union([Ball(at(x * 0.058, -0.004, 0.141), 0.0125) for x in (1, -1)]), M.glowing("8ff5dc", 1, 0.8), "Head", 0.003, 120, hide=False),
        Part("jaw", jaw(), M.bone("9c8a66", "3d2f20"), "Head", 0.0035, 1100, uv=1.2),
        Part("helmet", helmet(), M.painted("a07a22", wear=1.0, steel="b7a27a", rough=0.6, dust=0.6, top=1.0), "Head", 0.0035, 2000, uv=1.3),
        Part("lamp", lamp(), M.metal("33312e", rough=0.6, heat=0.7), "Head", 0.003, 900, uv=1.1),
        Part("lens", Ball(LAMP + HR @ np.array([0, 0.001, 0.012]), (0.031, 0.031, 0.016), HR), M.glowing("8ff5dc", 1, 1.0), "Head", 0.003, 160, hide=False),
        Part("plates", plates(), horn, mid + B.bones(0, "l")[1:3] + B.bones(0, "r")[1:3], 0.006, 6800, soft=0.03, detail=lambda P: ridge(P, 70, 2, s=(1, 1, 0.25), off=3) ** 3 * 0.002),
        Part("bloom", Union([clumps([(p + np.array([0.02 * (-1) ** i, -0.035, 0.02]), 0.07) for i, p in enumerate(pts[1:6])]), (tube([p - np.array([0, 0.03, 0]) for p in pts[1:6]], 0.045, n=14), 0.03)], 0.03), M.growth(glow=0.6), mid, 0.006, 1800, soft=0.05, uv=0.8),
        Part("lights", sac_balls([(p + np.array([0.055 * (-1) ** i, 0.006, 0.06 * ((i % 3) - 1)]), 0.026 - 0.003 * (i % 3)) for i, p in enumerate(curve(B.spine_line, 11)[1:11])]), M.sac(), mid, 0.005, 700, uv=0.6, soft=0.03),
    ]
    st, st_in = harness()
    out.append(Part("harness", st, M.leather("4a3722", dust=0.7, top=0.9), ["pelvis"] + SPINE, 0.0055, 1500, soft=0.06, hide=False, drop=st_in))
    for i, s in B.pairs():
        b = B.bones(i, s)
        if i == 0:
            out += [Part("paw_" + s, paw(s), skin, b, 0.0065, 2800, detail=skin_detail, soft=0.05, hide=False)]
            out += [Part("shovel%d_%s" % (j, s), shovels(s, j), M.bone("76684f", "2b231a", dust=0.4), "shovel%d_%s" % (j, s), 0.004, 520, uv=1.1) for j in range(3)]
        else:
            out += [Part("leg%d_%s" % (i, s), B.arm(i, s, (0, 1.35, 1.5)[i]), skin, b, 0.0055, 2000, detail=skin_detail, soft=0.03, hide=False),
                    Part("nails%d_%s" % (i, s), B.nails(i, s, (0, 1.35, 1.5)[i], thick=1.25), M.bone("6b5d46", "231d16"), "Foot%d_%s" % (i, s), 0.003, 380)]
    return out


# --- movement ------------------------------------------------------------------------------------

G = Gait(B, pole=(0.9, 0.7, 0), radii={"pelvis": 0.17, "spine_02": 0.20, "spine_03": 0.21, "Head": 0.12})


def grip(p, k):
    for s, x in (("l", 1), ("r", -1)):
        for j in range(3):
            p.turn("shovel%d_%s" % (j, s), x=k, y=(j - 1) * 2 * -x)


def fore(p, s, d=(0, 0, 0), pitch=0.0):
    G.step(p, 0, s, G.home[0, s] + np.array(d, float), pitch=pitch, pole=(1.0, 0.5, -0.4))


def idle(t, p):
    L = 3.4
    w = 2 * math.pi * t / L
    p.move("pelvis", (0.02 * math.sin(w), 0.012 * math.sin(2 * w), 0))
    p.spread(SPINE, y=5 * math.sin(w), x=2.5 * math.sin(2 * w))
    snif = keys({0: 0, 1.1: 0, 1.3: 1, 1.4: 0.6, 1.5: 1, 1.6: 0.6, 1.7: 1, 2.1: 0}, L)(t)
    p.turn("neck_01", x=-8 * snif, y=14 * math.sin(w))
    p.turn("Head", x=-12 * snif, y=10 * math.sin(w), z=6 * math.cos(w))
    scr = keys({0: 0, 2.2: 0, 2.42: 1, 2.62: -0.7, 2.9: 0}, L)(t)
    grip(p, 6 * math.sin(2 * w))
    for i, s in B.pairs():
        if i:
            G.step(p, i, s)
    fore(p, "r", (0, 0.012 * math.sin(w), 0))
    fore(p, "l", (0, 0.10 * max(scr, 0), 0.10 * scr), pitch=-16 * max(scr, 0) + 14 * max(-scr, 0))


T_RUN = 0.52


def run(t, p):
    """Rowing itself along: the shovels bite and haul, the short legs shove."""
    u = G.run(t, p, T_RUN, reach=0.46, duty=0.40, lift=0.10, low=0.03, bob=0.03, sway=7, skip=[(0, "l"), (0, "r")])
    w = 2 * math.pi * u
    p.turn("Head", x=-8 + 6 * math.sin(2 * w))
    for s, off in (("l", 0.0), ("r", 0.5)):
        q = (u + off) % 1.0
        z = keys({0: 0.24, 0.42: -0.34, 0.60: -0.20, 0.88: 0.30}, 1.0)(q)
        y = keys({0: -0.10, 0.36: -0.10, 0.62: 0.14, 0.86: 0.08}, 1.0)(q)
        fore(p, s, (0.04 * (1 if s == "l" else -1), y, z), pitch=keys({0: 0, 0.40: 34, 0.62: 10, 0.86: -26}, 1.0)(q))
    grip(p, 8 * math.sin(w))


def brace(t, p):
    w = 2 * math.pi * t
    p.move("pelvis", (0.01 * math.sin(3 * w), -0.06, -0.06))
    p.spread(SPINE, x=10)
    p.turn("Head", x=-22, y=5 * math.sin(w))
    for i, s in B.pairs():
        if i:
            G.step(p, i, s)
        else:
            fore(p, s, (0.05 * (1 if s == "l" else -1), 0.16 + 0.02 * math.sin(w), -0.10), pitch=-24)
    grip(p, -10)


def attack(t, p):
    """Heaves the front of itself up and brings both shovels down together."""
    up = keys({0: 0, 0.26: 1, 0.33: 0.95, 0.42: 0, 1.05: 0})(t)
    hit = keys({0: 0, 0.32: 0, 0.42: 1, 0.66: 0.95, 1.05: 0})(t)
    p.move("pelvis", (0, 0.02 * up - 0.05 * hit, -0.05 * up + 0.16 * hit))
    p.turn("pelvis", x=-26 * up + 5 * hit)
    p.spread(SPINE, x=-36 * up + 14 * hit)
    p.turn("Head", x=18 * up - 12 * hit)
    ch = p.at("spine_03")
    for i, s in B.pairs():
        x = 1 if s == "l" else -1
        if i:
            G.step(p, i, s)
            continue
        h = G.home[0, s]
        q = keys({0: h, 0.14: ch + [x * 0.52, 0.06, 0.28], 0.27: ch + [x * 0.42, 0.46, 0.22], 0.34: ch + [x * 0.30, 0.48, 0.40], 0.42: np.array([x * 0.22, 0.24, 0.98]), 0.52: np.array([x * 0.20, 0.17, 0.90]), 0.70: np.array([x * 0.24, 0.17, 0.80]), 1.05: h})(t - (0.02 if s == "r" else 0))
        G.step(p, 0, s, q, pitch=keys({0: 0, 0.27: -70, 0.34: -60, 0.42: 25, 0.55: 45, 0.72: 30, 1.05: 0})(t), pole=(1.0, 0.5, -0.4))
    grip(p, -16 * up + 14 * hit)


def hit(t, p):
    k, late = G.flinch(t, p)
    for s in "lr":
        fore(p, s, (0.08 * late * (1 if s == "l" else -1), 0.14 * late, -0.06 * k), pitch=-30 * late)


def death(t, p):
    """Its own weight takes it: the front end drops, it rolls on its side, the shovels fall open."""
    snap = keys({0: 0, 0.08: 1, 0.35: 0.2, 0.5: 0})(t)
    drop = keys({0: 0, 0.10: 0.05, 0.42: 1.0, 1.7: 1})(t)
    roll = keys({0: 0, 0.34: 0.03, 0.80: 1.04, 0.92: 0.97, 1.04: 1, 1.7: 1})(t)
    p.turn("pelvis", x=-8 * snap + 6 * drop * (1 - roll), z=-74 * roll, y=-10 * roll)
    p.spread(SPINE, x=-14 * snap + 12 * roll, y=12 * roll)
    p.turn("Head", x=-16 * snap + 10 * drop, y=16 * roll, z=-12 * roll)
    rad = {"pelvis": 0.17, "spine_02": 0.19 + 0.05 * roll, "spine_03": 0.21 + 0.06 * roll, "Head": 0.13}
    low = min(p.at(b)[1] - r for b, r in rad.items())
    p.move("pelvis", (0, -low * drop - 0.04 * snap, -0.08 * snap))
    for i, s in B.pairs():
        x = 1 if s == "l" else -1
        root = p.at("femur%d_%s" % (i, s))
        a, b, f = B.leg[i, s]
        L = np.linalg.norm(b - a) + np.linalg.norm(f - b)
        g = p.G[p.i(B.on[i])]
        rest = G.home[i, s] + [x * 0.08 * drop, 0, 0]
        lie = root + g @ np.array([x * 0.30 * L, -0.62 * L, (0.38, 0.12, -0.25)[i] * L])
        lie[1] = max(lie[1], 0.10 if i == 0 else 0.05)
        G.step(p, i, s, rest * (1 - roll) + lie * roll, pitch=(20 if i == 0 else 40) * roll, pole=None if roll < 0.4 else tuple((1 - roll) * np.array(G.pole) + roll * np.array((0.5, 0.2, 0.6))))
    grip(p, -14 * snap + 18 * roll)


def clips(sk):
    return [Clip("Burrower_Idle", sk, 3.4, idle, loop=True), Clip("Burrower_Run", sk, T_RUN, run, loop=True), Clip("Burrower_Brace", sk, 1.0, brace, loop=True), Clip("Burrower_Attack", sk, 1.05, attack),
            Clip("Burrower_HitReact", sk, 0.45, hit), Clip("Burrower_Death", sk, 1.7, death)]
