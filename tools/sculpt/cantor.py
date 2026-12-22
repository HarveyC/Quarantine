"""The Cantor: gives the Choir its voice and its courage. The jaw came off its hinge on a note it never
finished; the throat has filled up under it like a bellows, and the breath goes out through a rank
of hollow stems grown up from the shoulder blades, tallest in the middle, like the pipes of an organ."""
import math

import numpy as np

import choir as Q
import paint as M
from anim import Clip, keys
from build import Part
from infected import SPINE, Body, Mover, clumps, cloth_detail, garment, membrane, near, sac_balls, skin_detail
from sdf import Ball, Box, Cone, F, Ring, Rod, Union, curve, euler, fbm, frame, noise, norm, ridge, smooth, tube

B = Body({
    "pelvis": (0, 1.02, -0.05), "spine_01": (0, 1.13, -0.065), "spine_02": (0, 1.28, -0.085), "spine_03": (0, 1.45, -0.070), "neck_01": (0, 1.590, -0.015), "Head": (0, 1.700, 0.010),
    "clavicle": (0.03, 1.565, -0.01), "upperarm": (0.165, 1.540, -0.03), "lowerarm": (0.265, 1.245, -0.070), "hand": (0.225, 1.080, 0.170),
    "thigh": (0.088, 1.00, -0.04), "calf": (0.105, 0.555, 0.020), "foot": (0.110, 0.105, -0.075), "ball": (0.120, 0.035, 0.055),
}, arm=0.92, leg=0.95, hand=1.20, claw=0.60, fingers=4)
J = B.J
HR = euler(-34)
TRUNK = B.trunk(chest=(0.132, 0.170, 0.102), waist=0.072, hips=0.118, g=0.92, knuckles=0.013)
SKULL = B.skull(HR, 1.0, mouth=False)
HEM = 0.10
N = 9
SAC = np.array([0, 1.545, 0.120])


def pipe(i):
    """Root, bend and mouth of one stem; the fan is a little ragged."""
    q = i - (N - 1) / 2
    a = math.radians(q * 13.5)
    L = [0.40, 0.54, 0.62, 0.74, 0.88, 0.80, 0.66, 0.58, 0.44][i]
    r = np.array([q * 0.024, 1.445 - 0.012 * abs(q), -0.165])
    d = np.array([math.sin(a), math.cos(a), 0.0])
    m = r + d * L * 0.45 + [0, 0, -0.095]
    return r, m, r + d * L + [0, 0, -0.055], 0.0150 + 0.0105 * L


def skeleton():
    sk = B.skeleton()
    Q.add_robe(sk, B, HEM, 0.30)
    for i in range(N):
        r, m, t, w = pipe(i)
        sk.add("pipe%d" % i, "spine_03", r, frame(t - r, (0, 0, 1)), tail=t)
    sk.add("sac", "spine_03", (0, 1.60, 0.03), tail=SAC + [0, -0.04, 0.06])
    sk.add("jaw", "Head", B.at(0, -0.015, 0.02), tail=B.at(0, -0.11, 0.08))
    for x, s in ((0.075, "l"), (-0.075, "r")):
        sk.add("stole_" + s, "spine_03", (x, 1.36, 0.13), frame((0, -1, 0)), tail=(x * 1.15, 0.72, 0.185))
    return sk


def head():
    at = B.at
    return SKULL.cut(Ball(at(0, -0.032, 0.080), (0.046, 0.044, 0.080), HR), 0.012)


def jaw():
    at = B.at
    pts = [at(0.056, -0.005, 0.005), at(0.056, -0.065, 0.040), at(0.036, -0.125, 0.080), at(0, -0.140, 0.095), at(-0.036, -0.125, 0.080), at(-0.056, -0.065, 0.040), at(-0.056, -0.005, 0.005)]
    return Union([tube(pts, 0.0130, n=18, k=0.01), (Ball(at(0, -0.095, 0.030), (0.048, 0.018, 0.065), HR @ euler(48)), 0.03)], 0.012)


