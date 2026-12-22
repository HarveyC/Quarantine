"""The Netter: Halden-Voss pays by the head, and the head must be alive. A catcher's pole as long as
the catcher, a hoop on the end of it and a deep wire bag, and spare nets folded in a rack behind."""
import math

import numpy as np

import company as V
import paint as M
import people as H
import soldier as S
from anim import Clip, keys
from build import Part
from people import ELB, FIST, HEAD, HIP, KNE, SHO, WRI
from sdf import Ball, Box, Cone, F, Half, Plate, Ring, Rod, Union, euler, fbm, frame, mix, noise, norm, smooth, tube

LEN = 0.95                      # grip to hoop
HOOP = FIST + [0, 0, LEN + 0.27]
HR = 0.255


def bag_at(u, a):
    """The net at rest: u 0 at the rim, 1 at the bottom; it hangs down from a level hoop."""
    r = HR * (1 - 0.55 * u ** 1.6) * (1 + 0.06 * math.sin(3 * a + 5 * u))
    y = -0.46 * u
    if u > 0.93:
        r *= 0.55
    return HOOP + [r * math.cos(a), y, r * math.sin(a)]


def skeleton():
    return H.skeleton(extra=[("pole", "hand_r", FIST, FIST + [0, 0, 0.3]), ("bag0", "pole", HOOP + [0, -0.02, 0], HOOP + [0, -0.22, 0]), ("bag1", "bag0", HOOP + [0, -0.22, 0], HOOP + [0, -0.46, 0])])


def pole():
    a = FIST
    k = [Rod(a - [0, 0, 0.52], a + [0, 0, LEN], 0.0145, 0.003), Rod(a - [0, 0, 0.56], a - [0, 0, 0.50], 0.021, 0.004), Rod(a + [0, 0, LEN - 0.10], a + [0, 0, LEN + 0.004], 0.022, 0.004)]
    k += [Box(a + [0, 0.0, LEN - 0.20], (0.044, 0.052, 0.120), 0.007, ch=0.008), Box(a + [0, 0.030, LEN - 0.20], (0.018, 0.014, 0.070), 0.003)]
    k += [Ring(a + [0, 0, z], (0, 0, 1), 0.0150, 0.0032) for z in (-0.42, 0.12, 0.62)]
    for s in (1, -1):       # the yoke
        k += [(tube([a + [0, 0, LEN - 0.01], a + [s * 0.045, 0, LEN + 0.020], HOOP + [s * 0.115, 0, -HR * 0.88]], 0.0115, n=8), 0.006)]
    return Union(k)


def grips():
    a = FIST
    r = lambda P: (np.sin(P[:, 2] * 520) * 0.0010).astype(F)
    return Union([Rod(a - [0, 0, 0.085], a + [0, 0, 0.085], 0.0185, 0.003), Rod(a + [0, 0, 0.17], a + [0, 0, 0.36], 0.0185, 0.003)]).disp(r, 0.002)


def hoop():
    """Sprung steel, with the contacts that make it let go of nothing."""
    k = [Ring(HOOP, (0, 1, 0), HR, 0.0095)]
    for i in range(8):
        a = i * math.pi / 4 + 0.39
        q = HOOP + [HR * math.cos(a), 0, HR * math.sin(a)]
        k.append(Box(q, (0.026, 0.028, 0.034), 0.004, euler(0, -math.degrees(a))))
    return Union(k)


def net():
    n = 14
    k = []
    for i in range(n):          # two sets of cords crossing
        for d in (1, -1):
            pts = [bag_at(u, 2 * math.pi * (i + d * u * 2.2) / n) for u in np.linspace(0, 1, 7)]
            k.append(tube(pts, 0.0042, n=12))
    k += [Ball(bag_at(1.0, 0) * [0, 1, 0] + HOOP * [1, 0, 1], (0.062, 0.020, 0.062))]
    return Union(k)


def weights():
    return Union([Ball(bag_at(0.985, i * math.pi / 3), 0.021) for i in range(6)])


C = np.array([0, 1.300, -0.205])


def rack():
    """Two spares folded flat in a frame between the shoulders, and the pole's battery under them."""
    k = [Box(C + [0, 0, 0.040], (0.230, 0.330, 0.020), 0.006, ch=0.008), Box(C + [0, -0.150, 0.0], (0.200, 0.080, 0.085), 0.010, ch=0.010)]
    for s in (1, -1):
        k += [Box(C + [s * 0.122, 0.030, 0.0], (0.012, 0.270, 0.100), 0.004, ch=0.010)]
    k += [Box(C + [0, 0.155, -0.010], (0.250, 0.014, 0.080), 0.004)]
    k += [tube([C + [0.07, -0.18, -0.01], (0.13, 1.06, -0.19), (0.17, 1.03, -0.10)], 0.0065, n=12)]
    return Union(k)


