"""What the infection makes of a soldier: one look per mutation (progression/mutation_data.gd), and the
machine and Bloom body parts some of them bring (progression/graft_data.gd).

Modelled in place on the Trooper's body like worn_armour.py. Exposed growths are small, Mutating ones
swell, Critical ones own the silhouette. Teal belongs here and nowhere else a soldier wears; the machine
parts are bare steel lit in the player's colour."""
import math

import numpy as np

import paint as M
import soldier as S
from infected import raw
from sdf import Ball, Box, Cone, F, Flip, Half, Plate, Ring, Rod, Union, cells, curve, euler, fbm, frame, mix, norm, rect, ridge, smooth, tube
from worn_armour import ELB, GUN, HEAD, HIP, KNE, LIGHT, R, SHO, STEEL, WRI, facing, on_chest, part, torso

SIZE = 2048
skeleton = S.skeleton
GROW, SAC, SHARD = M.growth("3a5a50", glow=0.45), M.sac(), M.crystal(0.8)
MEAT, PALE = raw("5e2c28", "240f0e"), M.bone("c2b490", dust=0.05)
ANK = S.ANK


def lump(P):
    return (fbm(P, 60, 2) - 0.4) * 0.008


def mass(items, k=0.014, amt=0.006, fn=lump):
    """Tissue: [(centre, radius)] run together."""
    return Union([(Ball(c, r), k) for c, r in items], k).disp(fn, amt)


def spike(p, d, L, r, bend=(0, 0, 0), n=6):
    """A bone thorn from p along d, curving towards `bend`."""
    p, d, b = np.asarray(p, float), norm(d), np.asarray(bend, float)
    pts = [p - d * r * 0.6 + d * L * u + b * L * u * u for u in np.linspace(0, 1, 5)]
    return tube(pts, [r * 1.1, r * 0.92, r * 0.70, r * 0.42, 0.0010], n=n)


def socket(p, r, d=(0, 1, 0)):
    """The torn collar of flesh a spike comes out of."""
    d = norm(d)
    T = frame(d)
    k = [Ring(np.asarray(p, float), d, r, r * 0.42)]
    for i in range(5):
        a = i * 1.257
        k.append((Ball(np.asarray(p, float) + T @ np.array([math.cos(a) * r, 0, math.sin(a) * r]), r * (0.42 + 0.16 * (i % 2))), r * 0.5))
    return Union(k, r * 0.4)


def vein(pts, r=0.006, rb=0.003, n=12):
    return tube(pts, r, rb, n=n).disp(lambda P: (fbm(P, 70, 2) - 0.5) * 0.004, 0.002)


def laid(pts, out=0.006):
    """(x, y) points on the chest as places in space, laid on the armour."""
    return [on_chest(min(max(x, -0.116), 0.116), y, out)[0] for x, y in pts]


def ooze(c):
    """A vein with light moving in it."""
    n = fbm(c.P, 40, 3)
    c.col = mix(np.tile(M.rgb("12443c"), (len(c.P), 1)).astype(F), M.rgb("7fe6cf"), smooth(0.3, 0.8, n + c.edge * 0.2))
    c.glow[:, 1] = np.clip(0.18 + 0.55 * smooth(0.45, 0.75, n), 0, 1)
    c.rough[:] = 0.25


# --- Exposed: small ---------------------------------------------------------------------------

def spore_sense():
    """Eyes on stalks, one pushed out over each ear of the helmet."""
    k = "spore_sense"
    st, ey, ro = [], [], []
    for s, L, b in ((1, 1.0, 0.0), (-1, 0.82, 0.02)):
        a = HEAD + [s * 0.118, 0.045, -0.050]
        pts = [a, a + np.array([s * 0.060, 0.055, 0.000]) * L, a + np.array([s * 0.066, 0.145, 0.030]) * L, a + np.array([s * (0.036 - b), 0.205, 0.085]) * L]
        st.append(tube(pts, [0.0165, 0.0110, 0.0095, 0.0120], n=14).disp(lambda P: (np.sin(P[:, 1] * 420) * 0.0014 + lump(P) * 0.35).astype(F), 0.004))
        d = norm(pts[3] - pts[2] + np.array([0, -0.05, 0.05]))
        e = pts[3] + d * 0.016
        ey.append(Ball(e, 0.0245))
        T = frame(d)
        for i in range(5):      # the lids
            t = i * 1.257
            q = e + T @ np.array([math.cos(t) * 0.018, -0.004, math.sin(t) * 0.018])
            st.append(tube([pts[3], q, e + d * 0.018 + T @ np.array([math.cos(t) * 0.026, 0, math.sin(t) * 0.026])], [0.0085, 0.0085, 0.0014], n=6))
        ro.append(socket(a, 0.022, (s, 0.5, 0)))
        ro += [vein([a, a + [s * 0.006, 0.030, 0.045], a + [-s * 0.012, 0.038, 0.090]], 0.0060), vein([a, a + [s * 0.004, -0.030, -0.030], a + [-s * 0.012, -0.060, -0.060]], 0.0060)]

    def eye(c):
        SAC(c)
        for s, L, b in ((1, 1.0, 0.0), (-1, 0.82, 0.02)):
            a = HEAD + [s * 0.118, 0.045, -0.050] + np.array([s * (0.036 - b), 0.205, 0.085]) * L
            f = norm((-s * 0.25, 0.05, 1))
            q = c.P - F(a)
            on = smooth(0.80, 0.90, (q @ F(f)) / (np.linalg.norm(q, axis=1) + 1e-6)) * (np.linalg.norm(q, axis=1) < 0.06)
            c.col = mix(c.col, M.rgb("06100e"), on)
            c.glow[:, 1] *= 1 - on
    o = part
    return [o(k, "Head", "stalks", Union(st), MEAT, 1300, 0.0022), o(k, "Head", "roots", Union(ro, 0.006), GROW, 700, 0.0026, 0.8), o(k, "Head", "eyes", Union(ey), eye, 300, 0.0024, 1.1)]


def barbed_hide():
    """Thorns, standing in rows where the uniform used to be."""
    k = "barbed_hide"
    sh, ss = [], []
    for i in range(3):
        for j in range(2):
            p = SHO + [0.000 + i * 0.056, 0.094 - i * 0.006, -0.034 + j * 0.066]
            d = norm((0.35 + 0.18 * i, 1, (j - 0.5) * 0.9))
            sh.append(spike(p, d, 0.120 - 0.018 * i + 0.012 * j, 0.0120, (0.25, 0, -0.10)))
            ss.append(socket(p, 0.0135, d))
    ss.append(mass([(SHO + [x, 0.078, z], 0.020) for x, z in ((0.0, -0.03), (0.03, 0.0), (0.05, 0.03), (0.09, -0.02), (0.11, 0.03), (0.0, 0.03))], 0.02))
    fa, fs = [], []
    for i in range(4):
        p = ELB + [0.045 + i * 0.044, 0.050, 0.012 * (-1) ** i]
        d = norm((-0.35, 1, 0.3 * (-1) ** i))
        fa.append(spike(p, d, 0.085 - 0.010 * i, 0.0095, (-0.25, 0, 0)))
        fs.append(socket(p, 0.0105, d))
    fs.append(tube([ELB + [0.02, 0.046, 0], ELB + [0.10, 0.050, 0.004], ELB + [0.19, 0.044, 0]], [0.012, 0.018, 0.010], n=8).disp(lump, 0.005))
    bk, bs = [], []
    for s in (1, -1):
        for i in range(3):
            p = np.array([s * (0.168 + 0.006 * i), 1.470 - i * 0.085, -0.120 - 0.006 * i])
            d = norm((s * 0.75, 0.55, -0.9))
            bk.append(spike(p, d, 0.110 - i * 0.012, 0.0115, (0, 0.25, 0)))
            bs.append(socket(p, 0.0130, d))
    o = part
    return [o(k, "upperarm_l", "barbs", Union(sh), PALE, 900, 0.0022, mirror=True), o(k, "upperarm_l", "flesh", Union(ss, 0.008), GROW, 900, 0.0028, 0.8, mirror=True), o(k, "lowerarm_l", "barbs", Union(fa), PALE, 420, 0.0020, mirror=True), o(k, "lowerarm_l", "flesh", Union(fs, 0.006), GROW, 460, 0.0026, 0.8, mirror=True),
            o(k, "spine_03", "barbs", Union(bk), PALE, 700, 0.0022), o(k, "spine_03", "flesh", Union(bs), GROW, 600, 0.0026, 0.8)]