def teeth(up):
    at = B.at
    k = []
    for x in (1, -1):
        for i in range(5):
            t = i / 4
            if up:
                p, q = at(x * (0.008 + 0.034 * math.sin(t * 1.35)), -0.004, 0.113 - 0.055 * t * t), (0, -0.020, 0.004)
            else:
                p, q = at(x * (0.008 + 0.036 * math.sin(t * 1.35)), -0.134 + 0.055 * t * t, 0.094 - 0.045 * t * t), (0, 0.020, 0.006)
            k.append(Cone(p, p + HR @ np.array(q), 0.0056, 0.0014))
    return Union(k)


def crown():
    """Wire and candle stubs, bound on over the cloth."""
    at = B.at
    k = []
    c, up = at(0, 0.085, -0.010), HR @ np.array([0, 1.0, 0])
    k += [Ring(c, up, 0.090, 0.0050, 1.0, (0.95, 1.15)), Ring(c + up * 0.012, norm(up + [0.08, 0, 0]), 0.090, 0.0038, 1.0, (0.95, 1.15))]
    wax = []
    for i in range(7):
        a = math.radians(-90 + i * 30)
        q = c + HR @ np.array([0.086 * math.sin(a), 0.004, 0.103 * math.cos(a)])
        h = 0.034 + 0.016 * ((i * 5) % 3)
        wax += [Rod(q, q + up * h, 0.0115, 0.003), Ball(q + up * 0.004, (0.0165, 0.010, 0.0165)), Cone(q + up * h, q + up * (h + 0.012), 0.0022, 0.0012)]
    return Union(k), Union(wax, 0.004)


def coif():
    """Cloth bound tight round skull and ears."""
    at = B.at
    sh = Union([Ball(at(0, 0.055, -0.004), (0.089, 0.100, 0.110), HR), (Cone(at(0, 0.0, -0.030), J["neck_01"] + [0, 0.0, -0.02], 0.080, 0.080), 0.04)], 0.03).disp(lambda P: ridge(P, 14, 2, s=(1.4, 0.6, 1.0), off=3) ** 2 * 0.008, 0.01)

    def keep(P):
        q = (P - F(J["Head"])) @ F(HR)
        face = np.where(q[:, 2] > 0.0, 0.088 - np.hypot(q[:, 0] * 1.25, (q[:, 1] - 0.010) * 0.86), -1.0)
        return np.maximum.reduce([face, np.where(q[:, 2] > -0.01, -0.02 - q[:, 1], -1), J["neck_01"][1] - 0.01 - P[:, 1]]).astype(F)
    return garment(sh, keep, 0.008)


def bellows():
    k = [Ball(SAC, (0.108, 0.118, 0.100)), (Ball(SAC + [0.055, -0.045, 0.010], (0.075, 0.080, 0.075)), 0.03), (Ball(SAC + [-0.060, -0.035, 0.005], (0.078, 0.082, 0.075)), 0.03), (Cone(SAC + [0, 0.05, -0.02], B.at(0, -0.080, 0.030), 0.085, 0.048), 0.05)]
    for x in (1, -1):
        k += [(tube([B.at(x * 0.05, -0.02, 0.0), (x * 0.105, 1.63, 0.075), (x * 0.085, 1.50, 0.205), (x * 0.05, 1.42, 0.18)], [0.012, 0.010, 0.008, 0.003], n=11), 0.016)]
    k += [(tube([B.at(0, -0.12, 0.075), (0.0, 1.62, 0.205), (0.0, 1.50, 0.232), (0, 1.41, 0.18)], [0.013, 0.010, 0.008, 0.003], n=11), 0.016)]
    pleat = lambda P: (np.sin(P[:, 1] * 190 + noise(P, 9) * 4) * 0.0035 + (fbm(P, 26, 3) - 0.5) * 0.008).astype(F)
    return Union(k, 0.04).disp(pleat, 0.010)


