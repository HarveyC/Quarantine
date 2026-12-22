"""What hangs off a soldier: the gadgets, the melee weapon on the back, and whatever is left in the pockets.

Gadgets are modelled in place, low on the back, on the hips and over the shoulders, clear of every
class's pack. Pocket items are modelled round the origin, facing +Z, about a quarter over life size so
they read from above; view/gear_kit.gd clips them to the vest. No red cross on anything: it is a
protected emblem."""
import math

import numpy as np

import paint as M
import soldier as S
from sdf import Ball, Box, Cone, F, Half, Plate, Ring, Rod, Union, curve, euler, fbm, frame, mix, norm, rect, ridge, smooth, tube
from worn_armour import CANVAS, CERAMIC, DARK, GLASS, GUN, HEAD, HIP, KNE, LAMP, LIGHT, RUBBER, STEEL, WEB, bolts, buckle, facing, part, torso

SIZE = 2048
skeleton = S.skeleton
BRASS = M.metal("9a7432", 0.35, edge="f0d890", dust=0.1)
RED = M.painted("7a2a20", 0.8, primer="2a201d", dust=0.12)
OLIVE = M.painted("4a4f38", 0.8, primer="2b2822", dust=0.15)
PALE = M.painted("a9a796", 0.7, steel="55534c", primer=None, dust=0.12)


def banded(base, bands, axis=1, wear=0.7, c=(0, 0, 0)):
    """Paint with stripes: [(from, to, colour)] along an axis, measured from c."""
    c = np.asarray(c, F)

    def stripes(x):
        q = (x.P - c) @ np.asarray(axis, F) if np.ndim(axis) else x.P[:, axis] - c[axis]
        for a, b, col in bands:
            on = smooth(a - 0.0006, a + 0.0006, q) * smooth(b + 0.0006, b - 0.0006, q)
            x.col = mix(x.col, np.tile(M.rgb(col), (len(q), 1)), on * 0.92)
    return M.painted(base, wear, primer=None, dust=0.1, stripes=stripes)


def chevrons(base="b08a34", dark="1c1c1b", f=190):
    def fn(c):
        P = c.P
        s = smooth(-0.12, 0.12, np.sin((P[:, 0] + P[:, 1] + P[:, 2]) * f))
        c.col = mix(np.tile(M.rgb(dark), (len(P), 1)).astype(F), M.rgb(base), s)
        c.rough[:] = 0.55
        M.finish(c, 0.15)
    return fn


def cord(pts, r=0.0040, n=24, lay=560):
    return tube(pts, r, n=n).disp(lambda P: (np.sin((P[:, 0] + P[:, 1] * 1.3 + P[:, 2]) * lay) * r * 0.16).astype(F), r)


# --- gadgets ----------------------------------------------------------------------------------

def rig_incinerate():
    """A torch in a hip clip and the fuel bottle it drinks from."""
    k = "rig_incinerate"
    a = HIP + [0.104, -0.020, 0.112]
    d = norm((0.16, -1, 0.10))
    T = frame(d)
    gun = Union([Rod(a, a + d * 0.150, 0.0165, 0.003), Rod(a + d * 0.145, a + d * 0.235, 0.0215, 0.003, 0.0245).cut(Rod(a + d * 0.200, a + d * 0.26, 0.0195, 0.001)), Box(a + d * 0.045 + T @ np.array([0, 0, 0.034]), (0.026, 0.044, 0.060), 0.007, T @ euler(14)), Ring(a + d * 0.075 + T @ np.array([0, 0, 0.024]), T[:, 0], 0.016, 0.003)])
    for i in range(6):
        for j in range(2):
            t = i * math.pi / 3 + j * 0.52
            q = a + d * (0.163 + j * 0.018)
            gun = gun.cut(Rod(q, q + T @ np.array([math.cos(t) * 0.04, 0, math.sin(t) * 0.04]), 0.0052))
    pil = Union([tube([a + d * 0.10 + T @ np.array([0.022, 0, 0]), a + d * 0.21 + T @ np.array([0.031, 0, 0]), a + d * 0.248 + T @ np.array([0.016, 0, 0])], 0.0036, n=8)])
    b = np.array([0.140, 1.010, -0.150])
    e = norm((0.15, 1, -0.05))
    bot = Union([Rod(b - e * 0.085, b + e * 0.075, 0.041, 0.014), Rod(b + e * 0.073, b + e * 0.098, 0.015, 0.003), Ring(b - e * 0.045, e, 0.0415, 0.0035, 2), Ring(b + e * 0.040, e, 0.0415, 0.0035, 2)])
    val = Union([Ring(b + e * 0.104, e, 0.019, 0.0034), Rod(b + e * 0.096, b + e * 0.108, 0.006), Box(b + e * 0.104, (0.036, 0.004, 0.005), 0.001, frame(e)), Box(b + e * 0.085 + [0.018, 0, 0], (0.024, 0.014, 0.014), 0.002)])
    hs = cord([b + e * 0.085 + [0.028, 0, 0], (0.215, 1.085, -0.095), (0.250, 1.040, 0.020), a + [0.006, 0.020, 0.0], a], 0.0072, 22, 420)
    cl = Union([Box(a + d * 0.050 - T @ np.array([0.020, 0, 0]) * 1.0, (0.020, 0.080, 0.046), 0.004, T), Ring(a + d * 0.030, d, 0.0185, 0.0032, 2.4), Ring(a + d * 0.120, d, 0.0185, 0.0032, 2.4)])
    o = part
    return [o(k, "pelvis", "bottle", bot, banded("7a3420", [(-0.018, 0.012, "b9b09a")], e, c=b), 900, 0.0026, 1.1), o(k, "pelvis", "valve", val, STEEL, 420, 0.0018, 0.9), o(k, "pelvis", "hose", hs, RUBBER, 700, 0.0024, 0.8), o(k, "pelvis", "torch", gun, M.metal("57504b", 0.42, heat=0.8, dust=0.1), 1300, 0.0021, 1.2), o(k, "pelvis", "pilot", pil | cl, GUN, 560, 0.0020, 0.8)]


def sig_flashover():
    """Three fat flash canisters on a thigh drop."""
    k = "sig_flashover"
    c = HIP + [0.118, -0.165, 0.030]
    can, cap, pins = [], [], []
    for i in range(3):
        p = c + [0.020 - abs(i - 1) * 0.004, 0.010 - i * 0.004, 0.052 - i * 0.054]
        can.append(Rod(p - [0, 0.060, 0], p + [0, 0.052, 0], 0.0245, 0.005) | Ring(p - [0, 0.044, 0], (0, 1, 0), 0.0245, 0.0026) | Ring(p + [0, 0.036, 0], (0, 1, 0), 0.0245, 0.0026))
        cap += [Rod(p + [0, 0.050, 0], p + [0, 0.066, 0], 0.017, 0.003), Box(p + [0.006, 0.074, 0], (0.012, 0.018, 0.014), 0.002), Box(p + [0.018, 0.045, 0], (0.005, 0.066, 0.012), 0.0015, euler(0, 0, 10))]
        pins.append(Ring(p + [-0.004, 0.076, 0.016], norm((1, 0.3, 0)), 0.0105, 0.0016))
    pan = Union([Plate(rect(0.180, 0.150, 0.02), 0.014, c + [-0.012, 0.010, -0.002], euler(0, 90), e=0.004, bend_x=0.13), Box(c + [-0.010, 0.120, -0.002], (0.012, 0.110, 0.040), 0.003, euler(0, 0, 6))] + [Ring(c + [0.018, -0.022, 0.052 - i * 0.054], (0, 1, 0), 0.0275, 0.003, 4.0) for i in range(3)])
    legs = Ring(HIP + [0.008, -0.185, 0.002], norm((0.12, 1, 0)), 0.106, 0.0035, 5.0, (0.97, 1.04))
    o = part
    return [o(k, "thigh_l", "cans", Union(can), banded("8d8c84", [(-0.026, 0.004, "5a2018"), (0.010, 0.016, "26241f")], c=c + [0, 0.006, 0]), 1100, 0.0024, 1.1), o(k, "thigh_l", "caps", Union(cap), GUN, 700, 0.0019, 0.9), o(k, "thigh_l", "pins", Union(pins), STEEL, 300, 0.0012, 0.5), o(k, "thigh_l", "panel", pan | legs, WEB, 1000, 0.0026)]


