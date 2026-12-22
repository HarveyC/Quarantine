"""The squad: shared body, clothes and hard gear for the Carriers, on the skeleton the Universal
Animation Library uses (so grafts, gear and mutations hang where they always did).

Every soldier is part machine: a sealed mask, and a regulator on the back whose core burns in the
player's colour. T-pose rest, palms down."""
import math
import os

import numpy as np

import paint as M
from build import Part, Skeleton
from sdf import (Ball, Box, Cone, Cut, F, Half, Mirror, Plate, Ring, Rod, Union, euler, fbm, frame, noise, norm, rect, ridge, smooth,
                 tube)

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
SKEL = os.path.join(ROOT, "tools", "sculpt", "soldier_skeleton.json")

SHO, ELB, WRI = np.array([0.212, 1.455, -0.065]), np.array([0.463, 1.455, -0.073]), np.array([0.706, 1.456, -0.065])
HIP, KNE, ANK, BAL = np.array([0.114, 0.971, -0.036]), np.array([0.114, 0.542, -0.036]), np.array([0.114, 0.086, -0.088]), np.array([0.114, 0.015, 0.055])
HEAD = np.array([0, 1.715, 0.0])
FINGERS = {"index": 0, "middle": 1, "ring": 2, "pinky": 3}
LEG = ["pelvis", "thigh_l", "calf_l", "foot_l", "thigh_r", "calf_r", "foot_r"]
SPINE = ["pelvis", "spine_01", "spine_02", "spine_03", "neck_01"]


def skeleton():
    """Rest pose saved from the original rig (soldier_skeleton.json), plus the weapon sockets."""
    import json
    js = json.load(open(SKEL))
    sk = Skeleton()
    for n, p, m in js:
        sk.names.append(n)
        sk.parent.append(p)
        sk.rest.append(np.array(m))
        sk.tail.append(None)
    sk.add("gun", "spine_03", (-0.12, 1.37, 0.27))
    sk.add("support", "gun", (-0.12, 1.37, 0.47))
    sk.add("muzzle", "gun", (-0.12, 1.43, 0.86))
    return sk


# --- cloth ---------------------------------------------------------------------------------

def creases(P, at, reach, n=2, amp=0.007, axis=1, off=0.0):
    """Bunched rings of cloth round a joint."""
    q = P - F(at)
    r = np.abs(q[:, axis])
    w = q[:, axis] * (n * 2 * math.pi / reach) + noise(P, 9, off=off) * 6
    return np.sin(w) * amp * smooth(reach, reach * 0.15, r)


def drape(P, f=9, s=(1, 0.45, 1), amp=0.010, off=0.0):
    """Long soft folds."""
    return (ridge(P, f, 2, s=s, off=off) ** 2 - 0.35) * amp


def trousers():
    k = [Ball((0, 0.955, -0.040), (0.168, 0.112, 0.118)), (Cone((0, 0.98, -0.03), (0, 1.05, -0.018), 0.138, 0.122, (1.08, 0.80)), 0.05)]
    for s in (1, -1):
        m = np.array([s, 1, 1])
        h, kn, an = HIP * m, KNE * m, ANK * m
        k += [(Cone(h + [s * 0.012, -0.03, 0.002], kn + [s * 0.004, 0.06, 0.004], 0.100, 0.076, (0.98, 1.05)), 0.03)]
        k += [(Ball(h + [-s * 0.028, -0.06, -0.075], (0.085, 0.10, 0.075)), 0.04)]
        k += [(Cone(kn + [0, 0.06, 0.004], kn + [0, -0.10, -0.012], 0.074, 0.073, (1, 1.04)), 0.03)]
        k += [(Cone(kn + [0, -0.10, -0.014], an + [0, 0.17, 0.0], 0.074, 0.074), 0.03)]        # bloused over the boot
        k += [(Box(h + [s * 0.108, -0.22, -0.012], (0.036, 0.17, 0.13), 0.012, euler(0, 0, s * 4)), 0.012)]     # cargo pocket
        k += [(Box(h + [s * 0.120, -0.152, -0.012], (0.034, 0.045, 0.142), 0.008, euler(0, 0, s * 4)), 0.004)]
    base = Union(k, 0.03)

    def f(P):
        Q = P.copy()
        Q[:, 0] = np.abs(Q[:, 0])
        side = np.where(P[:, 0] > 0, 0.0, 5.0).astype(F)
        a = creases(Q, KNE + [0, -0.01, 0], 0.13, 2.2, 0.0065, off=1) + creases(Q, ANK + [0, 0.20, 0], 0.09, 1.6, 0.0085, off=3)
        a += creases(Q, HIP + [0, -0.03, 0], 0.09, 1.3, 0.005, off=2)
        return a + drape(P + side[:, None] * F(1.7), 8, (1, 0.4, 1), 0.012)
    return base.disp(f, 0.02)