def pipes():
    k = []
    for i in range(N):
        r, m, t, w = pipe(i)
        cv = curve([r, m, t], 16)
        d = norm(cv[-1] - cv[-3])
        g = [tube([r, m, t], [w * 0.80, w, w * 1.12], n=16), (Ring(t - d * 0.004, d, w * 1.16, 0.0060), 0.004)]
        for j in range(3, 15, 3):
            g.append((Ring(cv[j], norm(cv[j + 1] - cv[j - 1]), w * (0.85 + 0.02 * j), 0.0055, 1.0), 0.006))
        n = Union(g, 0.004).cut(Rod(t - d * 0.13, t + d * 0.05, w * 0.74, 0.003), 0.002)
        # the slot a pipe speaks through
        s = r * 0.45 + m * 0.55
        n = n.cut(Box(s + [0, 0.02, w], (w * 1.1, 0.040, w * 1.1), 0.003, euler(-12, 0, -math.degrees(math.atan2((t - r)[0], (t - r)[1])))), 0.003)
        k.append(n)
    return Union(k).disp(lambda P: ((ridge(P, 26, 2, s=(1.5, 0.3, 1.5), off=5) ** 3) * 0.004 + (fbm(P, 60, 2) - 0.5) * 0.002).astype(F), 0.004)


def pipe_paint(c):
    """Bone going to horn at the mouths; whatever is inside is lit."""
    M.bone("a99a7a", "3f3222", dust=0.1)(c)
    P = c.P
    inner = np.zeros(len(P), F)
    mouth = np.zeros(len(P), F)
    for i in range(N):
        r, m, t, w = pipe(i)
        d = norm(t - m)
        q = P - F(t)
        u = q @ F(d)
        rad = np.linalg.norm(q - np.outer(u, d), axis=1)
        inner = np.maximum(inner, smooth(w * 0.86, w * 0.78, rad) * smooth(-0.15, -0.12, u) * (u < 0.02))
        mouth = np.maximum(mouth, smooth(-0.13, 0.0, u) * smooth(w * 2.2, w * 1.6, rad) * (u < 0.03))
        s = r * 0.45 + m * 0.55 + [0, 0.02, 0]
        slot = smooth(0.040, 0.022, np.linalg.norm((P - F(s)) * F([1, 0.8, 1]), axis=1)) * smooth(0.6, 0.35, c.ao)
        inner = np.maximum(inner, slot)
    c.col = M.mix(c.col, M.rgb("2a2019"), mouth * 0.75 * (1 - inner))
    root = smooth(1.60, 1.46, P[:, 1])
    c.col = M.mix(c.col, M.rgb("1c3632"), root * 0.8)
    c.col = M.mix(c.col, M.rgb("49b8a0"), inner)
    c.glow[:, 1] = np.clip(inner * 0.75, 0, 1)


def roots():
    """The bed they grow in: tissue over both shoulder blades."""
    k = [clumps([((x * 0.075, 1.455 - 0.03 * abs(x), -0.150), 0.044) for x in (-1, -0.5, 0, 0.5, 1)] + [((0.13, 1.500, -0.105), 0.036), ((-0.13, 1.500, -0.105), 0.034), ((0.02, 1.385, -0.175), 0.036)])]
    for s in (1, -1):
        k.append((tube([(s * 0.10, 1.52, -0.12), (s * 0.150, 1.565, -0.02), (s * 0.110, 1.555, 0.070), SAC + [s * 0.085, -0.02, 0.0]], [0.026, 0.020, 0.016, 0.010], n=12), 0.014))
    return Union(k, 0.014).disp(lambda P: (fbm(P, 34, 3) - 0.5) * 0.010, 0.006)


def stole():
    """A long dark band over the shoulders, sewn with the staves of something."""
    k = []
    for x in (1, -1):
        k.append(tube([(x * 0.105, 1.505, -0.10), (x * 0.115, 1.600, -0.025), (x * 0.105, 1.545, 0.085), (x * 0.082, 1.36, 0.128), (x * 0.080, 1.12, 0.128), (x * 0.088, 0.90, 0.160), (x * 0.094, 0.66, 0.188)], [0.034, 0.036, 0.038, 0.040, 0.042, 0.045, 0.048], n=34, flat=(1.25, 0.16)))
    return Union(k).disp(lambda P: (fbm(P, 12, 3, s=(1, 0.5, 1)) - 0.5) * 0.010, 0.006).cut(garment_hem())


def garment_hem():
    from sdf import Half
    return Half((0, 0.665, 0), (0, 1, 0))