def flare_launcher():
    """A stubby break-open tube over the left shoulder, spare flares racked behind it."""
    k = "flare_launcher"
    d = norm((0.06, 0.52, 0.85))
    a = np.array([0.178, 1.560, -0.120])
    T = frame(d)
    tb = Union([Rod(a - d * 0.09, a + d * 0.150, 0.029, 0.004), Rod(a + d * 0.135, a + d * 0.172, 0.036, 0.004, 0.039), Rod(a - d * 0.105, a - d * 0.075, 0.034, 0.005), Ring(a + d * 0.040, d, 0.0295, 0.0035, 1.6), Ring(a - d * 0.030, d, 0.0295, 0.0035, 1.6)]).cut(Rod(a + d * 0.10, a + d * 0.20, 0.0285, 0.001))
    st = Union([Box(a + d * 0.105 + T @ np.array([0, 0, 0.040]), (0.005, 0.030, 0.022), 0.001, T), Box(a - d * 0.05 + T @ np.array([0, 0, 0.036]), (0.022, 0.030, 0.014), 0.003, T), Box((0.168, 1.500, -0.115), (0.036, 0.095, 0.048), 0.006, euler(-12)), Rod((0.142, 1.548, -0.120), (0.205, 1.548, -0.120), 0.013, 0.002, sides=8)])
    fl = []
    tip = []
    for i in range(3):
        p = np.array([0.205 - i * 0.006, 1.400 - i * 0.002, -0.125 - i * 0.034])
        fl.append(Rod(p - [0, 0.062, 0], p + [0, 0.046, 0], 0.0145, 0.002))
        tip += [Rod(p + [0, 0.044, 0], p + [0, 0.066, 0], 0.0160, 0.004), Rod(p - [0, 0.066, 0], p - [0, 0.052, 0], 0.0158, 0.002)]
    rk = Union([Box((0.196, 1.380, -0.158), (0.012, 0.086, 0.110), 0.004, euler(0, 10))] + [Ring((0.205 - i * 0.006, 1.375 - i * 0.002, -0.125 - i * 0.034), (0, 1, 0), 0.0165, 0.0026, 4) for i in range(3)])
    shell = Rod(a + d * 0.095, a + d * 0.108, 0.0275, 0.002)
    o = part
    return [o(k, "spine_03", "tube", tb, OLIVE, 900, 0.0024, 1.2), o(k, "spine_03", "mount", st | rk, GUN, 1100, 0.0022), o(k, "spine_03", "flares", Union(fl), M.painted("8f2f22", 0.5, primer=None, dust=0.1), 420, 0.0022, 1.0), o(k, "spine_03", "caps", Union(tip), BRASS, 400, 0.0020, 0.8), o(k, "spine_03", "round", shell, M.glowing("8a4020", 2, 0.35), 60, 0.0022, 0.7)]


def rig_suppress():
    """A drum of belted rounds on the back of the hip, the belt fed round to the hand."""
    k = "rig_suppress"
    c = np.array([-0.075, 1.020, -0.215])
    n = norm((-0.30, 0.0, -1))
    T = facing(n)
    dr = Union([Rod(c - n * 0.045, c + n * 0.045, 0.088, 0.006), Rod(c + n * 0.043, c + n * 0.055, 0.062, 0.004), Rod(c + n * 0.053, c + n * 0.066, 0.024, 0.003, sides=6)])
    for i in range(10):
        t = i * math.pi / 5
        u = T @ np.array([math.cos(t), math.sin(t), 0])
        dr = dr.cut(Box(c + n * 0.050 + u * 0.074, (0.020, 0.008, 0.02), 0.002, T @ euler(0, 0, math.degrees(t))))
        dr = dr | Rod(c - n * 0.046 + u * 0.087, c + n * 0.046 + u * 0.087, 0.006, 0.002)
    ft = Union([Box(c + T @ np.array([-0.060, 0.080, 0]), (0.060, 0.045, 0.080), 0.006, T @ euler(0, 0, 38), ch=0.006), Box(c + T @ np.array([0.0, 0.0, -0.052]), (0.120, 0.070, 0.016), 0.004, T)])
    pts = curve([c + T @ np.array([-0.050, 0.095, 0]), (-0.165, 1.135, -0.160), (-0.222, 1.105, -0.060), (-0.226, 1.060, 0.045), (-0.190, 1.045, 0.130), (-0.130, 1.075, 0.190)], 27)
    br, lk, tp = [], [], []
    for i in range(1, len(pts)):
        p, q = np.asarray(pts[i]), np.asarray(pts[i]) - pts[i - 1]
        f = norm(q)
        up = norm(np.array([0, 1, 0]) - f * f[1])
        br.append(Rod(p - up * 0.030, p + up * 0.014, 0.0072, 0.0012) | Rod(p + up * 0.013, p + up * 0.022, 0.0068, 0.001, 0.0048))
        tp.append(Cone(p + up * 0.020, p + up * 0.040, 0.0045, 0.0012))
        lk.append(Cone(p - f * 0.007 - up * 0.004, p + f * 0.007 - up * 0.004, 0.0084, flat=(1, 1)).both(Box(p - up * 0.004, (0.1, 0.012, 0.1), 0.001, frame(up))))
    o = part
    return [o(k, "pelvis", "drum", dr, OLIVE, 1300, 0.0026, 1.1), o(k, "pelvis", "feed", ft, GUN, 340, 0.0024), o(k, "pelvis", "brass", Union(br), BRASS, 1700, 0.0018, 0.8), o(k, "pelvis", "tips", Union(tp), M.metal("8a4a2c", 0.35, edge="e0a080", dust=0), 700, 0.0014, 0.5), o(k, "pelvis", "links", Union(lk), GUN, 900, 0.0018, 0.6)]


def sentry_turret():
    """A folded gun on three legs, riding high behind the neck."""
    k = "sentry_turret"
    c = np.array([0.0, 1.640, -0.275])
    bd = Union([Box(c, (0.130, 0.082, 0.130), 0.006, ch=0.014), Box(c + [0, 0.046, -0.010], (0.076, 0.020, 0.090), 0.004, ch=0.005), Box(c + [0.080, 0.0, -0.004], (0.040, 0.060, 0.080), 0.005, ch=0.006)])
    bd = bd.cut(Union([Box(c + [-0.066, 0.012 - i * 0.012, -0.020], (0.010, 0.005, 0.060), 0.001) for i in range(3)]))
    gn = []
    for s in (1, -1):
        g = c + [s * 0.030, -0.004, 0.050]
        gn += [Rod(g + [0, 0, -0.12], g + [0, 0, 0.0], 0.0135, 0.003).at((0, 0, -0.175)), Rod(c + [s * 0.030, -0.004, -0.06], c + [s * 0.030, -0.004, -0.250], 0.0095, 0.002).cut(Rod(c + [s * 0.030, -0.004, -0.22], c + [s * 0.030, -0.004, -0.26], 0.0055, 0.0005)), Ring(c + [s * 0.030, -0.004, -0.235], (0, 0, 1), 0.0105, 0.003, 1.6)]
    gn = Union([gn[1], gn[2], gn[4], gn[5], Rod(c + [0.030, -0.004, -0.058], c + [0.030, -0.004, -0.135], 0.0165, 0.003), Rod(c + [-0.030, -0.004, -0.058], c + [-0.030, -0.004, -0.135], 0.0165, 0.003)])
    ey = Union([Rod(c + [0, 0.030, -0.060], c + [0, 0.030, -0.082], 0.017, 0.003)])
    lg = []
    hub = c + [0, -0.070, 0.0]
    lg += [Rod(hub, hub + [0, 0.035, 0], 0.036, 0.004), Rod(hub - [0, 0.014, 0], hub + [0, 0.004, 0], 0.046, 0.004, sides=6)]
    for a in (30, 150, 270):
        t = math.radians(a)
        p = hub + [math.cos(t) * 0.044, -0.006, math.sin(t) * 0.030]
        q = p + [math.cos(t) * 0.075, -0.085 if a != 270 else -0.075, math.sin(t) * 0.030 - (0.02 if a == 270 else 0)]
        r = q + [math.cos(t) * 0.004, 0.125, math.sin(t) * 0.018]
        lg += [Rod(p, q, 0.0095, 0.002, sides=6), Rod(q, r, 0.0070, 0.002), Ball(q, 0.0135), Box(r, (0.030, 0.010, 0.030), 0.003)]
    st = Union([Box((s * 0.062, 1.560, -0.240), (0.022, 0.100, 0.012), 0.003, euler(14, 0, s * 10)) for s in (1, -1)])
    o = part
    return [o(k, "spine_03", "body", bd, banded("5d6158", [(0.030, 0.038, "b08a34")], 1, c=c), 700, 0.0026, 1.2), o(k, "spine_03", "guns", gn, GUN, 900, 0.0020, 1.0), o(k, "spine_03", "legs", Union(lg), STEEL, 1100, 0.0024, 0.8), o(k, "spine_03", "eye", ey, DARK, 160, 0.0022), o(k, "spine_03", "lens", Rod(c + [0, 0.030, -0.080], c + [0, 0.030, -0.085], 0.0135, 0.001), LIGHT, 60, 0.0018), o(k, "spine_03", "strap", st, WEB, 200)]


