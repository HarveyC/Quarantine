"""A coolant valve: the Engine's lifeline, still hissing. A gate valve as tall as a man on a riser out
of the floor, white with frost where the pipe is coldest, its needle jammed over in the last of the
amber."""
import math

import numpy as np

import machine as X
import nests as N
import paint as M
from anim import keys
from bore_engine import YEL, grime
from breaker import soot  # noqa: F401
from build import Part, Skeleton
from machine import V, bolts, both
from sdf import Ball, Box, Cone, F, Ring, Rod, Union, euler, fbm, mix, norm, smooth, tube

HUB = V(0, 1.290, 0.0)
G = V(0.0, 0.985, 0.235)                # the gauge


def skeleton():
    sk = Skeleton()
    sk.add("root", None, (0, 0, 0))
    sk.add("spine_03", "root", (0, 0.60, 0), tail=(0, 0.95, 0))
    sk.add("bonnet", "spine_03", (0, 0.930, -0.10), tail=(0, 1.25, 0))
    sk.add("wheel", "bonnet", HUB, tail=HUB + [0, 0.1, 0])
    sk.add("Head", "bonnet", G, tail=G + [0, 0.1, 0])
    sk.add("needle", "Head", G + [0, 0, 0.040], tail=G + [0, 0.08, 0.04])
    sk.add("cap", "root", (0.42, 0.66, 0.0), tail=(0.55, 0.66, 0))
    return sk


def flange(c, d, r, t=0.045):
    d = norm(V(*d))
    c = V(*c)
    k = [Rod(c - d * t, c + d * t, r, 0.006)]
    return Union(k).cut(Ring(c, d, r + 0.004, 0.006), 0.003)


def studs(c, d, r, n=8, l=0.075):
    d = norm(V(*d))
    u = norm(np.cross(d, V(0.3, 0.2, 0.9)))
    w = np.cross(d, u)
    out = []
    for i in range(n):
        t = 2 * math.pi * (i + 0.5) / n
        o = V(*c) + (u * math.cos(t) + w * math.sin(t)) * r
        out += [Rod(o - d * l, o + d * l, 0.0105, 0.002), Rod(o - d * (l * 0.92), o - d * (l * 0.62), 0.021, 0.002, sides=6), Rod(o + d * (l * 0.62), o + d * (l * 0.92), 0.021, 0.002, sides=6)]
    return out


def body():
    k = [Rod((0, 0.0, 0), (0, 0.42, 0), 0.150, 0.01), Ball((0, 0.66, 0), (0.215, 0.225, 0.185)), (Rod((-0.36, 0.66, 0), (0.36, 0.66, 0), 0.140, 0.01), 0.03), (Cone((0, 0.44, 0), (0, 0.60, 0), 0.150, 0.185), 0.03), (Rod((0, 0.70, 0), (0, 0.885, 0), 0.150, 0.01), 0.03)]
    n = Union(k)
    for z in (1, -1):
        n = Union([n, (Box((0, 0.66, z * 0.150), (0.055, 0.40, 0.09), 0.01), 0.015)])
    return n


def flanges():
    k = [flange((0, 0.045, 0), (0, 1, 0), 0.300), flange((0, 0.405, 0), (0, 1, 0), 0.225, 0.042), flange((0, 0.885, 0), (0, 1, 0), 0.215, 0.040)]
    k += [flange((s * 0.375, 0.66, 0), (1, 0, 0), 0.215, 0.042) for s in (1, -1)]
    return Union(k)


def bolting():
    k = studs((0, 0.045, 0), (0, 1, 0), 0.255, 10, 0.065) + studs((0, 0.405, 0), (0, 1, 0), 0.188, 8) + studs((0, 0.885, 0), (0, 1, 0), 0.182, 8)
    for s in (1, -1):
        k += studs((s * 0.375, 0.66, 0), (1, 0, 0), 0.180, 8)
    return Union(k)


def elbows():
    """Out, over, and down through the floor on either side."""
    k = []
    for s in (1, -1):
        k.append(tube([(s * 0.36, 0.66, 0), (s * 0.45, 0.655, 0), (s * 0.515, 0.60, 0), (s * 0.53, 0.50, 0), (s * 0.53, 0.0, 0)], 0.122, n=20))
        k.append(Rod((s * 0.53, 0.0, 0), (s * 0.53, 0.045, 0), 0.200, 0.01))
    return Union(k)


