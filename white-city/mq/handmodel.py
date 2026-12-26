"""round 37: replace the MakeHuman hands with a modelled hand.
Source: "Hand Topology Study" by Johnson Martin (Sketchfab de4f151a05494152b4c213ccafc4f646), CC BY 4.0
(credit in white-city/assets/hands/CREDITS.txt). Only its vertex/face data is used (parsed to an npz).

install() runs on the shared MakeHuman base mesh (mannequin._V/_F, decimetres) after the body morphs and the old hand
scaling, before rigging: the hand faces of the base mesh are dropped (their vertices stay, so clothes fitting keeps its
vertex numbers), the modelled hand (a right hand; mirrored for the left) is fitted to the old wrist and knuckle row,
joined to the forearm a few cm above the wrist with a matched cross-section and a smoothed seam, and the finger joint
table (_J finger-k-1..4) is set from the new mesh (joint axes ~40% of the finger thickness from the back)."""
import os, math, heapq
import numpy as np

MODEL = os.environ.get('HANDNPZ') or os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'assets', 'hands', 'martin_hand_raw.npz')
CUT = float(os.environ.get('HMCUT', '0.45'))      # forearm cut: this far (dm) from the wrist joint toward the elbow
GAP = float(os.environ.get('HMGAP', '0.03'))      # gap left between the old forearm edge and the new hand's edge (dm), bridged
BLEND = float(os.environ.get('HMBLEND', '0.35'))  # new forearm skin is morphed to the old cross-section over this length (dm)
PIVF = float(os.environ.get('HMPIVF', '0.40'))    # joint axis depth: share of the finger thickness from the back
FLEN = float(os.environ.get('HMFLEN', '1.0'))     # free finger length factor (1 = as modelled; wrist->MCP3 : MCP3->tip is 0.83, anatomical)
TLEN = float(os.environ.get('HMTLEN', '1.0'))     # thumb length factor
LEN_MM = float(os.environ.get('HMLEN', '189'))    # wrist joint to middle fingertip (mm), as round 35/36
WID = float(os.environ.get('HMWID', '1.0'))       # extra breadth factor across the palm
STRAIGHT = os.environ.get('HMSTRAIGHT', '1') == '1'   # hand axis (wrist -> middle knuckle) on the forearm axis
NAILS = os.environ.get('HMNAILS', '1') == '1'   # carve nail plates (the model has none)
NAIL_MM = [float(v) for v in os.environ.get('HMNAIL', '0.45,1.3,0.30,0.12').split(',')]   # fold groove depth, groove width, plate flatten share, plate lift (mm)
SMOOTH = int(os.environ.get('HMSMOOTH', '12'))    # seam smoothing iterations
FINGER_MAP = {3: 2, 2: 3, 1: 4, 0: 5}             # model finger cluster (by x, little first) -> MakeHuman finger number


def _graph(V, F):
    nb = [set() for _ in range(len(V))]
    for f in F:
        for a, b in zip(f, np.roll(f, -1)): nb[a].add(int(b)); nb[b].add(int(a))
    return [np.array(sorted(x), int) for x in nb]


def _geod(V, nb, src):
    D = np.full(len(V), np.inf); D[src] = 0.0; h = [(0.0, src)]
    while h:
        dd, i = heapq.heappop(h)
        if dd > D[i]: continue
        for j in nb[i]:
            nd = dd + float(np.linalg.norm(V[i] - V[j]))
            if nd < D[j]: D[j] = nd; heapq.heappush(h, (nd, j))
    return D


def _rings(V, D, step=0.2, upto=14.0):
    out = []
    for g in np.arange(step, upto, step):
        r = np.where(np.abs(D - g) < step * 0.75)[0]
        if len(r) < 4: continue
        c = V[r].mean(0); rad = np.linalg.norm(V[r] - c, axis=1)
        out.append((g, c, rad.mean()))
    return out


def _arc_point(pts, s):
    """point at arc length s along polyline pts (extrapolates past the end along the last segment)"""
    acc = 0.0
    for a, b in zip(pts[:-1], pts[1:]):
        L = np.linalg.norm(b - a)
        if acc + L >= s: return a + (b - a) * ((s - acc) / max(L, 1e-9))
        acc += L
    a, b = pts[-2], pts[-1]; d = (b - a) / max(np.linalg.norm(b - a), 1e-9)
    return b + d * (s - acc)


