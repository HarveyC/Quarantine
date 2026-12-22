"""Every gun a soldier can carry, sculpted once in one file: assets/characters/guns.glb holds a mesh
per look (view/gun_models.gd). Gun space: +Z out of the barrel, +Y up, origin at the grip."""
import numpy as np

import paint as M
from build import Part, Skeleton
from sdf import Ball, Box, Cone, Half, Plate, Ring, Rod, Union, euler, fbm, frame, norm, rect, tube

SIZE = 2048
SIDE = euler(0, 90)      # plate x -> gun -z..., used through side()


def side(poly, w, y=0.0, z=0.0, x=0.0, e=0.0025, ch=0.003):
    """A profile drawn as (z, y) points, `w` wide across the gun."""
    return Plate([(-a, b) for a, b in poly], w, (x, y, z), SIDE, e=e, ch=ch)


def grip(a=16, l=0.105):
    R = euler(a)
    c = np.array([0, -0.030, -0.012])
    g = Box(c, (0.034, l, 0.050), 0.012, R)
    for i in range(5):
        g = g.cut(Box(c + R @ np.array([0, 0.012 - i * 0.012, -0.027]), (0.05, 0.0035, 0.008), 0.001, R))
    return g


def guard(z=0.045, r=0.026):
    return Ring((0, 0.004, z), (1, 0, 0), r, 0.0035, 1.9, (0.9, 1.15))


def rail(z0, z1, y, w=0.021):
    n = max(2, int((z1 - z0) / 0.0125))
    k = [Box((0, y, (z0 + z1) / 2), (w * 0.72, 0.009, z1 - z0), 0.001)]
    for i in range(n):
        k.append(Box((0, y + 0.006, z0 + (i + 0.5) * (z1 - z0) / n), (w, 0.007, 0.0068), 0.0008))
    return Union(k)


def barrel(z0, z1, y, r, brake=0.045, rb=None):
    k = [Rod((0, y, z0), (0, y, z1), r, 0.002)]
    if brake:
        rb = rb or r * 1.65
        b = Rod((0, y, z1 - brake), (0, y, z1), rb, 0.003)
        for i in range(3):
            b = b.cut(Box((0, y + rb * 0.4, z1 - brake + 0.010 + i * brake * 0.27), (0.1, rb * 1.0, brake * 0.13), 0.001))
        k.append(b)
    b = Union(k)
    return b.cut(Rod((0, y, z1 - 0.03), (0, y, z1 + 0.01), r * 0.55, 0.0005))


def optic(z, y, r=0.019, l=0.075):
    k = [Rod((0, y, z - l / 2), (0, y, z + l / 2), r, 0.003), Rod((0, y, z + l * 0.22), (0, y, z + l / 2 + 0.004), r * 1.22, 0.003), Rod((0, y, z - l / 2 - 0.004), (0, y, z - l * 0.3), r * 1.14, 0.003),
         Rod((0, y + r * 0.8, z), (0, y + r * 1.55, z), r * 0.42, 0.002), Rod((r * 0.8, y, z), (r * 1.5, y, z), r * 0.42, 0.002), Box((0, y - r - 0.004, z), (0.022, 0.016, l * 0.55), 0.003)]
    return Union(k).cut(Rod((0, y, z + l * 0.42), (0, y, z + l), r * 0.98, 0.001), 0).cut(Rod((0, y, z - l), (0, y, z - l * 0.45), r * 0.85, 0.001), 0)


def lens(z, y, r=0.019, l=0.075):
    return Union([Rod((0, y, z + l * 0.40), (0, y, z + l * 0.43), r * 1.0, 0.001), Rod((0, y, z - l * 0.47), (0, y, z - l * 0.44), r * 0.86, 0.001)])


def magazine(z, y, h, d=0.052, w=0.026, curve=0.0, tilt=6):
    """Box magazine hanging from (y, z); `curve` sweeps its foot forward."""
    k = []
    n = 5
    for i in range(n):
        t = (i + 0.5) / n
        k.append((Box((0, y - h * t, z + curve * t * t + 0.004 * t), (w, h / n * 1.35, d), 0.004, euler(-tilt - curve * 260 * t)), 0.004))
    m = Union(k)
    for i in (1, 2, 3):
        for s in (1, -1):
            m = m.cut(Box((s * w * 0.5, y - h * i / 4, z + curve * (i / 4) ** 2), (0.005, 0.005, d * 0.7), 0.001, euler(-tilt)))
    return m | Box((0, y - h - 0.002, z + curve + 0.004), (w + 0.005, 0.010, d + 0.006), 0.003, euler(-tilt - curve * 260))


