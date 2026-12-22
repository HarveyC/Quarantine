"""The Hazmat: a sealed rubber suit blown up round the wearer, a great domed hood with a wide lit
window, and two tall fuel tanks."""
import numpy as np

import paint as M
import soldier as S
import squad as Q
import trooper as T
from build import Part
from sdf import Ball, Box, Cone, F, Half, Plate, Ring, Rod, Union, euler, fbm, mix, norm, ridge, smooth, tube

skeleton = S.skeleton
HEAD, SHO, ELB, WRI, HIP, KNE, ANK, PACK = S.HEAD, S.SHO, S.ELB, S.WRI, S.HIP, S.KNE, S.ANK, S.PACK
HOOD = HEAD + [0, 0.005, -0.004]
VEST = "3c3d3a"


def folds(P):
    return S.drape(P, 6, (1, 0.6, 1), 0.016, 3)


def suit():
    """Loose one-piece: baggy seat and thighs, a soft paunch, cinched at the waist."""
    k = [Ball((0, 1.31, 0.000), (0.186, 0.215, 0.146)), (Ball((0, 1.13, 0.012), (0.176, 0.130, 0.146)), 0.05), (Ball((0, 0.955, -0.030), (0.196, 0.130, 0.150)), 0.05)]
    k += [(Cone((-0.15, 1.475, -0.045), (0.15, 1.475, -0.045), 0.088, 0.088, (1, 0.95)), 0.05)]
    for s in (1, -1):
        m = np.array([s, 1, 1])
        h, kn, an = HIP * m, KNE * m, ANK * m
        leg = Union([Cone(h + [s * 0.022, -0.02, 0], kn + [s * 0.012, 0.02, 0.004], 0.112, 0.084), (Cone(kn + [s * 0.012, 0.02, 0.004], an + [s * 0.004, 0.20, 0], 0.084, 0.084), 0.04)], 0.04)
        k += [(leg.both(Half((s * 0.007, 0, 0), (-s, 0, 0)), 0.006), 0.012)]        # the legs never fuse

    def f(P):
        A = P.copy()
        A[:, 0] = np.abs(A[:, 0])
        return folds(P) + S.creases(A, KNE, 0.15, 2.2, 0.010, off=1) + S.creases(A, ANK + [0, 0.22, 0], 0.09, 1.5, 0.010, off=3) + S.creases(P, (0, 1.03, 0), 0.09, 1.6, 0.008, off=6)
    return Union(k, 0.04).disp(f, 0.026)


def sleeve():
    k = [Cone(SHO + [-0.05, 0, 0], ELB, 0.092, 0.072), (Ball(SHO + [0.005, 0, 0], 0.096), 0.03), (Cone(ELB, WRI + [-0.050, 0, 0], 0.074, 0.062), 0.03)]
    return Union(k, 0.03).disp(lambda P: S.creases(P, ELB, 0.12, 2.4, 0.010, 0, 2) + S.creases(P, SHO + [0.07, 0, 0], 0.09, 1.4, 0.008, 0, 5) + S.drape(P, 7, (0.5, 1, 1), 0.012, 9), 0.026)


def cuffs():
    """Rubber gauntlet cuffs, taped and clamped."""
    c = WRI + [-0.045, 0, 0]
    return Union([Cone(c + [-0.055, 0, 0], c + [0.038, 0, 0], 0.066, 0.045), Ring(c + [-0.050, 0, 0], (1, 0, 0), 0.067, 0.006, 1.6), Ring(c + [0.010, 0, 0], (1, 0, 0), 0.055, 0.004, 2.0)], 0.004)


def boot():
    a = ANK
    k = [S.boot().grow(0.008), (Cone(a + [0, 0.02, 0], a + [0, 0.215, 0.012], 0.062, 0.086, (0.98, 1.04)), 0.02)]
    k += [Ring(a + [0, 0.205, 0.012], (0, 1, 0), 0.087, 0.008, 1.8), Ring(a + [0, 0.115, 0.008], (0, 1, 0), 0.077, 0.004, 2.0)]
    return Union(k, 0.01).cut(Half((0, 0.020, 0), (0, 1, 0)))


def hood_shape(g=0.0):
    return Union([Ball(HOOD + [0, 0.020, 0], (0.148 + g, 0.158 + g, 0.162 + g)), (Cone(HOOD + [0, -0.06, -0.005], (0, 1.520, -0.030), 0.140 + g, 0.178 + g, (1.0, 0.92)), 0.05)], 0.04)


WIN = [(0.0, -0.066), (0.060, -0.062), (0.112, -0.030), (0.124, 0.020), (0.092, 0.060), (0.0, 0.070)]


def hood():
    h = hood_shape().cut(Half((0, 1.485, 0), (0, 1, 0)), 0.01)
    h = h.disp(lambda P: S.creases(P, (0, 1.565, 0), 0.07, 1.8, 0.008, off=4) + S.drape(P, 9, (1, 0.6, 1), 0.006, 7), 0.016)
    return h.cut(Plate([(x * 1.02, y * 1.02) for x, y in WIN], 0.10, HOOD + [0, 0.018, 0.150], None, e=0.004, bend_x=0.150, sym=True).both(Half(HOOD, (0, 0, -1))), 0.004)