def frost(c):
    X.paint("4f5d63", 1.3)(c)
    P = c.P
    n = fbm(P, 16, 4, off=2)
    k = smooth(0.50, 0.40, np.abs(P[:, 0]) * 0.42 + 0.22 + np.abs(P[:, 1] - 0.62) * 0.42 + (n - 0.5) * 1.1) * 0.9
    c.col = mix(c.col, M.rgb("cfdcdf"), k * (0.55 + 0.45 * fbm(P, 90, 2)))
    c.rough = mix(c.rough, 0.85, k)
    c.metal = (c.metal * (1 - k)).astype(F)


def bonnet():
    k = [Rod((0, 0.925, 0), (0, 0.965, 0), 0.200, 0.008), Cone((0, 0.960, 0), (0, 1.060, 0), 0.125, 0.085)]
    for s in (1, -1):          # the yoke
        k.append((tube([(s * 0.095, 0.97, 0), (s * 0.110, 1.08, 0), (s * 0.085, 1.18, 0), (s * 0.02, 1.215, 0)], 0.026, flat=(1, 1.5), n=10), 0.012))
    k.append((Rod((0, 1.185, 0), (0, 1.245, 0), 0.056, 0.008), 0.012))
    k += [(tube([(0, 0.985, 0.08), G - [0, 0, 0.03]], 0.024), 0.01)]
    return Union(k)


def gauge():
    n = Rod(G - [0, 0, 0.035], G + [0, 0, 0.045], 0.098, 0.008).cut(Rod(G + [0, 0, 0.030], G + [0, 0, 0.08], 0.084, 0.002))
    return Union([n, Rod((0, 1.05, 0), (0, 1.445, 0), 0.0215, 0.003), Rod((0, 1.245, 0), (0, 1.262, 0), 0.050, 0.004, sides=6)])


def dial(c):
    P = c.P
    x, y = P[:, 0] - G[0], P[:, 1] - G[1]
    r, a = np.hypot(x, y), np.degrees(np.arctan2(x, y))
    c.col = np.tile(M.rgb("d8c690"), (len(P), 1)).astype(F)
    tick = (np.abs((a + 180) % 22.5 - 11.25) < 1.8) * (r > 0.055) * (r < 0.074) * (np.abs(a) < 140)
    red = (a > 70) * (a < 135) * (r > 0.062) * (r < 0.074)
    c.col = mix(c.col, M.rgb("9c3a1c"), red.astype(F))
    c.col = mix(c.col, M.rgb("1a1712"), tick.astype(F))
    c.col = mix(c.col, M.rgb("5e4a28"), smooth(0.45, 0.7, fbm(P, 30, 3)) * 0.5)
    c.glow[:, 2] = np.clip(0.55 * (1 - tick) * smooth(0.086, 0.05, r), 0, 1)
    c.rough[:] = 0.3


def wheel():
    y = V(0, 1, 0)
    c = HUB + [0, 0.030, 0]
    k = [Ring(c, y, 0.265, 0.024), Rod(HUB - y * 0.020, HUB + y * 0.040, 0.056, 0.006)]
    for i in range(5):
        d = euler(0, 72 * i) @ V(0, 0, 1)
        k.append((tube([HUB + d * 0.03 + [0, 0.008, 0], HUB + d * 0.15 - [0, 0.018, 0], c + d * 0.262], 0.0165, n=7), 0.012))
    for i in range(15):          # grip
        d = euler(0, 24 * i + 12) @ V(0, 0, 1)
        k.append((Ball(c + d * 0.268, (0.030, 0.027, 0.030)), 0.01))
    return Union(k)


def needle():
    c = G + [0, 0, 0.040]
    return Union([Cone(c - [0, 0.018, 0], c + [0, 0.066, 0], 0.0075, 0.0022, (1, 0.5)), Rod(c - [0, 0, 0.004], c + [0, 0, 0.006], 0.012, 0.002)])


def extras():
    """A drain cock, its chain and a tag somebody wired on."""
    k = [Rod((0.10, 0.52, 0.10), (0.17, 0.50, 0.19), 0.022, 0.003), Rod((0.17, 0.545, 0.19), (0.17, 0.445, 0.19), 0.028, 0.004), tube([(0.17, 0.56, 0.19), (0.17, 0.575, 0.19), (0.10, 0.580, 0.215)], 0.009)]
    k += [Box((-0.115, 0.735, 0.205), (0.085, 0.125, 0.006), 0.002, euler(-6, 0, 7)), tube([(-0.11, 0.795, 0.200), (-0.10, 0.86, 0.185), (-0.08, 0.89, 0.200)], 0.004)]
    return Union(k)


