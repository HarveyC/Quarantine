"""The Brute: whatever the Source built it from was already large. It walks on its knuckles because
the left arm has swallowed the slab of concrete it was pinned under and will not straighten again.
The head has sunk between the shoulders behind a collar of bone; there is still a dock-hand's
harness round the chest, cut deep into what grew over it."""
import math

import numpy as np

import paint as M
from anim import Clip, keys
from build import Part
from infected import SPINE, Body, Mover, cloth_detail, clumps, garment, near, sac_balls, shelf, skin_detail, spikes
from sdf import Ball, Box, Cone, F, Plate, Ring, Rod, Union, cells, curve, euler, fbm, frame, noise, norm, ridge, smooth, tube

B = Body({
    "pelvis": (0, 0.94, -0.22), "spine_01": (0, 1.08, -0.21), "spine_02": (0, 1.27, -0.15), "spine_03": (0, 1.47, -0.02), "neck_01": (0, 1.60, 0.17), "Head": (0, 1.60, 0.33),
    "clavicle": (0.09, 1.58, 0.08), "upperarm": (0.42, 1.55, 0.04), "lowerarm": (0.64, 1.10, -0.06), "hand": (0.60, 0.62, 0.20),
    "thigh": (0.17, 0.92, -0.18), "calf": (0.25, 0.53, 0.03), "foot": (0.27, 0.13, -0.17), "ball": (0.29, 0.04, 0.02),
}, right={"upperarm": (0.40, 1.53, 0.05), "lowerarm": (0.57, 1.10, -0.05), "hand": (0.53, 0.68, 0.20)}, arm=2.7, arm_r=2.2, leg=1.85, hand=2.2, hand_r=1.9, claw=0.55, toes=1.35)
J = B.J
skeleton = B.skeleton
EL, WR = J["lowerarm_l"], J["hand_l"]
D2 = norm(WR - EL)
SLAB_R = frame(D2, (0.25, 0, 1)) @ euler(0, 14, 0)
SLAB_C = WR + D2 * 0.10 + np.array([0.01, 0, 0.02])


def trunk():
    """A barrel with the shoulders of an ox, folded over a small belly."""
    k = [Ball((0, 1.34, -0.10), (0.33, 0.31, 0.25), euler(32)), (Ball((0, 1.50, -0.02), (0.38, 0.22, 0.24), euler(40)), 0.10)]
    k += [(Cone(J["pelvis"] + [0, 0, 0.02], (0, 1.24, -0.10), 0.175, 0.215, (1.12, 0.92)), 0.10), (Ball(J["pelvis"] + [0, -0.02, 0.0], (0.235, 0.145, 0.165), euler(14)), 0.08)]
    for x in (1, -1):
        s = "l" if x > 0 else "r"
        sh = J["upperarm_" + s]
        k += [(Ball(sh + [-x * 0.02, 0.045, 0.0], (0.170, 0.150, 0.165)), 0.07)]
        k += [(Ball((x * 0.17, 1.43, 0.155), (0.165, 0.110, 0.075), euler(24, x * 24, x * -12)), 0.035)]                  # slabs of chest
        k += [(Cone(sh + [0, 0.10, -0.03], (x * 0.07, 1.66, 0.06), 0.105, 0.095), 0.07)]                                     # yoke
        k += [(Cone(sh + [-x * 0.03, -0.09, -0.08], (x * 0.13, 1.12, -0.24), 0.115, 0.055), 0.06)]                            # lats
        k += [(Ball((x * 0.17, 1.52, -0.215), (0.125, 0.125, 0.065), euler(-32, 0, x * 18)), 0.035)]                          # blades
        k += [(Cone((x * 0.055, 0.98, -0.32), (x * 0.075, 1.42, -0.31), 0.050, 0.060), 0.04)]
        k += [(Ball(J["pelvis"] + [x * 0.10, -0.06, -0.09], (0.120, 0.125, 0.100)), 0.06)]
        for i in range(3):
            k += [(Ball((x * 0.055, 1.09 + i * 0.085, 0.055 - 0.030 * (2 - i) + 0.02 * i), (0.052, 0.040, 0.035), euler(15)), 0.022)]
            k += [(Cone((x * 0.26, 1.33 - i * 0.075, 0.075 - i * 0.02), (x * 0.18, 1.25 - i * 0.07, 0.105 - i * 0.025), 0.030, 0.018), 0.02)]
    spine = [(0, 0.95, -0.375), (0, 1.14, -0.405), (0, 1.34, -0.40), (0, 1.52, -0.295), (0, 1.66, -0.12), (0, 1.70, 0.06)]
    B.spine_line = [np.array(p) for p in spine]
    B.back = np.array([0, 0.4, -0.92])
    B.up = np.array([0, 0.92, 0.4])
    for i, p in enumerate(curve(spine, 13)):
        k += [(Ball(p, (0.024, 0.027, 0.036), euler(20 + i * 6)), 0.028)]
    return Union(k, 0.07).disp(lambda P: (fbm(P, 7, 3) - 0.5) * 0.022 + ridge(P, 8, 2, off=6) ** 6 * 0.008, 0.02)