def jacket():
    k = [Ball((0, 1.33, -0.012), (0.154, 0.195, 0.102)), (Cone((0, 1.10, -0.010), (0, 1.26, -0.004), 0.124, 0.132, (1.08, 0.76)), 0.05)]
    k += [(Ball((0, 1.062, -0.016), (0.166, 0.046, 0.126)), 0.02)]      # hem, bloused over the belt
    k += [(Cone((-0.15, 1.468, -0.045), (0.15, 1.468, -0.045), 0.070, 0.070, (1, 0.9)), 0.05), (Cone((0, 1.47, -0.03), (0, 1.55, -0.03), 0.078, 0.066), 0.04)]

    def f(P):
        return drape(P, 8, (1, 0.6, 1), 0.010, 4) + creases(P, (0, 1.10, 0), 0.09, 1.7, 0.006, off=6)
    return Union(k, 0.04).disp(f, 0.016)


def sleeve():
    k = [Cone(SHO + [-0.045, 0.0, 0.0], ELB, 0.074, 0.055), (Ball(SHO + [0.0, 0.002, 0], (0.080, 0.080, 0.082)), 0.03), (Ball(ELB + [0.0, -0.003, -0.008], 0.056), 0.02),
         (Cone(ELB, WRI + [-0.028, 0, 0], 0.057, 0.046), 0.02), (Cone(WRI + [-0.045, 0, 0], WRI + [-0.022, 0, 0], 0.045, 0.045), 0.008)]

    def f(P):
        return creases(P, ELB, 0.10, 2.3, 0.0065, 0, 2) + creases(P, SHO + [0.06, 0, 0], 0.07, 1.2, 0.005, 0, 5) + drape(P, 9, (0.45, 1, 1), 0.010, 9)
    return Union(k, 0.03).disp(f, 0.018)


def weave(P):
    return (fbm(P, 210, 2) - 0.5) * 0.0010 + ridge(P, 40, 2, off=6) ** 6 * 0.0010


def uniform(tone="7c7c7c", camo=True):
    return M.cloth(tone, team=1.0, var=0.34, camo=[((0.62, 0.66, 0.6), 7.3, 0.54), ((1.22, 1.2, 1.14), -2.1, 0.60)] if camo else None, dust=0.45, top=0.55, fade="a8a69a")


# --- hands and feet -------------------------------------------------------------------------

def finger_pts(sk, nm):
    ks = ["%s_0%d_l" % (nm, i) for i in (1, 2, 3)] + ["%s_04_leaf_l" % nm]
    return [sk.pos(b) for b in ks]


def glove(sk):
    k = [Cone(WRI + [-0.030, 0, 0], WRI + [0.02, 0, 0], 0.037, 0.034, (1.05, 0.9), (0, 0, 1))]
    k += [(Box(WRI + [0.062, -0.004, -0.002], (0.105, 0.036, 0.088), 0.017), 0.02)]
    k += [(Ball(WRI + [0.045, -0.014, 0.034], (0.036, 0.020, 0.022), euler(0, -35, 0)), 0.018)]
    for i, nm in enumerate(FINGERS):
        p = finger_pts(sk, nm)
        r = [0.0135, 0.0138, 0.013, 0.0118][i]
        k += [(Cone(p[0] - [0.02, 0, 0], p[1], r * 1.06, r), 0.006), (Cone(p[1], p[2], r, r * 0.94), 0.003), (Cone(p[2], p[3] - [0.004, 0, 0], r * 0.96, r * 0.80), 0.003)]
        for q in (p[1], p[2]):
            k += [(Ball(q + [0, 0.002, 0], r * 1.10), 0.003)]
    t = finger_pts(sk, "thumb")
    k += [(Cone(WRI + [0.02, -0.010, 0.018], t[0], 0.017, 0.017), 0.015), (Cone(t[0], t[1], 0.0165, 0.0145), 0.006), (Cone(t[1], t[2], 0.0145, 0.0135), 0.003), (Cone(t[2], t[3], 0.0135, 0.011), 0.003)]
    return Union(k, 0.012)