def bone_magazine():
    """Rounds of bone, grown in a row out of the ribs, ready to be snapped off."""
    k = "bone_magazine"
    rd, tp, gm = [], [], []
    for i in range(6):
        x, y = -0.128 + i * 0.012, 1.395 - i * 0.040
        c, n = on_chest(x, y, 0.010)
        ax = norm(np.array([0.92, 0.36, 0]) - n * n.dot((0.92, 0.36, 0)))
        rd.append(Rod(c - ax * 0.034 + n * 0.012, c + ax * 0.026 + n * 0.012, 0.0128, 0.003) | Cone(c + ax * 0.024 + n * 0.012, c + ax * 0.058 + n * 0.012, 0.0105, 0.0022))
        rd.append(Ring(c - ax * 0.026 + n * 0.012, ax, 0.0126, 0.0022))
        tp.append(Ball(c - ax * 0.036 + n * 0.012, (0.0098, 0.0098, 0.0060), facing(ax)))
        gm += [(Ball(c - ax * 0.018 + n * 0.002, (0.032, 0.022, 0.013), facing(n)), 0.012), (Ball(c + ax * 0.012, (0.022, 0.017, 0.010), facing(n)), 0.012)]
    g = Union(gm, 0.012).disp(lump, 0.006)
    vs = Union([vein(laid([(-0.120, 1.420), (-0.090, 1.455), (-0.060, 1.475)], 0.004), 0.007), vein(laid([(-0.060, 1.195), (-0.020, 1.180), (0.030, 1.200)], 0.004), 0.007), vein(laid([(-0.085, 1.30), (-0.030, 1.315), (0.020, 1.300)], 0.004), 0.006)])
    o = part
    return [o(k, "spine_03", "rounds", Union(rd), PALE, 1300, 0.0021, 1.1), o(k, "spine_03", "primers", Union(tp), SAC, 240, 0.0018, 0.8), o(k, "spine_03", "gum", g, MEAT, 1000, 0.0026, 1.0), o(k, "spine_03", "veins", vs, ooze, 460, 0.0024, 0.7)]


def adrenal_surge():
    """Two glands beside the neck that beat faster than a heart should."""
    k = "adrenal_surge"
    gl, sk, vs = [], [], []
    for s in (1, -1):
        c = np.array([s * 0.108, 1.572, 0.020])
        gl += [(Ball(c, (0.034, 0.045, 0.036), euler(0, 0, s * 20)), 0.014), (Ball(c + [s * 0.024, -0.030, 0.014], 0.024), 0.014)]
        sk.append(Union([(Ball(c + [0, -0.040, 0.0], (0.044, 0.020, 0.044)), 0.012)] + [(tube([c + [s * 0.010, -0.045, 0.01 * j], c + [s * 0.036, -0.005, 0.014 + 0.026 * j], c + [s * 0.012, 0.040, 0.020 + 0.012 * j]], [0.010, 0.0075, 0.003], n=8), 0.008) for j in (-1.6, 0, 1.2)], 0.01).disp(lump, 0.005))
        vs += [vein([c + [s * 0.010, -0.040, 0.030]] + laid([(s * 0.120, 1.460), (s * 0.095, 1.390), (s * 0.110, 1.320), (s * 0.070, 1.250)], 0.005), 0.0085, 0.003, 18), vein(laid([(s * 0.095, 1.390), (s * 0.050, 1.360), (s * 0.020, 1.300)], 0.005), 0.006, 0.0025), vein(laid([(s * 0.118, 1.440), (s * 0.150, 1.380), (s * 0.155, 1.290)], 0.005), 0.006, 0.0025)]
    o = part
    return [o(k, "spine_03", "glands", Union(gl, 0.01), SAC, 600, 0.0026, 1.0), o(k, "spine_03", "hold", Union(sk), MEAT, 1100, 0.0025, 0.9), o(k, "spine_03", "veins", Union(vs), ooze, 1100, 0.0024, 0.8)]


def hollow_bones():
    """Long light spurs at the elbows and knees, holed like a bird's."""
    k = "hollow_bones"

    def spur(p, d, L, r, bend):
        b = spike(p, d, L, r, bend, 10)
        d_ = norm(d)
        s = np.cross(d_, (0.2, 1, 0.1) if abs(d_[1]) < 0.8 else (1, 0, 0.2))
        for u in (0.22, 0.40, 0.56):
            c = np.asarray(p, float) + d_ * L * u + np.asarray(bend, float) * L * u * u
            b = b.cut(Ball(c + s * r * 0.75, (r * 0.52, r * 0.52, r * 0.52)), 0.002).cut(Ball(c - s * r * 0.75 + d_ * L * 0.07, r * 0.42), 0.002)
        return b
    e = ELB + [0, 0.004, -0.050]
    el = Union([spur(e, (-0.55, 0.10, -1), 0.235, 0.0235, (-0.55, 0.12, 0)), spur(e + [0.040, 0.012, -0.004], (-0.2, 0.25, -1), 0.110, 0.0150, (-0.4, 0, 0))])
    es = Union([socket(e, 0.026, (-0.4, 0.1, -1)), socket(e + [0.040, 0.012, 0], 0.017, (-0.2, 0.2, -1)), tube([e + [0.03, 0, 0.012], e + [0.10, 0.006, 0.020]], [0.018, 0.006])], 0.012).disp(lump, 0.005)
    q = KNE + [0.004, 0.028, 0.100]
    kn = Union([spur(q, (0.05, 0.75, 1), 0.190, 0.0225, (0, 0.55, -0.35)), spur(q + [0.022, -0.052, -0.008], (0.35, 0.3, 1), 0.085, 0.0140, (0, 0.4, 0))])
    ks = Union([socket(q, 0.026, (0, 0.6, 1)), socket(q + [0.022, -0.052, -0.006], 0.016, (0.3, 0.3, 1)), tube([q + [0, -0.02, -0.004], q + [0.004, -0.115, -0.012]], [0.020, 0.007])], 0.012).disp(lump, 0.005)
    o = part
    return [o(k, "lowerarm_l", "spurs", el, PALE, 900, 0.0024, 1.1, mirror=True), o(k, "lowerarm_l", "flesh", es, GROW, 500, 0.0028, 0.8, mirror=True), o(k, "calf_l", "spurs", kn, PALE, 800, 0.0024, 1.1, mirror=True), o(k, "calf_l", "flesh", ks, GROW, 460, 0.0028, 0.8, mirror=True)]


# --- machine parts ----------------------------------------------------------------------------

