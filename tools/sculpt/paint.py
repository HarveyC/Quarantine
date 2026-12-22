"""Paint functions: each fills a Ctx (build.py) with colour, roughness, metal and glow."""
import numpy as np

from sdf import F, cells, fbm, mix, noise, ridge, smooth


def rgb(h):
    h = h.lstrip("#")
    return F([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])


def finish(c, dust=0.35, dust_col="6d6353", top=0.42, dirt=0.75):
    """Common last pass: grime in the creases, dust and mud climbing from the ground."""
    c.col = mix(c.col, c.col * F([0.34, 0.31, 0.28]), np.clip(c.cavity * 0.9 + (1 - c.ao) * 0.55, 0, 1) * dirt)
    h = smooth(top, 0.0, c.P[:, 1] + (fbm(c.P, 14) - 0.5) * 0.25)
    m = h * dust * (0.55 + 0.45 * smooth(0.3, 0.7, fbm(c.P, 40, off=3)))
    up = np.clip(c.N[:, 1], 0, 1) ** 2 * 0.22 * dust * smooth(0.35, 0.7, fbm(c.P, 25, off=9))
    c.col = mix(c.col, rgb(dust_col), np.clip(m + up, 0, 1))
    c.team *= 1 - np.clip(m + up, 0, 1) * 0.8
    c.rough = mix(c.rough, 0.95, np.clip(m + up, 0, 1))
    c.metal *= 1 - np.clip(m + up, 0, 1)
    return c


def painted(col, wear=0.6, team=0.0, steel="8b8780", rough=0.55, primer=None, dust=0.35, top=0.42, stripes=None, streaks=1.0):
    """Painted metal plate: chips to bare steel on the edges, scratches, streaks."""
    col, steel = rgb(col), rgb(steel)

    def f(c):
        P = c.P
        v = fbm(P, 9, 4)
        c.col = (col * (0.82 + 0.36 * v)[:, None]).astype(F)
        c.team = np.full(len(P), team, F)
        if stripes:
            stripes(c)
        streak = smooth(0.52, 0.8, fbm(P, 60, 3, s=(1, 0.08, 1))) * streaks
        c.col *= (1 - 0.22 * streak)[:, None]
        c.rough = rough + 0.2 * (v - 0.5) + 0.15 * streak
        n = fbm(P, 90, 3, off=5)
        chip = smooth(0.5, 0.62, c.edge * (0.55 + 0.9 * wear) * (0.45 + 0.9 * n))
        blot = smooth(0.79 - 0.1 * wear, 0.82 - 0.1 * wear, fbm(P, 34, 4, off=2)) * wear * 0.7
        scr = smooth(0.965, 0.99, ridge(P, 26, 1, s=(1, 0.25, 1), off=4)) * smooth(0.5, 0.6, fbm(P, 12, off=8)) * wear
        m = np.clip(chip + blot + scr, 0, 1)
        if primer is not None:     # a rim of undercoat round each chip
            pm = np.clip(smooth(0.42, 0.54, c.edge * (0.55 + 0.9 * wear) * (0.45 + 0.9 * n)) + smooth(0.755 - 0.1 * wear, 0.785 - 0.1 * wear, fbm(P, 34, 4, off=2)) * wear * 0.7, 0, 1)
            c.col = mix(c.col, rgb(primer), pm)
            c.team *= 1 - pm
        c.col = mix(c.col, steel * (0.7 + 0.5 * n)[:, None], m)
        c.team *= 1 - m
        c.metal = m * 0.85
        c.rough = mix(c.rough, 0.42, m)
        finish(c, dust, top=top)
    return f


def metal(col="4a4b4d", rough=0.42, edge="a7a39a", m=0.85, dust=0.3, heat=0.0):
    """Bare or blued metal, brighter where it rubs."""
    col, edge = rgb(col), rgb(edge)

    def f(c):
        n = fbm(c.P, 40, 4)
        c.col = (col * (0.75 + 0.5 * n)[:, None]).astype(F)
        w = smooth(0.35, 0.75, c.edge * (0.5 + n))
        c.col = mix(c.col, edge, w * 0.8)
        c.metal = np.full(len(c.P), m, F)
        c.rough = np.clip(rough + (n - 0.5) * 0.35 - w * 0.1, 0.15, 1).astype(F)
        if heat:
            c.col = mix(c.col, rgb("5b3320"), smooth(0.4, 0.7, fbm(c.P, 22, off=6)) * heat)
            c.rough = mix(c.rough, 0.85, smooth(0.4, 0.7, fbm(c.P, 22, off=6)) * heat)
        finish(c, dust)
    return f


