"""The Shrieker: it sings, and anything nearby remembers how to hunt. The head has opened like a
flower round the throat, and the ribs have swung out from the breastbone so the note can leave from
there as well. A hospital gown still hangs off one shoulder. It carries its own hands folded until
it opens."""
import math

import numpy as np

import paint as M
from anim import Clip, keys
from build import Part
from infected import SPINE, Body, Mover, cloth_detail, clumps, garment, membrane, near, sac_balls, shelf, skin_detail
from sdf import Ball, Cone, F, Union, curve, euler, fbm, frame, noise, norm, ridge, smooth, tube

B = Body({
    "pelvis": (0, 1.00, -0.02), "spine_01": (0, 1.12, -0.045), "spine_02": (0, 1.27, -0.06), "spine_03": (0, 1.42, -0.045), "neck_01": (0, 1.57, 0.0), "Head": (0, 1.71, 0.06),
    "clavicle": (0.04, 1.535, 0.0), "upperarm": (0.180, 1.50, -0.02), "lowerarm": (0.265, 1.165, -0.07), "hand": (0.215, 0.90, 0.115),
    "thigh": (0.095, 0.98, -0.01), "calf": (0.115, 0.545, 0.045), "foot": (0.120, 0.10, -0.055), "ball": (0.125, 0.03, 0.075),
}, right={"calf": (0.105, 0.545, 0.06)}, arm=0.86, leg=0.88, hand=1.12, claw=0.9, fingers=4)
J = B.J
C, S3 = J["Head"], J["spine_03"]
HR = euler(8)
N_PET = 5
PET = [90 + i * 360 / N_PET for i in range(N_PET)]
SIZES = [1.12, 0.96, 0.86, 0.90, 1.0]
MOUTH = C + HR @ np.array([0, 0.03, 0.05])


def petal(i):
    """Root, middle and tip of a petal at rest: half furled round the throat."""
    a, k = math.radians(PET[i]), SIZES[i]
    o = np.array([math.cos(a), math.sin(a), 0.0])
    r = MOUTH + HR @ (o * 0.046 + [0, 0, -0.01])
    m = MOUTH + HR @ (o * 0.098 * k + [0, 0, 0.075 * k])
    t = MOUTH + HR @ (o * 0.090 * k + [0, 0, 0.215 * k])
    return r, m, t, HR @ o


def skeleton():
    sk = B.skeleton()
    for i in range(N_PET):
        r, m, t, o = petal(i)
        sk.add("petal%da" % i, "Head", r, frame(m - r, o), tail=m)
        sk.add("petal%db" % i, "petal%da" % i, m, frame(t - m, o), tail=t)
    for s, x in (("l", 1), ("r", -1)):
        sk.add("rib_" + s, "spine_03", (x * 0.115, 1.38, 0.01), tail=(x * 0.05, 1.36, 0.115))
        for i in range(3):
            sk.add("gown%d_%s" % (i, s), "pelvis" if i == 0 else "gown%d_%s" % (i - 1, s), (x * 0.09, 1.02 - 0.24 * i, 0.02 - 0.05 * i), tail=(x * 0.11, 0.78 - 0.24 * i, 0.0 - 0.05 * i))
    return sk


CAVITY = Ball((0, 1.375, 0.055), (0.080, 0.150, 0.085), euler(-6))
TRUNK0 = B.trunk(chest=(0.132, 0.190, 0.108), waist=0.070, hips=0.125, g=0.88, ribs=0.012)


def trunk():
    return TRUNK0.cut(CAVITY, 0.012)


def ribs(s):
    """The front of the ribcage, hinged open like a shutter: bare bones with skin between."""
    x = 1 if s == "l" else -1
    k = []
    for i in range(6):
        y = 1.505 - i * 0.050
        w = [0.085, 0.112, 0.126, 0.128, 0.118, 0.098][i]
        a = np.array([x * w, y + 0.012, 0.022])
        b = np.array([x * (w * 0.92), y - 0.008, 0.090])
        c = np.array([x * (0.050 + 0.012 * i * 0.6), y - 0.026, 0.150 - 0.004 * i])
        k.append(tube([a, b, c, c + [-x * 0.012, -0.006, 0.030 + 0.006 * (i % 2)]], [0.0105, 0.0095, 0.0085, 0.002], n=9))
    return Union(k)