def ram(a, b, r, rod=0.55, cut=0.56):
    """A hydraulic ram between two pins."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    d = norm(b - a)
    L = np.linalg.norm(b - a)
    return (Union([Rod(a + d * r, a + d * L * cut, r, 0.003), Ring(a + d * L * cut, d, r * 0.96, r * 0.22), Ring(a + d * (r + L * 0.06), d, r * 0.98, r * 0.18), Ball(a, r * 0.95), Ball(b, r * 0.85)]), Rod(a + d * L * 0.4, b, r * rod, 0.001))


def servo_arm():
    """The right arm, replaced: a steel forearm on a bare hinge, driven by rams."""
    k = "servo_arm"
    sh, el, wr = SHO * R, ELB * R, WRI * R
    d = np.array([-1.0, 0, 0])
    cuff = lambda p, r, w: Rod(np.asarray(p) - d * w / 2, np.asarray(p) + d * w / 2, r, 0.005, sides=10)
    fa = Union([cuff(el + d * 0.052, 0.068, 0.040), cuff(wr - d * 0.030, 0.056, 0.042)])
    for y, z in ((0.056, 0.030), (0.056, -0.030), (-0.050, 0.038), (-0.050, -0.038)):
        fa = fa | Box((el + d * 0.052 + wr - d * 0.030) / 2 + [0, y * 0.98, z * 0.98], (0.190, 0.017, 0.022), 0.003, euler(0, 0, 3 if y > 0 else -3), ch=0.004)
    fa = fa | Plate([(-0.080, -0.034), (0.060, -0.030), (0.080, -0.012), (0.080, 0.012), (0.060, 0.030), (-0.080, 0.034)], 0.014, el + d * 0.125 + [0, 0.068, 0], euler(0, 180, 0) @ euler(-90), e=0.003, bend_y=0.07, ch=0.005)
    fa = fa.cut(Union([Box(el + d * (0.095 + i * 0.018) + [0, 0.076, 0], (0.007, 0.012, 0.034), 0.001) for i in range(4)]))
    r1, r2 = ram(el + d * 0.045 + [0, -0.012, 0.074], wr - d * 0.030 + [0, -0.006, 0.062], 0.0145)
    r3, r4 = ram(el + d * 0.045 + [0, -0.012, -0.074], wr - d * 0.030 + [0, -0.006, -0.062], 0.0145)
    hinge = Union([Rod(el + [0, 0, -0.082], el + [0, 0, 0.082], 0.034, 0.005), Rod(el + [0, 0, 0.078], el + [0, 0, 0.092], 0.023, 0.003, sides=6), Rod(el + [0, 0, -0.092], el + [0, 0, -0.078], 0.023, 0.003, sides=6), Ring(el + [0, 0, 0.060], (0, 0, 1), 0.035, 0.004), Ring(el + [0, 0, -0.060], (0, 0, 1), 0.035, 0.004)])
    ua = Union([cuff(sh + d * 0.128, 0.078, 0.034), cuff(el - d * 0.055, 0.066, 0.036)])
    u1, u2 = ram(sh + d * 0.128 + [0, 0.070, 0.028], el - d * 0.045 + [0, 0.058, 0.028], 0.0135)
    u3, u4 = ram(sh + d * 0.128 + [0, 0.070, -0.028], el - d * 0.045 + [0, 0.058, -0.028], 0.0135)
    hose = Union([tube([sh + d * 0.12 + [0, 0.02, -0.080], sh + d * 0.19 + [0, 0.01, -0.105], el - d * 0.075 + [0, 0.01, -0.100], el - d * 0.050 + [0, 0.02, -0.066]], 0.0075, n=14)]).disp(lambda P: (np.sin(P[:, 0] * 620) * 0.0010).astype(F), 0.002)
    kn = Union([Box(wr + d * 0.050 + [0, 0.030, 0], (0.076, 0.016, 0.084), 0.004, ch=0.005)] + [Rod(wr + d * 0.082 + [0, 0.036, z], wr + d * 0.082 + [0, 0.046, z], 0.0085, 0.002, sides=6) for z in (-0.030, -0.010, 0.010, 0.030)])
    lm = Union([Box(el + d * 0.180 + [0, 0.0745, 0], (0.010, 0.006, 0.034), 0.001)])
    ste = M.painted("4b5358", 0.55, steel="a9b0b2", rough=0.42, primer=None, dust=0.1)
    o = part
    return [o(k, "lowerarm_r", "frame", fa, ste, 1300, 0.0025, 1.1), o(k, "lowerarm_r", "rams", Union([r1, r3, hinge]), GUN, 1100, 0.0024, 0.9), o(k, "lowerarm_r", "rods", Union([r2, r4]), STEEL, 200, 0.0022, 0.7), o(k, "upperarm_r", "cuffs", ua, ste, 560, 0.0026, 1.0), o(k, "upperarm_r", "rams", Union([u1, u3]), GUN, 560, 0.0022, 0.9), o(k, "upperarm_r", "rods", Union([u2, u4]), STEEL, 180, 0.0022, 0.7),
            o(k, "upperarm_r", "hose", hose, M.rubber("202224", dust=0.1), 340, 0.0022, 0.7), o(k, "hand_r", "knuckles", kn, ste, 420, 0.0021, 1.0), o(k, "lowerarm_r", "lamp", lm, LIGHT, 60, 0.0016, 0.7)]


def hydraulic_legs():
    """Leaping rams down the outside of both legs, a spring behind each heel."""
    k = "hydraulic_legs"
    hp, kn, an = HIP + [0.100, -0.030, 0.0], KNE + [0.092, 0.0, 0.0], ANK + [0.072, 0.030, 0.0]
    ste = M.painted("4b5358", 0.55, steel="a9b0b2", rough=0.42, primer=None, dust=0.25)
    cuff = lambda p, r, w, sq=(1, 1): Rod(np.asarray(p) + [0, w / 2, 0], np.asarray(p) - [0, w / 2, 0], r, 0.005, sides=10)
    t1, t2 = ram(hp + [0.030, 0, 0.022], kn + [0.024, 0.030, 0.022], 0.0215)
    t3, t4 = ram(hp + [0.026, -0.02, -0.036], kn + [0.022, 0.040, -0.030], 0.0155)
    th = Union([Ring(HIP + [0.010, -0.120, 0.002], norm((0.12, 1, 0)), 0.112, 0.0070, 3.4, (0.98, 1.05)), Ring(HIP + [0.006, -0.315, 0.002], (0, 1, 0), 0.097, 0.0070, 3.2, (0.98, 1.04)), Box(hp + [0.012, -0.030, -0.004], (0.040, 0.095, 0.110), 0.008, ch=0.010), Plate([(-0.050, -0.115), (0.050, -0.115), (0.060, 0.030), (0.036, 0.100), (-0.036, 0.100), (-0.060, 0.030)], 0.016, HIP + [0.020, -0.215, 0.112], euler(-3, 8), e=0.004, bend_x=0.10, ch=0.006)])
    c1, c2 = ram(kn + [0.024, -0.035, 0.004], an + [0.030, 0.010, 0.004], 0.0205)
    hinge = Union([Rod(kn + [-0.004, 0, 0], kn + [0.044, 0, 0], 0.044, 0.005), Rod(kn + [0.040, 0, 0], kn + [0.054, 0, 0], 0.028, 0.003, sides=6), Ring(kn + [0.030, 0, 0], (1, 0, 0), 0.044, 0.004)])
    ca = Union([Ring(KNE + [0, -0.115, -0.010], (0, 1, 0), 0.091, 0.0065, 3.0), Ring(KNE + [0, -0.300, -0.034], (0, 1, 0), 0.088, 0.0065, 3.0), Plate([(-0.036, -0.125), (0.036, -0.125), (0.052, 0.060), (0.034, 0.110), (-0.034, 0.110), (-0.052, 0.060)], 0.015, KNE + [0, -0.195, 0.092], euler(4), e=0.003, bend_x=0.07, ch=0.006)])
    sp = np.array([ANK[0], 0.0, ANK[2] - 0.085])
    pts = [sp + [math.cos(u * 2 * math.pi * 7) * 0.030, 0.090 + u * 0.200, math.sin(u * 2 * math.pi * 7) * 0.030 - 0.006 + u * 0.028] for u in np.linspace(0, 1, 84)]
    spring = tube(pts, 0.0058)
    seat = Union([Rod(sp + [0, 0.072, -0.006], sp + [0, 0.092, -0.006], 0.039, 0.004), Rod(sp + [0, 0.288, 0.022], sp + [0, 0.310, 0.024], 0.039, 0.004), Rod(sp + [0, 0.080, -0.006], sp + [0, 0.300, 0.022], 0.0120, 0.002)])
    heel = Plate([(-0.044, -0.030), (0.044, -0.030), (0.036, 0.034), (-0.036, 0.034)], 0.024, sp + [0, 0.060, 0.012], euler(0, 180), e=0.005, bend_x=0.07, ch=0.006)
    o = part
    return [o(k, "thigh_l", "frame", th, ste, 1000, 0.0030, 1.0, mirror=True), o(k, "thigh_l", "rams", Union([t1, t3]), GUN, 700, 0.0026, 0.9, mirror=True), o(k, "thigh_l", "rods", Union([t2, t4]), STEEL, 160, 0.0026, 0.7, mirror=True), o(k, "calf_l", "frame", ca, ste, 760, 0.0030, 1.0, mirror=True), o(k, "calf_l", "rams", Union([c1, hinge, seat]), GUN, 1200, 0.0026, 0.9, mirror=True), o(k, "calf_l", "rods", c2, STEEL, 80, 0.0026, 0.7, mirror=True),
            o(k, "calf_l", "spring", spring, STEEL, 1500, 0.0024, 0.6, mirror=True), o(k, "foot_l", "heel", heel, ste, 200, 0.0028, 0.9, mirror=True), o(k, "calf_l", "lamp", Rod(kn + [0.0535, 0, 0], kn + [0.0565, 0, 0], 0.0150, 0.001), LIGHT, 60, 0.0020, 0.7, mirror=True)]


# --- Bloom parts ------------------------------------------------------------------------------

def bloom_limb():
    """The right arm, swollen through its sleeve, ending in more claw than hand."""
    k = "bloom_limb"
    sh, el, wr = SHO * R, ELB * R, WRI * R
    d = np.array([-1.0, 0, 0])
    fa = Union([(tube([el + d * 0.01, el + d * 0.08, el + d * 0.17, wr + d * 0.01], [0.062, 0.078, 0.070, 0.050], n=10), 0.02)] + [(Ball(el + d * x + [0, y, z], r), 0.018) for x, y, z, r in ((0.05, 0.048, 0.030, 0.034), (0.11, 0.055, -0.020, 0.036), (0.15, -0.030, 0.046, 0.032), (0.06, -0.045, -0.030, 0.034), (0.20, 0.036, 0.022, 0.026))], 0.018).disp(lambda P: lump(P) + ridge(P, 22, 2, s=(0.35, 1, 1), off=3) ** 3 * 0.007 - 0.002, 0.012)
    pu = Union([Ball(el + d * x + [0, y, z], r) for x, y, z, r in ((0.075, 0.074, 0.018, 0.019), (0.105, 0.080, 0.000, 0.015), (0.135, 0.070, 0.026, 0.017), (0.165, 0.066, -0.010, 0.013), (0.085, 0.060, -0.046, 0.014))])
    ua = Union([(tube([sh + d * 0.12, sh + d * 0.18, el - d * 0.01], [0.066, 0.076, 0.062], n=8), 0.02)] + [(Ball(sh + d * x + [0, y, z], r), 0.016) for x, y, z, r in ((0.13, 0.060, 0.02, 0.026), (0.17, 0.050, -0.04, 0.030), (0.21, -0.03, 0.05, 0.028))], 0.016).disp(lambda P: lump(P) + ridge(P, 22, 2, s=(0.35, 1, 1), off=8) ** 3 * 0.007 - 0.002, 0.012)
    tn = Union([vein([sh + d * 0.04 + [0, 0.078, 0.02], sh + d * 0.10 + [0, 0.088, 0.03], sh + d * 0.18 + [0, 0.078, 0.02]], 0.010), vein([sh + d * 0.03 + [0, 0.05, -0.07], sh + d * 0.10 + [0, 0.05, -0.080], sh + d * 0.18 + [0, 0.04, -0.066]], 0.010), vein([sh + d * 0.05 + [0, 0.02, 0.075], sh + d * 0.12 + [0, 0.02, 0.082], sh + d * 0.20 + [0, 0.0, 0.070]], 0.009)])
    hd = Union([(Ball(wr + d * 0.050 + [0, 0.016, 0], (0.062, 0.034, 0.056)), 0.02), (Ball(wr + d * 0.085 + [0, 0.018, 0.026], 0.024), 0.014), (Ball(wr + d * 0.088 + [0, 0.018, -0.018], 0.024), 0.014)], 0.014).disp(lump, 0.006)
    cl = []
    for i, z in enumerate((0.036, 0.004, -0.030)):
        p = wr + d * 0.095 + [0, 0.026, z]
        cl.append(tube([p, p + d * 0.075 + [0, 0.018, z * 0.2], p + d * 0.150 + [0, -0.010, z * 0.35], p + d * (0.205 - 0.012 * abs(i - 1)) + [0, -0.058, z * 0.4]], [0.0145, 0.0125, 0.0085, 0.0010], flat=(0.75, 1.1), z=(0, 1, 0), n=12))
    o = part
    return [o(k, "lowerarm_r", "arm", fa, GROW, 1500, 0.0032, 1.0), o(k, "lowerarm_r", "sacs", pu, SAC, 420, 0.0026, 0.8), o(k, "upperarm_r", "arm", ua, GROW, 1000, 0.0032, 0.9), o(k, "upperarm_r", "tendons", tn, MEAT, 460, 0.0028, 0.8), o(k, "hand_r", "back", hd, GROW, 560, 0.0028, 0.9), o(k, "hand_r", "claws", Union(cl), M.bone("5d5244", "1c1613", dust=0), 700, 0.0024, 1.1)]


def runner_legs():
    """Shins split into bark and thorn, built to go faster than the rest can follow."""
    k = "runner_legs"

    def husk(p, L, w, a, ry, n):
        pl = [Plate([(-w * 0.5, -L * 0.5), (w * 0.30, -L * 0.56), (w * 0.52, -L * 0.1), (w * 0.34, L * 0.46), (-w * 0.12, L * 0.58), (-w * 0.50, L * 0.20)], 0.018, p, euler(a, ry), e=0.005, bend_x=0.085)]
        return Union(pl).disp(lambda P: ridge(P, 26, 3, s=(1, 0.22, 1), off=n) ** 3 * 0.010 - 0.004, 0.01)
    th = Union([husk(HIP + [0.016, -0.175, 0.106], 0.170, 0.120, -3, 8, 1), husk(HIP + [0.030, -0.310, 0.098], 0.150, 0.110, -3, 16, 2), husk(HIP + [0.104, -0.240, 0.000], 0.190, 0.110, 0, 88, 3)])
    ca = Union([husk(KNE + [0.000, -0.105, 0.098], 0.170, 0.110, 6, 4, 4), husk(KNE + [0.010, -0.255, 0.084], 0.180, 0.100, 6, 10, 5), husk(KNE + [0.076, -0.180, -0.012], 0.210, 0.090, 3, 84, 6)])
    tm = Union([(tube([HIP + [0.030, -0.12, -0.090], HIP + [0.035, -0.24, -0.095], KNE + [0.010, 0.06, -0.078]], [0.018, 0.030, 0.016], n=8), 0.01), vein([HIP + [0.09, -0.10, 0.05], HIP + [0.104, -0.22, 0.056], HIP + [0.085, -0.34, 0.062]], 0.010)], 0.01).disp(lump, 0.006)
    cm = Union([(tube([KNE + [0.0, -0.03, -0.086], KNE + [0.004, -0.14, -0.108], ANK + [0.0, 0.14, -0.066]], [0.018, 0.034, 0.016], n=8), 0.01), vein([KNE + [0.06, -0.04, 0.05], KNE + [0.068, -0.17, 0.045], KNE + [0.050, -0.32, 0.040]], 0.009)], 0.01).disp(lump, 0.006)
    ts = Union([spike(HIP + [0.034, -0.150 - i * 0.080, -0.112], (0.10, -0.45, -1), 0.100 - 0.010 * i, 0.0130, (0, -0.35, 0)) for i in range(3)])
    cs = Union([spike(KNE + [0.004, -0.070 - i * 0.078, -0.118 - 0.006 * i], (0.05, 0.55, -1), 0.125 - 0.022 * i, 0.0135, (0, 0.45, 0)) for i in range(3)])
    glow = Union([Ball(KNE + [0.030, -0.180, 0.082], (0.012, 0.030, 0.012)), Ball(KNE + [-0.030, -0.19, 0.080], (0.010, 0.024, 0.010))])

    def bark(c):
        n = fbm(c.P, 22, 4)
        c.col = mix(np.tile(M.rgb("2a211b"), (len(c.P), 1)).astype(F), M.rgb("7d6a52"), np.clip(n * 0.9 + c.edge * 0.6, 0, 1))
        cr = smooth(0.965, 0.995, ridge(c.P, 24, 2, s=(1, 0.3, 1), off=6)) * smooth(0.4, 0.6, fbm(c.P, 11, 2, off=9))
        c.col = mix(c.col, M.rgb("66d8c0"), cr * 0.8)
        c.glow[:, 1] = cr * 0.35
        c.rough[:] = 0.85
        M.finish(c, 0.1)
    o = part
    return [o(k, "thigh_l", "husks", th, bark, 900, 0.0030, 1.0, mirror=True), o(k, "thigh_l", "muscle", tm, MEAT, 560, 0.0030, 0.9, mirror=True), o(k, "thigh_l", "thorns", ts, PALE, 420, 0.0024, 0.9, mirror=True), o(k, "calf_l", "husks", ca, bark, 900, 0.0030, 1.0, mirror=True), o(k, "calf_l", "muscle", cm, MEAT, 560, 0.0030, 0.9, mirror=True), o(k, "calf_l", "thorns", cs, PALE, 420, 0.0024, 0.9, mirror=True), o(k, "calf_l", "glow", glow, SAC, 160, 0.0026, 0.7, mirror=True)]


# --- Mutating: swelling -----------------------------------------------------------------------

def acid_spit():
    """A throat pouch full of it, and the two tubes that will bring it up."""
    k = "acid_spit"
    c = np.array([0, 1.560, 0.112])
    sac_ = Union([(Ball(c, (0.062, 0.056, 0.050)), 0.02), (Ball(c + [0.034, -0.022, 0.006], 0.034), 0.02), (Ball(c + [-0.038, -0.014, 0.004], 0.032), 0.02), (Ball(c + [0, -0.046, 0.002], 0.028), 0.02)], 0.02)
    hold = [tube([c + [s * 0.030, 0.050, -0.012], c + [s * 0.072, 0.010, 0.010], c + [s * 0.052, -0.052, 0.022], c + [s * 0.008, -0.084, 0.018]], [0.012, 0.0085, 0.0075, 0.004], n=12) for s in (1, -1)] + [tube([c + [0.0, 0.054, 0.012], c + [0.004, 0.012, 0.054], c + [-0.004, -0.050, 0.046]], [0.010, 0.0065, 0.003], n=8)]
    tb = [tube([c + [s * 0.040, 0.020, 0.0], c + [s * 0.092, 0.058, 0.010], HEAD + [s * 0.086, -0.020, 0.080], HEAD + [s * 0.040, -0.040, 0.142]], [0.0120, 0.0115, 0.0105, 0.0125], n=14).disp(lambda P: (np.sin((P[:, 1] + P[:, 2]) * 520) * 0.0013).astype(F), 0.002) for s in (1, -1)]
    lip = [Ring(HEAD + [s * 0.038, -0.041, 0.145], norm((-s * 0.3, -0.05, 1)), 0.0115, 0.0045) for s in (1, -1)]
    dr = [tube([HEAD + [s * 0.038, -0.046, 0.150], HEAD + [s * 0.036, -0.074 - 0.018 * (s > 0), 0.152]], [0.0055, 0.0024]) | Ball(HEAD + [s * 0.036, -0.076 - 0.018 * (s > 0), 0.152], 0.0058) for s in (1, -1)]
    o = part
    return [o(k, "Head", "sac", sac_, SAC, 700, 0.0026, 1.2), o(k, "Head", "hold", Union(hold), MEAT, 700, 0.0023, 0.9), o(k, "Head", "tubes", Union(tb + lip), GROW, 900, 0.0023, 0.9), o(k, "Head", "drip", Union(dr), SAC, 160, 0.0018, 0.7)]


def ember_sac(c):
    """A spore case with a fire lit in it: Bloom outside, coals within."""
    n = fbm(c.P, 40, 3)
    d1, d2, _ = cells(c.P, 46)
    w = smooth(0.10, 0.02, d2 - d1)
    c.col = mix(np.tile(M.rgb("2a1712"), (len(c.P), 1)).astype(F), M.rgb("6a3a26"), n)
    c.col = mix(c.col, M.rgb("d9772e"), w * 0.75)
    c.glow[:, 2] = np.clip(w * 0.32 + 0.05 * smooth(0.5, 0.8, n), 0, 1)
    c.rough[:] = 0.6


def kindled_spores():
    """Puffballs crowding one shoulder, coals behind their skins, the ripest already open."""
    k = "kindled_spores"
    s0 = SHO * R + [-0.030, 0.086, 0.0]
    pods = [((0.020, 0.044, 0.020), 0.052), ((-0.052, 0.030, -0.024), 0.046), ((-0.030, 0.026, 0.056), 0.036), ((0.046, 0.022, -0.036), 0.034), ((-0.094, 0.008, 0.022), 0.032), ((-0.010, 0.082, -0.016), 0.030), ((-0.080, 0.012, 0.058), 0.022)]
    b, fl, th = [], [], []
    for i, (p, r) in enumerate(pods):
        c = s0 + p
        n = Ball(c, (r, r * 0.92, r)).disp(lambda P: (fbm(P, 90, 2) - 0.5) * 0.004, 0.002)
        if i in (0, 1):       # split at the crown
            u = norm((p[0] * 2, 1, p[2] * 2))
            n = Ball(c, (r, r * 0.92, r)).shell(-0.006, 0.0015).cut(Cone(c + u * r * 0.5, c + u * r * 1.6, r * 0.10, r * 0.62))
            T = frame(u)
            for j in range(6):
                t = j * 1.047
                e = T @ np.array([math.cos(t), 0, math.sin(t)])
                fl.append(tube([c + u * r * 0.80 + e * r * 0.52, c + u * r * 1.12 + e * r * 0.74, c + u * r * 1.18 + e * r * 1.06], [0.0075, 0.0055, 0.0010], flat=(1.5, 0.5), z=u, n=6))
            th.append(Ball(c, r * 0.72))
        b.append(n)
    rt = mass([(s0 + [x, -0.006, z], r) for x, z, r in ((0.02, 0.02, 0.036), (-0.05, -0.02, 0.036), (-0.03, 0.05, 0.030), (0.045, -0.035, 0.028), (-0.095, 0.02, 0.026), (0.05, 0.03, 0.024))], 0.02)
    rt = Union([(rt, 0.01)] + [(vein([s0 + a, s0 + (np.array(a) + b_) / 2 + [0, 0.006, 0], s0 + b_], 0.010, 0.004), 0.01) for a, b_ in (((-0.09, -0.01, 0.0), (-0.18, -0.040, 0.03)), ((-0.05, -0.01, 0.05), (-0.13, -0.050, 0.065)), ((-0.06, -0.01, -0.04), (-0.15, -0.045, -0.055)))], 0.01)
    o = part
    return [o(k, "upperarm_r", "pods", Union(b), ember_sac, 1500, 0.0026, 1.1), o(k, "upperarm_r", "lips", Union(fl), MEAT, 700, 0.0020, 0.8), o(k, "upperarm_r", "coals", Union(th), M.glowing("b9521f", 2, 0.30), 300, 0.0028, 0.7), o(k, "upperarm_r", "roots", rt, GROW, 1000, 0.0030, 0.9)]


def leech_bite():
    """A lamprey's mouth on the off shoulder, always open."""
    k = "leech_bite"
    c = SHO + [0.120, 0.086, 0.020]
    d = norm((0.30, 1, 0.45))
    T = frame(d)
    P0 = lambda a, r, h: c + T @ np.array([math.cos(a) * r, h, math.sin(a) * r])
    lip = Union([(Ring(c + d * 0.030, d, 0.058, 0.0185), 0.012), (Ring(c + d * 0.006, d, 0.062, 0.022), 0.015), (Ball(c - d * 0.02, (0.080, 0.040, 0.070), T), 0.02)] + [(Ball(P0(i * 0.785, 0.058, 0.040), 0.0150 + 0.003 * (i % 2)), 0.010) for i in range(8)], 0.012).disp(lambda P: lump(P) * 0.6, 0.005)
    lip = lip.cut(Cone(c + d * 0.002, c + d * 0.10, 0.030, 0.052), 0.006)
    te = []
    for r, h, n, L in ((0.047, 0.030, 13, 0.030), (0.036, 0.016, 10, 0.024), (0.024, 0.006, 7, 0.018)):
        for i in range(n):
            a = i * 2 * math.pi / n + r * 40
            p = P0(a, r, h)
            te.append(spike(p, P0(a, r * 0.2, h + L * 0.9) - p, L, 0.0052, n=4))
    th = Ball(c + d * 0.006, (0.034, 0.010, 0.034), T)
    rt = Union([(vein([c + T @ np.array([math.cos(a) * 0.060, -0.004, math.sin(a) * 0.060]), c + T @ np.array([math.cos(a) * 0.095, -0.024, math.sin(a) * 0.085]), SHO + [0.120 + math.cos(a) * 0.115, 0.050, 0.020 + math.sin(a) * 0.055]], 0.0115, 0.004), 0.008) for a in (0.3, 1.5, 2.8, 3.9, 5.2)], 0.008)
    o = part
    return [o(k, "upperarm_l", "mouth", lip, MEAT, 1300, 0.0026, 1.2), o(k, "upperarm_l", "teeth", Union(te), PALE, 1300, 0.0016, 0.8), o(k, "upperarm_l", "throat", th, SAC, 120, 0.0026, 0.8), o(k, "upperarm_l", "roots", rt, GROW, 560, 0.0028, 0.8)]


