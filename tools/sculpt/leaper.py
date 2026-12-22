"""The Leaper: it has never stood still on level ground. The legs took everything the rest of the
body had; the skin has split off the thighs, the arms are two hooks to land on, and the skull has
been pushed out of shape by a pair of blind black eyes. Folded up like a locust until it goes."""
import math

import numpy as np

import paint as M
from anim import Clip, keys
from build import Part
from infected import SPINE, Body, Mover, clumps, garment, near, raw, sac_balls, shelf, skin_detail, spikes
from sdf import Ball, Cone, F, Union, curve, euler, fbm, frame, noise, norm, ridge, smooth, tube

B = Body({
    "pelvis": (0, 0.66, -0.24), "spine_01": (0, 0.76, -0.20), "spine_02": (0, 0.87, -0.11), "spine_03": (0, 0.96, 0.02), "neck_01": (0, 1.03, 0.16), "Head": (0, 1.06, 0.29),
    "clavicle": (0.04, 1.00, 0.12), "upperarm": (0.165, 0.965, 0.10), "lowerarm": (0.255, 0.70, -0.03), "hand": (0.235, 0.36, 0.17),
    "thigh": (0.135, 0.65, -0.20), "calf": (0.265, 0.80, 0.20), "foot": (0.235, 0.33, -0.27), "ball": (0.25, 0.045, -0.02),
}, right={"hand": (0.25, 0.33, 0.21)}, arm=0.92, leg=1.0, hand=1.15, claw=1.35, toes=1.0, fingers=2)
J = B.J
skeleton = B.skeleton


def leg(s):
    x = 1 if s == "l" else -1
    hp, kn, an, ba = (J[n + s] for n in ("thigh_", "calf_", "foot_", "ball_"))
    d1, d2, d3 = norm(kn - hp), norm(an - kn), norm(ba - an)
    up = norm(np.cross(d1, (x, 0, 0)))
    up = up if up[1] > 0 else -up
    k = [Cone(hp, kn, 0.100, 0.044)]
    k += [(Cone(hp + d1 * 0.02 + up * 0.03, hp + d1 * 0.31 + up * 0.030, 0.118, 0.046), 0.022)]          # the great muscle over the top
    k += [(Cone(hp + d1 * 0.04 - up * 0.045, hp + d1 * 0.34 - up * 0.022, 0.098, 0.030), 0.014)]          # and its opposite underneath
    k += [(Cone(hp + d1 * 0.05 + [x * 0.045, 0, 0], hp + d1 * 0.33 + [x * 0.02, 0, 0], 0.088, 0.026), 0.010)]
    k += [(Ball(kn, (0.040, 0.046, 0.046)), 0.015), (Ball(kn + up * 0.02 + d1 * 0.02, (0.030, 0.026, 0.034)), 0.01)]
    k += [(Cone(kn, an, 0.034, 0.024), 0.02), (Cone(kn + d2 * 0.05 + [0, 0, -0.028], kn + d2 * 0.30 + [0, 0, -0.022], 0.040, 0.014), 0.014), (Cone(kn + d2 * 0.03 + [0, 0, 0.024], kn + d2 * 0.42 + [0, 0, 0.014], 0.020, 0.009), 0.008)]
    k += [(Cone(kn + d2 * 0.28 - [0, 0, 0.034], an + [0, 0.02, -0.05], 0.011, 0.012), 0.008), (Cone(an + [0, 0.02, -0.05], an + d3 * 0.10 + [0, 0, -0.035], 0.013, 0.016), 0.012)]   # the spring
    k += [(Ball(an + [0, 0, -0.012], (0.028, 0.032, 0.040)), 0.015)]
    k += [(Cone(an, ba, 0.026, 0.024), 0.02), (Cone(an + d3 * 0.05 + [0, 0.012, 0.02], ba + [0, 0.02, 0.01], 0.012, 0.012), 0.008)]
    for i, (o, L) in enumerate(((-0.045, 0.19), (0.0, 0.225), (0.045, 0.18))):      # three long toes
        a = ba + [x * o * 0.4, 0, 0]
        m = ba + [x * o * 1.5, 0.018, L * 0.45]
        e = ba + [x * o * 2.0, -0.022, L]
        k += [(Cone(a, m, 0.017, 0.013), 0.010), (Ball(m, 0.0155), 0.006), (Cone(m, e, 0.013, 0.010), 0.004)]
    k += [(Cone(ba, ba + [0, -0.018, -0.085], 0.018, 0.010), 0.01)]
    R = frame(d1).astype(F)

    def split(P):       # the thigh comes apart into its muscles
        q = (P - F(hp)) @ R
        an = np.arctan2(q[:, 0], q[:, 2])
        return (np.abs(np.cos(an * 3.5 + 0.8 + q[:, 1] * 5)) ** 0.6 - 0.75) * 0.022 * smooth(0.0, 0.08, q[:, 1]) * smooth(0.36, 0.24, q[:, 1]) * smooth(0.22, 0.16, np.hypot(q[:, 0], q[:, 2]))
    return Union(k, 0.02).disp(split, 0.018)


