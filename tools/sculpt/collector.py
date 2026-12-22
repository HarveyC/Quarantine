"""The Collector: delivers the catch to the nearest edge of the map. A loader's frame bolted over the
company suit, one arm swapped for a clamp, a winch between the shoulders and a cage folded flat
above it for the ride home."""
import math

import numpy as np

import company as V
import paint as M
import people as H
import soldier as S
import squad as Q
from anim import Clip, keys
from build import Part
from people import ANK, ELB, FIST_L, HEAD, HIP, KNE, SHO, WRI
from sdf import Ball, Box, Cone, F, Half, Plate, Ring, Rod, Union, euler, fbm, mix, noise, norm, smooth, tube

R = H.R
ER, WR, SR = ELB * R, WRI * R, SHO * R
JX = WR[0] - 0.090                       # where the jaws hinge
JAWS = {"jaw_u": np.array([JX, WR[1] + 0.066, 0.0]), "jaw_d": np.array([JX, WR[1] - 0.066, 0.0])}
WINCH = np.array([0, 1.280, -0.265])
HOOK = FIST_L


def skeleton():
    ex = [(b, "hand_r", a, a + [-0.24, 0, 0]) for b, a in JAWS.items()]
    ex += [("winch", "spine_03", WINCH, WINCH + [0, 0.1, 0]), ("hook", "hand_l", HOOK, HOOK + [0, -0.2, 0]), ("cable", "spine_03", (0.15, 1.16, -0.27), (0.30, 0.90, -0.12)), ("cage", "spine_03", (0, 1.44, -0.33), (0, 2.0, -0.38))]
    return H.skeleton(extra=ex)


def yellowless(P):
    """Copper chevrons on the clamp."""
    u = (P[:, 0] + np.abs(P[:, 2]) * 0.9) / 0.052 % 1.0
    return smooth(0.45, 0.50, u) * smooth(1.0, 0.95, u) * smooth(0.012, 0.008, np.abs(P[:, 0] - ER[0] + 0.115) - 0.050)


def forearm():
    """The housing: from the elbow out past where the hand would be."""
    y = WR[1]
    k = [Rod((ER[0] + 0.040, y, 0), (JX + 0.055, y, 0), 0.086, 0.012), Box((ER[0] - 0.060, y + 0.070, 0), (0.150, 0.060, 0.100), 0.012, ch=0.014), Rod((JX + 0.070, y, 0), (JX + 0.006, y, 0), 0.072, 0.006), Box((JX, y, 0), (0.060, 0.170, 0.100), 0.012, ch=0.014)]
    for s in (1, -1):
        k += [Rod((ER[0] - 0.010, y - 0.030, s * 0.088), (JX + 0.080, y - 0.030, s * 0.088), 0.020, 0.004), Rod((JX, y + 0.066, s * 0.058), (JX, y + 0.066, s * 0.046), 0.026, 0.003), Rod((JX, y - 0.066, s * 0.058), (JX, y - 0.066, s * 0.046), 0.026, 0.003)]
    k += [Ring((JX + 0.066 + 0.014 * i, y, 0), (1, 0, 0), 0.074, 0.004) for i in range(3)]
    k = Union(k, 0.003)
    return k.disp(lambda P: (-0.004 * V.line(P[:, 0] - ER[0] + 0.030, 0.0022)).astype(F), 0.004)


def rams():
    """Bright pistons, where they show."""
    y = WR[1]
    k = [Rod((ER[0] + 0.02, y - 0.030, s * 0.088), (JX + 0.02, y - 0.030, s * 0.088), 0.0110, 0.002) for s in (1, -1)]
    k += [Rod((SR[0] - 0.045, SHO[1] - 0.080, s * 0.055), (ER[0] + 0.030, y - 0.075, s * 0.055), 0.012, 0.002) for s in (1, -1)]
    return Union(k)