def shell_paint(c):
    """Beetle shell: near black, oily, lit along the seams between plates."""
    n = fbm(c.P, 16, 4)
    c.col = mix(np.tile(M.rgb("2a1d17"), (len(c.P), 1)).astype(F), M.rgb("6b4a30"), np.clip(n * 0.8 + c.edge * 0.5, 0, 1))
    c.col = mix(c.col, M.rgb("1f3a36"), smooth(0.5, 0.75, fbm(c.P, 9, 3, off=5)) * 0.7)
    c.col = mix(c.col, M.rgb("b09a72"), c.edge * 0.45)
    g = np.clip((1 - c.ao) * 1.4 - 0.35, 0, 1) * smooth(0.45, 0.65, fbm(c.P, 24, 2, off=3))
    c.glow[:, 1] = g * 0.5
    c.rough = (0.22 + 0.22 * n).astype(F)


def chitin_plates():
    """A beetle's shell, plate over plate, down both arms and across the back of the neck."""
    k = "chitin_plates"
    top = euler(-90)

    def sc(c, w, l, tilt, i, b=0.095):
        return Plate([(-l * 0.45, -w * 0.42), (l * 0.18, -w * 0.52), (l * 0.52, -w * 0.20), (l * 0.60, 0.0), (l * 0.52, w * 0.20), (l * 0.18, w * 0.52), (-l * 0.45, w * 0.42)], 0.019, c, euler(0, 0, tilt) @ top, e=0.006, bend_y=b, ch=0.004).disp(lambda P: ridge(P, 13, 2, s=(0.3, 1, 1), off=i) ** 4 * 0.005, 0.005)
    ua = Union([sc(SHO + [0.006, 0.106, 0], 0.200, 0.150, 6, 0, 0.110), sc(SHO + [0.076, 0.098, 0], 0.184, 0.140, -4, 1, 0.102), sc(SHO + [0.142, 0.084, 0], 0.160, 0.130, -8, 2, 0.092), sc(SHO + [0.200, 0.070, 0], 0.136, 0.110, -8, 3, 0.082)])
    fa = Union([sc(ELB + [0.050, 0.074, 0], 0.140, 0.120, -2, 4, 0.075), sc(ELB + [0.112, 0.068, 0], 0.128, 0.120, -6, 5, 0.070), sc(ELB + [0.172, 0.058, 0], 0.110, 0.110, -8, 6, 0.064)])
    hk = Union([spike(SHO + [0.055 + 0.068 * i, 0.104 - 0.010 * i, 0], (0.9, 0.8, 0), 0.055, 0.0125, (0.1, 0.35, 0)) for i in range(3)])
    bk = []
    for i in range(4):
        y = 1.560 - i * 0.050
        bk.append(Plate([(0.0, -0.050), (0.060, -0.046), (0.120 + 0.012 * i, -0.010), (0.112 + 0.012 * i, 0.028), (0.0, 0.040)], 0.017, (0, y, -0.158 - 0.012 * min(i, 1) - 0.004 * i), euler(14 - 4 * i, 180), e=0.005, bend_x=0.16, ch=0.004, sym=True))
    un = Union([tube([SHO + [-0.02, 0.080, 0.0], SHO + [0.10, 0.074, 0], SHO + [0.215, 0.052, 0]], [0.040, 0.046, 0.030], flat=(1, 1.2), n=8)]).disp(lump, 0.006)
    uf = Union([tube([ELB + [0.02, 0.044, 0], ELB + [0.10, 0.046, 0], ELB + [0.20, 0.036, 0]], [0.030, 0.034, 0.024], flat=(1, 1.2), n=8)]).disp(lump, 0.006)
    o = part
    return [o(k, "upperarm_l", "shell", ua, shell_paint, 1300, 0.0028, 1.1, mirror=True), o(k, "upperarm_l", "hooks", hk, PALE, 300, 0.0022, 0.8, mirror=True), o(k, "upperarm_l", "under", un, GROW, 300, 0.0032, 0.7, mirror=True), o(k, "lowerarm_l", "shell", fa, shell_paint, 900, 0.0028, 1.1, mirror=True), o(k, "lowerarm_l", "under", uf, GROW, 260, 0.0032, 0.7, mirror=True), o(k, "spine_03", "shell", Union(bk[:2]), shell_paint, 500, 0.0030, 1.0)]