def glove_armour(sk):
    k = [Plate([(-0.036, -0.032), (0.038, -0.036), (0.046, 0.0), (0.038, 0.034), (-0.036, 0.030)], 0.009, WRI + [0.058, 0.019, -0.002], euler(-90), e=0.003, rc=0.004, bend_y=0.07)]
    for nm in FINGERS:
        p = finger_pts(sk, nm)
        k.append(Box((p[0] + p[1]) / 2 + [0.004, 0.0135, 0], (0.026, 0.006, 0.017), 0.0025))
    return Union(k)


def boot():
    a = ANK
    toe = BAL + [0, 0, 0.0]
    k = [Cone(a + [0, 0.15, 0.006], a + [0, 0.02, 0.0], 0.060, 0.050, (0.95, 1.06)), (Ball(a + [0, -0.03, -0.012], (0.045, 0.045, 0.058)), 0.03)]
    k += [(Cone(a + [0, -0.018, 0.02], toe + [0.004, 0.034, 0.030], 0.046, 0.040, (1.0, 0.95)), 0.03), (Ball(toe + [0.003, 0.030, 0.045], (0.046, 0.034, 0.052)), 0.02)]
    k += [(Ring(a + [0, 0.150, 0.006], (0, 1, 0), 0.052, 0.012, squash=(0.95, 1.06)), 0.006)]
    return Union(k, 0.02).cut(Half((0, 0.020, 0), (0, 1, 0)))


def boot_hard():
    a, t = ANK, BAL
    sole = [(-0.040, -0.150), (0.040, -0.150), (0.047, -0.06), (0.054, 0.045), (0.045, 0.084), (0.018, 0.106), (-0.018, 0.102), (-0.043, 0.074), (-0.050, 0.03), (-0.043, -0.06)]
    s = Plate([(x, -z) for x, z in sole], 0.026, t + [0.003, -0.001, 0.0], euler(-90), e=0.004, rc=0.002)
    for i in range(9):      # tread, cut only into the underside so the edge stays a clean welt
        s = s.cut(Box(t + [0.003, -0.017, -0.130 + i * 0.028], (0.084, 0.010, 0.009), 0.001))
    k = [s, Ball(t + [0.003, 0.028, 0.050], (0.050, 0.036, 0.055)).both(Half(t + [0, 0, 0.052], (0, -0.35, -1))).both(Half((0, 0.012, 0), (0, -1, 0)))]        # toe cap
    k += [Ball(a + [0, -0.03, -0.012], (0.050, 0.05, 0.064)).both(Half(a + [0, 0, -0.030], (0, 0.2, 1))).both(Half(a + [0, 0.004, 0], (0, 1, 0))).both(Half((0, 0.012, 0), (0, -1, 0)))]   # heel cup
    for i in range(3):      # straps over the instep and shaft
        y = [0.020, 0.066, 0.112][i]
        k.append(Ring(a + [0, y, [0.012, 0.004, 0.004][i]], norm((0, 1, [0.5, 0.1, 0.0][i])), 0.0535, 0.0045, 2.2, (0.98, [1.16, 1.06, 1.06][i])))
        k.append(Box(a + [0.0535, y - 0.004, 0.012], (0.010, 0.024, 0.026), 0.003))
    return Union(k)


# --- hard gear ------------------------------------------------------------------------------

def kneepad():
    c = KNE + [0, 0.012, 0.098]
    k = [Plate([(-0.034, -0.076), (0.034, -0.076), (0.054, -0.030), (0.056, 0.036), (0.036, 0.074), (-0.036, 0.074), (-0.056, 0.036), (-0.054, -0.030)], 0.016, c, None, e=0.004, bend_x=0.075, bend_y=0.16, ch=0.008)]
    k += [Plate([(-0.022, -0.030), (0.022, -0.030), (0.034, 0.010), (0.020, 0.040), (-0.020, 0.040), (-0.034, 0.010)], 0.012, c + [0, 0.002, 0.011], None, e=0.003, bend_x=0.07, bend_y=0.16, ch=0.005)]
    return Union(k)


def knee_straps():
    return Union([Ring(KNE + [0, 0.052, 0.002], (0, 1, 0), 0.084, 0.0035, 3.2, (1.0, 1.05)), Ring(KNE + [0, -0.046, -0.006], (0, 1, 0), 0.082, 0.0035, 3.2, (1.0, 1.05))])