def leg_skin(s):
    """Raw muscle on the thigh where the skin split, the rest grey to black."""
    kn, hp = F(J["calf_" + s]), F(J["thigh_" + s])
    fl = M.flesh("85806f", limb=lambda P: smooth(0.42, 0.05, P[:, 1]) * 0.95)
    mu = raw()

    def f(c):
        d = c.P - hp
        a = norm(kn - hp).astype(F)
        t = d @ a
        g = smooth(0.01, 0.06, t) * smooth(0.40, 0.30, t) + (fbm(c.P, 14, 3, off=4) - 0.5) * 0.9 - 0.12
        g = np.minimum(g, smooth(0.20, 0.15, np.linalg.norm(d - t[:, None] * a, axis=1)))
        k = smooth(0.42, 0.52, g)
        fl(c)
        keep = c.col.copy(), c.rough.copy()
        mu(c)
        lip = smooth(0.0, 0.5, k) * smooth(1.0, 0.5, k)
        c.col = M.mix(M.mix(keep[0], c.col, k), M.rgb("2a1210"), lip * 0.8)
        c.rough = M.mix(keep[1], c.rough, k)
    return f


def leg_detail(s):
    kn, hp = J["calf_" + s], J["thigh_" + s]
    R = frame(kn - hp).astype(F)

    def f(P):
        q = (P - F(hp)) @ R
        an = np.arctan2(q[:, 0], q[:, 2])
        t = smooth(0.0, 0.05, q[:, 1]) * smooth(0.42, 0.34, q[:, 1])
        return skin_detail(P) + np.cos(an * 26 + noise(P, 14) * 6) * 0.0014 * t
    return f


TRUNK = B.trunk(chest=(0.125, 0.165, 0.105), waist=0.068, hips=0.125, g=0.92, knuckles=0.018)


def head():
    """Long skull, the brow gone, sockets the size of fists."""
    c, R = J["Head"], euler(18)
    at = B.at = lambda *p: c + R @ np.array(p, float)
    k = [Ball(at(0, 0.045, -0.01), (0.070, 0.070, 0.115), R), (Ball(at(0, -0.002, 0.085), (0.040, 0.038, 0.060), R), 0.04)]
    k += [(Cone(J["neck_01"] - [0, 0.02, 0.04], at(0, 0, -0.03), 0.050, 0.046), 0.05)]
    for x in (1, -1):
        k += [(Cone(at(x * 0.03, -0.01, 0.12), at(x * 0.066, -0.005, 0.0), 0.012, 0.016), 0.02), (Cone(at(x * 0.04, -0.03, -0.03), J["neck_01"] + [x * 0.05, -0.03, 0], 0.016, 0.018), 0.02)]
    h = Union(k, 0.03)
    for p, r in EYES:
        h = h.cut(Ball(at(*p), r * 1.12), 0.008)
    for x in (1, -1):       # a heavy lid over the big ones
        h = Union([h, tube([at(x * 0.030, 0.082, 0.085), at(x * 0.062, 0.088, 0.066), at(x * 0.082, 0.070, 0.030)], [0.010, 0.014, 0.010], n=6)], 0.012)
    return h.cut(Ball(at(0, -0.044, 0.085), (0.030, 0.020, 0.065), R), 0.008)


