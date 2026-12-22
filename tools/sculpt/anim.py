"""Hand-authored clips for the sculpted characters.

A clip is a function pose(t, p) that poses the skeleton at time t: turns are given in the
character's own axes (+X turn bows forward, +Y turns left, +Z tips towards its right), limbs
are placed by where the hand or foot goes, and loose parts (jaws, hoses, hair) trail behind
on springs. Clips are sampled at 30 fps into the .glb.
"""
import math

import numba as nb
import numpy as np
from scipy.interpolate import PchipInterpolator

from build import matrix_quat
from sdf import euler, frame, norm

FPS = 30


def keys(k, loop=0.0):
    """Interpolator through {time: value}; it eases in and out of every extreme and never
    overshoots. With `loop` (a length in seconds) the curve joins up with itself."""
    t = sorted(k)
    val = [np.atleast_1d(np.asarray(k[x], float)) for x in t]
    if loop:
        n = len(t)
        t = [x - loop for x in t] + t + [x + loop for x in t]
        val = val * 3
        # drop a duplicate end key
        keep = [i for i in range(3 * n) if i == 0 or t[i] - t[i - 1] > 1e-6]
        t, val = [t[i] for i in keep], [val[i] for i in keep]
    if len(t) == 1:
        return lambda x: val[0] if len(val[0]) > 1 else float(val[0][0])
    f = PchipInterpolator(t, np.stack(val), axis=0, extrapolate=False)
    lo, hi = t[0], t[-1]

    def at(x):
        r = f(min(max(x, lo), hi))
        return float(r[0]) if len(r) == 1 else r
    return at


def rot_between(a, b):
    a, b = norm(a), norm(b)
    c = np.cross(a, b)
    s, d = np.linalg.norm(c), a.dot(b)
    if s < 1e-8:
        return np.eye(3)
    c = c / s
    K = np.array([[0, -c[2], c[1]], [c[2], 0, -c[0]], [-c[1], c[0], 0]])
    return np.eye(3) + K * s + K @ K * (1 - d)


@nb.njit(cache=True)
def _fk(par, rp, D, off):
    n = len(par)
    G, p = np.empty((n, 3, 3)), np.empty((n, 3))
    for i in range(n):
        q = par[i]
        if q < 0:
            G[i] = D[i]
            p[i] = rp[i] + off[i]
            continue
        d = rp[i] - rp[q] + off[i]
        for r in range(3):
            p[i, r] = p[q, r] + G[q, r, 0] * d[0] + G[q, r, 1] * d[1] + G[q, r, 2] * d[2]
            for c in range(3):
                G[i, r, c] = G[q, r, 0] * D[i, 0, c] + G[q, r, 1] * D[i, 1, c] + G[q, r, 2] * D[i, 2, c]
    return G, p


