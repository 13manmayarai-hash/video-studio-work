"""Motion capture for The Raid, put onto our MakeHuman rigs.
Sources: CMU recordings (BVH, free for any use) and Mixamo moves Rajiv downloaded (FBX turned into npz by
mixamo/tools/fbx2npz.py).  Each frame becomes a pose spec of ('aim', dir) per bone in armature space, so it works
with FG.MQ.pose and with place()/repose() like the hand-made poses do.  Neck and head are not driven (the recorded
ones tilt back and read as looking at the sky)."""
import numpy as np, math, os
from mathutils import Vector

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
                self.end[cur] = np.array([float(x) for x in tok[i + 4:i + 7]]); i += 8; continue
            elif t == '{': stack.append(cur); i += 1
            elif t == '}': stack.pop(); cur = stack[-1] if stack else None; i += 1
            elif t == 'OFFSET': self.offset[cur] = np.array([float(x) for x in tok[i + 1:i + 4]]); i += 4
            elif t == 'CHANNELS':
                n = int(tok[i + 1]); self.chan[cur] = tok[i + 2:i + 2 + n]; i += 2 + n
            else: i += 1
        i += 1
        nf = int(tok[i + 1]); self.dt = float(tok[i + 4]); i += 5
        nc = sum(len(c) for c in self.chan)
        self.data = np.array(tok[i:i + nf * nc], dtype=float).reshape(nf, nc)
        self.idx = {n: k for k, n in enumerate(self.names)}

    def fk(self, f):
        row = self.data[f]; p = 0; R = [None] * len(self.names); P = [None] * len(self.names)
        for j, ch in enumerate(self.chan):
            pos = np.zeros(3); rot = np.eye(3)
            for c in ch:
                v = row[p]; p += 1
                if c.endswith('position'): pos['XYZ'.index(c[0])] = v
                else: rot = rot @ _rotm(c[0], v)
            pa = self.parent[j]
            if pa < 0: R[j] = rot; P[j] = self.offset[j] + pos
            else: R[j] = R[pa] @ rot; P[j] = P[pa] + R[pa] @ self.offset[j]
        return P

# standard joint names used below, per source
_CMU = {'hips': 'Hips', 's0': 'LowerBack', 's1': 'Spine', 's2': 'Spine1', 'neck': 'Neck'}
_MIX = {'hips': 'Hips', 's0': 'Spine', 's1': 'Spine1', 's2': 'Spine2', 'neck': 'Neck'}
for S, X in (('Left', 'L'), ('Right', 'R')):
    for k, c, m in (('upleg', 'UpLeg', 'UpLeg'), ('leg', 'Leg', 'Leg'), ('foot', 'Foot', 'Foot'), ('toe', 'ToeBase', 'ToeBase'),
                    ('arm', 'Arm', 'Arm'), ('farm', 'ForeArm', 'ForeArm'), ('hand', 'Hand', 'Hand'), ('fb', 'FingerBase', 'HandMiddle1')):
        _CMU[k + X] = S + c; _MIX[k + X] = S + m
MAP = {'spine': ('s0', 's1'), 'chest': ('s1', 's2')}   # chest2 left at rest: driving it tilted heads sideways (Rajiv)
for X in 'LR':
    MAP.update({f'uarm.{X}': ('arm' + X, 'farm' + X), f'farm.{X}': ('farm' + X, 'hand' + X), f'hand.{X}': ('hand' + X, 'fb' + X),
                f'thigh.{X}': ('upleg' + X, 'leg' + X), f'shin.{X}': ('leg' + X, 'foot' + X), f'foot.{X}': ('foot' + X, 'toe' + X)})
# CMU: Y up, faces +Z -> ours: Z up, faces -Y, left at +X.  Mixamo in Blender already matches ours.
NECK_FWD = 12
_C = np.array([[1, 0, 0], [0, 0, -1], [0, 1, 0]])