EYES = [((0.056, 0.052, 0.062), 0.032), ((-0.058, 0.050, 0.060), 0.029), ((0.074, 0.058, 0.004), 0.018), ((-0.073, 0.062, 0.006), 0.021), ((-0.076, 0.036, -0.030), 0.012), ((0.040, 0.012, 0.100), 0.012), ((0.026, 0.094, 0.060), 0.011)]


def eyes():
    return Union([Ball(B.at(*p), r) for p, r in EYES])


def eye_paint(c):
    """Black glass, crazed like an insect's, one spark of teal deep in each."""
    from sdf import cells
    d1, d2, _ = cells(c.P, 190)
    c.col = (M.rgb("0b0f10") * (0.7 + 0.8 * smooth(0.0, 0.2, d2 - d1))[:, None]).astype(F)
    for p, r in EYES:
        o = np.array([math.copysign(0.45, p[0]), 0.15, 0.85]) if p[2] > 0.05 else np.array([math.copysign(0.95, p[0]), 0.15, 0.2])
        d = np.linalg.norm(c.P - F(B.at(*p) + euler(18) @ norm(o) * r), axis=1) / F(r)
        c.glow[:, 1] = np.maximum(c.glow[:, 1], smooth(0.62, 0.30, d))
        c.col = M.mix(c.col, M.rgb("8ff5dc"), smooth(0.58, 0.25, d))
    c.rough[:] = 0.06


def mandibles():
    """Two halves of a jaw, bent in like pincers, and what teeth are left above."""
    at = B.at
    k = []
    for x in (1, -1):
        k.append(tube([at(x * 0.046, -0.022, 0.030), at(x * 0.060, -0.052, 0.080), at(x * 0.044, -0.060, 0.128), at(x * 0.008, -0.050, 0.150)], [0.013, 0.014, 0.010, 0.0015], flat=(0.7, 1.3), n=10, k=0.004))
        for i in range(4):
            p = at(x * (0.010 + i * 0.008), -0.020 - 0.002 * i, 0.128 - 0.017 * i)
            k.append(Cone(p, p + euler(18) @ np.array((0, -0.020, 0.006)), 0.0045, 0.001))
            q = at(x * (0.052 - 0.011 * i), -0.050 - 0.002 * i, 0.095 + 0.016 * i)
            k.append(Cone(q, q + euler(18) @ np.array((-x * 0.010, 0.016, 0.004)), 0.0048, 0.001))
    return Union(k)


def sail():
    """Bracket fungus standing in a row down the spine like a crest."""
    sp = B.spine_line
    k = [(tube([sp[0], sp[1], sp[2], sp[3], sp[4]], [0.012, 0.022, 0.028, 0.030, 0.018], n=14), 0.02)]
    for i, p in enumerate(curve(sp[:5], 6)[1:]):
        r = [0.050, 0.068, 0.082, 0.080, 0.060, 0.042][i]
        x = (-1) ** i
        b = norm(B.back + np.array([0.35 * x, 0.35, 0]))
        k.append((shelf(p, norm(B.up * 0.8 + [0, 0.5, 0] + b * 0.2), b, r, 0.009), 0.01))
        k.append((shelf(p + [0.03 * -x, 0, 0], norm(B.up + [0, 0.4, 0]), norm(B.back + np.array([-0.7 * x, 0, 0])), r * 0.6, 0.008), 0.01))
    k.append(clumps([(sp[3] + [0.03, 0, 0], 0.030), (sp[2] + [-0.03, 0, 0], 0.028), (sp[4], 0.026)]))
    return Union(k, 0.014)