def frame_():
    """The window's bolted frame, the muzzle and its filters."""
    c = HOOD + [0, 0.018, 0.146]
    a = Plate([(x * 1.17, y * 1.24) for x, y in WIN], 0.030, c, None, e=0.004, bend_x=0.150, ch=0.006, sym=True)
    a = a.cut(Plate([(x * 0.97, y * 0.95) for x, y in WIN], 0.12, c, None, e=0.003, bend_x=0.150, sym=True))
    k = [a]
    for x, y in ((0.0, 0.080), (0.070, 0.074), (-0.070, 0.074), (0.134, 0.030), (-0.134, 0.030), (0.110, -0.050), (-0.110, -0.050)):
        t = x / 0.150
        p = c + [np.sin(t) * 0.164, y, np.cos(t) * 0.164 - 0.150]
        k.append(Rod(p, p + np.array([np.sin(t), 0, np.cos(t)]) * 0.008, 0.007, 0.0015))
    m = HOOD + [0, -0.082, 0.128]
    k += [Box(m, (0.100, 0.062, 0.070), 0.012, euler(14), ch=0.012)]
    for s in (1, -1):
        d = norm((s * 0.72, -0.30, 0.62))
        q = m + [s * 0.040, -0.004, 0.018]
        k += [Rod(q, q + d * 0.056, 0.037, 0.005), Ring(q + d * 0.020, d, 0.037, 0.003), Ring(q + d * 0.040, d, 0.037, 0.003)]
    return Union(k)


def window():
    return Plate(WIN, 0.010, HOOD + [0, 0.018, 0.143], None, e=0.003, bend_x=0.150, sym=True)


def glass(c):
    """Dark curved glass, lit from inside along its lower edge and by a bright bar at eye height."""
    y = c.P[:, 1] - HOOD[1] - 0.018
    c.col[:] = M.rgb("16181a")
    c.rough[:] = 0.12
    c.glow[:, 0] = 0.16 + 0.35 * smooth(0.0, -0.062, y) + 0.62 * smooth(0.013, 0.009, np.abs(y - 0.008)) * smooth(0.094, 0.088, np.abs(c.P[:, 0]))


def tanks():
    k = []
    for s in (1, -1):
        c = PACK + [s * 0.084, 0.035, -0.024]
        k += [Rod(c + [0, -0.200, 0], c + [0, 0.200, 0], 0.074, 0.030), Ring(c + [0, 0.120, 0], (0, 1, 0), 0.075, 0.004, 2.4), Ring(c + [0, -0.120, 0], (0, 1, 0), 0.075, 0.004, 2.4)]
    return Union(k)


def tank_paint(c):
    y = c.P[:, 1] - PACK[1] - 0.035
    band = smooth(0.034, 0.031, np.abs(y))
    u = (c.P[:, 0] * 1.4 + y) / 0.045 % 1.0
    on = smooth(0.47, 0.50, u) * smooth(1.0, 0.97, u)
    c.col = mix(c.col, mix(np.tile(M.rgb("a98434"), (len(u), 1)).astype(F), M.rgb("1c1c1a"), on), band)


def rig():
    """Tank cradle, manifold and valves."""
    k = [Box(PACK + [0, -0.145, 0.002], (0.300, 0.040, 0.130), 0.008, ch=0.008), Box(PACK + [0, 0.02, 0.045], (0.120, 0.330, 0.040), 0.008)]
    for s in (1, -1):
        c = PACK + [s * 0.084, 0.235, -0.024]
        k += [Rod(c, c + [0, 0.036, 0], 0.017, 0.003), Ring(c + [0, 0.044, 0], (0, 1, 0), 0.024, 0.005), Box(c + [0, 0.044, 0], (0.044, 0.006, 0.006), 0.001)]
        k += [Rod(c + [0, 0.020, 0], PACK + [0, 0.255, 0.0], 0.009, 0.002)]
    k += [Rod(PACK + [0, 0.255, -0.035], PACK + [0, 0.255, 0.020], 0.022, 0.004), Rod(PACK + [0, 0.02, -0.080], PACK + [0, 0.02, -0.094], 0.030, 0.004), Ring(PACK + [0, 0.02, -0.095], (0, 0, 1), 0.027, 0.004)]
    return Union(k)


def core():
    return Rod(PACK + [0, 0.02, -0.088], PACK + [0, 0.02, -0.097], 0.024, 0.002)


def hoses():
    k = [tube([PACK + [0.050, 0.255, 0.0], (0.170, 1.60, -0.16), (0.215, 1.50, -0.04), (0.190, 1.38, 0.13), (0.130, 1.30, 0.165)], 0.0165, n=16)]
    k += [tube([PACK + [-0.14, -0.145, 0.0], (-0.230, 1.12, -0.12), (-0.235, 1.10, 0.03), (-0.165, 1.13, 0.150)], 0.0165, n=14)]
    return Union(k).disp(lambda P: (np.sin((P[:, 1] + P[:, 2] - P[:, 0]) * 400) * 0.0022).astype(F), 0.003)


