# Straight-down street shot with moving cars, for the white city.
import bpy, bmesh, math, random
import numpy as np
from mathutils import Vector

GRID_A = math.radians(24)
CA, SA = math.cos(GRID_A), math.sin(GRID_A)
LAND_Z = 2.5
BLOCK, STREET, U0 = 74.0, 20.0, -1400.0

def W(u, v): return Vector((u * CA - v * SA, u * SA + v * CA, 0))

def mat(name, col, rough=0.4, metal=0.0, emit=None):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = 3
    return m

def car_mesh(name, body, glass):
    bm = bmesh.new()
    def cube(cx, cy, cz, sx, sy, sz, mi):
        r = bmesh.ops.create_cube(bm, size=1.0)
        for v in r['verts']:
            v.co = Vector((cx + v.co.x * sx, cy + v.co.y * sy, cz + v.co.z * sz))
        for f in {f for v in r['verts'] for f in v.link_faces}:
            f.material_index = mi
    cube(0, 0, 0.55, 4.5, 1.85, 0.7, 0)          # body
    cube(-0.2, 0, 1.15, 2.4, 1.6, 0.55, 1)       # cabin (glass)
    cube(-0.2, 0, 1.43, 2.1, 1.5, 0.04, 0)       # roof
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(body); me.materials.append(glass)
    return me

def bus_mesh(name, body, glass):
    bm = bmesh.new()
    r = bmesh.ops.create_cube(bm, size=1.0)
    for v in r['verts']: v.co = Vector((v.co.x * 12, v.co.y * 2.5, 1.6 + v.co.z * 3.0))
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    me.materials.append(body)
    return me

def is_street(sc, dg, p):
    hit, loc, nrm, idx, ob, mtx = sc.ray_cast(dg, Vector((p.x, p.y, 900)), Vector((0, 0, -1)))
    return hit and ob is not None and ob.name in ('land', 'road_paint') and loc.z < LAND_Z + 0.3

