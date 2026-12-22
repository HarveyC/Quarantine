"""Every soldier's movement, for any body on the shared skeleton: assets/characters/anims_soldier.glb.

The weapon is animated too (the "gun" bone). view/skinned_body.gd raises it from there to the
shoulder when the soldier aims, and keeps both hands on it with the same grips as HOLD here."""
import math

import numpy as np

import soldier as S
from anim import Clip, keys
from sdf import euler, frame, norm

SP = ["spine_01", "spine_02", "spine_03"]
ANK = {"l": S.ANK, "r": S.ANK * [-1, 1, 1]}
# how the hands sit on a gun, in gun space: wrist position, then the turn from the T-pose
R_WRIST = np.array([-0.022, -0.034, -0.088])
R_TURN = euler(8, 0, 6) @ np.array([[0, -1.0, 0], [0, 0, 1.0], [-1.0, 0, 0]])
_d = norm((-0.60, 0.20, 0.78))
_u = norm(np.array([0, 1.0, 0]) - _d * _d[1])
L_TURN = np.stack([_d, -_u, np.cross(_d, -_u)], 1)
L_WRIST = -_d * 0.082 - _u * 0.030
SUPPORT = np.array([0, 0.030, 0.185])


def fingers(p, s, curl, trigger=None, thumb=18):
    sx = 1 if s == "l" else -1
    for nm, k in (("index", 0.95), ("middle", 1.0), ("ring", 1.05), ("pinky", 1.1)):
        c = trigger if (nm == "index" and trigger is not None) else curl * k
        for i, f in ((1, 0.9), (2, 1.15), (3, 0.75)):
            p.turn("%s_0%d_%s" % (nm, i, s), z=-sx * c * f)
    p.turn("thumb_01_" + s, x=-thumb * 0.6, z=-sx * thumb * 0.5)
    p.turn("thumb_02_" + s, z=-sx * thumb * 0.8)
    p.turn("thumb_03_" + s, z=-sx * thumb)


def leg(p, s, pos, pitch=0.0, yaw=0.0, toe=0.0, knee=None):
    sx = 1 if s == "l" else -1
    p.reach("thigh_" + s, "calf_" + s, "foot_" + s, pos, knee if knee is not None else norm((sx * 0.18 + math.sin(math.radians(yaw)), 0, 1)))
    p.aim("foot_" + s, euler(pitch, yaw))
    p.aim("ball_" + s, euler(pitch + toe, yaw))


def arm(p, s, wrist, turn=None, pole=None):
    sx = 1 if s == "l" else -1
    p.reach("upperarm_" + s, "lowerarm_" + s, "hand_" + s, wrist, pole if pole is not None else (sx * 1.0, -1.0, -0.3), rest_pole=(0, 0, -1))
    if turn is not None:
        p.aim("hand_" + s, turn)


def gun(p, pos, rot, left=True, right=True, pole_r=None, pole_l=None):
    """Puts the weapon at `pos` turned by `rot` (riding the chest's shift) and the hands on it."""
    g = np.asarray(pos, float) + (p.at("spine_03") - S.np.array([0, 1.311, 0.007]))
    i = p.i("gun")
    q = p.sk.parent[i]
    p.off[i] = p.G[q].T @ (g - p.p[q]) - (p.rp[i] - p.rp[q])
    p.fk()
    p.aim("gun", rot)
    if right:
        arm(p, "r", g + rot @ R_WRIST, rot @ R_TURN, pole_r)
        fingers(p, "r", 62, trigger=30)
    if left:
        p.turn("clavicle_l", y=-14)
        arm(p, "l", g + rot @ (SUPPORT + L_WRIST), rot @ L_TURN, pole_l)
        fingers(p, "l", 44, thumb=8)


LOW = (np.array([-0.100, 1.158, 0.228]), euler(28, 50, 0))          # low ready: muzzle down across the body
PORT = (np.array([-0.125, 1.165, 0.235]), euler(-26, 56, 0))        # port arms, for running
SHOULDERED = (np.array([-0.105, 1.372, 0.245]), euler(0))


def blend(a, b, k):
    from scipy.spatial.transform import Rotation as R
    d = R.from_matrix(b[1] @ a[1].T).as_rotvec()
    return a[0] * (1 - k) + b[0] * k, R.from_rotvec(d * k).as_matrix() @ a[1]


def stance(p, wide=1.0, drop=0.035):
    p.move("pelvis", (0, -drop, -0.01))
    p.turn("pelvis", y=-14)
    p.spread(SP, x=5, y=10)
    p.turn("Head", y=4)


FEET = {"l": (np.array([0.135, 0.086, 0.045]), 6), "r": (np.array([-0.145, 0.086, -0.215]), -34)}


def plant(p, lift=0.0):
    for s in "lr":
        pos, yaw = FEET[s]
        leg(p, s, pos, yaw=yaw)


def idle(t, p):
    L = 4.8
    w = 2 * math.pi * t / L
    br = math.sin(w * 2 - 0.4)
    sw = math.sin(w)
    stance(p)
    p.move("pelvis", (0.018 * sw - 0.012, -0.006 * abs(sw), 0.006 * sw))
    p.turn("pelvis", y=2.5 * sw, z=-1.6 * sw)
    p.spread(SP, x=1.5 * br, y=-2 * sw, z=1.8 * sw)
    p.turn("clavicle_l", z=1.8 * br)
    p.turn("clavicle_r", z=-1.8 * br)
    look = keys({0: 0, 0.7: 0, 1.15: 24, 2.1: 21, 2.7: -26, 3.7: -23, 4.3: 0}, L)(t)       # sweeps his sector
    nod = keys({0: 0, 1.2: 3, 2.1: -2, 2.8: 4, 3.7: 1, 4.4: 0}, L)(t)
    p.turn("neck_01", y=look * 0.35)
    p.turn("Head", y=look * 0.65, x=nod - 3)
    plant(p)
    gun(p, LOW[0] + [0, 0.006 * br, 0], euler(28 + 1.5 * br, 50 + 2 * sw, 0))


def aim(t, p):
    w = 2 * math.pi * t / 3.0
    br = math.sin(w)
    p.move("pelvis", (0, -0.075, 0.015))
    p.turn("pelvis", y=-24, x=4)
    p.spread(SP, x=9 + 0.7 * br, y=4)
    p.turn("Head", x=-8, y=18, z=-7)            # cheek to the stock
    leg(p, "l", (0.150, 0.086, 0.185), yaw=8)
    leg(p, "r", (-0.170, 0.086, -0.290), yaw=-42)
    gun(p, *SHOULDERED)


def crouch(t, p):
    w = 2 * math.pi * t / 3.6
    br = math.sin(w)
    p.move("pelvis", (0.0, -0.46, -0.02))
    p.turn("pelvis", x=12, y=-16)
    p.spread(SP, x=18 + 1.2 * br, y=10)
    p.turn("Head", x=-20 + 2 * br, y=6 + 10 * math.sin(w * 1.0 + 1))
    leg(p, "l", (0.150, 0.086, 0.215), yaw=10, knee=(0.30, 0, 1))
    leg(p, "r", (-0.150, 0.130, -0.420), pitch=58, toe=-52, yaw=-10, knee=(-0.35, -0.3, 1))
    gun(p, (-0.115, 1.18, 0.245), euler(-34, 46, 0))


RUN = 0.5667      # matches the footfalls of the unit view (11 rad/s)


