"""What a soldier wears over the uniform: one look per body, head and off-hand item (gear/gear_data.gd).

Everything is modelled in place on the Trooper's body and cut into one mesh per bone, named
"<item id>__<bone>"; view/worn_parts.gd hangs them on whichever soldier wears the item, so each look
stands off far enough to clear the bulkiest class. Amber is kept dim: bright amber means "act here"."""
import math

import numpy as np

import paint as M
import soldier as S
from build import Part, grad
from sdf import Ball, Box, Cone, F, Half, Plate, Ring, Rod, Union, cells, curve, euler, fbm, frame, mix, norm, rect, ridge, smooth, tube

SIZE = 2048
SHO, ELB, WRI, HIP, KNE, ANK, HEAD = S.SHO, S.ELB, S.WRI, S.HIP, S.KNE, S.ANK, S.HEAD
R = np.array([-1.0, 1, 1])
skeleton = S.skeleton

# --- shared materials -------------------------------------------------------------------------
DARK = M.painted("2f3234", 0.7, primer="211f1e", dust=0.15)
STEEL = M.metal("9ba3a6", 0.34, edge="dfe3e2", m=0.8, dust=0.12)
GUN = M.metal("3b3e40", 0.4, dust=0.15)
CERAMIC = M.painted("8c8977", 0.55, steel="4a4740", rough=0.7, primer=None, dust=0.15)
WEB = M.cloth("4a4a40", var=0.3, fade="8f8b78", dust=0.2)
CANVAS = M.cloth("7a7159", var=0.35, fade="b4ab8e", dust=0.2)
RUBBER = M.rubber("202224", dust=0.15)
TEAM = M.painted("666666", 0.6, team=1.0, primer="33302e", dust=0.15)
LAMP = M.glowing("a8703a", 2, 0.25)
LIGHT = M.glowing("8a8a86", 0, 0.8)      # in the player's colour
GLASS = M.glowing("3a2418", 2, 0.22, 0.08)


def part(look, bone, nm, node, mat, tris, res=0.0032, uv=1.0, **k):
    """One material of one look on one bone. A bone ending in _l with mirror=True is worn on both sides."""
    return Part("%s_%s_%s" % (look, bone, nm), node, mat, bone, res, tris, mesh=look + "__" + bone, ao="own", hide=False, uv=uv, **k)


def torso(g=0.0):
    """The soldier's chest and belly with vest and plate on, `g` further out: gear is laid on this."""
    return Union([Ball((0, 1.33, -0.012), (0.184 + g, 0.215 + g, 0.136 + g)), (Cone((0, 1.12, -0.010), (0, 1.28, -0.004), 0.148 + g, 0.160 + g, (1.08, 0.80)), 0.05), (Ball((0, 1.310, 0.0), (0.150 + g, 0.215 + g, 0.170 + g)), 0.05)], 0.04)


_TORSO = torso()


def on_chest(x, y, out=0.0):
    """A point on the front of the plate, `out` off it, and the way it faces there."""
    z = np.linspace(0.30, 0.0, 301)
    d = _TORSO.d(np.stack([np.full(301, x), np.full(301, y), z], 1).astype(F))
    p = np.array([x, y, z[int(np.argmax(d < 0))]])
    n = grad(_TORSO.d, p[None].astype(F), 0.004)[0].astype(float)
    return p + n * out, n


def facing(n, up=(0, 1, 0)):
    """Axes whose +Z looks along n."""
    z = norm(n)
    x = norm(np.cross(up, z))
    return np.stack([x, np.cross(z, x), z], 1)


def bolts(c, T, pts, r=0.0045, h=0.004):
    return [Rod(c + T @ np.array([x, y, 0.0]), c + T @ np.array([x, y, h]), r, 0.001, sides=6) for x, y in pts]


def buckle(c, T, w=0.034, h=0.026):
    return Box(c, (w, h, 0.007), 0.002, T).cut(Box(c, (w * 0.58, h * 0.55, 0.02), 0.001, T)) | Box(c, (w * 0.12, h * 0.9, 0.005), 0.001, T)


# --- body -------------------------------------------------------------------------------------

def kevlar_vest():
    """A quilted over-vest with a high collar and one ceramic plate to take the first round."""
    def quilt(P):
        a, b = (P[:, 0] + P[:, 1]) / 0.052, (P[:, 0] - P[:, 1]) / 0.052
        return -(np.exp(-((a - np.round(a)) * 9) ** 2) + np.exp(-((b - np.round(b)) * 9) ** 2)) * 0.0022
    v = torso(0.016).both(Box((0, 1.285, 0), (0.6, 0.335, 0.5), 0.02), 0.02)
    v = v.cut(Union([Ball((s * 0.232, 1.445, -0.05), (0.095, 0.130, 0.115)) for s in (1, -1)]), 0.015).cut(Ball((0, 1.60, 0.03), (0.115, 0.15, 0.14)), 0.01)
    v = v.disp(lambda P: quilt(P) + (fbm(P, 12, 3) - 0.5) * 0.006, 0.006)
    hem = torso(0.022)
    trim = Union([hem.both(Box((0, 1.128, 0), (0.6, 0.020, 0.5), 0.004), 0.002)])
    collar = Ring((0, 1.548, -0.026), norm((0, 1, 0.22)), 0.112, 0.017, 2.0, (1.10, 1.02)).cut(Box((0, 1.56, 0.12), (0.07, 0.2, 0.12), 0.02), 0.01).disp(lambda P: quilt(P), 0.003)
    c, n = on_chest(0, 1.345, 0.024)
    T = facing(n)
    pl = Plate([(-0.080, -0.090), (0.080, -0.090), (0.096, -0.066), (0.096, 0.048), (0.066, 0.092), (-0.066, 0.092), (-0.096, 0.048), (-0.096, -0.066)], 0.020, c, T, e=0.004, bend_x=0.19, ch=0.008)
    st = []
    for x in (-0.062, 0.062):
        st += [torso(0.036).both(Box((x, 1.350, 0.1), (0.026, 0.245, 0.2), 0.002), 0.001).cut(torso(0.029))]
    bk = Union([buckle(on_chest(x, 1.248, 0.036)[0], facing(on_chest(x, 1.248)[1])) for x in (-0.062, 0.062)])
    groin = Plate([(-0.080, 0.05), (0.080, 0.05), (0.075, -0.05), (0.040, -0.105), (-0.040, -0.105), (-0.075, -0.05)], 0.016, (0, 0.925, 0.142), euler(4), e=0.005, bend_x=0.16).disp(quilt, 0.003)
    navy = M.cloth("3d444a", var=0.3, fade="8b9498", dust=0.2)
    o = part
    k = "kevlar_vest"
    return [o(k, "spine_03", "quilt", v, navy, 1900, 0.0035), o(k, "spine_03", "trim", trim | collar, M.cloth("282c30", var=0.2, dust=0.2), 900), o(k, "spine_03", "plate", pl, CERAMIC, 420, uv=1.3), o(k, "spine_03", "straps", Union(st), WEB, 500, 0.0022),
            o(k, "spine_03", "buckles", bk, GUN, 300, 0.0018), o(k, "pelvis", "groin", groin, navy, 300)]


def ballistic_plate():
    """Reactive armour: rows of bricks that burst outward when they are hit."""
    k = "ballistic_plate"

    def brick(c, T, w=0.070, h=0.062, d=0.034):
        b = Box(c + T @ np.array([0, 0, d / 2]), (w, h, d), 0.003, T @ euler(-7), ch=0.010)
        return b.cut(Box(c + T @ np.array([0, 0, d + 0.002]), (w * 0.55, h * 0.12, 0.010), 0.001, T))
    chest, frame_, bl = [], [], []
    for r, y in enumerate((1.225, 1.300, 1.375)):
        for i in ((-1.5, -0.5, 0.5, 1.5) if r < 2 else (-1, 0, 1)):
            c, n = on_chest(i * 0.076, y, 0.010)
            T = facing(n)
            chest.append(brick(c, T))
            bl += bolts(c + T @ np.array([0, 0, 0.031]), T, [(-0.024, 0.020), (0.024, 0.020), (-0.024, -0.020), (0.024, -0.020)], 0.0035, 0.004)
    frame_ = torso(0.017).both(Box((0, 1.300, 0.12), (0.42, 0.235, 0.26), 0.01), 0.004).cut(torso(0.006))
    sh, shb = [], []
    a = SHO + [0.020, 0.088, 0]
    for i, x in enumerate((-0.030, 0.042)):
        for z in (-0.040, 0.040):
            T = facing((0.35 + 0.3 * i, 1, z * 7), (1, 0, 0))
            c = a + [x, -0.004 - 0.016 * i, z]
            sh.append(brick(c, T, 0.066, 0.066, 0.030))
            shb += bolts(c + T @ np.array([0, 0, 0.027]), T, [(-0.02, 0.022), (0.02, 0.022), (-0.02, -0.022), (0.02, -0.022)], 0.0035, 0.004)
    tray = Plate(rect(0.150, 0.165, 0.02), 0.008, a + [0.006, -0.012, 0], euler(0, 0, -10) @ euler(-90), e=0.002, bend_y=0.11)

    def mark(c):
        s = smooth(0.0, 0.004, np.sin((c.P[:, 0] + c.P[:, 1]) * 330) * 0.004)
        on = smooth(1.336, 1.338, c.P[:, 1]) * smooth(0.040, 0.038, np.abs(c.P[:, 0]))
        c.col = mix(c.col, mix(np.tile(M.rgb("1f1f1d"), (len(c.P), 1)), M.rgb("a9802a"), s), on * 0.8)
    face = M.painted("5a5c4b", 0.9, primer="3a2c22", dust=0.2, stripes=mark)
    side = M.painted("5a5c4b", 0.9, primer="3a2c22", dust=0.2)
    o = part
    return [o(k, "spine_03", "bricks", Union(chest), face, 2300, 0.0028), o(k, "spine_03", "frame", frame_, DARK, 700), o(k, "spine_03", "bolts", Union(bl), STEEL, 700, 0.0016, 0.7),
            o(k, "upperarm_l", "bricks", Union(sh), side, 900, 0.0028, mirror=True), o(k, "upperarm_l", "tray", tray, DARK, 160, mirror=True), o(k, "upperarm_l", "bolts", Union(shb), STEEL, 260, 0.0016, 0.7, mirror=True)]


