# Hero taxi for the dive: real sedan body (CC BY car pack), lit cabin with dashboard displays and indicators,
# and the mannequin driver from Rajiv's reference. Car-local axes: +x forward, +y left, z up from the road.
import bpy, bmesh, math, os, sys
import numpy as np
from mathutils import Vector, Matrix, Euler
HERE = os.path.dirname(os.path.abspath(__file__))
CARS = os.path.join(HERE, 'assets', 'cars.blend')
WHEEL_BACK = float(os.environ.get('WHEELBACK', '0.07'))   # round 30: steering wheel moved toward the driver along its axis (0.11); round 32: 0.07 with the more upright wheel
WHEEL_TILT = float(os.environ.get('WHEELTILT', '0.35'))   # round 32: wheel axis rise (z per unit toward the driver; was 0.55 = 29 deg, now 19 deg, a more upright wheel) so the hands hold it at 9-and-3 with straight wrists
DRV_SCALE = 0.91
FLIP = {'hatchback', 'suv', 'pickup'}          # these face -x in the pack
KINDS = ['sedan', 'coupe', 'hatchback', 'minivan', 'suv', 'pickup']

def load_meshes():
    have = {k: bpy.data.meshes.get('car_' + k) for k in KINDS}
    need = [('car_' + k) for k, m in have.items() if m is None]
    if need:
        with bpy.data.libraries.load(CARS, link=False) as (src, dst):
            dst.meshes = [n for n in src.meshes if n in need]
    out = {}
    for k in KINDS:
        me = bpy.data.meshes['car_' + k]
        if k in FLIP and not me.get('flipped'):
            me.transform(Matrix.Rotation(math.pi, 4, 'Z')); me['flipped'] = 1
        out[k] = me
    return out