TRUNK = trunk()
HR = euler(20)
B.at = lambda *p: J["Head"] + HR @ (np.array(p, float) * 1.18)


def head():
    """Small, bald, pushed forward; the jaw outgrew the rest."""
    at = B.at
    k = [Ball(at(0, 0.045, -0.01), (0.090, 0.092, 0.110), HR), (Ball(at(0, 0.0, 0.06), (0.066, 0.055, 0.058), HR), 0.04), (Cone(J["neck_01"] - [0, 0.0, 0.08], at(0, 0, -0.02), 0.150, 0.105), 0.07)]
    for x in (1, -1):
        k += [(tube([at(x * 0.070, 0.070, 0.050), at(x * 0.035, 0.068, 0.096), at(0, 0.052, 0.100)], [0.018, 0.021, 0.016], n=6), 0.018)]
        k += [(Cone(at(x * 0.075, 0.012, 0.03), at(x * 0.038, 0.004, 0.092), 0.022, 0.016), 0.02)]
    h = Union(k, 0.04)
    for x in (1, -1):
        h = h.cut(Ball(at(x * 0.034, 0.036, 0.100), (0.024, 0.015, 0.030), HR @ euler(0, 0, x * -16)), 0.008).cut(Ball(at(x * 0.009, 0.010, 0.112), (0.007, 0.012, 0.016), HR), 0.004)
    return h.cut(Ball(at(0, -0.038, 0.075), (0.052, 0.022, 0.060), HR), 0.01)


def jaw():
    at = B.at
    k = [tube([at(0.082, -0.005, -0.01), at(0.084, -0.055, 0.035), at(0.055, -0.080, 0.105), at(0, -0.086, 0.128), at(-0.055, -0.080, 0.105), at(-0.084, -0.055, 0.035), at(-0.082, -0.005, -0.01)], [0.022, 0.030, 0.031, 0.032, 0.031, 0.030, 0.022], n=20, k=0.012), (Ball(at(0, -0.080, 0.045), (0.075, 0.030, 0.075), HR), 0.04)]
    return Union(k, 0.015).disp(lambda P: ridge(P, 26, 2, off=2) ** 6 * 0.005, 0.005)


def tusks():
    at = B.at
    k = []
    for x, L in ((1, 0.115), (-1, 0.075)):
        k.append(tube([at(x * 0.056, -0.070, 0.105), at(x * 0.076, -0.020, 0.140), at(x * 0.070, -0.075 + L, 0.140)], [0.019, 0.015, 0.0015], n=8, k=0.004))
        for i in range(3):
            p = at(x * (0.012 + 0.016 * i), -0.066, 0.124 - 0.006 * i)
            k.append(Cone(p, p + HR @ np.array((0, 0.040 + 0.008 * (i % 2), 0.004)), 0.0095, 0.003))
            p = at(x * (0.010 + 0.016 * i), -0.014, 0.106 - 0.008 * i)
            k.append(Cone(p, p + HR @ np.array((0, -0.028, 0.004)), 0.008, 0.002))
    return Union(k)