def stock(z0, z1, y0, y1, w=0.032):
    """Skeleton stock from the receiver at z0 back to the butt at z1."""
    s = side([(z0, y0 - 0.034), (z0, y0 + 0.012), (z1 + 0.02, y0 + 0.014), (z1, y0 + 0.008), (z1, y1), (z1 + 0.022, y1), (z1 + 0.05, y0 - 0.052)], w, ch=0.006)
    return s.cut(side([(z0 - 0.045, y0 - 0.022), (z0 - 0.045, y0 - 0.008), (z1 + 0.036, y0 - 0.010), (z1 + 0.034, y1 + 0.034)], w * 2, ch=0)) | Box((0, (y0 + y1) / 2 + 0.004, z1 - 0.004), (w + 0.004, y0 - y1 + 0.018, 0.014), 0.005)


def rifle():
    up = side([(-0.075, 0.046), (-0.070, 0.082), (0.150, 0.082), (0.158, 0.046)], 0.046)
    lo = side([(-0.070, 0.022), (-0.078, 0.052), (0.150, 0.052), (0.148, 0.020), (0.122, 0.008), (0.066, 0.008), (0.056, 0.020)], 0.040)
    lo = lo.cut(Box((0.022, 0.034, 0.02), (0.004, 0.004, 0.10), 0.001))
    body = Union([up, lo, Box((0.024, 0.062, 0.055), (0.008, 0.017, 0.060), 0.002), Rod((-0.020, 0.062, -0.020), (-0.030, 0.062, -0.020), 0.007), Rod((0.018, 0.034, -0.03), (0.025, 0.034, -0.03), 0.006)])
    hg = side([(0.155, 0.030), (0.158, 0.086), (0.375, 0.084), (0.385, 0.062), (0.372, 0.034)], 0.050, ch=0.012)
    for i in range(5):
        for s in (1, -1):
            hg = hg.cut(Box((s * 0.026, 0.060, 0.190 + i * 0.038), (0.014, 0.013, 0.024), 0.004))
    metal = Union([barrel(0.34, 0.520, 0.060, 0.0095), rail(-0.065, 0.370, 0.085), guard(0.042), Box((0.030, 0.050, 0.335), (0.026, 0.022, 0.050), 0.004)])
    return dict(paint=Union([body, stock(-0.070, -0.195, 0.062, -0.026)]), poly=Union([hg, grip(), Box((0, 0.012, 0.250), (0.030, 0.050, 0.030), 0.008, euler(-12))]), metal=metal,
                dark=Union([magazine(0.095, 0.014, 0.130, curve=0.030), optic(0.045, 0.121)]), lens=lens(0.045, 0.121), muzzle=(0, 0.060, 0.525), support=(0, 0.030, 0.185))


def dmr():
    body = Union([side([(-0.085, 0.020), (-0.090, 0.078), (0.190, 0.080), (0.198, 0.040), (0.160, 0.016)], 0.044), Box((0.024, 0.060, 0.06), (0.008, 0.017, 0.075), 0.002), Rod((0.02, 0.066, -0.045), (0.052, 0.060, -0.052), 0.006), Ball((0.055, 0.059, -0.053), 0.010)])
    hg = side([(0.190, 0.030), (0.195, 0.078), (0.440, 0.074), (0.450, 0.058), (0.436, 0.036)], 0.044, ch=0.010)
    st = side([(-0.085, 0.018), (-0.085, 0.070), (-0.130, 0.076), (-0.215, 0.078), (-0.218, -0.030), (-0.190, -0.030), (-0.120, 0.004)], 0.036, ch=0.008).cut(side([(-0.125, 0.026), (-0.125, 0.048), (-0.188, 0.048), (-0.188, 0.010)], 0.1, ch=0))
    metal = Union([barrel(0.42, 0.760, 0.060, 0.0105, 0.070), rail(-0.075, 0.190, 0.082), guard(0.042)] + [tube([(s * 0.012, 0.034, 0.42), (s * 0.018, 0.030, 0.30), (s * 0.020, 0.030, 0.27)], 0.0055) for s in (1, -1)])
    return dict(paint=Union([body, st, Box((0, 0.088, -0.150), (0.030, 0.018, 0.075), 0.005)]), poly=Union([hg, grip()]), metal=metal,
                dark=Union([magazine(0.110, 0.018, 0.085, d=0.062), optic(0.045, 0.132, 0.024, 0.210)]), lens=lens(0.045, 0.132, 0.024, 0.210), muzzle=(0, 0.060, 0.765), support=(0, 0.032, 0.205))