def paint_material(base, rgb, name, backface=None, metal=0.35):
    """keep the pack's body texture detail, recolour it; optional dark interior on back faces"""
    m = base.copy(); m.name = name; nt = m.node_tree
    b = [n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'][0]
    tex = [n for n in nt.nodes if n.type == 'TEX_IMAGE']
    src = None
    for l in nt.links:
        if l.to_node == b and l.to_socket.name == 'Base Color': src = l.from_socket
    bw = nt.nodes.new('ShaderNodeRGBToBW')
    if src is not None: nt.links.new(src, bw.inputs[0])
    else: bw.inputs[0].default_value = (0.8, 0.8, 0.8, 1)
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.0; mr.inputs['From Max'].default_value = 0.6
    mr.inputs['To Min'].default_value = 0.25; mr.inputs['To Max'].default_value = 1.0
    nt.links.new(bw.outputs[0], mr.inputs['Value'])
    mul = nt.nodes.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1
    nt.links.new(mr.outputs[0], mul.inputs[6]); mul.inputs[7].default_value = (*rgb, 1)
    out = mul.outputs[2]
    nt.links.new(out, b.inputs['Base Color'])
    b.inputs['Metallic'].default_value = 0.0; b.inputs['Roughness'].default_value = 0.62
    b.inputs['Coat Weight'].default_value = 0.0
    if backface is not None:
        # inside the cabin the shell reads as dark matte trim: back faces, or anything within the cabin box
        outn = [n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'][0]
        dif = nt.nodes.new('ShaderNodeBsdfDiffuse'); dif.inputs['Color'].default_value = (*backface, 1)
        geo = nt.nodes.new('ShaderNodeNewGeometry'); tc = nt.nodes.new('ShaderNodeTexCoord')
        sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sep.inputs[0])
        def rng(sock, lo, hi):
            a1 = nt.nodes.new('ShaderNodeMath'); a1.operation = 'GREATER_THAN'; a1.inputs[1].default_value = lo; nt.links.new(sock, a1.inputs[0])
            a2 = nt.nodes.new('ShaderNodeMath'); a2.operation = 'LESS_THAN'; a2.inputs[1].default_value = hi; nt.links.new(sock, a2.inputs[0])
            m_ = nt.nodes.new('ShaderNodeMath'); m_.operation = 'MULTIPLY'; nt.links.new(a1.outputs[0], m_.inputs[0]); nt.links.new(a2.outputs[0], m_.inputs[1])
            return m_.outputs[0]
        ay = nt.nodes.new('ShaderNodeMath'); ay.operation = 'ABSOLUTE'; nt.links.new(sep.outputs['Y'], ay.inputs[0])
        ins = rng(sep.outputs['X'], -1.45, 1.0)
        for sock in (rng(ay.outputs[0], -1, 0.6), rng(sep.outputs['Z'], 0.25, 1.2)):
            mm = nt.nodes.new('ShaderNodeMath'); mm.operation = 'MULTIPLY'; nt.links.new(ins, mm.inputs[0]); nt.links.new(sock, mm.inputs[1]); ins = mm.outputs[0]
        mxv = nt.nodes.new('ShaderNodeMath'); mxv.operation = 'MAXIMUM'; nt.links.new(ins, mxv.inputs[0]); nt.links.new(geo.outputs['Backfacing'], mxv.inputs[1])
        ms = nt.nodes.new('ShaderNodeMixShader')
        nt.links.new(mxv.outputs[0], ms.inputs[0]); nt.links.new(b.outputs[0], ms.inputs[1]); nt.links.new(dif.outputs[0], ms.inputs[2])
        nt.links.new(ms.outputs[0], outn.inputs['Surface'])
    return m

_painted = {}
def painted_mesh(kind, rgb, key):
    k = (kind, key)
    if k in _painted: return _painted[k]
    src = load_meshes()[kind]
    me = src.copy(); me.name = f'car_{kind}_{key}'
    for i, m in enumerate(me.materials):
        if m.name.startswith('Body'):
            me.materials[i] = paint_material(m, rgb, f'paint_{kind}_{key}', metal=0.5 if max(rgb) < 0.3 else 0.3)
    _painted[k] = me
    return me

def car_length(kind):
    me = load_meshes()[kind]
    xs = [v.co.x for v in me.vertices]; return max(xs) - min(xs)

# ----------------------------------------------------------------------------------------------- hero
def M(name, col, rough=0.5, metal=0.0, emit=None, estr=0.0, alpha=None, trans=0.0):
    m = bpy.data.materials.new(name); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    if emit: b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = estr
    if alpha is not None: b.inputs['Alpha'].default_value = alpha
    if trans: b.inputs['Transmission Weight'].default_value = trans
    return m

def add(parent, name, fn, mat, smooth=False, bevel=0.0):
    bm = bmesh.new(); fn(bm)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    if isinstance(mat, list):
        for m in mat: me.materials.append(m)
    else: me.materials.append(mat)
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); o.parent = parent
    if smooth or bevel: me.polygons.foreach_set('use_smooth', [True] * len(me.polygons))
    if bevel:
        md = o.modifiers.new('b', 'BEVEL'); md.width = bevel; md.segments = 3; md.limit_method = 'ANGLE'
        o.modifiers.new('wn', 'WEIGHTED_NORMAL')
    return o

def box(c, s, rot=(0, 0, 0)):
    def f(bm):
        r = bmesh.ops.create_cube(bm, size=1.0)
        R = Euler(rot).to_matrix()
        for v in r['verts']: v.co = Vector(c) + R @ Vector((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2]))
    return f

def disc(c, r, normal, depth=0.004, seg=40):
    def f(bm):
        res = bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r, depth=depth)
        q = Vector((0, 0, 1)).rotation_difference(Vector(normal).normalized())
        for v in res['verts']: v.co = Vector(c) + q @ v.co
    return f

def ring(c, r, minor, normal, seg=48):
    def f(bm):
        q = Vector((0, 0, 1)).rotation_difference(Vector(normal).normalized())
        rings = []
        for i in range(seg):
            a = 2 * math.pi * i / seg
            ctr = Vector((r * math.cos(a), r * math.sin(a), 0))
            loop = []
            for j in range(10):
                b = 2 * math.pi * j / 10
                p = ctr + ctr.normalized() * (minor * math.cos(b)) + Vector((0, 0, minor * math.sin(b)))
                loop.append(bm.verts.new(Vector(c) + q @ p))
            rings.append(loop)
        for i in range(seg):
            A, B = rings[i], rings[(i + 1) % seg]
            for j in range(10):
                bm.faces.new((A[j], A[(j + 1) % 10], B[(j + 1) % 10], B[j]))
    return f

