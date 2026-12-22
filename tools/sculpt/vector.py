"""The Vector: half given over to the Source on purpose. A cowl and a torn coat, one arm let grow,
and a siphon on the back that keeps what it draws in three lit jars."""
import numpy as np

import paint as M
import soldier as S
import squad as Q
import trooper as T
from build import Part
from sdf import Ball, Box, Cone, F, Half, Plate, Ring, Rod, Union, curve, euler, fbm, mix, noise, norm, ridge, smooth, tube

skeleton = S.skeleton
HEAD, SHO, ELB, WRI, HIP, KNE, ANK, PACK = S.HEAD, S.SHO, S.ELB, S.WRI, S.HIP, S.KNE, S.ANK, S.PACK


def cowl():
    """Hood: drawn low over the mask, open in front, spread over the shoulders."""
    s = Union([Ball(HEAD + [0, 0.020, -0.018], (0.140, 0.156, 0.160)), (Ball(HEAD + [0, 0.080, -0.120], (0.070, 0.070, 0.085)), 0.07), (Cone(HEAD + [0, -0.10, -0.030], (0, 1.500, -0.040), 0.128, 0.190, (1.12, 0.84)), 0.05)], 0.05)
    s = s.disp(lambda P: S.drape(P, 9, (1, 0.45, 1), 0.012, 7) + S.creases(P, (0, 1.57, 0), 0.08, 1.7, 0.008, off=4), 0.02)
    sh = s.shell(-0.010, 0.0)
    face = Union([Ball(HEAD + [0, -0.022, 0.120], (0.094, 0.110, 0.110)), (Cone(HEAD + [0, -0.06, 0.12], HEAD + [0, -0.17, 0.16], 0.080, 0.050), 0.03)], 0.02)
    sh = sh.cut(face, 0.006)
    return sh.cut(Half((0, 1.462, 0), (0, 1, 0)).disp(lambda P: (fbm(P, 16, 3) - 0.5) * 0.06, 0.04), 0.004)


def coat():
    """The skirts of the coat: hung from the belt, open in front, torn along the hem."""
    k = [Cone((0, 1.02, -0.020), (0, 0.50, -0.055), 0.178, 0.262, (1.06, 0.92))]
    s = Union(k).disp(lambda P: (np.sin(np.arctan2(P[:, 0], P[:, 2] + 0.03) * 11 + noise(P, 4) * 3) * 0.012 * smooth(1.0, 0.6, P[:, 1])).astype(F) + S.drape(P, 8, (1, 0.35, 1), 0.010, 3), 0.026)
    sh = s.shell(-0.009, 0.0)
    sh = sh.cut(Half((0, 1.045, 0), (0, -1, 0)))
    sh = sh.cut(Union([Plate([(0.0, -0.40), (0.135, -0.40), (0.030, 0.30), (0.0, 0.30)], 0.5, (0, 0.72, 0.26), sym=True)]), 0.004)
    hem = Half((0, 0.545, 0), (0, 1, 0)).disp(lambda P: ((fbm(P, 12, 3, s=(1, 0.15, 1)) - 0.45) * 0.34 + smooth(0.86, 0.97, ridge(P, 5, 1, s=(1, 0.05, 1), off=5)) * 0.12).astype(F), 0.2)
    return sh.cut(hem)


def coat_weights():
    return ["pelvis", "thigh_l", "thigh_r"]


def mask():
    """A tight, bird-like respirator: one great lens, a cluster of three."""
    k = [Ball(HEAD + [0, -0.030, 0.026], (0.086, 0.104, 0.100)), (Cone(HEAD + [0, -0.055, 0.080], HEAD + [0, -0.090, 0.160], 0.046, 0.024, (1.0, 1.1)), 0.025)]
    m = Union(k, 0.02)
    k = [m]
    a, d = HEAD + [0.038, 0.004, 0.100], norm((0.32, 0.05, 1))
    k += [Rod(a - d * 0.02, a + d * 0.016, 0.036, 0.004), Ring(a + d * 0.017, d, 0.032, 0.0045)]
    for x, y, r in ((-0.030, 0.022, 0.0155), (-0.058, 0.008, 0.013), (-0.036, -0.014, 0.013)):
        a, d = HEAD + [x, y, 0.108], norm((x * 8, 0.05, 1))
        k += [Rod(a - d * 0.03, a + d * 0.010, r + 0.004, 0.002)]
    for i in range(3):
        k += [Ring(HEAD + [0, -0.066 - i * 0.0085, 0.104 + i * 0.019], norm((0, -0.42, 1)), 0.041 - i * 0.006, 0.003)]
    return Union(k)