def pdw():
    body = side([(-0.080, 0.016), (-0.084, 0.076), (0.150, 0.080), (0.175, 0.062), (0.170, 0.024), (0.030, 0.018)], 0.046, ch=0.007)
    for i in range(4):
        body = body.cut(Box((0, 0.081, 0.030 + i * 0.024), (0.06, 0.008, 0.010), 0.002))
    metal = Union([barrel(0.16, 0.275, 0.055, 0.0095, 0.075, 0.0165), guard(0.042), rail(-0.07, 0.015, 0.081)] + [Rod((s * 0.017, 0.055, -0.08), (s * 0.017, 0.055, -0.185), 0.0045) for s in (1, -1)])
    return dict(paint=body, poly=Union([grip(10), Box((0, 0.012, -0.188), (0.040, 0.105, 0.014), 0.005), Box((0, -0.006, 0.150), (0.028, 0.060, 0.026), 0.009, euler(-14))]), metal=metal,
                dark=Union([magazine(0.082, 0.014, 0.165, d=0.034, w=0.024, tilt=3), optic(-0.02, 0.114, 0.016, 0.045)]), lens=lens(-0.02, 0.114, 0.016, 0.045), muzzle=(0, 0.055, 0.28), support=(0, 0.018, 0.150))


def shotgun():
    body = side([(-0.080, 0.018), (-0.086, 0.066), (-0.040, 0.086), (0.170, 0.084), (0.176, 0.018), (0.060, 0.012)], 0.048, ch=0.008)
    body = body.cut(Box((0.024, 0.056, 0.070), (0.012, 0.022, 0.080), 0.004))
    pump = Rod((0, 0.030, 0.215), (0, 0.030, 0.345), 0.029, 0.008)
    for i in range(6):
        pump = pump.cut(Ring((0, 0.030, 0.232 + i * 0.019), (0, 0, 1), 0.031, 0.004))
    metal = Union([barrel(0.16, 0.520, 0.066, 0.0145, 0.050, 0.020), Rod((0, 0.030, 0.16), (0, 0.030, 0.440), 0.0125), guard(0.042), Box((0, 0.048, 0.435), (0.026, 0.056, 0.016), 0.004), Box((0, 0.088, 0.500), (0.004, 0.014, 0.012), 0.001), rail(-0.03, 0.14, 0.088)])
    shells = Union([Rod((-0.036, 0.034, 0.000 + i * 0.026), (-0.036, 0.078, 0.000 + i * 0.026), 0.0098, 0.002) for i in range(5)])
    return dict(paint=body, poly=Union([pump, grip(20), side([(-0.080, 0.014), (-0.080, 0.062), (-0.200, 0.052), (-0.205, -0.050), (-0.180, -0.052)], 0.036, ch=0.009)]), metal=metal,
                dark=Box((-0.028, 0.050, 0.052), (0.010, 0.030, 0.135), 0.003), shells=shells, muzzle=(0, 0.066, 0.525), support=(0, 0.004, 0.235))


def lmg():
    body = Union([side([(-0.100, 0.010), (-0.106, 0.084), (0.180, 0.092), (0.190, 0.012), (0.060, 0.004)], 0.058, ch=0.008), side([(-0.06, 0.088), (-0.05, 0.110), (0.120, 0.112), (0.135, 0.090)], 0.050, ch=0.008)])
    sh = Rod((0, 0.056, 0.185), (0, 0.056, 0.440), 0.034, 0.004)
    for i in range(6):
        for a in range(6):
            t = a * np.pi / 3
            sh = sh.cut(Ball((np.sin(t) * 0.034, 0.056 + np.cos(t) * 0.034, 0.212 + i * 0.038), (0.012, 0.012, 0.013)))
    metal = Union([sh, barrel(0.42, 0.640, 0.056, 0.0125, 0.065, 0.021), guard(0.042), Rod((0.030, 0.050, 0.02), (0.058, 0.050, 0.02), 0.007)] + [tube([(s * 0.018, 0.020, 0.440), (s * 0.028, 0.002, 0.33), (s * 0.030, 0.000, 0.22)], 0.0075) for s in (1, -1)])
    metal = metal | tube([(0.0, 0.112, 0.10), (0.0, 0.158, 0.13), (0.0, 0.160, 0.20), (0.0, 0.118, 0.215)], 0.0075, n=10)
    box = Box((0, -0.066, 0.108), (0.092, 0.120, 0.125), 0.008, ch=0.012)
    for i in range(3):
        box = box.cut(Box((0, -0.040 - i * 0.026, 0.108), (0.2, 0.006, 0.09), 0.001))
    belt = Union([Rod((0.030 + 0.006 * i, 0.058 - 0.0125 * i, 0.080), (0.030 + 0.006 * i, 0.058 - 0.0125 * i, 0.140), 0.0058, 0.001) for i in range(7)])
    return dict(paint=body, poly=Union([grip(14), stock(-0.10, -0.215, 0.060, -0.040, 0.040)]), metal=metal, dark=box, shells=belt, muzzle=(0, 0.056, 0.645), support=(0, 0.018, 0.220))