def screen_material(name, kind):
    """emissive display faces drawn in nodes: gauges, a navigation map, the taxi meter"""
    m = bpy.data.materials.new(name); nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); em = nt.nodes.new('ShaderNodeEmission')
    tc = nt.nodes.new('ShaderNodeTexCoord')
    if kind == 'nav':
        # dark map with glowing street grid and a route line
        sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sep.inputs[0])
        wv1 = nt.nodes.new('ShaderNodeTexWave'); wv1.bands_direction = 'X'; wv1.inputs['Scale'].default_value = 7; wv1.wave_profile = 'SAW'
        wv2 = nt.nodes.new('ShaderNodeTexWave'); wv2.bands_direction = 'Y'; wv2.inputs['Scale'].default_value = 5; wv2.wave_profile = 'SAW'
        for w in (wv1, wv2): nt.links.new(tc.outputs['Generated'], w.inputs['Vector']); w.inputs['Distortion'].default_value = 0.4
        g1 = nt.nodes.new('ShaderNodeMath'); g1.operation = 'GREATER_THAN'; g1.inputs[1].default_value = 0.93; nt.links.new(wv1.outputs['Fac'], g1.inputs[0])
        g2 = nt.nodes.new('ShaderNodeMath'); g2.operation = 'GREATER_THAN'; g2.inputs[1].default_value = 0.93; nt.links.new(wv2.outputs['Fac'], g2.inputs[0])
        mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; nt.links.new(g1.outputs[0], mx.inputs[0]); nt.links.new(g2.outputs[0], mx.inputs[1])
        cm = nt.nodes.new('ShaderNodeMix'); cm.data_type = 'RGBA'
        cm.inputs['A'].default_value = (0.01, 0.02, 0.05, 1); cm.inputs['B'].default_value = (0.25, 0.45, 0.8, 1)
        nt.links.new(mx.outputs[0], cm.inputs['Factor'])
        # route: a bright band in the middle column
        d = nt.nodes.new('ShaderNodeMath'); d.operation = 'SUBTRACT'; d.inputs[1].default_value = 0.45; nt.links.new(sep.outputs['X'], d.inputs[0])
        ab = nt.nodes.new('ShaderNodeMath'); ab.operation = 'ABSOLUTE'; nt.links.new(d.outputs[0], ab.inputs[0])
        lt = nt.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0.03; nt.links.new(ab.outputs[0], lt.inputs[0])
        rm = nt.nodes.new('ShaderNodeMix'); rm.data_type = 'RGBA'; rm.inputs['B'].default_value = (0.1, 0.9, 1.0, 1)
        nt.links.new(lt.outputs[0], rm.inputs['Factor']); nt.links.new(cm.outputs['Result'], rm.inputs['A'])
        nt.links.new(rm.outputs['Result'], em.inputs['Color']); em.inputs['Strength'].default_value = 2.5
    elif kind == 'gauge':
        # dial face: dark centre, glowing tick ring
        sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sep.inputs[0])
        vx = nt.nodes.new('ShaderNodeMath'); vx.operation = 'SUBTRACT'; vx.inputs[1].default_value = 0.5; nt.links.new(sep.outputs['X'], vx.inputs[0])
        vy = nt.nodes.new('ShaderNodeMath'); vy.operation = 'SUBTRACT'; vy.inputs[1].default_value = 0.5; nt.links.new(sep.outputs['Y'], vy.inputs[0])
        cv = nt.nodes.new('ShaderNodeCombineXYZ'); nt.links.new(vx.outputs[0], cv.inputs[0]); nt.links.new(vy.outputs[0], cv.inputs[1])
        ln = nt.nodes.new('ShaderNodeVectorMath'); ln.operation = 'LENGTH'; nt.links.new(cv.outputs[0], ln.inputs[0])
        at = nt.nodes.new('ShaderNodeMath'); at.operation = 'ARCTAN2'; nt.links.new(vy.outputs[0], at.inputs[0]); nt.links.new(vx.outputs[0], at.inputs[1])
        tk = nt.nodes.new('ShaderNodeMath'); tk.operation = 'MULTIPLY'; tk.inputs[1].default_value = 30 / (2 * math.pi); nt.links.new(at.outputs[0], tk.inputs[0])
        fr = nt.nodes.new('ShaderNodeMath'); fr.operation = 'FRACT'; nt.links.new(tk.outputs[0], fr.inputs[0])
        tl = nt.nodes.new('ShaderNodeMath'); tl.operation = 'LESS_THAN'; tl.inputs[1].default_value = 0.25; nt.links.new(fr.outputs[0], tl.inputs[0])
        r1 = nt.nodes.new('ShaderNodeMapRange'); r1.interpolation_type = 'LINEAR'
        r1.inputs['From Min'].default_value = 0.36; r1.inputs['From Max'].default_value = 0.44
        nt.links.new(ln.outputs[0], r1.inputs['Value'])
        band = nt.nodes.new('ShaderNodeMath'); band.operation = 'PINGPONG'; band.inputs[1].default_value = 0.5; nt.links.new(r1.outputs[0], band.inputs[0])
        bb = nt.nodes.new('ShaderNodeMath'); bb.operation = 'MULTIPLY'; nt.links.new(band.outputs[0], bb.inputs[0]); nt.links.new(tl.outputs[0], bb.inputs[1])
        rim = nt.nodes.new('ShaderNodeMapRange'); rim.inputs['From Min'].default_value = 0.46; rim.inputs['From Max'].default_value = 0.48
        rim.inputs['To Min'].default_value = 0; rim.inputs['To Max'].default_value = 1
        nt.links.new(ln.outputs[0], rim.inputs['Value'])
        rr = nt.nodes.new('ShaderNodeMath'); rr.operation = 'PINGPONG'; rr.inputs[1].default_value = 0.5; nt.links.new(rim.outputs[0], rr.inputs[0])
        tot = nt.nodes.new('ShaderNodeMath'); tot.operation = 'ADD'; nt.links.new(bb.outputs[0], tot.inputs[0]); nt.links.new(rr.outputs[0], tot.inputs[1])
        cm = nt.nodes.new('ShaderNodeMix'); cm.data_type = 'RGBA'
        cm.inputs['A'].default_value = (0.004, 0.006, 0.01, 1); cm.inputs['B'].default_value = (0.75, 0.9, 1.0, 1)
        nt.links.new(tot.outputs[0], cm.inputs['Factor'])
        nt.links.new(cm.outputs['Result'], em.inputs['Color']); em.inputs['Strength'].default_value = 3.0
    elif kind == 'meter':
        sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sep.inputs[0])
        wv = nt.nodes.new('ShaderNodeTexWave'); wv.bands_direction = 'X'; wv.inputs['Scale'].default_value = 6; wv.wave_profile = 'SAW'
        nt.links.new(tc.outputs['Generated'], wv.inputs['Vector'])
        g = nt.nodes.new('ShaderNodeMath'); g.operation = 'LESS_THAN'; g.inputs[1].default_value = 0.7; nt.links.new(wv.outputs['Fac'], g.inputs[0])
        cm = nt.nodes.new('ShaderNodeMix'); cm.data_type = 'RGBA'
        cm.inputs['A'].default_value = (0.02, 0.0, 0.0, 1); cm.inputs['B'].default_value = (1.0, 0.08, 0.02, 1)
        nt.links.new(g.outputs[0], cm.inputs['Factor'])
        nt.links.new(cm.outputs['Result'], em.inputs['Color']); em.inputs['Strength'].default_value = 4.0
    nt.links.new(em.outputs[0], out.inputs['Surface'])
    return m