def lights():
    sp = B.spine_line
    out = []
    for i, p in enumerate(curve(sp[:5], 9)):
        x = (-1) ** i
        o = norm(B.back + np.array([0.6 * x, 0.2, 0]))
        out.append((np.array(p) + o * 0.022 + [0.022 * x, 0, 0], 0.013 + 0.008 * math.sin(i / 9 * math.pi) + 0.003 * (i % 3), o))
    for s, x in (("l", 1), ("r", -1)):     # and where the thighs join
        out += [(J["thigh_" + s] + [x * 0.06, 0.055, -0.045], 0.020, (x, 0.6, -0.8)), (J["thigh_" + s] + [x * 0.085, 0.02, -0.035], 0.014, (x, 0.2, -0.6))]
    return sac_balls(out)


def strap():
    """All that is left on it: the belt and a flap of the coverall."""
    pe = J["pelvis"]
    loose = Union([TRUNK, (Ball(pe + [0, 0.02, 0.0], (0.150, 0.105, 0.125), euler(30)), 0.03)], 0.03)

    def keep(P):
        a = B.up.astype(F)
        t = (P - F(pe)) @ F(norm(J["spine_02"] - pe))
        n = fbm(P, 20, 3, s=(1, 0.3, 1), off=5) - 0.5
        flap = np.where(P[:, 2] > pe[2] + 0.02, 0.20, 0.12)
        return np.maximum(t - 0.085 + n * 0.05, -t - flap + n * 0.26)
    return garment(loose.disp(lambda P: ridge(P, 14, 2, off=5) ** 3 * 0.010 + 0.007, 0.018), keep)


def parts():
    sp = B.spine_line
    skin = M.flesh("85806f", limb=lambda P: smooth(0.62, 0.36, P[:, 1]) * (np.abs(P[:, 0]) > 0.19), bloom=near(sp[1:5], 0.13, 0.05))
    base = [p for p in B.parts(TRUNK, skin) if not p.name.startswith("leg_")]
    for p in base:      # at rest the elbows sit inside the thighs; neither may hide the other
        p.hide = p.hide and not p.name.startswith("arm_")
    st, st_in = strap()
    out = base + [
        Part("head", head(), M.flesh("85806f", wet=0.3, bloom=near([J["Head"] + [0, 0.09, -0.10]], 0.1, 0.03)), ["neck_01", "Head"], 0.0035, 2200, detail=skin_detail, uv=1.6, soft=0.02),
        Part("eyes", eyes(), eye_paint, "Head", 0.003, 600, uv=1.6, hide=False),
        Part("mandibles", mandibles(), M.bone("8d7c5c"), "Head", 0.0022, 620, uv=1.3),
        Part("sail", sail(), M.growth(), ["pelvis"] + SPINE + ["neck_01"], 0.004, 4000, soft=0.03),
        Part("lights", lights(), M.sac(), ["pelvis"] + SPINE + ["neck_01", "thigh_l", "thigh_r"], 0.004, 800, uv=0.7, soft=0.01),
        Part("strap", st, M.cloth("4a4436", var=0.6, fade="80755c", dust=0.6), ["pelvis", "spine_01", "spine_02"], 0.0045, 1800, soft=0.03, hide=False, drop=st_in),
    ]
    for s in "lr":
        x = 1 if s == "l" else -1
        nails = Union([tube([J["ball_" + s] + [x * o * 1.95, -0.020, L - 0.006], J["ball_" + s] + [x * o * 2.1, -0.018, L + 0.035], J["ball_" + s] + [x * o * 2.2, -0.040, L + 0.062]], [0.010, 0.008, 0.001], n=5) for o, L in ((-0.045, 0.19), (0.0, 0.225), (0.045, 0.18))])
        out += [Part("knee_spur_" + s, spikes([(J["calf_" + s] + [0, 0.03, 0.02], (x * 0.2, 0.7, 0.9), 0.10, 0.016)]), M.bone("a08f6e"), "calf_" + s, 0.003, 90),
                Part("elbow_spur_" + s, spikes([(J["lowerarm_" + s] + [0, 0, -0.015], (x * 0.2, 0.2, -1), 0.12, 0.014)]), M.bone("a08f6e"), "lowerarm_" + s, 0.003, 90)]
        out += [Part("leg_" + s, leg(s), leg_skin(s), B.leg_bones(s), 0.005, 3600, detail=leg_detail(s), soft=0.03, hide=False), Part("nails_" + s, nails, M.bone("6b5f4c", "1d1814"), "ball_" + s, 0.0025, 260)]
    return out