def plates():
    """The collar and the shoulder caps: bone that has overgrown itself in layers."""
    k = []
    for i in range(9):
        a = math.radians(-112 + i * 28)
        c = np.array([math.sin(a) * 0.205, 1.660 - 0.035 * abs(math.sin(a)) + 0.02 * math.cos(a), 0.06 - math.cos(a) * 0.150])
        o = norm([math.sin(a), 0.85, -math.cos(a) * 0.9])
        L = 0.150 + 0.045 * math.cos(a) + 0.02 * ((i * 5) % 3)
        side = norm(np.cross(o, (math.sin(a), 0, -math.cos(a))))
        R = np.stack([side, o, np.cross(side, o)], 1)
        k.append((Plate([(-0.052, -0.06), (0.052, -0.06), (0.046, L * 0.55), (0.012, L), (-0.020, L * 0.92), (-0.050, L * 0.5)], 0.026, c, R, e=0.009, rc=0.006, bend_y=0.35), 0.010))
    for x, s in ((1, "l"), (-1, "r")):
        sh = J["upperarm_" + s]
        for i, (h, r, q) in enumerate(((0.155, 0.150, 12), (0.085, 0.172, 34), (0.010, 0.170, 60))):
            R = euler(-6 + 5 * i, 0, -x * q)
            k.append((Ball(sh + [x * (0.025 + 0.055 * i), h - 0.03, -0.015], (r, 0.040, r * 1.05), R), 0.004))
    return Union(k, 0.006).disp(lambda P: (fbm(P, 18, 3) - 0.5) * 0.018 - smooth(0.90, 0.98, ridge(P, 11, 2, off=9)) * 0.006, 0.012)


def slab():
    """Concrete, and the hand somewhere inside it."""
    b = Box(SLAB_C, (0.40, 0.42, 0.26), 0.010, SLAB_R)

    def worn(P):
        d1, d2, idn = cells(P, 9)
        return -(smooth(0.32, 0.75, fbm(P, 9, 3, off=3)) * 0.055 + (idn - 0.5) * 0.030 + (fbm(P, 60, 2) - 0.5) * 0.006)
    b = b.disp(worn, 0.02)
    for p, n in (((0.21, 0.20, 0.10), (1, 0.8, 0.5)), ((-0.20, -0.21, 0.08), (-1, -1, 0.4)), ((0.18, -0.22, -0.12), (0.9, -1, -0.6)), ((-0.2, 0.2, -0.1), (-1, 0.9, -0.3))):
        b = b.cut(Ball(SLAB_C + SLAB_R @ (np.array(p) * 1.02), 0.085), 0.01)
    return b


def rebar():
    k = []
    for (x, z), (bx, bz), L in (((0.10, 0.06), (0.03, 0.05), 0.15), ((-0.08, 0.07), (-0.05, 0.02), 0.10), ((0.02, -0.07), (0.06, -0.05), 0.13), ((-0.13, -0.04), (-0.02, -0.06), 0.17)):
        a = SLAB_C + SLAB_R @ np.array([x, 0.12, z])
        e = SLAB_C + SLAB_R @ np.array([x, 0.19, z])
        k.append(tube([a, e, e + SLAB_R @ np.array([bx, L * 0.5, bz]) * [1, 1, 1], e + SLAB_R @ np.array([bx * 2.6, L * 0.8, bz * 2.6])], 0.0115, n=10))
    for (x, y), (bx, by) in (((0.17, 0.05), (0.13, 0.04)), ((0.17, -0.10), (0.11, -0.05))):
        a = SLAB_C + SLAB_R @ np.array([x, y, 0.02])
        k.append(tube([a, a + SLAB_R @ np.array([bx * 0.7, by * 0.3, 0.0]), a + SLAB_R @ np.array([bx, by, 0.05])], 0.0115, n=8))
    return Union(k).disp(lambda P: np.cos((P @ F(D2)) * 420) * 0.0012, 0.002)


def grip():
    """Flesh run over the concrete like roots."""
    k = [(Cone(EL + D2 * 0.22, WR + D2 * 0.02, 0.105, 0.120), 0.03)]
    for i in range(9):
        a = i * 2 * math.pi / 9 + 0.3
        o = SLAB_R @ np.array([math.cos(a), 0, math.sin(a) * 0.72])
        L = 0.20 + 0.10 * ((i * 4) % 3) / 2
        k.append((tube([WR - D2 * 0.10 + o * 0.075, WR - D2 * 0.055 + o * 0.150, SLAB_C - D2 * (0.12 - 0.02) + o * 0.205, SLAB_C - D2 * (0.12 - L) + o * 0.212 + np.cross(D2, o) * 0.05 * math.sin(i * 2.1)], [0.050, 0.040, 0.028, 0.008], n=10), 0.03))
    return Union(k, 0.03)