def run(t, p):
    u = t / RUN
    w = 2 * math.pi * u
    bob = math.cos(2 * w + 0.9)                      # two dips a stride
    p.move("pelvis", (0.016 * math.sin(w), -0.075 + 0.030 * -bob, 0.02))
    p.turn("pelvis", x=13, y=9 * math.sin(w), z=4 * math.sin(w))
    p.spread(SP, x=10 + 2.5 * bob, y=-17 * math.sin(w), z=-5 * math.sin(w))
    p.turn("Head", x=-17 - 2 * bob, y=8 * math.sin(w))
    hip = p.at("pelvis")
    for s, off in (("l", 0.0), ("r", 0.5)):
        sx = 1 if s == "l" else -1
        q = (u + off) % 1.0
        z = keys({0.0: 0.36, 0.16: 0.02, 0.32: -0.42, 0.44: -0.56, 0.66: -0.10, 0.86: 0.42}, 1.0)(q)
        y = keys({0.0: 0.100, 0.10: 0.086, 0.22: 0.100, 0.32: 0.180, 0.48: 0.430, 0.64: 0.400, 0.84: 0.190}, 1.0)(q)
        pt = keys({0.0: -14, 0.09: 0, 0.20: 10, 0.33: 48, 0.46: 72, 0.66: 34, 0.86: -12}, 1.0)(q)
        toe = keys({0.0: 6, 0.10: 0, 0.22: -10, 0.33: -34, 0.46: 6, 0.8: 8}, 1.0)(q)
        leg(p, s, (sx * 0.085, y, hip[2] + 0.02 + z), pitch=pt, toe=toe, knee=(sx * 0.12, 0.15, 1))
    gun(p, PORT[0] + [0.030 * math.sin(w), 0.016 * bob, 0.012 * math.cos(w)], euler(-26 + 4 * bob, 56 + 7 * math.sin(w), 5 * math.sin(w)))


def hit(t, p):
    k = keys({0: 0, 0.06: 1, 0.16: 0.7, 0.36: 0.15, 0.55: 0})(t)
    late = keys({0: 0, 0.04: 0, 0.13: 1, 0.28: 0.3, 0.55: 0})(t)
    stance(p)
    p.move("pelvis", (-0.02 * k, -0.075 * k, -0.105 * k))
    p.turn("pelvis", x=-7 * k, y=-10 * k)
    p.spread(SP, x=-20 * k + 22 * late, y=-24 * k, z=7 * k)
    p.turn("Head", x=20 * late - 18 * k, y=14 * late, z=-9 * late)
    leg(p, "l", FEET["l"][0], yaw=6, pitch=-7 * k)
    st = keys({0: 0, 0.05: 0, 0.18: 1, 0.38: 1, 0.55: 0})(t)
    leg(p, "r", FEET["r"][0] + [-0.03 * st, 0.06 * math.sin(math.pi * st), -0.13 * st], yaw=-34)
    gun(p, LOW[0] + np.array([0.02, 0.07, -0.02]) * late, euler(28 - 34 * late, 50 + 10 * k, 10 * k))


def butt(t, p):
    """Rifle butt: coils to the right, then drives the stock through at 0.34 s."""
    wd = keys({0: 0, 0.20: 1, 0.28: 1, 0.36: 0, 0.85: 0})(t)
    h = keys({0: 0, 0.26: 0, 0.35: 1, 0.48: 0.95, 0.85: 0})(t)
    stance(p)
    p.move("pelvis", (0, -0.05 * wd - 0.075 * h, -0.07 * wd + 0.19 * h))
    p.turn("pelvis", y=-26 * wd + 34 * h, x=8 * h)
    p.spread(SP, y=-36 * wd + 46 * h, x=-5 * wd + 12 * h)
    p.turn("Head", y=46 * wd - 44 * h, x=-8 * h)
    leg(p, "l", FEET["l"][0] + [0, 0.05 * keys({0: 0, 0.2: 0, 0.28: 1, 0.35: 0, 0.65: 0, 0.75: 0.6, 0.85: 0})(t), 0.21 * h], yaw=6)
    leg(p, "r", FEET["r"][0] + [0, 0.05 * h, 0.03 * h], pitch=32 * h, toe=-32 * h, yaw=-34 + 12 * h)
    a = (np.array([-0.24, 1.33, 0.20]), euler(-62, 60, 0))
    b = (np.array([0.06, 1.37, 0.46]), euler(-24, 120, 24))
    g = blend(LOW, a, wd) if h <= 0 else (blend(a, b, h) if t < 0.36 else blend(LOW, b, h))
    gun(p, *g)


def throw(t, p):
    """Left hand keeps the rifle; the right pulls a charge, winds up and lets go at 0.55 s."""
    wd = keys({0: 0, 0.24: 0.5, 0.42: 1, 0.55: 0, 1.1: 0})(t)
    rl = keys({0: 0, 0.42: 0, 0.56: 1, 0.75: 0.8, 1.1: 0})(t)
    out = keys({0: 0, 0.14: 1, 0.85: 1, 1.1: 0})(t)
    stance(p)
    p.move("pelvis", (0, -0.04 * wd - 0.05 * rl, -0.11 * wd + 0.16 * rl))
    p.turn("pelvis", y=-34 * wd + 30 * rl)
    p.spread(SP, x=-13 * wd + 24 * rl, y=-30 * wd + 34 * rl, z=-5 * wd)
    p.turn("Head", y=50 * wd - 30 * rl, x=-12 * rl)
    leg(p, "l", FEET["l"][0] + [0, 0.09 * keys({0: 0, 0.24: 0, 0.40: 1, 0.52: 0, 1.1: 0})(t), 0.16 * rl], yaw=6)
    leg(p, "r", FEET["r"][0] + [0, 0.04 * rl, 0], pitch=26 * rl, toe=-26 * rl, yaw=-34)
    g = (np.array([0.02, 1.13, 0.265]), euler(44, 20, 0))
    gun(p, *blend(LOW, g, out), right=False)
    ch = p.at("spine_03")
    grip = LOW[0] + LOW[1] @ R_WRIST
    path = keys({0: grip, 0.16: ch + [-0.13, -0.26, 0.22], 0.40: ch + [-0.38, 0.30, -0.26], 0.48: ch + [-0.30, 0.46, 0.02], 0.55: ch + [-0.16, 0.36, 0.42], 0.68: ch + [0.06, -0.10, 0.44], 0.86: ch + [-0.10, -0.22, 0.26], 1.1: grip})(t)
    arm(p, "r", path, pole=(-1, -0.4, -0.6))
    fingers(p, "r", keys({0: 60, 0.16: 48, 0.52: 48, 0.57: 4, 0.8: 20, 1.1: 60})(t))


def call(t, p):
    """Two fingers to the ear cup, head down into the radio."""
    L = 2.4
    k = keys({0: 0, 0.3: 1, 2.0: 1, 2.4: 0})(t)
    n = math.sin(t * 7) * k
    stance(p)
    p.spread(SP, x=5 * k, z=3 * k)
    p.turn("Head", x=9 * k + 2.5 * n, z=-8 * k, y=8 * k)
    plant(p)
    gun(p, LOW[0], LOW[1], left=k < 0.02)
    if k >= 0.02:
        sup = p.at("gun") + LOW[1] @ (SUPPORT + L_WRIST)
        ear = p.at("Head") + p.G[p.i("Head")] @ np.array([0.150, 0.045, 0.045])
        arm(p, "l", sup * (1 - k) + ear * k, pole=(1, -0.9, 0.35))
        p.aim("hand_l", blend((np.zeros(3), LOW[1] @ L_TURN), (np.zeros(3), euler(0, 0, 100) @ euler(-70, 0, 0)), k)[1])
        fingers(p, "l", 44 - 22 * k)