# --- movement ------------------------------------------------------------------------------------

G = Mover(B, elbow=(0.8, 0.25, -1), knee=(0.45, 0.7, 1), foot_yaw=9)
SPR = {"claw1b_l": (300, 14, 0.4), "claw1b_r": (300, 14, 0.4)}


def coil(p, k):
    """Folds the whole body down between its knees."""
    p.move("pelvis", (0, -0.13 * k, -0.03 * k))
    p.turn("pelvis", x=6 * k)
    p.spread(SPINE, x=6 * k)
    p.turn("neck_01", x=-10 * k)
    p.turn("Head", x=-12 * k)


def idle(t, p):
    L = 2.6
    w = 2 * math.pi * t / L
    jolt = keys({0: 0, 0.8: 0, 0.86: 1, 1.0: 0.2, 1.08: 0.8, 1.25: 0, 2.0: 0}, L)(t)
    coil(p, 0.25 + 0.16 * math.sin(w) + 0.45 * jolt)
    p.move("pelvis", (0.018 * math.sin(w), 0, 0.012 * math.sin(2 * w)))
    p.spread(SPINE, y=6 * math.sin(w), x=2 * math.sin(4 * w))
    tick = keys({0: 0, 0.35: 0, 0.42: 26, 0.78: 24, 0.86: -8, 1.5: -10, 1.57: -34, 2.0: -30, 2.08: 0}, L)(t)
    roll = keys({0: 0, 0.35: 0, 0.42: -18, 0.78: -16, 0.86: 6, 1.5: 6, 1.57: 22, 2.0: 20, 2.08: 0}, L)(t)
    p.turn("Head", y=tick, z=roll)
    for s in "lr":
        x = 1 if s == "l" else -1
        G.feet(p, s)
        tap = keys({0: 0, 1.7: 0, 1.77: 1, 1.86: 0, 1.93: 1, 2.02: 0}, L)(t) if s == "l" else 0
        G.hands(p, s, G.rest_hand(p, s) + [0.02 * x, 0.05 + 0.035 * tap, 0.03], wrist=(-10, 0, 0), curl=10 - 12 * tap)


T_RUN = 0.62


def run(t, p):
    """It does not run, it is thrown: both legs fire together and it lands on its hooks."""
    u = t / T_RUN
    c = keys
    y = c({0.0: -0.10, 0.10: -0.16, 0.24: -0.02, 0.50: 0.20, 0.78: 0.06}, 1.0)(u)
    pit = c({0.0: 16, 0.12: 8, 0.28: -22, 0.55: 4, 0.82: 24}, 1.0)(u)
    p.move("pelvis", (0, y, 0.03))
    p.turn("pelvis", x=pit)
    p.spread(SPINE, x=c({0.0: 14, 0.14: 16, 0.32: -20, 0.6: 0, 0.85: 12}, 1.0)(u), y=3 * math.sin(2 * math.pi * u))
    p.turn("neck_01", x=-pit * 0.45)
    p.turn("Head", x=-pit * 0.55)
    h, ch = p.at("pelvis"), p.at("spine_03")
    for s, off in (("l", 0.0), ("r", 0.045)):
        x = 1 if s == "l" else -1
        q = (u - off) % 1.0
        z = c({0.0: 0.34, 0.26: -0.52, 0.42: -0.62, 0.66: -0.18, 0.88: 0.40}, 1.0)(q)
        fy = c({0.0: 0.33, 0.14: 0.31, 0.26: 0.42, 0.42: 0.62, 0.66: 0.62, 0.88: 0.44}, 1.0)(q)
        pt = c({0.0: -8, 0.12: 0, 0.26: 46, 0.42: 74, 0.66: 40, 0.9: -16}, 1.0)(q)
        G.feet(p, s, np.array([x * 0.20, fy, h[2] + z]), pitch=pt, toe=c({0.0: 6, 0.12: 0, 0.26: -34, 0.42: 8, 0.7: 10}, 1.0)(q))
        q = (u + 0.06 - off * 2) % 1.0
        hz = c({0.0: 0.24, 0.16: -0.06, 0.36: 0.06, 0.62: 0.42, 0.9: 0.44}, 1.0)(q)
        hy = c({0.0: 0.20, 0.10: 0.19, 0.24: 0.42, 0.5: 0.78, 0.8: 0.48}, 1.0)(q)
        G.hands(p, s, np.array([x * 0.22, hy, ch[2] + hz]), wrist=(c({0.0: -30, 0.2: 20, 0.5: -50, 0.85: -60}, 1.0)(q), 0, 0), curl=c({0.0: -6, 0.25: 26, 0.6: -10}, 1.0)(q))