def rubber(col="1d1e1f", rough=0.82, dust=0.6, top=0.42):
    col = rgb(col)

    def f(c):
        n = fbm(c.P, 50, 3)
        c.col = (col * (0.8 + 0.45 * n)[:, None]).astype(F)
        c.col = mix(c.col, col * 2.2 + F(0.03), c.edge * 0.45)
        c.rough = np.full(len(c.P), rough, F) + (n - 0.5) * 0.15
        finish(c, dust, top=top)
    return f


def leather(col="4a3524", rough=0.62, dust=0.6, top=0.42):
    col = rgb(col)

    def f(c):
        n = fbm(c.P, 30, 4)
        d1, d2, _ = cells(c.P, 260)
        c.col = (col * (0.7 + 0.6 * n)[:, None]).astype(F) * (0.86 + 0.14 * smooth(0.0, 0.25, d2 - d1))[:, None]
        c.col = mix(c.col, col * 1.9 + F(0.05), smooth(0.25, 0.8, c.edge * (0.4 + n)) * 0.7)
        c.rough = (rough + (n - 0.5) * 0.3).astype(F)
        finish(c, dust, top=top)
    return f


def cloth(col, team=0.0, var=0.3, rough=0.92, camo=None, dust=0.5, top=0.5, weave=900.0, fade="9a9484"):
    """Heavy woven cloth: sun-faded on the folds' ridges, dark in the creases."""
    col = rgb(col)

    def f(c):
        P = c.P
        n = fbm(P, 11, 4)
        c.col = np.tile(col, (len(P), 1)) * (1 - var / 2 + var * n)[:, None].astype(F)
        c.team = np.full(len(P), team, F)
        if camo:
            for h, off, lim in camo:
                k = smooth(lim, lim + 0.03, fbm(P, 10, 3, s=(1, 0.7, 1), off=off))
                c.col = mix(c.col, c.col * F(h) if not isinstance(h, str) else rgb(h), k)
        c.col *= (0.94 + 0.12 * noise(P, weave))[:, None]
        c.col = mix(c.col, c.col * 0.6 + rgb(fade) * 0.4, smooth(0.15, 0.8, c.edge * (0.5 + n)) * 0.55 * (1 - 0.6 * team))
        c.rough = np.full(len(P), rough, F)
        finish(c, dust, top=top)
    return f


def glowing(col, ch, amt=1.0, rough=0.25):
    """A light: channel 0 player colour, 1 Bloom teal, 2 lamp amber."""
    col = rgb(col)

    def f(c):
        c.col = np.tile(col, (len(c.P), 1)).astype(F)
        c.rough[:] = rough
        c.glow[:, ch] = amt * (0.55 + 0.45 * np.clip(c.ao * 1.2, 0, 1))
    return f


def bone(col="b9ab8a", dark="4a3d2c", dust=0.2):
    col, dark = rgb(col), rgb(dark)

    def f(c):
        n = fbm(c.P, 30, 4)
        g = ridge(c.P, 45, 3, s=(1, 0.2, 1))
        c.col = mix(col * (0.8 + 0.35 * n)[:, None], dark, np.clip(smooth(0.8, 0.98, g) * 0.6 + c.cavity * 0.6, 0, 1)).astype(F)
        c.rough = (0.55 + 0.25 * n).astype(F)
        finish(c, dust)
    return f