def _smooth_line(P, k=2):
    P = np.array(P, float); Q = P.copy()
    for _ in range(k):
        Q[1:-1] = 0.25 * Q[:-2] + 0.5 * Q[1:-1] + 0.25 * Q[2:]
    return Q


def landmarks(V, F, nb=None):
    """joints of the model hand (model units). The model is a right hand: palm +z, fingers +y, thumb +x."""
    nb = nb if nb is not None else _graph(V, F)
    m = np.where(V[:, 1] > V[:, 1].max() - 5.5)[0]; xs = V[m, 0]; order = np.argsort(xs); cl = [[m[order[0]]]]
    for a, b in zip(order[:-1], order[1:]):
        if xs[b] - xs[a] > 0.5: cl.append([])
        cl[-1].append(m[b])
    cl = [c for c in cl if len(c) > 10]
    assert len(cl) == 4, 'expected 4 finger clusters, got %d' % len(cl)
    tips = {FINGER_MAP[k]: int(max(c, key=lambda i: V[i, 1])) for k, c in enumerate(cl)}
    tips[1] = int(np.argmax(V[:, 0]))
    palm_n = np.array([0.0, 0.0, 1.0])
    J = {}; info = {}
    for f, t in tips.items():
        D = _geod(V, nb, t); R = _rings(V, D)
        r0 = np.median([r for g, c, r in R if 2.0 < g < 5.0])
        web = next(g for g, c, r in R if g > 4.0 and r > r0 * 1.35)
        line = _smooth_line([c for g, c, r in R if 0.35 <= g <= web - 0.4])
        tip_pt = line[0]
        wfree = sum(np.linalg.norm(b - a) for a, b in zip(line[:-1], line[1:]))
        if f == 1:
            Tm = wfree / 0.93           # tip -> MCP ~ just past the thenar merge
            mcp = _arc_point(line, Tm); ip = _arc_point(line, 0.47 * Tm)
            J[f] = [None, mcp, ip, tip_pt]
        else:
            T = wfree / (1 - 0.30 * 0.485)
            J[f] = [_arc_point(line, T), _arc_point(line, T - 0.485 * T), _arc_point(line, 0.245 * T), tip_pt]
        info[f] = dict(web=web, wfree=wfree, r0=r0)
    # wrist joint: forearm slice centroids; the hand starts where the slice widens
    ys = np.arange(1.5, 12.0, 0.25); cs = []; wd = []
    for y in ys:
        s_ = V[np.abs(V[:, 1] - y) < 0.2]; cs.append(s_.mean(0)); wd.append(np.ptp(s_[:, 0]))
    cs = np.array(cs); wd = np.array(wd)
    w0 = np.median(wd[(ys > 3) & (ys < 6.5)])
    yw = ys[np.argmax((wd > w0 * 1.12) & (ys > 6))]
    k = np.argmin(np.abs(ys - yw)); wrist = cs[k].copy()
    fa = cs[(ys > 2.0) & (ys < yw - 1.0)]
    ax = np.polyfit(fa[:, 1], fa[:, [0, 2]], 1)          # x(y), z(y) along the forearm
    fdir = np.array([ax[0, 0], 1.0, ax[0, 1]]); fdir /= np.linalg.norm(fdir)
    wrist = np.array([ax[0, 0] * yw + ax[1, 0], yw, ax[0, 1] * yw + ax[1, 1]])
    # thumb CMC: metacarpal continues the thumb's proximal line toward the wrist, ending ~1.6 units distal / 2 radial of it
    mcp1 = J[1][1]
    across = J[5][0] - J[2][0]; across /= np.linalg.norm(across)    # index -> little
    along = J[3][0] - wrist; along /= np.linalg.norm(along)
    n = np.cross(across, along); n /= np.linalg.norm(n)
    if n @ palm_n < 0: n = -n
    cmc = wrist + along * 1.5 - across * 1.9 + n * 0.6
    J[1][0] = cmc
    # joint axis depth: PIVF of the local thickness from the back (palm normal n, dorsal = -n)
    for f in range(1, 6):
        for j in range(4):
            p = J[f][j]; a_ = J[f][max(j - 1, 0)]; b_ = J[f][min(j + 1, 3)]
            d = b_ - a_; d /= np.linalg.norm(d)
            zz = n - d * (n @ d); zz /= np.linalg.norm(zz); aa = np.cross(d, zz)
            Q = V - p
            wdt = 0.35 if j < 3 else 0.25
            sel = (np.abs(Q @ d) < wdt) & (np.abs(Q @ aa) < (0.9 if j == 0 and f > 1 else 0.6)) & (np.abs(Q @ zz) < 3.0)
            if j == 3:      # fingertip: tail stays on the centre line, 0.3 units in from the skin
                continue
            if sel.sum() < 4: continue
            h = Q[sel] @ zz; lo, hi = h.min(), h.max()
            frac = 0.5 if (f == 1 and j == 0) else PIVF
            J[f][j] = p + zz * (lo + frac * (hi - lo))
    return dict(J=J, wrist=wrist, fdir=fdir, n=n, across=across, along=along, tips=tips, info=info)