def jaw(up):
    """Two tines a side, bent in at the tips, toothed."""
    s = 1 if up else -1
    a = JAWS["jaw_u" if up else "jaw_d"]
    k = []
    for z in ((0.036, -0.036) if up else (0.0,)):
        w = 0.030 if up else 0.046
        pts = [a + [0.0, 0, z], a + [-0.075, s * 0.036, z], a + [-0.165, s * 0.030, z], a + [-0.235, -s * 0.020, z], a + [-0.262, -s * 0.062, z]]
        k.append(tube(pts, [0.030, 0.029, 0.025, 0.018, 0.009], n=18, flat=(1.0, w / 0.052), z=(0, 0, 1)))
        for i in range(4):
            q = a + [-0.095 - 0.036 * i, s * (0.010 - 0.012 * i * i / 4), z]
            k.append(Cone(q, q + [0, -s * 0.022, 0], 0.010, 0.004))
    k += [Rod(a + [0, 0, -0.054], a + [0, 0, 0.054], 0.022, 0.003)]
    if up:
        k += [Rod(a + [-0.110, s * 0.036, -0.036], a + [-0.110, s * 0.036, 0.036], 0.011, 0.002)]
    return Union(k, 0.004)


def upper_cap(s):
    """The frame's shoulders: a big one over the clamp, a small one opposite."""
    c = SHO * [s, 1, 1] + [s * 0.030, 0.012, 0]
    r = 0.142 if s < 0 else 0.108
    b = Ball(c, (r * 0.92, r, r * 1.04)).shell(-0.011, 0).cut(Half(c + [0, -0.030, 0], norm((-s * 0.25, 1, 0))), 0.004).cut(Half(c + [-s * 0.070, 0, 0], (s, 0, 0)), 0.004)
    k = [b.disp(lambda P: (-0.004 * V.line(np.abs(P[:, 2]) - 0.050, 0.0022)).astype(F), 0.004)]
    if s < 0:
        k += [Rod(c + [0.0, 0.02, 0.120], c + [0.0, 0.02, 0.160], 0.036, 0.004), Rod(c + [0.0, 0.02, -0.120], c + [0.0, 0.02, -0.160], 0.036, 0.004)]
    return Union(k)


def spars():
    """The loader's frame: a yoke behind the neck, struts down the flanks to the hips."""
    k = [Box((0, 1.440, -0.165), (0.420, 0.070, 0.050), 0.010, ch=0.012), Box((0, 1.240, -0.170), (0.150, 0.420, 0.040), 0.008, ch=0.010), Box((0, 1.020, -0.160), (0.300, 0.075, 0.050), 0.010, ch=0.012)]
    for s in (1, -1):
        k += [tube([(s * 0.195, 1.440, -0.165), (s * 0.222, 1.300, -0.110), (s * 0.206, 1.140, -0.050), (s * 0.205, 1.010, -0.020)], 0.0155, n=16), tube([(s * 0.130, 1.020, -0.160), (s * 0.200, 1.010, -0.110), (s * 0.208, 1.000, -0.020)], 0.018, n=10), Rod((s * 0.180, 0.985, -0.010), (s * 0.232, 0.985, -0.010), 0.045, 0.006)]
    return Union(k, 0.006)


def leg_frame():
    """Strut, knee motor, strut, stirrup."""
    k = [Box((HIP + KNE) / 2 + [0.128, 0.0, 0.0], (0.026, 0.330, 0.050), 0.007, ch=0.008), Rod(KNE + [0.092, 0, 0], KNE + [0.140, 0, 0], 0.050, 0.006), Rod(KNE + [0.138, 0, 0], KNE + [0.148, 0, 0], 0.026, 0.002, sides=6)]
    k += [Rod((HIP + KNE) / 2 + [0.126, 0.10, 0.045], KNE + [0.118, 0.045, 0.030], 0.012, 0.002)]
    return Union(k, 0.003)


def shin_frame():
    c = (KNE + ANK) / 2
    k = [Box(c + [0.110, 0.0, -0.002], (0.022, 0.300, 0.044), 0.006, ch=0.007), Ring(KNE + [0, -0.130, -0.004], (0, 1, 0), 0.092, 0.010, 2.0, (1.05, 1.0)), Rod(ANK + [0.080, 0.02, 0], ANK + [0.120, 0.02, 0], 0.032, 0.004)]
    return Union(k, 0.003)