class Pose:
    def __init__(self, sk):
        self.sk = sk
        self.n = len(sk.names)
        self.rp = np.array([m[:3, 3] for m in sk.rest])
        self.rr = np.array([m[:3, :3] / np.linalg.norm(m[:3, :3], axis=0) for m in sk.rest])
        self.D = np.tile(np.eye(3), (self.n, 1, 1))     # each joint's own turn, in body axes
        self.off = np.zeros((self.n, 3))                # extra shift, in its parent's axes
        self.par = np.array(sk.parent)
        self.dirty = True

    def fk(self):
        """Joint transforms are worked out again the next time they are read."""
        self.dirty = True

    def _solve(self):
        if self.dirty:
            self._G, self._p = _fk(self.par, self.rp, self.D, self.off)
            self.dirty = False

    @property
    def G(self):
        self._solve()
        return self._G

    @property
    def p(self):
        self._solve()
        return self._p

    def i(self, b):
        return self.sk.names.index(b)

    def turn(self, bone, x=0.0, y=0.0, z=0.0, own=False):
        """Adds a turn in degrees to a joint: about the body's axes, or with `own` the bone's own at rest."""
        i = self.i(bone)
        R = euler(x, y, z)
        if own:
            A = self.sk.rest[i][:3, :3]
            R = A @ R @ A.T
        self.D[i] = self.D[i] @ R
        self.fk()

    def spread(self, bones, x=0.0, y=0.0, z=0.0):
        """Shares a turn along a chain (a spine)."""
        for b in bones:
            self.D[self.i(b)] = self.D[self.i(b)] @ euler(x / len(bones), y / len(bones), z / len(bones))
        self.fk()

    def move(self, bone, d):
        self.off[self.i(bone)] += np.asarray(d, float)
        self.fk()

    def aim(self, bone, R):
        """Sets a joint's turn from rest in body axes, whatever its parents do."""
        i = self.i(bone)
        q = self.sk.parent[i]
        self.D[i] = (self.G[q].T if q >= 0 else np.eye(3)) @ R
        self.fk()

    def at(self, bone):
        return self.p[self.i(bone)].copy()

    def reach(self, a, b, c, target, pole, rest_pole=(0, 0, 1), stretch=0.999):
        """Two-bone IK: joint `c` goes to `target`, the middle joint `b` bends towards `pole`."""
        ia, ib, ic = self.i(a), self.i(b), self.i(c)
        l1, l2 = np.linalg.norm(self.rp[ib] - self.rp[ia]), np.linalg.norm(self.rp[ic] - self.rp[ib])
        o = self.p[ia]
        to = np.asarray(target, float) - o
        d = min(max(np.linalg.norm(to), abs(l1 - l2) + 1e-3), (l1 + l2) * stretch)
        u = norm(to)
        pole = np.asarray(pole, float)
        w = norm(pole - u * pole.dot(u))
        ca = np.clip((l1 * l1 + d * d - l2 * l2) / (2 * l1 * d), -1, 1)
        m = o + (u * ca + w * math.sqrt(1 - ca * ca)) * l1
        e = o + u * d
        # both bones are framed on the normal of the bend, which holds still however far it folds
        n, n0 = np.cross(u, w), np.cross(self.rp[ic] - self.rp[ia], rest_pole)
        for i, j, new in ((ia, ib, m - o), (ib, ic, e - m)):
            old = self.rp[j] - self.rp[i]
            self.aim(self.sk.names[i], frame(new, n) @ frame(old, n0).T)

    def local(self):
        q = np.empty((self.n, 4))
        t = np.empty((self.n, 3))
        for i, par in enumerate(self.sk.parent):
            g = self.G[i] @ self.rr[i]
            if par < 0:
                q[i], t[i] = matrix_quat(g), self.p[i]
            else:
                gp = self.G[par] @ self.rr[par]
                q[i], t[i] = matrix_quat(gp.T @ g), gp.T @ (self.p[i] - self.p[par])
        return q, t


class Clip:
    """`springs`: {bone: (stiffness, damping, share)}; the bone's tip lags behind the pose."""

    def __init__(self, name, sk, length, fn, loop=False, springs=None):
        self.name = name
        n = int(round(length * FPS))
        self.times = np.arange(n + 1) / FPS
        warm = 2 * n if loop else 0
        P0 = Pose(sk)
        self.rest_pos = P0.local()[1]
        rot, pos = [], []
        state = {}
        sub = 4
        for f in range(-warm, n + 1):
            t = (f % n) / FPS if loop else f / FPS
            if loop and f == n:
                t = 0.0
            p = Pose(sk)
            fn(t, p)
            for b, (k, c, share) in (springs or {}).items():
                i = p.i(b)
                tip = sk.seg(b)[1] - p.rp[i]
                L = max(0.05, np.linalg.norm(tip))
                want = p.p[i] + p.G[i] @ norm(tip) * L
                if b not in state:
                    state[b] = [want.copy(), np.zeros(3), want.copy()]
                x, vel, prev = state[b]
                for s in range(sub):
                    goal = prev + (want - prev) * (s + 1) / sub
                    vel += ((goal - x) * k - vel * c) / (FPS * sub)
                    x = x + vel / (FPS * sub)
                state[b] = [x, vel, want.copy()]
                turn = rot_between(p.G[i] @ norm(tip), x - p.p[i])
                if share < 1:
                    from scipy.spatial.transform import Rotation as Ro
                    turn = Ro.from_rotvec(Ro.from_matrix(turn).as_rotvec() * share).as_matrix()
                p.aim(b, turn @ p.G[i])
            if f >= 0:
                q, tr = p.local()
                rot.append(q)
                pos.append(tr)
        rot = np.array(rot)
        for f in range(1, len(rot)):
            s = np.einsum("ij,ij->i", rot[f], rot[f - 1]) < 0
            rot[f][s] *= -1
        self.rot, self.pos = rot, np.array(pos)