def sig_lockdown():
    """Four perimeter stakes in a quiver, each with a beam head that watches a line."""
    k = "sig_lockdown"
    ax = norm((0.30, 1, 0.06))
    b = np.array([0.120, 1.250, -0.330])
    T = frame(ax)
    q = Union([Box(b + ax * 0.02, (0.130, 0.260, 0.060), 0.010, T), Ring(b + ax * 0.130, ax, 0.052, 0.0055, 1.5, (1.28, 0.62)), Box(b + ax * -0.05, (0.136, 0.022, 0.066), 0.003, T), Box(b + ax * 0.06, (0.136, 0.022, 0.066), 0.003, T)])
    pol, hd, gl = [], [], []
    for i in range(4):
        p = b + T @ np.array([-0.045 + i * 0.030, 0.120, 0.008 * (1 if i % 2 else -1)])
        h = p + ax * (0.150 + 0.028 * ((i * 2) % 3))
        pol += [Rod(p - ax * 0.02, h, 0.0072, 0.001)]
        hd += [Rod(h, h + ax * 0.058, 0.0135, 0.003, sides=6), Rod(h + ax * 0.056, h + ax * 0.076, 0.0105, 0.003, 0.004), Ring(h + ax * 0.006, ax, 0.0135, 0.0026)]
        gl.append(Rod(h + ax * 0.024, h + ax * 0.034, 0.0143, 0.001, sides=6))
    o = part
    return [o(k, "spine_03", "quiver", q, CANVAS, 700, 0.0028, detail=S.weave), o(k, "spine_03", "poles", Union(pol), STEEL, 300, 0.0022, 0.7), o(k, "spine_03", "heads", Union(hd), DARK, 800, 0.0019, 1.0), o(k, "spine_03", "beams", Union(gl), LIGHT, 200, 0.0016, 0.7)]


def rig_breach():
    """A door frame's worth of shaped charge, folded in half across the small of the back."""
    k = "rig_breach"
    c = np.array([0.0, 1.030, -0.232])
    T = euler(4, 180)
    fr = Plate(rect(0.330, 0.170, 0.026), 0.018, c, T, e=0.004, bend_x=0.42).cut(Plate(rect(0.250, 0.092, 0.012), 0.1, c, T, bend_x=0.42))
    f2 = Plate(rect(0.318, 0.158, 0.024), 0.014, c + T @ np.array([0, -0.006, 0.018]), T, e=0.003, bend_x=0.42).cut(Plate(rect(0.256, 0.098, 0.012), 0.1, c, T, bend_x=0.42))
    ex = Union([Plate(rect(0.292, 0.018, 0.003), 0.016, c + T @ np.array([0, y, 0.028]), T, e=0.004, bend_x=0.42) for y in (0.058, -0.070)] + [Plate(rect(0.018, 0.128, 0.003), 0.016, c + T @ np.array([x, -0.006, 0.028 - x * x / 0.84]), T @ euler(0, math.degrees(x / 0.42)), e=0.004) for x in (-0.143, 0.143)])
    det = Union([Box(c + T @ np.array([0.0, 0.0, 0.020]), (0.076, 0.058, 0.034), 0.004, T, ch=0.005), Box(c + T @ np.array([0, 0.040, 0.012]), (0.020, 0.050, 0.010), 0.002, T), Box(c + T @ np.array([0, -0.045, 0.012]), (0.020, 0.040, 0.010), 0.002, T)])
    det = det.cut(Box(c + T @ np.array([-0.012, 0.008, 0.040]), (0.034, 0.018, 0.012), 0.001, T))
    wr = Union([cord([c + T @ np.array([s * 0.034, 0.010, 0.030]), c + T @ np.array([s * 0.070, 0.030, 0.034]), c + T @ np.array([s * 0.100, 0.018, 0.022]), c + T @ np.array([s * 0.138, 0.030, 0.026])], 0.0034, 14) for s in (1, -1)])
    sc = Box(c + T @ np.array([-0.012, 0.008, 0.035]), (0.032, 0.016, 0.004), 0.001, T)
    kn = Union(bolts(c + T @ np.array([0.022, -0.006, 0.036]), T, [(0, 0.012), (0, -0.010)], 0.0055, 0.008))
    ht = Union([Box((s * 0.150, 1.075, -0.190), (0.030, 0.060, 0.050), 0.004, euler(0, s * 24)) for s in (1, -1)])
    o = part
    return [o(k, "pelvis", "frame", fr | f2, OLIVE, 900, 0.0028), o(k, "pelvis", "charge", ex, M.painted("9a8a5e", 0.4, steel="6b5c3a", rough=0.8, primer=None, dust=0.1), 560, 0.0026), o(k, "pelvis", "box", det | kn, DARK, 600, 0.0020, 1.2), o(k, "pelvis", "wire", wr, M.rubber("5a1f18", 0.6, dust=0.1), 420, 0.0016, 0.6), o(k, "pelvis", "screen", sc, LAMP, 40, 0.0016), o(k, "pelvis", "straps", ht, WEB, 160)]


def sig_bring_down():
    """A demolition satchel: sticks of the stuff, a reel of cord, and the plunger."""
    k = "sig_bring_down"
    c = np.array([0.232, 0.940, -0.070])
    T = euler(0, 78, 0)
    w = lambda x, y, z: c + T @ np.array([x, y, z], float)
    bag = Union([Box(c, (0.170, 0.150, 0.066), 0.016, T), (Box(w(0, -0.055, 0.004), (0.150, 0.040, 0.070), 0.014, T), 0.01)]).disp(lambda P: S.drape(P, 14, (1, 0.8, 1), 0.007, 2), 0.007)
    flap = Union([Box(w(0, 0.055, 0.012), (0.178, 0.060, 0.070), 0.010, T), Box(w(-0.045, 0.012, 0.040), (0.022, 0.060, 0.007), 0.002, T), Box(w(0.045, 0.012, 0.040), (0.022, 0.060, 0.007), 0.002, T)])
    bk = Union([buckle(w(x, 0.000, 0.045), T, 0.032, 0.022) for x in (-0.045, 0.045)])
    st, en = [], []
    for i in range(4):
        p = w(-0.052 + i * 0.035, 0.085, -0.006 + 0.010 * (i % 2))
        u = norm(T @ np.array([-0.08 + 0.06 * i, 1, 0.0]))
        st.append(Rod(p, p + u * 0.075, 0.0155, 0.003))
        en += [Rod(p + u * 0.073, p + u * 0.080, 0.0120, 0.002), Rod(p + u * 0.078, p + u * 0.096, 0.0040, 0.001)]
    band = Union([Box(w(0, 0.125, 0), (0.150, 0.012, 0.046), 0.004, T)])
    r = w(0.0, -0.035, 0.062)
    n = T @ np.array([0, 0, 1.0])
    reel = Union([Rod(r - n * 0.018, r - n * 0.013, 0.042, 0.002), Rod(r + n * 0.013, r + n * 0.018, 0.042, 0.002), Rod(r + n * 0.016, r + n * 0.026, 0.010, 0.002, sides=6)])
    wound = Rod(r - n * 0.013, r + n * 0.013, 0.034, 0.002).disp(lambda P: (np.sin((P @ F(n)) * 1500) * 0.0014).astype(F), 0.002)
    fuse = cord([r + T @ np.array([0.030, 0.010, 0]), w(0.085, 0.030, 0.050), w(0.075, 0.150, 0.030), w(0.030, 0.185, 0.004), w(-0.015, 0.178, 0.004)], 0.0032, 20)
    sl = tube([w(-0.080, 0.070, -0.020), (0.235, 1.110, -0.120), (0.190, 1.090, -0.130)], 0.012, flat=(1, 0.3), n=8)
    o = part
    return [o(k, "pelvis", "bag", bag, CANVAS, 700, 0.0030, detail=S.weave), o(k, "pelvis", "flap", flap | sl, M.cloth("5d5642", var=0.3, fade="9a9278", dust=0.2), 500, 0.0026, detail=S.weave), o(k, "pelvis", "buckles", bk, GUN, 260, 0.0016, 0.8), o(k, "pelvis", "sticks", Union(st), RED, 420, 0.0022, 1.0), o(k, "pelvis", "caps", Union(en + [band]), GUN, 360, 0.0018, 0.8), o(k, "pelvis", "reel", reel, STEEL, 420, 0.0020, 0.9), o(k, "pelvis", "cord", wound | fuse, M.rubber("8a6a2a", 0.7, dust=0.1), 700, 0.0016, 0.8)]


