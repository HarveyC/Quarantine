"""The Medic: bone-white hard shells, round lit goggles, and a field hospital on the back."""
import numpy as np

import paint as M
import soldier as S
import squad as Q
import trooper as T
from build import Part
from sdf import Ball, Box, Cone, F, Half, Plate, Ring, Rod, Union, euler, mix, norm, smooth, tube

skeleton = S.skeleton
HEAD, SHO, ELB, WRI, PACK = S.HEAD, S.SHO, S.ELB, S.WRI, S.PACK
WHITE = "94938b"
CASE = PACK + [0, 0.0, -0.020]


def plus(x, y, r, w):
    def f(c):
        on = Q.cross(c, x, y, r, w)
        c.col = mix(c.col, F([0.62, 0.62, 0.62]), on)
        c.team = np.maximum(c.team, on)
    return f


def arm_plus(c):
    on = Q.cross(c, SHO[0] + 0.045, SHO[2], 0.028, 0.0095, (0, 2))
    c.col = mix(c.col, F([0.6, 0.6, 0.6]), on)
    c.team = np.maximum(c.team, on)


def helmet():
    """A smooth rescue helmet that comes down over the ears, with a stubby peak."""
    s = S.helmet_shape(0.004)
    s = s.cut(Union([Box(HEAD + [0, -0.115, 0.070], (0.5, 0.25, 0.25), 0.03), Box(HEAD + [0, -0.170, -0.09], (0.5, 0.18, 0.4), 0.03)], 0.03), 0.006)
    k = [s, (S.helmet_shape(0.013).both(Box(HEAD + [0, 0.026, 0.115], (0.24, 0.020, 0.14), 0.006, euler(14)), 0.004), 0.006)]
    k += [(S.helmet_shape(0.009).both(Box(HEAD + [0, -0.062, -0.08], (0.4, 0.022, 0.22), 0.004), 0.003), 0.004)]
    return Union(k)


def fittings():
    k = [Rod(HEAD + [0.062, 0.070, 0.118], HEAD + [0.066, 0.070, 0.150], 0.021, 0.004), Box(HEAD + [0.060, 0.070, 0.112], (0.036, 0.040, 0.030), 0.004)]
    for s in (1, -1):
        c = HEAD + [s * 0.116, -0.020, -0.012]
        k += [Rod(c - [s * 0.018, 0, 0], c + [s * 0.010, 0, 0], 0.036, 0.008)]
    k += [Ring(HEAD + [0, 0.052, -0.008], norm((0, 1, 0.05)), 0.125, 0.0035, 3.2, (0.94, 1.12))]
    return Union(k)


def case():
    """Hard medical case: ribbed corners, a latch, a bedroll strapped on top."""
    c = CASE
    k = [Box(c, (0.300, 0.330, 0.135), 0.018, ch=0.020)]
    for s in (1, -1):
        k += [Box(c + [s * 0.118, 0, -0.010], (0.022, 0.336, 0.142), 0.006), Box(c + [s * 0.060, 0.150, -0.066], (0.030, 0.026, 0.014), 0.003)]
    h = Union(k, 0.002)
    return h.cut(Box(c + [0, 0.110, 0], (0.40, 0.005, 0.30), 0.001))


def roll():
    y = CASE + [0, 0.207, 0.004]
    k = [Rod(y - [0.165, 0, 0], y + [0.165, 0, 0], 0.044, 0.012)]
    return Union(k).disp(lambda P: (np.sin(np.hypot(P[:, 1] - y[1], P[:, 2] - y[2]) * 600) * 0.0012).astype(F) + S.drape(P, 16, (0.3, 1, 1), 0.004), 0.006)


def bindings():
    y = CASE + [0, 0.207, 0.004]
    k = [Ring(y + [s * 0.095, 0, 0], (1, 0, 0), 0.046, 0.003, 3.4) for s in (1, -1)]
    k += [Box(CASE + [s * 0.095, 0.02, -0.071], (0.022, 0.300, 0.006), 0.002) for s in (1, -1)]
    k += [Rod(CASE + [s * 0.172, -0.13, 0.0], CASE + [s * 0.172, 0.075, 0.0], 0.030, 0.012) for s in (1, -1)]       # oxygen, both sides
    k += [Rod(CASE + [s * 0.172, 0.075, 0.0], CASE + [s * 0.172, 0.105, 0.0], 0.013, 0.003) for s in (1, -1)]
    return Union(k)


