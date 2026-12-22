"""The Director: Halden-Voss sent her in person. The contractors' suit under a white coat cut to the
calf, a graphite mantle on the rifle shoulder, a white shell with a comb of aerials raked back from it,
and one plait of her own hair left out down the back, ringed in copper. Not a mark on any of it."""
import math

import numpy as np

import company as V
import paint as M
import people as H
import soldier as S
import squad as Q
from build import Part
from company import EGG, line
from people import ELB, HEAD, HIP, KNE, SHO, WRI
from runner import garment
from sdf import Ball, Box, Cone, F, Half, Plate, Ring, Rod, Union, curve, euler, fbm, frame, mix, noise, norm, smooth, tube

skeleton = S.skeleton
WHITE = "bfbaad"
HEM = 0.335


def coat():
    """Tailored: close to the waist, then a skirt that swings, slit behind to the belt."""
    k = [Ball((0, 1.335, -0.012), (0.196, 0.215, 0.150)), (Cone((0, 1.20, -0.012), (0, 1.045, -0.022), 0.162, 0.170, (1.08, 0.90)), 0.05), (Cone((0, 1.045, -0.02), (0, HEM - 0.05, -0.060), 0.174, 0.305, (1.05, 0.95)), 0.05)]
    k += [(Cone((-0.165, 1.475, -0.040), (0.165, 1.475, -0.040), 0.080, 0.080, (1, 0.95)), 0.05), (Ball((0, 0.920, -0.052), (0.230, 0.160, 0.166)), 0.05)]
    for s in (1, -1):
        k += [(Cone(SHO * [s, 1, 1] - [s * 0.04, 0, 0], ELB * [s, 1, 1] - [s * 0.03, 0, 0], 0.080, 0.070), 0.04)]

    def folds(P):
        a = np.arctan2(P[:, 0], P[:, 2] + 0.03)
        low = smooth(1.02, 0.55, P[:, 1])
        dart = line(np.abs(P[:, 0]) - 0.085 - 0.10 * np.abs(P[:, 1] - 1.10), 0.0025) * (P[:, 1] > 0.9) * (P[:, 1] < 1.46)
        return (np.cos(a * 9 + noise(P, 2.4) * 3) * 0.020 * low).astype(F) + S.drape(P, 7, (1, 0.35, 1), 0.007, 4) + S.creases(P, (0, 1.05, 0), 0.08, 1.4, 0.004, off=6) - (0.004 * dart).astype(F)

    def keep(P):
        hem = HEM + 0.10 * smooth(0.02, 0.22, P[:, 2]) - P[:, 1]
        front = np.where(P[:, 2] > 0.0, 0.050 + 0.13 * smooth(1.0, 0.45, P[:, 1]) + 0.055 * smooth(1.16, 1.44, P[:, 1]) - np.abs(P[:, 0]), -1.0)
        vent = np.where((P[:, 2] < 0) & (P[:, 1] < 0.93), 0.004 + 0.05 * np.clip(0.93 - P[:, 1], 0, 1) - np.abs(P[:, 0]), -1.0)
        neck = 0.105 - np.hypot(P[:, 0], P[:, 2] + 0.030) + np.where(P[:, 1] < 1.44, -1, 0)
        arm = np.abs(P[:, 0]) - (ELB[0] - 0.030)
        return np.maximum.reduce([hem, front, vent, neck, arm]).astype(F)
    return garment(Union(k, 0.04).disp(folds, 0.028), keep, 0.013)