def winch():
    k = []
    for s in (1, -1):
        k += [Rod(WINCH + [s * 0.115, 0, 0], WINCH + [s * 0.128, 0, 0], 0.118, 0.003), Ring(WINCH + [s * 0.121, 0, 0], (1, 0, 0), 0.118, 0.007)]
        for i in range(6):
            t = i * math.pi / 3
            q = WINCH + [s * 0.128, 0.078 * math.sin(t), 0.078 * math.cos(t)]
            k.append(Rod(q, q + [s * 0.010, 0, 0], 0.011, 0.001, sides=6))
    return Union(k)


def coil():
    return Rod(WINCH - [0.115, 0, 0], WINCH + [0.115, 0, 0], 0.090, 0.004).disp(lambda P: (np.abs(np.sin(P[:, 0] * 210 + (noise(P, 8) - 0.5) * 2)) * 0.008 + (noise(P, 12) - 0.5) * 0.010).astype(F), 0.012)


def motor():
    k = [Box(WINCH + [0, 0, 0.085], (0.290, 0.150, 0.030), 0.008), Rod(WINCH + [-0.190, 0, 0], WINCH + [-0.128, 0, 0], 0.062, 0.008), Rod(WINCH + [0.128, 0, 0], WINCH + [0.158, 0, 0], 0.040, 0.005)]
    for s in (1, -1):
        k.append(Box(WINCH + [s * 0.142, 0, 0.050], (0.018, 0.070, 0.110), 0.004))
    k += [Ring(WINCH + [-0.150 - 0.012 * i, 0, 0], (1, 0, 0), 0.062, 0.0035) for i in range(3)]
    return Union(k)


def cable():
    return tube([WINCH + [0.05, -0.08, -0.05], (0.15, 1.15, -0.29), (0.29, 0.95, -0.17), (0.31, 0.90, -0.09)], 0.0075, n=20)


def hook():
    """Shackle, cable tail, and a hook with a gate; carried in the left fist."""
    h = HOOK
    k = [tube([h + [0, 0.02, -0.16], h + [0, 0.01, -0.06], h + [0, 0, 0.0], h + [0, 0, 0.07]], 0.0085, n=10), Rod(h + [0, 0, 0.065], h + [0, 0, 0.115], 0.019, 0.003)]
    k += [tube([h + [0, 0, 0.11], h + [0, 0.012, 0.155], h + [0, 0.000, 0.215], h + [0, -0.055, 0.240], h + [0, -0.098, 0.205], h + [0, -0.092, 0.160]], [0.013, 0.015, 0.018, 0.018, 0.014, 0.005], n=20)]
    k += [Rod(h + [0, 0.004, 0.150], h + [0, -0.080, 0.170], 0.005, 0.001)]
    return Union(k)


def cage():
    """Folded flat: two frames of bar and the straps that go round whoever is in it."""
    k = []
    for z, w, y0, y1 in ((-0.345, 0.285, 1.30, 1.985), (-0.385, 0.255, 1.33, 1.925)):
        ln = [(-w, y0), (w, y0), (w, y1 - 0.09), (w - 0.09, y1), (-w + 0.09, y1), (-w, y1 - 0.09), (-w, y0)]
        lean = lambda y: z - 0.045 * (y - 1.30)
        for (xa, ya), (xb, yb) in zip(ln[:-1], ln[1:]):
            k.append(Rod((xa, ya, lean(ya)), (xb, yb, lean(yb)), 0.0125, 0.003))
        n = 7 if z > -0.36 else 6
        for i in range(1, n):
            x = -w + 2 * w * i / n
            top = y1 - max(0, abs(x) - (w - 0.09))
            k.append(Rod((x, y0, lean(y0)), (x, top, lean(top)), 0.0070, 0.001))
        k.append(Rod((-w, (y0 + y1) / 2, lean(1.62)), (w, (y0 + y1) / 2, lean(1.62)), 0.0090, 0.001))
    for s in (1, -1):
        k += [Box((s * 0.285, 1.44, -0.368), (0.030, 0.060, 0.080), 0.006), Box((s * 0.14, 1.36, -0.330), (0.040, 0.050, 0.100), 0.006)]
    return Union(k, 0.002)


