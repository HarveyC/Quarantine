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
        arm(p, "r", rh, euler(0, 0, 0) @ euler(0, 30, 172 * bk), pole=(-0.6, 0.3 * bk - 0.7 * (1 - bk), -0.6))
        arm(p, "l", lh, euler(0, 40, -172 * bk), pole=(0.8, 0.3 * bk - 0.7 * (1 - bk), -0.2))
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
            arm(p, s, q, euler(0, sx * 30, -sx * 172 * land), pole=(sx * 0.7, -0.4 + 0.7 * land, -0.5))
            fingers(p, s, 34)


def skeleton():
    return S.skeleton()


def clips(sk):
    head = {}
    return [Clip("Soldier_Idle", sk, 4.8, idle, loop=True), Clip("Soldier_Run", sk, 0.5667, run, loop=True), Clip("Soldier_Aim", sk, 3.0, aim, loop=True),
            Clip("Soldier_Crouch", sk, 3.6, crouch, loop=True), Clip("Soldier_Hit", sk, 0.55, hit), Clip("Soldier_Butt", sk, 0.85, butt), Clip("Soldier_Throw", sk, 1.1, throw),
            Clip("Soldier_Call", sk, 2.4, call), Clip("Soldier_Reload", sk, 1.42, reload), Clip("Soldier_Death", sk, 1.9, death), Clip("Soldier_Blown", sk, 1.6, blown)]


def parts():
    return []
