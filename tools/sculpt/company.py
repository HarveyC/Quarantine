"""Halden-Voss Recovery: contractors flown in to collect what the company owns. Everything they wear is
issued, matched and clean: pale technical cloth, graphite shell, one copper line, and a black
glass oval where a face should be."""
import numpy as np

import paint as M
import people as H
import soldier as S
from build import Part
from people import ELB, HEAD, HIP, KNE, SHO, WRI
from runner import garment
from sdf import Ball, Box, Cone, F, Half, Plate, Ring, Rod, Union, euler, fbm, mix, noise, norm, ridge, smooth

PALE, SHELL, COPPER = "b3ada0", "2a2c30", "a4552a"


def line(d, w=0.004, e=0.0010):
    return smooth(w + e, w - e, np.abs(d))


def cloth(panels=None, col=PALE):
    """Pressed pale cloth, grey where it folds; `panels(P)` 0..1 is let in graphite."""
    base = M.cloth(col, var=0.16, fade="cdc8bb", dust=0.22, top=0.3, rough=0.80)

    def f(c):
        base(c)
        P = c.P
        if panels is not None:
            on = np.clip(panels(P), 0, 1)
            c.col = mix(c.col, M.rgb("36383c") * (0.8 + 0.4 * fbm(P, 40, 2))[:, None], on)
            edge = smooth(0.0, 0.5, on) * smooth(1.0, 0.5, on)
            c.col = mix(c.col, M.rgb("5d5a54"), edge * 0.6)
        grime = smooth(0.55, 0.05, P[:, 1] + (fbm(P, 8, 3) - 0.5) * 0.35)
        c.col = mix(c.col, M.rgb("554a3c"), grime * 0.55)
        c.col = mix(c.col, c.col * F([0.50, 0.47, 0.44]), np.clip(c.cavity * 0.8 + (1 - c.ao) * 0.35, 0, 1) * 0.8)
    return f


def shell(copper=None, col=SHELL, rough=0.34, wear=0.35, dust=0.14):
    """Moulded graphite, hardly marked. `copper(P)` 0..1 is the company's line."""
    base = M.painted(col, wear=wear, steel="8f8b84", primer="4c4b4a", rough=rough, dust=dust, streaks=0.4)

    def f(c):
        base(c)
        if copper is not None:
            c.col = mix(c.col, M.rgb(COPPER) * (0.85 + 0.3 * fbm(c.P, 30, 2))[:, None], np.clip(copper(c.P), 0, 1))
    return f


def mark(at, s=0.02, axes=(0, 1), side=1):
    """The company's mark: an upright and two slashes leaning on it."""
    def f(P):
        x, y = (P[:, axes[0]] - at[0]) / s * side, (P[:, axes[1]] - at[1]) / s
        box = smooth(1.03, 0.97, np.abs(y))
        a = smooth(0.24, 0.18, np.abs(x + 0.95)) * box
        u = x - y * 0.45
        return np.clip(a + (smooth(0.24, 0.18, np.abs(u - 0.0)) + smooth(0.24, 0.18, np.abs(u - 0.75))) * box, 0, 1)
    return f


def hood():
    """A close cloth hood under the shell."""
    return Union([H.skull_cap(), (Cone((0, 1.575, -0.022), (0, 1.490, -0.030), 0.086, 0.112, (1.08, 0.95)), 0.03)], 0.03).disp(lambda P: S.creases(P, (0, 1.545, 0), 0.07, 2.4, 0.005, off=2), 0.007)


EGG = HEAD + [0, 0.010, 0.0]


def egg(g=0.0):
    return Union([Ball(EGG + [0, 0.012, -0.010], (0.110 + g, 0.126 + g, 0.136 + g)), (Ball(EGG + [0, -0.052, 0.026], (0.087 + g, 0.090 + g, 0.102 + g)), 0.05)], 0.05)


def oval(P, g=0.0):
    """Below zero inside the outline of the faceplate, seen from the front."""
    q = P - F(EGG)
    y = q[:, 1] + 0.024
    w = 0.081 - 0.20 * np.maximum(-y - 0.02, 0) + g
    return np.maximum(np.hypot(q[:, 0] / w, y / (0.098 + g)) - 1.0, -q[:, 2] * 12).astype(F) * 0.09