def growth(base="35524c", rim="7fd8c0", tip=0.55, glow=0.35):
    """Bloom tissue: wet, dark in the folds, its thin edges and pores lit from inside."""
    base, rim = rgb(base), rgb(rim)

    def f(c):
        n = fbm(c.P, 34, 4)
        d1, d2, idn = cells(c.P, 75)
        c.col = (base * (0.65 + 0.7 * n)[:, None]).astype(F)
        e = smooth(0.2, 0.9, c.edge * (0.6 + 0.8 * n))
        c.col = mix(c.col, rim, e * tip)
        pore = smooth(0.32, 0.12, d1) * smooth(0.45, 0.6, idn)
        c.glow[:, 1] = np.clip(e * glow * 0.8 + pore * glow, 0, 1)
        c.rough = np.clip(0.38 + 0.3 * n, 0, 1).astype(F)
        finish(c, 0.0, dirt=0.6)
    return f


def sac():
    """A thin-skinned bladder lit from inside, webbed with dark veins."""
    def f(c):
        n = ridge(c.P, 34, 2, off=8)
        web = smooth(0.86, 0.97, n)
        low = smooth(0.55, 0.95, c.ao)
        c.col = mix(rgb("1f6f60"), rgb("a8ffe9"), low * (1 - web))
        c.glow[:, 1] = np.clip((0.25 + 0.65 * low) * (1 - 0.75 * web), 0, 1)
        c.rough[:] = 0.2
    return f


def crystal(glow=0.8):
    def f(c):
        n = fbm(c.P, 60, 3)
        c.col = mix(rgb("0e5a50"), rgb("8ff5dc"), np.clip(c.edge * 1.2 + n * 0.3, 0, 1))
        c.glow[:, 1] = np.clip(glow * (0.35 + 0.65 * c.edge + 0.3 * (n - 0.5)), 0, 1)
        c.rough[:] = 0.15
    return f


def flesh(col="8f8d7a", dark="2a2624", bruise="5b4a55", limb=None, bloom=None, wet=0.0, dust=0.25):
    """Dead skin. `limb(P)` 0..1 is how far the rot has blackened it, `bloom(P)` 0..1 how close it
    is to a growth (skin goes teal-black there, with lit specks and threads)."""
    col, dark, bruise = rgb(col), rgb(dark), rgb(bruise)

    def f(c):
        P = c.P
        n = fbm(P, 9, 4)
        c.col = (col * (0.78 + 0.42 * n)[:, None]).astype(F)
        c.col = mix(c.col, bruise, smooth(0.5, 0.75, fbm(P, 7, 4, off=4)) * 0.6)
        c.col = mix(c.col, rgb("70332b"), smooth(0.58, 0.8, fbm(P, 16, 4, off=12)) * 0.45)
        vein = smooth(0.93, 0.985, ridge(P, 15, 2, off=2)) * smooth(0.4, 0.6, fbm(P, 6, off=20))
        c.col = mix(c.col, rgb("26403d"), vein * 0.75)
        c.col = mix(c.col, col * 1.25 + F(0.05), smooth(0.2, 0.8, c.edge) * 0.45)
        c.col = mix(c.col, dark, np.clip(c.cavity * 0.7, 0, 1))
        c.rough = (0.62 - 0.2 * wet + 0.25 * (n - 0.5)).astype(F)
        if limb is not None:
            k = np.clip(limb(P) + (fbm(P, 22, 4, off=7) - 0.5) * 0.7, 0, 1)
            c.col = mix(c.col, dark * (0.8 + 0.7 * n)[:, None], smooth(0.25, 0.75, k))
            c.rough = mix(c.rough, 0.42, smooth(0.3, 0.8, k))
        if bloom is not None:
            k = np.clip(bloom(P) + (fbm(P, 26, 4, off=17) - 0.5) * 0.5, 0, 1)
            c.col = mix(c.col, rgb("142b29"), smooth(0.3, 0.8, k) * 0.9)
            d1, d2, idn = cells(P, 60)
            spot = smooth(0.26, 0.12, d1) * smooth(0.55, 0.65, idn)
            thr = smooth(0.95, 0.99, ridge(P, 20, 2, off=31))
            c.glow[:, 1] = np.clip((spot * 0.7 + thr * 0.35) * smooth(0.5, 0.9, k), 0, 1)
            c.rough = mix(c.rough, 0.3, smooth(0.3, 0.8, k))
        finish(c, dust)
    return f
