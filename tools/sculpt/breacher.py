"""The Breacher: first through the door. A blast suit of stacked slabs, a slit-eyed helm sunk behind
a high collar, a buckler on the left arm and charges on the back."""
import numpy as np

import paint as M
import soldier as S
import squad as Q
import trooper as T
from build import Part
from sdf import Ball, Box, Cone, F, Half, Plate, Ring, Rod, Union, euler, mix, norm, smooth, tube

skeleton = S.skeleton
HEAD, SHO, ELB, WRI, HIP, KNE, PACK = S.HEAD, S.SHO, S.ELB, S.WRI, S.HIP, S.KNE, S.PACK
STEEL = "4a4d4e"


def band(c):
    """The player's colour across the brow, and the unit bars."""
    on = smooth(HEAD[1] + 0.050, HEAD[1] + 0.054, c.P[:, 1]) * smooth(HEAD[1] + 0.088, HEAD[1] + 0.084, c.P[:, 1])
    c.col = mix(c.col, F([0.6, 0.6, 0.6]), on)
    c.team = np.maximum(c.team, on)


def helm():
    """A closed helm: a keeled faceplate welded over a thick skull."""
    skull = S.helmet_shape(0.020)
    for n, at in (((0, 1, 0), (0, 0.128, 0)), ((0.80, 0.60, 0), (0.093, 0.088, 0)), ((-0.80, 0.60, 0), (-0.093, 0.088, 0)), ((0, 0.72, -0.69), (0, 0.100, -0.095)), ((0, 0.75, 0.66), (0, 0.100, 0.082)), ((1, 0.05, 0), (0.118, 0, 0)), ((-1, 0.05, 0), (-0.118, 0, 0))):
        skull = skull.both(Half(HEAD + np.array(at), norm(n)), 0.006)       # beaten flat on every side
    k = [skull, (Cone(HEAD + [0, -0.02, -0.01], HEAD + [0, -0.115, 0.0], 0.112, 0.098, (0.95, 1.12)), 0.02)]
    face = [(0.0, -0.140), (0.042, -0.130), (0.088, -0.070), (0.104, 0.010), (0.098, 0.062), (0.0, 0.074)]
    k += [Plate(face, 0.020, HEAD + [0, -0.012, 0.140], euler(-3), e=0.004, bend_x=0.118, ch=0.007, sym=True)]
    k += [Plate([(0.0, -0.105), (0.011, -0.100), (0.015, 0.060), (0.0, 0.066)], 0.016, HEAD + [0, -0.012, 0.152], euler(-3), e=0.003, ch=0.004, sym=True)]
    k += [Box(HEAD + [0, 0.128, -0.01], (0.034, 0.028, 0.170), 0.006, ch=0.006)]
    h = Union(k)
    h = h.cut(Box(HEAD + [0, 0.012, 0.150], (0.170, 0.020, 0.090), 0.003), 0.002)
    for s in (1, -1):       # breathing slots
        for i in range(4):
            h = h.cut(Box(HEAD + [s * (0.028 + i * 0.013), -0.078 + i * 0.005, 0.140], (0.0055, 0.034, 0.07), 0.001, euler(0, 0, -s * 10)))
    return h


def slit():
    return Plate([(0.0, -0.013), (0.086, -0.013), (0.086, 0.013), (0.0, 0.013)], 0.012, HEAD + [0, 0.012, 0.133], None, e=0.003, bend_x=0.112, sym=True)


def helm_fit():
    k = []
    for s in (1, -1):
        c = HEAD + [s * 0.122, -0.010, 0.020]
        k += [Rod(c - [s * 0.014, 0, 0], c + [s * 0.012, 0, 0], 0.026, 0.004), Rod(c + [s * 0.010, 0, 0], c + [s * 0.018, 0, 0], 0.012, 0.002)]
        for y, z in ((0.050, 0.118), (-0.090, 0.112)):
            k += [Rod(HEAD + [s * 0.066, y, z], HEAD + [s * 0.070, y, z + 0.032], 0.006, 0.001)]
        k += [Rod(HEAD + [s * 0.036, -0.112, 0.090], HEAD + [s * 0.050, -0.122, 0.150], 0.024, 0.004)]
    return Union(k)


def collar():
    r = Ring((0, 1.560, -0.026), norm((0, 1, 0.12)), 0.158, 0.015, 4.2, (1.06, 0.98))
    r = r.cut(Box((0, 1.62, 0.16), (0.150, 0.12, 0.13), 0.02), 0.01)
    return r


def slab():
    """Shoulder: a great curved slab over a second one."""
    c = SHO + [0.030, 0.075, 0.0]
    top = euler(-90)
    a = Plate([(-0.110, -0.118), (0.078, -0.112), (0.108, -0.062), (0.108, 0.062), (0.078, 0.112), (-0.110, 0.118)], 0.024, c + [0.012, 0.044, 0], euler(0, 0, -15) @ top, e=0.004, bend_y=0.122, bend_x=0.30, ch=0.010)
    return a