def rib_skin(s):
    x = 1 if s == "l" else -1
    pts = [np.array([x * 0.112, 1.49, 0.03]), np.array([x * 0.126, 1.375, 0.045]), np.array([x * 0.108, 1.255, 0.045])]
    k = []
    for i in range(5):
        y = 1.48 - i * 0.050
        w = [0.100, 0.120, 0.127, 0.123, 0.108][i]
        k.append(Cone((x * w, y, 0.020), (x * w * 0.93, y - 0.018, 0.088 - 0.007 * i), 0.030, 0.018, (0.22, 1.15), z=(0, 1, 0)))
    return Union(k, 0.02)


def cords():
    """What does the singing: a sheaf of lit strings from the throat to the diaphragm."""
    k = []
    for i in range(9):
        a = i * 2.4
        o = np.array([math.cos(a) * 0.030, 0, math.sin(a) * 0.022])
        top, bot = np.array([0, 1.505, 0.035]) + o * 0.5, np.array([0, 1.245, 0.045]) + o
        k.append(tube([top, (top + bot) / 2 + o * 0.55 + [0, 0, 0.010], bot], [0.0075, 0.0055, 0.0085], n=8))
    k += [Ball((0, 1.245, 0.045), (0.048, 0.022, 0.040)), Ball((0, 1.505, 0.035), (0.030, 0.030, 0.026))]
    return Union(k, 0.004)


def head():
    """The back of a skull with nothing in front of it."""
    at = lambda *p: C + HR @ np.array(p, float)
    k = [Ball(at(0, 0.050, -0.015), (0.076, 0.090, 0.088), HR)]
    k += [(tube([J["neck_01"] - [0, 0.04, 0.02], J["neck_01"] + [0, 0.05, 0.0], at(0, 0.0, -0.01)], [0.050, 0.041, 0.048], n=6), 0.05)]
    for x in (1, -1):
        k += [(Cone(at(x * 0.055, 0.0, 0.0), J["neck_01"] + [x * 0.045, -0.05, 0.03], 0.016, 0.016), 0.02), (Cone(at(x * 0.072, 0.05, 0.0), at(x * 0.052, 0.035, 0.055), 0.016, 0.014), 0.02)]
    for i in range(N_PET):
        r, m, t, o = petal(i)
        k += [(Cone(r - o * 0.004, r + (m - r) * 0.35, 0.026, 0.018), 0.02)]
    return Union(k, 0.04).cut(Ball(MOUTH + [0, 0, 0.02], (0.046, 0.046, 0.070), HR), 0.014)


def petals(i, inner):
    """A strip of the face, skinned outside; inside, wet and ridged with teeth along the rim."""
    r, m, t, o = petal(i)
    k = SIZES[i]
    mid = curve([r, m, (m + t) / 2 + o * 0.022 * k, t], 10)
    side = norm(np.cross(o, HR @ np.array([0, 0, 1.0])))
    out = []
    W = [0.022, 0.034, 0.044, 0.051, 0.055, 0.055, 0.050, 0.042, 0.031, 0.018, 0.006]
    if not inner:
        for j in range(10):
            out.append(Cone(mid[j], mid[j + 1], W[j] * k, W[j + 1] * k, (1.0, 0.20), z=o))
        for j in range(1, 10, 2):      # veins standing out on the back
            out.append((Cone(mid[j] + o * 0.008, mid[j] + o * 0.004 + side * W[j] * k * 0.8 + (mid[j + 1] - mid[j]) * 0.8, 0.006, 0.0025), 0.008))
            out.append((Cone(mid[j] + o * 0.008, mid[j] + o * 0.004 - side * W[j] * k * 0.8 + (mid[j + 1] - mid[j]) * 0.8, 0.006, 0.0025), 0.008))
        out.append((tube([p + o * 0.008 for p in mid[:9]], 0.009, 0.003), 0.012))
        return Union(out, 0.012)
    for j in range(2, 10):
        for x in (1, -1):
            for q in (0.55, 0.97):
                p = mid[j] + side * x * W[j] * k * q - o * 0.006
                L = (0.021 if q > 0.9 else 0.014) * (0.8 + 0.4 * ((j * 7 + i) % 3) / 2)
                out.append(Cone(p - o * 0.003, p - o * L + side * x * L * 0.25 - (mid[min(10, j + 1)] - mid[j]) * 0.25, 0.0046, 0.0009))
    return Union(out)