def concrete(c):
    P = c.P
    n = fbm(P, 24, 4)
    c.col = (M.rgb("8c8a82") * (0.62 + 0.6 * n)[:, None]).astype(F)
    q = (P - F(SLAB_C)) @ SLAB_R.astype(F)
    face = smooth(0.105, 0.125, q[:, 2])
    tape = (np.sin((q[:, 0] + q[:, 1]) * 2 * math.pi / 0.115) > 0) * (np.abs(q[:, 1] - 0.04) < 0.060) * face * smooth(0.36, 0.5, fbm(P, 20, 3, off=9))
    c.col = M.mix(c.col, M.rgb("a98a2c") * (0.7 + 0.5 * n)[:, None], tape * 0.8)
    agg = cells(P, 55)
    c.col = M.mix(c.col, M.rgb("5e5a52") * (0.6 + 0.9 * agg[2])[:, None], smooth(0.35, 0.2, agg[0]) * smooth(0.45, 0.6, fbm(P, 12, 3, off=21)))
    c.col = M.mix(c.col, M.rgb("4a1f1a"), smooth(0.58, 0.72, fbm(P, 13, 3, off=40)) * smooth(-0.02, -0.2, q[:, 1] * -1) * 0.8)
    c.rough[:] = 0.93
    M.finish(c, 0.3)


def strap_shell():
    """Webbing laid on the body itself, so it follows every bulge."""
    def keep(P):
        w = 0.034
        band = np.abs(P[:, 1] - 1.245 - 0.10 * P[:, 2]) - w
        q = np.abs(P[:, 0])
        up = np.maximum(np.abs(q - 0.185 - (P[:, 1] - 1.4) * 0.12) - w, 1.02 - P[:, 1])
        back = np.where(P[:, 2] < -0.05, np.abs(q - 0.185 + np.maximum(0, 1.5 - P[:, 1]) * 0.42) - w, up)
        return np.maximum(np.minimum(band, np.where(P[:, 1] < 1.64, back, up)), np.maximum(np.abs(P[:, 0]) - 0.34, -1))
    return garment(TRUNK.grow(0.010), keep, 0.012)


def buckles():
    k = []
    for x in (1, -1):
        R = euler(8, x * 20)
        for c in ((x * 0.178, 1.262, 0.158),):
            k += [Box(c, (0.105, 0.085, 0.020), 0.004, R, ch=0.02).cut(Box(c, (0.066, 0.046, 0.05), 0.004, R)), Box(c, (0.012, 0.075, 0.018), 0.003, R)]
    k += [Ring((0, 1.262, 0.178), (0, 0.1, 1), 0.040, 0.010)]
    return Union(k)


def tissue():
    sp = B.spine_line
    k = [(tube([sp[0], sp[1], sp[2] + [0.02, 0, 0], sp[3] + [-0.02, 0, 0], sp[4]], [0.018, 0.038, 0.058, 0.060, 0.030], n=16), 0.03)]
    k.append(clumps([(sp[2] + [0.07, 0.02, 0.02], 0.060), (sp[2] + [-0.08, 0.05, 0.03], 0.066), (sp[3] + [0.08, 0.0, 0.0], 0.062), (sp[3] + [-0.10, 0.02, 0.02], 0.055), (sp[1] + [0.05, 0, 0.01], 0.045)], 0.008))
    for i, (p, r) in enumerate(((sp[3] + [0.05, 0.04, 0], 0.115), (sp[3] + [-0.09, 0.0, -0.01], 0.105), (sp[2] + [0.09, 0.02, 0], 0.100), (sp[2] + [-0.05, -0.03, 0], 0.110), (sp[1] + [0.03, 0.02, 0], 0.080), (sp[4] + [-0.03, 0.0, -0.05], 0.085))):
        x = (-1) ** i
        k.append((shelf(p, norm((0.15 * x, 1, -0.25)), norm((0.45 * x, 0.25, -1)), r, 0.013), 0.012))
    return Union(k, 0.02)