def brace(t, p):
    """Wound right down and shaking with it: it is about to leave the ground."""
    w = 2 * math.pi * t
    coil(p, 1.25 + 0.05 * math.sin(w * 1) + 0.02 * math.sin(w * 11))
    p.turn("Head", z=4 * math.sin(w))
    for s in "lr":
        x = 1 if s == "l" else -1
        G.feet(p, s, G.foot[s] + [0.03 * x, 0, 0])
        G.hands(p, s, G.hand[s] + [0.10 * x, -0.16, 0.05], wrist=(-24, 0, 0), curl=4, spread=8)


def attack(t, p):
    """Rears up off the forelegs, drops both hooks from above the head."""
    up = keys({0: 0, 0.21: 1, 0.29: 0.9, 0.37: 0, 0.9: 0})(t)
    hit = keys({0: 0, 0.27: 0, 0.36: 1, 0.50: 0.95, 0.85: 0})(t)
    p.move("pelvis", (0, 0.10 * up - 0.05 * hit, -0.02 * up + 0.20 * hit))
    p.turn("pelvis", x=-34 * up + 10 * hit)
    p.spread(SPINE, x=-34 * up + 26 * hit, y=8 * hit)
    p.turn("neck_01", x=22 * up)
    p.turn("Head", x=30 * up - 24 * hit)
    ch = p.at("spine_03")
    for s in "lr":
        x = 1 if s == "l" else -1
        G.feet(p, s, G.foot[s] + [0.02 * x, 0, 0.05 * hit], pitch=16 * hit, toe=-16 * hit)
        lag = 0.0 if s == "r" else 0.025
        rest = G.rest_hand(p, s) + [0.02 * x, 0.05, 0.03]
        q = keys({0: rest, 0.12: ch + [x * 0.34, -0.10, 0.30], 0.24: ch + [x * 0.30, 0.44, 0.06], 0.30: ch + [x * 0.22, 0.50, 0.26], 0.36: ch + [x * 0.10, 0.06, 0.52], 0.44: ch + [x * 0.05, -0.36, 0.34], 0.56: ch + [x * 0.10, -0.42, 0.20], 0.9: rest})(t - lag)
        G.hands(p, s, q, elbow=(1, 0.5, -0.4), wrist=(keys({0: -10, 0.2: -80, 0.3: -120, 0.37: -50, 0.46: 10, 0.9: -10})(t - lag), 0, 0), curl=keys({0: 10, 0.24: -20, 0.38: 0, 0.46: 34, 0.9: 10})(t - lag), spread=8 * up)