def petal_paint(i):
    r, m, t, o = petal(i)
    mid = np.array(curve([r, m, (m + t) / 2 + o * 0.022 * SIZES[i], t], 10))
    fl = M.flesh("9b9486", wet=0.2)
    mu = membrane("37a892", "5e2628", glow=0.55)

    def f(c):
        fl(c)
        a = [x.copy() for x in (c.col, c.rough, c.glow)]
        c.glow[:] = 0
        mu(c)
        d = np.full(len(c.P), 9.0, F)
        n = np.zeros(len(c.P), F)
        for q in mid:
            e = np.linalg.norm(c.P - F(q), axis=1)
            n = np.where(e < d, (c.N @ F(o)), n)
            d = np.minimum(d, e)
        k = smooth(0.15, -0.2, n)
        c.col, c.rough, c.glow = M.mix(a[0], c.col, k), M.mix(a[1], c.rough, k), M.mix(a[2], c.glow, k)
    return f


def gullet():
    k = [Ball(MOUTH + HR @ np.array([0, 0, 0.0]), (0.044, 0.044, 0.035), HR)]
    for i in range(7):
        a = i * 0.9
        o = HR @ np.array([math.cos(a), math.sin(a), 0]) * 0.022
        k.append((tube([MOUTH + o, MOUTH + o * 1.4 + HR @ np.array([0, 0, 0.05]), MOUTH + o * 0.8 + HR @ np.array([0.01 * math.sin(i), 0.0, 0.10 + 0.02 * (i % 3)])], [0.008, 0.005, 0.0025], n=6), 0.006))
    return Union(k)


GOWN_B = ["pelvis"] + SPINE + ["clavicle_l"] + ["gown%d_%s" % (i, s) for i in range(3) for s in "lr"]


def gown():
    sh = J["upperarm_l"]
    loose = Union([TRUNK0, (Cone((0, 1.10, -0.03), (0, 0.42, -0.035), 0.150, 0.235, (1.0, 0.72)), 0.08), (Cone(sh + [-0.05, 0.02, 0], sh + (J["lowerarm_l"] - sh) * 0.42, 0.055, 0.070), 0.04)], 0.06)

    def folds(P):
        a = np.arctan2(P[:, 0], P[:, 2] + 0.03)
        low = smooth(1.15, 0.6, P[:, 1])
        return (np.cos(a * 11 + noise(P, 4, s=(1, 0.3, 1)) * 6) * 0.018 * low + ridge(P, 10, 2, s=(1.4, 0.5, 1.0), off=5) ** 3 * 0.010 + 0.007).astype(F)

    def keep(P):
        n = fbm(P, 13, 3, off=2) - 0.5
        diag = (-P[:, 0] * 0.85 + (P[:, 1] - 1.40) * 0.55 + 0.015) + n * 0.08
        diag = np.where(P[:, 1] < 1.16, -1.0, diag)
        front = np.where((P[:, 2] > 0.0) & (P[:, 1] > 1.17), 0.115 - np.abs(P[:, 0]) + (P[:, 1] - 1.2) * 0.1 + n * 0.05, -1.0)       # torn open where the ribs came out
        a = np.arctan2(P[:, 0], P[:, 2] + 0.03)
        low = 0.40 + 0.12 * np.sin(a * 2 + 1.0) - P[:, 1] + (fbm(P, 16, 3, s=(1, 0.08, 1), off=15) - 0.5) * 0.42
        slit = np.where(P[:, 1] < 0.92, 0.030 - np.abs(P[:, 0] + 0.07 + n * 0.10) * 1.0 + (0.70 - P[:, 1]) * 0.12, -1.0)
        slit = np.where(P[:, 2] > 0, slit, -1.0)
        hole = smooth(0.62, 0.7, fbm(P, 10, 3, off=33)) * 0.03 - 0.006
        cuff = (P - F(sh)) @ F(norm(J["lowerarm_l"] - sh)) - 0.12 + n * 0.10
        cuff = np.where(P[:, 0] > 0.17, np.where(P[:, 1] > 1.25, cuff, -1), -1.0)
        return np.maximum.reduce([diag, front, low, slit, hole, cuff])
    return garment(loose.disp(folds, 0.032), keep, 0.010)