def reload(t, p):
    """Drops the magazine, slaps a fresh one in from the chest rig, runs the bolt."""
    up = keys({0: 0, 0.18: 1, 1.15: 1, 1.42: 0})(t)
    slap = keys({0: 0, 0.86: 0, 0.92: 1, 1.04: 0})(t)
    jerk = keys({0: 0, 0.20: 0, 0.26: 1, 0.36: 0})(t)
    stance(p)
    p.move("pelvis", (0, -0.03 * up, 0))
    p.spread(SP, x=7 * up + 2 * slap, y=5 * up)
    p.turn("Head", x=17 * up, y=8 * up)
    plant(p)
    hold = (np.array([-0.10, 1.245 + 0.018, 0.265]), euler(-20, 34, 30))
    g = blend(LOW, hold, up)
    g = (g[0] + np.array([0, 0.030 * slap - 0.02 * jerk, 0]), euler(-6 * slap, 0, 20 * jerk) @ g[1])
    gun(p, *g, left=False)
    b = p.at("gun")
    sup = b + g[1] @ (SUPPORT + L_WRIST)
    well = b + g[1] @ np.array([0.03, -0.185, 0.050])
    rig = p.at("spine_03") + [0.10, -0.175, 0.245]
    bolt = b + g[1] @ np.array([0.090, 0.055, 0.000])
    w = keys({0: sup, 0.24: well + [0.02, 0.02, 0], 0.34: well + [0.08, -0.12, 0.02], 0.52: rig, 0.62: rig + [0, 0.02, 0.05], 0.82: well + [0.01, -0.10, 0.02], 0.90: well, 1.0: well, 1.12: bolt + g[1] @ np.array([0, 0, 0.05]), 1.20: bolt + g[1] @ np.array([0.01, 0, -0.07]), 1.42: sup})(t)
    arm(p, "l", w, pole=(1, -1, 0))
    fingers(p, "l", keys({0: 44, 0.2: 30, 0.26: 46, 0.34: 6, 0.5: 12, 0.58: 48, 0.92: 48, 1.04: 20, 1.14: 60, 1.24: 40, 1.42: 44})(t))


def lying(p, side=1):
    pass


def death(t, p):
    """Folds round the wound, staggers half a step, knees give and he goes over on his back."""
    k = keys({0: 0, 0.08: 1, 0.25: 0.6, 0.45: 0})(t)
    drop = keys({0: 0, 0.12: 0.08, 0.52: 0.75, 0.80: 1.0, 1.9: 1.0})(t)
    back = keys({0: 0, 0.34: 0.05, 0.80: 1.03, 0.90: 0.97, 1.02: 1.0, 1.9: 1.0})(t)
    slack = keys({0: 0, 0.2: 0.3, 0.8: 1, 1.9: 1})(t)
    stance(p)
    p.off[p.i("pelvis")] = np.array([0.02 * back, -0.035 - 0.79 * drop, -0.06 * k - 0.30 * drop])
    p.fk()
    p.turn("pelvis", x=-8 * k - 84 * back, y=-6 * k + 16 * back, z=7 * back)
    p.spread(SP, x=16 * k + 16 * drop * (1 - back) - 5 * back, y=-20 * k, z=8 * back)
    p.turn("neck_01", x=10 * drop * (1 - back) - 6 * back)
    p.turn("Head", x=18 * k + 14 * drop * (1 - back) - 10 * back, y=38 * back, z=8 * back)
    bounce = keys({0: 0, 0.80: 0, 0.88: 1, 0.98: 0})(t)
    p.move("pelvis", (0, 0.018 * bounce, 0))
    h = p.at("pelvis")
    a = FEET["l"][0]
    leg(p, "l", a * (1 - back) + np.array([0.20, 0.088, h[2] + 0.62]) * back, yaw=6 + 26 * back, pitch=-6 * k - 26 * back, knee=(0.55, 0.5 * back, 1 - 0.4 * back))
    b = FEET["r"][0]
    leg(p, "r", b * (1 - back) + np.array([-0.17, 0.10, h[2] + 0.76]) * back, yaw=-34 - 14 * back, pitch=30 * drop * (1 - back) - 34 * back, knee=(-0.5, 0.75, 1 - 0.7 * back))
    ch = p.at("spine_03")
    # the rifle slips from the off hand and lands beside him
    air = keys({0: 0, 0.30: 0, 0.78: 1, 1.9: 1})(t)
    g0 = blend(LOW, (LOW[0] + [0, 0.10, 0], euler(-6, 50, 0)), k)
    floor = (np.array([-0.52, 0.045, ch[2] + 0.18]), euler(0, 24, 84))
    gp, gr = blend((g0[0] + (ch - [0, 1.311, 0.007]), g0[1]), floor, air ** 1.6 if air < 1 else 1.0)
    gun(p, gp - (ch - np.array([0, 1.311, 0.007])), gr, left=air < 0.02, right=air < 0.02)
    if air >= 0.02:
        e = smooth01(air * 2.2)
        rh = (gp + gr @ R_WRIST) * (1 - e) + (ch + np.array([-0.40, 0.20 * (1 - back), 0.20])) * e
        lh = (gp + gr @ (SUPPORT + L_WRIST)) * (1 - e) + (ch + np.array([0.42, 0.30 * (1 - back), 0.05])) * e
        fr = np.array([-0.44, 0.050, ch[2] - 0.02])
        fl = np.array([0.30, 0.055, ch[2] - 0.42])
        bk = max(0.0, min(1.0, back))
        rh, lh = rh * (1 - bk) + fr * bk, lh * (1 - bk) + fl * bk
        rh[1], lh[1] = max(rh[1], 0.05), max(lh[1], 0.05)
        z = np.zeros(3)         # the wrists let go of the grips as the hands leave them
        arm(p, "r", rh, blend((z, gr @ R_TURN), (z, euler(0, 30, 172 * bk)), e)[1], pole=(-0.6, 0.3 * bk - 0.7 * (1 - bk), -0.6))
        arm(p, "l", lh, blend((z, gr @ L_TURN), (z, euler(0, 40, -172 * bk)), e)[1], pole=(0.8, 0.3 * bk - 0.7 * (1 - bk), -0.2))
        fingers(p, "r", 60 - 32 * slack)
        fingers(p, "l", 44 - 18 * slack)


def smooth01(x):
    x = max(0.0, min(1.0, x))
    return x * x * (3 - 2 * x)