def stole_paint(c):
    P = c.P
    M.cloth(Q.RUST, var=0.45, fade="86543f", dust=0.25)(c)
    x = np.abs(P[:, 0]) - 0.080 - 0.02 * smooth(1.1, 0.7, P[:, 1])
    y = P[:, 1]
    gold = M.rgb("a5884c")
    worn = smooth(0.30, 0.45, fbm(P, 40, 3))
    front = P[:, 2] > 0.05
    ln = np.zeros(len(P), F)
    for o in (-0.018, -0.009, 0.0, 0.009, 0.018):
        ln = np.maximum(ln, smooth(0.0017, 0.0010, np.abs(x - o)))
    v = (y * 13.0) % 1.0
    n = np.floor(y * 13.0)
    note = smooth(0.0060, 0.0048, np.hypot(x - 0.009 * (np.floor(((np.sin(n * 7.13 + (P[:, 0] > 0) * 3.1) * 9973) % 1.0) * 5) - 2), (v - 0.5) / 13.0))
    edge = smooth(0.0030, 0.0020, np.abs(np.abs(x) - 0.037))
    c.col = M.mix(c.col, gold, np.clip(np.maximum(ln * 0.55, note) * (y < 1.42) + edge, 0, 1) * front * worn * 0.9)


def parts():
    pale = M.flesh("9a8d7c", bruise="58454e", limb=lambda P: smooth(0.14, 0.24, P[:, 2]) * (P[:, 1] > 0.9) * 0.5, wet=0.1)
    face = M.flesh("9a8d7c", wet=0.4, bloom=near([B.at(0, -0.09, 0.05)], 0.12, 0.05))
    ro, ro_in = Q.robe(B, TRUNK, HEM, 0.315, sleeve=0.62, drop=0.26, chest=0.150, neck=0.092, rag=0.14, tear=0.80, off=4.0)
    co, co_in = coif()
    wire, wax = crown()
    ps = B.parts(TRUNK, pale, nails=("4a4036", "14110f"))
    ps[0].tris = 1500
    for p in ps:
        if p.name.startswith("leg"):
            p.tris = 1200
    return ps + [
        Part("robe", ro, Q.robe_paint(0.35, 0.0, collar=near([(0, 1.50, -0.14), (0, 1.52, 0.10)], 0.16, 0.08)), Q.ROBE, 0.0068, 7600, detail=cloth_detail, soft=0.045, hide=False, drop=ro_in),
        Part("rope", Q.rope(B, 0.140, ((0.02, 0.36), (0.05, 0.50))), M.cloth("6e5a3a", var=0.4, dust=0.3), ["pelvis", "robe0"], 0.0036, 1200, soft=0.04, hide=False),
        Part("stole", stole(), stole_paint, ["spine_02", "spine_03", "clavicle_l", "clavicle_r", "stole_l", "stole_r"], 0.0042, 1900, detail=cloth_detail, soft=0.05, hide=False, uv=1.3),
        Part("bells", Union([Q.bell((x * 0.094, 0.640, 0.190), 0.020) for x in (1, -1)]), M.metal("7d6434", rough=0.35, edge="cfae68", dust=0.1), ["stole_l", "stole_r"], 0.0026, 420, hide=False, soft=0.001),
        Part("head", head(), face, ["neck_01", "Head"], 0.0035, 2100, detail=skin_detail, uv=1.6, soft=0.02),
        Part("coif", co, M.cloth("8f856f", var=0.5, dust=0.3), ["neck_01", "Head"], 0.0040, 1300, detail=cloth_detail, uv=1.2, soft=0.03, hide=False, drop=co_in),
        Part("jaw", jaw(), M.flesh("7c5a4a", wet=0.8), "jaw", 0.003, 760, detail=skin_detail, uv=1.4),
        Part("teeth_u", teeth(True), M.bone(), "Head", 0.002, 260, uv=1.2),
        Part("teeth_l", teeth(False), M.bone(), "jaw", 0.002, 260, uv=1.2),
        Part("eyes", Union([Ball(B.at(x * 0.029, 0.033, 0.086), 0.0085) for x in (1, -1)]), M.glowing("d8fff4", 1, 0.35), "Head", 0.003, 120, hide=False),
        Part("wire", wire, M.metal("4a4238", rough=0.5), "Head", 0.0024, 700, hide=False),
        Part("wax", wax, M.bone("cabd9a", "6b5a3c", dust=0.1), "Head", 0.0026, 900, hide=False),
        Part("bellows", bellows(), membrane(thin="2f9a84", thick="8a6a58", glow=0.70, seams=lambda P: smooth(1.62, 1.68, P[:, 1])), ["sac", "spine_03", "neck_01", "jaw"], 0.0044, 2900, detail=skin_detail, uv=1.4, soft=0.05, hide=False),
        Part("roots", roots(), M.growth(), ["spine_03", "clavicle_l", "clavicle_r", "sac"], 0.0042, 2000, soft=0.03, hide=False),
        Part("pipes", pipes(), pipe_paint, ["pipe%d" % i for i in range(N)], 0.0038, 6800, soft=0.004, uv=1.15, hide=False),
    ]