def tissue():
    sp = B.spine_line
    k = [(tube([sp[5], sp[4], sp[3], sp[2]], [0.022, 0.028, 0.024, 0.010], n=10), 0.02), clumps([(C + [0.03, 0.10, -0.07], 0.034), (C + [-0.03, 0.12, -0.05], 0.030), (C + [0.0, 0.06, -0.095], 0.034), (C + [0.05, 0.05, -0.07], 0.026), (sp[4] + [0.03, 0, 0], 0.028)])]
    for c, u, o, r in ((C + [0.02, 0.11, -0.08], (0, 1, -0.5), (0.2, 0.4, -1), 0.060), (C + [-0.02, 0.06, -0.10], (0, 1, -0.2), (-0.3, 0, -1), 0.056), (sp[4] + [0.02, 0.0, 0], (0, 1, -0.2), (0.3, 0.1, -1), 0.055), (sp[3] + [-0.02, 0.02, 0], (0, 1, -0.2), (-0.4, 0, -1), 0.046)):
        k.append((shelf(c, u, o, r, 0.008), 0.01))
    return Union(k, 0.014)


def parts():
    sp = B.spine_line
    pale = "a39c8c"
    skin = M.flesh(pale, bruise="5a5068", limb=lambda P: np.maximum(smooth(1.06, 0.86, P[:, 1]) * (np.abs(P[:, 0]) > 0.165), smooth(0.45, 0.10, P[:, 1]) * 0.85), bloom=near([(0, 1.44, 0.08), (0, 1.32, 0.08)] + list(sp[3:5]), 0.13, 0.05))
    gw, gw_in = gown()
    ps = B.parts(trunk(), skin, toe_len=(0.075, 0.07, 0.06, 0.055, 0.045))
    out = ps + [
        Part("head", head(), M.flesh(pale, bruise="5a5068", bloom=near([MOUTH, C + [0, 0.09, -0.08]], 0.11, 0.05)), ["neck_01", "Head"], 0.004, 1900, detail=skin_detail, uv=1.5, soft=0.02),
        Part("gullet", gullet(), M.glowing("a8ffe9", 1, 0.9), "Head", 0.003, 420, uv=0.7, hide=False),
        Part("cords", cords(), M.glowing("8ff5dc", 1, 0.75), ["spine_02", "spine_03"], 0.003, 900, uv=0.7, hide=False),
        Part("gown", gw, M.cloth("7f8a86", var=0.5, fade="b5b6a6", dust=0.8, top=0.75), GOWN_B, 0.005, 5200, detail=cloth_detail, soft=0.05, hide=False, drop=gw_in),
        Part("tissue", tissue(), M.growth(), SPINE + ["neck_01", "Head"], 0.004, 2600, soft=0.03),
        Part("sacs", sac_balls([(C + [0.045, 0.10, -0.085], 0.020), (C + [-0.045, 0.095, -0.08], 0.017), (C + [0.0, 0.135, -0.07], 0.022), (sp[4] + [-0.03, 0.02, -0.02], 0.020), (sp[3] + [0.03, 0.03, -0.02], 0.022), (sp[3] + [-0.025, -0.05, -0.012], 0.016)]), M.sac(), SPINE + ["neck_01", "Head"], 0.004, 500, uv=0.7, soft=0.01),
    ]
    for s in "lr":
        out += [Part("ribs_" + s, ribs(s), M.bone("b0a386", "4a2420"), "rib_" + s, 0.0025, 1100, uv=1.2, hide=False),
                Part("rib_skin_" + s, rib_skin(s), membrane("2a8f7c", "6b3a34", glow=0.35), "rib_" + s, 0.004, 700, uv=1.2, hide=False)]
    for i in range(N_PET):
        bn = ["petal%da" % i, "petal%db" % i]
        out += [Part("petal%d" % i, petals(i, False), petal_paint(i), bn, 0.0035, 1000, detail=skin_detail, uv=1.5, soft=0.02, hide=False), Part("thorns%d" % i, petals(i, True), M.bone("c9bd9c"), bn, 0.002, 520, uv=0.9, soft=0.01, hide=False)]
    return out