def slab_low():
    c = SHO + [0.132, 0.074, 0.0]
    top = euler(-90)
    k = [Plate([(-0.056, -0.098), (0.050, -0.084), (0.066, 0.0), (0.050, 0.084), (-0.056, 0.098)], 0.015, c, euler(0, 0, -7) @ top, e=0.004, bend_y=0.092, ch=0.007)]
    for z in (-0.058, 0.058):
        k += [Rod(SHO + [0.050, 0.100, z], SHO + [0.052, 0.128, z], 0.010, 0.002)]
    return Union(k)


def breast():
    f = [(0.0, -0.170), (0.098, -0.170), (0.136, -0.120), (0.146, 0.030), (0.104, 0.140), (0.0, 0.140)]
    k = [Plate(f, 0.034, (0, 1.330, 0.150), euler(-6), e=0.005, bend_x=0.23, ch=0.014, sym=True)]
    k += [Plate([(0.0, -0.075), (0.070, -0.075), (0.092, 0.0), (0.066, 0.060), (0.0, 0.060)], 0.022, (0, 1.375, 0.166), euler(-9), e=0.004, bend_x=0.23, ch=0.009, sym=True)]
    p = Union(k)
    return p.cut(Box((0, 1.268, 0.190), (0.19, 0.007, 0.04), 0.001, euler(-6)))


def tassets():
    """Blast plates hung over the hips and groin."""
    k = [Plate([(0.0, -0.105), (0.040, -0.090), (0.066, 0.060), (0.0, 0.070)], 0.018, (0, 0.905, 0.146), euler(8), e=0.004, bend_x=0.2, ch=0.007, sym=True)]
    return Union(k)


def thigh_slab():
    c = HIP + [0.030, -0.190, 0.124]
    return Union([Plate([(-0.052, -0.120), (0.050, -0.110), (0.072, 0.030), (0.060, 0.115), (-0.060, 0.115), (-0.066, 0.0)], 0.020, c, euler(2, 14), e=0.004, bend_x=0.100, ch=0.008),
                  Plate([(-0.044, -0.030), (0.044, -0.030), (0.050, 0.030), (-0.050, 0.030)], 0.014, c + [0.002, 0.045, 0.014], euler(2, 14), e=0.003, bend_x=0.100, ch=0.005)])


def shin():
    c = KNE + [0, -0.200, 0.104]
    return Plate([(-0.044, -0.130), (0.044, -0.130), (0.062, 0.070), (0.040, 0.125), (-0.040, 0.125), (-0.062, 0.070)], 0.020, c, euler(4), e=0.004, bend_x=0.072, ch=0.008)


BUCK = ELB + (WRI - ELB) * 0.42 + np.array([0, 0.092, 0.004])


def buckler():
    top = euler(-90)
    p = [(-0.170, -0.090), (-0.120, -0.150), (0.080, -0.150), (0.118, -0.100), (0.118, 0.100), (0.080, 0.150), (-0.120, 0.150), (-0.170, 0.090)]
    k = [Plate(p, 0.018, BUCK, top, e=0.004, bend_y=0.34, ch=0.006)]
    k += [Plate([(x * 0.62 - 0.01, y * 0.60) for x, y in p], 0.012, BUCK + [0, 0.012, 0], top, e=0.003, bend_y=0.34, ch=0.005)]
    return Union(k)


def buckler_paint(c):
    P = c.P
    u = (P[:, 0] + P[:, 2]) / 0.058 % 1.0
    edge = smooth(0.112, 0.116, np.abs(P[:, 2] - BUCK[2]))
    on = smooth(0.47, 0.50, u) * smooth(1.0, 0.97, u) * edge
    mid = smooth(0.026, 0.023, np.abs(P[:, 2] - BUCK[2]))
    c.col = mix(c.col, M.rgb("1d1d1c"), on)
    c.col = mix(c.col, F([0.62, 0.62, 0.62]), mid)
    c.team = np.maximum(c.team, mid)


def mount():
    k = [Box(BUCK + [x, -0.026, 0], (0.030, 0.044, 0.070), 0.005) for x in (-0.055, 0.045)]
    return Union(k)


def shells():
    """A bandolier of shotgun shells: the belt, and the shells themselves."""
    pts = [(-0.155, 1.13, 0.060), (-0.105, 1.18, 0.150), (-0.02, 1.27, 0.196), (0.075, 1.38, 0.190), (0.125, 1.49, 0.100), (0.118, 1.545, -0.02)]
    from sdf import curve
    c = curve(pts, 24)
    belt = tube(pts, 0.024, flat=(1.0, 0.32), n=20)
    sh, cap = [], []
    for i in range(3, 17):
        d = norm(c[i + 1] - c[i - 1])
        out = norm(np.array([c[i][0] * 0.9, 0, 0.16]))
        ax = norm(np.cross(d, out))
        m = c[i] + out * 0.013
        sh.append(Rod(m - ax * 0.026, m + ax * 0.016, 0.0088, 0.0015))
        cap.append(Rod(m + ax * 0.016, m + ax * 0.028, 0.0094, 0.0012))
    return belt, Union(sh), Union(cap)