def blown(t, p):
    """Off his feet: the blast lifts him, he lands on his shoulders and skids."""
    fly = keys({0: 0, 0.05: 0.35, 0.18: 1.0, 0.34: 0.55, 0.44: 0, 1.6: 0})(t)
    back = keys({0: 0, 0.20: 0.62, 0.42: 1.10, 0.52: 0.97, 0.64: 1.0, 1.6: 1.0})(t)
    p.off[p.i("pelvis")] = np.array([0, -0.82 * smooth01(back) + 0.34 * fly, -0.42 * smooth01(back)])
    p.fk()
    p.turn("pelvis", x=-86 * back, y=-10 * back, z=-8 * back)
    p.spread(SP, x=30 * fly - 4 * back, y=8 * back)
    p.turn("Head", x=24 * fly - 6 * back, y=-34 * back)
    h = p.at("pelvis")
    land = smooth01((t - 0.36) / 0.14)
    for s, L in (("l", 0.66), ("r", 0.80)):
        sx = 1 if s == "l" else -1
        a = FEET[s][0]
        air = h + np.array([sx * 0.15, 0.26 + 0.05 * sx, 0.62])
        gr = np.array([sx * 0.19, 0.095, h[2] + L])
        e = a * (1 - smooth01(t / 0.12)) + air * smooth01(t / 0.12)
        e = e * (1 - land) + gr * land
        leg(p, s, e, pitch=-40 * smooth01(t / 0.2), yaw=sx * 22 * land, knee=(sx * 0.5, 0.9, 0.5))
    ch = p.at("spine_03")
    k = smooth01(t / 0.42)
    g0 = (LOW[0] + ch - [0, 1.311, 0.007], LOW[1])
    mid = keys({0: 0, 0.2: 0.42, 0.42: 0, 1.6: 0})(t)
    gp, gr = blend(g0, (np.array([-0.62, 0.045, 0.30]), euler(0, -36, 84)), k)
    gun(p, gp + [0, mid, 0] - (ch - np.array([0, 1.311, 0.007])), gr, left=t < 0.02, right=t < 0.02)
    if t >= 0.02:
        for s in "lr":
            sx = 1 if s == "l" else -1
            e = ch + np.array([sx * 0.38, 0.22 * fly + 0.10, 0.30])
            fl = np.array([sx * 0.46, 0.05, ch[2] - (0.20 if s == "l" else -0.10)])
            q = e * (1 - land) + fl * land
            q[1] = max(q[1], 0.05)
            arm(p, s, q, blend((q, g0[1] @ (L_TURN if s == "l" else R_TURN)), (q, euler(0, sx * 30, -sx * 172 * land)), smooth01(t / 0.2))[1], pole=(sx * 0.7, -0.4 + 0.7 * land, -0.5))
            fingers(p, s, 34)


# --- the Reaper: a cleaver in the right fist, the left hand free ---------------------------------

def turned(k):
    """Interpolator through {time: rotation matrix}."""
    from scipy.spatial.transform import Rotation as R, Slerp
    t = sorted(k)
    f = Slerp(t, R.from_matrix(np.array([k[x] for x in t])))

    def at(x):
        x = min(max(x, t[0]), t[-1])
        i = max(j for j in range(len(t)) if t[j] <= x)
        if i == len(t) - 1:
            return f(x).as_matrix()
        return f(t[i] + (t[i + 1] - t[i]) * smooth01((x - t[i]) / (t[i + 1] - t[i]))).as_matrix()
    return at


def grip(point, knuckles):
    """Right hand turn for a blade that points along `point`, knuckles towards `knuckles`."""
    z = norm(point)
    x = -norm(np.asarray(knuckles, float) - z * np.dot(knuckles, z))
    return np.stack([x, np.cross(z, x), z], 1)


def open_hand(p, wrist, fingers_to, palm, curl=18, pole=None):
    """Left hand, loosely open: `fingers_to` and `palm` are directions."""
    x = norm(fingers_to)
    y = -norm(np.asarray(palm, float) - x * np.dot(palm, x))
    arm(p, "l", wrist, np.stack([x, y, np.cross(x, y)], 1), pole)
    fingers(p, "l", curl, thumb=10)


def blade(p, wrist, turn, pole=(-1.0, -0.5, -0.5)):
    arm(p, "r", wrist, turn, pole)
    fingers(p, "r", 66)


R_FEET = {"l": (np.array([0.165, 0.086, 0.170]), 12), "r": (np.array([-0.165, 0.086, -0.270]), -48)}


def prowl(p, drop=0.105):
    """The Reaper's stance: low, side on, weight over the front foot."""
    p.move("pelvis", (0, -drop, 0.0))
    p.turn("pelvis", y=-26, x=10)
    p.spread(SP, x=20, y=12)
    p.turn("Head", x=-22, y=14)


def r_idle(t, p):
    L = 3.6
    w = 2 * math.pi * t / L
    br, sw = math.sin(2 * w - 0.5), math.sin(w)
    prowl(p, 0.105 + 0.010 * br)
    p.move("pelvis", (0.022 * sw, 0, 0.012 * math.cos(w)))
    p.spread(SP, x=1.8 * br, y=3 * sw, z=2 * sw)
    p.turn("Head", y=-3 * sw + keys({0: 0, 1.0: 0, 1.25: 16, 1.9: 14, 2.2: -12, 2.9: -10, 3.2: 0}, L)(t), z=keys({0: 0, 1.1: 0, 1.4: 9, 2.0: 8, 2.4: 0}, L)(t))
    for s in "lr":
        leg(p, s, R_FEET[s][0], yaw=R_FEET[s][1])
    roll = keys({0: 0, 2.3: 0, 2.6: 1, 2.95: 0}, L)(t)        # turns the blade over in the hand
    blade(p, (-0.415 - 0.01 * sw, 0.985 + 0.014 * br, 0.105), grip((0.10 - 0.25 * roll, -0.16 + 0.30 * roll + 0.03 * sw, 0.97), (-0.20 - 0.5 * roll, -0.85, 0.35)))
    open_hand(p, (0.300 + 0.012 * sw, 1.075 + 0.012 * br, 0.330), (-0.25, 0.28, 0.93), (-0.72, -0.60, 0.10), 26 + 6 * br)


def r_run(t, p):
    u = t / RUN
    w = 2 * math.pi * u
    bob = math.cos(2 * w + 0.9)
    p.move("pelvis", (0.014 * math.sin(w), -0.115 - 0.032 * bob, 0.03))
    p.turn("pelvis", x=20, y=9 * math.sin(w), z=4 * math.sin(w))
    p.spread(SP, x=24 + 2.5 * bob, y=-15 * math.sin(w) - 8, z=-5 * math.sin(w))
    p.turn("Head", x=-36 - 2 * bob, y=8 + 8 * math.sin(w))
    hip = p.at("pelvis")
    for s, off in (("l", 0.0), ("r", 0.5)):
        sx = 1 if s == "l" else -1
        q = (u + off) % 1.0
        z = keys({0.0: 0.42, 0.16: 0.02, 0.32: -0.48, 0.44: -0.62, 0.66: -0.10, 0.86: 0.48}, 1.0)(q)
        y = keys({0.0: 0.100, 0.10: 0.086, 0.22: 0.100, 0.32: 0.190, 0.48: 0.440, 0.64: 0.400, 0.84: 0.190}, 1.0)(q)
        pt = keys({0.0: -10, 0.09: 0, 0.20: 12, 0.33: 52, 0.46: 76, 0.66: 34, 0.86: -10}, 1.0)(q)
        toe = keys({0.0: 6, 0.10: 0, 0.22: -10, 0.33: -34, 0.46: 6, 0.8: 8}, 1.0)(q)
        leg(p, s, (sx * 0.075, y, hip[2] + 0.02 + z), pitch=pt, toe=toe, knee=(sx * 0.10, 0.15, 1))
    ch = p.at("spine_03")
    sw = math.sin(w)
    blade(p, ch + [-0.355, -0.300 + 0.02 * bob, -0.300 + 0.07 * sw], grip((-0.42, 0.10 + 0.05 * bob, -0.90), (-0.25, -0.95, -0.20)), pole=(-0.8, 0.2, -0.8))       # trails the blade
    open_hand(p, ch + [0.300, -0.270 + 0.02 * bob, 0.100 - 0.24 * sw], (0.1, -0.1 - 0.4 * sw, 0.9), (-1, -0.2, 0), 34, pole=(0.9, -0.5, -0.7))