# --- movement ------------------------------------------------------------------------------------

G = Mover(B, stance={"l": (0.0, 0, 0.04), "r": (0.0, 0, -0.03)}, elbow=(0.8, -0.2, -1), foot_yaw=4)
SPR = {"gown%d_%s" % (i, s): (60 - 10 * i, 5.0, 0.9) for i in range(3) for s in "lr"}


def bloom(p, k, flutter=0.0, t=0.0):
    """Opens the face (0 furled, 1 flat open)."""
    for i in range(N_PET):
        o = petal(i)[3]
        ax = norm(np.cross(HR @ np.array([0, 0, 1.0]), o))
        w = k + flutter * math.sin(t * 38 + i * 1.9)
        for b, d in (("a", 46), ("b", 52)):
            n = "petal%d%s" % (i, b)
            from scipy.spatial.transform import Rotation as Ro
            p.D[p.i(n)] = p.D[p.i(n)] @ Ro.from_rotvec(ax * math.radians(d * w)).as_matrix()
    p.fk()


def gape(p, k):
    p.turn("rib_l", y=46 * k, z=8 * k)
    p.turn("rib_r", y=-46 * k, z=-8 * k)


def folded(p, s, t, k=1.0):
    """Hands held in front of the opened chest, fingers never quite still."""
    x = 1 if s == "l" else -1
    ch, R = p.at("spine_03"), p.G[p.i("spine_03")]
    e = ch + R @ np.array([x * 0.050, -0.235 + 0.015 * x, 0.275])
    G.hands(p, s, G.rest_hand(p, s) * (1 - k) + e * k, wrist=(-52, x * -46, x * 20), curl=16 + 8 * math.sin(t * 5.2 + x), spread=4)


def idle(t, p):
    L = 4.0
    w = 2 * math.pi * t / L
    a = G.sway(p, w, 1.0)
    p.spread(SPINE, x=-3 + 3 * math.sin(2 * w))
    br = 0.5 - 0.5 * math.cos(2 * w)
    taste = keys({0: 0, 1.3: 0, 1.45: 1, 1.6: 0.2, 1.75: 0.8, 2.0: 0, 3.2: 0}, L)(t)      # tasting the air
    p.turn("neck_01", y=14 * math.sin(w + 0.6), z=7 * a)
    p.turn("Head", y=12 * math.sin(w + 0.3), z=9 * math.sin(w + 1.4), x=6 - 8 * taste)
    bloom(p, 0.05 + 0.10 * br + 0.45 * taste, 0.03, t)
    gape(p, 0.10 + 0.18 * br)
    for s in "lr":
        G.feet(p, s)
        folded(p, s, t)


T_RUN = 0.58


def run(t, p):
    u = G.run(t, p, T_RUN, crouch=0.09, lean=16, lift=0.20, reach=0.66, bob=0.035, twist=6)
    w = 2 * math.pi * u
    p.turn("neck_01", x=-6, z=4 * math.sin(w))
    p.turn("Head", x=-4 + 4 * math.sin(2 * w))
    bloom(p, 0.10 + 0.06 * math.sin(2 * w), 0.02, t)
    gape(p, 0.15)
    ch = p.at("spine_03")
    for s in "lr":           # arms trail behind it, forgotten
        x = 1 if s == "l" else -1
        G.hands(p, s, ch + [x * 0.27, -0.42 + 0.03 * math.sin(2 * w), -0.33 + 0.10 * x * math.sin(w)], wrist=(40, 0, 0), curl=14 + 8 * math.sin(w), elbow=(0.6, 0.4, -1))