def greave():
    c = KNE + [0, -0.185, 0.079]
    return Union([Plate([(-0.030, -0.085), (0.030, -0.085), (0.046, 0.055), (0.030, 0.085), (-0.030, 0.085), (-0.046, 0.055)], 0.012, c, euler(4), e=0.003, bend_x=0.062, ch=0.005)])


def pauldron():
    """Layered shoulder plate; the outer one carries the player's colour."""
    c = SHO + [0.020, 0.062, 0.0]
    R = euler(0, 90, 0) @ euler(0, 0, 0)
    top = euler(-90) @ euler(0, 0, 0)
    out = Plate([(-0.070, -0.075), (0.052, -0.066), (0.068, -0.030), (0.068, 0.034), (0.050, 0.066), (-0.070, 0.075)], 0.013, c + [0.012, 0.022, 0.0], euler(0, 0, -16) @ top, e=0.0035, bend_y=0.082, ch=0.007)
    return out


def pauldron_low():
    c = SHO + [0.088, 0.058, 0.0]
    top = euler(-90)
    k = [Plate([(-0.040, -0.064), (0.040, -0.052), (0.052, 0.0), (0.040, 0.052), (-0.040, 0.064)], 0.010, c, euler(0, 0, -7) @ top, e=0.003, bend_y=0.080, ch=0.005)]
    k += [Rod(SHO + [0.0, 0.09, -0.052], SHO + [0.0, 0.098, -0.052], 0.008, 0.001), Rod(SHO + [0.0, 0.09, 0.052], SHO + [0.0, 0.098, 0.052], 0.008, 0.001)]
    return Union(k)


def bracer():
    a = ELB + (WRI - ELB) * 0.5
    top = euler(-90)
    k = [Plate([(-0.078, -0.036), (0.066, -0.030), (0.080, 0.0), (0.066, 0.030), (-0.078, 0.036), (-0.066, 0.0)], 0.013, a + [0.006, 0.054, 0], euler(0, 0, -3) @ top, e=0.003, bend_y=0.052, ch=0.006)]
    k += [Ring(a + [-0.045, 0, 0], (1, 0, 0), 0.0545, 0.0035, 2.6), Ring(a + [0.050, 0, 0], (1, 0, 0), 0.0485, 0.0035, 2.6)]
    return Union(k)


def elbowpad():
    c = ELB + [0.0, 0.0, -0.074]
    return Plate([(-0.044, -0.030), (0.040, -0.030), (0.052, 0.0), (0.040, 0.030), (-0.044, 0.030), (-0.054, 0.0)], 0.014, c, euler(0, 180), e=0.004, bend_x=0.11, bend_y=0.055, ch=0.006)


def carrier_soft():
    """The vest itself: a padded shell round the chest with a cummerbund and shoulder yokes."""
    body = Union([Ball((0, 1.33, -0.012), (0.184, 0.215, 0.136)), (Cone((0, 1.12, -0.010), (0, 1.28, -0.004), 0.148, 0.160, (1.08, 0.80)), 0.05)], 0.04)
    v = body.both(Box((0, 1.285, -0.01), (0.60, 0.31, 0.5), 0.02), 0.02)
    for s in (1, -1):       # arm holes
        v = v.cut(Ball((s * 0.215, 1.44, -0.05), (0.095, 0.125, 0.105)), 0.02)
    k = [v]
    for s in (1, -1):
        k += [(tube([(s * 0.090, 1.40, 0.108), (s * 0.106, 1.500, 0.050), (s * 0.108, 1.535, -0.030), (s * 0.100, 1.500, -0.112), (s * 0.090, 1.40, -0.135)], 0.030, flat=(1.0, 0.42), z=(0, 0, 1), k=0.02, n=10), 0.012)]
    return Union(k, 0.01)


FRONT = [(0.0, -0.150), (0.088, -0.150), (0.112, -0.115), (0.118, 0.015), (0.082, 0.118), (0.0, 0.118)]


def plate_front():
    """Breastplate: a keeled main plate, a raised collar guard."""
    k = [Plate(FRONT, 0.022, (0, 1.325, 0.138), euler(-7), e=0.004, bend_x=0.22, ch=0.010, sym=True)]
    k += [Plate([(0.0, -0.030), (0.060, -0.034), (0.074, 0.010), (0.056, 0.034), (0.0, 0.026)], 0.016, (0, 1.405, 0.143), euler(-13), e=0.003, bend_x=0.20, ch=0.007, sym=True)]
    p = Union(k)
    return p.cut(Box((0, 1.345, 0.166), (0.150, 0.006, 0.02), 0.001, euler(-7)))