class TopShot:
    def __init__(self, sc, iu=23, iv=24, seed=11):
        rng = random.Random(seed)
        self.sc = sc
        self.uc = U0 + iu * BLOCK; self.vc = U0 + iv * BLOCK
        dg = bpy.context.evaluated_depsgraph_get()
        glass = mat('car_glass', (0.03, 0.035, 0.04), 0.08)
        bodies = [mat('car_white', (0.85, 0.85, 0.86), 0.3), mat('car_silver', (0.45, 0.46, 0.48), 0.3, 0.6),
                  mat('car_black', (0.02, 0.02, 0.022), 0.25), mat('car_taxi', (0.85, 0.55, 0.03), 0.35),
                  mat('car_red', (0.45, 0.03, 0.03), 0.3), mat('car_blue', (0.05, 0.12, 0.35), 0.3)]
        weights = [0.32, 0.22, 0.16, 0.18, 0.06, 0.06]
        import hero as HR
        COLORS = [('white', (0.8, 0.8, 0.8)), ('silver', (0.42, 0.43, 0.45)), ('black', (0.012, 0.012, 0.014)),
                  ('taxi', (0.95, 0.62, 0.02)), ('red', (0.42, 0.02, 0.02)), ('blue', (0.03, 0.08, 0.28))]
        KW = [('sedan', 0.34), ('hatchback', 0.22), ('suv', 0.16), ('coupe', 0.1), ('minivan', 0.1), ('pickup', 0.08)]
        self.lengths = {k: HR.car_length(k) for k, _ in KW}
        def pick():
            ci = rng.choices(range(len(COLORS)), weights)[0]
            kind = 'sedan' if COLORS[ci][0] == 'taxi' else rng.choices([k for k, _ in KW], [w for _, w in KW])[0]
            return HR.painted_mesh(kind, COLORS[ci][1], COLORS[ci][0]), self.lengths[kind]
        paint = mat('road_paint', (0.75, 0.75, 0.73), 0.6)
        self.cars = []   # (obj, lane_u0 start, dir, speed, v_off, length)
        col = bpy.data.collections.new('traffic'); sc.collection.children.link(col)
        def add_obj(me, p, ang):
            o = bpy.data.objects.new('car', me); col.objects.link(o)
            o.location = (p.x, p.y, LAND_Z); o.rotation_euler = (0, 0, ang)
            return o
        # paint: lane dashes and crosswalks near the shot
        bm = bmesh.new()
        def quad(cu, cv, su, sv):
            vs = [bm.verts.new((W(cu + du, cv + dv).x, W(cu + du, cv + dv).y, LAND_Z + 0.04)) for du, dv in ((-su/2, -sv/2), (su/2, -sv/2), (su/2, sv/2), (-su/2, sv/2))]
            bm.faces.new(vs)
        R = 700
        for k in range(-10, 11):
            vs_ = self.vc + k * BLOCK      # streets running along u (horizontal in frame)
            us_ = self.uc + k * BLOCK      # streets running along v
            for t in np.arange(-R, R, 9.0):
                for off in (-4, 4):
                    if abs(((self.uc + t) - self.uc + BLOCK / 2) % BLOCK - BLOCK / 2) > 13:
                        quad(self.uc + t, vs_ + off, 3.0, 0.25)
                    if abs(((self.vc + t) - self.vc + BLOCK / 2) % BLOCK - BLOCK / 2) > 13:
                        quad(us_ + off, self.vc + t, 0.25, 3.0)
                quad(self.uc + t, vs_, 9.0, 0.3) if abs(((self.uc + t) - self.uc + BLOCK / 2) % BLOCK - BLOCK / 2) > 13 else None
            for j in range(-10, 11):
                cu, cv = self.uc + k * BLOCK, self.vc + j * BLOCK
                for s in np.arange(-8, 8.1, 1.6):
                    quad(cu + 12, cv + s, 3.5, 0.7); quad(cu - 12, cv + s, 3.5, 0.7)
                    quad(cu + s, cv + 12, 0.7, 3.5); quad(cu + s, cv - 12, 0.7, 3.5)
        me = bpy.data.meshes.new('paint'); bm.to_mesh(me); bm.free(); me.materials.append(paint)
        po = bpy.data.objects.new('road_paint', me); col.objects.link(po)
        # moving traffic on the horizontal streets (along u), queued traffic on the vertical ones.
        # All street tests run before any car exists, so cars never block each other's tests.
        L = 2 * R
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        self.masks = {}
        moving = []
        for k in range(-6, 7):
            vs_ = self.vc + k * BLOCK
            for lane, (off, d) in enumerate(((-7.0, 1), (-3.0, 1), (3.0, -1), (7.0, -1))):
                vline = vs_ + off
                mask = np.array([is_street(sc, dg, W(self.uc - R + t, vline)) for t in np.arange(0, L, 1.0)])
                self.masks[vline] = mask
                speed = rng.uniform(9, 13) * (0.85 if abs(off) > 5 else 1.0)
                t = rng.uniform(0, 20)
                while t < L:
                    me_, ln = pick()
                    moving.append((me_, t, d, speed, vline, ln))
                    t += ln + rng.uniform(6, 30)
        queued = []
        for k in range(-10, 11):
            us_ = self.uc + k * BLOCK
            for j in range(-6, 7):
                cv = self.vc + j * BLOCK
                for off, d in ((-7.0, 1), (-3.0, 1), (3.0, -1), (7.0, -1)):
                    n = rng.randint(0, 5)
                    pos = cv - d * 15
                    for _ in range(n):
                        p = W(us_ + off, pos)
                        me_, _ = pick()
                        if is_street(sc, dg, p) and is_street(sc, dg, p + W(0, 2.5)) and is_street(sc, dg, p - W(0, 2.5)):
                            queued.append((me_, p, GRID_A + math.pi / 2 + (0 if d > 0 else math.pi)))
                        pos -= d * rng.uniform(6.2, 8)
        for me_, p, ang in queued:
            add_obj(me_, p, ang)
        for me_, t, d, speed, vline, ln in moving:
            o = add_obj(me_, W(self.uc - R + t, vline), GRID_A + (0 if d > 0 else math.pi))
            self.cars.append((o, t, d, speed, vline, L, ln))

    def update(self, f, fps=24):
        sec = f / fps
        for (o, t0, d, speed, vline, L, ln) in self.cars:
            t = (t0 + d * speed * sec) % L
            mask = self.masks[vline]
            idx = np.arange(int(t - ln / 2 - 1), int(t + ln / 2 + 2)) % len(mask)
            ok = bool(mask[idx].all())
            p = W(self.uc - L / 2 + t, vline)
            o.location = (p.x, p.y, LAND_Z if ok else -50)

    def camera(self, cam, f, N=240):
        u = f / (N - 1); e = u * u * (3 - 2 * u)
        c = W(self.uc - 35 + 70 * e, self.vc)
        cam.location = (c.x, c.y, 660 - 50 * e)
        cam.rotation_euler = (0, 0, GRID_A + math.radians(-2 + 4 * e))
        cam.data.lens = 65; cam.data.shift_y = 0; cam.data.clip_end = 5000