def second_heart():
    """It broke the plate from the inside to make room for itself."""
    k = "second_heart"
    c, n = on_chest(-0.072, 1.330, 0.016)
    T = facing(n)
    w = lambda x, y, z=0.0: c + T @ np.array([x, y, z], float)
    ht = Union([(Ball(w(0, 0.012, 0.012), (0.046, 0.044, 0.036), T), 0.02), (Ball(w(0.010, -0.030, 0.010), (0.034, 0.040, 0.030), T @ euler(0, 0, 25)), 0.02), (Ball(w(-0.024, 0.036, 0.012), 0.024), 0.014), (Ball(w(0.026, 0.040, 0.010), 0.022), 0.014)], 0.016).disp(lambda P: ridge(P, 24, 2, off=4) ** 5 * 0.005 - 0.001, 0.005)
    ar = [tube([w(-0.020, 0.050, 0.014), w(-0.030, 0.090, 0.020), w(-0.004, 0.118, 0.010), w(0.040, 0.128, -0.006)], [0.0130, 0.0120, 0.0100, 0.0070], n=12), tube([w(0.026, 0.054, 0.012), w(0.046, 0.080, 0.018), w(0.086, 0.076, 0.002)], [0.0110, 0.0095, 0.0060], n=8), tube([w(0.020, -0.062, 0.010), w(0.040, -0.098, 0.006), w(0.030, -0.140, -0.004)], [0.0100, 0.0080, 0.0050], n=8), tube([w(-0.040, 0.0, 0.010), w(-0.076, 0.012, 0.004), w(-0.104, 0.050, -0.014)], [0.0095, 0.0075, 0.0045], n=8)]
    rb = []
    for s, y, L in ((1, 0.050, 0.080), (1, 0.004, 0.088), (1, -0.042, 0.076), (-1, 0.034, 0.070), (-1, -0.012, 0.076), (-1, -0.054, 0.064)):       # its own ribs, prised open
        rb.append(tube([w(s * 0.094, y + 0.006, -0.010), w(s * 0.078, y + 0.010, 0.030), w(s * 0.046, y + 0.012 * s, 0.056), w(s * (0.094 - L), y + 0.010, 0.060)], [0.0095, 0.0085, 0.0060, 0.0012], n=10))
    ed = Union([(Ball(w(math.cos(a) * 0.082, math.sin(a) * 0.074, -0.004), 0.017 + 0.004 * math.sin(a * 5)), 0.012) for a in np.linspace(0, 2 * math.pi, 14)[:-1]], 0.012).disp(lump, 0.005)
    vs = Union([vein([w(0.040, 0.128, -0.006)] + laid([(0.010, 1.445), (0.060, 1.440), (0.100, 1.400)], 0.004), 0.008, 0.003), vein([w(0.030, -0.140, -0.004)] + laid([(0.000, 1.190), (0.060, 1.200)], 0.004), 0.007, 0.003)])

    def heart(c_):
        MEAT(c_)
        v = smooth(0.90, 0.97, ridge(c_.P, 24, 2, off=4))
        c_.col = mix(c_.col, M.rgb("8fe8d4"), v * 0.8)
        c_.glow[:, 1] = v * 0.7
    o = part
    return [o(k, "spine_03", "heart", ht, heart, 900, 0.0024, 1.4), o(k, "spine_03", "arteries", Union(ar), MEAT, 900, 0.0023, 0.9), o(k, "spine_03", "ribs", Union(rb), PALE, 900, 0.0021, 0.9), o(k, "spine_03", "wound", ed, GROW, 700, 0.0027, 0.8), o(k, "spine_03", "veins", vs, ooze, 400, 0.0024, 0.7)]


