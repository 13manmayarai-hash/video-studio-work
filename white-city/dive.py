# 10-second dive: high hold over the street, dive past the towers, chase a taxi, enter its cabin.
import bpy, bmesh, math
import numpy as np
from mathutils import Vector, Euler
import top

A = top.GRID_A
CA, SA = math.cos(A), math.sin(A)
LZ = top.LAND_Z
FWD = Vector((CA, SA, 0)); SIDE = Vector((-SA, CA, 0))   # +u forward, +v left

def clear_street_trees(uc, vc, half=11.0, urange=(-400, 400)):
    """remove tree blobs standing in the hero street so the camera can fly down it"""
    for name in ('trees_dark', 'trees_light'):
        ob = bpy.data.objects.get(name)
        if not ob: continue
        bm = bmesh.new(); bm.from_mesh(ob.data)
        kill = []
        for v in bm.verts:
            u = v.co.x * CA + v.co.y * SA; w = -v.co.x * SA + v.co.y * CA
            if abs(w - vc) < half + 6 and urange[0] < u - uc < urange[1]:
                kill.append(v)
        bmesh.ops.delete(bm, geom=kill, context='VERTS')
        bm.to_mesh(ob.data); bm.free()

def M(name, col, rough=0.5, metal=0.0, alpha=None, emit=None, estr=0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if alpha is not None:
        b.inputs['Alpha'].default_value = alpha
        b.inputs['Transmission Weight'].default_value = 0.0
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = estr
    return m

def part(parent, name, mesh_fn, mat, smooth=False, bevel=0.0):
    bm = bmesh.new(); mesh_fn(bm)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(mat)
    if smooth: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = parent
    if bevel:
        md = o.modifiers.new('b', 'BEVEL'); md.width = bevel; md.segments = 3; md.limit_method = 'ANGLE'
        o.modifiers.new('ws', 'WEIGHTED_NORMAL');
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    return o

def cube(cx, cy, cz, sx, sy, sz):
    def f(bm):
        r = bmesh.ops.create_cube(bm, size=1.0)
        for v in r['verts']: v.co = Vector((cx + v.co.x * sx, cy + v.co.y * sy, cz + v.co.z * sz))
    return f

def quad(pts):
    def f(bm):
        bm.faces.new([bm.verts.new(p) for p in pts])
    return f

def sphere(cx, cy, cz, r, sx=1, sy=1, sz=1):
    def f(bm):
        r_ = bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=r)
        for v in r_['verts']: v.co = Vector((cx + v.co.x * sx, cy + v.co.y * sy, cz + v.co.z * sz))
    return f