def parts():
    k = V.kit(0.7)
    Q.split(k, "glove")
    Q.split(k, "guard")
    Q.drop(k, "glove_r", "guard_r", "pad", "glove_armour")
    k["helmet"].mat = V.shell(lambda P: V.line(np.abs(P[:, 0]) - 0.030, 0.008) * (P[:, 1] > V.EGG[1] + 0.03))
    steel = M.metal("b9b7b0", rough=0.18, edge="efede4", dust=0.05)
    frame = V.shell(None, "5a5852", wear=0.9, dust=0.25)
    dark = V.shell(wear=0.7, dust=0.2)
    clamp = V.shell(yellowless, "c0baac", wear=0.9, dust=0.2)
    return list(k.values()) + [
        Part("forearm", forearm(), clamp, ["lowerarm_r", "hand_r"], 0.0042, 2300, soft=0.01, uv=1.2, hide=False),
        Part("rams", rams(), steel, ["upperarm_r", "lowerarm_r"], 0.0034, 420, soft=0.004, hide=False),
        Part("jaw_u", jaw(True), M.metal("55534e", rough=0.4, edge="b5b1a6", dust=0.1), "jaw_u", 0.0036, 1500, hide=False, uv=1.2),
        Part("jaw_d", jaw(False), M.metal("55534e", rough=0.4, edge="b5b1a6", dust=0.1), "jaw_d", 0.0036, 1000, hide=False, uv=1.2),
        Part("cap_l", upper_cap(1), V.shell(lambda P: V.line(P[:, 2], 0.012)), "upperarm_l", 0.0040, 800, hide=False),
        Part("cap_r", upper_cap(-1), clamp_cap, "upperarm_r", 0.0044, 1300, hide=False, uv=1.1),
        Part("spars", spars(), frame, ["pelvis", "spine_01", "spine_02", "spine_03"], 0.0044, 1900, soft=0.03, hide=False),
        Part("leg_frame", leg_frame(), frame, "thigh_l", 0.0038, 900, mirror=True, hide=False),
        Part("shin_frame", shin_frame(), frame, "calf_l", 0.0038, 800, mirror=True, hide=False),
        Part("winch", winch(), dark, "winch", 0.0038, 1500, hide=False),
        Part("coil", coil(), M.metal("77756e", rough=0.4, edge="bcb8ac", dust=0.1), "winch", 0.0040, 1000, hide=False),
        Part("motor", motor(), dark, "spine_03", 0.0038, 1200, hide=False),
        Part("cable", cable(), M.metal("5c5a55", rough=0.45, dust=0.1), ["spine_03", "cable"], 0.0030, 420, soft=0.06, hide=False),
        Part("hook", hook(), M.metal("6d6a62", rough=0.35, edge="c4c0b4", dust=0.05), "hook", 0.0030, 1100, hide=False, ao=False),
        Part("cage", cage(), V.shell(None, "a9a497", wear=1.0, dust=0.3), "cage", 0.0042, 4200, hide=False),
        Part("lamp", Box(WINCH + [-0.160, 0.066, 0.0], (0.040, 0.010, 0.022), 0.003), M.glowing("d08a3a", 2, 0.6), "spine_03", 0.0028, 70, hide=False),
    ]


def clamp_cap(c):
    V.shell(None, "c0baac", wear=0.9, dust=0.25)(c)
    P = c.P
    m = V.mark((SR[0] - 0.035, SHO[1] + 0.060), 0.030)(P) * (P[:, 2] > 0.02)
    c.col = mix(c.col, M.rgb(V.COPPER), np.clip(m + V.line(np.abs(P[:, 2]) - 0.050, 0.004), 0, 1))
    M.finish(c, 0.1)


# --- movement ------------------------------------------------------------------------------------------

SPR = {"cable": (60, 4, 1.0), "cage": (260, 9, 1.0)}


def clampk(p, k):
    """0 shut, 1 as wide as it goes."""
    p.turn("jaw_u", z=-34 * k + 4)
    p.turn("jaw_d", z=34 * k - 4)


def arm(p, at, to, palm=(0, -1, 0), pole=(-1, -0.2, -0.6)):
    H.free(p, "r", at, to, palm, 0, pole=pole)


def body(p, drop=0.075):
    p.move("pelvis", (0, -drop, 0))
    p.turn("pelvis", y=16, x=3)
    p.spread(H.SP, x=17, y=-6, z=-3)
    p.turn("Head", x=-14, y=-8)