# --- Critical: the silhouette -----------------------------------------------------------------

def rampage():
    """A scythe of bone out of each forearm, longer than the arm that swings it."""
    k = "rampage"
    e = ELB + [0.070, 0.050, 0.0]
    pts = [e + [-0.02, 0.0, 0], e + [0.080, 0.055, -0.004], e + [0.210, 0.085, -0.010], e + [0.350, 0.070, -0.016], e + [0.500, -0.010, -0.020]]
    bl = tube(pts, [0.030, 0.034, 0.032, 0.023, 0.0012], flat=(1.0, 0.30), z=(0, 0, 1), n=22)
    ed = []
    cs = curve(pts, 22)
    for i in range(5, 19, 2):       # a saw along its inner edge
        t = norm(np.array(cs[i + 1]) - cs[i])
        n = np.array([t[1], -t[0], 0])
        n = n if n[1] < 0 else -n
        r = np.interp(i / 22 * 4, range(5), [0.030, 0.034, 0.032, 0.023, 0.001])
        ed.append(Cone(np.array(cs[i]) + n * r * 0.70, np.array(cs[i]) + n * (r + 0.020) - t * 0.012, 0.0075, 0.0012, (1, 0.6)))
    rt = Union([(tube([e + [-0.060, -0.004, 0], e + [0.020, 0.012, 0], e + [0.100, 0.020, 0]], [0.026, 0.044, 0.024], n=8), 0.015)] + [(Ball(e + [x, y, z], r), 0.014) for x, y, z, r in ((0.02, 0.02, 0.036, 0.026), (0.05, 0.026, -0.034, 0.024), (-0.03, 0.01, -0.03, 0.026), (0.09, 0.03, 0.022, 0.018))], 0.014).disp(lump, 0.007)
    gl = Union([Ball(e + [0.016, 0.034, 0.038], 0.0155), Ball(e + [0.048, 0.038, 0.030], 0.0115), Ball(e + [0.040, 0.040, -0.038], 0.0135)])
    sp = Union([spike(SHO + [0.050 + i * 0.066, 0.086 - i * 0.006, 0.010 * (-1) ** i], (-0.35, 1, 0.2 * (-1) ** i), 0.150 - i * 0.026, 0.0165, (-0.45, 0, 0)) for i in range(3)])
    ss = Union([socket(SHO + [0.050 + i * 0.066, 0.084 - i * 0.006, 0.010 * (-1) ** i], 0.0180, (-0.3, 1, 0)) for i in range(3)] + [mass([(SHO + [0.05 + 0.03 * j, 0.070, 0.02 * (-1) ** j], 0.024) for j in range(6)], 0.02)], 0.008)
    o = part
    return [o(k, "lowerarm_l", "scythe", Union([bl] + ed), M.bone("cdbf9c", "3a2c20", dust=0), 1300, 0.0028, 1.1, mirror=True), o(k, "lowerarm_l", "root", rt, MEAT, 800, 0.0029, 1.0, mirror=True), o(k, "lowerarm_l", "sacs", gl, SAC, 240, 0.0024, 0.8, mirror=True), o(k, "upperarm_l", "spikes", sp, PALE, 520, 0.0024, 0.9, mirror=True), o(k, "upperarm_l", "flesh", ss, GROW, 800, 0.0029, 0.8, mirror=True)]


def cap(c, u, R_, H, wob=0):
    """A mushroom cap: dome, rolled rim, gills under it."""
    c, u = np.asarray(c, float), norm(u)
    T = frame(u)
    dome = Ball(c, (R_, H, R_), T).both(Half(c - u * H * 0.05, -u)).disp(lambda P: (fbm(P, 28, 3, off=wob) - 0.5) * 0.012, 0.007)
    return Union([dome, (Ring(c, u, R_ * 0.94, R_ * 0.085), 0.008)], 0.006)


