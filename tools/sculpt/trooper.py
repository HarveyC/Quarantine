"""The Trooper: the line soldier. Plates over olive drab, a sealed mask behind a lit visor."""
import numpy as np

import paint as M
import soldier as S
from build import Part
from sdf import F, fbm, mix, smooth

skeleton = S.skeleton
ARM = "454a50"       # armour paint
WEB = "35373a"       # webbing


def crest_stripe(c):
    """Helmet and pauldron markings in the player's colour."""
    P = c.P
    on = smooth(0.030, 0.027, np.abs(P[:, 0])) * smooth(S.HEAD[1] + 0.05, S.HEAD[1] + 0.054, P[:, 1])
    c.col = mix(c.col, F([0.60, 0.60, 0.60]), on)
    c.team = np.maximum(c.team, on)


def shoulder_mark(c):
    P = c.P
    q = P[:, 0] - S.SHO[0]
    bar = smooth(0.0085, 0.0075, np.abs(q - 0.050)) + smooth(0.0035, 0.0028, np.abs(q - 0.066))
    c.col = mix(c.col, M.rgb("a8a294"), np.clip(bar, 0, 1) * 0.9)
    c.team *= 1 - np.clip(bar, 0, 1)


def kit():
    """The Trooper's parts by name; the other classes swap theirs in."""
    sk = skeleton()
    arm = ["spine_03", "clavicle_l", "upperarm_l", "lowerarm_l", "hand_l"]
    hand = ["lowerarm_l", "hand_l"] + ["%s_0%d_l" % (f, i) for f in ("index", "middle", "ring", "pinky", "thumb") for i in (1, 2, 3)]
    plate, web, dark = M.painted(ARM, 0.6, primer="33302e", dust=0.22), M.cloth(WEB, var=0.3, fade="6f7274"), M.metal("37393b")
    team = M.painted("666666", 0.6, team=1.0, stripes=shoulder_mark)
    # weights along the arms and legs come from bone distance; the vest rides the upper spine
    out = [
        Part("trousers", S.trousers(), S.uniform(), S.LEG, 0.006, 5200, detail=S.weave, soft=0.035),
        Part("jacket", S.jacket(), S.uniform(), S.SPINE + ["clavicle_l", "clavicle_r"], 0.006, 2600, detail=S.weave, soft=0.045),
        Part("sleeve", S.sleeve(), S.uniform(), arm, 0.005, 2200, mirror=True, detail=S.weave, soft=0.028),
        Part("glove", S.glove(sk), M.leather("33302b", dust=0.2, top=0), hand, 0.0032, 2600, mirror=True, soft=0.006, uv=1.1),
        Part("glove_plates", S.glove_armour(sk), plate, ["hand_l", "index_01_l", "middle_01_l", "ring_01_l", "pinky_01_l"], 0.0025, 500, mirror=True, soft=0.004),
        Part("boot", S.boot(), M.leather("262423", dust=0.22), ["calf_l", "foot_l", "ball_l"], 0.0045, 1300, mirror=True, soft=0.02),
        Part("boot_hard", S.boot_hard(), M.rubber("1c1c1c", dust=0.22), ["calf_l", "foot_l", "ball_l"], 0.0035, 1500, mirror=True, soft=0.012, hide=False),
        Part("kneepad", S.kneepad(), plate, ["thigh_l", "calf_l"], 0.0035, 700, mirror=True, soft=0.05),
        Part("knee_straps", S.knee_straps(), web, ["thigh_l", "calf_l"], 0.003, 480, mirror=True, soft=0.02),
        Part("greave", S.greave(), plate, "calf_l", 0.0035, 420, mirror=True),
        Part("pauldron", S.pauldron(), team, "upperarm_l", 0.0035, 700, mirror=True, uv=1.2),
        Part("pauldron_low", S.pauldron_low(), plate, "upperarm_l", 0.0035, 520, mirror=True),
        Part("bracer", S.bracer(), plate, "lowerarm_l", 0.0035, 800, mirror=True),
        Part("elbowpad", S.elbowpad(), plate, "lowerarm_l", 0.0035, 360, mirror=True),
        Part("vest", S.carrier_soft(), web, ["spine_02", "spine_03"], 0.005, 2400, detail=S.weave, soft=0.04),
        Part("webbing", S.straps(), M.cloth("4d5050", var=0.25, fade="85888a"), ["spine_02", "spine_03"], 0.0028, 2000, soft=0.04, hide=False),
        Part("plate_front", S.plate_front(), plate, "spine_03", 0.004, 900, uv=1.25),
        Part("plate_back", S.plate_back(), plate, "spine_03", 0.0045, 420),
        Part("gorget", S.gorget(), plate, "spine_03", 0.004, 800),
        Part("pouches", S.pouches(), M.cloth("45474a", var=0.3, fade="8a8c8c"), ["spine_02", "spine_03"], 0.0035, 2000, detail=S.weave, soft=0.04, uv=1.1),
        Part("radio", S.radio(), dark, "spine_03", 0.0025, 420),
        Part("belt", S.belt(), web, "pelvis", 0.0035, 1700, detail=S.weave),
        Part("holster", S.holster(), M.leather("2f2b25"), "thigh_r", 0.0035, 1100),
        Part("regulator", S.regulator(), M.painted("50565c", 0.6, primer="33302e", dust=0.2), "spine_03", 0.0035, 3000, uv=1.1),
        Part("core", S.core(), M.glowing("8a8a86", 0, 1.0), "spine_03", 0.003, 260, uv=0.6),
        Part("hoses", S.hoses(), M.rubber("26272a", dust=0.2, top=0), ["spine_03", "neck_01", "Head"], 0.003, 1500, soft=0.03),
        Part("antenna", S.antenna(), dark, "spine_03", 0.002, 260),
        Part("neck", S.neck(), M.cloth("2b2c2a", var=0.2), ["spine_03", "neck_01", "Head"], 0.005, 500, soft=0.03),
        Part("helmet", S.helmet(), M.painted("6f6f6f", 0.55, team=1.0, primer="33302e", dust=0.2), "Head", 0.0035, 2200, uv=1.4),
        Part("helmet_fit", S.helmet_fittings(), dark, "Head", 0.0025, 1700, uv=1.1),
        Part("mask", S.mask(), M.painted("3c4044", 0.45, primer=None), "Head", 0.003, 1900, uv=1.6),
        Part("visor", S.visor(), M.glowing("2a2a2a", 0, 0.8), "Head", 0.0025, 420, uv=1.2),
        Part("filters", S.filters(), M.metal("505458", rough=0.5), "Head", 0.0022, 1500, uv=1.3),
    ]
    return {p.name: p for p in out}


def parts():
    return list(kit().values()) + S.infection_parts()