def sacs():
    sp = B.spine_line
    r = np.random.default_rng(3)
    out = []
    for i in range(16):
        t = r.uniform(0.8, 3.6)
        p = np.array(curve(sp, 50)[int(t * 10)])
        x = r.uniform(-0.17, 0.17)
        out.append((p + [x, r.uniform(-0.02, 0.05), 0.02 + abs(x) * 0.28 - 0.028], r.uniform(0.022, 0.044), (x * 3, 0.3, -1)))
    el = J["lowerarm_l"]
    out += [(el + [0.06, 0.03, -0.055], 0.030, (1, 0.4, -1)), (el + [0.085, -0.04, -0.03], 0.022, (1, 0, -0.6))]
    return sac_balls(out)


def parts():
    sp = B.spine_line
    hide = M.flesh("7c776a", bruise="4c4450", limb=lambda P: np.maximum(smooth(1.05, 0.62, P[:, 1]) * (np.abs(P[:, 0]) > 0.36), smooth(0.45, 0.08, P[:, 1])) * 0.9, bloom=near([p for p in curve(sp, 10)][1:9] + [EL + [0.05, 0, -0.04]], 0.24, 0.08))
    det = lambda P: skin_detail(P) * 1.5 + (0.5 - cells(P, 45)[0]) * 0.0022
    st, st_in = strap_shell()
    body = [p for p in B.parts(TRUNK, hide, M.cloth("39404a", var=0.6, fade="78766a", dust=0.7), hem=(0.34, 0.24), detail=det, tris=1.15, loose=1.02, waist=1.03, toe_len=(0.075, 0.066, 0.06, 0.055, 0.05)) if p.name != "claws_l"]
    arm = ["upperarm_l", "lowerarm_l", "hand_l"]
    return body + [
        Part("head", head(), M.flesh("7c776a", bruise="4c4450"), ["spine_03", "neck_01", "Head"], 0.0045, 2100, detail=det, uv=1.4, soft=0.03),
        Part("jaw", jaw(), M.flesh("6a5a4c", wet=0.3), "Head", 0.004, 900, detail=det, uv=1.4),
        Part("tusks", tusks(), M.bone("c2b48f"), "Head", 0.003, 520, uv=1.2),
        Part("eyes", Union([Ball(B.at(x * 0.034, 0.036, 0.082), 0.0100) for x in (1, -1)]), M.glowing("8ff5dc", 1, 0.8), "Head", 0.003, 120, hide=False),
        Part("plates", plates(), M.bone("a3967a", "3c3226", dust=0.3), ["spine_03", "clavicle_l", "clavicle_r", "upperarm_l", "upperarm_r"], 0.006, 3600, soft=0.03),
        Part("slab", slab(), concrete, "hand_l", 0.006, 1500, detail=lambda P: (fbm(P, 120, 3) - 0.5) * 0.004),
        Part("rebar", rebar(), M.metal("5a3a28", rough=0.75, heat=0.8, m=0.6), "hand_l", 0.004, 700, uv=0.8),
        Part("grip", grip(), M.flesh("5c4a42", limb=lambda P: np.full(len(P), 0.55, F), bloom=near([EL + D2 * 0.3], 0.2, 0.05), wet=0.4), arm, 0.006, 2200, detail=det, soft=0.03),
        Part("straps", st, M.leather("43321f", dust=0.7, top=0.6), ["pelvis"] + SPINE + ["clavicle_l", "clavicle_r"], 0.005, 2600, soft=0.045, hide=False, drop=st_in),
        Part("buckles", buckles(), M.metal("55534e", heat=0.6), "spine_02", 0.004, 700),
        Part("tissue", tissue(), M.growth(), ["pelvis"] + SPINE + ["neck_01"], 0.006, 4200, soft=0.045),
        Part("sacs", sacs(), M.sac(), ["pelvis"] + SPINE + ["lowerarm_l"], 0.006, 1300, uv=0.7, soft=0.02),
        Part("shards", spikes([(sp[3] + [0.12, 0.05, 0.02], (0.6, 0.8, -0.8), 0.20, 0.024), (sp[3] + [-0.03, 0.05, -0.02], (-0.1, 0.8, -1), 0.24, 0.026), (sp[2] + [-0.12, 0.05, 0.03], (-0.7, 0.5, -1), 0.17, 0.021), (sp[2] + [0.03, 0.0, -0.02], (0.2, 0.3, -1), 0.15, 0.019), (EL + [0.06, 0.02, -0.05], (0.7, 0.4, -1), 0.17, 0.020)]), M.crystal(0.7), SPINE + ["lowerarm_l"], 0.004, 420, soft=0.004),
    ]