def gills(c, u, R_):
    c, u = np.asarray(c, float), norm(u)
    T = frame(u)
    k = [Rod(c - u * 0.012, c - u * 0.002, R_ * 0.86, 0.002)]
    for i in range(16):
        a = i * math.pi / 8
        e = T @ np.array([math.cos(a), 0, math.sin(a)])
        k.append(Box(c + e * R_ * 0.52 - u * 0.014, (0.0035, 0.020, R_ * 0.72), 0.001, np.stack([np.cross(u, e), u, e], 1)))
    return Union(k)


def bloom():
    """It flowered: caps and spore towers over both shoulders and down the back."""
    k = "bloom"
    CA = [((0.185, 1.625, -0.050), (0.35, 1, 0.10), 0.088, 0.050), ((0.255, 1.560, 0.020), (0.8, 1, 0.45), 0.058, 0.034), ((0.120, 1.665, -0.150), (0.1, 1, -0.45), 0.066, 0.038), ((0.262, 1.548, -0.110), (1.0, 0.9, -0.5), 0.050, 0.030),
          ((-0.180, 1.610, -0.070), (-0.3, 1, -0.05), 0.074, 0.044), ((-0.248, 1.552, 0.010), (-0.8, 1, 0.5), 0.050, 0.030), ((-0.100, 1.690, -0.175), (-0.15, 1, -0.4), 0.056, 0.034), ((0.0, 1.640, -0.255), (0, 1, -0.9), 0.070, 0.036)]
    cp = Union([cap(c, u, r, h, i) for i, (c, u, r, h) in enumerate(CA)])
    gi = Union([gills(c, u, r) for c, u, r, h in CA])
    st = []
    for c, u, r, h in CA:
        b = np.array([c[0] * 0.72, 1.500, min(-0.03, c[2] * 0.85)])
        st.append((tube([b, (b + np.array(c)) / 2 + [c[0] * 0.05, 0, 0], np.array(c) - norm(u) * 0.006], [r * 0.34, r * 0.24, r * 0.30], n=8), 0.014))
    bs = Union(st + [(Ball((x, 1.500, z), r), 0.03) for x, z, r in ((0.13, -0.05, 0.050), (0.17, -0.02, 0.040), (0.09, -0.13, 0.048), (-0.13, -0.06, 0.048), (-0.17, -0.02, 0.038), (-0.08, -0.14, 0.046), (0.0, -0.17, 0.050))], 0.02).disp(lump, 0.008)
    sc = Union([Ball(p, r) for p, r in (((0.205, 1.520, 0.055), 0.030), ((0.160, 1.530, 0.060), 0.021), ((0.235, 1.500, -0.060), 0.024), ((-0.200, 1.515, 0.050), 0.028), ((-0.150, 1.535, 0.050), 0.019), ((0.060, 1.560, -0.235), 0.026), ((-0.062, 1.575, -0.230), 0.022))])

    def top(c):
        n = fbm(c.P, 20, 4)
        c.col = mix(np.tile(M.rgb("1c2324"), (len(c.P), 1)).astype(F), M.rgb("6f6a5a"), np.clip(n * 0.9 + c.edge * 0.3, 0, 1))
        d = np.full(len(c.P), 9.0, F)
        st = np.zeros(len(c.P), F)
        for q, u, r, h in CA:       # lit from the rim inwards, in streaks
            v = (c.P - F(q)) @ F(frame(u))
            l = np.sqrt(v[:, 0] ** 2 + v[:, 2] ** 2) / r
            near = np.linalg.norm(v, axis=1) / r
            on = near < d
            t = np.arctan2(v[:, 0], v[:, 2])
            st = np.where(on, smooth(0.45 + 0.30 * np.abs(np.sin(t * 5.5 + q[0] * 40)), 1.05, l), st)
            d = np.where(on, near, d)
        sp = st.astype(F)
        c.col = mix(c.col, M.rgb("6fd9c4"), sp * 0.8)
        c.glow[:, 1] = sp * 0.40
        c.rough[:] = 0.4
        M.finish(c, 0.0)

    def under(c):
        c.col = mix(np.tile(M.rgb("1b5f54"), (len(c.P), 1)).astype(F), M.rgb("b8ffec"), np.clip(c.edge + 0.3, 0, 1))
        c.glow[:, 1] = 0.55
        c.rough[:] = 0.5
    o = part
    return [o(k, "spine_03", "caps", cp, top, 2600, 0.0032, 1.0), o(k, "spine_03", "gills", gi, under, 2200, 0.0026, 0.6), o(k, "spine_03", "stems", bs, GROW, 1700, 0.0036, 0.8), o(k, "spine_03", "sacs", sc, SAC, 500, 0.0030, 0.8)]


def flies():
    """A paper nest on the back of the neck, and everything that lives in it."""
    k = "flies"
    c = np.array([0.0, 1.600, -0.225])

    def ply(P):
        return (np.sin(P[:, 1] * 260 + fbm(P, 14, 2) * 9) * 0.0022 + (fbm(P, 30, 3) - 0.5) * 0.010).astype(F)
    ne = Union([(Ball(c, (0.092, 0.110, 0.074)), 0.03), (Ball(c + [0.070, -0.050, 0.010], 0.056), 0.03), (Ball(c + [-0.078, -0.036, 0.012], (0.052, 0.064, 0.050)), 0.03), (Ball(c + [0.012, 0.085, 0.020], (0.050, 0.046, 0.044)), 0.03)], 0.03).disp(ply, 0.008)
    hl = [((0.012, 0.006), 0.024), ((0.064, -0.050), 0.017), ((-0.070, -0.024), 0.019), ((-0.012, 0.074), 0.014), ((0.022, -0.074), 0.013)]
    inn = []
    for (x, y), r in hl:
        z = np.linspace(-0.16, 0.0, 161)
        d = ne.d(np.stack([np.full(161, c[0] + x), np.full(161, c[1] + y), c[2] + z], 1).astype(F))
        p = np.array([c[0] + x, c[1] + y, c[2] + z[int(np.argmax(d < 0))]])
        ne = ne.cut(Ball(p, r), 0.004)
        inn.append(Ball(p + [0, 0, r * 0.75], r * 0.85))
    bd, wg = [], []
    rng = np.random.default_rng(4)
    for i in range(26):
        a, h = i * 2.399, rng.uniform(-0.10, 0.20)
        r = rng.uniform(0.235, 0.36)
        p = HEAD + [math.cos(a) * r, h, math.sin(a) * r * 0.95 - 0.03]
        hd = norm((-math.sin(a), rng.uniform(-0.4, 0.4), math.cos(a)))
        up = norm(np.array([0, 1, 0]) - hd * hd[1])
        sd = np.cross(up, hd)
        s = rng.uniform(0.9, 1.35)
        bd += [Ball(p - hd * 0.008 * s, (0.0062 * s, 0.0062 * s, 0.0115 * s), np.stack([sd, up, hd], 1)), Ball(p + hd * 0.005 * s, 0.0058 * s)]
        for q in (1, -1):
            wg.append(Ball(p + sd * q * 0.0125 * s + up * 0.0055 * s - hd * 0.004 * s, (0.0115 * s, 0.0014, 0.0052 * s), np.stack([sd, up, hd], 1) @ euler(0, q * 24, q * 24)))
    cr = Union([Ball(c + p, (0.0075, 0.0055, 0.0120), euler(0, a, 0)) for p, a in (((0.030, 0.040, -0.078), 20), ((-0.040, 0.030, -0.070), -50), ((0.050, -0.010, -0.066), 80), ((-0.010, -0.050, -0.082), 10), ((-0.020, 0.105, -0.028), 30))])

    def paper(x):
        n = fbm(x.P, 12, 3)
        s = np.sin(x.P[:, 1] * 260 + fbm(x.P, 14, 2) * 9) * 0.5 + 0.5
        x.col = mix(np.tile(M.rgb("5f5345"), (len(n), 1)).astype(F), M.rgb("b3a283"), np.clip(s * 0.6 + n * 0.4, 0, 1))
        x.rough[:] = 0.95
        M.finish(x, 0.1)

    def fly(x):
        x.col = np.tile(M.rgb("16201f"), (len(x.P), 1)).astype(F)
        x.rough[:] = 0.2
        x.metal[:] = 0.4

    def wing(x):
        x.col = np.tile(M.rgb("93b5ae"), (len(x.P), 1)).astype(F)
        x.rough[:] = 0.2
        x.glow[:, 1] = 0.10
    o = part
    return [o(k, "spine_03", "nest", ne, paper, 1700, 0.0030, 1.1), o(k, "spine_03", "inside", Union(inn), SAC, 260, 0.0030, 0.7), o(k, "Head", "bodies", Union(bd + [cr]), fly, 1700, 0.0018, 0.5), o(k, "Head", "wings", Union(wg), wing, 1300, 0.0015, 0.5)]