def leap(t, p):
    """The spring lets go: one long line from toe to hook."""
    k = keys({0: 0, 0.10: 0.6, 0.18: 1, 0.42: 0.7, 0.7: 0.1})(t)
    p.move("pelvis", (0, 0.10 * k, 0))
    p.turn("pelvis", x=26 * k)
    p.spread(SPINE, x=-20 * k)
    p.turn("Head", x=-26 * k)
    h, ch = p.at("pelvis"), p.at("spine_03")
    for s in "lr":
        x = 1 if s == "l" else -1
        G.feet(p, s, h + [x * 0.17, -0.38 - 0.10 * (1 - k), -0.62 * k + 0.05 * (s == "l")], pitch=66 * k, toe=20 * k)
        G.hands(p, s, ch + [x * (0.26 + 0.12 * k), 0.24 * k - 0.35 * (1 - k), 0.44], wrist=(-70 * k, 0, 0), curl=-14 * k, spread=8)


def hit(t, p):
    k, late = G.flinch(t, p)
    coil(p, 0.4 * k)
    for s in "lr":
        x = 1 if s == "l" else -1
        G.hands(p, s, G.rest_hand(p, s) + [0.02 * x + 0.14 * x * late, 0.05 + 0.20 * late, 0.03 + 0.10 * late], wrist=(-10 - 40 * late, 0, 0), curl=10 - 20 * late)


def death(t, p):
    """Everything fires at once, then nothing does: it flips on its side and the legs draw up."""
    snap = keys({0: 0, 0.07: 1, 0.32: 0.4, 0.6: 0})(t)
    fall = keys({0: 0, 0.12: 0.05, 0.52: 1.03, 0.62: 0.97, 0.72: 1.0, 1.7: 1.0})(t)
    curl = keys({0: 0, 0.55: 0.1, 1.25: 1, 1.7: 1})(t)
    kick = keys({0: 0, 0.66: 0, 0.74: 1, 0.86: 0.1, 0.96: 0.6, 1.1: 0})(t)
    p.move("pelvis", (0.10 * fall, 0.10 * snap - 0.05, -0.10 * snap))
    p.turn("pelvis", z=-82 * fall, x=-20 * snap + 10 * fall, y=-10 * fall)
    p.spread(SPINE, x=-30 * snap + 34 * curl, y=10 * fall)
    p.turn("Head", x=-20 * snap + 26 * curl, z=-16 * fall)
    if fall > 0:
        G.settle(p, {"pelvis": 0.11, "spine_02": 0.11, "spine_03": 0.115, "Head": 0.08}, min(1, fall))
    h, ch = p.at("pelvis"), p.at("spine_03")
    for s in "lr":
        x = 1 if s == "l" else -1
        low = 0.09 if s == "r" else 0.30
        fold = np.array([h[0] - 0.40 + 0.12 * curl + 0.10 * kick * (s == "l"), low, h[2] + 0.06 + (0.12 if s == "l" else -0.10) - 0.34 * kick])
        e = G.foot[s] * (1 - fall) + fold * fall + [0, 0.10 * snap * (1 - fall), 0]
        G.feet(p, s, e, pitch=(40 + 30 * curl) * fall, toe=14 * fall, yaw=9 - 60 * fall * x, knee=(0.45 * (1 - fall), 0.7 * (1 - fall) + 0.15 * x * fall, 1))
        lie = np.array([h[0] - 0.24 + 0.08 * curl, 0.05 if s == "r" else 0.16, ch[2] + (0.34 if s == "l" else 0.42) - 0.12 * curl])
        G.hands(p, s, (G.rest_hand(p, s) + np.array([x * 0.2, 0.2, 0.1]) * snap) * (1 - fall) + lie * fall, wrist=(-40 * fall, 0, 0), curl=10 + 24 * curl)


def clips(sk):
    return [Clip("Leaper_Idle", sk, 2.6, idle, loop=True, springs=SPR), Clip("Leaper_Run", sk, T_RUN, run, loop=True, springs=SPR), Clip("Leaper_Brace", sk, 1.0, brace, loop=True),
            Clip("Leaper_Attack", sk, 0.9, attack), Clip("Leaper_Jump", sk, 0.7, leap), Clip("Leaper_HitReact", sk, 0.5, hit), Clip("Leaper_Death", sk, 1.7, death)]