def lenses():
    a, d = HEAD + [0.038, 0.004, 0.100], norm((0.32, 0.05, 1))
    k = [Rod(a + d * 0.008, a + d * 0.020, 0.030, 0.003)]
    for x, y, r in ((-0.030, 0.022, 0.0155), (-0.058, 0.008, 0.013), (-0.036, -0.014, 0.013)):
        a, d = HEAD + [x, y, 0.108], norm((x * 8, 0.05, 1))
        k += [Rod(a, a + d * 0.0125, r, 0.002)]
    return Union(k)


def grown_arm():
    """The left arm: bare, corded, blackening towards the hand."""
    k = [Cone(SHO + [-0.03, 0, 0], ELB, 0.060, 0.046), (Ball(SHO + [0.05, 0.008, 0.012], (0.075, 0.050, 0.052)), 0.03), (Ball(ELB, 0.046), 0.02), (Cone(ELB + [0.03, 0.004, 0], WRI, 0.053, 0.034), 0.03), (Ball(ELB + [0.075, 0.010, 0.010], (0.070, 0.044, 0.044)), 0.02)]
    return Union(k, 0.02).disp(lambda P: (ridge(P, 26, 2, s=(0.25, 1, 1), off=3) ** 3 * 0.007 + (fbm(P, 40, 3) - 0.5) * 0.006).astype(F), 0.010)


def arm_growth():
    p = [SHO + [-0.02, 0.060, 0.010], SHO + [0.06, 0.062, -0.012], SHO + [0.15, 0.052, 0.018], ELB + [-0.02, 0.050, 0.006], ELB + [0.08, 0.046, -0.014], ELB + [0.16, 0.036, 0.006]]
    return S.tumour(p, [0.034, 0.036, 0.024, 0.026, 0.022, 0.014], 11)


def arm_spines():
    k = []
    for i, (a, L) in enumerate(((SHO + [0.00, 0.085, 0.0], 0.13), (SHO + [0.055, 0.088, -0.02], 0.17), (SHO + [0.12, 0.070, 0.01], 0.10), (ELB + [0.00, 0.062, 0.0], 0.11), (ELB + [0.07, 0.056, -0.01], 0.13), (ELB + [0.13, 0.045, 0.0], 0.08))):
        d = norm((-0.55 + 0.1 * (i % 2), 1, -0.25 + 0.25 * (i % 3)))
        k += [Rod(a, a + d * L * 0.6, 0.011, 0.0006, 0.0085, sides=5) | Rod(a + d * L * 0.58, a + d * L, 0.0088, 0.0004, 0.0008, sides=5)]
    return Union(k)


JAR = [PACK + [x, 0.045 + (0.03 if x == 0 else 0), -0.050] for x in (-0.082, 0.0, 0.082)]


def siphon():
    """The frame, its pump and the caps of the jars."""
    k = [Box(PACK + [0, 0.0, 0.020], (0.230, 0.300, 0.050), 0.008, ch=0.012), Box(PACK + [0, -0.125, -0.030], (0.255, 0.066, 0.095), 0.008, ch=0.012)]
    for j in JAR:
        k += [Rod(j + [0, 0.112, 0], j + [0, 0.140, 0], 0.036, 0.004), Rod(j + [0, 0.140, 0], j + [0, 0.160, 0], 0.014, 0.003), Rod(j + [0, -0.128, 0], j + [0, -0.108, 0], 0.036, 0.004)]
        for i in range(4):
            a = i * np.pi / 2 + np.pi / 4
            o = np.array([np.cos(a), 0, np.sin(a)]) * 0.034
            k += [Rod(j + o + [0, -0.11, 0], j + o + [0, 0.115, 0], 0.0036, 0.001)]
    k += [Rod(PACK + [-0.06, -0.130, -0.078], PACK + [0.06, -0.130, -0.078], 0.024, 0.004)]
    return Union(k)


def jars():
    return Union([Rod(j + [0, -0.110, 0], j + [0, 0.114, 0], 0.030, 0.004) for j in JAR])


def jar_paint(c):
    """Bloom matter hanging in lit fluid."""
    P = c.P
    n = fbm(P, 42, 4)
    y = P[:, 1] - PACK[1] - 0.045
    cloud = smooth(0.45, 0.70, n)
    c.col = mix(M.rgb("123b36"), M.rgb("7fe8d0"), cloud * 0.7).astype(F)
    c.glow[:, 1] = np.clip(0.30 + 0.60 * cloud + 0.15 * smooth(0.10, -0.10, y), 0, 1)
    c.rough[:] = 0.08