def sig_death_sweep():
    """A long curved blade in a scabbard across the small of the back."""
    k = "sig_death_sweep"
    P = [(-0.300, 0.905, -0.200), (-0.150, 0.960, -0.235), (0.030, 1.050, -0.245), (0.180, 1.160, -0.235), (0.300, 1.285, -0.205)]
    sc = tube(P[:4], [0.014, 0.022, 0.025, 0.026], flat=(0.42, 1.25), z=(0, 1, -0.4), n=16, k=0.003)
    e = norm(np.array(P[3]) - P[2])
    q = np.array(P[3])
    thr = Union([Ring(q, e, 0.026, 0.0055, 2.2, (0.62, 1.30)), Ring(np.array(P[1]), norm(np.array(P[2]) - P[1]), 0.024, 0.0045, 2.6, (0.60, 1.30)), Cone(P[0], np.array(P[0]) - e * 0.028, 0.013, 0.006, (0.5, 1.2), (0, 1, -0.4))])
    gd = Union([Ball(q + e * 0.022, (0.040, 0.046, 0.007), facing(e)), Ring(q + e * 0.022, e, 0.036, 0.0045, 1, (1.0, 1.15))])
    hl = tube([q + e * 0.025, q + e * 0.090 + [0.004, 0.006, 0.004], q + e * 0.175 + [0.014, 0.022, 0.016]], [0.0125, 0.0120, 0.0135], flat=(0.8, 1.15), n=8).disp(lambda X: (np.abs(np.sin((X @ F(e)) * 260)) * 0.0028 + np.sin((X @ F(e)) * 260 + X[:, 2] * 200) * 0.0008).astype(F), 0.004)
    pm = Ball(q + e * 0.185 + [0.015, 0.024, 0.017], (0.017, 0.017, 0.013), facing(e))
    st = Union([Box((s * 0.105, 1.045 + s * 0.045, -0.212), (0.026, 0.105, 0.012), 0.003, euler(0, 0, s * 8)) for s in (1, -1)])
    o = part
    return [o(k, "pelvis", "scabbard", sc, M.leather("2c211b", dust=0.15), 700, 0.0026, 1.1), o(k, "pelvis", "fittings", Union([thr, gd, pm]), STEEL, 800, 0.0020, 1.0), o(k, "pelvis", "hilt", hl, M.leather("54201a", dust=0.1), 420, 0.0020, 1.1), o(k, "pelvis", "straps", st, WEB, 160)]


def adrenal_pump():
    """A bellows pump on the upper arm that pushes what it holds straight into the neck."""
    k = "adrenal_pump"
    a = S.SHO + [0.165, 0.0, 0.0]
    up = np.array([0, 0.078, 0.0])
    cyl = Union([Rod(a + up + [-0.050, 0, 0.014], a + up + [0.040, 0, 0.014], 0.0215, 0.004), Rod(a + up + [-0.050, 0, -0.026], a + up + [0.020, 0, -0.026], 0.0140, 0.003)])
    bel = Rod(a + up + [0.036, 0, 0.014], a + up + [0.086, 0, 0.014], 0.020, 0.003).disp(lambda P: (np.sin(P[:, 0] * 900) * 0.0032).astype(F), 0.004)
    wk = Union([Plate(rect(0.160, 0.084, 0.012), 0.009, a + [0.010, 0.060, 0], euler(-90), e=0.002, bend_y=0.066), Rod(a + up + [0.084, 0, 0.014], a + up + [0.095, 0, 0.014], 0.023, 0.003), Ring(a + up + [-0.028, 0, 0.014], (1, 0, 0), 0.022, 0.003, 2), Ring(a + up + [0.018, 0, 0.014], (1, 0, 0), 0.022, 0.003, 2), Rod(a + up + [0.0, 0.010, -0.026], a + up + [0.0, 0.026, -0.026], 0.0150, 0.002)])
    st = Union([Ring(a + [-0.040, 0, 0], (1, 0, 0), 0.0680, 0.0034, 4), Ring(a + [0.060, 0, 0], (1, 0, 0), 0.0630, 0.0034, 4)])
    gg = Rod(a + up + [0.0, 0.025, -0.026], a + up + [0.0, 0.028, -0.026], 0.0125, 0.001)
    hs = Union([cord([a + up + [-0.050, 0, 0.014], (0.262, 1.590, -0.045), (0.195, 1.615, -0.030), (0.125, 1.590, -0.040), (0.072, 1.600, -0.040)], 0.0052, 18, 500), cord([a + up + [-0.050, 0, -0.026], (0.268, 1.575, -0.100), (0.190, 1.595, -0.105), (0.120, 1.580, -0.095), (0.064, 1.605, -0.075)], 0.0042, 18, 500)])
    dose = Rod(a + up + [-0.030, 0.0, 0.0145], a + up + [0.012, 0, 0.0145], 0.0222, 0.001)
    o = part
    return [o(k, "upperarm_l", "tanks", cyl, STEEL, 500, 0.0020, 1.1), o(k, "upperarm_l", "bellows", bel, RUBBER, 500, 0.0016, 0.9), o(k, "upperarm_l", "works", wk, DARK, 700, 0.0021, 1.1), o(k, "upperarm_l", "straps", st, WEB, 260, 0.0024, 0.7), o(k, "upperarm_l", "gauge", gg, LAMP, 50, 0.0016, 0.7), o(k, "spine_03", "lines", hs, M.rubber("4a1a18", 0.5, dust=0.1), 800, 0.0018, 0.7), o(k, "upperarm_l", "dose", dose, blood, 160, 0.0020, 0.9)]


def blood(c):
    """Dark glass with something thick in it."""
    n = fbm(c.P, 26, 3)
    c.col = mix(np.tile(M.rgb("3a0c0c"), (len(c.P), 1)).astype(F), M.rgb("8a2420"), smooth(0.35, 0.75, n))
    c.col = mix(c.col, M.rgb("d8a8a0"), smooth(0.95, 0.99, ridge(c.P, 30, 1, s=(1, 0.2, 1))) * 0.4)
    c.rough[:] = 0.08


def rig_siphon():
    """Drawn blood, racked round the belt in glass, with the needle that drew it."""
    k = "rig_siphon"
    gl, cap, clip_ = [], [], []
    for i in range(7):
        a = math.radians(-54 + i * 18 + 34)
        n = norm((math.sin(a), 0, math.cos(a) * 0.9))
        p = np.array([math.sin(a) * 0.206, 1.022 - 0.004 * (i % 2), math.cos(a) * 0.180 - 0.020])
        gl.append(Rod(p - [0, 0.036, 0], p + [0, 0.036, 0], 0.0135, 0.005))
        cap += [Rod(p + [0, 0.034, 0], p + [0, 0.052, 0], 0.0145, 0.002), Rod(p - [0, 0.044, 0], p - [0, 0.034, 0], 0.0145, 0.003), Rod(p + [0, 0.050, 0], p + [0, 0.060, 0], 0.0055, 0.001)]
        clip_ += [Ring(p + [0, 0.006, 0], (0, 1, 0), 0.0150, 0.0024, 3.4), Box(p - n * 0.016, (0.028, 0.060, 0.010), 0.002, facing(n))]
    lp = cord([(0.206, 1.085, -0.045), (0.190, 1.115, 0.040), (0.120, 1.105, 0.150), (0.050, 1.082, 0.175)], 0.0036, 18)
    dr = np.array([0.205, 0.985, -0.095])
    d = norm((0.12, -1, -0.05))
    drill = Union([Rod(dr, dr + d * 0.085, 0.0190, 0.004), Rod(dr + d * 0.083, dr + d * 0.105, 0.0130, 0.003, 0.006), Rod(dr - d * 0.014, dr + d * 0.002, 0.0145, 0.003), Ring(dr - d * 0.020, (0, 0, 1), 0.0120, 0.0032)])
    ndl = Rod(dr + d * 0.103, dr + d * 0.180, 0.0030, 0.0005, 0.0010)
    o = part
    return [o(k, "pelvis", "vials", Union(gl), blood, 700, 0.0021, 1.1), o(k, "pelvis", "caps", Union(cap), STEEL, 900, 0.0018, 0.8), o(k, "pelvis", "clips", Union(clip_), M.leather("2c211b", dust=0.15), 800, 0.0020, 0.8), o(k, "pelvis", "line", lp, M.rubber("4a1a18", 0.5, dust=0.1), 300, 0.0018, 0.6), o(k, "pelvis", "drill", drill, DARK, 500, 0.0021, 1.0), o(k, "pelvis", "needle", ndl, STEEL, 60, 0.0012, 0.5)]