REST = (np.array([-0.330, -0.250, 0.180]), np.array([0.12, -0.55, 0.82]))
HANG = ((0.0, -0.55, 0.83), (-0.25, -0.80, -0.55))


def idle(t, p):
    """Works the clamp. Weighs the hook. The cage ticks against its frame."""
    L = 4.8
    w = 2 * math.pi * t / L
    b = math.sin(2 * w)
    body(p, 0.075 + 0.008 * b)
    p.move("pelvis", (0.024 * math.sin(w), 0, 0))
    p.spread(H.SP, z=3 * math.sin(w), x=1.5 * b)
    g = keys({0: 0.15, 1.0: 0.15, 1.3: 1, 1.75: 1, 1.86: 0, 2.05: 0.5, 2.15: 0, 2.8: 0.15}, L)(t)
    lift = keys({0: 0, 0.8: 0, 1.3: 1, 2.2: 1, 2.9: 0}, L)(t)
    p.turn("Head", y=-20 * lift, x=8 * lift)
    H.feet(p, (0.190, -0.040), (-0.190, 0.070), 26, -16)
    arm(p, REST[0] + np.array([0.09, 0.13, 0.05]) * lift + [0, 0.006 * b, 0], REST[1] + np.array([0.3, 0.75, 0.0]) * lift)
    clampk(p, g)
    H.hold(p, (0.300, -0.350 + 0.004 * b, 0.110), HANG[0], HANG[1], pole=(-1, -0.2, -0.6), s="l")


T_RUN = 0.60


def run(t, p):
    """The frame does the running; it comes down like freight."""
    w, b = H.gait(t, p, T_RUN, lean=15, crouch=0.100, twist=12, high=0.85, bob=0.040, wide=0.135, head=-20, roll=7)
    sw = math.sin(w)
    arm(p, (-0.340, -0.240 + 0.03 * b, 0.170 + 0.10 * sw), (0.10, -0.30 + 0.2 * sw, 0.93))
    clampk(p, 0.35)
    H.hold(p, (0.310, -0.300 + 0.03 * b, 0.080 - 0.16 * sw), (0.0, -0.40 - 0.3 * sw, 0.88), (-0.25, -0.85, -0.35), pole=(-1, -0.2, -0.8), s="l")


def brace(t, p):
    b = math.sin(2 * math.pi * t / 0.8)
    body(p, 0.130)
    H.feet(p, (0.200, -0.120), (-0.200, 0.180), 30, -8)
    arm(p, (-0.300, -0.060, 0.260), (0.12, 0.10, 1.0))
    clampk(p, 1.0 + 0.05 * b)
    H.hold(p, (0.300, -0.250, 0.060), (0.0, -0.2, 0.97), (-0.25, -0.95, -0.2), pole=(-1, -0.2, -0.8), s="l")


def attack(t, p):
    """Clamp back, wide open; then the whole frame behind it. Shut at 0.36 s, and a wrench sideways."""
    wd = keys({0: 0, 0.20: 1, 0.26: 1, 0.36: 0, 1.1: 0})(t)
    hit_ = keys({0: 0, 0.26: 0, 0.36: 1, 0.80: 0.95, 1.1: 0})(t)
    tw = keys({0: 0, 0.42: 0, 0.56: 1, 0.80: 0.8, 1.1: 0})(t)
    body(p, 0.075 + 0.045 * hit_)
    p.move("pelvis", (0, 0, -0.08 * wd + 0.20 * hit_ - 0.06 * tw))
    p.turn("pelvis", y=-26 * wd + 22 * hit_)
    p.spread(H.SP, y=-24 * wd + 26 * hit_ - 22 * tw, x=-10 * wd + 8 * hit_ - 8 * tw, z=8 * tw)
    p.turn("Head", y=38 * wd - 34 * hit_ + 14 * tw)
    st = keys({0: 0, 0.18: 0, 0.36: 1, 0.80: 1, 1.1: 0})(t)
    H.feet(p, (0.190, -0.040), (-0.190, 0.070 + 0.28 * st, 0.12 * math.sin(math.pi * st)), 26, -10, pl=24 * hit_)
    q = REST[0] * (1 - wd - hit_) + np.array([-0.390, -0.060, -0.080]) * wd + np.array([-0.150, 0.020, 0.430]) * hit_
    arm(p, q, REST[1] * (1 - wd - hit_) + np.array([-0.05, 0.12, 0.98]) * wd + np.array([0.10 + 0.25 * tw, 0.12, 0.98]) * hit_, np.array([0.7 * tw, -1, 0.0]))
    clampk(p, keys({0: 0.15, 0.16: 1.15, 0.32: 1.15, 0.38: 0.22, 0.80: 0.25, 0.95: 0.6, 1.1: 0.15})(t))
    H.hold(p, np.array([0.300, -0.350, 0.110]) + np.array([0.02, 0.08, 0.10]) * wd + np.array([0.06, 0.05, -0.20]) * hit_, HANG[0], HANG[1], pole=(-1, -0.2, -0.6), s="l")


