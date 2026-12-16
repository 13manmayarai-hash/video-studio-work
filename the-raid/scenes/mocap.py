"""Motion capture for The Raid: CMU recordings (BVH, free for any use) put onto our MakeHuman rigs.
Each frame of a recording becomes a pose spec of ('aim', dir) per bone in armature space, so it works
with FG.MQ.pose and with place()/repose() like the hand-made poses do."""
import numpy as np, math, os
from mathutils import Vector, Quaternion, Matrix

MOCAP_DIR = os.environ.get('MOCAP_DIR', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'mocap'))

def _rotm(axis, deg):
    a = math.radians(deg); c, s = math.cos(a), math.sin(a)
    if axis == 'X': return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
    if axis == 'Y': return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
    return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])

class BVH:
    def __init__(self, path):
        tok = open(path).read().split()
        self.names, self.parent, self.offset, self.chan, self.end = [], [], [], [], {}
        i = 0; stack = []; cur = None
        while tok[i] != 'MOTION':
            t = tok[i]
            if t in ('ROOT', 'JOINT'):
                self.names.append(tok[i + 1]); self.parent.append(stack[-1] if stack else -1)
                cur = len(self.names) - 1; self.offset.append(None); self.chan.append([]); i += 2
            elif t == 'End':
                # End Site { OFFSET x y z }
                self.end[cur] = np.array([float(x) for x in tok[i + 4:i + 7]]); i += 8; continue
            elif t == '{':
                stack.append(cur); i += 1
            elif t == '}':
                stack.pop(); cur = stack[-1] if stack else None; i += 1
            elif t == 'OFFSET':
                self.offset[cur] = np.array([float(x) for x in tok[i + 1:i + 4]]); i += 4
            elif t == 'CHANNELS':
                n = int(tok[i + 1]); self.chan[cur] = tok[i + 2:i + 2 + n]; i += 2 + n
            else: i += 1
        i += 1  # MOTION
        nf = int(tok[i + 1]); self.dt = float(tok[i + 4]); i += 5
        nc = sum(len(c) for c in self.chan)
        self.data = np.array(tok[i:i + nf * nc], dtype=float).reshape(nf, nc)
        self.idx = {n: k for k, n in enumerate(self.names)}

    def fk(self, f):
        row = self.data[f]; p = 0; R = [None] * len(self.names); P = [None] * len(self.names); E = {}
        for j, ch in enumerate(self.chan):
            pos = np.zeros(3); rot = np.eye(3)
            for c in ch:
                v = row[p]; p += 1
                if c.endswith('position'): pos['XYZ'.index(c[0])] = v
                else: rot = rot @ _rotm(c[0], v)
            pa = self.parent[j]
            if pa < 0: R[j] = rot; P[j] = self.offset[j] + pos
            else: R[j] = R[pa] @ rot; P[j] = P[pa] + R[pa] @ self.offset[j]
            if j in self.end: E[j] = P[j] + R[j] @ self.end[j]
        return P, E

# CMU joint pairs (head, tail) for each of our bones; tail None = the joint's end site
MAP = {'spine': ('LowerBack', 'Spine'), 'chest': ('Spine', 'Spine1'), 'chest2': ('Spine1', 'Neck'),
       'neck': ('Neck', 'Head')}   # the head itself stays level (the recorded head end points up and read as looking at the sky)
for S, X in (('Left', 'L'), ('Right', 'R')):
    MAP.update({f'uarm.{X}': (f'{S}Arm', f'{S}ForeArm'),
                f'farm.{X}': (f'{S}ForeArm', f'{S}Hand'), f'hand.{X}': (f'{S}Hand', f'{S}FingerBase'),
                f'thigh.{X}': (f'{S}UpLeg', f'{S}Leg'), f'shin.{X}': (f'{S}Leg', f'{S}Foot'),
                f'foot.{X}': (f'{S}Foot', f'{S}ToeBase')})
# CMU: Y up, character faces +Z.  Ours: Z up, faces -Y, its left is +X.  (x,y,z) -> (x,-z,y)
_C = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]])