def build_taxi():
    """detailed taxi in local coords: +x forward, +y left, z up from road. Right-hand drive (driver on -y)."""
    root = bpy.data.objects.new('hero_taxi', None); bpy.context.scene.collection.objects.link(root)
    yel = M('hero_yellow', (0.85, 0.55, 0.03), 0.3)
    blk = M('hero_black', (0.015, 0.015, 0.017), 0.4)
    glass = M('hero_glass', (0.6, 0.65, 0.7), 0.05, alpha=0.18)
    trim = M('hero_trim', (0.5, 0.5, 0.52), 0.3, 0.8)
    seat = M('hero_seat', (0.10, 0.10, 0.11), 0.7)
    dash = M('hero_dash', (0.05, 0.05, 0.055), 0.6)
    clay = M('hero_clay', (0.80, 0.80, 0.80), 0.6)
    shirt = M('hero_shirt', (0.08, 0.12, 0.25), 0.8)
    light = M('hero_tail', (0.6, 0.02, 0.02), 0.3, emit=(1, 0.05, 0.02), estr=4)
    head_l = M('hero_head', (1, 0.95, 0.85), 0.3, emit=(1, 0.95, 0.85), estr=6)
    # lower body shell (open top so the cabin shows through the glass)
    part(root, 'tx_body', cube(0, 0, 0.36, 4.6, 1.82, 0.18), yel, bevel=0.05)
    for y in (-0.87, 0.87):
        part(root, 'tx_door', cube(0, y, 0.74, 4.6, 0.08, 0.58), yel, bevel=0.03)
    part(root, 'tx_hood', cube(1.75, 0, 0.74, 1.1, 1.82, 0.58), yel, bevel=0.05)
    part(root, 'tx_trunk', cube(-1.85, 0, 0.74, 0.9, 1.82, 0.58), yel, bevel=0.05)
    part(root, 'tx_bumper_r', cube(-2.33, 0, 0.5, 0.12, 1.84, 0.22), trim, bevel=0.03)
    part(root, 'tx_bumper_f', cube(2.33, 0, 0.5, 0.12, 1.84, 0.22), trim, bevel=0.03)
    for x in (-1.45, 1.45):
        for y in (-0.86, 0.86):
            def wheel(bm, x=x, y=y):
                r = bmesh.ops.create_cone(bm, cap_ends=True, segments=24, radius1=0.34, radius2=0.34, depth=0.24)
                for v in r['verts']:
                    co = v.co.copy(); v.co = Vector((x + co.x, y + co.z, 0.34 + co.y))
            part(root, 'tx_wheel', wheel, blk, smooth=True)
    for y in (-0.62, 0.62):
        part(root, 'tx_tail', cube(-2.31, y, 0.82, 0.04, 0.34, 0.12), light)
        part(root, 'tx_headl', cube(2.31, y, 0.82, 0.04, 0.3, 0.1), head_l)
    # cabin: pillars, roof, glass
    zb, zt = 1.03, 1.47
    for (x, y) in ((-1.25, 0.8), (-1.25, -0.8), (0.95, 0.8), (0.95, -0.8), (-0.15, 0.82), (-0.15, -0.82)):
        part(root, 'tx_pillar', cube(x, y, (zb + zt) / 2, 0.09, 0.07, zt - zb), yel)
    part(root, 'tx_roof', cube(-0.15, 0, zt + 0.03, 2.35, 1.64, 0.06), yel, bevel=0.03)
    part(root, 'tx_headliner', cube(-0.15, 0, 1.43, 2.25, 1.62, 0.02), M('hero_liner', (0.35, 0.34, 0.32), 0.9))
    part(root, 'tx_sign', cube(-0.2, 0, zt + 0.13, 0.5, 0.28, 0.14), M('hero_sign', (0.95, 0.9, 0.6), 0.4, emit=(1, 0.85, 0.4), estr=2))
    # windscreens and side glass (thin quads)
    part(root, 'tx_glass_r', quad([(-1.32, -0.78, zb), (-1.32, 0.78, zb), (-1.2, 0.78, zt), (-1.2, -0.78, zt)]), glass)
    part(root, 'tx_glass_f', quad([(1.05, -0.78, zb), (0.92, -0.78, zt), (0.92, 0.78, zt), (1.05, 0.78, zb)]), glass)
    for y in (-0.84, 0.84):
        part(root, 'tx_glass_s', quad([(-1.2, y, zb), (0.92, y, zb), (0.92, y, zt), (-1.2, y, zt)]), glass)
    # floor and interior
    part(root, 'tx_floor', cube(-0.1, 0, 0.46, 2.6, 1.66, 0.04), seat)
    for y in (-0.42, 0.42):
        part(root, 'tx_seat_base', cube(0.15, y, 0.56, 0.55, 0.55, 0.16), seat, bevel=0.04)
        part(root, 'tx_seat_back', cube(-0.18, y, 0.84, 0.14, 0.52, 0.5), seat, bevel=0.04)
    part(root, 'tx_rear_bench', cube(-0.85, 0, 0.56, 0.6, 1.5, 0.16), seat, bevel=0.04)
    part(root, 'tx_rear_back', cube(-1.12, 0, 0.82, 0.14, 1.5, 0.46), seat, bevel=0.04)
    part(root, 'tx_dash', cube(0.85, 0, 0.9, 0.35, 1.6, 0.2), dash, bevel=0.03)
    def wheel_ring(bm):
        r = bmesh.ops.create_circle(bm, cap_ends=False, segments=32, radius=0.19)
        ring = bmesh.ops.extrude_edge_only(bm, edges=bm.edges[:])
        for v in [e for e in ring['geom'] if isinstance(e, bmesh.types.BMVert)]: v.co *= 0.82
        for v in bm.verts:
            co = v.co.copy(); v.co = Vector((0.55 - co.z * 0.3, -0.42 + co.x, 0.95 + co.y * 0.95))
    part(root, 'tx_steer', wheel_ring, dash, smooth=True)
    # driver: white clay mannequin like the rest of the model, dark shirt
    part(root, 'drv_torso', cube(-0.04, -0.42, 0.84, 0.26, 0.46, 0.52), shirt, bevel=0.1)
    part(root, 'drv_neck', sphere(-0.03, -0.42, 1.13, 0.055, 1, 1, 1.4), clay, smooth=True)
    part(root, 'drv_head', sphere(-0.01, -0.42, 1.25, 0.105, 1.05, 0.9, 1.15), clay, smooth=True)
    for y in (-0.62, -0.22):
        part(root, 'drv_arm', cube(0.22, y, 0.93, 0.44, 0.1, 0.1), shirt, bevel=0.04)
    for o in root.children:
        o.visible_shadow = True
    return root