def plate_back():
    return Union([Plate([(0.0, -0.160), (0.085, -0.160), (0.115, -0.12), (0.115, 0.05), (0.080, 0.128), (0.0, 0.128)], 0.020, (0, 1.330, -0.147), euler(5, 180), e=0.004, bend_x=0.24, ch=0.008, sym=True)])


def gorget():
    """Stiff collar that guards the neck."""
    r = Ring((0, 1.535, -0.022), norm((0, 1, 0.22)), 0.098, 0.012, 2.6, (1.05, 0.98))
    return r.cut(Box((0, 1.55, 0.11), (0.085, 0.12, 0.09), 0.02), 0.008)


def pouches():
    k = []
    for i in (-1, 0, 1):       # three magazine pouches under the plate, flaps strapped down
        R = euler(0, i * 17)
        c = np.array([i * 0.074, 1.150, 0.166 - abs(i) * 0.011])
        k += [Box(c, (0.060, 0.105, 0.036), 0.007, R), Box(c + R @ np.array([0, 0.038, 0.004]), (0.065, 0.042, 0.038), 0.006, R), Box(c + R @ np.array([0, 0.012, 0.022]), (0.020, 0.044, 0.008), 0.002, R)]
    R = euler(0, 62)
    c = np.array([0.150, 1.145, 0.075])      # utility pouch
    k += [Box(c, (0.090, 0.095, 0.042), 0.010, R), Box(c + R @ np.array([0, 0.030, 0.004]), (0.094, 0.042, 0.044), 0.008, R)]
    R = euler(0, -62)
    c = np.array([-0.150, 1.150, 0.075])     # medkit
    k += [Box(c, (0.090, 0.100, 0.040), 0.010, R)]
    return Union(k, 0.002)


def radio():
    c = np.array([0.092, 1.350, 0.158])
    R = euler(-6, 20)
    return Union([Box(c, (0.046, 0.090, 0.026), 0.004, R), Rod(c + [-0.012, 0.045, 0], c + [-0.012, 0.062, 0], 0.006), Box(c + R @ np.array([0, -0.012, 0.014]), (0.030, 0.034, 0.004), 0.001, R)])


def straps():
    """Webbing rows on the vest and the harness buckles."""
    body = carrier_soft()
    k = []
    for y in (1.175, 1.215, 1.255):
        k.append(body.shell(0.0, 0.0055).both(Box((0, y, 0), (0.5, 0.022, 0.5), 0.001)))
    for s in (1, -1):
        k += [Box((s * 0.092, 1.435, 0.118), (0.040, 0.030, 0.014), 0.003, euler(-32)), Box((s * 0.108, 1.532, -0.004), (0.046, 0.012, 0.050), 0.003)]
    return Union(k)


def belt():
    k = [Ring((0, 1.008, -0.028), (0, 1, 0), 0.153, 0.010, 2.4, (1.17, 0.93)), Box((0, 1.008, 0.122), (0.060, 0.046, 0.020), 0.004)]
    for x, z, a, w in ((0.150, 0.018, 68, 0.068), (0.128, -0.100, 130, 0.085), (-0.128, -0.100, -130, 0.085)):
        R = euler(0, a)
        c = np.array([x, 0.985, z])
        k += [Box(c, (w, 0.095, 0.050), 0.009, R), Box(c + R @ np.array([0, 0.030, 0.004]), (w + 0.004, 0.040, 0.052), 0.007, R)]
    return Union(k)


def holster():
    h = HIP * [-1, 1, 1]
    R = euler(0, 0, -5)
    c = h + [-0.112, -0.165, 0.010]
    return Union([Box(c, (0.040, 0.165, 0.082), 0.010, R), Box(c + [-0.004, 0.082, 0.004], (0.030, 0.060, 0.036), 0.006, R @ euler(-14)),
                  Ring(h + [-0.012, -0.135, 0.0], (0, 1, 0), 0.098, 0.004, 3.0, (0.98, 1.05)), Ring(h + [-0.012, -0.215, 0.0], (0, 1, 0), 0.093, 0.004, 3.0, (0.98, 1.05)),
                  Cone(h + [-0.10, -0.09, 0], (-0.150, 1.01, 0.0), 0.012, 0.012, (1, 0.4), (1, 0, 0))])