def folded():
    k = []
    for i in range(4):
        k.append(Box(C + [0, 0.115 - 0.058 * i, -0.020], (0.222, 0.050, 0.092), 0.020))
    return Union(k).disp(lambda P: (np.abs(np.sin((P[:, 0] + P[:, 1]) * 210)) * np.abs(np.sin((P[:, 0] - P[:, 1] + P[:, 2]) * 210)) * 0.007 + (noise(P, 16) - 0.5) * 0.012).astype(F), 0.012)


def cord(c):
    M.cloth("8d8a80", var=0.3, dust=0.2, rough=0.6)(c)
    c.col = mix(c.col, M.rgb(V.COPPER), smooth(0.62, 0.68, noise(c.P, 40)) * 0.6)


def parts():
    k = V.kit()
    return list(k.values()) + [
        Part("pole", pole(), V.shell(lambda P: V.line(P[:, 2] - FIST[2] - LEN + 0.115, 0.007), dust=0.1), "pole", 0.0034, 1500, hide=False, ao=False),
        Part("grips", grips(), M.rubber("1b1b1c", rough=0.7, dust=0.1), "pole", 0.0032, 400, hide=False, ao=False),
        Part("hoop", hoop(), M.metal("77746c", rough=0.3, edge="d0ccc0", dust=0.05), "pole", 0.0034, 1500, hide=False, ao=False),
        Part("net", net(), cord, ["pole", "bag0", "bag1"], 0.0027, 6500, hide=False, soft=0.06, ao=False, uv=0.7),
        Part("weights", weights(), M.metal("55534e", rough=0.4, dust=0.1), "bag1", 0.0034, 480, hide=False, ao=False),
        Part("tell", Box(FIST + [0, 0.0385, LEN - 0.20], (0.008, 0.003, 0.046), 0.001), M.glowing("d08a3a", 2, 0.5), "pole", 0.0024, 60, hide=False, ao=False),
        Part("rack", rack(), V.shell(), "spine_03", 0.0038, 1500, hide=False),
        Part("folded", folded(), cord, "spine_03", 0.0040, 1500, hide=False),
    ]


# --- movement ------------------------------------------------------------------------------------------

SPR = {"bag0": (110, 7, 0.8), "bag1": (90, 6, 1.0)}
UP = ((0.30, 0.90, 0.36), (0.90, -0.33, 0.08))


def hang(p, flat=0.0, over=0.0):
    """The bag falls straight down from wherever the hoop is; `flat` 1 has it lying on the ground beyond,
    `over` 1 standing up out of the hoop, round whoever is in it."""
    for b in ("bag0", "bag1"):
        d = p.G[p.i("pole")] @ np.array([0, 0, 1.0])
        f = norm(d * [1, 0, 1] + [0, 0, 1e-3])
        y = norm(np.array([0, 1.0, 0]) * (1 - flat) * (1 - 2 * over) + f * (4 * over * (1 - over) - flat))
        x = norm(np.cross(y, f if abs(np.dot(y, f)) < 0.98 else (0, 1.0, 0)))
        p.aim(b, np.stack([x, y, np.cross(x, y)], 1))


def two(p, r, point, knuckles, reach=0.29):
    """Right hand on the grip, the left further up the pole."""
    H.hold(p, r, point, knuckles, pole=(-1, -0.6, -0.4))
    H.second(p, "pole", reach, point)


def body(p, drop=0.060):
    p.move("pelvis", (0, -drop, 0))
    p.turn("pelvis", y=-16, x=2)
    p.spread(H.SP, x=9, y=6)
    p.turn("Head", x=-4, y=10)


def idle(t, p):
    """Turns the pole a little, letting the bag swing, sizing somebody up."""
    L = 4.4
    w = 2 * math.pi * t / L
    b = math.sin(2 * w)
    body(p, 0.060 + 0.006 * b)
    p.move("pelvis", (0.016 * math.sin(w), 0, 0))
    tilt = keys({0: 0, 1.6: 0, 2.0: 1, 3.0: 1, 3.6: 0}, L)(t)
    p.turn("Head", z=14 * tilt, y=-12 * tilt)
    H.feet(p, (0.150, 0.085), (-0.150, -0.120), 8, -34)
    two(p, (-0.170, -0.260 + 0.006 * b, 0.200), (0.42 + 0.06 * math.sin(w), 0.62, 0.66), (0.75, -0.66, 0.14))
    hang(p)


T_RUN = 0.5


def run(t, p):
    w, b = H.gait(t, p, T_RUN, lean=13, crouch=0.085, twist=10, reach=1.0, wide=0.085, head=-16)
    sw = math.sin(w)
    two(p, (-0.130, -0.245 + 0.020 * b, 0.150 + 0.03 * sw), (0.52, 0.50 + 0.05 * b, 0.68), (0.66, -0.74, 0.04))
    hang(p)