# --- movement ------------------------------------------------------------------------------------

G = Mover(B, stance={"l": (0.03, 0, 0.08), "r": (-0.03, 0, -0.06)}, elbow=(1.0, 0.1, -0.7), knee=(0.45, 0, 1), foot_yaw=16)


def fist(p, s, pos, tip=0.0, curl=62):
    """The right hand makes a fist to walk on; the left is a block."""
    x = 1 if s == "l" else -1
    G.hands(p, s, pos, wrist=(tip, 0, 0), curl=curl if s == "r" else 0, elbow=(1.0, 0.15, -0.6))


def idle(t, p):
    L = 3.6
    w = 2 * math.pi * t / L
    a = math.sin(w)
    b = math.sin(2 * w)
    p.move("pelvis", (0.035 * a, -0.05 + 0.010 * b, 0.01))
    p.turn("pelvis", z=-2 * a, y=3 * a)
    p.spread(SPINE, x=3.5 * b, y=-6 * a, z=2.5 * a)
    p.turn("clavicle_l", z=3 * b)
    p.turn("clavicle_r", z=-3 * b)
    huff = keys({0: 0, 2.0: 0, 2.12: 1, 2.4: 0.2, 2.5: 0.7, 2.9: 0}, L)(t)
    p.turn("Head", y=13 * math.sin(w - 0.6), x=-6 - 9 * huff, z=5 * a)
    for s in "lr":
        G.feet(p, s)
    d = p.at("spine_03") - J["spine_03"]
    fist(p, "l", J["hand_l"] + d * [0.7, 0, 0.5] + [0.02, -0.255, 0.10], tip=-14)        # resting on the slab
    paw = keys({0: 0, 0.9: 0, 1.05: 1, 1.2: 0.1, 1.35: 0, 3.0: 0}, L)(t)
    fist(p, "r", J["hand_r"] + d * [0.7, 1, 0.5] + [-0.03, -0.30 + 0.09 * paw, 0.12 - 0.07 * paw], tip=6)


T_RUN = 0.74


def run(t, p):
    """A knuckle gallop: the arms land, the hips swing through between them."""
    u = t / T_RUN
    c = lambda k: keys(k, 1.0)(u)
    w = 2 * math.pi * u
    p.move("pelvis", (0.02 * math.sin(w), c({0.0: -0.06, 0.18: -0.14, 0.45: 0.03, 0.70: 0.02, 0.88: -0.05}), 0.02))
    pit = c({0.0: 14, 0.22: 24, 0.5: 10, 0.75: 0})
    p.turn("pelvis", x=pit, y=5 * math.sin(w))
    p.spread(SPINE, x=c({0.0: 0, 0.25: 10, 0.5: 14, 0.78: -10}), y=-9 * math.sin(w))
    p.turn("neck_01", x=-pit * 0.5)
    p.turn("Head", x=-pit * 0.5 - 4)
    h, ch = p.at("pelvis"), p.at("spine_03")
    for s, off in (("r", 0.0), ("l", 0.10)):
        x = 1 if s == "l" else -1
        q = (u - off) % 1.0
        k = lambda d: keys(d, 1.0)(q)
        fl = 0.395 if s == "l" else 0.215
        fist(p, s, np.array([x * 0.50, fl + k({0.0: 0.0, 0.28: 0.02, 0.45: 0.30, 0.70: 0.42, 0.90: 0.14}), ch[2] + k({0.0: 0.52, 0.28: -0.30, 0.45: -0.36, 0.72: 0.20, 0.92: 0.60})]), tip=k({0.0: -26, 0.28: 34, 0.5: 40, 0.8: -30}))
    for s, off in (("l", 0.40), ("r", 0.52)):
        x = 1 if s == "l" else -1
        q = (u - off) % 1.0
        k = lambda d: keys(d, 1.0)(q)
        G.feet(p, s, np.array([x * 0.25, 0.13 + k({0.0: 0, 0.26: 0.05, 0.42: 0.26, 0.68: 0.27, 0.9: 0.10}), h[2] + 0.05 + k({0.0: 0.38, 0.28: -0.42, 0.42: -0.50, 0.68: 0.0, 0.90: 0.45})]),
               pitch=k({0.0: -8, 0.12: 0, 0.28: 34, 0.42: 58, 0.7: 26, 0.9: -14}), toe=k({0.0: 4, 0.14: 0, 0.28: -30, 0.42: -6, 0.7: 6}))


