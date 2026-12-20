# White architectural-model city, built procedurally in Blender (bpy 5.3) from scratch.
# usage: python3 city.py -- '{"mode":"wb"|"cycles","res":[w,h],"samples":96,"out":"path.png","blend":"path.blend","cam":"ref"}'
import bpy, bmesh, math, random, sys, json
import numpy as np
from mathutils import Vector

args = json.loads(sys.argv[sys.argv.index('--') + 1]) if '--' in sys.argv else {}
MODE = args.get('mode', 'wb')
RES = args.get('res', [1080, 800])
SAMPLES = args.get('samples', 96)
OUT = args.get('out', '/tmp/city.png')
BLEND = args.get('blend')
CAM = args.get('cam', 'ref')
SEED = args.get('seed', 7)
rng = np.random.default_rng(SEED)
random.seed(SEED)

bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene

LAND_Z = 2.5

# ---------------------------------------------------------------- helpers
def catmull(points, step=8.0):
    P = [np.array(p, float) for p in points]
    P = [P[0] + (P[0] - P[1])] + P + [P[-1] + (P[-1] - P[-2])]
    out = []
    for i in range(1, len(P) - 2):
        p0, p1, p2, p3 = P[i - 1], P[i], P[i + 1], P[i + 2]
        n = max(2, int(np.linalg.norm(p2 - p1) / step))
        for k in range(n):
            t = k / n
            t2, t3 = t * t, t * t * t
            out.append(0.5 * ((2 * p1) + (-p0 + p2) * t + (2 * p0 - 5 * p1 + 4 * p2 - p3) * t2 + (-p0 + 3 * p1 - 3 * p2 + p3) * t3))
    out.append(P[-2])
    return np.array(out)

def cumlen(path):
    d = np.linalg.norm(np.diff(path, axis=0), axis=1)
    return np.concatenate([[0], np.cumsum(d)])

def seg_dist(pts, path):
    """min distance of pts (N,2) to polyline path (M,2); returns dist, arclen param"""
    a = path[:-1]; b = path[1:]; ab = b - a
    L = cumlen(path)
    ab2 = (ab ** 2).sum(1) + 1e-9
    best = np.full(len(pts), 1e18); bs = np.zeros(len(pts))
    for i0 in range(0, len(a), 64):
        A = a[i0:i0 + 64]; AB = ab[i0:i0 + 64]; AB2 = ab2[i0:i0 + 64]
        ap = pts[:, None, :] - A[None]
        t = np.clip((ap * AB[None]).sum(2) / AB2[None], 0, 1)
        proj = A[None] + t[..., None] * AB[None]
        d = np.linalg.norm(pts[:, None, :] - proj, axis=2)
        j = d.argmin(1); dm = d[np.arange(len(pts)), j]
        upd = dm < best
        best[upd] = dm[upd]
        seglen = np.sqrt(AB2[j])
        bs[upd] = (L[i0 + j] + t[np.arange(len(pts)), j] * seglen)[upd]
    return best, bs

def pip(pts, poly):
    poly = np.asarray(poly, float)
    x = pts[:, 0]; y = pts[:, 1]
    inside = np.zeros(len(pts), bool)
    j = len(poly) - 1
    for i in range(len(poly)):
        xi, yi = poly[i]; xj, yj = poly[j]
        cond = ((yi > y) != (yj > y)) & (x < (xj - xi) * (y - yi) / (yj - yi + 1e-12) + xi)
        inside ^= cond
        j = i
    return inside

class Acc:
    def __init__(s): s.v = []; s.f = []; s.n = 0
    def add(s, verts, faces):
        s.v.append(np.asarray(verts, float)); s.f.extend([[i + s.n for i in f] for f in faces]); s.n += len(verts)
    def obj(s, name, mat, smooth=False, bevel=0.0):
        if s.n == 0: return None
        me = bpy.data.meshes.new(name)
        me.from_pydata(np.concatenate(s.v).tolist(), [], s.f)
        me.update()
        if smooth:
            me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
        o = bpy.data.objects.new(name, me); scene.collection.objects.link(o)
        o.data.materials.append(mat)
        if bevel > 0:
            m = o.modifiers.new('bev', 'BEVEL'); m.width = bevel; m.segments = 1; m.limit_method = 'ANGLE'
            m.angle_limit = math.radians(40)
        return o