def apron():
    """Rubber chest rig with a control box and two gauges."""
    k = [Plate([(0.0, -0.165), (0.106, -0.165), (0.128, -0.05), (0.110, 0.105), (0.0, 0.112)], 0.014, (0, 1.265, 0.158), euler(-4), e=0.004, bend_x=0.20, ch=0.004, sym=True)]
    return Union(k)


def control():
    c = np.array([0, 1.275, 0.186])
    k = [Box(c, (0.170, 0.105, 0.040), 0.006, euler(-4), ch=0.008)]
    for s in (1, -1):
        k += [Ring(c + [s * 0.046, 0.012, 0.022], (0, 0, 1), 0.023, 0.004), Rod(c + [s * 0.046, -0.034, 0.018], c + [s * 0.046, -0.034, 0.030], 0.008, 0.002)]
    k += [Rod(c + [s * 0.085, 0, 0], c + [s * 0.108, 0, 0], 0.018, 0.003) for s in (1, -1)]
    return Union(k)


def gauges():
    c = np.array([0, 1.275, 0.186])
    return Union([Rod(c + [s * 0.046, 0.012, 0.018], c + [s * 0.046, 0.012, 0.0235], 0.021, 0.001) for s in (1, -1)])


def straps():
    k = [tube([(s * 0.100, 1.35, 0.150), (s * 0.118, 1.500, 0.075), (s * 0.120, 1.575, -0.030), (s * 0.110, 1.50, -0.150)], 0.024, flat=(1, 0.36), n=12) for s in (1, -1)]
    k += [Ring((0, 1.035, -0.012), (0, 1, 0), 0.172, 0.010, 2.8, (1.06, 0.88)), Box((0, 1.035, 0.142), (0.060, 0.052, 0.022), 0.004)]
    return Union(k)


def parts():
    k = T.kit()
    from build import flip
    rubber = M.painted("7d7d7a", 0.06, team=1.0, rough=0.62, dust=0.35, streaks=0.8)
    black = M.rubber("222322", dust=0.4)
    Q.drop(k, "trousers", "jacket", "sleeve", "pauldron", "pauldron_low", "bracer", "elbowpad", "kneepad", "knee_straps", "greave", "vest", "webbing", "plate_front", "plate_back", "gorget",
           "pouches", "radio", "belt", "holster", "regulator", "core", "hoses", "antenna", "neck", "helmet", "helmet_fit", "mask", "visor", "filters", "glove_plates")
    k["glove"].mat = black
    detail = lambda P: (fbm(P, 120, 2) - 0.5) * 0.0008 + ridge(P, 22, 2, off=6) ** 5 * 0.0016
    Q.put(k,
          Part("suit", suit(), rubber, S.LEG + ["spine_01", "spine_02", "spine_03", "neck_01", "clavicle_l", "clavicle_r"], 0.0065, 6500, detail=detail, soft=0.045),
          Part("sleeve", sleeve(), rubber, Q.ARMB, 0.0055, 2400, mirror=True, detail=detail, soft=0.03),
          Part("cuffs", cuffs(), black, ["lowerarm_l"], 0.004, 800, mirror=True),
          Part("boot", boot(), black, ["calf_l", "foot_l", "ball_l"], 0.0045, 1500, mirror=True, soft=0.02),
          Part("hood", hood(), rubber, ["spine_03", "neck_01", "Head"], 0.0045, 2600, detail=detail, soft=0.035, uv=1.3),
          Part("frame", frame_(), M.painted("54585a", 0.6, dust=0.2), "Head", 0.0028, 2600, uv=1.3),
          Part("window", window(), glass, "Head", 0.003, 420, uv=1.6),
          Part("tanks", tanks(), M.painted("8d3a26", 0.7, primer="4a4038", dust=0.3, stripes=tank_paint), "spine_03", 0.004, 1500, uv=1.1),
          Part("rig", rig(), M.metal("4a4e50", rough=0.5), "spine_03", 0.0035, 2000),
          Part("core", core(), M.glowing("8a8a86", 0, 1.0), "spine_03", 0.003, 120, uv=0.7),
          Part("hoses", hoses(), M.rubber("26272a", dust=0.2, top=0), ["spine_02", "spine_03"], 0.0032, 1700, soft=0.04),
          Part("apron", apron(), black, ["spine_02", "spine_03"], 0.004, 500, soft=0.05),
          Part("control", control(), M.painted("5c5f5a", 0.7, dust=0.25), "spine_03", 0.003, 1100, uv=1.2),
          Part("gauges", gauges(), M.glowing("cfcab8", 0, 0.55), "spine_03", 0.0025, 160),
          Part("straps", straps(), M.cloth(VEST, var=0.3), ["pelvis", "spine_01", "spine_02", "spine_03"], 0.004, 1300, soft=0.05, hide=False))
    return list(k.values()) + S.infection_parts()