def _umeyama(A, B):
    """similarity B ~ s R A + t"""
    ma, mb = A.mean(0), B.mean(0); A0, B0 = A - ma, B - mb
    U, S, Vt = np.linalg.svd(B0.T @ A0 / len(A))
    D = np.eye(3); D[2, 2] = np.sign(np.linalg.det(U @ Vt))
    R = U @ D @ Vt; s = np.trace(np.diag(S) @ D) / ((A0 ** 2).sum() / len(A))
    return s, R, mb - s * R @ ma


def _shorten(V, F, L, f_len, t_len):
    """shorten the free fingers (and thumb) along their joint chains: each vertex nearest a finger segment slides back by
    the shortening accumulated up to its point on the chain (rigid per segment, smooth over the web)."""
    J = L['J']; V = V.copy()
    segs = []
    for f in range(1, 6):
        for j in range(3): segs.append((f, j, J[f][j], J[f][j + 1]))
    Dm = []; Tm = []
    for f, j, a, b in segs:
        ab = b - a; t = np.clip(((V - a) @ ab) / (ab @ ab), 0, 1)
        Dm.append(np.linalg.norm(V - (a + t[:, None] * ab), axis=1)); Tm.append(t)
    Dm = np.array(Dm); Tm = np.array(Tm); bi = Dm.argmin(0)
    newJ = {}
    for f in range(1, 6):
        k = t_len if f == 1 else f_len
        P = [J[f][0]]
        for j in range(3):
            kk = 1.0 if (f == 1 and j == 0) else k
            P.append(P[-1] + (J[f][j + 1] - J[f][j]) * kk)
        newJ[f] = P
    for idx, (f, j, a, b) in enumerate(segs):
        m = bi == idx
        if not m.any(): continue
        t = Tm[idx][m]
        old = a + (b - a) * t[:, None]; new = newJ[f][j] + (newJ[f][j + 1] - newJ[f][j]) * t[:, None]
        w = np.ones(m.sum())
        if j == 0 and f > 1:      # proximal segment: ramp in from the knuckle so the palm does not move
            w = np.clip(t / 0.5, 0, 1); w = w * w * (3 - 2 * w)
        V[m] += (new - old) * w[:, None]
    L2 = dict(L); L2['J'] = newJ
    return V, L2