def _cmu_frames(name, a, b):
    B = BVH(os.path.join(MOCAP_DIR, name + '.bvh')); ix = B.idx
    n = len(B.data); fa = int(a / B.dt); fb = n - 1 if b is None else min(n - 1, int(b / B.dt))
    out = []
    for f in range(fa, fb + 1):
        P = B.fk(f); out.append({k: _C @ P[ix[v]] for k, v in _CMU.items()})
    return out, 1.0 / B.dt

def _mix_frames(name, a, b):
    d = np.load(os.path.join(MOCAP_DIR, name + '.npz'))
    nm = [str(x).split(':')[-1] for x in d['names']]; ix = {k: i for i, k in enumerate(nm)}; H = d['head']; fps = float(d['fps'])
    n = len(H); fa = int(a * fps); fb = n - 1 if b is None else min(n - 1, int(b * fps))
    return [{k: H[f, ix[v]].astype(float) for k, v in _MIX.items()} for f in range(fa, fb + 1)], fps

class Clip:
    """frames of pose specs from one recording. a, b: seconds into it. src 'cmu' (BVH) or 'mix' (Mixamo npz).
    mirror: swap left and right (a case in the other hand). cycle: find one gait cycle and loop it
    (loop=True instead loops the whole clip, for a recording that already is one cycle)."""
    def __init__(self, name, a=0.0, b=None, mirror=False, cycle=False, src='cmu', loop_all=False, face=True, neck=None):
        self.neck = (12 if src == 'cmu' else 0) if neck is None else neck
        J, self.fps_in = (_mix_frames if src == 'mix' else _cmu_frames)(name, a, b)
        sw = {}
        for k in J[0]:
            if mirror and k[-1] in 'LR' and k[:-1] in ('upleg', 'leg', 'foot', 'toe', 'arm', 'farm', 'hand', 'fb'):
                sw[k] = k[:-1] + ('R' if k[-1] == 'L' else 'L')
            else: sw[k] = k
        Mx = np.diag([-1.0, 1, 1]) if mirror else np.eye(3)
        self.frames = []; self.hip = []; hx = []
        for P in J:
            lr = P['uplegL'] - P['uplegR']; lr[2] = 0
            Rz = _rotm('Z', -math.degrees(math.atan2(lr[1], lr[0]))) if face else np.eye(3)
            Q = {sw[k]: Mx @ Rz @ v for k, v in P.items()}
            spec = {}
            for bn, (h0, t0) in MAP.items():
                d = Q[t0] - Q[h0]
                if np.linalg.norm(d) < 1e-6: continue
                spec[bn] = ('aim', tuple(float(x) for x in d))
            self.frames.append(spec)
            feet = min(Q['toeL'][2], Q['toeR'][2], Q['footL'][2], Q['footR'][2])
            leg = np.linalg.norm(Q['uplegL'] - Q['legL']) + np.linalg.norm(Q['legL'] - Q['footL'])
            self.hip.append((Q['hips'][2] - feet) / leg); hx.append(P['hips'] / leg)
        self.hip = np.array(self.hip); self.hip_stand = float(np.percentile(self.hip, 95))
        self.n = len(self.frames); self.period = None
        if cycle:
            def vec(i): return np.concatenate([self.frames[i][k][1] for k in ('thigh.L', 'shin.L', 'thigh.R', 'shin.R', 'uarm.L', 'uarm.R')])
            best = None
            for pf in range(int(0.8 * self.fps_in), min(self.n - 2, int(1.6 * self.fps_in))):
                e = np.mean([np.linalg.norm(vec(i) - vec(i + pf)) for i in range(0, self.n - pf, 4)])
                if best is None or e < best[0]: best = (e, pf)
            self.period = best[1]
        elif loop_all: self.period = self.n - 1
        # ground speed in leg lengths per second (0 for moves done on the spot)
        hx = np.array(hx); span = (self.period or (self.n - 1))
        self.speed = float(np.linalg.norm((hx[min(span, self.n - 1)] - hx[0])[:2])) / (span / self.fps_in) if self.n > 1 else 0.0
        self.dur = (self.n - 1) / self.fps_in

    def period_s(self): return (self.period or (self.n - 1)) / self.fps_in
    def stride(self, leg_len): return self.speed * leg_len * self.period_s()

    def _x(self, t, loop):
        x = t * self.fps_in; n = self.n
        if self.period: return x % self.period
        if loop: return x % (n - 1)
        return max(0, min(n - 1.001, x))

    def at(self, t, loop=True):
        """pose spec at t seconds (blend of the two nearest recorded frames)"""
        x = self._x(t, loop); i = int(x); w = x - i
        A, Bq = self.frames[i], self.frames[min(i + 1, self.n - 1)]
        out = {}
        for k, v in A.items():
            if k in Bq: out[k] = ('aim', tuple(Vector(v[1]).normalized().lerp(Vector(Bq[k][1]).normalized(), w)))
            else: out[k] = v
        if self.neck: out['neck'] = ('rot', (1, 0, 0), self.neck)   # head level: CMU's driven chest leans back a little
        return out

    def drop(self, t, leg_len, loop=True):
        """how far the hips sink below standing at time t, in metres for a leg of leg_len"""
        x = self._x(t, loop); i = int(x); w = x - i
        h = self.hip[i] * (1 - w) + self.hip[min(i + 1, self.n - 1)] * w
        return max(0.0, (self.hip_stand - h) * leg_len)