# --- movement ------------------------------------------------------------------------------------

G = Mover(B, elbow=(1.0, -0.3, -0.5), foot_yaw=8)
SPR = dict(Q.SPR)
SPR.update({"stole_l": (60, 6, 0.8), "stole_r": (60, 6, 0.8), "jaw": (200, 11, 0.6), "sac": (130, 8, 1.0)})
SPR.update({"pipe%d" % i: (240, 9, 0.7) for i in range(N)})


def organ(p, k, w=0.0, amt=0.0):
    """The rank spreads (k > 0) or closes up, and trembles with the note."""
    for i in range(N):
        q = i - (N - 1) / 2
        p.turn("pipe%d" % i, z=-q * 4.5 * k, x=-6 * k + amt * math.sin(w + i * 1.3))


def fill(p, k):
    p.move("sac", (0, 0.004 * k, 0.045 * k))


def hands(p, l, r, k=1.0, goal=((0.35, 0.85, 0.45), (0.35, 0.85, 0.45)), roll=(60, 60), curl=6):
    """Both hands, measured from the chest; `goal` and `roll` are given for the left side."""
    ch = p.at("spine_03")
    for s, q, g, a in (("l", l, goal[0], roll[0]), ("r", r, goal[1], roll[1])):
        x = 1 if s == "l" else -1
        G.hands(p, s, G.rest_hand(p, s) * (1 - k) + (ch + np.array(q, float) * [x, 1, 1]) * k, curl=curl, spread=5, elbow=(1.0, -0.8, -0.4))
        Q.point(p, B, s, np.array(g, float) * [x, 1, 1], 0.8 * k, x * a * k)


def idle(t, p):
    """Breathes in through the mouth and out through its back. The hands keep time."""
    L = 5.0
    w = 2 * math.pi * t / L
    b = 0.5 - 0.5 * math.cos(2 * w)
    p.move("pelvis", (0.014 * math.sin(w), -0.012 + 0.008 * b, 0))
    p.turn("pelvis", y=3 * math.sin(w))
    p.spread(SPINE, x=-3 + 4 * (1 - b), z=2 * math.sin(w))
    p.turn("Head", x=-4 * b, z=5 * math.sin(w))
    p.turn("jaw", x=5 + 7 * b)
    fill(p, 0.9 * b - 0.2)
    organ(p, 0.4 * b, 9 * w, 1.0 * (1 - b))
    for s in "lr":
        G.feet(p, s)
    c1, c2 = math.sin(2 * w), math.sin(2 * w + 1.1)
    hands(p, (0.200 + 0.03 * c1, -0.130 + 0.05 * c2, 0.330), (0.190 + 0.03 * c2, -0.150 - 0.05 * c1, 0.320))
    Q.knees(p)


T_RUN = 0.70


def run(t, p):
    """Processional, and much too fast."""
    u = G.run(t, p, T_RUN, crouch=0.045, lean=7, lift=0.06, reach=0.36, bob=0.012, twist=3, hips=4, foot_pitch=18)
    w = 2 * math.pi * u
    p.turn("Head", x=4 + 2 * math.sin(2 * w))
    p.turn("jaw", x=6 + 4 * math.sin(2 * w))
    fill(p, 0.2 * math.sin(2 * w))
    organ(p, -0.35, w, 1.5)
    hands(p, (0.185, -0.200 + 0.02 * math.sin(w), 0.280), (0.185, -0.200 - 0.02 * math.sin(w), 0.280), goal=((0.05, 0.75, 0.65),) * 2, roll=(40, 40))
    Q.knees(p, 0.5)