def open_up(p, k, t):
    """The note: thrown back from the hips, everything it has pointed at the sky and open."""
    shake = math.sin(t * 46) * k
    p.move("pelvis", (0, -0.03 * k, 0.05 * k))
    p.turn("pelvis", x=-7 * k)
    p.spread(SPINE, x=-26 * k + 0.9 * shake, y=1.2 * shake)
    p.turn("neck_01", x=-10 * k)
    p.turn("Head", x=-14 * k + 1.5 * shake)
    bloom(p, 1.0 * k + 0.05, 0.05 * k, t)
    gape(p, 1.0 * k + 0.05 * shake)
    ch = p.at("spine_03")
    G.feet(p, "l", G.foot["l"] + np.array([0.05, 0, 0.06]) * k)
    G.feet(p, "r", G.foot["r"] + np.array([-0.05, 0, -0.10]) * k, pitch=10 * k)
    return ch


def cast(t, p):
    k = keys({0: 0, 0.12: -0.25, 0.30: 1.05, 0.42: 1, 0.95: 1, 1.35: 0})(t)
    ch = open_up(p, max(k, 0), t)
    if k < 0:
        p.spread(SPINE, x=-40 * k)
    for s in "lr":
        x = 1 if s == "l" else -1
        folded(p, s, t)
        if k > 0:
            far = ch + [x * 0.50, 0.02, -0.26]
            a = p.at("hand_" + s) * (1 - k) + far * k
            for b in ("upperarm_", "lowerarm_", "hand_"):
                p.D[p.i(b + s)] = np.eye(3)
            for i in range(5):
                p.D[p.i("claw%da_%s" % (i, s))] = p.D[p.i("claw%db_%s" % (i, s))] = np.eye(3)
            p.fk()
            G.hands(p, s, a, wrist=(-52 + 30 * k, x * (-46 + 80 * k), x * (20 + 30 * k)), curl=16 - 40 * k, spread=4 + 10 * k)


def brace(t, p):
    w = 2 * math.pi * t / 1.2
    p.spread(SPINE, x=-7 + 2 * math.sin(w))
    bloom(p, 0.45 + 0.08 * math.sin(w), 0.03, t)
    gape(p, 0.55 + 0.1 * math.sin(w))
    for s in "lr":
        G.feet(p, s)
        folded(p, s, t, 0.6)


def hit(t, p):
    k, late = G.flinch(t, p)
    bloom(p, 0.6 * late + 0.05, 0.08 * late, t)
    gape(p, 0.6 * late)
    for s in "lr":
        folded(p, s, t, 1 - 0.8 * late)


def death(t, p):
    """The petals fall open and stay open."""
    drop, fall, snap = G.collapse(t, p, {"pelvis": 0.095, "spine_02": 0.095, "spine_03": 0.105, "Head": 0.10}, twist=10, head=42, back=False)
    bloom(p, 0.9 * snap + 0.7 * fall, 0.1 * snap, t)
    gape(p, 0.8 * snap + 0.15)
    G.limp_arms(p, t, drop, fall, snap, out=(0.40, 0.26), fwd=(0.02, 0.50))


def clips(sk):
    return [Clip("Shrieker_Idle", sk, 4.0, idle, loop=True, springs=SPR), Clip("Shrieker_Run", sk, T_RUN, run, loop=True, springs=SPR), Clip("Shrieker_Brace", sk, 1.2, brace, loop=True, springs=SPR),
            Clip("Shrieker_Cast", sk, 1.35, cast, springs=SPR), Clip("Shrieker_HitReact", sk, 0.5, hit, springs=SPR), Clip("Shrieker_Death", sk, 1.7, death, springs=SPR)]