def brace(t, p):
    """Down on the slab, pawing: it is going to come straight through."""
    w = 2 * math.pi * t / 1.1
    p.move("pelvis", (0, -0.12 + 0.012 * math.sin(2 * w), -0.10))
    p.turn("pelvis", x=12)
    p.spread(SPINE, x=8 + 2 * math.sin(2 * w), y=-10)
    p.turn("Head", x=-24 + 3 * math.sin(2 * w), y=8)
    G.feet(p, "l", G.foot["l"] + [0.02, 0, 0.06])
    q = keys({0: 0, 0.25: 1, 0.45: 0.6, 0.6: 0, 1.1: 0}, 1.1)(t)
    G.feet(p, "r", G.foot["r"] + [-0.02, 0.07 * q, -0.22 + 0.16 * keys({0: 0, 0.25: 1, 0.6: 0, 1.1: 0}, 1.1)(t)], pitch=24 * q + 12, toe=-12)
    fist(p, "l", np.array([0.56, 0.40, p.at("spine_03")[2] + 0.42]), tip=-14)
    fist(p, "r", np.array([-0.55, 0.215, p.at("spine_03")[2] + 0.30]), tip=0)


def attack(t, p):
    """Swings the slab up over its head on the straightening of the back, and lets it fall. 0.42 s."""
    up = keys({0: 0, 0.26: 1, 0.33: 1, 0.43: 0, 1.15: 0})(t)
    hit = keys({0: 0, 0.32: 0, 0.42: 1, 0.70: 1, 1.15: 0})(t)
    jolt = keys({0: 0, 0.41: 0, 0.45: 1, 0.55: -0.4, 0.66: 0})(t)
    p.move("pelvis", (-0.03 * up, 0.06 * up - 0.15 * hit + 0.02 * jolt, -0.10 * up + 0.20 * hit))
    p.turn("pelvis", x=-16 * up + 16 * hit, y=16 * up - 14 * hit)
    p.spread(SPINE, x=-38 * up + 30 * hit + 3 * jolt, y=22 * up - 20 * hit, z=8 * up)
    p.turn("Head", x=26 * up - 30 * hit + 8 * jolt, y=-20 * up + 14 * hit)
    G.feet(p, "l", G.foot["l"] + np.array([0.02, 0.09 * keys({0: 0, 0.24: 0, 0.33: 1, 0.41: 0})(t), 0.24 * hit]), pitch=-12 * up * keys({0: 0, 0.3: 1})(t))
    G.feet(p, "r", G.foot["r"] + np.array([-0.03, 0.03 * hit, -0.05]), pitch=22 * hit, toe=-22 * hit)
    ch = p.at("spine_03")
    base = p.at("spine_03") - J["spine_03"]
    rl = J["hand_l"] + base * [0.7, 0, 0.5] + [0.02, -0.255, 0.10]
    q = keys({0: rl, 0.12: ch + [0.66, -0.30, -0.10], 0.25: ch + [0.50, 0.52, -0.16], 0.33: ch + [0.36, 0.70, 0.18], 0.42: ch + [0.12, -0.42, 0.80], 0.47: ch + [0.12, -0.44, 0.78], 0.75: ch + [0.14, -0.46, 0.74], 1.15: rl})(t)
    q[1] = max(q[1], 0.40)
    fist(p, "l", q, tip=keys({0: -14, 0.2: -70, 0.33: -150, 0.42: -40, 0.8: -34, 1.15: -14})(t))
    rr = J["hand_r"] + base * [0.7, 1, 0.5] + [-0.03, -0.30, 0.12]
    fist(p, "r", rr * (1 - max(up, hit)) + (ch + [-0.56, -0.40, -0.02 - 0.34 * hit + 0.25 * up]) * max(up, hit), tip=30 * hit)


