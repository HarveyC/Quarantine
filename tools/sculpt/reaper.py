"""The Reaper: stripped down to run. A blank skull of a helm with two lit cuts for eyes, a torn
mantle, a machine arm the Bloom has got into, and the long cleaver it carries."""
import numpy as np

import paint as M
import soldier as S
import squad as Q
import trooper as T
from build import Part
from sdf import Ball, Box, Cone, F, Flip, Half, Plate, Ring, Rod, Union, euler, fbm, mix, noise, norm, ridge, smooth, tube

skeleton = S.skeleton
HEAD, SHO, ELB, WRI, HIP, KNE, ANK, PACK = S.HEAD, S.SHO, S.ELB, S.WRI, S.HIP, S.KNE, S.ANK, S.PACK
DARK = "303335"


def skull():
    """Smooth, long at the back, pinched at the cheeks, with a hard ridge down the middle."""
    k = [Ball(HEAD + [0, 0.026, -0.022], (0.104, 0.118, 0.142)), (Ball(HEAD + [0, 0.030, -0.100], (0.074, 0.076, 0.092)), 0.05)]
    k += [(Cone(HEAD + [0, -0.010, 0.030], HEAD + [0, -0.106, 0.066], 0.090, 0.040, (0.92, 1.0)), 0.03)]
    k += [(Cone(HEAD + [0, 0.10, 0.075], HEAD + [0, -0.11, 0.098], 0.020, 0.014, (0.7, 1.0)), 0.020)]
    m = Union(k, 0.03)
    for s in (1, -1):
        m = m.cut(Ball(HEAD + [s * 0.094, -0.082, 0.070], (0.036, 0.050, 0.060)), 0.018)       # hollow cheeks
        m = m.cut(eye(s, 1.25, 0.05), 0.003)
        for i in range(3):
            m = m.cut(Box(HEAD + [s * (0.014 + 0.011 * i), -0.086 + 0.004 * i, 0.100], (0.0042, 0.034, 0.05), 0.001, euler(0, 0, -s * 12)))
    return m


def eye(s, g=1.0, t=0.012):
    """A tall slanted cut."""
    p = [(-0.0085, -0.034), (0.0035, -0.040), (0.0105, 0.010), (0.0045, 0.036), (-0.0075, 0.020)]
    return Plate([(x * g, y * g) for x, y in (p if s > 0 else [(-a, b) for a, b in p][::-1])], t, HEAD + [s * 0.041, 0.004, 0.098], euler(-6, s * 24, -s * 16), e=0.002)


def eyes():
    return Union([eye(1, 1.0, 0.034), eye(-1, 1.0, 0.034)])


def skull_fit():
    k = []
    for s in (1, -1):
        c = HEAD + [s * 0.100, -0.010, -0.020]
        k += [Rod(c - [s * 0.014, 0, 0], c + [s * 0.010, 0, 0], 0.030, 0.005), Box(c + [s * 0.008, 0.052, -0.050], (0.007, 0.105, 0.024), 0.002, euler(-38, 0, 0))]
    k += [Box(HEAD + [0, -0.052, -0.110], (0.050, 0.070, 0.040), 0.006, euler(18))]
    return Union(k)


def stripe(c):
    P = c.P
    on = smooth(0.020, 0.017, np.abs(P[:, 0] - 0.036)) * smooth(HEAD[1] + 0.046, HEAD[1] + 0.050, P[:, 1])
    c.col = mix(c.col, F([0.6, 0.6, 0.6]), on)
    c.team = np.maximum(c.team, on)


def mantle():
    """A torn cloth over the shoulders, long down the back."""
    s = Union([Cone((0, 1.555, -0.040), (0, 1.36, -0.070), 0.110, 0.225, (1.22, 0.86)), (Cone((0, 1.42, -0.090), (0, 0.60, -0.250), 0.215, 0.215, (1.0, 0.62)), 0.06), (Box(PACK + [0, 0.0, -0.012], (0.300, 0.330, 0.130), 0.05), 0.05), (Ball((0, 1.42, 0.045), (0.150, 0.110, 0.125)), 0.05)], 0.05)
    s = s.disp(lambda P: (np.sin(np.arctan2(P[:, 0], P[:, 2] + 0.10) * 13 + noise(P, 4) * 3) * 0.013 * smooth(1.45, 1.15, P[:, 1])).astype(F) + S.drape(P, 9, (1, 0.4, 1), 0.012, 3), 0.028)
    sh = s.shell(-0.009, 0.0).cut(Rod((0, 1.45, -0.03), (0, 1.75, -0.02), 0.092, 0.01), 0.008)
    sh = sh.cut(Box((0, 0.70, 0.22), (1.0, 1.26, 0.58), 0.02), 0.01)      # in front only a short yoke
    hem = Half((0, 0.70, 0), (0, 1, 0)).disp(lambda P: ((fbm(P, 11, 3, s=(1, 0.12, 1)) - 0.45) * 0.42 + smooth(0.84, 0.97, ridge(P, 5, 1, s=(1, 0.05, 1), off=5)) * 0.22).astype(F), 0.3)
    return sh.cut(hem)