def helmet():
    """One smooth shell with a slot down the middle and a unit clipped behind."""
    seam = lambda P: (-0.0040 * np.clip(line(np.abs(P[:, 0]) - 0.040, 0.0016) * (P[:, 1] > EGG[1]) + line(P[:, 2] + 0.028 + 0.2 * (P[:, 1] - EGG[1]), 0.0016), 0, 1)).astype(F)
    s = garment(egg().disp(seam, 0.005), lambda P: np.maximum(-oval(P, 0.004), 1.535 + 0.15 * np.maximum(P[:, 2], 0) - P[:, 1]).astype(F), 0.012)[0]
    k = [s]
    for x in (1, -1):
        a = EGG + [x * 0.102, -0.012, -0.022]
        k += [(Rod(a, a + [x * 0.020, 0, 0], 0.030, 0.006), 0.004), Ring(a + [x * 0.021, 0, 0], (1, 0, 0), 0.021, 0.0030)]
    k += [(Box(EGG + [0, -0.030, -0.137], (0.084, 0.080, 0.040), 0.010, euler(-8), ch=0.010), 0.006)]
    k += [Box(EGG + [0, -0.030 + 0.016 * i, -0.159], (0.060, 0.005, 0.008), 0.001, euler(-8)) for i in (-1, 0, 1)]
    return Union(k)


def helmet_paint(num=2):
    cop = lambda P: line(P[:, 0], 0.0045) * (P[:, 1] > EGG[1] + 0.05) + mark((EGG[2] - 0.060, EGG[1] + 0.050), 0.0125, (2, 1))(P) * (P[:, 0] < -0.055) + mark((EGG[2] - 0.060, EGG[1] + 0.050), 0.0125, (2, 1), -1)(P) * (P[:, 0] > 0.055)
    return shell(cop)


def visor():
    return egg(-0.0035).shell(-0.006, 0).both(Half(EGG, (0, 0, -1))).both(_Oval(0.004))


class _Oval(Half):
    """The faceplate's outline as a solid running along Z."""

    def __init__(self, g):
        Half.__init__(self, EGG, (0, 0, -1))
        self.g = g
        self.bb = np.stack([EGG - 0.16, EGG + 0.18])

    def d(self, P):
        return oval(P, self.g)


def visor_glass(c):
    """Black glass, the room lying across it, and one thin tell-tale lit behind the brow."""
    P = c.P
    q = P - F(EGG)
    c.col = (M.rgb("0b0d10") * (0.9 + 0.3 * fbm(P, 9, 2))[:, None]).astype(F)
    band = smooth(0.030, 0.066, q[:, 1] + q[:, 0] * 0.25) * smooth(0.090, 0.070, q[:, 1] + q[:, 0] * 0.25)
    c.col = mix(c.col, M.rgb("55606b"), band * 0.55)
    c.rough[:] = 0.06
    on = line(q[:, 1] + 0.004, 0.0024, 0.0010) * smooth(0.050, 0.044, np.abs(q[:, 0]))
    c.glow[:, 2] = on * 0.40
    c.col = mix(c.col, M.rgb("8a5a2a"), on)


def vest(low=1.165):
    """A moulded carapace over breast and shoulder blades, cut square."""
    k = [Ball((0, 1.335, -0.010), (0.178, 0.260, 0.134)), (Ball((0, 1.375, 0.048), (0.124, 0.090, 0.074)), 0.04), (Ball((0, 1.380, -0.082), (0.118, 0.110, 0.062)), 0.03)]

    def lines(P):
        a = line(np.abs(P[:, 0]) - 0.060, 0.0022) * (P[:, 1] < 1.40) + line(P[:, 1] - 1.40 + 0.35 * np.abs(P[:, 0]), 0.0022) + line(P[:, 1] - 1.215, 0.0022)
        return (-0.0040 * np.clip(a, 0, 1)).astype(F)

    def keep(P):
        neck = 0.095 - np.hypot(P[:, 0], P[:, 2] + 0.022) + np.where(P[:, 1] < 1.43, -1, 0)
        arm = 0.108 - np.linalg.norm((np.abs(P * [1, 0, 0]) + P * [0, 1, 1] - F(SHO + [0.040, -0.02, 0])) * F([1, 0.80, 1]), axis=1)
        side = 0.014 - np.abs(P[:, 2] + 0.012) - np.where(np.abs(P[:, 0]) > 0.12, 0, 1)
        return np.maximum.reduce([low + 0.25 * np.maximum(np.abs(P[:, 0]) - 0.05, 0) - P[:, 1], neck, arm, side]).astype(F)
    return garment(Union(k, 0.03).disp(lines, 0.005), keep, 0.015)


def vest_paint(tag=True):
    back = mark((0.0, 1.375), 0.045, side=-1)
    front = mark((0.078, 1.392), 0.0125)
    return shell(lambda P: np.where(P[:, 2] < 0, back(P), front(P) * tag + line(P[:, 1] - 1.215, 0.0040) * 0.9))