def box(acc, cx, cy, w, d, h, z0, ang):
    c, s = math.cos(ang), math.sin(ang)
    loc = []
    for (dx, dy) in ((-w/2, -d/2), (w/2, -d/2), (w/2, d/2), (-w/2, d/2)):
        loc.append((cx + dx * c - dy * s, cy + dx * s + dy * c))
    v = [(x, y, z0) for x, y in loc] + [(x, y, z0 + h) for x, y in loc]
    f = [(4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
    acc.add(v, f)

def prism(acc, cx, cy, rx, ry, h, z0, ang, n=28, rot0=0.0):
    c, s = math.cos(ang), math.sin(ang)
    ring = []
    for k in range(n):
        t = rot0 + 2 * math.pi * k / n
        dx, dy = rx * math.cos(t), ry * math.sin(t)
        ring.append((cx + dx * c - dy * s, cy + dx * s + dy * c))
    v = [(x, y, z0) for x, y in ring] + [(x, y, z0 + h) for x, y in ring]
    f = [tuple(range(n, 2 * n))] + [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
    acc.add(v, f)

# ---------------------------------------------------------------- materials
def haze_mix(nt, shader_out, out_node):
    """mix the surface toward a white glow with distance from camera (aerial perspective)"""
    ld = nt.nodes.new('ShaderNodeCameraData')
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 3400; mr.inputs['From Max'].default_value = 8500
    mr.inputs['To Max'].default_value = 0.72
    nt.links.new(ld.outputs['View Distance'], mr.inputs['Value'])
    em = nt.nodes.new('ShaderNodeEmission'); em.inputs['Color'].default_value = (0.93, 0.95, 0.97, 1); em.inputs['Strength'].default_value = 1.0
    mx = nt.nodes.new('ShaderNodeMixShader')
    nt.links.new(mr.outputs['Result'], mx.inputs[0]); nt.links.new(shader_out, mx.inputs[1]); nt.links.new(em.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out_node.inputs['Surface'])

def make_mat(name, color, rough=0.75, pattern=None, bump_noise=0.0, wb=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial')
    b = nt.nodes.new('ShaderNodeBsdfPrincipled')
    b.inputs['Base Color'].default_value = (*color, 1); b.inputs['Roughness'].default_value = rough
    m.diffuse_color = (*(wb or color), 1)
    if pattern:
        tc = nt.nodes.new('ShaderNodeTexCoord')
        sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sep.inputs[0])
        if pattern == 'h':
            src = sep.outputs['Z']; period = 3.6; lw = 0.22
        else:
            ad = nt.nodes.new('ShaderNodeMath'); ad.operation = 'ADD'
            nt.links.new(sep.outputs['X'], ad.inputs[0]); nt.links.new(sep.outputs['Y'], ad.inputs[1])
            src = ad.outputs[0]; period = 2.4; lw = 0.25
        dv = nt.nodes.new('ShaderNodeMath'); dv.operation = 'DIVIDE'; dv.inputs[1].default_value = period
        nt.links.new(src, dv.inputs[0])
        fr = nt.nodes.new('ShaderNodeMath'); fr.operation = 'FRACT'; nt.links.new(dv.outputs[0], fr.inputs[0])
        lt = nt.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = lw
        nt.links.new(fr.outputs[0], lt.inputs[0])
        mixc = nt.nodes.new('ShaderNodeMix'); mixc.data_type = 'RGBA'
        mixc.inputs['A'].default_value = (*color, 1)
        mixc.inputs['B'].default_value = (color[0] * 0.55, color[1] * 0.57, color[2] * 0.6, 1)
        nt.links.new(lt.outputs[0], mixc.inputs['Factor']); nt.links.new(mixc.outputs['Result'], b.inputs['Base Color'])
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.25; bp.inputs['Distance'].default_value = 0.1
        nt.links.new(lt.outputs[0], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    if bump_noise:
        tc = nt.nodes.new('ShaderNodeTexCoord')
        nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = bump_noise; nz.inputs['Detail'].default_value = 6
        nt.links.new(tc.outputs['Object'], nz.inputs['Vector'])
        bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = 0.18
        nt.links.new(nz.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs[0], b.inputs['Normal'])
    haze_mix(nt, b.outputs[0], out)
    return m

M = {
    'white':  make_mat('clay_white', (0.84, 0.85, 0.86), 0.7),
    'hstripe': make_mat('clay_floors', (0.82, 0.83, 0.85), 0.45, 'h'),
    'vstripe': make_mat('clay_fins', (0.80, 0.82, 0.84), 0.5, 'v'),
    'glass':  make_mat('clay_glass', (0.60, 0.64, 0.69), 0.22, 'h'),
    'roof':   make_mat('clay_roof', (0.74, 0.75, 0.76), 0.8),
    'land':   make_mat('land', (0.20, 0.205, 0.21), 0.85),
    'road':   make_mat('road', (0.14, 0.145, 0.15), 0.8),
    'rail':   make_mat('rail', (0.10, 0.105, 0.11), 0.5),
    'edge':   make_mat('base_edge', (0.70, 0.71, 0.72), 0.8),
    'lawn':   make_mat('lawn', (0.26, 0.55, 0.075), 0.9, bump_noise=0.4, wb=(0.35, 0.65, 0.2)),
    'tree':   make_mat('tree', (0.13, 0.36, 0.035), 0.85, bump_noise=1.6, wb=(0.2, 0.5, 0.1)),
    'tree2':  make_mat('tree_light', (0.21, 0.47, 0.06), 0.85, bump_noise=1.6, wb=(0.3, 0.6, 0.15)),
    'water':  make_mat('water', (0.40, 0.43, 0.46), 0.4, bump_noise=0.08),
}

for nd in M['water'].node_tree.nodes:
    if nd.type == 'BUMP': nd.inputs['Strength'].default_value = 0.45
    if nd.type == 'TEX_NOISE': nd.inputs['Detail'].default_value = 3
# ---------------------------------------------------------------- layout (metres, camera looks north / +Y)
RIVER = catmull([(-1000, 3600), (-1020, 1200), (-975, 400), (-1000, -300), (-1050, -720)], 20)
RIVER_HW = 48

MAIN = [(-952, 3600), (-972, 1200), (-927, 400), (-952, -300), (-1000, -660),
        (-880, -640), (-700, -655), (-420, -700), (-230, -680), (-180, -810), (90, -840), (160, -690),
        (360, -660), (600, -480), (850, -270), (1150, -170), (1600, -130), (4000, -100), (4000, 3600)]
PENIN = [(-1048, 3600), (-1068, 1200), (-1023, 400), (-1048, -300), (-1100, -730), (-1380, -790),
         (-1700, -770), (-2100, -700), (-4500, -640), (-4500, 3600)]
ISLANDS = [((-820, -1010), 270, 105, 0.22), ((-430, -930), 120, 60, -0.1), ((1350, -1050), 380, 170, 0.35)]

def ellipse_poly(c, rx, ry, a, n=40):
    return [(c[0] + rx * math.cos(t) * math.cos(a) - ry * math.sin(t) * math.sin(a),
             c[1] + rx * math.cos(t) * math.sin(a) + ry * math.sin(t) * math.cos(a)) for t in np.linspace(0, 2 * math.pi, n, endpoint=False)]
ISL_POLYS = [ellipse_poly(*i) for i in ISLANDS]

# corridors: (name, control pts, half-width profile, kind, elevation)
RING_CP = [(1700, -170), (1100, -270), (800, -380), (480, -545), (60, -600), (-330, -555), (-590, -360), (-660, -40),
           (-590, 330), (-330, 600), (80, 720), (560, 730), (1050, 660), (1700, 560)]
RING = catmull(RING_CP, 8)
RING_L = cumlen(RING)
def ring_hw(s):
    # wide rail bundle along the south, narrower motorway around west/north
    u = s / RING_L[-1]
    return np.interp(u, [0, 0.15, 0.3, 0.42, 0.55, 0.75, 1.0], [55, 70, 78, 62, 48, 44, 40])

ROADS = [
    ('nw',   catmull([(-480, 520), (-900, 690), (-1500, 860), (-2600, 1020), (-4200, 1200)], 10), 16, 'road', 'river'),
    ('wbr',  catmull([(-640, -420), (-820, -560), (-1200, -700), (-2000, -870), (-3400, -1100)], 10), 13, 'road', 'bridge'),
    ('se',   catmull([(80, -580), (260, -720), (560, -960), (900, -1300), (1400, -1900)], 10), 15, 'road', 'bridge'),
    ('ramp1', catmull([(-120, -560), (120, -690), (330, -760), (520, -930)], 8), 5, 'road', 'bridge'),
    ('ramp2', catmull([(420, -560), (380, -720), (420, -860), (640, -1060)], 8), 5, 'road', 'bridge'),
    ('spur', catmull([(-520, -420), (-260, -300), (0, -270), (240, -320), (520, -480)], 8), 11, 'rail', 'flat'),
    ('east', catmull([(700, -340), (900, 0), (1000, 350), (1060, 680), (1150, 1400), (1300, 2600)], 10), 14, 'road', 'flat'),
    ('north', catmull([(-120, 690), (-80, 1300), (0, 2200), (60, 3600)], 10), 14, 'road', 'flat'),
]

# core polygon: inside of the ring, closed on the east by the east road
CORE = [tuple(p) for p in RING[(RING[:, 0] < 760) | (np.abs(RING[:, 1]) < 0)]]
core_idx = np.where(RING[:, 0] < 980)[0]
CORE = [tuple(p) for p in RING[core_idx[0]:core_idx[-1] + 1]]
CORE = CORE + [(1000, 350)]

CORE_PARKS = [((-260, -160), 70), ((140, -190), 55), ((470, 300), 55), ((-430, 250), 45), ((60, 140), 30)]
NE_PARK = [(330, 830), (560, 870), (900, 880), (1040, 830), (980, 960), (700, 1010), (420, 960)]
WEST_PARK_N = 470

# ---------------------------------------------------------------- zone classification
def on_land(p):
    inl = pip(p, MAIN) | pip(p, PENIN)
    for poly in ISL_POLYS: inl |= pip(p, poly)
    return inl

def corridor_d(p):
    """returns (min clearance to any corridor edge  (negative = inside), ring dist, ring hw)"""
    dr, sr = seg_dist(p, RING)
    hwr = ring_hw(sr)
    clear = dr - hwr
    for name, path, hw, kind, elev in ROADS:
        d, _ = seg_dist(p, path)
        clear = np.minimum(clear, d - hw)
    return clear, dr, hwr

def zones(p):
    z = np.full(len(p), 'low', dtype=object)
    land = on_land(p)
    clear, dr, hwr = corridor_d(p)
    incore = pip(p, CORE)
    x, y = p[:, 0], p[:, 1]
    z[incore] = 'core'
    z[incore & (y < -330)] = 'south'
    east = (~incore) & (x > 600) & (y > -250) & (y < 640)
    z[east] = 'mid'
    harbor = (~incore) & (y > 640) & (x > 300)
    z[harbor] = 'harbor'
    z[pip(p, NE_PARK)] = 'park'
    west = (~incore) & (x < -560) & (y < WEST_PARK_N) & (x > -1060)
    z[west] = 'park'
    pen = (x < -1040) & (y < 120)
    z[pen] = 'park'
    southstrip = (~incore) & (y < -300) & (x > -1000)
    z[southstrip] = 'park'
    for poly in ISL_POLYS: z[pip(p, poly)] = 'park'
    for (c, r) in CORE_PARKS:
        z[(x - c[0]) ** 2 + (y - c[1]) ** 2 < r * r] = 'park'
    verge = (((dr - hwr < 38) & ~incore) | ((dr - hwr < 14) & incore)) & (dr - hwr >= 0)
    z[verge & (z != 'park')] = 'verge'
    z[clear < 4] = 'corr'
    z[~land] = 'water'
    return z, clear

# ---------------------------------------------------------------- land + water
def extrude_poly(acc, poly, z0, z1):
    n = len(poly)
    v = [(x, y, z0) for x, y in poly] + [(x, y, z1) for x, y in poly]
    f = [tuple(range(n, 2 * n))] + [(k, (k + 1) % n, n + (k + 1) % n, n + k) for k in range(n)]
    acc.add(v, f)

land = Acc()
mainp = catmull(MAIN[5:-2], 15).tolist()
MAINS = [p for p in MAIN[:5]] + [tuple(q) for q in mainp] + MAIN[-2:]
extrude_poly(land, MAINS, -3, LAND_Z)
extrude_poly(land, PENIN, -3, LAND_Z)
for poly in ISL_POLYS: extrude_poly(land, poly, -3, LAND_Z)
land.obj('land', M['land'], bevel=0.6)

water = Acc()
water.add([(-9000, -9000, 0), (9000, -9000, 0), (9000, 9000, 0), (-9000, 9000, 0)], [(0, 1, 2, 3)])
water.obj('water', M['water'])

# ---------------------------------------------------------------- corridors (ribbons)
road_acc, rail_acc, pier_acc, edge_acc = Acc(), Acc(), Acc(), Acc()

def ribbon(acc, path, off0, off1, zfun, thick=0.8):
    d = np.gradient(path, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]
    nrm = np.stack([-d[:, 1], d[:, 0]], 1)
    s = cumlen(path)
    zt = zfun(s)
    a = path + nrm * off0; b = path + nrm * off1
    n = len(path)
    v = np.concatenate([np.c_[a, zt], np.c_[b, zt], np.c_[a, zt - thick], np.c_[b, zt - thick]])
    f = []
    for i in range(n - 1):
        f.append((i, i + 1, n + i + 1, n + i))                        # top
        f.append((2 * n + i, 2 * n + i + 1, i + 1, i))                 # side a
        f.append((n + i, n + i + 1, 3 * n + i + 1, 3 * n + i))         # side b
    acc.add(v, f)

def piers(path, zfun, every=45, w=3.0, off=0.0):
    s = cumlen(path)
    d = np.gradient(path, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]
    nrm = np.stack([-d[:, 1], d[:, 0]], 1)
    for t in np.arange(every / 2, s[-1], every):
        i = np.searchsorted(s, t); i = min(i, len(path) - 1)
        z = float(zfun(np.array([t]))[0])
        if z > LAND_Z + 2.5:
            q = path[i] + nrm[i] * off
            prism(pier_acc, q[0], q[1], w / 2, w / 2, z - 0.8, -1, 0, n=10)

def flatz(h): return lambda s: np.full_like(s, LAND_Z + h, dtype=float)

def bridge_z(path, h, ramp=150, land_check=True):
    s = cumlen(path); L = s[-1]
    def f(q):
        u = np.minimum(q / ramp, 1.0)
        return LAND_Z + 0.4 + (h - 0.4) * (3 * u * u - 2 * u * u * u)
    return f

# ring corridor: lanes across the width
def ring_lanes():
    s = RING_L
    hw = ring_hw(s)
    # lanes defined as fractions of half-width: (f0, f1, kind, elevated-section)
    lanes = []
    f = -1.0
    pattern = ['road', 'road', 'gap', 'rail', 'rail', 'rail', 'gap', 'road', 'road', 'gap', 'rail', 'rail', 'gap', 'road', 'road', 'road']
    step = 2.0 / len(pattern)
    for k, kind in enumerate(pattern):
        lanes.append((f + step * k, f + step * (k + 1) - step * 0.18, kind, k))
    d = np.gradient(RING, axis=0); d /= np.linalg.norm(d, axis=1)[:, None]
    nrm = np.stack([-d[:, 1], d[:, 0]], 1)
    for f0, f1, kind, k in lanes:
        if kind == 'gap': continue
        a = RING + nrm * (hw * f0)[:, None]; b = RING + nrm * (hw * f1)[:, None]
        # elevated motorway on the outer two road lanes over parts of the loop
        if k in (14, 15):
            def zf(q, L=RING_L[-1]):
                u = q / L
                e = np.clip((np.sin(u * 2 * math.pi * 2.5 + 0.7) - 0.2) * 2.0, 0, 1)
                return LAND_Z + 0.5 + 11 * e
        elif k in (0, 1):
            def zf(q, L=RING_L[-1]):
                u = q / L
                e = np.clip((np.sin(u * 2 * math.pi * 1.5 + 2.2) - 0.3) * 2.0, 0, 1)
                return LAND_Z + 0.5 + 9 * e
        else:
            zf = flatz(0.35 if kind == 'road' else 0.25)
        n = len(RING); zt = zf(s)
        thick = 0.9
        v = np.concatenate([np.c_[a, zt], np.c_[b, zt], np.c_[a, zt - thick], np.c_[b, zt - thick]])
        fl = []
        for i in range(n - 1):
            fl += [(i, i + 1, n + i + 1, n + i), (2 * n + i, 2 * n + i + 1, i + 1, i), (n + i, n + i + 1, 3 * n + i + 1, 3 * n + i)]
        (road_acc if kind == 'road' else rail_acc).add(v, fl)
        if kind == 'rail':
            for rf in (0.3, 0.7):
                mid = a + (b - a) * rf
                for o in (-0.75, 0.75):
                    q = mid + nrm * o
                    vv = np.concatenate([np.c_[q - nrm * 0.12, zt + 0.25], np.c_[q + nrm * 0.12, zt + 0.25]])
                    ff = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]
                    road_acc.add(vv, ff)
        if k in (0, 1, 14, 15):
            mid = (a + b) / 2
            for t in np.arange(20, s[-1], 42):
                i = min(np.searchsorted(s, t), n - 1)
                if zt[i] > LAND_Z + 3:
                    prism(pier_acc, mid[i][0], mid[i][1], 1.6, 1.6, zt[i] - 0.9 + 3, -3, 0, n=10)

ring_lanes()

for name, path, hw, kind, elev in ROADS:
    if elev == 'bridge':
        zf = bridge_z(path, 13 if name in ('se', 'wbr') else 9, ramp=120)
    elif elev == 'river':
        dr, _ = seg_dist(path, RIVER)
        sp = cumlen(path)
        bump = np.clip(1 - (dr - 40) / 120, 0, 1)
        zf = lambda q, sp=sp, bump=bump: LAND_Z + 0.35 + 6 * np.interp(q, sp, bump)
    else:
        zf = flatz(0.3)
    acc = road_acc if kind == 'road' else rail_acc
    nl = max(2, int(hw * 2 / 7.5))
    for k in range(nl):
        o0 = -hw + 2 * hw * k / nl; o1 = o0 + 2 * hw / nl - 1.0
        ribbon(acc, path, o0, o1, zf, thick=1.2 if elev == 'bridge' else 0.6)
    if elev in ('bridge', 'river'):
        for off in (-hw * 0.5, hw * 0.5):
            piers(path, zf, every=40, w=2.6, off=off)
    # parapet lines
    if elev == 'bridge':
        for o in (-hw - 0.4, hw):
            ribbon(edge_acc, path, o, o + 0.5, lambda q, zf=zf: zf(q) + 1.1, thick=1.1)

road_acc.obj('roads', M['road'], bevel=0.15)
rail_acc.obj('rail_beds', M['rail'])
pier_acc.obj('piers', M['white'], smooth=True)
edge_acc.obj('parapets', M['white'])

# river: lower water strip already provided by the gap between land polygons

# ---------------------------------------------------------------- lawns (cells)
CELL = 15.0
xs = np.arange(-4400, 4000, CELL) + CELL / 2
ys = np.arange(-2000, 3600, CELL) + CELL / 2
GX, GY = np.meshgrid(xs, ys)
cells = np.c_[GX.ravel(), GY.ravel()]
print('cells', len(cells), flush=True)
zc, clear_c = zones(cells)
print('zones done', flush=True)

lawn = Acc()
green = (zc == 'park') | (zc == 'verge')
gp = cells[green]
h = CELL / 2
for (x, y) in gp:
    lawn.add([(x - h, y - h, LAND_Z + 0.18), (x + h, y - h, LAND_Z + 0.18), (x + h, y + h, LAND_Z + 0.18), (x - h, y + h, LAND_Z + 0.18)], [(0, 1, 2, 3)])
lawn.obj('lawns', M['lawn'])

# ---------------------------------------------------------------- trees
# value noise for clustering
NZ = rng.random((80, 80))
def vnoise(x, y, scale=220.0):
    u = (x + 5000) / scale; v = (y + 5000) / scale
    i = np.floor(u).astype(int) % 79; j = np.floor(v).astype(int) % 79
    fu = u - np.floor(u); fv = v - np.floor(v)
    fu = fu * fu * (3 - 2 * fu); fv = fv * fv * (3 - 2 * fv)
    a = NZ[i, j]; b = NZ[i + 1, j]; c = NZ[i, j + 1]; d = NZ[i + 1, j + 1]
    return (a * (1 - fu) + b * fu) * (1 - fv) + (c * (1 - fu) + d * fu) * fv

bm = bmesh.new(); bmesh.ops.create_icosphere(bm, subdivisions=2, radius=1.0)
ICO_V = np.array([v.co[:] for v in bm.verts]); ICO_F = [[v.index for v in f.verts] for f in bm.faces]; bm.free()
ICO_F = np.array(ICO_F)

tree_pts = []
def scatter_trees(pts, zone_arr):
    nz = vnoise(pts[:, 0], pts[:, 1])
    dens = np.zeros(len(pts))
    dens[zone_arr == 'park'] = (0.10 + 1.9 * np.maximum(0, nz - 0.35))[zone_arr == 'park']
    dens[zone_arr == 'verge'] = (0.02 + 0.9 * np.maximum(0, nz - 0.45))[zone_arr == 'verge']
    k = rng.poisson(dens * 3.2)
    rep = np.repeat(pts, k, axis=0)
    rep = rep + rng.uniform(-h, h, rep.shape)
    return [tuple(p) for p in rep]

tp = scatter_trees(cells[green], zc[green])
print('trees in parks', len(tp), flush=True)

# ---------------------------------------------------------------- buildings
B = {k: Acc() for k in ('white', 'hstripe', 'vstripe', 'glass', 'roof')}
BC = {k: Acc() for k in ('white', 'hstripe', 'vstripe', 'glass')}   # smooth (curved)

PEAKS = [((-150, 280), 1.0, 260), ((200, 150), 0.85, 230), ((-360, 60), 0.8, 210), ((120, 470), 0.7, 170), ((480, 0), 0.75, 220), ((620, 300), 0.6, 200), ((-80, -120), 0.55, 200)]
def tower_h(x, y):
    g = 0.0
    for (c, a, r) in PEAKS:
        g = max(g, a * math.exp(-(((x - c[0]) ** 2 + (y - c[1]) ** 2) / (r * r))))
    return g

GRID_A = math.radians(24)
ca, sa = math.cos(GRID_A), math.sin(GRID_A)
def to_world(u, v): return (u * ca - v * sa, u * sa + v * ca)

def lot_ok(corners, want):
    z, cl = zones(np.array(corners))
    return all(zz == want or (want == 'core' and zz == 'south') for zz in z) and (cl > 6).all()

def add_roof_units(cx, cy, w, d, top, ang):
    if w < 8 or d < 8: return
    for _ in range(rng.integers(0, 4)):
        uw = rng.uniform(2, min(8, w * 0.4)); ud = rng.uniform(2, min(8, d * 0.4))
        ox = rng.uniform(-w / 2 + uw, w / 2 - uw) if w > 2 * uw else 0; oy = rng.uniform(-d / 2 + ud, d / 2 - ud) if d > 2 * ud else 0
        c, s = math.cos(ang), math.sin(ang)
        box(B['roof'], cx + ox * c - oy * s, cy + ox * s + oy * c, uw, ud, rng.uniform(1.5, 4), top, ang)

def facade():
    r = rng.random()
    return 'white' if r < 0.40 else ('hstripe' if r < 0.74 else ('vstripe' if r < 0.9 else 'glass'))

def tower(cx, cy, w, d, H, ang, z0=LAND_Z):
    st = rng.random()
    fm = facade()
    if H > 60 and st < 0.16:
        r = min(w, d) / 2 * rng.uniform(0.75, 0.95)
        el = rng.uniform(0.8, 1.15)
        prism(BC[fm], cx, cy, r, r * el, H, z0, ang, n=36)
        prism(B['roof'], cx, cy, r * 0.97, r * el * 0.97, 1.2, z0 + H, ang, n=36)
        return
    if H > 60 and st < 0.26:
        r = min(w, d) / 2 * 0.98
        prism(B[fm], cx, cy, r * 1.08, r * 1.08, H, z0, ang, n=8, rot0=math.pi / 8)
        prism(B['roof'], cx, cy, r * 0.8, r * 0.8, rng.uniform(3, 8), z0 + H, ang, n=8, rot0=math.pi / 8)
        return
    if H > 70 and st < 0.5:
        # setbacks
        h1 = H * rng.uniform(0.45, 0.7)
        box(B[fm], cx, cy, w, d, h1, z0, ang)
        w2, d2 = w * rng.uniform(0.6, 0.85), d * rng.uniform(0.6, 0.85)
        box(B[fm], cx, cy, w2, d2, H - h1, z0 + h1, ang)
        if rng.random() < 0.5:
            box(B[fm], cx, cy, w2 * 0.6, d2 * 0.6, H * 0.08, z0 + H, ang)
        add_roof_units(cx, cy, w2, d2, z0 + H, ang)
        return
    box(B[fm], cx, cy, w, d, H, z0, ang)
    if H > 40 and rng.random() < 0.35:
        box(B['roof'], cx, cy, w * 0.7, d * 0.7, rng.uniform(2, 6), z0 + H, ang)
    add_roof_units(cx, cy, w, d, z0 + H, ang)

core_trees = []
def build_district(urange, vrange, block, street, want, hfun, lotsplit, podium=False, keep=1.0):
    bs = block - street
    U, V = np.meshgrid(np.arange(urange[0], urange[1], block) + street / 2, np.arange(vrange[0], vrange[1], block) + street / 2)
    U = U.ravel(); V = V.ravel()
    def W(u, v): return np.stack([u * ca - v * sa, u * sa + v * ca], 1)
    pts = [W(U, V), W(U + bs, V), W(U + bs, V + bs), W(U, V + bs), W(U + bs / 2, V + bs / 2)]
    allp = np.concatenate(pts)
    # quick reject: centre must be within 6 km box
    zz, cl = zones(allp)
    N = len(U)
    zz = zz.reshape(5, N); cl = cl.reshape(5, N)
    if want == 'core':
        okz = np.isin(zz, ['core', 'south']).all(0)
    else:
        okz = (zz == want).all(0)
    okz &= (cl > (3 if want == 'core' else 6)).all(0)
    # quadrant fallback for blocks cut by corridors / zone edges
    hb = bs / 2
    qpts = []
    for (du, dv) in ((0, 0), (hb, 0), (0, hb), (hb, hb)):
        qpts += [W(U + du, V + dv), W(U + du + hb, V + dv), W(U + du + hb, V + dv + hb), W(U + du, V + dv + hb), W(U + du + hb / 2, V + dv + hb / 2)]
    qz, qc = zones(np.concatenate(qpts))
    qz = qz.reshape(4, 5, N); qc = qc.reshape(4, 5, N)
    if want == 'core':
        qok = np.isin(qz, ['core', 'south']).all(1)
    else:
        qok = (qz == want).all(1)
    qok &= (qc > (3 if want == 'core' else 6)).all(1)
    for idx in np.where(~okz & qok.any(0))[0]:
        if rng.random() > keep: continue
        for qi, (du, dv) in enumerate(((0, 0), (hb, 0), (0, hb), (hb, hb))):
            if not qok[qi, idx]: continue
            lx, ly = to_world(U[idx] + du + hb / 2, V[idx] + dv + hb / 2)
            H = hfun(lx, ly, qz[qi, 4, idx])
            if H <= 0: continue
            inset = rng.uniform(1.5, 3.5)
            tower(lx, ly, hb - 2 * inset, hb - 2 * inset, min(H, 120), GRID_A)
    for idx in np.where(okz)[0]:
        if rng.random() > keep: continue
        bu0, bv0 = U[idx], V[idx]
        corners = [tuple(p[idx]) for p in pts[:4]]
        cx, cy = pts[4][idx]
        zone_here = zz[4, idx]
        if want == 'core' and rng.random() < 0.08:
            for _ in range(rng.integers(4, 12)):
                core_trees.append((cx + rng.uniform(-bs / 2, bs / 2), cy + rng.uniform(-bs / 2, bs / 2)))
            lawn2.add([(*corners[0], LAND_Z + 0.2), (*corners[1], LAND_Z + 0.2), (*corners[2], LAND_Z + 0.2), (*corners[3], LAND_Z + 0.2)], [(0, 1, 2, 3)])
            continue
        n = lotsplit()
        sub = bs / n
        for i in range(n):
            for j in range(n):
                lu, lv = bu0 + i * sub, bv0 + j * sub
                lx, ly = to_world(lu + sub / 2, lv + sub / 2)
                H = hfun(lx, ly, zone_here)
                if H <= 0: continue
                inset = rng.uniform(1.5, 3.5)
                w = sub - 2 * inset; d = sub - 2 * inset
                if rng.random() < 0.3: w *= rng.uniform(0.6, 0.95)
                if rng.random() < 0.3: d *= rng.uniform(0.6, 0.95)
                if podium and H > 45:
                    ph = rng.uniform(10, 22)
                    box(B['white'], lx, ly, sub - 1.5, sub - 1.5, ph, LAND_Z, GRID_A)
                    tw, td = w * rng.uniform(0.72, 0.95), d * rng.uniform(0.72, 0.95)
                    tower(lx, ly, tw, td, H - ph, GRID_A, LAND_Z + ph)
                else:
                    tower(lx, ly, w, d, H, GRID_A)
        if rng.random() < 0.25 and want in ('core', 'mid'):
            for t in np.linspace(0.05, 0.95, 6):
                core_trees.append(to_world(bu0 + t * bs, bv0 - street * 0.3))

lawn2 = Acc()

def h_core(x, y, zn):
    g = tower_h(x, y)
    if zn == 'south':
        return rng.uniform(8, 30) * (1.8 if rng.random() < 0.12 else 1)
    r = rng.random()
    if r < 0.05 + 0.30 * g:
        H = 85 + 220 * g * rng.uniform(0.45, 1.05)
        if rng.random() < 0.08: H *= 1.25
    elif r < 0.45:
        H = rng.uniform(8, 22)
    else:
        H = rng.uniform(20, 55) * (1 + 0.5 * g)
    if y > 520: H = min(H, 70)
    return H

def h_low(x, y, zn):
    if rng.random() < 0.06: return 0
    return rng.uniform(5, 16) * (2.2 if rng.random() < 0.05 else 1)

def h_mid(x, y, zn):
    return rng.uniform(16, 60) * (1.8 if rng.random() < 0.1 else 1)

def h_harbor(x, y, zn):
    return rng.uniform(6, 14) if rng.random() < 0.55 else 0

print('building core', flush=True)
build_district((-1400, 1400), (-1400, 1400), 74, 20, 'core', h_core, lambda: int(rng.choice([1, 2, 2, 2])), podium=True)
print('building mid', flush=True)
build_district((-400, 2600), (-2200, 1200), 66, 17, 'mid', h_mid, lambda: int(rng.choice([1, 2, 2])))
print('building low', flush=True)
build_district((-3600, 3600), (-3600, 3600), 52, 10, 'low', h_low, lambda: int(rng.choice([2, 3, 3, 4])))
print('building harbor', flush=True)
build_district((-400, 3400), (-2400, 3400), 90, 18, 'harbor', h_harbor, lambda: int(rng.choice([1, 2])), keep=0.7)

# a few landmark low buildings in the parks (as in the picture)
for (cx, cy, w, d, hh, a) in [(-1290, -450, 120, 45, 14, 0.35), (-820, -470, 70, 30, 10, 0.3), (-760, -980, 60, 26, 9, 0.22),
                               (-60, -760, 70, 32, 12, 0.1), (-450, -920, 40, 18, 7, -0.1), (-880, 80, 60, 30, 10, 0.2)]:
    box(B['white'], cx, cy, w, d, hh, LAND_Z, a)
    box(B['roof'], cx, cy, w * 0.6, d * 0.5, 2.5, LAND_Z + hh, a)
# stadium ring far north
for k in range(3):
    prism(BC['white'], 380, 1650, 150 - k * 14, 110 - k * 14, 14 + k * 6, LAND_Z + k * 0.01, 0.4, n=48)

for k, acc in B.items():
    acc.obj('bld_' + k, M[k], bevel=0.25)
for k, acc in BC.items():
    acc.obj('bldc_' + k, M[k], smooth=True)
lawn2.obj('plazas', M['lawn'])

# trees mesh
tp = tp + core_trees
print('trees total', len(tp), flush=True)
TV = []; TF = []; TV2 = []; TF2 = []; n1 = n2 = 0
for (x, y) in tp:
    blobs = 1 if rng.random() < 0.55 else int(rng.integers(2, 4))
    r0 = rng.uniform(3.2, 6.5)
    light = rng.random() < 0.35
    for b_ in range(blobs):
        r = r0 * rng.uniform(0.7, 1.0)
        ox, oy = (rng.uniform(-r0, r0), rng.uniform(-r0, r0)) if b_ else (0, 0)
        v = ICO_V * np.array([r, r, r * 0.95]) + np.array([x + ox, y + oy, LAND_Z + 0.3 + r * 1.05])
        if light: TV2.append(v); TF2.append(ICO_F + n2); n2 += len(v)
        else: TV.append(v); TF.append(ICO_F + n1); n1 += len(v)

def mk_tree_obj(name, V, F, mat):
    if not V: return
    me = bpy.data.meshes.new(name)
    vv = np.concatenate(V).astype(np.float32); ff = np.concatenate(F).astype(np.int32)
    me.vertices.add(len(vv)); me.vertices.foreach_set('co', vv.ravel())
    me.loops.add(ff.size); me.loops.foreach_set('vertex_index', ff.ravel())
    me.polygons.add(len(ff)); me.polygons.foreach_set('loop_start', np.arange(0, ff.size, 3, dtype=np.int32))
    me.update(); me.validate()
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    o = bpy.data.objects.new(name, me); scene.collection.objects.link(o); o.data.materials.append(mat)

mk_tree_obj('trees_dark', TV, TF, M['tree'])
mk_tree_obj('trees_light', TV2, TF2, M['tree2'])

# ---------------------------------------------------------------- camera + light
def look(cam, loc, tgt):
    cam.location = loc
    d = Vector(tgt) - Vector(loc)
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()

camd = bpy.data.cameras.new('cam'); camd.lens = args.get('lens', 32); camd.clip_end = 30000; camd.clip_start = 5
cam = bpy.data.objects.new('cam', camd); scene.collection.objects.link(cam); scene.camera = cam
CAMS = {
    'ref': ((-120, -2350, 1850), (40, 380, 0)),
}
cl, ct = CAMS.get(CAM, CAMS['ref'])
cl = args.get('cam_loc', cl); ct = args.get('cam_tgt', ct)
look(cam, cl, ct)
camd.shift_x = args.get('shift_x', 0.0); camd.shift_y = args.get('shift_y', 0.0)

sun_d = bpy.data.lights.new('sun', 'SUN'); sun_d.energy = args.get('sun', 3.2); sun_d.angle = math.radians(args.get('sun_angle', 6))
sun = bpy.data.objects.new('sun', sun_d); scene.collection.objects.link(sun)
sun.rotation_euler = (math.radians(args.get('sun_tilt', 42)), 0, math.radians(args.get('sun_az', -128)))

world = bpy.data.worlds.new('w'); scene.world = world; world.use_nodes = True
bg = world.node_tree.nodes['Background']
bg.inputs['Color'].default_value = (0.86, 0.9, 0.95, 1); bg.inputs['Strength'].default_value = args.get('sky', 0.9)

scene.render.resolution_x, scene.render.resolution_y = RES
scene.render.resolution_percentage = 100
scene.render.filepath = OUT
scene.render.image_settings.file_format = 'PNG'
scene.view_settings.view_transform = 'AgX'
try: scene.view_settings.look = args.get('look', 'AgX - Medium High Contrast')
except Exception: pass
scene.view_settings.exposure = args.get('exposure', 0.35)

if MODE == 'wb':
    scene.render.engine = 'BLENDER_WORKBENCH'
    sh = scene.display.shading
    sh.light = 'STUDIO'; sh.color_type = 'MATERIAL'; sh.show_shadows = True; sh.show_cavity = True
    scene.view_settings.view_transform = 'Standard'
else:
    scene.render.engine = 'CYCLES'
    scene.cycles.device = 'CPU'
    scene.cycles.samples = SAMPLES
    scene.cycles.use_denoising = True
    scene.cycles.max_bounces = 4; scene.cycles.diffuse_bounces = 3; scene.cycles.glossy_bounces = 2
    scene.cycles.transparent_max_bounces = 2; scene.cycles.transmission_bounces = 1
    scene.render.threads_mode = 'AUTO'

if BLEND:
    bpy.ops.wm.save_as_mainfile(filepath=BLEND, compress=True)
    print('SAVED', BLEND, flush=True)
if not args.get('norender'):
    bpy.ops.render.render(write_still=True)
    print('RENDERED', OUT, flush=True)