def coat_paint(c, inside):
    """White wool, a graphite edge and a hair of copper inside it; the mark across the shoulders."""
    M.cloth(WHITE, var=0.10, fade="e4dfd2", dust=0.10, top=0.2, rough=0.78)(c)
    P = c.P
    hem = P[:, 1] - HEM - 0.10 * smooth(0.02, 0.22, P[:, 2])
    front = np.where(P[:, 2] > 0.02, np.abs(P[:, 0]) - 0.050 - 0.13 * smooth(1.0, 0.45, P[:, 1]) - 0.055 * smooth(1.16, 1.44, P[:, 1]), 1.0)
    e = np.minimum(hem, front)
    c.col = mix(c.col, M.rgb("2c2e32"), smooth(0.030, 0.027, e))
    c.col = mix(c.col, M.rgb(V.COPPER), line(e - 0.036, 0.0030) * 0.95)
    c.col = mix(c.col, M.rgb("34363a"), V.mark((0.0, 1.355), 0.052, side=-1)(P) * (P[:, 2] < -0.05))
    c.col = mix(c.col, M.rgb("33302e") * (0.8 + 0.4 * fbm(P, 30, 2))[:, None], inside(P, None).astype(F))        # the lining
    c.col = mix(c.col, c.col * F([0.56, 0.53, 0.50]), np.clip(c.cavity * 0.7 + (1 - c.ao) * 0.45, 0, 1) * 0.8)
    c.col = mix(c.col, M.rgb("6b5d49"), smooth(0.14, 0.0, hem + (fbm(P, 9, 3) - 0.5) * 0.14) * 0.45)


def lapels():
    """A stiff stand collar, open at the throat, turned back into lapels."""
    k = []
    for s in (1, -1):
        k.append(tube([(s * 0.040, 1.120, 0.158), (s * 0.075, 1.270, 0.168), (s * 0.115, 1.420, 0.118), (s * 0.128, 1.500, 0.045)], [0.010, 0.036, 0.046, 0.030], n=16, flat=(1.0, 0.20), z=(0, 0, 1)))
    st = Cone((0, 1.455, -0.030), (0, 1.640, -0.062), 0.130, 0.158, (1.06, 1.0)).shell(-0.012, 0)
    st = garment(Cone((0, 1.455, -0.030), (0, 1.650, -0.062), 0.130, 0.160, (1.06, 1.0)), lambda P: np.maximum.reduce([P[:, 1] - 1.625 + 1.2 * np.maximum(P[:, 2] + 0.04, 0), 1.47 - P[:, 1], 0.055 + (P[:, 1] - 1.47) * 0.5 - np.abs(P[:, 0]) - (P[:, 2] < 0) * 9]).astype(F), 0.012)[0]
    return Union([st] + k, 0.008)


def lapel_paint(c):
    V.shell(None, "2c2e32", rough=0.55, wear=0.1)(c)
    P = c.P
    top = np.where(P[:, 1] > 1.52, line(P[:, 1] - 1.612 + 1.2 * np.maximum(P[:, 2] + 0.04, 0), 0.0035), 0)
    c.col = mix(c.col, M.rgb(V.COPPER), top)


def mantle():
    """Four long graphite blades over the right shoulder, each lapping the next."""
    k = []
    c = SHO * [-1, 1, 1]
    for i in range(4):
        d = 0.026 * i
        b = Ball(c + [-0.012 - d, -0.012 - 0.045 * i, -0.004], (0.112 - 0.004 * i, 0.128, 0.134 - 0.006 * i)).shell(-0.007, 0)
        b = b.cut(Half(c + [-d, -0.022 - 0.050 * i, 0], norm((0.45, 1, 0))), 0.003).cut(Half(c + [0.075 - d, 0, 0], (-1, 0, 0)), 0.003)
        k.append(b)
    return Union(k)


def shell():
    """Her helmet: the issue shell, a brow, and the comb."""
    k = [V.helmet()]
    for i, (x, L) in enumerate(((0.0, 0.250), (0.034, 0.215), (-0.034, 0.215), (0.064, 0.165), (-0.064, 0.165))):
        a = EGG + [x, 0.112 - 0.45 * abs(x), -0.020]
        d = norm((x * 1.0, 0.36, -1.0))
        k.append(tube([a - d * 0.02 - [0, 0.02, 0], a + d * L * 0.45 + [0, 0.014, 0], a + d * L], [0.013, 0.0095, 0.0025], n=10, flat=(0.40, 1.5), z=(0, 1, 0)))
    k += [tube([EGG + [-0.112, -0.020, -0.010], EGG + [-0.112, -0.062, 0.060], EGG + [-0.060, -0.090, 0.112]], [0.0065, 0.0055, 0.0040], n=12), Ball(EGG + [-0.055, -0.092, 0.114], (0.013, 0.008, 0.008))]
    return Union(k)