class Clip:
    """frames of pose specs from one recording. a, b: seconds into the recording.
    mirror: swap left and right (a case in the other hand). cycle: find one gait cycle inside a..b and loop it."""
    def __init__(self, name, a=0.0, b=None, mirror=False, cycle=False):
        self.bvh = B = BVH(os.path.join(MOCAP_DIR, name + '.bvh'))
        n = len(B.data); fa = int(a / B.dt); fb = n - 1 if b is None else min(n - 1, int(b / B.dt))
        self.fps_in = 1.0 / B.dt; self.frames = []; self.hip = []
        ix = B.idx; sw = (lambda nm: nm.replace('Left', '#').replace('Right', 'Left').replace('#', 'Right')) if mirror else (lambda nm: nm)
        Mx = np.diag([-1.0, 1, 1]) if mirror else np.eye(3)
        for f in range(fa, fb + 1):
            P, E = B.fk(f); P = [_C @ p for p in P]; E = {k: _C @ v for k, v in E.items()}
            lr = P[ix['LeftUpLeg']] - P[ix['RightUpLeg']]; lr[2] = 0
            Rz = _rotm('Z', -math.degrees(math.atan2(lr[1], lr[0])))     # face -y, left hip at +x
            P = [Mx @ Rz @ p for p in P]; E = {k: Mx @ Rz @ v for k, v in E.items()}
            spec = {}
            for bn, (h0, t0) in MAP.items():
                h1 = sw(h0); a0 = P[ix[h1]]
                a1 = E[ix[h1]] if t0 is None else P[ix[sw(t0)]]
                d = a1 - a0
                if np.linalg.norm(d) < 1e-6: continue
                spec[bn] = ('aim', tuple(float(x) for x in d))
            self.frames.append(spec)
            feet = min(P[ix['LeftToeBase']][2], P[ix['RightToeBase']][2], P[ix['LeftFoot']][2], P[ix['RightFoot']][2])
            leg = np.linalg.norm(P[ix['LeftUpLeg']] - P[ix['LeftLeg']]) + np.linalg.norm(P[ix['LeftLeg']] - P[ix['LeftFoot']])
            self.hip.append((P[ix['Hips']][2] - feet) / leg)
        self.hip = np.array(self.hip); self.hip_stand = float(np.percentile(self.hip, 95))
        self.n = len(self.frames); self.period = None
        if cycle:
            def vec(i): return np.concatenate([self.frames[i][k][1] for k in ('thigh.L', 'shin.L', 'thigh.R', 'shin.R', 'uarm.L', 'uarm.R')])
            best = None
            for pf in range(int(0.8 * self.fps_in), min(self.n - 2, int(1.6 * self.fps_in))):
                e = np.mean([np.linalg.norm(vec(i) - vec(i + pf)) for i in range(0, self.n - pf, 4)])
                if best is None or e < best[0]: best = (e, pf)
            self.period = best[1]
        self.dur = (self.n - 1) / self.fps_in

    def at(self, t, loop=True):
        """pose spec at t seconds (linear blend of the two nearest recorded frames)"""
        x = t * self.fps_in; n = len(self.frames)
        if self.period: x = x % self.period
        elif loop: x = x % (n - 1)
        else: x = max(0, min(n - 1.001, x))
        i = int(x); w = x - i
        A, Bq = self.frames[i], self.frames[min(i + 1, n - 1)]
        out = {}
        for k, v in A.items():
            if k in Bq:
                d = Vector(v[1]).normalized().lerp(Vector(Bq[k][1]).normalized(), w)
                out[k] = ('aim', tuple(d))
            else: out[k] = v
        return out

    def drop(self, t, leg_len, loop=True):
        """how far the hips sink below standing at time t, in metres for a leg of leg_len"""
        x = t * self.fps_in; n = len(self.hip)
        if self.period: x = x % self.period
        elif loop: x = x % (n - 1)
        else: x = max(0, min(n - 1.001, x))
        i = int(x); w = x - i; h = self.hip[i] * (1 - w) + self.hip[min(i + 1, n - 1)] * w
        return max(0.0, (self.hip_stand - h) * leg_len)

def reset_pose(arm):
    """clear rotations/locations of the body bones but keep scales (the head scale is set at build)"""
    for pb in arm.pose.bones:
        if pb.name.startswith('fg'): continue
        pb.location = (0, 0, 0); pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0)

def leg_length(arm):
    b = arm.data.bones
    return (b['thigh.L'].length + b['shin.L'].length) * arm.scale[0]

def blend(spec, base, w):
    """mix a mocap spec with a hand-made pose (w=1 keeps all of base for bones base names)"""
    out = dict(spec)
    for k, v in base.items():
        if v[0] == 'aim' and k in spec and w < 1:
            d = Vector(spec[k][1]).normalized().lerp(Vector(v[1]).normalized(), w); out[k] = ('aim', tuple(d))
        else: out[k] = v
    return out