def r_aim(t, p):
    """Sidearm out at the end of the arm, side on behind it."""
    br = math.sin(2 * math.pi * t / 3.0)
    p.move("pelvis", (0, -0.070, 0))
    p.turn("pelvis", y=38, x=4)
    p.spread(SP, x=6 + 0.7 * br, y=18)
    p.turn("Head", y=-52, x=-6)
    leg(p, "r", (-0.120, 0.086, 0.215), yaw=-4)
    leg(p, "l", (0.150, 0.086, -0.260), yaw=62)
    arm(p, "r", (-0.115, 1.415 + 0.003 * br, 0.560), np.stack([(0, 0, -1.0), (-1.0, 0, 0), (0, 1.0, 0)], 1), (-0.5, -1, 0))
    fingers(p, "r", 58, trigger=30)
    open_hand(p, (0.330, 1.02, -0.060), (0.15, -0.55, 0.8), (-1, 0, 0.1), 30)


def r_cleave(t, p):
    """Draws the cleaver back over the shoulder, then steps through a cut that lands at 0.34 s."""
    wd = keys({0: 0, 0.17: 1, 0.24: 1, 0.36: 0, 0.95: 0})(t)
    h = keys({0: 0, 0.24: 0, 0.34: 0.8, 0.44: 1, 0.60: 0.94, 0.95: 0})(t)
    prowl(p)
    p.move("pelvis", (0.03 * h, 0.05 * wd - 0.07 * h, -0.08 * wd + 0.30 * h))
    p.turn("pelvis", y=-34 * wd + 52 * h, x=-8 * wd + 6 * h)
    p.spread(SP, y=-38 * wd + 48 * h, x=-16 * wd + 14 * h, z=-6 * wd + 8 * h)
    p.turn("Head", y=58 * wd - 74 * h, x=8 * wd - 6 * h)
    step = keys({0: 0, 0.16: 0, 0.25: 1, 0.33: 0, 0.95: 0})(t)
    go = keys({0: 0, 0.16: 0, 0.33: 1, 0.62: 1, 0.86: 0})(t)
    leg(p, "l", R_FEET["l"][0] + [0, 0.09 * step + 0.05 * keys({0: 0, 0.62: 0, 0.74: 1, 0.86: 0})(t), 0.30 * go], yaw=12)
    leg(p, "r", R_FEET["r"][0] + [0.02 * h, 0.05 * h, 0.06 * h], pitch=34 * h, toe=-34 * h, yaw=-48 + 26 * h)
    ch = p.at("spine_03")
    rest = np.array([-0.415, 0.985, 0.105]) - [0, 1.21, 0.03]
    path = keys({0: rest, 0.18: [-0.330, 0.300, -0.200], 0.24: [-0.350, 0.300, -0.190], 0.29: [-0.420, 0.170, 0.260], 0.34: [-0.070, 0.000, 0.520], 0.40: [0.270, -0.160, 0.360], 0.52: [0.330, -0.240, 0.200], 0.62: [0.320, -0.240, 0.200], 0.95: rest})(t)
    turn = turned({0: grip((0.10, -0.16, 0.97), (-0.20, -0.85, 0.35)), 0.18: grip((0.15, 0.55, -0.82), (-0.1, 0.80, 0.55)), 0.24: grip((0.10, 0.45, -0.88), (-0.1, 0.85, 0.45)), 0.29: grip((-0.75, 0.45, 0.45), (0.45, -0.10, 0.88)),
                   0.34: grip((0.05, 0.05, 1.0), (0.95, -0.30, 0)), 0.40: grip((0.92, -0.25, 0.25), (0.15, -0.45, -0.88)), 0.52: grip((0.85, -0.30, -0.42), (-0.40, -0.35, -0.80)), 0.62: grip((0.85, -0.30, -0.42), (-0.40, -0.35, -0.80)), 0.95: grip((0.10, -0.16, 0.97), (-0.20, -0.85, 0.35))})(t)
    blade(p, ch + path, turn, pole=(-1, -0.4 + 0.5 * h, -0.4))
    open_hand(p, ch + np.array([0.300, -0.135, 0.300]) * (1 - h) + np.array([0.380, -0.05, -0.250]) * h, (0.2, 0.2, 0.9), (-0.8, -0.5, 0.1), 24, pole=(1 - 0.7 * h, -1 + 1.2 * h, -0.3 - 0.7 * h))


def r_hit(t, p):
    k = keys({0: 0, 0.06: 1, 0.16: 0.7, 0.36: 0.15, 0.55: 0})(t)
    late = keys({0: 0, 0.04: 0, 0.13: 1, 0.28: 0.3, 0.55: 0})(t)
    prowl(p)
    p.move("pelvis", (-0.02 * k, -0.06 * k, -0.13 * k))
    p.turn("pelvis", x=-10 * k, y=-12 * k)
    p.spread(SP, x=-26 * k + 18 * late, y=-26 * k, z=8 * k)
    p.turn("Head", x=18 * late - 16 * k, y=14 * late)
    leg(p, "l", R_FEET["l"][0], yaw=12, pitch=-8 * k)
    st = keys({0: 0, 0.05: 0, 0.18: 1, 0.38: 1, 0.55: 0})(t)
    leg(p, "r", R_FEET["r"][0] + [-0.03 * st, 0.06 * math.sin(math.pi * st), -0.13 * st], yaw=-48)
    blade(p, np.array([-0.415, 0.985, 0.105]) + np.array([-0.07, 0.14, -0.12]) * k, grip((0.10 - 0.5 * k, -0.16 + 0.3 * k, 0.97), (-0.20, -0.85, 0.35)))
    open_hand(p, np.array([0.300, 1.075, 0.330]) + np.array([0.06, 0.16, -0.08]) * k, (-0.25, 0.28, 0.93), (-0.72, -0.60, 0.10), 26 - 14 * k)


def r_throw(t, p):
    """Underhand from the left: the blade never leaves the right."""
    wd = keys({0: 0, 0.28: 1, 0.42: 1, 0.55: 0, 1.1: 0})(t)
    rl = keys({0: 0, 0.42: 0, 0.56: 1, 0.75: 0.85, 1.1: 0})(t)
    prowl(p)
    p.turn("pelvis", y=30 * wd - 10 * rl)
    p.spread(SP, x=4 * wd - 6 * rl, y=36 * wd - 26 * rl)
    p.turn("Head", y=-56 * wd + 30 * rl)
    p.move("pelvis", (0, -0.05 * wd, -0.05 * wd + 0.10 * rl))
    for s in "lr":
        leg(p, s, R_FEET[s][0], yaw=R_FEET[s][1])
    ch = p.at("spine_03")
    blade(p, ch + [-0.400, -0.225, 0.060], grip((-0.2, -0.16, 0.97), (-0.20, -0.85, 0.35)))
    a = np.array([0.300, -0.135, 0.300])
    path = keys({0: a, 0.14: [0.170, -0.300, 0.140], 0.42: [0.400, -0.200, -0.330], 0.50: [0.330, -0.330, 0.060], 0.56: [0.200, 0.020, 0.500], 0.72: [0.160, 0.170, 0.440], 1.1: a})(t)
    open_hand(p, ch + path, keys({0: [-0.25, 0.28, 0.93], 0.42: [0.1, -0.7, -0.6], 0.56: [0, 0.3, 0.95], 1.1: [-0.25, 0.28, 0.93]})(t), (-0.9, -0.1, 0.3), keys({0: 26, 0.14: 56, 0.52: 54, 0.58: 6, 1.1: 26})(t))


# --- colonists: empty hands ------------------------------------------------------------------