def clasp():
    k = [Ring((0, 1.545, -0.024), norm((0, 1, 0.22)), 0.106, 0.012, 1.8, (1.05, 0.98))]
    k += [Rod((0.086, 1.492, 0.080), (0.092, 1.494, 0.102), 0.022, 0.003)]
    return Union(k)


def frame_arm():
    """The machine arm (modelled left, worn right): a bone of steel, twin rams, a ball elbow."""
    k = [Ball(SHO + [0.005, 0, 0], 0.062), Cone(SHO + [0.03, 0, 0], ELB + [-0.03, 0, 0], 0.030, 0.026), Rod(ELB + [0, 0, -0.045], ELB + [0, 0, 0.045], 0.038, 0.005), Cone(ELB + [0.02, 0, 0], WRI + [-0.02, 0, 0], 0.030, 0.024), Rod(WRI + [-0.045, 0, 0], WRI + [-0.005, 0, 0], 0.035, 0.004)]
    for z in (0.034, -0.034):
        k += [Rod(SHO + [0.055, -0.012, z], SHO + [0.150, -0.020, z], 0.0165, 0.003), Rod(SHO + [0.14, -0.019, z], ELB + [-0.010, -0.018, z], 0.0085, 0.001)]
        k += [Rod(ELB + [0.040, 0.012, z * 0.95], ELB + [0.130, 0.010, z * 0.9], 0.0145, 0.003), Rod(ELB + [0.12, 0.010, z * 0.9], WRI + [-0.030, 0.006, z * 0.75], 0.0075, 0.001)]
    return Union(k)


def arm_shells():
    top = euler(-90)
    a = SHO + (ELB - SHO) * 0.50 + [0, 0.044, 0]
    b = ELB + (WRI - ELB) * 0.52 + [0, 0.043, 0]
    k = [Plate([(-0.070, -0.034), (0.060, -0.030), (0.076, 0.0), (0.060, 0.030), (-0.070, 0.034)], 0.012, a, top, e=0.003, bend_y=0.050, ch=0.005)]
    k += [Plate([(-0.082, -0.034), (0.070, -0.026), (0.086, 0.0), (0.070, 0.026), (-0.082, 0.034), (-0.068, 0.0)], 0.012, b, top, e=0.003, bend_y=0.046, ch=0.005)]
    k += [Plate([(-0.056, 0.0), (-0.02, -0.018), (0.040, -0.012), (0.104, 0.0), (0.040, 0.012), (-0.02, 0.018)], 0.010, ELB + [0.0, 0.052, 0.0], euler(0, 0, 14) @ top, e=0.002, ch=0.004)]     # elbow spur
    return Union(k)


def arm_bloom():
    """Hugs the steel, so no bead of it hangs free when the elbow bends."""
    a = [SHO + [0.03, 0.034, 0.014], SHO + [0.09, 0.022, 0.020], SHO + [0.16, 0.006, 0.016]]
    b = [ELB + [0.05, 0.010, 0.014], ELB + [0.10, 0.008, 0.016], ELB + [0.16, 0.006, 0.010]]
    return Union([S.tumour(a, [0.034, 0.028, 0.020], 22), S.tumour(b, [0.022, 0.024, 0.015], 23)])


def leg_blades():
    """Sprung steel behind each calf."""
    c = KNE + [0, -0.20, -0.108]
    k = [Plate([(-0.055, 0.150), (-0.020, 0.170), (0.020, 0.02), (0.012, -0.150), (-0.004, -0.205), (-0.012, -0.10), (-0.030, 0.02)], 0.010, c, euler(0, 90), e=0.002, ch=0.003)]
    k += [Box(KNE + [0, -0.085, -0.082], (0.044, 0.030, 0.050), 0.004), Box(KNE + [0, -0.275, -0.080], (0.040, 0.026, 0.050), 0.004)]
    return Union(k)


def light_chest():
    """A narrow harness plate, cut short of the ribs."""
    k = [Plate([(0.0, -0.085), (0.046, -0.080), (0.092, -0.010), (0.080, 0.090), (0.0, 0.082)], 0.017, (0, 1.375, 0.122), euler(-9), e=0.003, bend_x=0.19, ch=0.007, sym=True)]
    for i in range(3):
        k += [Plate([(0.012, -0.011), (0.080 - i * 0.008, -0.004), (0.086 - i * 0.008, 0.012), (0.012, 0.011)], 0.012, (0, 1.262 - i * 0.034, 0.118 - i * 0.002), euler(-3), e=0.002, bend_x=0.17, ch=0.004, sym=True)]
    return Union(k)


# The cleaver, in the right fist: along +Z in the rest pose.
FIST = WRI * [-1, 1, 1] + [-0.085, -0.035, 0.0]


