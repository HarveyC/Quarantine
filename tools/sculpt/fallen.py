"""The Fallen: a cordon soldier who kept his rifle and lost the rest. The uniform of Colony Security with
the left shoulder burst open, half a helmet, and the Bloom looking out of it."""
import numpy as np

import infected as I
import paint as M
import people as H
import security as K
import soldier as S
import squad as Q
from build import Part
from people import ELB, HEAD, HIP, KNE, SHO, WRI
from sdf import Ball, Box, Cone, F, Half, Plate, Ring, Rod, Union, euler, fbm, mix, noise, norm, ridge, smooth, tube

skeleton = S.skeleton
WOUND = np.array([0.125, 1.440, 0.055])


def rough(node, a=0.045, f=20):
    return node.disp(lambda P: (fbm(P, f, 3, off=6) - 0.5) * a, a * 0.5)


def crack(P):
    """The shell has gone round the left shoulder, in shards; two rounds went through the rest."""
    q = P - F(WOUND)
    a = np.arctan2(q[:, 1], q[:, 0])
    r = 0.082 + 0.030 * np.abs(((a * 1.9 + noise(P, 4) * 0.8) % 1.0) - 0.5) * 2 + (fbm(P, 30, 2) - 0.5) * 0.02
    big = r - np.linalg.norm(q * F([1, 1, 0.62]), axis=1)
    holes = [0.0068 - np.hypot(P[:, 0] - x, P[:, 1] - y) - np.where(P[:, 2] > 0, 0, 1) for x, y in ((-0.062, 1.335), (-0.035, 1.285), (0.010, 1.395))]
    return np.maximum.reduce([big] + holes)


BROKE = rough(Union([Ball(HEAD + [0.120, 0.075, 0.075], (0.105, 0.120, 0.120)), Ball(HEAD + [0.075, -0.05, 0.150], (0.080, 0.12, 0.080))]), 0.05, 26)