PACK = np.array([0, 1.345, -0.225])


def regulator():
    """The machine on their back that keeps a Carrier alive: a housing round a lit core, twin
    tanks, cooling fins."""
    c = PACK
    k = [Box(c + [0, 0.0, 0.0], (0.205, 0.250, 0.110), 0.010, ch=0.024), Box(c + [0, 0.135, 0.012], (0.130, 0.040, 0.075), 0.006, ch=0.010)]
    k += [Box(c + [0, -0.115, -0.020], (0.150, 0.060, 0.090), 0.006, ch=0.012)]
    h = Union(k, 0.003)
    h = h.cut(Rod(c + [0, 0.012, -0.10], c + [0, 0.012, -0.030], 0.050), 0.003)            # the core's well
    for i in range(5):
        h = h.cut(Box(c + [0, -0.088 - i * 0.013, -0.066], (0.120, 0.006, 0.025), 0.001))
    k = [h, Ring(c + [0, 0.012, -0.056], (0, 0, 1), 0.052, 0.006)]
    for s in (1, -1):
        k += [Rod(c + [s * 0.122, -0.115, 0.010], c + [s * 0.122, 0.085, 0.010], 0.034, 0.012), Rod(c + [s * 0.122, 0.085, 0.010], c + [s * 0.122, 0.112, 0.010], 0.014, 0.003)]
        k += [Ring(c + [s * 0.122, 0.045, 0.010], (0, 1, 0), 0.034, 0.003, 2.0), Ring(c + [s * 0.122, -0.075, 0.010], (0, 1, 0), 0.034, 0.003, 2.0)]
    for i in range(3):          # bars over the core
        k.append(Box(c + [(i - 1) * 0.027, 0.012, -0.056], (0.0055, 0.098, 0.008), 0.001))
    return Union(k)


def core():
    c = PACK
    return Union([Rod(c + [0, 0.012, -0.046], c + [0, 0.012, -0.030], 0.046, 0.004), Box(c + [0, 0.158, 0.012], (0.070, 0.008, 0.020), 0.002)])


def hoses():
    k = []
    for s in (1, -1):       # tank to mask
        k.append(tube([PACK + [s * 0.122, 0.11, 0.010], (s * 0.150, 1.555, -0.165), (s * 0.128, 1.605, -0.060), (s * 0.098, 1.600, 0.040), (s * 0.052, 1.628, 0.098)], 0.0125, n=18))
    t = Union(k)
    return t.disp(lambda P: (np.sin(P[:, 1] * 420 + P[:, 2] * 420) * 0.0016).astype(F), 0.002)


def antenna():
    a = PACK + [0.088, 0.12, 0.0]
    return Union([Rod(a, a + [0, 0.050, 0], 0.008), tube([a + [0, 0.04, 0], a + [0.004, 0.20, -0.012], a + [0.014, 0.36, -0.045]], 0.0034, 0.0022, n=8)])


# --- head ------------------------------------------------------------------------------------

def helmet_shape(g=0.0):
    return Union([Ball(HEAD + [0, 0.028, -0.008], (0.113 + g, 0.122 + g, 0.138 + g)), (Ball(HEAD + [0, 0.0, -0.055], (0.103 + g, 0.105 + g, 0.088 + g)), 0.04)], 0.03)


def helmet():
    """Shell with a hard brow, cut high at the ear, flared at the nape."""
    s = helmet_shape()
    s = s.both(Half(HEAD + [0, 0.022, 0.05], norm((0, -1, 0.22))), 0.004) if False else s
    low = Union([Box(HEAD + [0, -0.115, 0.055], (0.5, 0.26, 0.27), 0.02), Box(HEAD + [0, -0.150, -0.09], (0.5, 0.18, 0.4), 0.02)], 0.02)
    s = s.cut(low, 0.006)
    # brow: a short stiff peak
    brow = helmet_shape(0.010).both(Box(HEAD + [0, 0.034, 0.105], (0.30, 0.030, 0.16), 0.004, euler(10)), 0.003)
    k = [s, (brow, 0.004)]
    k += [(helmet_shape(0.007).both(Box(HEAD + [0, -0.030, -0.12], (0.30, 0.030, 0.12), 0.004), 0.003), 0.004)]                       # nape band
    k += [(helmet_shape(0.006).both(Box(HEAD + [0, 0.13, -0.01], (0.052, 0.30, 0.30), 0.006), 0.003).both(Half(HEAD + [0, 0.055, 0], (0, -1, 0))), 0.0)]   # crest
    return Union(k)