def _nails(V, L, unit_mm):
    """nail plates on the distal segments: a soft fold groove round the proximal and side borders, a flatter, slightly
    raised plate. Model units; unit_mm = mm per model unit after fitting (sizes are given in mm)."""
    V = V.copy(); J = L['J']; n = L['n']; across = L['across']
    gd, gw, fl, lift = (x / unit_mm if k != 2 else x for k, x in enumerate(NAIL_MM))
    for f in range(1, 6):
        a, b = J[f][2], J[f][3]; d = b - a; Ld = np.linalg.norm(d); d /= Ld
        palm = n if f > 1 else (n * math.cos(math.radians(70)) + across * math.sin(math.radians(70)) * -1)
        z = palm - d * (palm @ d); z /= np.linalg.norm(z); dor = -z; side = np.cross(d, dor)
        Q = V - a; t = Q @ d; x = Q @ side; y = Q @ dor
        r = np.hypot(x, y); phi = np.degrees(np.arctan2(x, y))
        near = (t > -0.2 * Ld) & (t < Ld + 1.2) & (r < 1.6)
        # only this finger's tip: nearest joint chain point must be on this distal segment
        others = [J[g][k] for g in range(1, 6) for k in range(4) if not (g == f and k >= 2)]
        segd = np.linalg.norm(Q - np.outer(np.clip(t, 0, Ld), d), axis=1)
        for o in others: near &= segd < np.linalg.norm(V - o, axis=1)
        idx = np.nonzero(near & (y > 0))[0]
        if len(idx) == 0: continue
        rtop = np.median(r[idx][np.abs(phi[idx]) < 15])
        t0, t1 = 0.30 * Ld, Ld + 0.25 * rtop      # nail root ~30% along the distal segment; free edge just short of the tip
        half = 48.0 if f > 1 else 52.0
        u = (t[idx] - t0) / (t1 - t0); v = phi[idx] / half
        Ln = (t1 - t0); Wn = rtop * math.radians(half)
        bd = np.minimum(u * Ln, (1 - np.abs(v)) * Wn)          # distance inside the proximal/side borders (model units)
        inside = (bd > 0) & (u < 1.0)
        groove = -gd * np.exp(-(bd / gw) ** 2) * (u < 1.05)
        # fade the groove out toward the free edge so the plate ends with a soft lip
        groove *= np.clip((1.05 - u) / 0.15, 0, 1)
        flat = np.zeros(len(idx))
        ph = np.radians(phi[idx]); rf = rtop / np.maximum(np.cos(np.clip(ph, -1.2, 1.2)), 0.3)
        w_in = np.clip(bd / (1.5 * gw), 0, 1) * inside
        flat = (rf - r[idx]) * fl * w_in + lift * w_in
        dr = groove + flat
        radial = np.stack([x[idx], y[idx]], 1) / np.maximum(r[idx], 1e-9)[:, None]
        V[idx] += np.outer(dr * radial[:, 0], side) + np.outer(dr * radial[:, 1], dor)
    return V


_CACHE = {}
def model_right():
    if 'm' in _CACHE: return _CACHE['m']
    d = np.load(MODEL); V = d['V'].astype(float); F = d['F'].astype(int)
    nb = _graph(V, F)
    L = landmarks(V, F, nb)
    if FLEN != 1.0 or TLEN != 1.0:
        V, L = _shorten(V, F, L, FLEN, TLEN)
    if NAILS:
        V = _nails(V, L, 11.5)     # ~11.5 mm per model unit once fitted (189 mm hand)
    _CACHE['m'] = (V, F, L, nb)
    return _CACHE['m']


def _loops(F, keep_faces):
    """boundary loops (ordered vertex lists) of the face subset"""
    from collections import Counter, defaultdict
    E = Counter(); dire = {}
    for f in keep_faces:
        for a, b in zip(f, f[1:] + f[:1]):
            k = (min(a, b), max(a, b)); E[k] += 1; dire[(a, b)] = True
    bnd = [k for k, c in E.items() if c == 1]
    nxt = defaultdict(list)
    for a, b in bnd:
        if (a, b) in dire: nxt[a].append(b)       # boundary edge in face order
        else: nxt[b].append(a)
    loops = []; seen = set()
    for s in list(nxt):
        if s in seen: continue
        L = [s]; seen.add(s); cur = s
        while True:
            n_ = [x for x in nxt[cur] if x not in seen]
            if not n_: break
            cur = n_[0]; L.append(cur); seen.add(cur)
        loops.append(L)
    return loops