def beacon():
    """The regulator's core, showing through the case as a lit cross."""
    c = CASE + [0, -0.020, -0.070]
    return Union([Box(c, (0.120, 0.040, 0.012), 0.003), Box(c, (0.040, 0.120, 0.012), 0.003)])


def injector():
    """Dose rack on the left forearm: a cradle and three vials."""
    a = ELB + (WRI - ELB) * 0.48 + [0, 0.066, 0]
    k = [Box(a, (0.130, 0.020, 0.086), 0.005, ch=0.006), Box(a + [0.056, 0.014, 0], (0.014, 0.028, 0.086), 0.003), Box(a + [-0.056, 0.014, 0], (0.014, 0.028, 0.086), 0.003)]
    k += [Rod(a + [0.060, 0.008, 0], a + [0.100, -0.004, 0], 0.010, 0.002, 0.005)]
    return Union(k)


def vials():
    a = ELB + (WRI - ELB) * 0.48 + [0, 0.086, 0]
    return Union([Rod(a + [-0.050, 0, z], a + [0.050, 0, z], 0.0105, 0.003) for z in (-0.026, 0, 0.026)])


def satchel():
    h = S.HIP * [-1, 1, 1]
    c = h + [-0.128, -0.120, -0.015]
    R = euler(0, -90, -5)
    k = [Box(c, (0.170, 0.155, 0.070), 0.014, R), Box(c + [-0.010, 0.040, 0], (0.176, 0.082, 0.062), 0.010, R)]
    return Union(k, 0.004)


def sling():
    return tube([(-0.205, 0.93, -0.05), (-0.150, 1.10, 0.115), (-0.02, 1.28, 0.172), (0.105, 1.44, 0.118), (0.118, 1.535, -0.02), (0.06, 1.44, -0.165), (-0.10, 1.12, -0.150), (-0.205, 0.95, -0.06)], 0.018, flat=(1.0, 0.30), n=30)


def parts():
    k = T.kit()
    white = M.painted(WHITE, 0.5, primer="6b6a62", dust=0.12)
    Q.drop(k, "pauldron_low", "radio", "antenna", "regulator", "core", "holster", "visor")
    rim, glass = Q.goggles()
    k["pauldron"].mat = M.painted(WHITE, 0.5, primer="6b6a62", dust=0.12, stripes=arm_plus)
    k["plate_front"].mat = M.painted(WHITE, 0.5, primer="6b6a62", dust=0.12, stripes=plus(0, 1.330, 0.044, 0.0145))
    for n in ("kneepad", "bracer", "gorget"):
        k[n].mat = white
    Q.split(k, "bracer")
    k.pop("bracer_l")
    Q.put(k,
          Part("helmet", helmet(), M.painted(WHITE, 0.5, primer="6b6a62", dust=0.12, stripes=T.crest_stripe), "Head", 0.0035, 2000, uv=1.4),
          Part("helmet_fit", fittings(), M.metal(Q.DARK), "Head", 0.0025, 900, uv=1.1),
          Part("headlamp", Rod(HEAD + [0.066, 0.070, 0.148], HEAD + [0.0665, 0.070, 0.153], 0.017, 0.002), M.glowing("d8c79a", 2, 0.9), "Head", 0.0025, 90),
          Part("goggle_rim", rim, M.rubber("202224", dust=0.1, top=0), "Head", 0.0025, 900, uv=1.3),
          Part("goggles", glass, M.glowing("2a2a2a", 0, 0.9), "Head", 0.0025, 260, uv=1.2),
          Part("case", case(), M.painted(WHITE, 0.6, primer="6b6a62", dust=0.16), "spine_03", 0.004, 1500, uv=1.1),
          Part("beacon", beacon(), M.glowing("8a8a86", 0, 1.0), "spine_03", 0.003, 200, uv=0.7),
          Part("bindings", bindings(), M.metal("5a5e60", rough=0.5), "spine_03", 0.0032, 1500),
          Part("roll", roll(), M.cloth("5f6152", var=0.3), "spine_03", 0.0045, 700, detail=S.weave),
          Part("injector", injector(), M.metal("45494c"), "lowerarm_l", 0.003, 700),
          Part("vials", vials(), M.glowing("b8743a", 2, 0.22), "lowerarm_l", 0.003, 360),
          Part("satchel", satchel(), M.cloth("4c4a40", var=0.3), "thigh_r", 0.0045, 900, detail=S.weave),
          Part("sling", sling(), M.cloth("4d5050", var=0.25), ["pelvis", "spine_01", "spine_02", "spine_03"], 0.0035, 900, soft=0.06, hide=False))
    return list(k.values()) + S.infection_parts()