def brace(t, p):
    """Pole level, hoop out, feet wide: come on, then."""
    b = math.sin(2 * math.pi * t / 0.9)
    body(p, 0.130 + 0.006 * b)
    H.feet(p, (0.180, 0.200), (-0.180, -0.190), 6, -40)
    two(p, (-0.115, -0.170, 0.150), (0.22, 0.30 + 0.02 * b, 0.93), (0.55, -0.82, 0.14))
    hang(p)


def attack(t, p):
    """Up over the shoulder and down over the head: the hoop is round them at 0.38 s, then the twist that shuts it."""
    wd = keys({0: 0, 0.20: 0.9, 0.27: 1, 0.38: 0, 1.1: 0})(t)
    dn = keys({0: 0, 0.27: 0, 0.38: 1, 0.80: 1, 1.1: 0})(t)
    tw = keys({0: 0, 0.42: 0, 0.56: 1, 0.80: 0.9, 1.05: 0, 1.1: 0})(t)
    body(p, 0.060 + 0.05 * dn)
    p.move("pelvis", (0, 0, -0.07 * wd + 0.16 * dn - 0.07 * tw))
    p.turn("pelvis", y=-14 * wd + 18 * dn)
    p.spread(H.SP, x=-22 * wd + 20 * dn - 16 * tw, y=-18 * wd + 16 * dn + 8 * tw)
    p.turn("Head", x=10 * wd - 8 * dn, y=20 * wd - 18 * dn)
    st = keys({0: 0, 0.16: 0, 0.36: 1, 0.85: 1, 1.1: 0})(t)
    H.feet(p, (0.150, 0.085 + 0.26 * st, 0.14 * math.sin(math.pi * min(1, st)) * (t < 0.5)), (-0.150, -0.120), 8, -34, pr=26 * dn)
    q = keys({0: [-0.170, -0.260, 0.200], 0.20: [-0.215, 0.120, 0.060], 0.27: [-0.205, 0.165, 0.030], 0.38: [-0.080, -0.130, 0.215], 0.56: [-0.105, -0.180, 0.120], 0.80: [-0.105, -0.185, 0.120], 1.1: [-0.170, -0.260, 0.200]})(t)
    d = keys({0: [0.42, 0.62, 0.66], 0.20: [0.20, 0.96, -0.10], 0.27: [0.18, 0.95, -0.25], 0.33: [0.16, 0.80, 0.58], 0.38: [0.14, 0.02, 0.99], 0.56: [0.12, 0.16, 0.98], 0.80: [0.12, 0.18, 0.98], 1.1: [0.42, 0.62, 0.66]})(t)
    d = norm(d)
    roll = 30 + 90 * dn - 24 * tw
    up = norm(np.cross(np.cross(d, (0, -1, 0.35 * (1 - dn) + 1e-3)), d))
    s = np.cross(d, up)
    kn = up * math.cos(math.radians(roll - 30)) + s * math.sin(math.radians(roll - 30))
    two(p, q, d, kn, 0.27)
    hang(p, 0, keys({0: 0, 0.18: 0.1, 0.36: 0.85, 0.44: 1, 0.80: 1, 1.05: 0, 1.1: 0})(t))


def hit(t, p):
    k = keys({0: 0, 0.06: 1, 0.16: 0.7, 0.36: 0.15, 0.55: 0})(t)
    late = keys({0: 0, 0.04: 0, 0.13: 1, 0.28: 0.3, 0.55: 0})(t)
    body(p)
    H.jolt(p, k, late)
    H.feet(p, (0.150, 0.085), (-0.150, -0.120 - 0.13 * late, 0.04 * math.sin(math.pi * late)), 8, -34)
    two(p, (-0.190, -0.230 + 0.09 * k, 0.190 - 0.05 * k), (0.42 + 0.3 * k, 0.62, 0.66 - 0.4 * k), (0.75, -0.66, 0.14))
    hang(p)


def death(t, p):
    H.fall_back(t, p, ((0.42, 0.62, 0.66), (0.75, -0.66, 0.14)), 1)
    hang(p, H.A.smooth01((t - 0.40) / 0.36))


def clips(sk):
    return [Clip("Netter_Idle", sk, 4.4, idle, loop=True, springs=SPR), Clip("Netter_Run", sk, T_RUN, run, loop=True, springs=SPR), Clip("Netter_Brace", sk, 0.9, brace, loop=True, springs=SPR), Clip("Netter_Attack", sk, 1.1, attack, springs=SPR),
            Clip("Netter_HitReact", sk, 0.55, hit, springs=SPR), Clip("Netter_Death", sk, 1.8, death, springs=SPR)]