def sig_vent():
    """Two exhaust stacks off the small of the back, scorched where the heat comes out."""
    k = "sig_vent"
    sk, hot, lou = [], [], []
    for s in (1, -1):
        p = [np.array([s * 0.060, 1.075, -0.205]), np.array([s * 0.095, 1.030, -0.255]), np.array([s * 0.150, 0.975, -0.290]), np.array([s * 0.205, 0.945, -0.315])]
        d = norm(p[3] - p[2])
        t = tube(p, [0.030, 0.031, 0.034, 0.038], n=10, k=0.004) | Ring(p[3], d, 0.038, 0.0055, 1.2) | Ring(p[1], norm(p[2] - p[0]), 0.034, 0.0040, 1.6)
        t = t.cut(Half(p[3] + d * 0.004, -d)).cut(Rod(p[2] + (p[3] - p[2]) * 0.2, p[3] + d * 0.03, 0.0315, 0.002, 0.0335))
        sk.append(t)
        hot.append(Rod(p[2] + (p[3] - p[2]) * 0.18, p[2] + (p[3] - p[2]) * 0.30, 0.0315, 0.001))
        T = facing(d)
        c = p[2] + (p[3] - p[2]) * 0.72
        lou += [Box(c + T @ np.array([0, y, 0]), (math.sqrt(max(0, 0.034 ** 2 - y * y)) * 2, 0.0035, 0.016), 0.001, T @ euler(24)) for y in (-0.020, -0.007, 0.007, 0.020)]
    man = Union([Box((0, 1.075, -0.212), (0.140, 0.080, 0.056), 0.008, ch=0.010), Rod((-0.020, 1.115, -0.215), (-0.020, 1.135, -0.215), 0.012, 0.002, sides=6), Rod((0.022, 1.110, -0.215), (0.022, 1.128, -0.215), 0.009, 0.002)])
    for i in range(4):
        man = man.cut(Box((0, 1.055 + i * 0.013, -0.242), (0.090, 0.005, 0.012), 0.001))
    o = part
    return [o(k, "pelvis", "stacks", Union(sk), M.metal("6a5c52", 0.40, edge="b8a898", heat=1.0, dust=0.1), 1500, 0.0024, 1.1), o(k, "pelvis", "louvres", Union(lou), GUN, 420, 0.0018, 0.8), o(k, "pelvis", "hot", Union(hot), M.glowing("d0662a", 2, 0.35), 160, 0.0024, 0.7), o(k, "pelvis", "manifold", man, DARK, 560, 0.0024, 1.1)]


def rig_stim():
    """A pump-action injector and its spare charges, on the front of the thigh."""
    k = "rig_stim"
    c = HIP + [0.052, -0.190, 0.116]
    T = euler(-3, 26)
    w = lambda x, y, z: c + T @ np.array([x, y, z], float)
    d = T @ np.array([0.0, -1, 0.0])
    pn = Union([Plate(rect(0.112, 0.168, 0.016), 0.012, c, T, e=0.003, bend_x=0.11), Ring(HIP + [0.008, -0.150, 0.002], norm((0.12, 1, 0)), 0.107, 0.0035, 4.6, (0.97, 1.04)), Ring(HIP + [0.008, -0.235, 0.002], norm((0.12, 1, 0)), 0.100, 0.0035, 4.6, (0.97, 1.04))])
    g = w(-0.022, 0.052, 0.026)
    inj = Union([Rod(g, g + d * 0.100, 0.0170, 0.003), Rod(g + d * 0.098, g + d * 0.122, 0.0120, 0.003, 0.0065), Box(g - d * 0.004 + T @ np.array([0, 0, 0.004]), (0.040, 0.026, 0.030), 0.005, T), Rod(g - d * 0.040, g - d * 0.004, 0.0065), Rod(g - d * 0.050, g - d * 0.038, 0.0155, 0.003)])
    win = Rod(g + d * 0.022, g + d * 0.078, 0.0178, 0.001)
    sp, cp, lp = [], [], []
    for i in range(3):
        q = w(0.012 + i * 0.022, 0.050, 0.020 - i * 0.004)
        sp.append(Rod(q, q + d * 0.066, 0.0092, 0.003))
        cp += [Rod(q - d * 0.010, q + d * 0.004, 0.0100, 0.002), Rod(q + d * 0.064, q + d * 0.074, 0.0070, 0.002, 0.004)]
        lp.append(Ring(q + d * 0.034, d, 0.0105, 0.0020, 4))
    o = part
    serum = M.glowing("c8b27a", 2, 0.10, 0.1)
    return [o(k, "thigh_l", "panel", pn, WEB, 700, 0.0026, detail=S.weave), o(k, "thigh_l", "injector", inj, PALE, 700, 0.0019, 1.3), o(k, "thigh_l", "window", win, serum, 120, 0.0019, 0.9), o(k, "thigh_l", "spares", Union(sp), serum, 300, 0.0017, 0.9), o(k, "thigh_l", "caps", Union(cp), GUN, 420, 0.0015, 0.7), o(k, "thigh_l", "loops", Union(lp), WEB, 260, 0.0015, 0.6)]


def sig_quarantine_field():
    """A field projector: a dish and four prongs on a mast over the right shoulder."""
    k = "sig_quarantine_field"
    m0, m1 = np.array([-0.165, 1.440, -0.200]), np.array([-0.190, 1.680, -0.200])
    u = norm(m1 - m0)
    c = m1 + u * 0.035
    d = norm((-0.18, 0.22, 1))
    T = facing(d)
    mast = Union([Rod(m0, m1, 0.0125, 0.002), Rod(m0 - u * 0.04, m0 + u * 0.06, 0.022, 0.003, sides=8), Ring(m0 + u * 0.13, u, 0.0135, 0.0035, 1.8), Box(m0 + [0.018, 0.0, 0.012], (0.050, 0.070, 0.050), 0.005, ch=0.005), Rod(c - d * 0.055, c - d * 0.02, 0.026, 0.004), Box(m1 + u * 0.012 - d * 0.034, (0.024, 0.050, 0.030), 0.004, T)])
    dish = Ball(c + d * 0.075, 0.100).shell(-0.004, 0.003).both(Rod(c - d * 0.04, c + d * 0.018, 0.068, 0.001), 0.001)
    rim = Union([Ring(c + d * 0.0175, d, 0.0675, 0.0045)])
    pr = []
    for i in range(4):
        t = math.pi / 4 + i * math.pi / 2
        e = T @ np.array([math.cos(t), math.sin(t), 0])
        pr += [tube([c + d * 0.016 + e * 0.068, c + d * 0.055 + e * 0.074, c + d * 0.090 + e * 0.048], [0.0058, 0.0050, 0.0034], n=8), Ball(c + d * 0.090 + e * 0.048, 0.0072)]
    fd = Union([Rod(c - d * 0.02, c + d * 0.046, 0.0060), Ring(c + d * 0.026, d, 0.0130, 0.0030)])
    core = Union([Ball(c + d * 0.055, 0.0165)])
    cb = cord([m0 + [0.02, -0.03, 0.02], m0 + [0.045, 0.06, 0.005], m0 + [0.018, 0.16, -0.02], c - d * 0.054], 0.0050, 18, 480)
    o = part
    return [o(k, "spine_03", "mast", mast, DARK, 900, 0.0023, 1.0), o(k, "spine_03", "dish", dish, PALE, 700, 0.0022, 1.2), o(k, "spine_03", "prongs", Union([rim, fd] + pr), STEEL, 1100, 0.0018, 0.9), o(k, "spine_03", "core", core, LIGHT, 140, 0.0020, 0.8), o(k, "spine_03", "cable", cb, RUBBER, 340, 0.0020, 0.6)]