def parts():
    k = K.kit(0.62)
    Q.split(k, "cap")
    Q.split(k, "forearm")
    Q.split(k, "shin")
    Q.drop(k, "cap_l", "forearm_l", "shin_r", "respirator", "head")
    cu, cu_in = K.cuirass(crack)
    k["cuirass"].node, k["cuirass"].drop = cu, cu_in
    wr = [("cuirass", lambda P: K.band(0.065, 0.0135)(P) + K.band(0.037, 0.004)(P)), ("cap_r", lambda P: smooth(0.012, 0.010, np.abs(np.abs(P[:, 0]) - SHO[0] - 0.088))), ("helmet", lambda P: K.band(0, 0.017)(P) * smooth(HEAD[1] + 0.04, HEAD[1] + 0.05, P[:, 1])), ("thigh", None), ("shin_l", None), ("forearm_r", None)]
    for n, st in wr:
        k[n].mat = K.armour(st, wear=1.1, col="8f8b7e", dust=0.55, blood=0.6)
    for n in ("helmet", "shield", "shield_rim"):
        k[n].node = k[n].node.cut(BROKE)
        k[n].hide = False
    k["shield"].mat = K.glass(1.0)
    k["sleeve"].mat = k["jacket"].mat = k["trousers"].mat = M.cloth("222836", var=0.6, fade="5a6068", dust=0.9, top=0.8)
    near = lambda P: smooth(0.12, 0.02, np.linalg.norm(P - F(HEAD + [0.060, 0.060, 0.02]), axis=1)) + smooth(0.10, 0.03, P[:, 1] - 1.50)
    skin = M.flesh("8c8a7a", bloom=near, wet=0.3)
    g, sacs = K.bloom([(WOUND + p, r) for p, r in (([-0.050, 0.015, 0.0], 0.034), ([-0.01, 0.0, 0.020], 0.050), ([0.045, 0.030, -0.02], 0.056), ([0.090, 0.040, -0.05], 0.044), ([0.035, 0.065, -0.09], 0.046), ([-0.045, 0.085, -0.065], 0.036), ([-0.075, 0.135, -0.055], 0.028))], 3,
                      [(WOUND + [0.045, 0.060, 0.030], norm((0.2, 1, 0.25)), norm((0.35, 0.2, 1)), 0.062), (WOUND + [0.085, 0.070, -0.045], norm((0.35, 1, -0.1)), norm((1, 0.25, 0.1)), 0.070), (WOUND + [0.020, 0.105, -0.085], norm((0.1, 1, -0.3)), norm((0.2, 0.3, -1)), 0.058), (WOUND + [0.000, 0.010, 0.055], norm((0, 1, 0.3)), norm((-0.1, 0.1, 1)), 0.044)],
                      [(WOUND + [0.010, 0.045, 0.045], 0.017), (WOUND + [0.050, -0.005, 0.060], 0.020), (WOUND + [-0.030, 0.030, 0.030], 0.013), (WOUND + [0.075, 0.020, 0.030], 0.014), (WOUND + [0.030, 0.105, -0.045], 0.018)])
    hg, _ = K.bloom([(HEAD + p, r) for p, r in (([0.052, 0.105, 0.030], 0.030), ([0.072, 0.075, -0.010], 0.034), ([0.076, 0.030, -0.030], 0.028), ([0.030, 0.128, 0.0], 0.026))], 5, [(HEAD + [0.078, 0.085, 0.015], norm((0.4, 1, 0.1)), norm((1, 0.2, 0.4)), 0.048), (HEAD + [0.088, 0.035, -0.010], norm((0.2, 1, 0.1)), norm((1, 0, 0.3)), 0.040, 0.008)])
    half_mask = K.respirator().cut(rough(Half(HEAD + [0.006, 0, 0], (-1, 0.15, 0)), 0.03, 30))
    Q.put(k,
          Part("skull", K.head(), skin, ["neck_01", "Head"], 0.0034, 2300, detail=I.skin_detail, uv=1.6, soft=0.02),
          Part("teeth", K.teeth(), M.bone(), "Head", 0.002, 360, uv=1.2, hide=False),
          Part("eye", K.eye(1), M.glowing("8ff5dc", 1, 0.8), "Head", 0.0024, 90, hide=False),
          Part("half_mask", half_mask, M.rubber("26282a", rough=0.6, dust=0.3), "Head", 0.0028, 800, uv=1.3, hide=False),
          Part("mask_strap", H.strap([HEAD + [0.012, -0.095, 0.118], HEAD + [0.040, -0.155, 0.125], HEAD + [0.045, -0.215, 0.115]], 0.009, 0.3, 8), M.rubber("26282a"), "Head", 0.0028, 160, hide=False),
          Part("bloom", g, M.growth(glow=0.45), ["spine_03", "clavicle_l", "upperarm_l", "neck_01"], 0.0036, 3200, soft=0.03, uv=1.1),
          Part("sacs", sacs, M.sac(), ["spine_03", "clavicle_l", "upperarm_l"], 0.0034, 420, soft=0.02, uv=0.8),
          Part("spurs", S.spikes(WOUND + [0.045, 0.080, -0.04], [(0.5, 1, -0.3), (0.05, 1, -0.6), (0.9, 0.7, 0.1), (-0.2, 1, 0.0)], 0.15, 0.014), M.crystal(0.75), "clavicle_l", 0.003, 260, hide=False),
          Part("head_bloom", hg, M.growth(glow=0.45), "Head", 0.0032, 1300, uv=1.2),
          Part("arm_wrap", H.wound(ELB + [0.02, 0, 0], WRI + [-0.045, 0, 0], 0.064, 0.055, 0.040, 4), M.cloth("8a8272", var=0.6, fade="aaa28c", dust=0.6), "lowerarm_l", 0.0042, 800, detail=S.weave, hide=False))
    return list(k.values())