def lines():
    """Siphon lines: jars to the grown arm and into the neck."""
    k = [tube([JAR[2] + [0, 0.155, 0], (0.180, 1.62, -0.24), (0.235, 1.56, -0.13), SHO + [0.05, 0.05, -0.05]], 0.0095, n=14)]
    k += [tube([JAR[1] + [0, 0.155, 0], (0.05, 1.66, -0.26), (0.10, 1.62, -0.16), (0.075, 1.56, -0.08)], 0.0085, n=12)]
    k += [tube([JAR[0] + [0, 0.155, 0], (-0.14, 1.62, -0.26), (-0.20, 1.50, -0.20), (-0.165, 1.33, -0.10), (-0.10, 1.25, 0.115)], 0.0085, n=16)]
    k += [tube([SHO + [0.06, 0.045, -0.055], ELB + [-0.06, 0.02, -0.070], ELB + [0.05, 0.015, -0.062], ELB + [0.13, 0.03, -0.035]], 0.008, n=12)]
    return Union(k)



def sash():
    k = [Ring((0, 1.045, -0.018), (0, 1, 0), 0.158, 0.014, 2.6, (1.10, 0.86))]
    return Union(k).disp(lambda P: S.creases(P, (0, 1.045, 0), 0.06, 2.6, 0.004, off=2), 0.006)


def coat_paint():
    base = S.uniform("6a6a6a", camo=False)

    def f(c):
        base(c)
        t = smooth(0.78, 0.55, c.P[:, 1])       # mud and Bloom soak up from the hem
        c.col *= (1 - 0.45 * t)[:, None]
        c.team *= 1 - 0.35 * t
        c.glow[:, 1] = smooth(0.955, 0.99, ridge(c.P, 16, 2, off=9)) * t * 0.30
    return f


def parts():
    k = T.kit()
    Q.split(k, "sleeve")
    Q.split(k, "pauldron")
    Q.split(k, "pauldron_low")
    Q.split(k, "bracer")
    Q.split(k, "elbowpad")
    Q.drop(k, "sleeve_l", "pauldron_l", "pauldron_low_l", "bracer_l", "elbowpad_l", "helmet", "helmet_fit", "mask", "visor", "filters", "regulator", "core", "hoses", "antenna", "radio", "gorget", "greave", "holster")
    arm = Q.ARMB
    k["plate_front"].mat = M.painted("3e4245", 0.7, primer="33302e", dust=0.25)
    Q.put(k,
          Part("cowl", cowl(), coat_paint(), ["spine_03", "neck_01", "Head"], 0.0042, 3000, detail=S.weave, soft=0.04, uv=1.2),
          Part("coat", coat(), coat_paint(), coat_weights(), 0.0055, 3600, detail=S.weave, soft=0.09),
          Part("sash", sash(), M.cloth("3a332c", var=0.35), ["pelvis", "spine_01"], 0.004, 800, detail=S.weave),
          Part("mask", mask(), M.leather("3b342c", rough=0.5, dust=0.15, top=0), "Head", 0.0028, 2600, uv=1.5),
          Part("lenses", lenses(), M.glowing("2a2a2a", 0, 1.0), "Head", 0.0024, 420, uv=1.3),
          Part("arm", grown_arm(), M.flesh("8a8a7a", limb=lambda P: smooth(ELB[0] - 0.06, WRI[0], P[:, 0]), bloom=lambda P: smooth(0.050, 0.080, P[:, 1] - SHO[1] + 0.02) * 0.8, wet=0.4), arm, 0.0045, 2200, soft=0.028),
          Part("arm_growth", arm_growth(), M.growth(glow=0.5), arm, 0.004, 1800, soft=0.02),
          Part("arm_spines", arm_spines(), M.crystal(0.8), ["upperarm_l", "lowerarm_l"], 0.003, 420, soft=0.004),
          Part("siphon", siphon(), M.painted("50565c", 0.7, primer="33302e", dust=0.2), "spine_03", 0.0032, 3000, uv=1.1),
          Part("jars", jars(), jar_paint, "spine_03", 0.004, 500, uv=1.2),
          Part("lines", lines(), M.rubber("2a2e2e", dust=0.15, top=0), arm + ["neck_01"], 0.0032, 1700, soft=0.03, hide=False))
    return list(k.values()) + S.infection_parts()