def deployable_cover():
    """A slatted barricade, folded flat and slung below the pack."""
    k = "deployable_cover"
    c = np.array([0.0, 0.960, -0.268])
    T = euler(6, 180)
    w = lambda x, y, z: c + T @ np.array([x, y, z], float)
    sl = []
    for i in range(5):
        y = 0.128 - i * 0.064
        s = Plate(rect(0.400, 0.056, 0.010), 0.018, w(0, y, 0.002), T, e=0.003, ch=0.004)
        for x in (-0.110, 0.0, 0.110):
            s = s.cut(Plate(rect(0.070, 0.016, 0.005), 0.012, w(x, y, 0.012), T, e=0.001))
        sl.append(s)
    bk = [Plate(rect(0.388, 0.312, 0.012), 0.014, w(0, 0, -0.020), T, e=0.003)]
    rail = [Box(w(x, 0, -0.004), (0.022, 0.336, 0.036), 0.004, T, ch=0.004) for x in (-0.204, 0.204)]
    hn = [Rod(w(x, y, 0.004) - T @ np.array([0.012, 0, 0]), w(x, y, 0.004) + T @ np.array([0.012, 0, 0]), 0.0105, 0.002) for x in (-0.190, 0.190) for y in (0.096, 0.032, -0.032, -0.096)]
    ft = [Box(w(x, -0.186, -0.002), (0.052, 0.040, 0.050), 0.005, T, ch=0.006) for x in (-0.150, 0.150)]
    hd = tube([w(-0.050, 0.166, 0), w(-0.040, 0.200, 0.004), w(0.040, 0.200, 0.004), w(0.050, 0.166, 0)], 0.0080, n=12)
    sg = Union([Box((s * 0.120, 1.115, -0.222), (0.028, 0.130, 0.012), 0.003, euler(-20, 0, s * 4)) for s in (1, -1)])

    def warn(x):
        q = (x.P - F(c)) @ F(T)
        s = smooth(-0.12, 0.12, np.sin((q[:, 0] + q[:, 1]) * 150))
        on = smooth(0.098, 0.100, np.abs(q[:, 1]))
        x.col = mix(x.col, mix(np.tile(M.rgb("1c1c1b"), (len(s), 1)), M.rgb("a9802a"), s), on * 0.85)
    o = part
    return [o(k, "pelvis", "slats", Union(sl), M.painted("565c58", 0.95, primer="3a2f28", dust=0.25, stripes=warn), 1100, 0.0028, 1.0), o(k, "pelvis", "back", Union(bk + rail), DARK, 500, 0.0030, 0.8), o(k, "pelvis", "hinges", Union(hn + ft + [hd]), STEEL, 900, 0.0022, 0.8), o(k, "pelvis", "straps", sg, WEB, 160)]


# --- melee, slung on the back ------------------------------------------------------------------

def reaper_blade():
    """The Reaper's cleaver, bare on a back mount: a bone edge set in black steel."""
    k = "reaper_blade"
    ax = norm((-0.62, 1.0, 0.0))
    c = np.array([0.055, 1.330, -0.362])
    T = np.stack([np.cross(ax, (0, 0, -1)), ax, (0, 0, -1)], 1).astype(float)
    w = lambda x, y, z=0.0: c + T @ np.array([x, y, z], float)
    bl = Plate([(-0.020, -0.300), (0.024, -0.390), (0.052, -0.340), (0.060, -0.10), (0.046, 0.090), (0.020, 0.120), (-0.024, 0.120), (-0.030, 0.0)], 0.013, c, T, e=0.002, ch=0.005)
    bl = bl.cut(Union([Rod(w(-0.002, y, -0.03), w(-0.002, y, 0.03), 0.010) for y in (-0.02, -0.075, -0.130)]))
    ed = Plate([(0.036, -0.360), (0.050, -0.330), (0.074, -0.100), (0.058, 0.060), (0.040, 0.075), (0.048, -0.100), (0.040, -0.320)], 0.006, c, T, e=0.0015).disp(lambda P: (fbm(P, 90, 2) - 0.5) * 0.005, 0.003)
    hl = tube([w(-0.002, 0.120), w(-0.004, 0.200), w(0.004, 0.290)], [0.0125, 0.0120, 0.0140], n=8).disp(lambda X: (np.abs(np.sin((X @ F(ax)) * 250)) * 0.0026).astype(F), 0.003)
    gd = Union([Box(w(0.004, 0.118), (0.092, 0.020, 0.028), 0.004, T, ch=0.004), Ball(w(0.004, 0.298), 0.0175)])
    mt = Union([Box(w(0.0, -0.030, -0.022), (0.090, 0.040, 0.024), 0.004, T), Box(w(0.0, -0.200, -0.022), (0.090, 0.040, 0.024), 0.004, T), Ring(w(0.010, -0.030, 0), ax, 0.044, 0.0036, 3, (1.0, 0.36)), Ring(w(0.014, -0.200, 0), ax, 0.044, 0.0036, 3, (1.0, 0.36))])
    o = part
    return [o(k, "spine_03", "blade", bl, M.metal("2b2d30", 0.32, edge="b8bcc0", dust=0.1), 600, 0.0026, 1.2), o(k, "spine_03", "edge", ed, M.bone("c4b896", dust=0.1), 420, 0.0020, 1.1), o(k, "spine_03", "hilt", hl, M.leather("3a2a22", dust=0.1), 360, 0.0021, 1.0), o(k, "spine_03", "guard", gd, STEEL, 260, 0.0022, 0.9), o(k, "spine_03", "mount", mt, WEB, 500, 0.0024, 0.8)]


def trench_maul():
    """A short iron maul with a charge in its head, hung head up behind the right shoulder."""
    k = "trench_maul"
    ax = norm((-0.42, 1.0, 0.0))
    c = np.array([-0.075, 1.340, -0.365])
    T = np.stack([np.cross(ax, (0, 0, -1)), ax, (0, 0, -1)], 1).astype(float)
    w = lambda x, y, z=0.0: c + T @ np.array([x, y, z], float)
    h = w(0, 0.270)
    X = T[:, 0]
    hd = Union([Rod(h - X * 0.085, h + X * 0.085, 0.045, 0.006, sides=8), Rod(h - X * 0.105, h - X * 0.080, 0.052, 0.006, sides=8), Rod(h + X * 0.080, h + X * 0.105, 0.052, 0.006, sides=8), Box(h, (0.060, 0.106, 0.078), 0.006, T, ch=0.006)])
    for i in range(3):          # a face that bites
        for j in range(3):
            for s in (1, -1):
                q = h + s * X * 0.103 + ax * (i - 1) * 0.026 + T[:, 2] * (j - 1) * 0.026
                hd = hd | Rod(q, q + s * X * 0.014, 0.0105, 0.001, 0.0035, sides=4)
    sh = Union([Rod(w(0, -0.330), w(0, 0.260), 0.0145, 0.002, sides=8)])
    gr = Union([Rod(w(0, -0.330), w(0, -0.130), 0.0175, 0.003)]).disp(lambda P: (np.abs(np.sin((P @ F(ax)) * 230)) * 0.0024).astype(F), 0.003)
    fit = Union([Ring(w(0, 0.190), ax, 0.0185, 0.005, 2), Ring(w(0, -0.120), ax, 0.0185, 0.0045, 1.6), Ball(w(0, -0.338), 0.022), Box(w(0, 0.150), (0.030, 0.055, 0.044), 0.004, T, ch=0.004)])
    cl = Union([Rod(h - X * 0.055 + T[:, 2] * 0.041, h + X * 0.055 + T[:, 2] * 0.041, 0.0080, 0.002)])
    mt = Union([Box(w(0, 0.050, -0.022), (0.060, 0.036, 0.026), 0.004, T), Box(w(0, -0.110, -0.022), (0.060, 0.036, 0.026), 0.004, T), Ring(w(0, 0.050), ax, 0.022, 0.0036, 3.4), Ring(w(0, -0.090), ax, 0.024, 0.0036, 3.4)])
    o = part
    return [o(k, "spine_03", "head", hd, M.metal("4b4a48", 0.45, edge="b0aca4", dust=0.2), 1700, 0.0026, 1.1), o(k, "spine_03", "shaft", sh, M.painted("3a332b", 0.6, primer=None, dust=0.15), 200, 0.0026, 0.9), o(k, "spine_03", "grip", gr, M.leather("3f2d20", dust=0.15), 360, 0.0021, 0.9), o(k, "spine_03", "fittings", fit, STEEL, 480, 0.0021, 0.8), o(k, "spine_03", "coil", cl, LIGHT, 80, 0.0020, 0.7), o(k, "spine_03", "mount", mt, WEB, 420, 0.0024, 0.8)]