def regenerator():
    """New flesh, more than was asked for, spreading from a node in the belly."""
    k = "regenerator"
    c, n = on_chest(0.0, 1.185, 0.018)
    T = facing(n)
    nd = Union([(Ball(c + n * 0.010, (0.056, 0.050, 0.034), T), 0.02), (Ball(c + T @ np.array([0.040, 0.022, 0.0]), 0.030), 0.016), (Ball(c + T @ np.array([-0.042, 0.010, 0.0]), 0.028), 0.016), (Ball(c + T @ np.array([0.006, -0.040, 0.0]), 0.026), 0.016)], 0.016)
    cords, tips = [], []
    for i, tgt in enumerate([(-0.150, 1.420), (-0.080, 1.450), (0.010, 1.440), (0.085, 1.455), (0.150, 1.410), (0.168, 1.300), (-0.168, 1.310)]):
        a = np.array([0.0, 1.185]) + (np.array(tgt) - [0, 1.185]) * 0.22
        m = np.array([0.0, 1.185]) + (np.array(tgt) - [0, 1.185]) * 0.62 + [0.020 * (-1) ** i, 0.0]
        q = laid([a, m, tgt], 0.007)
        cords.append((tube([c] + q, [0.022, 0.017, 0.0125, 0.0080], n=16), 0.012))
        for j in range(3):          # hands of it, feeling for an edge
            b = np.array(tgt) + 0.040 * np.array([math.cos(1.57 + (j - 1) * 0.9 + (tgt[0] < 0) * 0.3), math.sin(1.57 + (j - 1) * 0.9)])
            cords.append((tube(laid([tgt, b], 0.006), [0.0075, 0.0022]), 0.006))
        tips.append(Ball(laid([m], 0.016)[0], 0.0130 - 0.0010 * (i % 3)))
    bk = mass([((0.0, 1.545, -0.170), 0.050), ((0.058, 1.530, -0.155), 0.038), ((-0.060, 1.525, -0.155), 0.040), ((0.020, 1.590, -0.140), 0.034), ((-0.030, 1.590, -0.150), 0.030)], 0.025, 0.008)
    bg = Union([Ball((0.012, 1.560, -0.212), 0.024), Ball((-0.050, 1.540, -0.196), 0.018), Ball((0.062, 1.545, -0.190), 0.016)])
    o = part
    return [o(k, "spine_03", "node", nd, SAC, 600, 0.0028, 1.1), o(k, "spine_03", "cords", Union(cords, 0.008).disp(lambda P: lump(P) * 0.5, 0.004), MEAT, 2600, 0.0026, 1.0), o(k, "spine_03", "beads", Union(tips + [bg]), SAC, 500, 0.0026, 0.8), o(k, "spine_03", "nape", bk, GROW, 700, 0.0034, 0.8)]


def hollow_voice():
    """A horn of bone grown through the mask. What comes out of it is not a voice."""
    k = "hollow_voice"
    a = HEAD + [0, -0.062, 0.100]
    d = norm((0, -0.10, 1))
    T = frame(d)
    N = 9
    horn = tube([a, a + d * 0.060, a + d * 0.115, a + d * 0.165, a + d * 0.200], [0.030, 0.028, 0.036, 0.056, 0.086], n=14).disp(lambda P: (np.cos(np.arctan2((P - F(a)) @ F(T[:, 0]), (P - F(a)) @ F(T[:, 2])) * N) * 0.0042 * smooth(0.05, 0.19, (P - F(a)) @ F(d)) + np.sin(((P - F(a)) @ F(d)) * 230) * 0.0010).astype(F), 0.006)
    bore = tube([a + d * 0.050, a + d * 0.110, a + d * 0.165, a + d * 0.215], [0.012, 0.024, 0.044, 0.088], n=12)
    horn = horn.cut(Half(a + d * 0.192, -d), 0.004).cut(bore, 0.003)
    te = []
    for i in range(N):
        t = i * 2 * math.pi / N
        e = T @ np.array([math.sin(t), 0, math.cos(t)])
        te.append(spike(a + d * 0.184 + e * 0.072, d + e * 0.55, 0.036, 0.0080, n=5))
    fl = Union([(Ring(a + d * 0.012, d, 0.036, 0.0150), 0.012)] + [(tube([a + d * 0.010 + T @ np.array([math.cos(t) * 0.036, 0, math.sin(t) * 0.036]), a - d * 0.012 + T @ np.array([math.cos(t) * 0.074, 0, math.sin(t) * 0.066]), a - d * 0.058 + T @ np.array([math.cos(t) * 0.102, 0, math.sin(t) * 0.090])], [0.0130, 0.0095, 0.0030], n=8), 0.010) for t in (0.2, 1.1, 2.1, 3.0, 4.1, 5.3)], 0.010).disp(lump, 0.005)
    ba = Union([(Ball((0, 1.565, 0.100), (0.046, 0.040, 0.036)), 0.014), (Ball((0.040, 1.572, 0.082), 0.026), 0.014), (Ball((-0.042, 1.570, 0.082), 0.027), 0.014)], 0.014)
    o = part
    return [o(k, "Head", "horn", Union([horn] + te), PALE, 1700, 0.0026, 1.2), o(k, "Head", "throat", Ball(a + d * 0.105, (0.026, 0.010, 0.026), T), SAC, 100, 0.0026, 0.8), o(k, "Head", "flesh", fl, MEAT, 900, 0.0025, 0.9), o(k, "Head", "bellows", ba, SAC, 420, 0.0027, 0.9)]


def patient_zero():
    """Crowned, and opened down the middle. Whatever this was before, it is where it starts now."""
    k = "patient_zero"
    cr, cs = [], []
    for i in range(9):
        a = i * 2 * math.pi / 9 + 0.35
        e = np.array([math.sin(a), 0, math.cos(a)])
        p = HEAD + [e[0] * 0.118, 0.078 - 0.018 * e[2], e[2] * 0.134 - 0.010]
        L = 0.200 + 0.070 * ((i * 4) % 3) / 2 - 0.045 * max(0, e[2])
        cr.append(spike(p, e * 0.62 + np.array([0, 1.0, 0]), L, 0.0165, -e * 0.30 + np.array([0, 0.12, 0])))
        if i % 3 == 0:       # some of them branch
            q = p + norm(e * 0.62 + np.array([0, 1.0, 0])) * L * 0.42
            cr.append(spike(q, e * 1.3 + np.array([0, 0.8, 0]), L * 0.36, 0.0095, (0, 0.3, 0)))
        cs.append((Ball(p, (0.026, 0.020, 0.026)), 0.02))
    base = Union([(Ring(HEAD + [0, 0.076, -0.010], norm((0, 1, 0.08)), 0.122, 0.0150, 1.0, (0.98, 1.12)), 0.015)] + cs + [(vein([HEAD + [s * 0.110, 0.066, 0.060], HEAD + [s * 0.118, 0.010, 0.066], HEAD + [s * 0.104, -0.052, 0.064]], 0.010, 0.004), 0.01) for s in (1, -1)], 0.014).disp(lump, 0.007)
    sp = laid([(0.004, 1.455), (0.012, 1.390), (-0.006, 1.320), (0.006, 1.250), (0.0, 1.180)], 0.004)
    sl = tube([np.array(p) + [0, 0, 0.004] for p in sp], [0.010, 0.030, 0.037, 0.028, 0.008], flat=(1.0, 0.6), n=16)
    ed, rb = [], []
    for s in (1, -1):
        for i, (y, w, L) in enumerate(((1.420, 0.034, 0.055), (1.375, 0.050, 0.080), (1.325, 0.056, 0.092), (1.275, 0.050, 0.080), (1.230, 0.036, 0.060))):
            p, n = on_chest(s * w, y, 0.004)
            ed.append((Ball(p, (0.022, 0.030, 0.016), facing(n)), 0.014))
            rb.append(spike(p, np.array([s * 0.55, 0.10 * (2 - i), 1.0]), L, 0.0100, (-s * 0.75, 0, -0.1)))
    vs = Union([vein(laid([(s * 0.050, y), (s * 0.078, y + dy * 0.6), (s * 0.100, y + dy * 1.4)], 0.001), 0.0075, 0.0030) for s in (1, -1) for y, dy in ((1.400, 0.05), (1.325, 0.01), (1.250, -0.04))])
    o = part
    return [o(k, "Head", "crown", Union(cr), PALE, 1700, 0.0026, 1.1), o(k, "Head", "band", base, GROW, 1100, 0.0030, 0.9), o(k, "spine_03", "split", sl, SAC, 500, 0.0028, 1.0), o(k, "spine_03", "edges", Union(ed, 0.012).disp(lump, 0.006), MEAT, 900, 0.0028, 0.9), o(k, "spine_03", "ribs", Union(rb), PALE, 700, 0.0022, 0.9), o(k, "spine_03", "veins", vs, ooze, 700, 0.0025, 0.7)]


LOOKS = [spore_sense, barbed_hide, bone_magazine, adrenal_surge, hollow_bones, servo_arm, hydraulic_legs, bloom_limb, runner_legs, acid_spit, kindled_spores, leech_bite, chitin_plates, second_heart, rampage, bloom, flies, regenerator, hollow_voice, patient_zero]


def parts():
    return [p for fn in LOOKS for p in fn()]