def plated_rig():
    """The heavy rig: a keeled cuirass over sliding belly lames, great pauldrons and tassets."""
    k = "plated_rig"
    c = np.array([0, 1.345, 0.194])
    cu = Plate([(0.0, -0.100), (0.115, -0.100), (0.150, -0.050), (0.148, 0.045), (0.100, 0.115), (0.050, 0.098), (0.0, 0.092)], 0.024, c, euler(-6), e=0.005, bend_x=0.20, ch=0.011, sym=True)
    cu = cu | Plate([(0.0, -0.085), (0.012, -0.085), (0.030, 0.050), (0.0, 0.080)], 0.020, c + [0, 0, 0.012], euler(-6), e=0.003, ch=0.008, sym=True)
    cu = cu.cut(Union([Box(c + [s * 0.082, 0.045, 0.004], (0.052, 0.007, 0.030), 0.002, euler(0, s * 22, s * 18)) for s in (1, -1)]))
    lam = []
    for i in range(3):
        y = 1.232 - i * 0.038
        lam.append(Plate([(0.0, -0.026), (0.118 - i * 0.008, -0.022), (0.128 - i * 0.008, 0.020), (0.0, 0.024)], 0.013, (0, y, 0.208 - i * 0.006), euler(-7), e=0.003, bend_x=0.18, ch=0.005, sym=True))
    riv = Union([Ball((s * (0.098 - i * 0.008), 1.232 - i * 0.038, 0.188 - i * 0.006), 0.006) for s in (1, -1) for i in range(3)] + [Ball((s * 0.090, 1.413, 0.172), 0.008) for s in (1, -1)])
    a = SHO + [0.030, 0.092, 0.0]
    top = euler(0, 0, -14) @ euler(-90)
    p1 = Plate([(-0.090, -0.095), (0.060, -0.092), (0.092, -0.045), (0.092, 0.045), (0.060, 0.092), (-0.090, 0.095)], 0.017, a, top, e=0.004, bend_y=0.105, bend_x=0.22, ch=0.008)
    p2 = [Plate([(-0.030, -0.078 + i * 0.006), (0.036, -0.070 + i * 0.006), (0.046, 0.0), (0.036, 0.070 - i * 0.006), (-0.030, 0.078 - i * 0.006)], 0.012, a + [0.092 + i * 0.042, -0.032 - i * 0.014, 0], euler(0, 0, -16 - i * 5) @ euler(-90), e=0.003, bend_y=0.098, ch=0.005) for i in range(2)]
    h = HIP + [0.045, -0.150, 0.105]
    tas = [Plate([(-0.060, -0.052), (0.060, -0.052), (0.070, 0.040), (-0.062, 0.050)], 0.013, h + [0.004 * i, 0.075 - i * 0.078, 0.012 - 0.003 * i], euler(-3, 24), e=0.003, bend_x=0.115, ch=0.005) for i in range(3)]
    tb = Union([Rod(h + euler(0, 24) @ np.array([x, 0.098, 0.004]), h + euler(0, 24) @ np.array([x, 0.098, 0.026]), 0.008, 0.002) for x in (-0.040, 0.040)])
    pl = M.painted("565b5c", 0.85, primer="3a2f29", dust=0.2)
    o = part
    return [o(k, "spine_03", "cuirass", cu, pl, 900, uv=1.2), o(k, "spine_03", "lames", Union(lam), pl, 500), o(k, "spine_03", "rivets", riv, STEEL, 260, 0.002, 0.8),
            o(k, "upperarm_l", "top", p1, TEAM, 420, uv=1.1, mirror=True), o(k, "upperarm_l", "low", Union(p2), pl, 420, mirror=True),
            o(k, "thigh_l", "tassets", Union(tas), pl, 560, mirror=True), o(k, "thigh_l", "bolts", tb, STEEL, 120, 0.002, 0.8, mirror=True)]


def plated_ribs():
    """A second ribcage, machined, with the vent that throws the rest of a hit back out."""
    k = "plated_ribs"
    ribs, tips = [], []
    for i in range(6):
        y = 1.180 + i * 0.047
        pts = []
        for a in np.linspace(14, 118, 9):
            t = math.radians(a)
            yy = y - 0.028 * math.sin(t) ** 2 + 0.010 * (a / 118)
            f = math.sqrt(max(0.1, 1 - ((max(yy, 1.27) - 1.33) / 0.245) ** 2))
            pts.append((math.sin(t) * 0.206 * f, yy, math.cos(t) * (0.186 if t < 1.57 else 0.166) * f))
        if i > 3:
            pts = pts[:5 if i == 5 else 7]
        ribs.append(tube(pts, 0.0105 if i < 5 else 0.009, 0.0075, flat=(0.62, 1.25), n=12))
        tips.append(Ball(pts[0], 0.0135))
    st = Plate([(0.0, -0.165), (0.016, -0.150), (0.024, -0.02), (0.040, 0.085), (0.028, 0.120), (0.0, 0.110)], 0.022, (0, 1.325, 0.186), euler(-7), e=0.004, ch=0.007, sym=True)
    for i in range(5):
        st = st.cut(Box((0, 1.205 + i * 0.045, 0.206), (0.06, 0.0045, 0.014), 0.001))
    vent = Rod((0, 1.405, 0.181), (0, 1.408, 0.211), 0.031, 0.004).cut(Rod((0, 1.405, 0.201), (0, 1.41, 0.231), 0.023, 0.001))
    fins = Union([Box((x, 1.407, 0.202), (0.0045, 0.044, 0.010), 0.001) for x in (-0.012, 0.0, 0.012)])
    tank = Union([Rod((0.196, 1.170, -0.060), (0.196, 1.300, -0.070), 0.026, 0.008), Rod((0.196, 1.300, -0.070), (0.196, 1.322, -0.071), 0.012, 0.003), Ring((0.196, 1.200, -0.062), (0, 1, 0), 0.027, 0.003, 2), Ring((0.196, 1.272, -0.068), (0, 1, 0), 0.027, 0.003, 2)])
    hose = Union([tube([(0.196, 1.320, -0.071), (0.222, 1.375, -0.02), (0.170, 1.395, 0.105), (0.080, 1.392, 0.203), (0.030, 1.405, 0.203)], 0.0085, n=18), tube([(-0.030, 1.405, 0.203), (-0.080, 1.400, 0.199), (-0.140, 1.43, 0.115), (-0.150, 1.49, 0.02)], 0.0085, n=14)]).disp(lambda P: (np.sin((P[:, 0] + P[:, 1] + P[:, 2]) * 520) * 0.0010).astype(F), 0.002)
    o = part
    return [o(k, "spine_03", "ribs", Union(ribs).mirror() | Union(tips).mirror(), STEEL, 2600, 0.0026, 0.9), o(k, "spine_03", "sternum", Union([st, vent]), STEEL, 700, 0.0026, 1.2), o(k, "spine_03", "fins", fins, GUN, 100, 0.0018),
            o(k, "spine_03", "tank", tank, DARK, 460), o(k, "spine_03", "hose", hose, RUBBER, 700), o(k, "spine_03", "lamp", Rod((0, 1.405, 0.191), (0, 1.406, 0.197), 0.024, 0.001), LIGHT, 60)]