def shell_paint(c):
    V.shell(None, WHITE, rough=0.22, wear=0.08, dust=0.06)(c)
    q = c.P - F(EGG)
    comb = np.clip(smooth(0.128, 0.134, q[:, 1]) + smooth(-0.142, -0.150, q[:, 2]), 0, 1)
    c.col = mix(c.col, M.rgb("26282c"), np.clip(comb + smooth(0.105, 0.110, np.abs(q[:, 0])) + smooth(-0.128, -0.134, q[:, 2]), 0, 1))
    c.col = mix(c.col, M.rgb(V.COPPER), line(q[:, 0], 0.0040) * (q[:, 1] > 0.05) * (1 - comb))
    m = V.mark((EGG[2] - 0.060, EGG[1] + 0.045), 0.0125, (2, 1))(c.P) * (c.P[:, 0] < -0.055) + V.mark((EGG[2] - 0.060, EGG[1] + 0.045), 0.0125, (2, 1), -1)(c.P) * (c.P[:, 0] > 0.055)
    c.col = mix(c.col, M.rgb(V.COPPER), m)


def glass(c):
    """The company's black oval, with one narrow upright light."""
    V.visor_glass(c)
    q = c.P - F(EGG)
    c.glow[:, 2] = line(q[:, 0], 0.0022, 0.0010) * smooth(0.050, 0.040, np.abs(q[:, 1] + 0.012)) * 0.55
    c.col = mix(M.rgb("0b0d10") * np.ones_like(c.col), M.rgb("c07a34"), (c.glow[:, 2] > 0.1) * 0.8).astype(F)


PLAIT = curve([HEAD + [0, -0.030, -0.140], (0.004, 1.535, -0.196), (0.010, 1.400, -0.222), (0.004, 1.250, -0.212), (-0.006, 1.120, -0.186), (-0.004, 1.010, -0.186)], 34)


def plait():
    """Three strands over and under."""
    k = []
    P = np.array(PLAIT)
    for s in range(3):
        pts = []
        for i, p in enumerate(P):
            a = i * 0.72 + s * 2 * math.pi / 3
            w = 0.0165 * (1 - 0.35 * i / 34)
            pts.append(p + [math.sin(a) * w, 0, math.sin(2 * a) * w * 0.55])
        k.append(tube(pts, list(np.linspace(0.0150, 0.0085, len(pts)))))
    k.append(tube([P[-1], P[-1] - [0, 0.050, 0.004], P[-1] - [0, 0.105, -0.004]], [0.011, 0.015, 0.002], n=6))
    return Union(k, 0.003)


def plait_paint(c):
    n = fbm(c.P, 60, 3, s=(1, 0.3, 1))
    c.col = (M.rgb("8d8579") * (0.45 + 0.9 * n)[:, None]).astype(F)
    c.col = mix(c.col, c.col * 0.35, np.clip(c.cavity + (1 - c.ao) * 0.6, 0, 1))
    c.rough = (0.42 + 0.2 * n).astype(F)
    M.finish(c, 0.0)


def rings():
    k = []
    for i in (2, 17, 33):
        d = norm(np.array(PLAIT[min(i + 1, 33)]) - PLAIT[max(i - 1, 0)])
        k += [Ring(np.array(PLAIT[i]) + d * o, d, 0.0245 - 0.0002 * i, 0.0048) for o in (-0.006, 0.006)]
    return Union(k)