def c_idle(t, p):
    """Arms wrapped round himself, shifting from foot to foot, looking for the next thing to come."""
    L = 4.2
    w = 2 * math.pi * t / L
    br, sw = math.sin(3 * w), math.sin(w)
    p.move("pelvis", (0.030 * sw, -0.045 - 0.008 * abs(sw), -0.01))
    p.turn("pelvis", z=-2.5 * sw, y=4 * sw)
    p.spread(SP, x=17 + 1.6 * br, y=-5 * sw, z=3 * sw)
    p.turn("Head", x=-12 + 2 * br, y=keys({0: 0, 0.5: 0, 0.75: 42, 1.6: 38, 1.9: -44, 2.9: -40, 3.2: 10, 3.8: 0}, L)(t))
    p.turn("clavicle_l", z=8)
    p.turn("clavicle_r", z=-8)
    leg(p, "l", (0.115, 0.086, 0.035), yaw=2)
    leg(p, "r", (-0.120, 0.086, -0.075), yaw=-16)
    ch = p.at("spine_03")
    open_hand(p, ch + [-0.085, -0.150 + 0.006 * br, 0.225], (-0.92, 0.10, -0.05), (0, -0.2, -1), 30, pole=(1, -1, 0.2))
    arm(p, "r", ch + [0.080, -0.215 + 0.006 * br, 0.215], np.stack([(-0.92, -0.10, 0.05), norm(np.cross((0.10, 0.99, 0.0), (-0.92, -0.10, 0.05))), (0.10, 0.99, 0.0)], 1) @ euler(90) @ np.eye(3), (-1, -1, 0.2))
    fingers(p, "r", 34)


def c_run(t, p):
    u = t / RUN
    w = 2 * math.pi * u
    bob = math.cos(2 * w + 0.9)
    p.move("pelvis", (0.022 * math.sin(w), -0.075 - 0.030 * bob, 0.02))
    p.turn("pelvis", x=10, y=11 * math.sin(w), z=5 * math.sin(w))
    p.spread(SP, x=15 + 3 * bob, y=-22 * math.sin(w), z=-6 * math.sin(w))
    p.turn("Head", x=-14 - 3 * bob, y=9 * math.sin(w))
    hip = p.at("pelvis")
    for s, off in (("l", 0.0), ("r", 0.5)):
        sx = 1 if s == "l" else -1
        q = (u + off) % 1.0
        z = keys({0.0: 0.34, 0.16: 0.02, 0.32: -0.40, 0.44: -0.54, 0.66: -0.10, 0.86: 0.40}, 1.0)(q)
        y = keys({0.0: 0.100, 0.10: 0.086, 0.22: 0.100, 0.32: 0.180, 0.48: 0.410, 0.64: 0.370, 0.84: 0.180}, 1.0)(q)
        pt = keys({0.0: -14, 0.09: 0, 0.20: 10, 0.33: 48, 0.46: 72, 0.66: 34, 0.86: -12}, 1.0)(q)
        leg(p, s, (sx * 0.095, y, hip[2] + 0.02 + z), pitch=pt, toe=-0.4 * max(0, pt - 10), knee=(sx * 0.16, 0.15, 1))
    ch = p.at("spine_03")
    sw = math.sin(w)
    for s, sx in (("l", 1), ("r", -1)):       # elbows out, hands high and loose
        k = -sx * sw
        q = ch + [sx * (0.235 - 0.09 * max(0, k)), -0.120 + 0.13 * k, 0.140 + 0.24 * k]
        f = norm((-sx * 0.25, 0.55 + 0.35 * k, 0.75))
        x = f * sx
        y = -norm(np.array([-sx * 1.0, -0.3, 0.1]) - f * np.dot((-sx * 1.0, -0.3, 0.1), f))
        arm(p, s, q, np.stack([x, y, np.cross(x, y)], 1), pole=(sx * 1.0, -0.7, -0.9))
        fingers(p, s, 38)


def c_cower(t, p):
    """Down in a ball, arms over the head."""
    w = 2 * math.pi * t / 1.6
    sh = math.sin(w * 4) * 0.4 + math.sin(w)
    p.move("pelvis", (0, -0.60, -0.06))
    p.turn("pelvis", x=26)
    p.spread(SP, x=46 + 1.2 * sh)
    p.turn("Head", x=16 + 1.5 * sh)
    leg(p, "l", (0.130, 0.110, 0.130), yaw=12, pitch=14, toe=-14, knee=(0.35, 0.3, 1))
    leg(p, "r", (-0.130, 0.125, 0.030), yaw=-12, pitch=30, toe=-30, knee=(-0.35, 0.3, 1))
    hd, G = p.at("Head"), p.G[p.i("Head")]
    for s, sx in (("l", 1), ("r", -1)):
        q = hd + G @ np.array([sx * 0.120, 0.225, -0.010])
        f = norm(G @ np.array([-sx * 0.75, 0.10, -0.60]))
        pl = norm(G @ np.array([0, -1.0, 0]))
        y = -norm(pl - f * pl.dot(f))
        arm(p, s, q, np.stack([f * sx, y, np.cross(f * sx, y)], 1), pole=G @ np.array([sx * 1.0, 0.1, 0.9]))
        fingers(p, s, 24)


def c_hit(t, p):
    k = keys({0: 0, 0.07: 1, 0.20: 0.8, 0.55: 0})(t)
    c_idle(0.0, p)
    p.move("pelvis", (-0.02 * k, -0.10 * k, -0.10 * k))
    p.spread(SP, x=26 * k, y=-18 * k, z=8 * k)
    p.turn("Head", x=14 * k, y=20 * k)
    leg(p, "l", (0.115, 0.086, 0.035), yaw=2)
    leg(p, "r", (-0.120, 0.086 + 0.05 * math.sin(math.pi * k), -0.075 - 0.12 * k), yaw=-16)


def r_call(t, p):
    """Off hand to the side of the mask, blade held low."""
    k = keys({0: 0, 0.3: 1, 2.0: 1, 2.4: 0})(t)
    prowl(p, 0.105 - 0.04 * k)
    p.spread(SP, x=-6 * k, z=3 * k)
    p.turn("Head", x=12 * k + 2.5 * math.sin(t * 7) * k, z=-8 * k, y=6 * k)
    for s in "lr":
        leg(p, s, R_FEET[s][0], yaw=R_FEET[s][1])
    blade(p, (-0.415, 0.985, 0.105), grip((0.10, -0.16, 0.97), (-0.20, -0.85, 0.35)))
    ear = p.at("Head") + p.G[p.i("Head")] @ np.array([0.150, 0.030, 0.045])
    q = np.array([0.300, 1.075, 0.330]) * (1 - k) + ear * k
    open_hand(p, q, norm(np.array([-0.25, 0.28, 0.93]) * (1 - k) + np.array([-0.15, 0.95, 0.10]) * k), norm(np.array([-0.72, -0.60, 0.10]) * (1 - k) + np.array([-1.0, -0.1, 0]) * k), 26, pole=(1, -0.9, 0.35 * k - 0.3))


# --- Turned: what stands up when the Infection wins ---------------------------------------------
# The weapon still hangs from the right hand, out of habit. Everything else has forgotten.

T_FEET = {"l": (np.array([0.150, 0.086, 0.130]), 16), "r": (np.array([-0.175, 0.086, -0.150]), -40)}
DRAG = (np.array([-0.345, 0.800, 0.115]), euler(66, -14, 0))       # muzzle trailing by the foot
CLAW = (np.array([0.265, 0.885, 0.300]), (-0.10, -0.62, 0.78), (-0.85, -0.42, -0.30))


def hunch(p, k=1.0):
    """Folded forward over a spine that no longer carries him, head cranked up to see."""
    p.move("pelvis", (0.01 * k, -0.105 * k, -0.03 * k))
    p.turn("pelvis", x=13 * k, y=-12 * k, z=-4 * k)
    p.spread(SP, x=37 * k, y=-9 * k, z=9 * k)
    p.turn("clavicle_l", z=-9 * k, y=-8 * k)
    p.turn("clavicle_r", z=13 * k)
    p.turn("neck_01", x=-14 * k)
    p.turn("Head", x=-25 * k, y=12 * k, z=13 * k)