class Dive:
    def __init__(self, ts, N=240, fps=24):
        self.ts, self.N, self.fps = ts, N, fps
        self.uc, self.vc = ts.uc, ts.vc
        self.lane_v = self.vc - 3.0
        # hero shares its lane's speed so it never runs into the traffic around it
        lane_cars = [c for c in ts.cars if abs(c[4] - self.lane_v) < 0.01]
        self.speed = lane_cars[0][3] if lane_cars else 11.0
        L = lane_cars[0][5] if lane_cars else 1400
        self.u_end = 150.0                         # taxi position (rel. to crossing) at t = 10 s
        self.u0 = self.u_end - self.speed * (N / fps)
        t_hero0 = self.u0 + L / 2                  # same lane parameter as TopShot
        for c in lane_cars:
            dt = (c[1] - t_hero0 + L / 2) % L - L / 2
            if -40 < dt < 25:
                c[0].location.z = -50
                ts.cars.remove(c)
        mask = ts.masks[self.lane_v]
        import hero as HR
        self.hero = HR.Hero()
        self.taxi = self.hero.root
        self.cam_path()

    def taxi_u(self, s): return self.u0 + self.speed * s

    def W3(self, u, v, z):
        p = top.W(self.uc + u, self.vc + v); return Vector((p.x, p.y, z))

    def cam_path(self):
        fps, N = self.fps, self.N
        s = np.arange(N) / fps
        # absolute keys for the high hold and the dive (u, v, z, pitch in degrees: 0 = straight down, 90 = level)
        ka = [(0.0, -70, 0, 720, 0), (2.0, -48, 0, 700, 0), (3.4, -5, 0, 470, 18), (4.6, 45, 0, 170, 48), (6.0, self.taxi_u(6) - 22, -1.5, 9, 80)]
        # keys relative to the taxi for the chase and the entry (du behind taxi centre, v, z, pitch)
        kr = [(6.0, -22, -1.5, 9, 80), (7.2, -12, -3.0, 3.4, 86), (8.5, -6.5, -3.0, 1.9, 89),
              (9.2, -3.0, -3.0, 1.18, 88), (10.0, -0.5, -2.92, 1.12, 76)]
        def interp(keys, t):
            ts_ = np.array([k[0] for k in keys]); vals = np.array([k[1:] for k in keys], float)
            out = np.zeros((len(t), vals.shape[1]))
            for j in range(vals.shape[1]):
                out[:, j] = np.interp(t, ts_, vals[:, j])
            return out
        a = interp(ka, s); r = interp(kr, s)
        rel = s >= 6.0
        U = np.where(rel, self.taxi_u(s) + r[:, 0], a[:, 0])
        V = np.where(rel, r[:, 1], a[:, 1]); Z = np.where(rel, r[:, 2], a[:, 2]); P = np.where(rel, r[:, 3], a[:, 3])
        # smooth the joins; keep the last 0.8 s exact so the end frame sits inside the cabin
        def smooth(x, sig):
            k = np.arange(-3 * sig, 3 * sig + 1); g = np.exp(-k * k / (2 * sig * sig)); g /= g.sum()
            xp = np.pad(x, 3 * sig, mode='edge'); return np.convolve(xp, g, mode='valid')
        # smooth in a frame that moves with the taxi after 6 s, so the chase stays locked
        Ur = U - np.where(rel, self.taxi_u(s), 0)
        self.U = smooth(U, 7); self.V = smooth(V, 7); self.P = smooth(P, 6)
        Zs = np.exp(smooth(np.log(np.maximum(Z, 0.5)), 7)); self.Z = Zs
        tail = s >= 9.0
        self.U[tail] = U[tail]; self.V[tail] = V[tail]; self.Z[tail] = Z[tail]; self.P[tail] = P[tail]

    def update(self, cam, f):
        s = f / self.fps
        tu = self.taxi_u(s)
        p = self.W3(tu, self.lane_v - self.vc, top.LAND_Z)
        self.taxi.location = p
        self.taxi.rotation_euler = (0, 0, A)
        self.hero.update(f, self.fps)
        cam.location = self.W3(self.U[f], self.V[f], top.LAND_Z + self.Z[f])
        cam.rotation_euler = (math.radians(self.P[f]), 0, A - math.pi / 2)
        cam.data.lens = 22 if s < 8.8 else 22 - 5 * min(1, (s - 8.8) / 1.2)
        cam.data.shift_y = 0; cam.data.clip_start = 0.03; cam.data.clip_end = 6000