SL = (ELB + WRI) / 2 + [0.020, 0.062, 0.004]


def slate():
    """A field slate strapped along the left forearm."""
    k = [Box(SL, (0.180, 0.016, 0.104), 0.006, ch=0.004).cut(Box(SL + [0, 0.012, 0], (0.156, 0.014, 0.082), 0.002)), Box(SL - [0, 0.012, 0], (0.120, 0.016, 0.070), 0.004)]
    k += [Ring(SL + [x, -0.062, 0], (1, 0, 0), 0.056, 0.006, 2.0) for x in (-0.050, 0.050)]
    return Union(k)


def slate_glass(c):
    """A map of the floor, one square on it lit."""
    q = c.P - F(SL)
    c.col = (M.rgb("0e1012") * np.ones((len(c.P), 1), F)).astype(F)
    u, v = q[:, 0] / 0.013, q[:, 2] / 0.013
    grid = np.maximum(line((u % 1) - 0.5, 0.06, 0.03), line((v % 1) - 0.5, 0.06, 0.03))
    room = smooth(0.50, 0.55, noise(np.floor(np.stack([u, v * 0, v], 1) + 0.5).astype(F), 0.6, off=4))
    one = (np.floor(u + 0.5) == 2) & (np.floor(v + 0.5) == -1)
    c.glow[:, 2] = np.clip(grid * 0.05 + room * 0.05 + one * 0.4, 0, 1)
    c.col = mix(c.col, M.rgb("a06a34"), np.clip(c.glow[:, 2] * 1.6, 0, 1)).astype(F)
    c.rough[:] = 0.12


def parts():
    k = V.kit(0.62)
    Q.drop(k, "pad", "belt", "collar")
    k["helmet"] = Part("helmet", shell(), shell_paint, "Head", 0.0032, 3200, uv=1.35, hide=False)
    k["visor"].mat = glass
    k["trousers"].mat = V.cloth(None, "45474a")
    co, inside = coat()
    b = ["pelvis", "spine_01", "spine_02", "spine_03", "clavicle_l", "clavicle_r", "upperarm_l", "upperarm_r", "thigh_l", "thigh_r"]
    Q.put(k,
          Part("coat", co, lambda c: coat_paint(c, inside), b, 0.0058, 8200, detail=S.weave, soft=0.055, hide=False, uv=1.1),
          Part("lapels", lapels(), lapel_paint, ["spine_01", "spine_02", "spine_03"], 0.0040, 1400, soft=0.04, hide=False, uv=1.1),
          Part("mantle", mantle(), V.shell(lambda P: line((P[:, 1] - SHO[1] + 0.012 + 0.45 * -(P[:, 0] + SHO[0])) % 0.0389 - 0.004, 0.0024)), ["clavicle_r", "upperarm_r"], 0.0036, 2000, soft=0.03, hide=False, uv=1.2),
          Part("belt", V.belt().cut(Half((0, 0, 0.045), (0, 0, -1))), M.rubber("1a1b1d", rough=0.6, dust=0.1), "pelvis", 0.0038, 1100, hide=False),
          Part("plait", plait(), plait_paint, ["pelvis", "spine_01", "spine_02", "spine_03", "neck_01", "Head"], 0.0030, 2000, soft=0.05, uv=1.2, hide=False),
          Part("rings", rings(), M.metal(V.COPPER, rough=0.3, edge="d89a68", dust=0.05), ["pelvis", "spine_01", "spine_02", "spine_03", "neck_01", "Head"], 0.0024, 500, soft=0.05, hide=False),
          Part("slate", slate(), V.shell(None, "1f2124", rough=0.3), "lowerarm_l", 0.0032, 900, hide=False),
          Part("slate_glass", Box(SL + [0, 0.004, 0], (0.156, 0.004, 0.082), 0.001), slate_glass, "lowerarm_l", 0.0022, 60, uv=1.6, hide=False))
    return list(k.values())