def drag(p, d=(0, 0, 0), rot=np.eye(3)):
    """The weapon, let hang."""
    ch = p.at("spine_03")
    g = DRAG[0] + np.asarray(d, float) - (ch - np.array([0, 1.311, 0.007]))        # gun() rides the chest; this hangs from the arm
    gun(p, g + 0.75 * (ch - np.array([0, 1.10, 0.14])), rot @ DRAG[1], left=False, pole_r=(-1.0, -0.2, -0.9))


def claw(p, wrist, fwd=CLAW[1], palm=CLAW[2], curl=36, pole=(1.0, 0.1, -0.8)):
    open_hand(p, wrist, fwd, palm, curl, pole)


def t_idle(t, p):
    """Sways like something hung up, and twitches."""
    L = 4.4
    w = 2 * math.pi * t / L
    sw, br = math.sin(w), math.sin(3 * w + 0.6)
    tw = keys({0: 0, 1.50: 0, 1.56: 1, 1.64: -0.5, 1.72: 0.8, 1.86: 0, 3.30: 0, 3.36: -1, 3.46: 0.4, 3.60: 0}, L)(t)
    hunch(p)
    p.move("pelvis", (0.040 * sw, -0.012 * abs(sw), 0.016 * math.cos(w)))
    p.turn("pelvis", z=-3 * sw)
    p.spread(SP, x=3.0 * br, y=6 * sw + 5 * tw, z=6 * sw)
    p.turn("Head", x=-4 * br, y=keys({0: 0, 1.5: 4, 1.75: -30, 2.8: -24, 3.35: 14, 4.0: 6}, L)(t), z=-10 * sw + 16 * tw)
    for s in "lr":
        leg(p, s, T_FEET[s][0], yaw=T_FEET[s][1])
    drag(p, (0.03 * sw, 0.004 * br, 0.05 * math.cos(w - 0.5)), euler(4 * math.cos(w - 0.6)))
    claw(p, CLAW[0] + [0.03 * sw, 0.010 * br + 0.05 * max(0, tw), 0.03 * math.cos(w - 0.8)], curl=36 + 22 * tw)


def t_run(t, p):
    """A falling run: it leads with the head and the feet arrive in time, mostly."""
    u = t / RUN
    w = 2 * math.pi * u
    bob, sn = math.cos(2 * w + 0.9), math.sin(w)
    p.move("pelvis", (0.045 * sn, -0.115 - 0.036 * bob, 0.05))
    p.turn("pelvis", x=20, y=11 * sn, z=8 * sn)
    p.spread(SP, x=33 + 4 * bob, y=-20 * sn, z=6 - 11 * sn)
    p.turn("clavicle_r", z=10)
    p.turn("neck_01", x=-16)
    p.turn("Head", x=-30 - 5 * bob, y=9 * sn, z=12 + 9 * math.sin(w + 0.9))
    hip = p.at("pelvis")
    for s, off, lame in (("l", 0.0, 1.0), ("r", 0.5, 0.62)):       # the right leg drags
        sx = 1 if s == "l" else -1
        q = (u + off) % 1.0
        z = keys({0.0: 0.38, 0.16: 0.02, 0.32: -0.44, 0.44: -0.56, 0.66: -0.12, 0.86: 0.44}, 1.0)(q)
        y = keys({0.0: 0.100, 0.10: 0.086, 0.22: 0.100, 0.32: 0.180, 0.48: 0.420, 0.64: 0.380, 0.84: 0.190}, 1.0)(q)
        pt = keys({0.0: -10, 0.09: 0, 0.20: 12, 0.33: 50, 0.46: 74, 0.66: 36, 0.86: -8}, 1.0)(q)
        leg(p, s, (sx * 0.105, 0.086 + (y - 0.086) * lame, hip[2] + z * (0.55 + 0.45 * lame)), pitch=pt * lame, toe=-0.4 * max(0, pt * lame - 10), yaw=sx * (8 + 16 * (1 - lame)), knee=(sx * 0.30, 0.15, 1))
    drag(p, (-0.05, 0.03 * bob, -0.13 + 0.07 * sn), euler(-34 + 8 * sn, 0, -8))
    ch = p.at("spine_03")
    claw(p, ch + [0.170 - 0.05 * sn, -0.085 + 0.035 * bob, 0.430 + 0.060 * sn], (-0.15, 0.15 + 0.2 * bob, 0.96), (-0.25, -0.95, 0.10), 28 + 10 * bob, pole=(1.0, -0.5, -0.4))        # reaching the whole way


def t_attack(t, p):
    """Rears up and rakes down across with the free hand; it lands at 0.36 s."""
    wd = keys({0: 0, 0.20: 1, 0.27: 1, 0.38: 0, 1.0: 0})(t)
    h = keys({0: 0, 0.26: 0, 0.36: 0.85, 0.45: 1, 0.60: 0.92, 1.0: 0})(t)
    hunch(p)
    p.move("pelvis", (-0.02 * wd + 0.03 * h, 0.075 * wd - 0.075 * h, -0.09 * wd + 0.27 * h))
    p.turn("pelvis", y=30 * wd - 26 * h, x=-12 * wd + 9 * h)
    p.spread(SP, x=-34 * wd + 12 * h, y=38 * wd - 34 * h, z=-10 * wd + 6 * h)
    p.turn("Head", x=24 * wd - 12 * h, y=-46 * wd + 40 * h, z=-10 * wd)
    st = keys({0: 0, 0.16: 0, 0.26: 1, 0.34: 0, 0.66: 0, 0.80: 0.6, 0.92: 0, 1.0: 0})(t)
    go = keys({0: 0, 0.16: 0, 0.34: 1, 0.66: 1, 0.92: 0})(t)
    leg(p, "l", T_FEET["l"][0] + [0, 0.09 * st, 0.29 * go], yaw=16)
    leg(p, "r", T_FEET["r"][0] + [0, 0.05 * h, 0.07 * h], pitch=36 * h, toe=-36 * h, yaw=-40 + 20 * h)
    drag(p, np.array([-0.07, 0.09, -0.16]) * wd + np.array([-0.10, 0.07, -0.10]) * h, euler(-22 * wd - 30 * h))
    ch = p.at("spine_03")
    a = CLAW[0] - [0, 1.10, 0.14]
    q = keys({0: a, 0.20: [0.340, 0.330, -0.060], 0.27: [0.350, 0.360, -0.050], 0.32: [0.300, 0.230, 0.340], 0.36: [0.080, 0.000, 0.520], 0.42: [-0.170, -0.220, 0.400], 0.60: [-0.190, -0.300, 0.300], 1.0: a})(t)
    f = keys({0: CLAW[1], 0.20: [-0.10, 0.92, -0.35], 0.27: [-0.10, 0.85, 0.10], 0.36: [-0.35, 0.05, 0.93], 0.42: [-0.70, -0.62, 0.35], 0.60: [-0.60, -0.75, 0.25], 1.0: CLAW[1]})(t)
    pl = keys({0: CLAW[2], 0.20: [-0.20, 0.20, 0.96], 0.27: [-0.15, 0.00, 0.98], 0.36: [-0.70, -0.70, -0.10], 0.42: [-0.40, -0.10, -0.90], 0.60: [-0.50, 0.10, -0.85], 1.0: CLAW[2]})(t)
    claw(p, ch + q, f, pl, keys({0: 36, 0.2: 12, 0.34: 30, 0.42: 58, 0.6: 56, 1.0: 36})(t), pole=(1.0, -0.2 + 0.5 * wd, -0.5))