# --- pockets ----------------------------------------------------------------------------------

def pocket(look, nm, node, mat, tris, res=0.0017, uv=1.2, **k):
    return part(look, "spine_03", nm, node.at((0, 0, 0), None, 1.25), scaled(mat), tris, res * 1.25, uv, **k)


def scaled(mat):
    """Pocket items are drawn over size; their paint is written at life size."""
    def f(c):
        P = c.P
        c.P = P / F(1.25)
        mat(c)
        c.P = P
    return f


def clipback(w=0.050, h=0.090):
    return Union([Box((0, 0, -0.024), (w, h, 0.008), 0.003), Ring((0, 0.018, 0), (0, 1, 0), 0.026, 0.0022, 4.4), Ring((0, -0.024, 0), (0, 1, 0), 0.026, 0.0022, 4.4)])


def medkit():
    k = "medkit"

    def plus(c):
        x, y = np.abs(c.P[:, 0]), np.abs(c.P[:, 1] + 0.004)
        on = np.maximum(smooth(0.0088, 0.0080, x) * smooth(0.0262, 0.0254, y), smooth(0.0088, 0.0080, y) * smooth(0.0262, 0.0254, x)) * smooth(0.6, 0.8, c.N[:, 2])
        c.col = mix(c.col, M.rgb("d9d2bd"), on * 0.95)
    b = Union([Box((0, 0, 0), (0.092, 0.104, 0.040), 0.009, ch=0.004), Box((0, 0.056, 0), (0.040, 0.012, 0.012), 0.004)])
    b = b.cut(Box((0, 0.030, 0), (0.2, 0.0022, 0.2), 0.0005) & Box((0, 0.030, 0), (0.12, 0.004, 0.0435), 0.0).shell(-0.003, 0.003))
    lt = Union([Box((s * 0.026, 0.031, 0.021), (0.014, 0.018, 0.006), 0.0015) for s in (1, -1)] + [Ring((0, 0.060, 0), (0, 0, 1), 0.014, 0.003)])
    return [pocket(k, "case", b, M.painted("3f5a48", 0.6, primer=None, dust=0.1, stripes=plus), 500), pocket(k, "latch", lt, STEEL, 260)]


def triage_dose():
    k = "triage_dose"
    t, c = [], []
    for i in range(3):
        d = norm(((i - 1) * 0.22, 1, 0))
        p = np.array([(i - 1) * 0.018, -0.040, 0.004 * (1 - abs(i - 1))])
        t.append(Rod(p, p + d * 0.068, 0.0088, 0.002))
        c += [Rod(p + d * 0.066, p + d * 0.086, 0.0098, 0.002), Rod(p - d * 0.016, p + d * 0.002, 0.0070, 0.002, 0.0088)]
    return [pocket(k, "tubes", Union(t), banded("c9c4b0", [(0.012, 0.020, "a9561f")], 1), 380), pocket(k, "caps", Union(c), M.painted("a9561f", 0.4, primer=None, dust=0.05), 360), pocket(k, "clip", Union([Box((0, -0.008, -0.012), (0.066, 0.040, 0.012), 0.003), Box((0, -0.012, 0.010), (0.062, 0.016, 0.006), 0.002)]), WEB, 160)]


def flashbang():
    k = "flashbang"
    b = Rod((0, -0.050, 0), (0, 0.044, 0), 0.0220, 0.003)
    for i in range(6):
        t = i * math.pi / 3
        for y in (-0.028, 0.0, 0.028):
            b = b.cut(Rod((math.cos(t) * 0.012, y, math.sin(t) * 0.012), (math.cos(t) * 0.04, y, math.sin(t) * 0.04), 0.0062))
    f = Union([Rod((0, -0.048, 0), (0, 0.042, 0), 0.0150, 0.002), Rod((0, -0.056, 0), (0, -0.044, 0), 0.0240, 0.002, sides=6), Rod((0, 0.040, 0), (0, 0.050, 0), 0.0240, 0.002, sides=6), Rod((0, 0.048, 0), (0, 0.068, 0), 0.0095, 0.002), Box((0.013, 0.036, 0), (0.005, 0.076, 0.012), 0.0015, euler(0, 0, 14)), Ring((-0.014, 0.062, 0.006), (0, 0, 1), 0.0100, 0.0016)])
    return [pocket(k, "body", b, M.painted("5b5f58", 0.8, primer=None, dust=0.1), 700), pocket(k, "fuse", f, STEEL, 560), pocket(k, "clip", clipback(), WEB, 260)]


def smoke_grenade():
    k = "smoke_grenade"
    b = Union([Rod((0, -0.052, 0), (0, 0.044, 0), 0.0240, 0.005), Ring((0, 0.042, 0), (0, 1, 0), 0.0225, 0.0026), Ring((0, -0.050, 0), (0, 1, 0), 0.0225, 0.0026)])
    f = Union([Rod((0, 0.044, 0), (0, 0.062, 0), 0.0110, 0.002), Box((0.014, 0.032, 0), (0.005, 0.074, 0.013), 0.0015, euler(0, 0, 12)), Ring((-0.015, 0.058, 0.006), (0, 0, 1), 0.0100, 0.0016)])
    return [pocket(k, "body", b, banded("6c7069", [(0.004, 0.022, "b08a34"), (-0.034, -0.030, "d8d2c0")]), 420), pocket(k, "fuse", f, STEEL, 380), pocket(k, "clip", clipback(), WEB, 260)]


def recon_drone():
    k = "recon_drone"
    b = Union([Box((0, 0, 0), (0.056, 0.070, 0.030), 0.007, ch=0.006), Box((0, 0.018, 0.016), (0.030, 0.024, 0.010), 0.003)])
    ar, rt = [], []
    for sx in (1, -1):
        for sy in (1, -1):
            a, e = np.array([sx * 0.024, sy * 0.026, 0]), np.array([sx * 0.044, sy * 0.050, 0.004])
            ar += [Rod(a, e, 0.0048, 0.001), Rod(e - [0, 0, 0.008], e + [0, 0, 0.009], 0.0078, 0.002)]
            rt.append(Plate([(-0.0035, -0.030), (0.0035, -0.030), (0.0055, 0.0), (0.0035, 0.030), (-0.0035, 0.030), (-0.0055, 0)], 0.0022, e + [0, 0, 0.011], euler(0, 0, sx * sy * 24), e=0.0008))
    return [pocket(k, "body", b, PALE, 380), pocket(k, "arms", Union(ar + rt), GUN, 700, 0.0014), pocket(k, "eye", Ball((0, -0.012, 0.015), (0.011, 0.011, 0.008)), LIGHT, 120), pocket(k, "clip", Box((0, 0, -0.020), (0.036, 0.080, 0.012), 0.003), WEB, 80)]


def suppressant_shot():
    k = "suppressant_shot"
    b = Union([Rod((0, -0.030, 0), (0, 0.040, 0), 0.0150, 0.003), Rod((0, 0.056, 0), (0, 0.064, 0), 0.0165, 0.003), Rod((0, 0.038, 0), (0, 0.058, 0), 0.0050), Box((0, 0.036, 0), (0.050, 0.007, 0.014), 0.002)])
    b = b.cut(Box((0, 0.004, 0.016), (0.012, 0.050, 0.014), 0.002))
    n = Union([Rod((0, -0.044, 0), (0, -0.028, 0), 0.0100, 0.002, 0.0140), Rod((0, -0.068, 0), (0, -0.042, 0), 0.0018, 0.0004, 0.0008)])
    return [pocket(k, "body", b, PALE, 460), pocket(k, "dose", Rod((0, -0.022, 0), (0, 0.030, 0), 0.0125, 0.002), M.glowing("6f6a9c", 0, 0.0, 0.1), 140), pocket(k, "needle", n, STEEL, 200, 0.0012), pocket(k, "clip", clipback(0.040, 0.070), WEB, 240)]