def sidearm():
    sl = side([(-0.062, 0.046), (-0.058, 0.082), (0.150, 0.082), (0.156, 0.074), (0.154, 0.046)], 0.032, ch=0.005)
    for i in range(6):
        sl = sl.cut(Box((0, 0.066, -0.050 + i * 0.008), (0.05, 0.030, 0.0035), 0.0005, euler(12)))
    sl = sl.cut(Box((0.012, 0.074, 0.050), (0.020, 0.018, 0.034), 0.002))
    fr = Union([side([(-0.050, 0.022), (-0.066, 0.046), (0.150, 0.047), (0.150, 0.030), (0.062, 0.028), (0.050, 0.020)], 0.028, ch=0.004), Box((0, 0.024, 0.115), (0.024, 0.018, 0.046), 0.004)])
    return dict(paint=sl, poly=Union([fr, grip(14, 0.110), Box((0, -0.084, -0.028), (0.036, 0.010, 0.056), 0.004, euler(14))]), metal=Union([barrel(0.12, 0.170, 0.064, 0.0085, 0), guard(0.040, 0.024), Box((0, 0.087, -0.050), (0.018, 0.009, 0.010), 0.002), Box((0, 0.087, 0.140), (0.004, 0.010, 0.010), 0.001)]),
                lamp=Rod((0, 0.024, 0.139), (0, 0.024, 0.142), 0.008, 0.001), muzzle=(0, 0.064, 0.175), support=(0, -0.012, 0.028))


def carbine():
    body = side([(-0.080, 0.020), (-0.086, 0.078), (0.165, 0.080), (0.172, 0.018), (0.060, 0.012)], 0.044, ch=0.007)
    hg = side([(0.165, 0.026), (0.170, 0.082), (0.305, 0.076), (0.312, 0.036)], 0.048, ch=0.012)
    vial = Union([Rod((0.036, 0.056, -0.050), (0.036, 0.056, 0.110), 0.0145, 0.005)])
    cage = Union([Ring((0.036, 0.056, z), (0, 0, 1), 0.0155, 0.0032) for z in (-0.045, 0.005, 0.055, 0.105)] + [Box((0.028, 0.056, 0.03), (0.014, 0.012, 0.150), 0.002), tube([(0.036, 0.056, 0.115), (0.036, 0.060, 0.165), (0.024, 0.062, 0.200)], 0.0045, n=8)])
    return dict(paint=Union([body, stock(-0.080, -0.195, 0.060, -0.022)]), poly=Union([hg, grip()]), metal=Union([barrel(0.29, 0.430, 0.058, 0.010, 0.060, 0.016), rail(-0.07, 0.300, 0.083), guard(0.042), cage]),
                dark=Union([magazine(0.090, 0.016, 0.110), optic(0.03, 0.118, 0.017, 0.05)]), lens=lens(0.03, 0.118, 0.017, 0.05), vial=vial, muzzle=(0, 0.058, 0.435), support=(0, 0.026, 0.18))


LOOKS = {"rifle": rifle, "dmr": dmr, "pdw": pdw, "shotgun": shotgun, "lmg": lmg, "sidearm": sidearm, "carbine": carbine}


def skeleton():
    sk = Skeleton()
    sk.add("root", None, (0, 0, 0))
    return sk


def shells(c):
    c.col[:] = M.rgb("8c3a26") * (0.8 + 0.4 * fbm(c.P, 60, 3))[:, None]
    c.rough[:] = 0.5
    M.finish(c, 0, dirt=0.5)


def parts():
    fine = lambda P: (fbm(P, 700, 2) - 0.5) * 0.0004
    paint = {"paint": M.painted("4c4d45", 0.75, primer=None, dust=0, rough=0.5), "poly": M.rubber("26272a", 0.75, dust=0), "metal": M.metal("3c3d40", 0.38, dust=0), "dark": M.painted("2b2c2d", 0.7, primer=None, dust=0),
             "lens": M.glowing("7a3a18", 2, 0.35), "lamp": M.glowing("ffd9a0", 2, 0.8), "vial": M.sac(), "shells": shells}
    tris = {"paint": 1300, "poly": 1300, "metal": 2200, "dark": 1200, "lens": 80, "lamp": 60, "vial": 240, "shells": 500}
    out = []
    for look, fn in LOOKS.items():
        d = fn()
        for m, node in d.items():
            if m in ("muzzle", "support"):
                continue
            res = 0.0016 if look != "sidearm" else 0.0012
            out.append(Part(look + "_" + m, node, paint[m], "root", res, tris[m] if look != "sidearm" else tris[m] // 2, mesh=look, detail=fine if m == "poly" else None, ao=False, hide=False, uv=1.0 if look in ("rifle", "sidearm") else 0.75))
    return out


if __name__ == "__main__":      # the sockets view/gun_models.gd needs
    for look, fn in LOOKS.items():
        d = fn()
        print('\t"%s": {"muzzle": Vector3%s, "support": Vector3%s},' % (look, d["muzzle"], d["support"]))