def t_hit(t, p):
    """It takes the round without minding much."""
    k = keys({0: 0, 0.06: 1, 0.18: 0.65, 0.55: 0})(t)
    late = keys({0: 0, 0.05: 0, 0.16: 1, 0.32: 0.3, 0.55: 0})(t)
    hunch(p)
    p.move("pelvis", (-0.02 * k, 0.02 * k, -0.10 * k))
    p.turn("pelvis", x=-8 * k, y=-12 * k)
    p.spread(SP, x=-24 * k + 8 * late, y=-28 * k + 8 * late, z=-12 * k)
    p.turn("Head", x=-14 * k + 18 * late, y=22 * late, z=-24 * k)
    leg(p, "l", T_FEET["l"][0], yaw=16, pitch=-8 * k)
    sp = keys({0: 0, 0.05: 0, 0.18: 1, 0.38: 1, 0.55: 0})(t)
    leg(p, "r", T_FEET["r"][0] + [-0.03 * sp, 0.05 * math.sin(math.pi * sp), -0.12 * sp], yaw=-40)
    drag(p, np.array([-0.08, 0.07, -0.05]) * k, euler(-16 * k))
    claw(p, CLAW[0] + np.array([0.10, 0.20, -0.04]) * k, curl=36 - 22 * k)


def t_call(t, p):
    """Head back, arms out: the Bloom calling through what is left of a throat."""
    k = keys({0: 0, 0.35: 1, 1.45: 1, 1.9: 0})(t)
    sh = math.sin(t * 38) * keys({0: 0, 0.35: 0, 0.5: 1, 1.35: 1, 1.5: 0, 1.9: 0})(t)
    hunch(p, 1 - 0.75 * k)
    p.spread(SP, x=-16 * k + 0.8 * sh, y=0.8 * sh)
    p.turn("Head", x=-24 * k + 1.5 * sh, z=1.5 * sh)
    for s in "lr":
        leg(p, s, T_FEET[s][0], yaw=T_FEET[s][1])
    drag(p, np.array([-0.16, 0.10, -0.03]) * k, euler(-14 * k, 0, -16 * k))
    claw(p, CLAW[0] * (1 - k) + np.array([0.500, 1.000, 0.080 + 0.004 * sh]) * k, norm(np.array(CLAW[1]) * (1 - k) + np.array([0.60, -0.45, 0.55]) * k), norm(np.array(CLAW[2]) * (1 - k) + np.array([0.05, 0.55, 0.80]) * k), 36 - 16 * k + 3 * sh)


def t_change(t, p):
    """The moment itself: it doubles him up, wrenches him straight, and lets him down as something else."""
    dbl = keys({0: 0, 0.22: 1, 0.52: 0.95, 0.72: 0, 1.7: 0})(t)
    arch = keys({0: 0, 0.52: 0, 0.74: 1, 1.10: 0.92, 1.36: 0, 1.7: 0})(t)
    h = keys({0: 0, 0.9: 0, 1.42: 1, 1.7: 1})(t)
    sh = math.sin(t * 52) * keys({0: 0, 0.2: 0.7, 0.6: 0.6, 0.8: 1, 1.1: 1, 1.35: 0, 1.7: 0})(t)
    hunch(p, h)
    p.move("pelvis", (0, -0.17 * dbl - 0.02 * arch, -0.09 * dbl + 0.06 * arch))
    p.turn("pelvis", x=20 * dbl - 10 * arch)
    p.spread(SP, x=54 * dbl - 40 * arch + 1.4 * sh, y=8 * dbl + 1.6 * sh, z=6 * arch)
    p.turn("neck_01", x=14 * dbl - 16 * arch)
    p.turn("Head", x=22 * dbl - 30 * arch * (1 - h) + 2 * sh, z=2.5 * sh, y=-10 * arch)
    e = h
    for s in "lr":
        a = FEET[s][0] * (1 - e) + T_FEET[s][0] * e
        lift = 0.05 * math.sin(math.pi * e) if s == "l" else 0.0
        leg(p, s, a + [0, lift + 0.035 * arch, 0], pitch=20 * arch, toe=-20 * arch, yaw=FEET[s][1] * (1 - e) + T_FEET[s][1] * e, knee=(0.35 if s == "l" else -0.35, 0.1, 1))
    drag(p, np.array([0.03, 0.03, 0.10]) * dbl + np.array([-0.17, 0.12, -0.12]) * arch, euler(-8 * dbl - 22 * arch, 0, -14 * arch))
    ch = p.at("spine_03")
    clutch = ch + p.G[p.i("spine_03")] @ np.array([0.02, -0.12, 0.225])
    out = ch + np.array([0.440, 0.020, -0.160])
    base = CLAW[0]
    q = base * (1 - max(dbl, arch)) + (clutch * dbl + out * arch) / max(dbl + arch, 1e-6) * max(dbl, arch)
    f = norm(np.array(CLAW[1]) * (1 - max(dbl, arch)) + np.array([-0.95, 0.10, 0.10]) * dbl + np.array([0.65, 0.55, -0.20]) * arch)
    pl = norm(np.array(CLAW[2]) * (1 - max(dbl, arch)) + np.array([0, -0.2, -1.0]) * dbl + np.array([0.05, 0.45, 0.90]) * arch)
    claw(p, q, f, pl, 36 + 26 * dbl - 24 * arch + 4 * sh, pole=(1.0, -0.4, -0.5))


def skeleton():
    return S.skeleton()


def clips(sk):
    head = {}
    return [Clip("Soldier_Idle", sk, 4.8, idle, loop=True), Clip("Soldier_Run", sk, 0.5667, run, loop=True), Clip("Soldier_Aim", sk, 3.0, aim, loop=True),
            Clip("Soldier_Crouch", sk, 3.6, crouch, loop=True), Clip("Soldier_Hit", sk, 0.55, hit), Clip("Soldier_Butt", sk, 0.85, butt), Clip("Soldier_Throw", sk, 1.1, throw),
            Clip("Soldier_Call", sk, 2.4, call), Clip("Soldier_Reload", sk, 1.42, reload), Clip("Soldier_Death", sk, 1.9, death), Clip("Soldier_Blown", sk, 1.6, blown),
            Clip("Reaper_Idle", sk, 3.6, r_idle, loop=True), Clip("Reaper_Run", sk, 0.5667, r_run, loop=True), Clip("Reaper_Aim", sk, 3.0, r_aim, loop=True),
            Clip("Reaper_Cleave", sk, 0.95, r_cleave), Clip("Reaper_Hit", sk, 0.55, r_hit), Clip("Reaper_Throw", sk, 1.1, r_throw),
            Clip("Civilian_Idle", sk, 4.2, c_idle, loop=True), Clip("Civilian_Run", sk, 0.5667, c_run, loop=True), Clip("Civilian_Cower", sk, 1.6, c_cower, loop=True), Clip("Civilian_Hit", sk, 0.55, c_hit), Clip("Reaper_Call", sk, 2.4, r_call),
            Clip("Turned_Idle", sk, 4.4, t_idle, loop=True), Clip("Turned_Run", sk, 0.5667, t_run, loop=True), Clip("Turned_Attack", sk, 1.0, t_attack), Clip("Turned_Hit", sk, 0.55, t_hit),
            Clip("Turned_Call", sk, 1.9, t_call), Clip("Turned_Change", sk, 1.7, t_change)]


def parts():
    return []