def parts():
    ban = lambda P: (np.abs(P[:, 0]) > 0.44) * smooth(0.24, 0.25, P[:, 1]) * smooth(0.40, 0.39, P[:, 1])

    def band(c):
        P = c.P
        s = ((np.arctan2(P[:, 2], np.abs(P[:, 0]) - 0.53) * 0.122 + P[:, 1]) / 0.105) % 1.0
        on = ban(P)
        c.col = mix(c.col, M.rgb("9a7420"), on * 0.95)
        c.col = mix(c.col, M.rgb("15130e"), on * (s < 0.5) * 0.95)
    red = both(X.paint("7a2c1a", 1.4), M.finish)
    return [
        Part("body", body(), frost, "spine_03", 0.0080, 2000, uv=0.9),
        Part("flanges", flanges(), both(X.paint(YEL, 1.3), grime), "root", 0.0070, 2000, uv=0.8),
        Part("bolting", bolting(), X.steel, "root", 0.0050, 3600, uv=0.5),
        Part("elbows", elbows(), both(frost, band), "root", 0.0085, 1500, uv=0.8),
        Part("bonnet", bonnet(), both(X.paint(YEL, 1.3), grime), "bonnet", 0.0058, 1500, uv=0.9),
        Part("gauge", gauge(), X.steel, "bonnet", 0.0050, 900, uv=0.8),
        Part("dial", Rod(G + [0, 0, 0.028], G + [0, 0, 0.0335], 0.082, 0.001), dial, "bonnet", 0.0040, 160, uv=1.6, hide=False),
        Part("needle", needle(), X.dark, "needle", 0.0024, 120, uv=0.6, hide=False),
        Part("wheel", wheel(), red, "wheel", 0.0052, 2200, uv=0.9),
        Part("extras", extras(), X.steel, "spine_03", 0.0040, 700, uv=0.6),
        Part("slabs", N.slabs([(90, 0.68, 0.16, 8), (62, 0.66, 0.11, 14), (-80, 0.70, 0.15, 10), (-118, 0.62, 0.12, 16), (180, 0.42, 0.13, 12)]), N.concrete, "root", 0.0090, 600, uv=0.6),
    ]


def shake(p, t, a):
    p.move("bonnet", (0.0022 * a * math.sin(2 * math.pi * 11 * t), 0, 0.0018 * a * math.sin(2 * math.pi * 13 * t)))


def idle(t, p):
    """Under more than it was built for."""
    L = 4.0
    w = 2 * math.pi * t / L
    surge = keys({0: 0, 2.4: 0, 2.55: 1, 2.9: 0.7, 3.5: 0, 4.0: 0})(t)
    shake(p, t, 1 + 1.5 * surge)
    p.turn("needle", z=-(78 + 6 * math.sin(3 * w) + 34 * surge + 3 * math.sin(2 * math.pi * 9 * t)))
    p.turn("wheel", y=3 * math.sin(w) + 9 * surge)


def hit(t, p):
    k = keys({0: 0, 0.05: 1, 0.14: -0.5, 0.25: 0.25, 0.5: 0})(t)
    shake(p, t, 4 * abs(k))
    p.turn("bonnet", x=-3 * k, z=2 * k)
    p.turn("needle", z=-(78 + 50 * abs(k)))
    p.turn("wheel", y=24 * keys({0: 0, 0.15: 1, 0.5: 0})(t))


def death(t, p):
    """The studs let go, and the bonnet goes over with the wheel still turning."""
    pop = keys({0: 0, 0.06: 1, 0.24: 0.7, 0.6: 0, 1.8: 0})(t)
    f = keys({0: 0, 0.12: 0.1, 0.62: 1.0, 0.74: 0.90, 0.88: 1.0, 1.8: 1})(t)
    p.move("bonnet", (0, 0.16 * pop + 0.02 * f, -0.10 * f))
    p.turn("bonnet", x=-108 * f, z=8 * f)
    p.turn("wheel", y=430 * (1 - (1 - min(1.0, t / 1.7)) ** 2))
    p.turn("needle", z=-(78 + 57 * keys({0: 0, 0.05: 1, 1.8: 1})(t)) + 100 * keys({0: 0, 0.3: 0, 1.1: 1, 1.8: 1})(t))


def clips(sk):
    return N.clips("CoolantValve", sk, idle, 4.0, hit, death, 1.8)