def blade():
    """Forward-heavy, single edge down (towards the knuckles), saw teeth along the spine."""
    p = [(0.075, -0.022), (0.30, -0.030), (0.52, -0.052), (0.640, -0.070), (0.700, -0.028), (0.655, 0.040), (0.45, 0.034), (0.075, 0.026)]
    R = np.stack([(0, 0, 1.0), (-1.0, 0, 0), (0, -1.0, 0)], 1)        # x along the blade, y away from the fingers
    s = Plate([(x, -y) for x, y in p][::-1], 0.0125, FIST, R, e=0.001, ch=0.0045)
    for i in range(9):
        s = s.cut(Rod(FIST + [0.044, -0.05, 0.150 + i * 0.043], FIST + [0.044, 0.05, 0.150 + i * 0.043], 0.0145, 0.001, sides=4))
    return s.cut(Box(FIST + [0.006, 0, 0.32], (0.0075, 0.05, 0.30), 0.002))


def hilt():
    k = [Rod(FIST + [0, 0, -0.080], FIST + [0, 0, 0.062], 0.0165, 0.004), Box(FIST + [0, 0, 0.066], (0.080, 0.030, 0.018), 0.004), Rod(FIST + [0, 0, -0.098], FIST + [0, 0, -0.076], 0.021, 0.004)]
    k += [Ring(FIST + [0, 0, z], (0, 0, 1), 0.0168, 0.0022) for z in np.arange(-0.066, 0.055, 0.012)]
    return Union(k)


def blade_bloom():
    p = [FIST + [0.0, 0.0, 0.060], FIST + [0.012, 0.004, 0.110], FIST + [0.006, 0.0, 0.180], FIST + [0.010, 0.0, 0.260]]
    return S.tumour(p, [0.022, 0.018, 0.010, 0.005], 31)


def edge_steel():
    base = M.metal("3e4143", rough=0.38, edge="c9c5bb", dust=0.05)

    def f(c):
        base(c)
        q = -(c.P[:, 0] - FIST[0])       # towards the cutting edge
        z = c.P[:, 2] - FIST[2]
        lim = 0.012 + 0.075 * np.clip((z - 0.25) / 0.45, 0, 1)
        k = smooth(lim - 0.004, lim + 0.004, q)
        c.col = mix(c.col, M.rgb("b9b6ad"), k * 0.85)
        c.rough = mix(c.rough, 0.22, k)
        t = smooth(0.945, 0.985, ridge(c.P, 24, 2, off=3)) * smooth(0.50, 0.16, z)
        c.glow[:, 1] = t * 0.7
    return f


def parts():
    k = T.kit()
    for n in ("sleeve", "bracer", "elbowpad"):
        Q.split(k, n)
        k.pop(n + "_r")
    Q.drop(k, "pauldron", "pauldron_low", "plate_front", "plate_back", "gorget", "pouches", "radio", "antenna", "helmet", "helmet_fit", "mask", "visor", "filters", "vest", "webbing", "greave", "hoses")
    dark = M.painted(DARK, 0.55, primer="5a5550", dust=0.12)
    uni = S.uniform("5c5c5c", camo=False)
    for n in ("trousers", "jacket", "sleeve_l"):
        k[n].mat = uni
    armr = ["upperarm_r", "lowerarm_r"]
    blade_kw = dict(mesh="melee_weapon", ao=False, hide=False)
    k["regulator"].node = k["regulator"].node.at(PACK * 0.12, None, 0.88)
    k["core"].node = k["core"].node.at(PACK * 0.12, None, 0.88)
    Q.put(k,
          Part("skull", skull(), M.painted("a9a699", 0.6, primer="4a4844", dust=0.1, stripes=stripe), "Head", 0.003, 2600, uv=1.6),
          Part("eyes", eyes(), M.glowing("2a2a2a", 0, 1.0), "Head", 0.0022, 240, uv=1.2),
          Part("skull_fit", skull_fit(), M.metal(DARK), "Head", 0.0028, 700, uv=1.1),
          Part("mantle", mantle(), S.uniform("7a7a7a", camo=False), ["spine_01", "spine_02", "spine_03", "pelvis", "thigh_l", "thigh_r"], 0.0055, 4200, detail=S.weave, soft=0.10),
          Part("clasp", clasp(), M.leather("2e2925", dust=0.15), "spine_03", 0.0035, 700),
          Part("chest", light_chest(), dark, ["spine_02", "spine_03"], 0.0035, 1000, soft=0.03, uv=1.2),
          Part("frame_arm", Flip(frame_arm()), M.metal("4b4e50", rough=0.35, dust=0.1), armr, 0.003, 2600, soft=0.004),
          Part("arm_shells", Flip(arm_shells()), dark, armr, 0.003, 900, soft=0.004),
          Part("arm_bloom", Flip(arm_bloom()), M.growth(glow=0.5), armr, 0.0038, 1300, soft=0.02),
          Part("leg_blades", leg_blades(), M.metal("55585a", rough=0.35, dust=0.15), "calf_l", 0.003, 500, mirror=True),
          Part("blade", blade(), edge_steel(), "hand_r", 0.0028, 1100, uv=1.6, **blade_kw),
          Part("hilt", hilt(), M.leather("2a2420", dust=0.1), "hand_r", 0.0025, 700, **blade_kw),
          Part("blade_bloom", blade_bloom(), M.growth(glow=0.6), "hand_r", 0.003, 500, **blade_kw))
    return list(k.values()) + S.infection_parts()