def helmet_fittings():
    k = [Box(HEAD + [0, 0.078, 0.127], (0.040, 0.046, 0.016), 0.003, euler(-26)), Box(HEAD + [0, 0.078, 0.136], (0.022, 0.028, 0.012), 0.002, euler(-26))]
    for s in (1, -1):
        c = HEAD + [s * 0.113, -0.006, -0.018]
        k += [Rod(c - [s * 0.018, 0, 0], c + [s * 0.012, 0, 0], 0.041, 0.006), Rod(c + [s * 0.010, 0, 0], c + [s * 0.018, 0, 0], 0.027, 0.003)]       # ear cups
        k += [Box(HEAD + [s * 0.111, 0.052, 0.0], (0.010, 0.018, 0.120), 0.002, euler(0, 0, s * 12))]                                            # rails
        for i in range(5):
            k += [Box(HEAD + [s * 0.116, 0.052, -0.045 + i * 0.022], (0.008, 0.020, 0.010), 0.001, euler(0, 0, s * 12))]
    k += [Box(HEAD + [0, 0.040, -0.150], (0.070, 0.050, 0.022), 0.005, euler(8))]
    return Union(k)


def mask():
    """Sealed faceplate: angular cheeks, a snout with a valve, two filter mounts."""
    k = [Ball(HEAD + [0, -0.038, 0.022], (0.083, 0.098, 0.100))]
    k += [(Cone(HEAD + [0, -0.052, 0.075], HEAD + [0, -0.066, 0.118], 0.050, 0.034, (1.05, 1.0)), 0.02)]
    k += [(Box(HEAD + [0, -0.100, 0.050], (0.092, 0.044, 0.110), 0.014), 0.025)]
    for s in (1, -1):
        k += [(Cone(HEAD + [s * 0.040, -0.062, 0.085], HEAD + [s * 0.066, -0.076, 0.108], 0.027, 0.026), 0.008)]
        k += [(Cone(HEAD + [s * 0.074, -0.020, 0.035], HEAD + [s * 0.055, -0.052, 0.080], 0.016, 0.014), 0.012)]
    m = Union(k, 0.02)
    m = m.cut(VISOR_WELL(), 0.004)
    m = m.cut(Box(HEAD + [0, -0.018, 0.128], (0.014, 0.05, 0.02), 0.002, euler(-12)), 0.004)
    return m


VIS = [(0.0, -0.016), (0.022, -0.022), (0.074, -0.014), (0.084, 0.012), (0.066, 0.024), (0.0, 0.020)]


def VISOR_WELL():
    return Plate([(x * 1.06, y * 1.28) for x, y in VIS], 0.05, HEAD + [0, 0.002, 0.118], euler(4), e=0.003, bend_x=0.090, sym=True)


def visor():
    return Plate(VIS, 0.016, HEAD + [0, 0.002, 0.109], euler(4), e=0.004, bend_x=0.090, sym=True)


def filters():
    k = [Rod(HEAD + [0, -0.066, 0.112], HEAD + [0, -0.070, 0.136], 0.023, 0.004), Ring(HEAD + [0, -0.070, 0.136], (0, 0, 1), 0.015, 0.0025)]
    for s in (1, -1):
        a, d = HEAD + [s * 0.060, -0.073, 0.103], norm((s * 0.78, -0.28, 0.62))
        k += [Rod(a, a + d * 0.040, 0.030, 0.005), Ring(a + d * 0.012, d, 0.030, 0.0028), Ring(a + d * 0.030, d, 0.030, 0.0028), Rod(a + d * 0.036, a + d * 0.046, 0.020, 0.002)]
    return Union(k)


def neck():
    k = [Cone((0, 1.50, -0.035), (0, 1.66, -0.012), 0.068, 0.066)]
    return Union(k).disp(lambda P: creases(P, (0, 1.57, 0), 0.10, 2.4, 0.004, off=8), 0.006)


# --- infection -----------------------------------------------------------------------------------

def tumour(pts, r, seed=0):
    """Bloom tissue breaking out along `pts`."""
    pts = [np.asarray(p, float) for p in pts]
    k = [tube(pts, r, k=0.012, n=6)]
    rng = np.random.default_rng(seed)
    for i in range(7):
        q = pts[rng.integers(len(pts))] + rng.normal(size=3) * np.mean(r) * 0.8
        k.append((Ball(q, np.mean(r) * rng.uniform(0.45, 0.85)), 0.010))
    return Union(k, 0.012).disp(lambda P: (fbm(P, 60, 2) - 0.4) * 0.008, 0.006)