def cast(t, p):
    """Two long pulls on the cable, leaning back against the load, the drum taking up what comes."""
    u = keys({0: 0, 0.18: 1, 0.46: 0.15, 0.64: 1, 0.95: 0})(t)
    lean = keys({0: 0, 0.20: 1, 0.75: 1, 0.95: 0})(t)
    body(p, 0.075 + 0.06 * lean)
    p.move("pelvis", (0, 0, -0.12 * lean))
    p.spread(H.SP, x=-24 * lean - 8 * u, y=14 * u)
    p.turn("Head", x=10 * lean)
    H.feet(p, (0.190, -0.040 + 0.16 * lean), (-0.190, 0.070 - 0.14 * lean), 20, -24, pl=-12 * lean)
    H.hold(p, np.array([0.300, -0.350, 0.110]) * (1 - lean) + (np.array([0.150, -0.050, 0.420]) * (1 - u) + np.array([0.270, -0.140, 0.140]) * u) * lean, norm(np.array(HANG[0]) * (1 - lean) + np.array([-0.05, -0.10, 1.0]) * lean), norm(np.array(HANG[1]) * (1 - lean) + np.array([-0.95, -0.3, 0.0]) * lean), pole=(-1, -0.6, -0.4), s="l")
    arm(p, REST[0] + (np.array([0.16, 0.13, 0.12]) + np.array([-0.05, -0.02, -0.14]) * u) * lean, REST[1] + np.array([0.35, 0.45, 0.1]) * lean)
    clampk(p, 0.15)
    p.turn("winch", x=-420 * keys({0: 0, 0.10: 0, 0.30: 0.4, 0.5: 0.5, 0.75: 1, 0.95: 1})(t))


def hit(t, p):
    k = keys({0: 0, 0.07: 1, 0.20: 0.7, 0.42: 0.15, 0.55: 0})(t)
    late = keys({0: 0, 0.05: 0, 0.15: 1, 0.30: 0.3, 0.55: 0})(t)
    body(p)
    H.jolt(p, k * 0.7, late * 0.7)
    H.feet(p, (0.190, -0.040 - 0.10 * late, 0.04 * math.sin(math.pi * late)), (-0.190, 0.070), 26, -16)
    arm(p, REST[0] + np.array([-0.05, 0.14, -0.06]) * k, REST[1] + np.array([0, 0.4, 0]) * k)
    clampk(p, 0.15 + 0.6 * k)
    H.hold(p, np.array([0.300, -0.350, 0.110]) + np.array([0.05, 0.14, 0.02]) * k, HANG[0], HANG[1], pole=(-1, -0.2, -0.6), s="l")


def death(t, p):
    H.fall_front(t, p, 1, (0.40, 0.20), (-0.44, 0.44))
    clampk(p, keys({0: 0.15, 0.2: 0.9, 0.76: 0.7, 0.9: 0.3, 1.8: 0.25})(t))


def clips(sk):
    return [Clip("Collector_Idle", sk, 4.8, idle, loop=True, springs=SPR), Clip("Collector_Run", sk, T_RUN, run, loop=True, springs=SPR), Clip("Collector_Brace", sk, 0.8, brace, loop=True, springs=SPR), Clip("Collector_Attack", sk, 1.1, attack, springs=SPR), Clip("Collector_Cast", sk, 0.95, cast, springs=SPR),
            Clip("Collector_HitReact", sk, 0.55, hit, springs=SPR), Clip("Collector_Death", sk, 1.8, death, springs=SPR)]