def collar(h=0.066):
    return Union([Cone((0, 1.482, -0.024), (0, 1.500 + h, -0.026), 0.128, 0.108, (1.08, 1.0)).shell(-0.014, 0).cut(Box((0, 1.52, 0.12), (0.040, 0.2, 0.14), 0.002), 0.004)])


def pad():
    """Shoulder: one low dish."""
    c = SHO + [0.022, 0.0, 0]
    return Ball(c, (0.088, 0.094, 0.100)).shell(-0.009, 0).cut(Half(c + [0, -0.012, 0], norm((-0.35, 1, 0))), 0.004).cut(Half(c + [-0.050, 0, 0], (1, 0, 0)), 0.004).disp(lambda P: (-0.0035 * line(P[:, 0] - SHO[0] - 0.065, 0.0020)).astype(F), 0.004)


def guard():
    """Forearm: a long smooth shell, open underneath."""
    a, b = ELB + [0.030, 0, 0], WRI + [-0.040, 0, 0]
    return Cone(a, b, 0.063, 0.052).shell(-0.008, 0).cut(Half((0, SHO[1] - 0.012, 0), (0, 1, 0)), 0.003)


def knee():
    k = [Ball(KNE + [0, 0.004, 0.026], (0.066, 0.082, 0.068)).shell(-0.009, 0).cut(Half(KNE + [0, 0, 0.040], (0, 0, 1)), 0.004)]
    c = KNE + [0, -0.18, 0]
    k += [Cone(c + [0, 0.105, 0.004], c + [0, -0.120, -0.012], 0.088, 0.074, (0.92, 1.0)).shell(-0.009, 0).cut(Half(c + [0, 0, 0.034], (0, 0, 1)), 0.004)]
    return Union(k)


def belt():
    k = [Ring((0, 1.025, -0.020), (0, 1, 0), 0.153, 0.0125, 2.6, (1.12, 0.90)), Box((0, 1.025, 0.122), (0.062, 0.042, 0.018), 0.005, ch=0.006)]
    for x, z, ry in ((0.112, 0.086, 42), (-0.112, 0.086, -42), (0.080, -0.142, 160), (-0.080, -0.142, 200)):
        Rr = euler(0, ry, 0)
        k += [Box((x, 0.992, z), (0.074, 0.084, 0.036), 0.012, Rr, ch=0.006), Box(np.array([x, 1.020, z]) + Rr @ np.array([0, 0, 0.0195]), (0.050, 0.006, 0.004), 0.001, Rr)]
    return Union(k)


def seams(P):
    """Where the graphite is let into the suit: flanks and inside legs."""
    side = smooth(0.030, 0.024, np.abs(P[:, 2] + 0.012)) * (np.abs(P[:, 0]) > 0.10) * (P[:, 1] < 1.30)
    return side


def kit(tris=0.72, slim=True, panels=seams):
    """The issue: suit, shell, helmet. Drop or replace parts by name."""
    k = H.base({"trousers": cloth(panels), "jacket": cloth(panels), "sleeve": cloth(), "glove": M.rubber("1c1d1f", rough=0.6, dust=0.12), "boot": M.rubber("26272a", rough=0.6, dust=0.35)}, tris, slim=slim)
    k["boot_hard"].mat = shell(dust=0.4)
    ve, ve_in = vest()
    black = M.rubber("1a1b1d", rough=0.6, dust=0.15)
    for p in (
        Part("vest", ve, vest_paint(), H.SP, 0.0042, 2300, uv=1.2, soft=0.02, drop=ve_in),
        Part("collar", collar(), black, ["spine_03", "neck_01"], 0.0040, 500, soft=0.02),
        Part("pad", pad(), shell(lambda P: line(np.abs(P[:, 0]) - SHO[0] - 0.080, 0.0040)), "upperarm_l", 0.0036, 700, mirror=True),
        Part("guard", guard(), shell(lambda P: line(np.abs(P[:, 0]) - WRI[0] + 0.062, 0.0040)), "lowerarm_l", 0.0036, 560, mirror=True),
        Part("knee", knee(), shell(), "calf_l", 0.0038, 860, mirror=True),
        Part("belt", belt(), black, "pelvis", 0.0036, 1500, hide=False),
        Part("head", hood(), black, ["spine_03", "neck_01", "Head"], 0.0048, 700, soft=0.03),
        Part("helmet", helmet(), helmet_paint(), "Head", 0.0032, 2300, uv=1.35),
        Part("visor", visor(), visor_glass, "Head", 0.0030, 760, uv=1.3, hide=False),
    ):
        k[p.name] = p
    return k