def spikes(at, dirs, L, r):
    at = np.asarray(at, float)
    k = []
    for i, d in enumerate(dirs):
        d = norm(d)
        l = L * (1 - 0.13 * (i % 3))
        p = at + d * 0.008 + np.cross(d, (0, 1, 0.3)) * 0.012 * (i - len(dirs) / 2)
        k.append(Rod(p, p + d * l * 0.6, r, 0.0006, r * 0.8, sides=5) | Rod(p + d * l * 0.58, p + d * l, r * 0.82, 0.0004, 0.0008, sides=5))
    return Union(k)


def infection_parts():
    """Meshes the game shows per infection tier (grow1_* Symptomatic ... grow3_* Turned)."""
    R = [-1, 1, 1]
    gr, cr = M.growth("3a5a50", glow=0.45), M.crystal(0.8)
    o = dict(ao=False, hide=False, uv=0.7)
    fa = (ELB + (WRI - ELB) * 0.55) * R
    return [
        Part("g1a", tumour([fa + [0.05, 0.030, 0.035], fa + [0, 0.036, 0.045], fa + [-0.06, 0.028, 0.035]], [0.012, 0.018, 0.012], 1), gr, "lowerarm_r", 0.004, 420, mesh="grow1_arm", **o),
        Part("g1b", tumour([(0.055, 1.56, 0.035), (0.080, 1.555, -0.01)], [0.016, 0.018], 2), gr, "spine_03", 0.004, 360, mesh="grow1_neck", **o),
        Part("g2a", tumour([SHO * R + [0.05, 0.085, 0.02], SHO * R + [0.0, 0.095, -0.03], SHO * R + [-0.05, 0.07, -0.04]], [0.024, 0.034, 0.022], 3), gr, "spine_03", 0.0045, 620, mesh="grow2_shoulder", **o),
        Part("g2b", spikes(SHO * R + [0.0, 0.105, -0.03], [(-0.5, 1, -0.3), (0.1, 1, -0.6), (-0.8, 0.7, 0.2), (0.3, 1, 0.1)], 0.13, 0.013), cr, "spine_03", 0.003, 260, mesh="grow2_shoulder", **o),
        Part("g2c", tumour([HIP * R + [-0.088, -0.20, 0.045], HIP * R + [-0.075, -0.28, 0.060], HIP * R + [-0.070, -0.33, 0.045]], [0.018, 0.026, 0.015], 4), gr, "thigh_r", 0.0045, 480, mesh="grow2_thigh", **o),
        Part("g3a", tumour([HEAD + [-0.045, 0.125, 0.045], HEAD + [-0.070, 0.105, -0.02], HEAD + [-0.055, 0.105, -0.085]], [0.020, 0.032, 0.024], 5), gr, "Head", 0.004, 620, mesh="grow3_head", **o),
        Part("g3b", spikes(HEAD + [-0.055, 0.130, -0.02], [(-0.6, 1, 0.2), (-0.2, 1, -0.5), (-1, 0.7, -0.3), (0.2, 1, 0.1), (-0.5, 0.8, -0.9)], 0.16, 0.014), cr, "Head", 0.003, 320, mesh="grow3_head", **o),
        Part("g3c", tumour([(0.10, 1.50, -0.15), (0.02, 1.49, -0.20), (-0.10, 1.47, -0.17), (-0.15, 1.36, -0.17)], [0.026, 0.038, 0.036, 0.024], 6), gr, "spine_03", 0.005, 760, mesh="grow3_back", **o),
        Part("g3d", spikes((-0.06, 1.50, -0.20), [(-0.4, 1, -0.7), (0.3, 1, -0.5), (0.0, 0.8, -1), (-0.8, 0.8, -0.5), (0.7, 0.9, -0.7)], 0.24, 0.018), cr, "spine_03", 0.004, 320, mesh="grow3_back", **o),
        Part("g3e", tumour([SHO * R + [-0.05, 0.045, 0.055], SHO * R + [-0.14, 0.040, 0.045], ELB * R + [0.03, 0.035, 0.035]], [0.022, 0.028, 0.018], 7), gr, "upperarm_r", 0.0045, 560, mesh="grow3_arm", **o),
    ]