def leg_length(arm):
    b = arm.data.bones
    return (b['thigh.L'].length + b['shin.L'].length) * arm.scale[0]

def reset_pose(arm):
    for pb in arm.pose.bones:
        if pb.name.startswith('fg'): continue
        pb.location = (0, 0, 0); pb.rotation_mode = 'QUATERNION'; pb.rotation_quaternion = (1, 0, 0, 0)

# ---- fast posing for per-frame updates: the same ('aim'/'rot') spec as FG.MQ.pose, computed with matrices only.
# MQ.pose refreshes the whole scene before every bone (about 25 refreshes per figure per frame), which made the
# street shots take ~40 s a frame. Here one refresh per frame is enough. Bones not in the spec keep their pose.
from mathutils import Matrix as _M, Quaternion as _Q
_ORDER = None
def _order():
    global _ORDER
    if _ORDER is None:
        import figures as FG
        _ORDER = [b[0] for b in FG.MQ.BONES]
    return _ORDER

def fast_pose(arm, spec):
    bones = arm.data.bones; pbs = arm.pose.bones; P = {}
    def rest_rel(b):   # bone rest relative to its parent's rest
        return (b.parent.matrix_local.inverted() @ b.matrix_local) if b.parent else b.matrix_local.copy()
    def pose_of(b):
        if b.name in P: return P[b.name]
        base = (pose_of(b.parent) if b.parent else _M.Identity(4)) @ rest_rel(b)
        P[b.name] = base @ pbs[b.name].matrix_basis
        return P[b.name]
    for bn in _order():
        if bn not in spec or bn not in bones: continue
        b = bones[bn]; kind, *args = spec[bn]
        base = (pose_of(b.parent) if b.parent else _M.Identity(4)) @ rest_rel(b)
        h = base.translation.copy()
        if kind == 'aim':
            cur = (base.to_3x3() @ _V((0, 1, 0))).normalized(); q = cur.rotation_difference(_V(args[0]).normalized())
        elif kind == 'rot':
            q = _Q(_V(args[0]).normalized(), math.radians(args[1]))
        else: continue
        M = _M.Translation(h) @ q.to_matrix().to_4x4() @ _M.Translation(-h) @ base
        basis = base.inverted() @ M
        sc = pbs[bn].scale.copy(); pbs[bn].matrix_basis = basis; pbs[bn].scale = sc
        P[bn] = M
        # children computed later read P of this bone; drop cached descendants
        for c in b.children_recursive: P.pop(c.name, None)
from mathutils import Vector as _V