def frag_grenade():
    k = "frag_grenade"
    b = Ball((0, -0.012, 0), (0.0285, 0.0360, 0.0285))
    b = b.cut(Union([Ring((0, y, 0), (0, 1, 0), 0.0285 * math.sqrt(max(0.05, 1 - ((y + 0.012) / 0.036) ** 2)) + 0.0006, 0.0021) for y in (-0.034, -0.020, -0.004, 0.010)]))
    b = b.cut(Union([Box((math.cos(i * math.pi / 4) * 0.030, -0.012, math.sin(i * math.pi / 4) * 0.030), (0.010, 0.056, 0.0034), 0.001, euler(0, -i * 45)) for i in range(8)]))
    f = Union([Rod((0, 0.020, 0), (0, 0.036, 0), 0.0130, 0.002), Rod((0, 0.034, 0), (0, 0.048, 0), 0.0085, 0.002), Box((0.004, 0.050, 0), (0.026, 0.008, 0.013), 0.002), tube([(0.016, 0.050, 0), (0.027, 0.034, 0), (0.033, 0.006, 0), (0.030, -0.018, 0)], 0.0042, flat=(1.4, 0.6), z=(1, 0, 0), n=8), Ring((-0.016, 0.044, 0.006), (0, 0, 1), 0.0105, 0.0016)])
    return [pocket(k, "body", b, OLIVE, 900, 0.0014), pocket(k, "fuse", f, STEEL, 460), pocket(k, "clip", Union([Box((0, 0, -0.030), (0.044, 0.080, 0.008), 0.003), Ring((0, -0.008, 0), (0, 1, 0), 0.0315, 0.0020, 4.0)]), WEB, 260)]


def demo_charge():
    k = "demo_charge"
    b = Union([Box((s * 0.0215, -0.006, 0), (0.040, 0.088, 0.036), 0.006) for s in (1, -1)]).disp(lambda P: (fbm(P, 40, 2) - 0.5) * 0.003, 0.002)
    tp = Union([Box((0, y, 0), (0.090, 0.012, 0.042), 0.005) for y in (-0.034, 0.020)])
    bx = Union([Box((0, -0.006, 0.026), (0.046, 0.036, 0.020), 0.003, ch=0.003), Rod((0.016, 0.010, 0.026), (0.016, 0.026, 0.026), 0.0024)]).cut(Box((-0.004, -0.002, 0.037), (0.026, 0.014, 0.006), 0.001))
    wr = Union([cord([(s * 0.018, -0.022, 0.028), (s * 0.034, -0.040, 0.026), (s * 0.030, -0.052, 0.006), (s * 0.022, -0.046, 0.0)], 0.0020, 12) for s in (1, -1)])
    return [pocket(k, "blocks", b, M.painted("9a8a5e", 0.3, steel="6b5c3a", rough=0.85, primer=None, dust=0.05), 420), pocket(k, "tape", tp, DARK, 200), pocket(k, "timer", bx, GUN, 300), pocket(k, "screen", Box((-0.004, -0.002, 0.0355), (0.025, 0.013, 0.002), 0.0005), M.glowing("8a2a1c", 2, 0.30), 40, 0.0012), pocket(k, "wire", wr, M.rubber("6a1f18", 0.6, dust=0), 260, 0.0011, 0.7)]


def antiviral_dose():
    k = "antiviral_dose"
    cg = Union([Ring((0, y, 0), (0, 1, 0), 0.0185, 0.0024, 1.8) for y in (-0.030, 0.0, 0.030)] + [Rod((math.cos(a) * 0.0185, -0.032, math.sin(a) * 0.0185), (math.cos(a) * 0.0185, 0.032, math.sin(a) * 0.0185), 0.0022) for a in (0.6, 2.5, 3.8, 5.6)] + [Rod((0, 0.030, 0), (0, 0.050, 0), 0.0170, 0.003, sides=6), Rod((0, -0.046, 0), (0, -0.030, 0), 0.0180, 0.004)])

    def serum(c):
        n = fbm(c.P, 60, 2)
        c.col = mix(np.tile(M.rgb("6e7fa0"), (len(c.P), 1)).astype(F), M.rgb("d6def0"), smooth(0.2, 0.7, n))
        c.rough[:] = 0.06
    return [pocket(k, "cage", cg, STEEL, 700, 0.0014), pocket(k, "vial", Rod((0, -0.032, 0), (0, 0.032, 0), 0.0155, 0.004), serum, 180), pocket(k, "clip", clipback(0.040, 0.074), WEB, 240)]


def breather_mask():
    k = "breather_mask"
    m = Union([Ball((0, 0, 0), (0.036, 0.034, 0.024)), (Ball((0, 0.022, 0.004), (0.018, 0.026, 0.018)), 0.012)], 0.01).cut(Half((0, 0, -0.008), (0, 0, 1)), 0.003)
    f = []
    for s in (1, -1):
        a, d = np.array([s * 0.024, -0.008, 0.012]), norm((s * 0.75, -0.15, 0.7))
        f += [Rod(a, a + d * 0.022, 0.0175, 0.003), Ring(a + d * 0.014, d, 0.0175, 0.0018), Rod(a + d * 0.020, a + d * 0.025, 0.0110, 0.001)]
    f.append(Rod((0, -0.012, 0.018), (0, -0.013, 0.030), 0.0105, 0.002))
    st = Union([tube([(s * 0.030, 0.012, -0.004), (s * 0.044, 0.030, -0.014), (s * 0.026, 0.052, -0.018), (0, 0.058, -0.018)], 0.0045, flat=(1, 0.4), n=10) for s in (1, -1)] + [Box((0, 0.010, -0.018), (0.050, 0.070, 0.010), 0.003)])
    return [pocket(k, "mask", m, RUBBER, 420), pocket(k, "filters", Union(f), banded("8d8c84", [(-0.2, 0.2, "8d8c84")]), 700, 0.0014), pocket(k, "strap", st, WEB, 320)]


def stim():
    k = "stim"
    b = Union([Rod((0, -0.040, 0), (0, 0.030, 0), 0.0145, 0.003), Box((0, 0.008, 0.012), (0.014, 0.034, 0.010), 0.002)])
    c = Union([Rod((0, 0.028, 0), (0, 0.052, 0), 0.0158, 0.004), Rod((0, -0.058, 0), (0, -0.038, 0), 0.0100, 0.003, 0.0145)])
    return [pocket(k, "body", b, banded("aaa692", [(-0.026, -0.018, "26241f"), (-0.014, -0.010, "26241f")]), 360), pocket(k, "caps", c, M.painted("9c5218", 0.4, primer=None, dust=0.05), 260), pocket(k, "clip", clipback(0.040, 0.072), WEB, 240)]


def containment_foam():
    k = "containment_foam"
    b = Union([Rod((0, -0.056, 0), (0, 0.036, 0), 0.0250, 0.007), Ring((0, -0.040, 0), (0, 1, 0), 0.0250, 0.0022)])
    n = Union([Rod((0, 0.034, 0), (0, 0.050, 0), 0.0120, 0.002), Box((0, 0.056, 0.004), (0.018, 0.012, 0.034), 0.003), Rod((0, 0.056, 0.018), (0, 0.056, 0.036), 0.0062, 0.001, 0.0085), tube([(0, 0.060, -0.010), (0.012, 0.070, -0.008), (0.020, 0.058, 0.0), (0.024, 0.030, 0.004)], 0.0030, n=8)])
    return [pocket(k, "can", b, banded("b2b0a4", [(-0.020, 0.012, "33506e"), (0.016, 0.019, "33506e")]), 420), pocket(k, "nozzle", n, GUN, 420, 0.0014), pocket(k, "clip", clipback(), WEB, 260)]


GADGETS = [rig_incinerate, sig_flashover, flare_launcher, rig_suppress, sentry_turret, sig_lockdown, rig_breach, sig_bring_down, sig_death_sweep, adrenal_pump, rig_siphon, sig_vent, rig_stim, sig_quarantine_field, deployable_cover]
MELEE = [reaper_blade, trench_maul]
POCKETS = [medkit, triage_dose, flashbang, smoke_grenade, recon_drone, suppressant_shot, frag_grenade, demo_charge, antiviral_dose, breather_mask, stim, containment_foam]


def parts():
    return [p for fn in GADGETS + MELEE + POCKETS for p in fn()]
