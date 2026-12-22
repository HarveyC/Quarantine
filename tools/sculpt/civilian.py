"""A Harrow colonist: a work coverall, a mine helmet with its lamp, goggles and a scarf against the
spores. No plates, no gun, no machine on the back."""
import numpy as np

import paint as M
import soldier as S
import squad as Q
import trooper as T
from build import Part
from sdf import Ball, Box, Cone, F, Half, Plate, Ring, Rod, Union, euler, fbm, mix, norm, smooth, tube

HEAD, SHO, ELB, WRI, HIP, KNE, ANK = S.HEAD, S.SHO, S.ELB, S.WRI, S.HIP, S.KNE, S.ANK


def skeleton():
    """Empty hands: the shared skeleton without the weapon sockets."""
    sk = S.skeleton()
    for n in ("gun", "support", "muzzle"):
        i = sk.names.index(n)
        for a in (sk.names, sk.parent, sk.rest, sk.tail):
            del a[i]
    return sk


def hat():
    s = Ball(HEAD + [0, 0.036, -0.006], (0.128, 0.118, 0.148)).cut(Half(HEAD + [0, 0.036, 0], norm((0, 1, 0.06))), 0.004)
    k = [s]
    b = Ball(HEAD + [0, 0.036, 0.012], (0.150, 0.150, 0.186))
    k += [b.both(Box(HEAD + [0, 0.037, 0.012], (0.5, 0.011, 0.5), 0.003, euler(4)), 0.003)]
    k += [Box(HEAD + [x, 0.128 - abs(x) * 0.5, -0.006], (0.016, 0.060, 0.200), 0.007, euler(0, 0, -x * 300)) for x in (-0.036, 0, 0.036)]
    h = Union(k, 0.004)
    return h.cut(Ball(HEAD + [0, 0.020, -0.004], (0.116, 0.108, 0.136)))


def head():
    """What shows between hat and scarf: a balaclava, no face."""
    return Union([Ball(HEAD + [0, 0.0, 0.0], (0.092, 0.122, 0.112)), (Cone(HEAD + [0, -0.08, -0.01], (0, 1.50, -0.035), 0.066, 0.068), 0.03)], 0.03)


def scarf():
    k = [Ball(HEAD + [0, -0.070, 0.024], (0.100, 0.062, 0.108)), (Ring((0, 1.560, -0.012), norm((0, 1, 0.25)), 0.090, 0.040, 1.0, (1.10, 1.05)), 0.03), (Ring((0.004, 1.520, 0.000), norm((0.12, 1, 0.30)), 0.108, 0.032, 1.0, (1.12, 1.0)), 0.015)]
    k += [(tube([(-0.055, 1.50, 0.105), (-0.075, 1.42, 0.138), (-0.080, 1.31, 0.142)], [0.034, 0.036, 0.040], flat=(1.2, 0.45)), 0.02)]
    return Union(k, 0.02).disp(lambda P: S.drape(P, 14, (0.5, 1.3, 0.5), 0.012, 5) + S.creases(P, HEAD + [0, -0.10, 0], 0.12, 3.0, 0.004, off=7), 0.016)


def bands(c):
    """Reflective tape."""
    P = c.P
    on = np.zeros(len(P), F)
    for y in (1.155, 1.250):
        on = np.maximum(on, smooth(0.017, 0.015, np.abs(P[:, 1] - y)) * (np.abs(P[:, 0]) < 0.25))
    for x in (0.108,):
        on = np.maximum(on, smooth(0.017, 0.015, np.abs(np.abs(P[:, 0]) - x)) * (P[:, 1] > 1.250))
    c.col = mix(c.col, M.rgb("b8b8ae") * (0.8 + 0.3 * fbm(P, 60, 2))[:, None], on * 0.9)
    c.rough = mix(c.rough, 0.4, on)


def vest_paint(c):
    M.cloth("8c5a2c", var=0.35, dust=0.6)(c)
    bands(c)


def vest():
    return S.carrier_soft().grow(-0.006)


def tools():
    k = [S.belt()]
    a = np.array([-0.165, 0.985, 0.035])
    k += [Rod(a + [0, -0.16, 0.0], a + [0, 0.05, 0.0], 0.011, 0.003), Box(a + [0, 0.050, 0.0], (0.028, 0.030, 0.092), 0.004)]     # hammer
    b = np.array([0.178, 0.93, 0.03])
    k += [Rod(b + [0, -0.045, 0], b + [0, 0.075, 0], 0.021, 0.004), Rod(b + [0, 0.060, 0], b + [0, 0.090, 0], 0.028, 0.004)]          # torch
    return Union(k)


def pack():
    c = np.array([0, 1.300, -0.205])
    k = [Box(c, (0.250, 0.310, 0.110), 0.035), (Box(c + [0, -0.060, -0.060], (0.190, 0.150, 0.050), 0.020), 0.01), (Box(c + [0, 0.130, -0.010], (0.255, 0.080, 0.125), 0.030), 0.008)]
    return Union(k, 0.01).disp(lambda P: S.drape(P, 9, (1, 1, 1), 0.010, 6), 0.014)


def parts():
    k = T.kit()
    cloth = M.cloth("4f5d66", var=0.4, dust=0.7, top=0.7, camo=[((0.72, 0.70, 0.66), 2.0, 0.62)])
    for n in ("trousers", "jacket", "sleeve"):
        k[n].mat = cloth
    keep = ("trousers", "jacket", "sleeve", "glove", "boot", "boot_hard", "kneepad", "knee_straps")
    k = {n: k[n] for n in keep}
    k["glove"].mat = M.leather("6a5136", dust=0.4, top=0)
    k["kneepad"].mat = M.rubber("2a2a28")
    rim, glass = Q.goggles(0.033, 0.037, 0.000, 0.094)
    Q.put(k,
          Part("vest", vest(), vest_paint, ["spine_02", "spine_03"], 0.005, 2000, detail=S.weave, soft=0.04),
          Part("tools", tools(), M.leather("40342a", dust=0.4), "pelvis", 0.0035, 1900),
          Part("pack", pack(), M.cloth("5a5846", var=0.35), "spine_03", 0.0055, 900, detail=S.weave),
          Part("head", head(), M.cloth("2b2c2a", var=0.2), ["neck_01", "Head"], 0.005, 700, soft=0.03),
          Part("scarf", scarf(), M.cloth("7d3b30", var=0.35, dust=0.3), ["spine_03", "neck_01", "Head"], 0.0042, 1900, detail=S.weave, soft=0.04, uv=1.2),
          Part("hat", hat(), M.painted("b6b09a", 0.7, primer=None, dust=0.35), "Head", 0.0035, 1500, uv=1.3),
          Part("lamp_box", Union([Rod(HEAD + [0, 0.078, 0.128], HEAD + [0, 0.080, 0.166], 0.027, 0.004), Ring(HEAD + [0, 0.080, 0.166], (0, 0.05, 1), 0.023, 0.004)]), M.metal(Q.DARK), "Head", 0.0028, 300),
          Part("lamp", Rod(HEAD + [0, 0.080, 0.160], HEAD + [0, 0.080, 0.1665], 0.021, 0.001), M.glowing("e6dcc0", 2, 1.0), "Head", 0.0025, 90),
          Part("goggle_rim", rim, M.rubber("202224", dust=0.1, top=0), "Head", 0.0025, 900, uv=1.3),
          Part("goggles", glass, M.metal("2c3a40", rough=0.08, edge="5a6a70", m=0.9, dust=0.0), "Head", 0.0025, 260, uv=1.2))
    return list(k.values()) + S.infection_parts()