def install(MQ, sides='lr'):
    """replace the MakeHuman hands of the shared base mesh (MQ._V, MQ._F['body'], MQ._J) with the modelled hand"""
    Vr, Fr, Lr, nbr = model_right()
    S = MQ.S
    for s in sides:
        X = s.upper()
        _V = MQ._V
        wrist = np.array(MQ._J[f'{s}-hand'], float); elbow = np.array(MQ._J[f'{s}-elbow'], float)
        FJ = {f: [np.array(p[:]) / S for p in v] for f, v in MQ.finger_joints(s).items()}   # round-36 joints (dm)
        # ---- old hand size (round 36): length wrist -> farthest skin along the hand axis, palm breadth at the knuckles
        fax = wrist - elbow; fax /= np.linalg.norm(fax)
        used = np.unique(np.concatenate([np.array(f) for f in MQ._F['body']]))
        near = used[np.linalg.norm(_V[used] - wrist, axis=1) < 2.5]
        hax = FJ[3][0] - wrist; hax /= np.linalg.norm(hax)
        Ph = _V[near]; sh = (Ph - wrist) @ fax
        old_len = ((Ph[sh > 0] - wrist) @ hax).max()
        acr = FJ[5][0] - FJ[2][0]; acr /= np.linalg.norm(acr)
        kn = Ph[np.abs((Ph - FJ[3][0]) @ hax) < 0.06]
        old_wid = np.ptp(kn @ acr) if len(kn) else 0.0
        # ---- model in MakeHuman orientation: mirror for the left hand (MakeHuman l = +x)
        Vm = Vr.copy(); Fm = Fr.copy(); Jm = {f: [p.copy() for p in v] for f, v in Lr['J'].items()}
        wm = Lr['wrist'].copy(); fdm = Lr['fdir'].copy()
        mirror = (s == 'l')
        # decide by geometry: does the model's thumb sit on the same side as the old thumb, seen from the palm?
        if mirror:
            Vm[:, 0] *= -1; Fm = Fm[:, ::-1]; wm[0] *= -1; fdm[0] *= -1
            for f in Jm: Jm[f] = [p * np.array([-1, 1, 1]) for p in Jm[f]]
        A = np.array([wm] + [Jm[f][0] for f in (2, 3, 4, 5)])
        B = np.array([wrist] + [FJ[f][0] for f in (2, 3, 4, 5)])
        sc, R, t = _umeyama(A, B)
        T = lambda P: (sc * (R @ np.asarray(P).T)).T + t
        Vm = T(Vm); wm = T(wm[None])[0]; fdm = R @ fdm
        Jm = {f: [T(p[None])[0] for p in v] for f, v in Jm.items()}
        # exact wrist on the old wrist joint
        sh_ = wrist - wm; Vm += sh_; wm += sh_; Jm = {f: [p + sh_ for p in v] for f, v in Jm.items()}
        # straight wrist: turn the hand about the wrist so wrist -> middle knuckle lies on the forearm axis (0 flex, 0 deviation)
        if STRAIGHT:
            h0 = Jm[3][0] - wrist; h0 /= np.linalg.norm(h0)
            q = np.cross(h0, fax); sa = np.linalg.norm(q)
            if sa > 1e-9:
                q /= sa; ang = math.atan2(sa, h0 @ fax)
                Kq = np.array([[0, -q[2], q[1]], [q[2], 0, -q[0]], [-q[1], q[0], 0]])
                Rq = np.eye(3) + math.sin(ang) * Kq + (1 - math.cos(ang)) * Kq @ Kq
                Vm = wrist + (Vm - wrist) @ Rq.T; fdm = Rq @ fdm
                Jm = {f: [wrist + Rq @ (p - wrist) for p in v] for f, v in Jm.items()}
                print('handmodel %s: hand turned %.1f deg onto the forearm axis' % (X, math.degrees(ang)))
        # size: wrist -> middle fingertip skin = LEN_MM along the hand axis; breadth factor WID across
        hx = Jm[3][0] - wrist; hx /= np.linalg.norm(hx)
        cur_len = ((Vm - wrist) @ hx).max()
        k = (LEN_MM / 1000.0 / S) / cur_len
        Vm = wrist + (Vm - wrist) * k; Jm = {f: [wrist + (p - wrist) * k for p in v] for f, v in Jm.items()}
        if WID != 1.0:
            ac = Jm[5][0] - Jm[2][0]; ac -= hx * (ac @ hx); ac /= np.linalg.norm(ac)
            Vm = Vm + np.outer((Vm - wrist) @ ac, ac) * (WID - 1)
            Jm = {f: [p + ac * ((p - wrist) @ ac) * (WID - 1) for p in v] for f, v in Jm.items()}
        # forearm: swing the model's forearm stub onto the old forearm axis (blend from the wrist toward the cut)
        sproj = (Vm - wrist) @ fax
        q = np.cross(fdm, fax); sa = np.linalg.norm(q); ca = fdm @ fax
        if sa > 1e-6:
            q /= sa; ang = math.atan2(sa, ca)
            w = np.clip(-sproj / 0.2, 0, 1); w = w * w * (3 - 2 * w)
            for i in np.nonzero(w > 0)[0]:
                a_ = ang * w[i]; p = Vm[i] - wrist
                Vm[i] = wrist + p * math.cos(a_) + np.cross(q, p) * math.sin(a_) + q * (q @ p) * (1 - math.cos(a_))
            sproj = (Vm - wrist) @ fax
        # ---- cut the old arm: drop base faces whose vertices all lie past the cut plane (near this wrist)
        Fb = MQ._F['body']
        dist_w = np.linalg.norm(_V - wrist, axis=1)
        sd = (_V - wrist) @ fax
        past = (sd > -CUT) & (dist_w < 2.5)
        keep = [f for f in Fb if not all(past[i] for i in f)]
        dropped = len(Fb) - len(keep)
        # the old forearm edge loop near the cut (the boundary loop closest to the cut plane, around this forearm)
        loops = _loops(None, keep)
        cand = [L for L in loops if len(L) > 6 and np.all(dist_w[L] < 2.5)]
        Lmh = min(cand, key=lambda L: abs(np.mean(sd[L]) + CUT))
        # ---- new hand: keep faces whose vertices all lie distal of (cut - gap)
        okv = sproj > (-CUT + GAP + 0.0)
        Fk = [list(f) for f in Fm if all(okv[i] for i in f)]
        uh = np.unique(np.concatenate([np.array(f) for f in Fk]))
        rm = -np.ones(len(Vm), int); rm[uh] = np.arange(len(uh)) + len(_V)
        Vh = Vm[uh]
        Fh = [[int(rm[i]) for i in f] for f in Fk]
        hloops = _loops(None, Fh)
        Lh = min(hloops, key=lambda L: np.mean(((Vh[np.array(L) - len(_V)] - wrist) @ fax)))
        # ---- match the new forearm cross-section to the old one near the seam
        def frame(c):
            u = np.cross(fax, [0.0, 0.0, 1.0]); u /= np.linalg.norm(u); v = np.cross(fax, u); return u, v
        u, v = frame(None)
        Pmh = _V[Lmh]; cm = Pmh.mean(0)
        Ph_ = Vh[np.array(Lh) - len(_V)]; ch = Ph_.mean(0)
        def polar(P, c):
            d = P - c; d = d - np.outer(d @ fax, fax); return np.arctan2(d @ v, d @ u), np.linalg.norm(d, axis=1)
        tm, rmh = polar(Pmh, cm); th_, rh = polar(Ph_, ch)
        def interp(tq, ts, rs):
            o = np.argsort(ts); ts, rs = ts[o], rs[o]
            ts2 = np.concatenate([ts - 2 * np.pi, ts, ts + 2 * np.pi]); rs2 = np.concatenate([rs, rs, rs])
            return np.interp(tq, ts2, rs2)
        sh_h = (Vh - wrist) @ fax; s_edge = np.mean((Ph_ - wrist) @ fax)
        wv = np.clip(1 - (sh_h - s_edge) / BLEND, 0, 1); wv = wv * wv * (3 - 2 * wv)
        dc = (cm - ch) - fax * ((cm - ch) @ fax)
        Vh = Vh + np.outer(wv, dc)
        tq, rq = polar(Vh, ch + dc)
        ratio = interp(tq, tm, rmh) / np.maximum(interp(tq, th_, rh), 1e-6)
        d_ = Vh - (ch + dc); d_ = d_ - np.outer(d_ @ fax, fax)
        Vh = Vh + d_ * ((ratio - 1) * wv)[:, None]
        # ---- bridge the two loops (zipper by angle)
        newV = np.vstack([_V, Vh])
        Pa = newV[Lmh]; Pb = newV[Lh]
        ta, _ = polar(Pa, cm); tb, _ = polar(Pb, cm)
        # orient both loops the same way (increasing angle)
        def orient(L, t):
            dtt = np.angle(np.exp(1j * (np.roll(t, -1) - t)))
            if dtt.sum() < 0: L = L[::-1]; t = t[::-1]
            i0 = int(np.argmin(np.mod(t, 2 * np.pi))); return L[i0:] + L[:i0], np.concatenate([t[i0:], t[:i0]])
        La, ta = orient(list(Lmh), ta); Lb, tb = orient(list(Lh), tb)
        ua = np.unwrap(ta); ua -= ua[0]; ub = np.unwrap(tb); ub -= ub[0]
        ia = ib = 0; tri = []
        na, nbb = len(La), len(Lb)
        while ia < na or ib < nbb:
            a0, a1 = La[ia % na], La[(ia + 1) % na]; b0, b1 = Lb[ib % nbb], Lb[(ib + 1) % nbb]
            nexta = ua[ia + 1] if ia + 1 < na else 2 * np.pi
            nextb = ub[ib + 1] if ib + 1 < nbb else 2 * np.pi
            if ib >= nbb or (ia < na and nexta <= nextb):
                tri.append([a0, a1, b0]); ia += 1
            else:
                tri.append([a0, b1, b0]); ib += 1
        # winding by edges: a bridge triangle must run each shared edge opposite to its neighbour face
        def runs(faces, x, y):
            for f in faces:
                if x in f and y in f:
                    i = f.index(x); return f[(i + 1) % len(f)] == y
            return None
        if runs(keep, La[0], La[1]):          # old face runs a0->a1, the bridge [a0,a1,b0] would too: flip the bridge
            tri = [t[::-1] for t in tri]
        b_dir = runs([t for t in tri if Lb[0] in t and Lb[1] in t], Lb[0], Lb[1])   # bridge direction on b0-b1
        h_dir = runs(Fh, Lb[0], Lb[1])
        if h_dir is not None and b_dir is not None and h_dir == b_dir:
            Fh = [f[::-1] for f in Fh]
        MQ._V = newV
        MQ._F['body'] = keep + Fh + tri
        # ---- seam smoothing (umbrella operator, verts within 1.6 cm of the seam band)
        allF = MQ._F['body']
        nbs = {}
        sv = (newV - wrist) @ fax
        mid = 0.5 * (np.mean(sv[La]) + np.mean(sv[Lb]))
        zone = np.nonzero((np.abs(sv - mid) < 0.16) & (np.linalg.norm(newV - wrist, axis=1) < 1.6))[0]
        zs = set(zone.tolist())
        for f in allF:
            if not any(i in zs for i in f): continue
            for a, b in zip(f, f[1:] + f[:1]):
                nbs.setdefault(a, set()).add(b); nbs.setdefault(b, set()).add(a)
        W = np.clip(1 - np.abs(sv - mid) / 0.16, 0, 1)
        for _ in range(SMOOTH):
            P = MQ._V.copy()
            for i in zone:
                nn_ = list(nbs.get(i, ()))
                if nn_: P[i] = MQ._V[i] + 0.5 * W[i] * (MQ._V[nn_].mean(0) - MQ._V[i])
            MQ._V = P
        # ---- joint table from the new mesh
        for f in range(1, 6):
            for j in range(4):
                MQ._J[f'{s}-finger-{f}-{j + 1}'] = Jm[f][j].copy()
        MQ._J[f'{s}-hand-2'] = wrist + (Jm[3][0] - wrist) * 0.75
        MQ._J[f'{s}-hand-3'] = wrist + (Jm[2][0] - wrist) * 0.75
        new_len = ((Vh - wrist) @ (Jm[3][0] - wrist) / np.linalg.norm(Jm[3][0] - wrist)).max()
        ac = Jm[5][0] - Jm[2][0]; ac /= np.linalg.norm(ac); hx = Jm[3][0] - wrist; hx /= np.linalg.norm(hx)
        knn = Vh[np.abs((Vh - Jm[3][0]) @ hx) < 0.06]
        print('handmodel %s: dropped %d old hand faces, added %d verts / %d faces + %d bridge tris; old loop %d, new loop %d; '
              'length old %.0f new %.0f mm, knuckle breadth old %.0f new %.0f mm, scale %.4f' % (
                  X, dropped, len(Vh), len(Fh), len(tri), len(La), len(Lb), old_len * 100, new_len * 100, old_wid * 100,
                  np.ptp(knn @ ac) * 100, sc * k))
    MQ._ADJ = None
    MQ._sync_J()
    MQ._PIVCACHE.clear()