def clear_glass():
    m = bpy.data.materials.get('hero_glass')
    if m: return m
    m = bpy.data.materials.new('hero_glass'); nt = m.node_tree; nt.nodes.clear()
    out = nt.nodes.new('ShaderNodeOutputMaterial'); tr = nt.nodes.new('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value = (0.92, 0.95, 0.97, 1)
    gl = nt.nodes.new('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value = 0.05
    fr = nt.nodes.new('ShaderNodeLayerWeight'); fr.inputs['Blend'].default_value = 0.15
    mx = nt.nodes.new('ShaderNodeMixShader')
    lp = nt.nodes.new('ShaderNodeLightPath')
    mul = nt.nodes.new('ShaderNodeMath'); mul.operation = 'MULTIPLY'
    nt.links.new(fr.outputs['Fresnel'], mul.inputs[0]); nt.links.new(lp.outputs['Is Camera Ray'], mul.inputs[1])
    # only rays from outside see a faint reflection; from inside the cabin the glass is clear
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    inv = nt.nodes.new('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1.0; nt.links.new(geo.outputs['Backfacing'], inv.inputs[1])
    mul2 = nt.nodes.new('ShaderNodeMath'); mul2.operation = 'MULTIPLY'; nt.links.new(mul.outputs[0], mul2.inputs[0]); nt.links.new(inv.outputs[0], mul2.inputs[1])
    mul3 = nt.nodes.new('ShaderNodeMath'); mul3.operation = 'MULTIPLY'; mul3.inputs[1].default_value = 0.6; nt.links.new(mul2.outputs[0], mul3.inputs[0])
    nt.links.new(mul3.outputs[0], mx.inputs[0]); nt.links.new(tr.outputs[0], mx.inputs[1]); nt.links.new(gl.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    return m

class Hero:
    def __init__(self, with_driver=True):
        sc = bpy.context.scene
        self.root = bpy.data.objects.new('hero_taxi', None); sc.collection.objects.link(self.root)
        base = load_meshes()['sedan']
        me = base.copy(); me.name = 'hero_sedan'
        for i, m in enumerate(me.materials):
            if m.name.startswith('Body'):
                me.materials[i] = paint_material(m, (0.95, 0.62, 0.02), 'hero_paint', backface=(0.035, 0.035, 0.038), metal=0.25)
            elif m.name.startswith('Glass'):
                me.materials[i] = clear_glass()
        # clear the pack's own simple interior (left-hand-drive wheel, flat cabin plate) so ours shows
        bm = bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table()
        seen = set(); kill = []
        for f0 in bm.faces:
            if f0.index in seen: continue
            stack = [f0]; isl = []; seen.add(f0.index)
            while stack:
                f = stack.pop(); isl.append(f)
                for e in f.edges:
                    for g in e.link_faces:
                        if g.index not in seen: seen.add(g.index); stack.append(g)
            P = np.array([v.co[:] for f in isl for v in f.verts])
            lo, hi = P.min(0), P.max(0)
            if hi[2] < 1.27 and lo[2] > 0.3 and np.abs(P[:, 1]).max() < 0.74 and lo[0] > -1.3 and hi[0] < 0.95:
                kill += isl
        ks = set(kill)
        for f in bm.faces:
            c = f.calc_center_median()
            if abs(c.y) < 0.62 and 0.33 < c.z < 1.0 and -1.1 < c.x < 0.86: ks.add(f)
        bmesh.ops.delete(bm, geom=list(ks), context='FACES')
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        bm.to_mesh(me); bm.free()
        body = bpy.data.objects.new('hero_body', me); sc.collection.objects.link(body); body.parent = self.root
        plastic = M('int_plastic', (0.03, 0.03, 0.032), 0.55)
        trim = M('int_trim', (0.35, 0.36, 0.38), 0.3, metal=0.9)
        fabric = M('int_fabric', (0.05, 0.05, 0.055), 0.95)
        carpet = M('int_carpet', (0.02, 0.02, 0.022), 1.0)
        liner = M('int_liner', (0.30, 0.29, 0.27), 0.9)
        r = self.root
        add(r, 'taxi_sign', box((-0.25, 0, 1.42), (0.5, 0.28, 0.15)), M('taxi_sign', (1, 0.9, 0.6), 0.4, emit=(1, 0.8, 0.35), estr=3), bevel=0.02)
        # cabin lining: floor, side walls up to the window line, headliner, parcel shelf
        add(r, 'int_floor', box((-0.2, 0, 0.30), (2.3, 1.5, 0.04)), carpet)
        for y in (-0.74, 0.74):
            add(r, 'int_side', box((-0.25, y, 0.6), (2.2, 0.03, 0.6)), plastic, bevel=0.01)
            add(r, 'int_armrest', box((-0.2, y * 0.95, 0.72), (0.9, 0.07, 0.04)), fabric, bevel=0.01)
            add(r, 'int_handle', box((0.22, y * 0.96, 0.8), (0.12, 0.02, 0.025)), trim)
        for y in (-1, 1):
            def apillar(bm, y=y):
                pts = [Vector((0.9, 0.69 * y, 0.9)), Vector((0.32, 0.63 * y, 1.28))]
                d = pts[1] - pts[0]; L = d.length; c = (pts[0] + pts[1]) / 2
                r_ = bmesh.ops.create_cube(bm, size=1.0)
                q = Vector((1, 0, 0)).rotation_difference(d)
                for v in r_['verts']: v.co = c + q @ Vector((v.co.x * L, v.co.y * 0.07, v.co.z * 0.09))
            add(r, 'int_apillar', apillar, plastic, bevel=0.01)
        add(r, 'int_headliner', box((-0.3, 0, 1.275), (1.5, 1.2, 0.02)), liner)
        for y in (-0.7, 0.7):
            add(r, 'int_bpillar', box((-0.12, y, 1.08), (0.12, 0.05, 0.42)), plastic, bevel=0.01)
        add(r, 'int_shelf', box((-1.3, 0, 0.885), (0.3, 1.4, 0.02)), plastic)
        # seats (right-hand drive: driver on -y)
        self.drv_y = -0.36
        for y in (self.drv_y, -self.drv_y):
            add(r, 'seat_cushion', box((0.0, y, 0.42), (0.5, 0.48, 0.12), (0, math.radians(-6), 0)), fabric, bevel=0.03)
            add(r, 'seat_back', box((-0.3, y, 0.72), (0.12, 0.48, 0.56), (0, math.radians(-16), 0)), fabric, bevel=0.035)
            add(r, 'seat_head', box((-0.39, y, 1.03), (0.08, 0.22, 0.12), (0, math.radians(-14), 0)), fabric, bevel=0.03)
        add(r, 'rear_bench', box((-0.85, 0, 0.42), (0.5, 1.4, 0.13)), fabric, bevel=0.035)
        add(r, 'rear_back', box((-1.12, 0, 0.66), (0.13, 1.4, 0.44), (0, math.radians(-14), 0)), fabric, bevel=0.035)
        add(r, 'console', box((0.2, 0, 0.42), (0.7, 0.18, 0.2)), plastic, bevel=0.02)
        add(r, 'gear_lever', box((0.34, 0, 0.57), (0.025, 0.025, 0.12)), trim, bevel=0.008)
        def knob(bm):
            bmesh.ops.create_uvsphere(bm, u_segments=16, v_segments=10, radius=0.028)
            for v in bm.verts: v.co += Vector((0.34, 0, 0.64))
        add(r, 'gear_knob', knob, plastic, smooth=True)
        # dashboard
        add(r, 'dash', box((0.75, 0, 0.72), (0.45, 1.48, 0.3)), plastic, bevel=0.03)
        add(r, 'dash_top', box((0.82, 0, 0.885), (0.36, 1.45, 0.05), (0, math.radians(8), 0)), plastic, bevel=0.02)
        for y in (-0.55, -0.12, 0.12, 0.55):
            add(r, 'vent', box((0.52, y, 0.8), (0.02, 0.12, 0.045)), trim)
        cy = self.drv_y
        add(r, 'cluster_box', box((0.5, cy, 0.85), (0.06, 0.36, 0.13)), plastic, bevel=0.01)
        add(r, 'cluster_hood', box((0.47, cy, 0.925), (0.12, 0.38, 0.03), (0, math.radians(-10), 0)), plastic, bevel=0.01)
        g = screen_material('gauge', 'gauge')
        ndl = M('needle', (1, 0.2, 0.05), 0.4, emit=(1, 0.25, 0.05), estr=6)
        for dy in (-0.08, 0.08):
            add(r, 'gauge', disc((0.468, cy + dy, 0.85), 0.055, (-1, 0, 0.15)), g)
            add(r, 'needle', box((0.465, cy + dy + 0.016, 0.862), (0.003, 0.042, 0.005), (math.radians(35), 0, 0)), ndl)
        add(r, 'cluster_lcd', box((0.468, cy, 0.81), (0.004, 0.05, 0.022)), screen_material('lcd', 'nav'))
        self.ind = M('indicator', (0.1, 1, 0.2), 0.4, emit=(0.1, 1, 0.2), estr=8)
        add(r, 'ind_L', box((0.468, cy + 0.15, 0.895), (0.004, 0.018, 0.012)), self.ind)
        add(r, 'ind_R', box((0.468, cy - 0.15, 0.895), (0.004, 0.018, 0.012)), M('ind_off', (0.02, 0.05, 0.03), 0.4))
        add(r, 'nav_bezel', box((0.505, 0, 0.8), (0.03, 0.27, 0.17), (0, math.radians(-12), 0)), plastic, bevel=0.01)
        add(r, 'nav_screen', box((0.488, 0, 0.8), (0.004, 0.24, 0.14), (0, math.radians(-12), 0)), screen_material('nav', 'nav'))
        add(r, 'meter', box((0.8, 0.2, 0.935), (0.1, 0.16, 0.06)), plastic, bevel=0.008)
        add(r, 'meter_led', box((0.749, 0.2, 0.94), (0.003, 0.12, 0.025)), screen_material('meter', 'meter'))
        wn = Vector((-1, 0, WHEEL_TILT)).normalized()
        wc = Vector((0.42, cy, 0.79)) + wn * WHEEL_BACK   # round 30: wheel 11 cm nearer the driver along its column, so the hands close on the rim with the elbows bent
        q = Vector((0, 0, 1)).rotation_difference(wn)
        add(r, 'wheel_rim', ring(wc, 0.17, 0.016, wn), plastic, smooth=True)
        add(r, 'wheel_hub', disc(wc + wn * 0.01, 0.05, wn, depth=0.04), plastic, smooth=True)
        # round 33: real spokes from the hub to the rim (the old floating cubes at 12, 6 and 3 o'clock are gone): one at 6 o'clock
        # here; the 9 and 3 o'clock spokes are laid under the driver's thumbs once the grip is known (add_driver / add_spokes93)
        self._wq, self._wplastic = q, plastic
        self.add_spoke(wc, 180.0, 0.03, 0.022, 0.0015 - 0.016, 0.0015)
        add(r, 'column', box((0.53, cy, 0.74), (0.22, 0.06, 0.06), (0, math.radians(-28), 0)), plastic, bevel=0.01)
        if WHEEL_BACK > 0:   # telescoped column from the hub forward to the old column
            add(r, 'column', box(tuple(wc - wn * (0.02 + WHEEL_BACK / 2)), (0.04 + WHEEL_BACK, 0.055, 0.055), (0, math.atan2(-wn.z, -wn.x) * -1, 0)), plastic, bevel=0.01)
        self.wheel = dict(c=wc.copy(), n=wn.copy(), r=0.17, rt=0.016)
        # soft cabin light so the inside is never pitch black (hidden from the camera)
        for (x, e) in ((0.1, 14), (-0.75, 7)):
            l = bpy.data.lights.new('dome', 'POINT'); l.energy = e; l.color = (1, 0.86, 0.68); l.shadow_soft_size = 0.1
            lo = bpy.data.objects.new('dome', l); sc.collection.objects.link(lo); lo.parent = r; lo.location = (x, 0, 1.2)
            lo.visible_camera = False; lo.visible_glossy = False
        dl = bpy.data.lights.new('dash_glow', 'AREA'); dl.energy = 8; dl.size = 0.5; dl.color = (0.6, 0.8, 1.0)
        do = bpy.data.objects.new('dash_glow', dl); sc.collection.objects.link(do); do.parent = r
        do.location = (0.5, cy * 0.5, 0.86); do.rotation_euler = (0, math.radians(-90), 0); do.visible_camera = False
        self.driver = None
        if with_driver:
            self.add_driver(wc)
        else:
            self.add_spokes93(wc, None)

    def add_spoke(self, wc, ang, hw_hub, hw_rim, z0, z1, r0=0.045, r1=0.17, name='wheel_spoke'):
        """round 33: a spoke from the hub to the rim centre line. ang in the wheel's own frame (0 = 12 o'clock, 90 = 9 o'clock,
        180 = 6, 270 = 3, as seen by the driver); half widths at the hub and the rim; z0..z1 its back and front faces along the
        wheel axis (+ toward the driver) relative to the rim's centre plane (m)."""
        q = self._wq; a = math.radians(ang)
        e1 = Vector((math.cos(a), math.sin(a), 0)); e2 = Vector((-math.sin(a), math.cos(a), 0)); ez = Vector((0, 0, 1))
        P = []
        for rr, hw in ((r0, hw_hub), (r1, hw_rim)):
            for t in (-hw, hw):
                for zz in (z0, z1):
                    P.append(wc + q @ (e1 * rr + e2 * t + ez * zz))
        def f(bm, P=P):
            vs = [bm.verts.new(tuple(p)) for p in P]
            for ids in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)):
                bm.faces.new([vs[i] for i in ids])
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        return add(self.root, name, f, self._wplastic, bevel=0.004)

    def add_spokes93(self, wc, rep, s=1.0):
        """9 and 3 o'clock spokes. rep: seat_grip's report (armature units, s = armature scale): each spoke's centre line sits
        under that hand's thumb tip and its front face just under the thumb pad, so the thumb rests on it where it meets the rim."""
        for X, base, sg in (('L', 90.0, -1.0), ('R', 270.0, 1.0)):
            sp = (rep or {}).get(X, {}).get('spoke') if rep else None
            if sp:
                al, z1, z0, hw = sp['alpha'], sp['z1'] * s, sp['z0'] * s, sp['hw'] * s
            else:
                al, z1, z0, hw = 2.0, 0.0015, 0.0015 - 0.016, 0.0168
            self.add_spoke(wc, base + sg * al, 0.024, hw, z0, z1)
            print('hero: spoke %s at %.1f deg up from %s, front face %.1f mm, width %.0f mm at the rim' % (X, al, '9' if X == 'L' else '3', 1000 * z1, 2000 * hw))

    def add_driver(self, wc):
        sys.path.insert(0, HERE)
        import driver as DR, mannequin as MQ
        arm = DR.build('drv')
        MQ.pose(arm, DR.SEAT)
        # round 30: hands closed round the rim. The rim goes into armature space by the same placement as below
        # (rotate 90 deg about z, scale 0.91, hips head onto the seat target), then the arms/hands are posed on it
        s_ = DRV_SCALE; tgt_ = Vector((-0.1, self.drv_y, 0.49)); hip_ = arm.pose.bones['hips'].head.copy()
        Ri_ = Matrix.Rotation(-math.pi / 2, 3, 'Z'); w_ = self.wheel
        rep_ = DR.seat_grip('drv', arm, dict(c=hip_ + Ri_ @ (w_['c'] - tgt_) / s_, n=Ri_ @ w_['n'], r=w_['r'] / s_, rt=w_['rt'] / s_))
        self.add_spokes93(wc, rep_, s_)
        DR.drape('drv', arm, seated=True)
        arm.parent = self.root
        arm.rotation_euler = (0, 0, math.pi / 2)            # mannequin faces -y; turn it to face +x
        arm.scale = (DRV_SCALE,) * 3                    # head clears the headliner (approved taller neck)
        bpy.context.view_layer.update()
        hip = arm.matrix_world @ arm.pose.bones['hips'].head   # with root at origin, this is car-local
        target = Vector((-0.1, self.drv_y, 0.49))
        arm.location = target - (hip - arm.location)
        self.driver = arm

    def update(self, f, fps=24):
        on = (f // 9) % 2 == 0                                   # ~1.3 blinks a second
        b = self.ind.node_tree.nodes['Principled BSDF']
        b.inputs['Emission Strength'].default_value = 8 if on else 0
        b.inputs['Base Color'].default_value = (0.1, 1, 0.2, 1) if on else (0.02, 0.06, 0.03, 1)