def charges():
    """Three breaching charges racked under the regulator, and the ram handle over the shoulder."""
    k = []
    for i in range(3):
        c = PACK + [(i - 1) * 0.092, -0.190, -0.012]
        k += [Box(c, (0.080, 0.105, 0.070), 0.008, ch=0.008), Box(c + [0, 0.010, -0.040], (0.044, 0.050, 0.012), 0.003)]
    return Union(k)


def fuses():
    return Union([Rod(PACK + [(i - 1) * 0.092, -0.180, -0.056], PACK + [(i - 1) * 0.092, -0.180, -0.061], 0.007, 0.001) for i in range(3)])


def hammer():
    """A sledge slung behind the right shoulder."""
    a, b = np.array([0.150, 1.06, -0.300]), np.array([-0.165, 1.66, -0.262])
    d = norm(b - a)
    s = norm(np.cross(d, (0, 0, 1)))
    return Union([Rod(a, b, 0.0145, 0.003), Box(b, (0.180, 0.084, 0.078), 0.008, np.stack([s, d, np.cross(s, d)], 1), ch=0.012), Ring(a + d * 0.10, d, 0.0150, 0.004), Ring(a + d * 0.52, d, 0.0150, 0.004)])


def parts():
    k = T.kit()
    steel = M.painted(STEEL, 0.8, primer="3a2a22", dust=0.3)
    Q.drop(k, "helmet_fit", "visor", "filters", "mask", "radio", "antenna", "pouches", "pauldron_low", "gorget", "webbing")
    belt, sh, cap = shells()
    for n in ("bracer", "elbowpad", "kneepad", "plate_back", "glove_plates"):
        k[n].mat = steel
    k["trousers"].node, k["sleeve"].node, k["jacket"].node = S.trousers().grow(0.012), S.sleeve().grow(0.012), S.jacket().grow(0.012)
    k["vest"].node = S.carrier_soft().grow(0.012)
    k["kneepad"].node = S.kneepad().at((0, 0, 0.016))
    k["knee_straps"].node = S.knee_straps().grow(0.008)
    Q.put(k,
          Part("helmet", helm(), M.painted("565a5b", 0.75, primer="3a2a22", dust=0.25, stripes=band), "Head", 0.0032, 3200, uv=1.5),
          Part("slit", slit(), M.glowing("2a2a2a", 0, 1.0), "Head", 0.0025, 200, uv=1.2),
          Part("helm_fit", helm_fit(), M.metal(Q.DARK), "Head", 0.0025, 1300, uv=1.1),
          Part("collar", collar(), steel, "spine_03", 0.0045, 1000),
          Part("pauldron", slab(), M.painted("666666", 0.75, team=1.0, primer="3a2a22", dust=0.3, stripes=T.shoulder_mark), "upperarm_l", 0.004, 700, mirror=True, uv=1.2),
          Part("pauldron_low", slab_low(), steel, "upperarm_l", 0.0035, 700, mirror=True),
          Part("plate_front", breast(), steel, "spine_03", 0.0042, 1300, uv=1.25),
          Part("tassets", tassets(), steel, "pelvis", 0.004, 400),
          Part("thigh_slab", thigh_slab(), steel, "thigh_l", 0.004, 700, mirror=True),
          Part("greave", shin(), steel, "calf_l", 0.004, 500, mirror=True),
          Part("buckler", buckler(), M.painted("8c8878", 0.9, primer="3a2a22", dust=0.3, stripes=buckler_paint), "lowerarm_l", 0.0042, 1000, uv=1.1),
          Part("mount", mount(), M.metal(Q.DARK), "lowerarm_l", 0.004, 240),
          Part("bandolier", belt, M.leather("3a2c20", dust=0.3), ["spine_01", "spine_02", "spine_03"], 0.0035, 700, soft=0.05, hide=False),
          Part("shells", sh, M.painted("8e2f22", 0.3, dust=0.2), ["spine_01", "spine_02", "spine_03"], 0.0024, 1300, soft=0.05, hide=False),
          Part("shell_caps", cap, M.metal("9a7b3e", rough=0.35), ["spine_01", "spine_02", "spine_03"], 0.0024, 700, soft=0.05, hide=False),
          Part("charges", charges(), M.painted("6d6a52", 0.6, dust=0.3), "spine_03", 0.0035, 1000),
          Part("fuses", fuses(), M.glowing("c4502c", 2, 0.7), "spine_03", 0.0025, 90),
          Part("hammer", hammer(), M.metal("4b4a48", rough=0.5, heat=0.4), "spine_03", 0.0035, 800))
    return list(k.values()) + S.infection_parts()