def strap(poly, w=0.036, g=0.010, t=0.006):
    """Webbing pulled over the vest along `poly`, (x, y) points on the chest."""
    k = []
    for (x0, y0), (x1, y1) in zip(poly, poly[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        k.append(Box(((x0 + x1) / 2, (y0 + y1) / 2, 0.15), (L + w * 0.35, w, 0.34), 0.002, euler(0, 0, math.degrees(math.atan2(y1 - y0, x1 - x0)))))
    return torso(g).shell(0, t).both(Union(k))


def light_harness():
    """A runner's harness: crossed webbing, spring reels at the hips, nothing that swings."""
    k = "light_harness"
    X = Union([strap([(-0.150, 1.470), (0.150, 1.185)], g=0.018), strap([(0.150, 1.470), (-0.150, 1.185)], g=0.0245), torso(0.012).shell(0, 0.006).both(Box((0, 1.160, 0), (0.6, 0.040, 0.6), 0.002))])
    for i in range(6):          # stitched loops
        x = -0.11 + i * 0.044
        X = X | Box((x, 1.160, on_chest(x, 1.160)[0][2] + 0.024), (0.006, 0.044, 0.010), 0.001)
    c, n = on_chest(0, 1.328, 0.032)
    hub = Union([Rod(c, c + n * 0.014, 0.036, 0.004), Rod(c + n * 0.012, c + n * 0.021, 0.024, 0.003, sides=6)])
    ry = [Rod(c + n * 0.019 + facing(n) @ np.array([math.cos(a) * 0.012, math.sin(a) * 0.012, 0]), c + n * 0.024 + facing(n) @ np.array([math.cos(a) * 0.012, math.sin(a) * 0.012, 0]), 0.003) for a in (0.5, 2.6, 4.7)]
    reel = []
    for s in (1, -1):
        p = np.array([s * 0.198, 1.030, 0.010])
        reel += [Rod(p - [s * 0.012, 0, 0], p + [s * 0.016, 0, 0], 0.041, 0.004), Rod(p + [s * 0.014, 0, 0], p + [s * 0.024, 0, 0], 0.026, 0.003), Ring(p + [s * 0.016, 0, 0], (1, 0, 0), 0.034, 0.004)]
    line = Union([tube([(s * 0.206, 1.062, 0.030), (s * 0.196, 1.12, 0.070), (s * 0.155, 1.18, 0.120)], 0.0042, n=8) for s in (1, -1)])
    pou = []
    for x in (-0.135, 0.135):
        q, m = on_chest(x, 1.245, 0.026)
        T = facing(m)
        pou += [Box(q, (0.058, 0.072, 0.030), 0.007, T), Box(q + T @ np.array([0, 0.022, 0.004]), (0.062, 0.032, 0.032), 0.006, T)]
    carab = Ring((0.118, 1.445, 0.135), norm((0.6, -0.1, 1)), 0.019, 0.0035, 1, (0.75, 1.5))
    thigh = Union([Ring(HIP + [0.008, -0.135, 0.002], norm((0.12, 1, 0)), 0.107, 0.0035, 5.0, (0.97, 1.04)), Ring(HIP + [0.008, -0.215, 0.002], norm((0.12, 1, 0)), 0.101, 0.0035, 5.0, (0.97, 1.04))])
    o = part
    return [o(k, "spine_03", "web", X, CANVAS, 2100, 0.0024), o(k, "spine_03", "pouches", Union(pou), CANVAS, 420, detail=S.weave), o(k, "spine_03", "hub", Union([hub] + ry + [carab]), STEEL, 700, 0.002, 1.1),
            o(k, "pelvis", "reels", Union(reel), GUN, 800, 0.0024), o(k, "pelvis", "lines", line, STEEL, 200, 0.002, 0.6), o(k, "thigh_l", "web", thigh, CANVAS, 420, 0.0024, mirror=True)]


def exo_frame():
    """Powered struts from the shoulders to the ankles, a knuckle at every joint."""
    k = "exo_frame"

    def knuckle(p, r=0.036, w=0.034):
        p = np.asarray(p, float)
        return Union([Rod(p - [w * 0.5, 0, 0], p + [w * 0.5, 0, 0], r, 0.004), Rod(p + [w * 0.45, 0, 0], p + [w * 0.5 + 0.008, 0, 0], r * 0.62, 0.003, sides=6), Ring(p + [w * 0.30, 0, 0], (1, 0, 0), r, 0.003)])

    def strut(a, b, r=0.021):
        a, b = np.asarray(a, float), np.asarray(b, float)
        d = norm(b - a)
        L = np.linalg.norm(b - a)
        side_ = np.cross(d, (1, 0, 0))
        return Union([Rod(a, a + d * L * 0.58, r, 0.003, sides=8), Rod(a + d * L * 0.5, b, r * 0.62, 0.002), Rod(a + side_ * r * 1.7 + d * 0.03, a + side_ * r * 1.7 + d * L * 0.86, r * 0.36), Box(a + side_ * r * 0.9 + d * L * 0.55, (r * 1.1, r * 3.0, r * 1.1), 0.002, frame(side_, d))])
    hip = np.array([0.212, 0.985, -0.034])
    kn = np.array([0.212, 0.545, -0.030])
    an = np.array([0.190, 0.115, -0.082])
    up = Union([tube([(0.215, 1.045, -0.060), (0.226, 1.200, -0.115), (0.196, 1.380, -0.170), (0.135, 1.530, -0.145), (0.120, 1.570, -0.050), (0.130, 1.520, 0.050), (0.135, 1.440, 0.124)], 0.0185, flat=(0.8, 1.2), n=26, k=0.004),
                Box((0.128, 1.420, 0.142), (0.062, 0.050, 0.022), 0.005, euler(-20, 30)), Box((0.125, 1.572, -0.045), (0.060, 0.014, 0.100), 0.005)])
    lug = Union([Rod((0.224, 1.190, -0.150), (0.224, 1.190, -0.080), 0.020, 0.003, sides=6), Rod((0.190, 1.390, -0.205), (0.190, 1.390, -0.140), 0.020, 0.003, sides=6)])
    belt = Union([Ring((0, 1.020, -0.026), (0, 1, 0), 0.172, 0.009, 2.6, (1.17, 0.98))]).cut(Box((0, 1.02, 0.17), (0.12, 0.2, 0.1), 0.002)) | knuckle(hip, 0.044, 0.036) | Flip2(knuckle(hip, 0.044, 0.036))
    th = Union([strut(hip + [0.010, -0.040, 0], kn + [0.004, 0.030, 0]), knuckle(kn, 0.036), Ring(HIP + [0.012, -0.200, 0.002], (0, 1, 0), 0.116, 0.005, 4.0, (0.97, 1.04)).both(Half((0.10, 0, 0), (-1, 0, 0)))])
    ca = Union([strut(kn + [-0.002, -0.036, 0], an + [0, 0.020, 0], 0.019), knuckle(an, 0.027, 0.028), Ring(KNE + [0, -0.220, -0.016], (0, 1, 0), 0.096, 0.005, 3.6).both(Half((0.10, 0, 0), (-1, 0, 0)))])
    pad = Union([Box(HIP + [0.108, -0.200, 0.002], (0.020, 0.085, 0.090), 0.007), Box(KNE + [0.082, -0.220, -0.016], (0.018, 0.075, 0.070), 0.006)])
    third = Union([Box((0, 1.020, 0.168), (0.092, 0.080, 0.036), 0.009), Box((0, 1.046, 0.172), (0.096, 0.034, 0.038), 0.007), Box((0, 1.024, 0.192), (0.022, 0.030, 0.007), 0.002)])      # the extra pocket
    lm = lambda p: Rod(np.asarray(p) + [0.019, 0, 0], np.asarray(p) + [0.0285, 0, 0], 0.0095, 0.001)
    paint = M.painted("4d5358", 0.8, primer="2c2a28", dust=0.2)
    o = part
    return [o(k, "spine_03", "yoke", up.mirror(), paint, 1500), o(k, "spine_03", "lugs", lug.mirror(), STEEL, 400), o(k, "pelvis", "belt", belt, paint, 1300), o(k, "pelvis", "pocket", third, CANVAS, 340, detail=S.weave),
            o(k, "thigh_l", "strut", th, paint, 1100, mirror=True), o(k, "calf_l", "strut", ca, paint, 900, mirror=True), o(k, "thigh_l", "pad", pad.both(Half((0, 0.55, 0), (0, -1, 0))), RUBBER, 120, mirror=True),
            o(k, "calf_l", "pad", pad.both(Half((0, 0.55, 0), (0, 1, 0))), RUBBER, 120, mirror=True), o(k, "pelvis", "lamp", lm(hip).mirror(), LIGHT, 80, 0.002), o(k, "thigh_l", "lamp", lm(kn), LIGHT, 40, 0.002, mirror=True)]


def Flip2(n):
    from sdf import Flip
    return Flip(n)


def hazard_liner():
    """Sealed orange over-gear: a storm collar, a taped yoke, gauntlet cuffs and gaiters."""
    k = "hazard_liner"
    fold = lambda P: S.drape(P, 13, (1, 0.5, 1), 0.007, 3)
    yoke = torso(0.020).both(Box((0, 1.415, 0), (0.6, 0.170, 0.6), 0.02), 0.02).cut(Union([Ball((s * 0.246, 1.42, -0.05), (0.082, 0.110, 0.105)) for s in (1, -1)]), 0.015).cut(Ball((0, 1.62, 0.0), (0.105, 0.15, 0.115)), 0.01)
    col = Union([Ring((0, 1.535, -0.020), norm((0, 1, 0.25)), 0.122, 0.024, 1.4, (1.14, 1.02)), Ring((0, 1.575, -0.012), norm((0, 1, 0.25)), 0.118, 0.018, 1.5, (1.12, 1.02))], 0.012)
    bib = torso(0.019).both(Plate([(-0.066, 0.10), (0.066, 0.10), (0.060, -0.09), (0.030, -0.125), (-0.030, -0.125), (-0.060, -0.09)], 0.5, (0, 1.275, 0.15)), 0.004).cut(torso(0.0))
    cloth = Union([yoke, (col, 0.02), (bib, 0.02)]).disp(fold, 0.008)
    zipc = Union([torso(0.029).both(Box((0.0, 1.32, 0.15), (0.012, 0.30, 0.3), 0.001)).cut(torso(0.016)), Box(on_chest(0, 1.455, 0.034)[0], (0.022, 0.030, 0.010), 0.003, facing(on_chest(0, 1.455)[1]))])
    tape = torso(0.0225).shell(0, 0.003).both(Union([Box((0, 1.345, 0), (0.6, 0.026, 0.6), 0.001)]))
    cuff = lambda c, r0, r1, L, ax, sq: Union([Cone(np.asarray(c) - np.asarray(ax) * L / 2, np.asarray(c) + np.asarray(ax) * L / 2, r0, r1, sq), (Ring(np.asarray(c) - np.asarray(ax) * L / 2, ax, r0 * 0.99, 0.008, 1, sq), 0.006), (Ring(np.asarray(c) + np.asarray(ax) * L / 2, ax, r1 * 0.99, 0.008, 1, sq), 0.006)])
    wr = WRI + [-0.075, 0, 0]
    cw = cuff(wr, 0.070, 0.063, 0.095, np.array([1.0, 0, 0]), (1, 1)).both(Box(wr, (0.112, 0.3, 0.3), 0.006), 0.004).disp(fold, 0.008)
    g = KNE + [0, -0.250, -0.030]
    cg = cuff(g, 0.104, 0.092, 0.170, np.array([0.0, -1, 0]), (1, 1)).both(Box(g, (0.4, 0.190, 0.4), 0.006), 0.004).disp(fold, 0.008)
    tw = Union([Ring(wr, (1, 0, 0), 0.0690, 0.0030, 4.0)])
    tg = Union([Ring(g + [0, 0.02, 0], (0, 1, 0), 0.1010, 0.0030, 5.0)])

    def chev(c):
        P = c.P
        s = smooth(-0.1, 0.1, np.sin((P[:, 0] + P[:, 1] + P[:, 2]) * 210))
        c.col = mix(np.tile(M.rgb("1d1d1c"), (len(P), 1)).astype(F), M.rgb("d8d2c0"), s)
        c.rough[:] = 0.45
        M.finish(c, 0.15)

    def suit(c):
        n = fbm(c.P, 14, 4)
        c.col = (M.rgb("84481a") * (0.72 + 0.5 * n)[:, None]).astype(F)
        c.col = mix(c.col, M.rgb("c48a4c"), c.edge * 0.5)
        c.rough = (0.45 + 0.25 * n).astype(F)
        M.finish(c, 0.3, dirt=0.9)
    o = part
    return [o(k, "spine_03", "suit", cloth, suit, 2200, 0.0036), o(k, "spine_03", "zip", zipc, GUN, 260, 0.002), o(k, "spine_03", "tape", tape, chev, 800, 0.0022, 0.9), o(k, "lowerarm_l", "cuff", cw, suit, 460, mirror=True), o(k, "lowerarm_l", "tape", tw, chev, 260, 0.0022, 0.9, mirror=True),
            o(k, "calf_l", "gaiter", cg, suit, 600, mirror=True), o(k, "calf_l", "tape", tg, chev, 260, 0.0022, 0.9, mirror=True)]


def char(base="2b2421", ash="6b645c", burn=0.35, line=30, crack=1.0, heat=None):
    """Something that has been on fire: black, ash on the ridges, a dull heat left in the cracks."""
    def f(c):
        P = c.P
        n = fbm(P, 20, 4)
        c.col = (M.rgb(base) * (0.6 + 0.8 * n)[:, None]).astype(F)
        c.col = mix(c.col, M.rgb(ash), smooth(0.2, 0.8, c.edge * (0.5 + n)) * 0.6 + smooth(0.62, 0.8, fbm(P, 33, 3, off=4)) * 0.3)
        d1, d2, _ = cells(P + (fbm(P, 24, 2, off=9)[:, None] - 0.5) * F(0.02), line)
        cr = smooth(0.075, 0.01, d2 - d1)
        c.col = mix(c.col, M.rgb("120d0b"), cr * 0.8 * crack)
        hot = cr * smooth(0.42, 0.62, fbm(P, 8, 3, off=14)) if heat is None else heat(P)
        c.col = mix(c.col, M.rgb("d8641c"), hot * 0.8)
        c.glow[:, 2] = hot * burn
        c.rough[:] = 0.85
        M.finish(c, 0.0)
    return f


def flame_coat():
    """A fire crew's coat, worn until the hide went black: apron, high collar and split skirts."""
    k = "flame_coat"
    fold = lambda P: S.drape(P, 9, (1, 0.35, 1), 0.013, 6)
    chest = torso(0.020).both(Box((0, 1.295, 0), (0.6, 0.36, 0.6), 0.02), 0.02).cut(Union([Ball((s * 0.236, 1.445, -0.05), (0.090, 0.135, 0.115)) for s in (1, -1)]), 0.015).cut(Ball((0, 1.615, 0.03), (0.105, 0.15, 0.13)), 0.01)
    lap = torso(0.028).both(Box((0.05, 1.28, 0.16), (0.10, 0.36, 0.3), 0.004, euler(0, 0, -5)), 0.004).cut(torso(0.01))
    col = Ring((0, 1.560, -0.030), norm((0, 1, 0.30)), 0.120, 0.012, 4.4, (1.12, 1.04)).cut(Box((0, 1.58, 0.13), (0.10, 0.3, 0.12), 0.02), 0.01)
    coat = Union([chest, lap, (col, 0.02)]).disp(fold, 0.014)
    bk = []
    for i in range(4):
        c, n = on_chest(0.012 - i * 0.006, 1.42 - i * 0.075, 0.034)
        T = facing(n)
        bk += [Box(c, (0.075, 0.014, 0.006), 0.002, T), buckle(c + T @ np.array([-0.028, 0, 0.003]), T, 0.030, 0.026)]
    # skirts: the front hangs on the thighs so that it moves with them, the tail on the hips

    def ragged(x, y0, z, w, L, a, off, bx):
        n = 7
        poly = [(-w / 2, 0.0), (w / 2, 0.0), (w / 2 * 1.12, -L * 0.75)] + [(w / 2 * 1.12 * (1 - 2 * i / n), -L * (0.90 + 0.12 * math.sin(i * 2.4 + off))) for i in range(n + 1)] + [(-w / 2 * 1.12, -L * 0.75)]
        return Plate(poly, 0.013, (x, y0, z), a, e=0.004, bend_x=bx).disp(lambda P: S.drape(P, 11, (1, 0.12, 1), 0.016, off), 0.014)
    fr = ragged(0.120, 0.985, 0.118, 0.165, 0.46, euler(-5, 26), 1.0, 0.15)
    tail = Union([ragged(s * 0.088, 1.030, -0.178, 0.185, 0.56, euler(-6, 180 - s * 20), 2.0 + s, 0.20) for s in (1, -1)])
    belt = Union([Ring((0, 1.030, -0.026), (0, 1, 0), 0.170, 0.007, 4.0, (1.17, 0.98)), Box((0, 1.030, 0.146), (0.064, 0.058, 0.012), 0.004)])

    def smoulder(P):        # only the torn hem is still alight
        lim = 0.60 + (fbm(P, 16, 3, off=5) - 0.5) * 0.26
        return smooth(lim, lim - 0.05, P[:, 1]) * smooth(0.90, 0.97, ridge(P, 26, 2, off=3))
    hide = char("30271f", "75685a", 0.4, 34, 0.35, smoulder)
    o = part
    return [o(k, "spine_03", "coat", coat, hide, 2300, 0.0036), o(k, "spine_03", "clasps", Union(bk), GUN, 700, 0.0019, 0.9), o(k, "thigh_l", "skirt", fr, hide, 700, 0.0036, mirror=True), o(k, "pelvis", "tail", tail, hide, 1100, 0.0036), o(k, "pelvis", "belt", belt, M.leather("2a2019", dust=0.15), 400)]


def ember_plating():
    """Slabs of slag that never went out."""
    k = "ember_plating"

    def slab(c, T, w, h, d, s):
        rng = np.random.default_rng(s)
        pts = []
        for a in np.linspace(0, 2 * math.pi, 8)[:-1]:
            r = 0.5 * rng.uniform(0.86, 1.10)
            pts.append((math.cos(a) * w * r, math.sin(a) * h * r))
        return Plate(pts, d, c, T, e=0.006, ch=0.012).disp(lambda P: (fbm(P, 42, 3, off=s) - 0.5) * 0.014 - smooth(0.05, 0.0, (lambda d: d[1] - d[0])(cells(P + (fbm(P, 24, 2, off=9)[:, None] - 0.5) * F(0.02), 30))) * 0.004, 0.01)
    ch = []
    for i, (x, y, w, h) in enumerate([(-0.070, 1.400, 0.150, 0.110), (0.072, 1.395, 0.145, 0.120), (-0.098, 1.295, 0.125, 0.125), (0.020, 1.300, 0.150, 0.125), (0.130, 1.290, 0.105, 0.120), (-0.040, 1.205, 0.140, 0.095), (0.085, 1.200, 0.130, 0.095)]):
        c, n = on_chest(x, y, 0.014 + 0.006 * (i % 3))
        ch.append(slab(c, facing(n) @ euler(0, 0, i * 37), w * 1.16, h * 1.16, 0.036, i))
    a = SHO + [0.03, 0.090, 0]
    sh = [slab(a + [0.0, 0.004, -0.020], facing((0.2, 1, -0.2), (1, 0, 0)), 0.15, 0.16, 0.034, 11), slab(a + [0.075, -0.018, 0.012], facing((0.5, 1, 0.3), (1, 0, 0)), 0.12, 0.13, 0.030, 12), slab(a + [-0.045, -0.002, 0.045], facing((-0.1, 1, 0.7), (1, 0, 0)), 0.10, 0.10, 0.026, 13)]
    g = KNE + [0, -0.17, 0.090]
    sn = [slab(g + [0, 0.055, 0], facing((0.1, 0.1, 1)), 0.135, 0.130, 0.030, 21), slab(g + [0.004, -0.045, -0.006], facing((-0.1, -0.05, 1)), 0.120, 0.140, 0.028, 22)]
    chain = []
    for s in (1, -1):
        pts = curve([on_chest(s * 0.090, 1.440, 0.020)[0], (s * 0.112, 1.535, 0.040), (s * 0.112, 1.560, -0.040), (s * 0.110, 1.50, -0.140)], 11)
        for i, p in enumerate(pts[:-1]):
            d = pts[i + 1] - p
            chain.append(Ring((p + pts[i + 1]) / 2, frame(d, (0, 0, 1) if i % 2 else (1, 0, 0.2))[:, 2], 0.0095, 0.0032, 1, (1.0, 1.0)))
    hot = char("332b28", "8a7f74", 0.55, 30)
    o = part
    return [o(k, "spine_03", "slabs", Union(ch, 0.004), hot, 2300, 0.0032), o(k, "spine_03", "chain", Union(chain), GUN, 1300, 0.0018, 0.6), o(k, "upperarm_l", "slabs", Union(sh, 0.004), hot, 900, 0.0032, mirror=True), o(k, "calf_l", "slabs", Union(sn, 0.004), hot, 600, 0.0032, mirror=True),
            o(k, "calf_l", "strap", Union([Ring(KNE + [0, -0.115, -0.010], (0, 1, 0), 0.083, 0.003, 3.0), Ring(KNE + [0, -0.225, -0.020], (0, 1, 0), 0.082, 0.003, 3.0)]), GUN, 260, 0.0022, 0.6, mirror=True)]


def hair_trigger():
    """Eyes on a chest band and a wire down the arm to the trigger finger."""
    k = "hair_trigger"
    band = Union([torso(0.012).shell(0, 0.007).both(Box((0, 1.335, 0), (0.6, 0.050, 0.6), 0.002)), strap([(-0.120, 1.500), (-0.090, 1.34)], 0.030, 0.012), strap([(0.120, 1.500), (0.090, 1.34)], 0.030, 0.012)])
    eyes, gl, hood = [], [], []
    for x, r in ((-0.100, 0.021), (0.0, 0.027), (0.100, 0.021)):
        c, n = on_chest(x, 1.335, 0.018)
        T = facing(n)
        eyes += [Box(c + n * 0.006, (r * 2.9, r * 2.7, 0.018), 0.005, T, ch=0.006), Rod(c, c + n * 0.032, r, 0.003).cut(Rod(c + n * 0.024, c + n * 0.05, r * 0.80, 0.001))]
        eyes += bolts(c + n * 0.014, T, [(r * 1.15, r * 1.05), (-r * 1.15, r * 1.05), (r * 1.15, -r * 1.05), (-r * 1.15, -r * 1.05)], 0.0028, 0.003)
        gl.append(Ball(c + n * 0.021, (r * 0.80, r * 0.80, r * 0.40), T))
    box = Union([Box(ELB * R + [-0.105, 0.058, 0.0], (0.105, 0.030, 0.062), 0.006, ch=0.006), Box(ELB * R + [-0.105, 0.076, 0.0], (0.060, 0.010, 0.036), 0.002)])
    box = box.cut(Union([Box(ELB * R + [-0.075 - i * 0.012, 0.076, 0.022], (0.005, 0.02, 0.018), 0.001) for i in range(5)]))
    st = Union([Ring(ELB * R + [-0.070, 0, 0], (1, 0, 0), 0.0600, 0.003, 3), Ring(ELB * R + [-0.140, 0, 0], (1, 0, 0), 0.0560, 0.003, 3)])
    w = WRI * R
    rod = Union([Rod(w + [0.090, 0.056, 0.012], w + [0.010, 0.046, 0.026], 0.0055), Rod(w + [0.115, 0.058, 0.010], w + [0.075, 0.054, 0.014], 0.010, 0.002, sides=6)])
    cab = tube([on_chest(-0.128, 1.335, 0.024)[0], (-0.190, 1.390, 0.085), (-0.205, 1.470, 0.045), (-0.170, 1.545, 0.0)], 0.0055, n=16)
    ant = Union([Rod((0.125, 1.500, 0.070), (0.128, 1.560, 0.060), 0.009, 0.002), Rod((0.128, 1.555, 0.060), (0.134, 1.690, 0.040), 0.0032), Ball((0.134, 1.690, 0.040), 0.006)])
    o = part
    return [o(k, "spine_03", "band", band, WEB, 1300, 0.0024), o(k, "spine_03", "eyes", Union(eyes), DARK, 1200, 0.0022, 1.2), o(k, "spine_03", "glass", Union(gl), M.glowing("5a3018", 2, 0.22, 0.08), 240, 0.002, 0.7), o(k, "spine_03", "cable", cab, RUBBER, 260, 0.0022, 0.7), o(k, "spine_03", "antenna", ant, GUN, 200, 0.002, 0.7),
            o(k, "lowerarm_r", "box", box, DARK, 500, 0.0022, 1.2), o(k, "lowerarm_r", "rod", rod, STEEL, 260, 0.002), o(k, "lowerarm_r", "strap", st, WEB, 260, 0.0022, 0.7), o(k, "lowerarm_r", "lamp", Box(ELB * R + [-0.128, 0.075, 0.0], (0.012, 0.008, 0.024), 0.001), LIGHT, 40, 0.0016)]


def steady_hands():
    """A camera crew's trick: a sprung arm brace and a gyro that hold the gun still."""
    k = "steady_hands"
    sh, el, wr = SHO * R, ELB * R, WRI * R
    vest = Union([torso(0.012).shell(0, 0.010).both(Box((-0.090, 1.360, 0.16), (0.130, 0.150, 0.3), 0.010), 0.004), strap([(0.150, 1.190), (-0.140, 1.440)], 0.030, 0.012), strap([(-0.09, 1.52), (-0.09, 1.36)], 0.034, 0.013)])
    c, n = on_chest(-0.105, 1.375, 0.024)
    T = facing(n)
    mount = Union([Rod(c, c + n * 0.030, 0.030, 0.004), Box(c + n * 0.008, (0.078, 0.088, 0.012), 0.004, T), Ring(c + n * 0.030, n, 0.024, 0.005)] + bolts(c + n * 0.013, T, [(0.03, 0.035), (-0.03, 0.035), (0.03, -0.035), (-0.03, -0.035)]))

    def arm(a, b, r=0.0065):
        a, b = np.asarray(a, float), np.asarray(b, float)
        ks = [Rod(a + [0, 0, z], b + [0, 0, z], r, 0.0015) for z in (-0.024, 0.024)]
        return ks

    def spring(a, b, r=0.0125, turns=11):
        a, b = np.asarray(a, float), np.asarray(b, float)
        T_ = frame(b - a)
        pts = [a + (b - a) * u + T_ @ np.array([math.cos(u * turns * 6.283) * r, 0, math.sin(u * turns * 6.283) * r]) for u in np.linspace(0, 1, turns * 8)]
        return tube(pts, 0.0026)
    y = 0.092
    up = Union(arm(sh + [-0.060, y, 0], el + [0.030, y - 0.012, 0]) + [Box(sh + [-0.060, y, 0], (0.026, 0.024, 0.066), 0.005), Ring(sh + [-0.095, 0.004, 0], (1, 0, 0), 0.080, 0.004, 4.5), Ring(sh + [-0.185, 0.0, 0], (1, 0, 0), 0.068, 0.004, 4.0)])
    j = el + [0.0, y - 0.018, 0]
    joint = Union([Rod(j + [0, 0, -0.040], j + [0, 0, 0.040], 0.024, 0.004), Rod(j + [0, 0, 0.038], j + [0, 0, 0.046], 0.014, 0.002, sides=6), Rod(j + [0, 0, -0.046], j + [0, 0, -0.038], 0.014, 0.002, sides=6)])
    g = el + [-0.120, 0.090, 0]
    lo = Union(arm(j + [-0.02, -0.004, 0], wr + [0.050, 0.066, 0], 0.006) + [Ring(el + [-0.060, 0, 0], (1, 0, 0), 0.0620, 0.004, 4.0), Ring(wr + [0.055, 0, 0], (1, 0, 0), 0.0520, 0.004, 4.0), Box(wr + [0.050, 0.062, 0], (0.024, 0.022, 0.060), 0.004)])
    gy = Union([Ring(g, (0, 1, 0), 0.044, 0.0055), Ring(g, norm((0.5, 0.35, 1)), 0.036, 0.0040), Rod(g + [0, -0.048, 0], g + [0, 0.0, 0], 0.005)])
    rotor = Union([Rod(g - norm((1, 0.6, 0.2)) * 0.009, g + norm((1, 0.6, 0.2)) * 0.009, 0.026, 0.004), Rod(g - norm((1, 0.6, 0.2)) * 0.034, g + norm((1, 0.6, 0.2)) * 0.034, 0.0045)])
    paint = M.painted("5b5f5f", 0.7, primer="2c2a28", dust=0.15)
    o = part
    return [o(k, "spine_03", "vest", vest, WEB, 900, 0.0026), o(k, "spine_03", "mount", mount, DARK, 600, 0.0024), o(k, "upperarm_r", "brace", up, paint, 1000, 0.0024), o(k, "upperarm_r", "spring", spring(sh + [-0.075, y - 0.002, 0], el + [0.040, y - 0.012, 0]), STEEL, 1100, 0.0016, 0.6),
            o(k, "lowerarm_r", "brace", Union([lo, joint]), paint, 1100, 0.0024), o(k, "lowerarm_r", "gyro", gy, STEEL, 900, 0.0020, 0.9), o(k, "lowerarm_r", "rotor", rotor, M.metal("a07b3c", 0.3, edge="e0c080", dust=0), 300, 0.0020), o(k, "lowerarm_r", "lamp", Rod(j + [0, 0, 0.045], j + [0, 0, 0.049], 0.007, 0.001), LIGHT, 40, 0.0016)]


# --- head -------------------------------------------------------------------------------------

def targeting_optic():
    """A gunsight bolted where the right eye was."""
    k = "targeting_optic"
    a = HEAD + [-0.045, 0.012, 0.118]
    d = norm((-0.06, -0.02, 1))
    T = facing(d)
    b = Union([Rod(a - d * 0.02, a + d * 0.055, 0.029, 0.004), Rod(a + d * 0.045, a + d * 0.088, 0.036, 0.004, 0.039), Ring(a + d * 0.030, d, 0.030, 0.0035, 1.8), Ring(a + d * 0.075, d, 0.0385, 0.003)]).cut(Rod(a + d * 0.070, a + d * 0.12, 0.031, 0.001))
    for i in range(10):
        t = i * math.pi / 5
        b = b.cut(Rod(a + d * 0.046 + T @ np.array([math.cos(t) * 0.038, math.sin(t) * 0.038, 0]), a + d * 0.068 + T @ np.array([math.cos(t) * 0.039, math.sin(t) * 0.039, 0]), 0.0032))
    rf = Union([Box(a + [-0.046, 0.034, -0.005], (0.030, 0.026, 0.085), 0.004, T, ch=0.004), Rod(a + [-0.046, 0.034, 0.036], a + [-0.048, 0.033, 0.048], 0.0105, 0.002)])      # rangefinder
    tb = Union([Box(HEAD + [-0.150, 0.026, -0.010], (0.030, 0.062, 0.108), 0.007, euler(0, 0, -4), ch=0.008), Box(HEAD + [-0.137, 0.045, 0.062], (0.022, 0.026, 0.085), 0.005, euler(0, 26, 0)), Rod(HEAD + [-0.146, 0.05, -0.04], HEAD + [-0.150, 0.215, -0.062], 0.0036, 0.001, 0.0022), Rod(HEAD + [-0.146, 0.05, -0.04], HEAD + [-0.147, 0.085, -0.045], 0.008, 0.002)])
    tb = tb.cut(Union([Box(HEAD + [-0.166, 0.040 - i * 0.012, -0.012], (0.012, 0.005, 0.066), 0.001) for i in range(3)]))
    cab = Union([tube([HEAD + [-0.150, 0.000, 0.040], HEAD + [-0.160, -0.030, 0.090], a + [-0.034, -0.022, 0.010]], 0.0052, n=10), tube([HEAD + [-0.152, -0.004, -0.050], HEAD + [-0.150, -0.080, -0.085], (-0.110, 1.560, -0.120)], 0.0060, n=10)])
    ln = Union([Ball(a + d * 0.062, (0.031, 0.031, 0.014), T)])
    o = part
    return [o(k, "Head", "barrel", b, STEEL, 1100, 0.0019, 1.4), o(k, "Head", "finder", Union([rf, tb]), M.painted("aab0ae", 0.7, steel="4a4d4e", primer=None, dust=0.1), 900, 0.0021, 1.3), o(k, "Head", "cable", cab, RUBBER, 340, 0.002, 0.7), o(k, "Head", "lens", ln, M.glowing("a0a09c", 0, 0.9, 0.08), 160, 0.0018), o(k, "Head", "eye", Rod(a + [-0.047, 0.0335, 0.045], a + [-0.048, 0.033, 0.050], 0.0085, 0.001), LAMP, 40, 0.0014)]


def headhunter():
    """Four night eyes raised on the brow, a notch filed in the bracket for each one brought in."""
    k = "headhunter"
    c = HEAD + [0, 0.088, 0.148]
    T = euler(-6)
    k1, gl = [], []
    for x, y0 in ((-0.082, 0.004), (-0.030, 0.0), (0.030, 0.0), (0.082, 0.004)):
        d = norm((x * 2.6, -0.06, 1))
        p = c + [x, y0, -0.012 if abs(x) > 0.05 else 0.004]
        r = 0.0235 if abs(x) < 0.05 else 0.0205
        k1 += [Rod(p - d * 0.018, p + d * 0.052, r, 0.004), Rod(p + d * 0.040, p + d * 0.062, r * 1.15, 0.003).cut(Rod(p + d * 0.054, p + d * 0.08, r * 0.92, 0.001)), Ring(p + d * 0.018, d, r, 0.0028)]
        gl.append(Ball(p + d * 0.051, (r * 0.94, r * 0.94, 0.009), facing(d)))
    br = Union([Plate([(-0.072, -0.012), (0.072, -0.012), (0.056, 0.030), (0.018, 0.044), (-0.018, 0.044), (-0.056, 0.030)], 0.012, c + [0, 0.014, -0.018], T, e=0.003, bend_x=0.14, ch=0.004), Box(c + [0, 0.052, -0.034], (0.030, 0.052, 0.018), 0.004, euler(-34)), Box(c + [0, 0.028, 0.0], (0.040, 0.014, 0.036), 0.003)])
    for i in range(7):
        br = br.cut(Box(c + [-0.045 + i * 0.015, 0.044 - abs(i - 3) * 0.005, -0.012], (0.0035, 0.016, 0.03), 0.0005))
    band = Union([Ring(HEAD + [0, 0.060, -0.010], norm((0, 1, 0.04)), 0.124, 0.0040, 3.4, (0.98, 1.14))])
    bat = Union([Box(HEAD + [0, 0.040, -0.172], (0.082, 0.056, 0.034), 0.006, euler(8), ch=0.006), Rod(HEAD + [0.024, 0.040, -0.186], HEAD + [0.024, 0.042, -0.194], 0.009, 0.001, sides=6)])
    ears = []
    for s in (1, -1):       # teeth on a cord
        for i in range(4):
            q = HEAD + [s * (0.128 - i * 0.004), 0.040 - i * 0.004, 0.030 - i * 0.026]
            ears.append(Cone(q, q + [s * 0.012, -0.034 - (i % 2) * 0.008, 0.004], 0.0065, 0.0016))
    o = part
    return [o(k, "Head", "tubes", Union(k1), DARK, 1700, 0.0021, 1.2), o(k, "Head", "bracket", Union([br, bat]), M.painted("5c6156", 0.8, primer="2b2926", dust=0.1), 800, 0.0021, 1.2), o(k, "Head", "band", band, WEB, 500, 0.0024, 0.8), o(k, "Head", "teeth", Union(ears), M.bone(dust=0.1), 380, 0.0018, 0.8), o(k, "Head", "lens", Union(gl), LIGHT, 280, 0.0019)]


def bounty_ledger():
    """Tags off the last ones on a chain, and a scanner at the temple to read the next."""
    k = "bounty_ledger"
    pts = curve([(-0.098, 1.535, 0.030), (-0.095, 1.460, 0.118), (-0.055, 1.385, 0.182), (0, 1.352, 0.194), (0.055, 1.385, 0.182), (0.095, 1.460, 0.118), (0.098, 1.535, 0.030)], 44)
    ch = []
    for i in range(len(pts) - 1):
        d = pts[i + 1] - pts[i]
        ch.append(Ball((pts[i] + pts[i + 1]) / 2, 0.0048))
        ch.append(Cone(pts[i], pts[i + 1], 0.0018))
    tags = []
    for i, u in enumerate((14, 17, 20, 22, 24, 27, 30)):
        p = np.array(pts[u])
        tl = euler(4 + 5 * (i % 3), (i - 3) * 9, (i - 3) * 7 + (4 if i % 2 else -3))
        L = 0.052 + 0.006 * (i % 2)
        c = p + tl @ np.array([0, -L * 0.62, 0.008 + 0.003 * (i % 2)])
        t = Plate(rect(0.029, L, 0.008), 0.0040, c, tl, e=0.0012, rc=0.002).cut(Rod(c + tl @ np.array([0, L * 0.38, -0.01]), c + tl @ np.array([0, L * 0.38, 0.01]), 0.0032))
        for j in range(3):
            t = t.cut(Box(c + tl @ np.array([0, 0.008 - j * 0.011, 0.0028]), (0.019, 0.0028, 0.003), 0.0005, tl))
        tags.append(t)
    h = HEAD + [0.148, 0.010, 0.030]
    sc = Union([Box(h, (0.028, 0.060, 0.086), 0.006, euler(0, -8), ch=0.007), Box(h + [-0.012, 0.030, -0.040], (0.030, 0.022, 0.060), 0.004), Rod(h + [0.002, 0.004, 0.036], h + [-0.004, 0.004, 0.070], 0.015, 0.003), Rod(h + [-0.006, -0.02, 0.040], h + [-0.040, -0.052, 0.110], 0.0042)])
    sc = sc.cut(Box(h + [0.015, 0.0, -0.008], (0.006, 0.038, 0.050), 0.001, euler(0, -8)))
    scr = Box(h + [0.012, 0.0, -0.008], (0.004, 0.036, 0.048), 0.001, euler(0, -8))
    gl = Rod(h + [-0.004, 0.004, 0.068], h + [-0.0045, 0.004, 0.0715], 0.0115, 0.001)
    o = part
    return [o(k, "spine_03", "chain", Union(ch), STEEL, 1100, 0.0016, 0.5), o(k, "spine_03", "tags", Union(tags), M.metal("8d8f8b", 0.4, edge="d8d6cc", dust=0.1), 900, 0.0014, 1.3), o(k, "Head", "scanner", sc, DARK, 700, 0.0021, 1.3), o(k, "Head", "screen", scr, LIGHT, 60, 0.0016), o(k, "Head", "lens", gl, LAMP, 50, 0.0016)]


def kill_chain():
    """A belt of spent brass round the helmet, one for every time it kept going."""
    k = "kill_chain"
    n = norm((0, 1, 0.16))
    T = frame(n)
    c = HEAD + [0, 0.052, -0.010]
    br, lk, tip = [], [], []
    N = 34
    for i in range(N):
        a = 2 * math.pi * i / N
        o_ = T @ np.array([math.sin(a) * 0.138, 0, math.cos(a) * 0.156])
        p = c + o_
        e = norm(T @ np.array([math.sin(a) * 1.13, 0, math.cos(a)]))
        up = norm(n + e * -0.16)
        L = 0.050
        br.append(Rod(p - up * L * 0.5, p + up * L * 0.22, 0.0082, 0.0015) | Rod(p + up * L * 0.20, p + up * L * 0.42, 0.0078, 0.001, 0.0056) | Ring(p - up * L * 0.44, up, 0.0078, 0.0014))
        if i % 5 != 2:       # some still have the round in them
            continue
        tip.append(Cone(p + up * L * 0.40, p + up * L * 0.74, 0.0052, 0.0014))
    band = Union([Ring(c + n * dy, n, 0.1395, 0.0030, 2.6, (1.05, 1.18)) for dy in (-0.012, 0.010)])
    tail = []
    for i in range(6):      # the loose end, down past the ear
        p = HEAD + [0.150 + 0.003 * i, 0.030 - i * 0.021, -0.030 - 0.004 * i]
        d = norm((0.1, 0.12 * (i % 2), 1))
        tail.append(Rod(p - d * 0.024, p + d * 0.012, 0.0080, 0.0015) | Rod(p + d * 0.011, p + d * 0.022, 0.0076, 0.001, 0.0056))
    link = tube([HEAD + [0.144 + 0.003 * i, 0.044 - i * 0.021, -0.028 - 0.004 * i] for i in range(7)], 0.0045)
    o = part
    brass = M.metal("9a7432", 0.35, edge="f0d890", m=0.8, dust=0.1)
    return [o(k, "Head", "brass", Union(br + tail), brass, 3000, 0.0020, 0.9), o(k, "Head", "tips", Union(tip), M.metal("8a4a2c", 0.35, edge="e0a080", dust=0), 260, 0.0016, 0.7), o(k, "Head", "links", Union([band, link]), GUN, 700, 0.0021, 0.7)]


# --- off hand ---------------------------------------------------------------------------------

def flash_fry():
    """A burner on the back of the left hand and the bottle that feeds it."""
    k = "flash_fry"
    a = ELB + [0.110, 0.062, 0]
    bot = Union([Rod(a + [-0.062, 0.020, 0], a + [0.048, 0.020, 0], 0.029, 0.010), Rod(a + [0.046, 0.020, 0], a + [0.066, 0.020, 0], 0.012, 0.002), Ring(a + [-0.030, 0.020, 0], (1, 0, 0), 0.0295, 0.003, 2), Ring(a + [0.022, 0.020, 0], (1, 0, 0), 0.0295, 0.003, 2)])
    nz, hot = [], []
    for z in (-0.026, 0.0, 0.026):
        p = np.array([WRI[0] + 0.020, WRI[1] + 0.052, WRI[2] + z])
        nz += [Rod(p - [0.050, 0, 0], p + [0.044, 0, 0], 0.0095, 0.002), Rod(p + [0.030, 0, 0], p + [0.062, 0, 0], 0.012, 0.002, 0.0145).cut(Rod(p + [0.050, 0, 0], p + [0.08, 0, 0], 0.0105, 0.001))]
        hot.append(Rod(p + [0.046, 0, 0], p + [0.051, 0, 0], 0.0104, 0.001))
    man = Union([Box(np.array([WRI[0] - 0.036, WRI[1] + 0.050, WRI[2]]), (0.030, 0.026, 0.086), 0.004, ch=0.004), Rod(a + [0.066, 0.020, 0], (WRI[0] - 0.036, WRI[1] + 0.054, WRI[2]), 0.0075), Ring(a + [0.060, 0.020, 0.020], (0, 0, 1), 0.013, 0.003)])
    hs = Plate([(-0.080, -0.044), (0.060, -0.040), (0.074, 0.0), (0.060, 0.040), (-0.080, 0.044)], 0.007, a + [0.0, -0.008, 0], euler(-90), e=0.002, bend_y=0.058)
    st = Union([Ring(ELB + [0.060, 0, 0], (1, 0, 0), 0.060, 0.0032, 3.4), Ring(ELB + [0.150, 0, 0], (1, 0, 0), 0.055, 0.0032, 3.4)])
    o = part
    return [o(k, "lowerarm_l", "bottle", bot, M.painted("8a3a22", 0.85, primer="2c2420", dust=0.1), 700, 0.0024, 1.1), o(k, "lowerarm_l", "nozzles", Union(nz), M.metal("6a5a50", 0.4, heat=0.9, dust=0), 900, 0.0018, 1.0), o(k, "lowerarm_l", "works", Union([man, hs]), GUN, 700, 0.0022), o(k, "lowerarm_l", "straps", st, WEB, 300, 0.0024, 0.7), o(k, "lowerarm_l", "hot", Union(hot), M.glowing("e07a30", 2, 0.6), 120, 0.0016, 0.6)]


def riot_shield():
    """Colony Security issue: a curved slab with a slit to look through, strapped to the forearm."""
    k = "riot_shield"
    c = np.array([0.560, 1.545, -0.066])
    T = np.stack([(0, 0, -1), (-1, 0, 0), (0, 1, 0)], 1).astype(float)         # x across the arm, y up it (towards the elbow), z out of its back
    P2 = [(-0.170, -0.300), (0.170, -0.300), (0.205, -0.255), (0.205, 0.270), (0.150, 0.345), (-0.150, 0.345), (-0.205, 0.270), (-0.205, -0.255)]
    sl = Plate(P2, 0.016, c, T, e=0.004, bend_x=0.34, ch=0.005)
    win = Plate([(-0.120, -0.034), (0.120, -0.034), (0.130, 0.0), (0.115, 0.034), (-0.115, 0.034), (-0.130, 0.0)], 0.2, c + T @ np.array([0, 0.205, 0]), T, e=0.002, bend_x=0.34)
    sl = sl.cut(win)
    rim = Plate(P2, 0.026, c, T, e=0.005, bend_x=0.34).cut(Plate([(x * 0.90, y * 0.93 + 0.001) for x, y in P2], 0.2, c, T, e=0.002, bend_x=0.34))
    fr = Plate([(-0.140, -0.050), (0.140, -0.050), (0.150, 0.0), (0.132, 0.050), (-0.132, 0.050), (-0.150, 0.0)], 0.028, c + T @ np.array([0, 0.205, 0]), T, e=0.003, bend_x=0.34, ch=0.004).cut(win)
    ribs = [Plate(rect(0.022, 0.330, 0.004), 0.026, c + T @ np.array([x, -0.080, -0.5 * x * x / 0.34]), T @ euler(0, math.degrees(x / 0.34)), e=0.003, ch=0.004) for x in (-0.110, 0.110)]
    boss = Plate([(-0.070, -0.055), (0.070, -0.055), (0.085, 0.0), (0.070, 0.055), (-0.070, 0.055), (-0.085, 0.0)], 0.030, c + T @ np.array([0, -0.060, 0.004]), T, e=0.004, bend_x=0.30, ch=0.010)
    rv = []
    for x in (-0.187, 0.187):
        for y in (-0.22, -0.10, 0.02, 0.14, 0.25):
            t = x / 0.34
            q = c + T @ np.array([math.sin(t) * 0.34, y, math.cos(t) * 0.34 - 0.34])
            nn = T @ np.array([math.sin(t), 0, math.cos(t)])
            rv.append(Rod(q, q + nn * 0.017, 0.007, 0.002))
    glass = Plate([(-0.124, -0.037), (0.124, -0.037), (0.133, 0.0), (0.118, 0.037), (-0.118, 0.037), (-0.133, 0.0)], 0.007, c + T @ np.array([0, 0.205, 0]), T, e=0.002, bend_x=0.34)
    grip = Union([Ring(ELB + [0.060, 0.0, 0], (1, 0, 0), 0.066, 0.004, 4), Ring(ELB + [0.170, 0.0, 0], (1, 0, 0), 0.058, 0.004, 4), Box(ELB + [0.115, 0.068, 0], (0.170, 0.020, 0.052), 0.004)])

    def stencil(cx):
        q = (cx.P - F(c)) @ F(T)
        x, y = q[:, 0], q[:, 1]
        s = smooth(-0.1, 0.1, np.sin((x + y) * 130))
        on = smooth(-0.248, -0.250, y)
        cx.col = mix(cx.col, mix(np.tile(M.rgb("1c1c1b"), (len(x), 1)), M.rgb("b08a34"), s), on * 0.85)
        bar = smooth(0.0045, 0.0035, np.abs(y - 0.105)) * smooth(0.15, 0.148, np.abs(x))
        cx.col = mix(cx.col, M.rgb("b9b4a4"), bar * 0.8)

    def pane(cx):
        cx.col = np.tile(M.rgb("55605e"), (len(cx.P), 1)).astype(F) * (0.7 + 0.5 * fbm(cx.P, 20, 3))[:, None]
        scr = smooth(0.95, 0.99, ridge(cx.P, 30, 1, s=(1, 0.3, 1)))
        cx.col = mix(cx.col, M.rgb("c8d0cc"), scr * 0.6)
        cx.rough[:] = 0.08
        cx.metal[:] = 0.3
        cx.glow[:, 0] = 0.10
    o = part
    return [o(k, "lowerarm_l", "slab", Union([sl] + ribs), M.painted("3c4244", 0.9, primer="2a2522", dust=0.2, stripes=stencil), 1300, 0.0036, 0.9), o(k, "lowerarm_l", "rim", Union([rim, fr, boss] + rv), M.metal("55595a", 0.42, dust=0.2), 1900, 0.0032, 0.9), o(k, "lowerarm_l", "glass", glass, pane, 160, 0.003), o(k, "lowerarm_l", "grip", grip, RUBBER, 340, 0.003, 0.7)]


def retaliation_plate():
    """A punch plate that remembers who hit it."""
    k = "retaliation_plate"
    c = ELB + [0.115, 0.080, 0.0]
    T = euler(-90)
    P2 = [(-0.125, -0.050), (-0.060, -0.082), (0.080, -0.070), (0.150, 0.0), (0.080, 0.070), (-0.060, 0.082), (-0.125, 0.050)]
    pl = Plate(P2, 0.017, c, T, e=0.003, bend_y=0.085, ch=0.007) | Plate([(x * 0.66 - 0.004, y * 0.62) for x, y in P2], 0.016, c + [0, 0.011, 0], T, e=0.003, bend_y=0.085, ch=0.006)
    pl = pl.cut(Rod(c + [-0.010, 0.012, 0], c + [-0.010, 0.04, 0], 0.0235, 0.002))
    sp = []
    for i, (x, z) in enumerate([(-0.090, -0.048), (-0.090, 0.048), (-0.020, -0.066), (-0.020, 0.066), (0.055, -0.052), (0.055, 0.052), (0.105, 0.0)]):
        p = c + [x, -0.010 if z else 0.010, z]
        d = norm((0.25, 1.0, z * 11))
        sp += [Rod(p, p + d * 0.012, 0.0125, 0.002, sides=6), Cone(p + d * 0.010, p + d * 0.046, 0.0085, 0.0012)]
    rg = Union([Ring(c + [-0.010, 0.020, 0], (0, 1, 0), 0.0245, 0.004)] + [Box(c + [-0.010, 0.024, 0], (0.050, 0.004, 0.005), 0.001, euler(0, a)) for a in (45, -45)])
    st = Union([Ring(ELB + [0.050, 0, 0], (1, 0, 0), 0.063, 0.0034, 4), Ring(ELB + [0.165, 0, 0], (1, 0, 0), 0.056, 0.0034, 4)])
    o = part
    return [o(k, "lowerarm_l", "plate", pl, M.painted("6a4038", 0.95, primer="2a201d", dust=0.1), 700, 0.0024, 1.2), o(k, "lowerarm_l", "spikes", Union(sp + [rg]), STEEL, 1100, 0.0018, 0.9), o(k, "lowerarm_l", "strap", st, WEB, 300, 0.0024, 0.7), o(k, "lowerarm_l", "eye", Ball(c + [-0.010, 0.014, 0], (0.022, 0.008, 0.022)), LAMP, 100, 0.0018)]


LOOKS = [kevlar_vest, ballistic_plate, plated_rig, plated_ribs, light_harness, exo_frame, hazard_liner, flame_coat, ember_plating, hair_trigger, steady_hands, targeting_optic, headhunter, bounty_ledger, kill_chain, flash_fry, riot_shield, retaliation_plate]


def parts(only=()):
    return [p for fn in LOOKS if not only or fn.__name__ in only for p in fn()]