def hit(t, p):
    """Barely: a shoulder gives, the head swings round to see who did that."""
    k = keys({0: 0, 0.07: 1, 0.2: 0.6, 0.5: 0})(t)
    late = keys({0: 0, 0.08: 0, 0.2: 1, 0.34: 0.6, 0.5: 0})(t)
    p.move("pelvis", (0.02 * k, -0.05 - 0.04 * k, -0.06 * k))
    p.spread(SPINE, x=-12 * k + 6 * late, y=-16 * k + 5 * late, z=6 * k)
    p.turn("Head", x=-6 + 12 * late, y=22 * late, z=-10 * late)
    for s in "lr":
        G.feet(p, s)
    d = p.at("spine_03") - J["spine_03"]
    fist(p, "l", J["hand_l"] + d * [0.7, 0, 0.5] + [0.02, -0.255, 0.10], tip=-14)
    fist(p, "r", J["hand_r"] + d * [0.7, 1, 0.5] + [-0.03 - 0.12 * late, -0.30 + 0.24 * late, 0.12 + 0.10 * late], tip=6 - 30 * late)


def death(t, p):
    """Down on one fist, then the arm folds and the floor takes the rest."""
    snap = keys({0: 0, 0.09: 1, 0.35: 0.2, 0.5: 0})(t)
    kneel = keys({0: 0, 0.12: 0.05, 0.50: 1, 1.8: 1})(t)
    fall = keys({0: 0, 0.55: 0.05, 0.92: 1.03, 1.02: 0.97, 1.14: 1, 1.8: 1})(t)
    p.move("pelvis", (0.02, (-0.50 + 0.05) * kneel - 0.05, 0.05 * kneel - 0.10 * snap))
    p.turn("pelvis", x=-8 * snap + 14 * kneel * (1 - fall) + 44 * fall, z=-8 * fall, y=-10 * fall)
    p.spread(SPINE, x=-18 * snap + 14 * kneel * (1 - fall) + 4 * fall, y=-14 * snap + 14 * kneel * (1 - fall), z=-6 * fall)
    p.turn("Head", x=14 * snap + 14 * kneel * (1 - fall) - 26 * fall, y=-34 * fall, z=14 * fall)
    if fall > 0:
        G.settle(p, {"pelvis": 0.20, "spine_02": 0.235, "spine_03": 0.255, "Head": 0.125}, min(1, fall))
    h, ch = p.at("pelvis"), p.at("spine_03")
    for s in "lr":
        x = 1 if s == "l" else -1
        e = G.foot[s] * (1 - kneel) + np.array([x * 0.30, 0.13, h[2] - 0.44 + 0.04 * x]) * kneel * (1 - fall) + np.array([x * 0.36, 0.13, h[2] - 0.60 + 0.12 * (s == "r")]) * kneel * fall
        G.feet(p, s, e, pitch=68 * kneel, toe=-14 * kneel * (1 - fall), knee=(0.6, -0.2 * kneel, 1))
    k = max(kneel * 0.999, 0)
    prop_l = np.array([0.62, 0.40 - 0.16 * fall, ch[2] + 0.36 * (1 - fall) + 0.02 * fall])
    prop_r = np.array([-0.55 - 0.05 * fall, 0.215 - 0.08 * fall, ch[2] + 0.34 * (1 - fall) + 0.44 * fall])
    d = ch - J["spine_03"]
    a_l = J["hand_l"] + d * [0.7, 0, 0.5] + [0.02, -0.255 + 0.12 * snap, 0.10]
    a_r = J["hand_r"] + d * [0.7, 1, 0.5] + [-0.03, -0.30, 0.12] + np.array([-0.2, 0.4, 0.2]) * snap
    fist(p, "l", a_l * (1 - k) + prop_l * k, tip=-14 - 60 * fall)
    fist(p, "r", a_r * (1 - k) + prop_r * k, tip=6 - 60 * fall, curl=62 - 50 * fall)


def clips(sk):
    return [Clip("Brute_Idle", sk, 3.6, idle, loop=True), Clip("Brute_Run", sk, T_RUN, run, loop=True), Clip("Brute_Brace", sk, 1.1, brace, loop=True),
            Clip("Brute_Attack", sk, 1.15, attack), Clip("Brute_HitReact", sk, 0.5, hit), Clip("Brute_Death", sk, 1.8, death)]