def brace(t, p):
    w = 2 * math.pi * t / 1.0
    p.move("pelvis", (0, -0.02, 0))
    p.spread(SPINE, x=-6 + 1.5 * math.sin(w))
    p.turn("jaw", x=16)
    p.turn("Head", x=-4)
    fill(p, 0.9 + 0.3 * math.sin(w))
    organ(p, 0.8 + 0.1 * math.sin(w), 6 * w, 1.2)
    for s in "lr":
        G.feet(p, s)
    hands(p, (0.330, 0.060 + 0.015 * math.sin(w), 0.300), (0.330, 0.060 - 0.015 * math.sin(w), 0.300), roll=(80, 80))
    Q.knees(p)


def cast(t, p):
    """The breath, held; both arms up; and then the note."""
    inn = keys({0: 0, 0.28: 1.7, 0.36: 1.7, 0.75: -0.5, 1.4: 0})(t)
    up = keys({0: 0, 0.30: 0.55, 0.44: 1.0, 0.95: 0.95, 1.4: 0})(t)
    note = keys({0: 0, 0.34: 0, 0.44: 1, 0.90: 0.8, 1.2: 0, 1.4: 0})(t)
    p.move("pelvis", (0, 0.015 * up, 0.02 * up))
    p.spread(SPINE, x=8 * keys({0: 0, 0.26: 1, 0.42: 0, 1.4: 0})(t) - 15 * up)
    p.turn("Head", x=-10 * up + 1.2 * note * math.sin(t * 60))
    p.turn("jaw", x=5 + 28 * note)
    fill(p, inn)
    organ(p, 1.5 * up, t * 75, 2.6 * note)
    for s in "lr":
        G.feet(p, s, pitch=0)
    l0, l1 = np.array([0.200, -0.130, 0.330]), np.array([0.430, 0.360, 0.120])
    hands(p, l0 * (1 - up) + l1 * up, (l0 + [-0.01, -0.02, -0.01]) * (1 - up) + l1 * up, goal=(norm((0.35 + 0.2 * up, 0.85, 0.45 - 0.3 * up)),) * 2, roll=(60 + 40 * up,) * 2, curl=6 - 12 * up)
    Q.knees(p)


def hit(t, p):
    k, late = G.flinch(t, p)
    fill(p, -0.6 * k + 1.0 * late)
    p.turn("jaw", x=20 * late)
    organ(p, -0.5 * k, t * 70, 4 * late)
    e = max(k, late)
    hands(p, (0.200 + 0.12 * e, -0.130 + 0.05 * e, 0.330 - 0.10 * e), (0.190 + 0.14 * e, -0.150 + 0.12 * e, 0.320 - 0.12 * e))
    Q.knees(p)


def death(t, p):
    """The bellows empty first. It folds down over them, and the rank stands up out of its back a moment longer."""
    d, f, s = G.collapse(t, p, {"pelvis": 0.11, "spine_02": 0.12, "spine_03": 0.13, "Head": 0.10}, twist=-8, head=30)
    fill(p, keys({0: 0.3, 0.4: -0.6, 0.8: -1.4, 1.7: -2.0})(t))
    p.turn("jaw", x=24 * s + 10 * f)
    G.limp_arms(p, t, d, f, s, out=(0.36, 0.42), fwd=(0.40, 0.12), grope=False)
    organ(p, 0.4 * s - 0.2 * f + 0.7 * keys({0: 0, 0.8: 0, 1.5: 1, 1.7: 1})(t), t * 60, 3 * s)
    for i in range(N):
        p.turn("pipe%d" % i, x=-24 * f)
    Q.lie_flat(p, f)


def clips(sk):
    return [Clip("Cantor_Idle", sk, 5.0, idle, loop=True, springs=SPR), Clip("Cantor_Run", sk, T_RUN, run, loop=True, springs=SPR), Clip("Cantor_Brace", sk, 1.0, brace, loop=True, springs=SPR), Clip("Cantor_Cast", sk, 1.4, cast, springs=SPR),
            Clip("Cantor_HitReact", sk, 0.5, hit, springs=SPR), Clip("Cantor_Death", sk, 1.7, death, springs=SPR)]
