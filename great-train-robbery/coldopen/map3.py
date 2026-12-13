"""v3 map intro, built in Blender: Britain and Ireland as dark relief slabs on a night sea (Natural Earth 1:10m, public domain),
the Glasgow -> London mail route drawn as a glowing line, a red pin at Sears Crossing; the camera dives from a high
three-quarter view to the pin.  usage: python map3.py out.png W H SPP T   (T 0..1 along the move; route draws with T)"""
import sys, os, math, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, bmesh
from mathutils import Vector
import world as W0

OUT = sys.argv[1]; WID, HEI, SPP = (int(a) for a in sys.argv[2:5]); T = float(sys.argv[5]) if len(sys.argv) > 5 else 0.0
K, LAT0, LON0 = 10.0, 54.0, -2.0
def P(lon, lat, z=0.0): return Vector(((lon - LON0) * math.cos(math.radians(LAT0)) * K, (lat - LAT0) * K, z))

ROUTE = [(-4.258, 55.859), (-3.98, 55.75), (-3.69, 55.40), (-3.43, 55.18), (-3.25, 55.00), (-2.933, 54.891), (-2.75, 54.33), (-2.80, 54.05),
         (-2.703, 53.757), (-2.60, 53.55), (-2.55, 53.39), (-2.433, 53.089), (-2.18, 52.80), (-1.79, 52.68), (-1.47, 52.52), (-1.262, 52.371),
         (-0.98, 52.18), (-0.74, 51.995), (-0.672, 51.880)]   # Glasgow - Carlisle - Preston - Crewe - Rugby - Bletchley - Sears Crossing
SEARS = P(-0.672, 51.880)

def ease(t): return t * t * (3 - 2 * t)

def land():
    d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'britain_ne10m.json')))
    top = W0.mat('land', (0.045, 0.052, 0.06), 0.75, bump=0.35, noise_col=0.35, scale=0.6, emit=(0.06, 0.075, 0.09), estr=0.3)   # v4: land reads lighter than sea; emission so no face can shade black
    side = W0.mat('landside', (0.09, 0.1, 0.11), 0.6)
    coast = W0.mat('coast', (0.1, 0.12, 0.14), 0.4, emit=(0.55, 0.7, 0.9), estr=0.6)
    for name, rings in d.items():
        for i, ring in enumerate(rings):
            if len(ring) < 12: continue
            pts = []
            for lon, lat in ring[:-1]:
                q = P(lon, lat, 0.0)
                if not pts or (q - pts[-1]).length > 1e-4: pts.append(q)
            bm = bmesh.new(); vs = [bm.verts.new(q) for q in pts]
            f = bm.faces.new(vs); bmesh.ops.triangulate(bm, faces=[f], quad_method='BEAUTY', ngon_method='EAR_CLIP')
            bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
            for fc in bm.faces:
                if fc.normal.z < 0: fc.normal_flip()
            me = bpy.data.meshes.new(f'{name}{i}'); bm.to_mesh(me); bm.free()
            o = bpy.data.objects.new(f'{name}{i}', me); bpy.context.scene.collection.objects.link(o)
            me.materials.append(top); me.materials.append(side)
            so = o.modifiers.new('s', 'SOLIDIFY'); so.thickness = 0.35; so.offset = 1.0; so.material_offset_rim = 1
            # glowing coastline
            cd = bpy.data.curves.new(f'c{name}{i}', 'CURVE'); cd.dimensions = '3D'; cd.bevel_depth = 0.035
            sp = cd.splines.new('POLY'); sp.points.add(len(ring) - 1)
            for j, (lon, lat) in enumerate(ring): sp.points[j].co = (*P(lon, lat, 0.36), 1)
            co = bpy.data.objects.new(f'coast{name}{i}', cd); bpy.context.scene.collection.objects.link(co); cd.materials.append(coast)

def sea():
    m = bpy.data.materials.new('sea'); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.006, 0.01, 0.018, 1); b.inputs['Roughness'].default_value = 0.7
    # faint graticule every degree
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Object'], sep.inputs[0])
    acc = None
    for ax, step in (('X', math.cos(math.radians(LAT0)) * K), ('Y', K)):
        md = nt.nodes.new('ShaderNodeMath'); md.operation = 'PINGPONG'; md.inputs[1].default_value = step / 2; nt.links.new(sep.outputs[ax], md.inputs[0])
        lt = nt.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = 0.04; nt.links.new(md.outputs[0], lt.inputs[0])
        if acc is None: acc = lt
        else:
            mx = nt.nodes.new('ShaderNodeMath'); mx.operation = 'MAXIMUM'; nt.links.new(acc.outputs[0], mx.inputs[0]); nt.links.new(lt.outputs[0], mx.inputs[1]); acc = mx
    ml = nt.nodes.new('ShaderNodeMath'); ml.operation = 'MULTIPLY'; ml.inputs[1].default_value = 0.07; nt.links.new(acc.outputs[0], ml.inputs[0])   # v4: quieter grid
    b.inputs['Emission Color'].default_value = (0.35, 0.5, 0.8, 1); nt.links.new(ml.outputs[0], b.inputs['Emission Strength'])
    W0.box('sea', (600, 600, 0.02), (0, 0, -0.05), m)

def route(frac):
    cd = bpy.data.curves.new('route', 'CURVE'); cd.dimensions = '3D'; cd.bevel_depth = 0.12; cd.bevel_resolution = 4
    sp = cd.splines.new('POLY'); sp.points.add(len(ROUTE) - 1)
    for j, (lon, lat) in enumerate(ROUTE): sp.points[j].co = (*P(lon, lat, 0.55), 1)
    cd.bevel_factor_mapping_end = 'SPLINE'; cd.bevel_factor_end = max(0.001, min(1.0, frac))
    o = bpy.data.objects.new('route', cd); bpy.context.scene.collection.objects.link(o)
    cd.materials.append(W0.mat('routeglow', (1.0, 0.6, 0.2), 0.3, emit=(1.0, 0.62, 0.22), estr=7.0))
    # station dots along the line
    dot = W0.mat('stationdot', (0.9, 0.9, 0.85), 0.3, emit=(1.0, 0.95, 0.85), estr=8.0)
    pts = [P(lon, lat, 0.6) for lon, lat in ROUTE]; cum = [0.0]
    for i in range(1, len(pts)): cum.append(cum[-1] + (pts[i] - pts[i - 1]).length)
    for i in (0, 5, 8, 11, 15, 17):          # v4: a station lights only once the route has reached it
        if cum[i] / cum[-1] <= frac + 1e-6: W0.cyl('stn', 0.22, 0.1, tuple(pts[i]), dot, verts=20)
    if frac < 0.999:                         # v4: comet head at the drawing end
        d = frac * cum[-1]; i = next(k for k in range(1, len(pts)) if cum[k] >= d); u = (d - cum[i - 1]) / max(1e-6, cum[i] - cum[i - 1])
        hp = pts[i - 1].lerp(pts[i], u)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.3, location=tuple(hp)); h = bpy.context.object; h.visible_shadow = False
        h.data.materials.append(W0.mat('comet', (1, 0.9, 0.7), 0.3, emit=(1.0, 0.85, 0.55), estr=30.0))
        L = bpy.data.lights.new('comet', 'POINT'); L.energy = 250; L.color = (1.0, 0.7, 0.35)
        o = bpy.data.objects.new('comet', L); bpy.context.scene.collection.objects.link(o); o.location = hp + Vector((0, 0, 1.0))

def pin(on):
    if not on: return
    red = W0.mat('pin', (0.25, 0.005, 0.003), 0.35, emit=(1.0, 0.03, 0.01), estr=6.0)   # v4: reads red, not white
    st = W0.cyl('pinstem', 0.05, 2.0, tuple(SEARS + Vector((0, 0, 1.4))), W0.mat('pinstem', (0.7, 0.7, 0.7), 0.3)); st.visible_shadow = False
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.32, location=tuple(SEARS + Vector((0, 0, 2.5)))); s = bpy.context.object; s.data.materials.append(red); s.visible_shadow = False
    for p in s.data.polygons: p.use_smooth = True
    ring = W0.cyl('pinring', 0.9, 0.02, tuple(SEARS + Vector((0, 0, 0.4))), red, caps=False, verts=48)
    ring.modifiers.new('s', 'SOLIDIFY').thickness = 0.06
    L = bpy.data.lights.new('pinlight', 'POINT'); L.energy = 250; L.color = (1.0, 0.15, 0.08)
    o = bpy.data.objects.new('pinlight', L); bpy.context.scene.collection.objects.link(o); o.location = SEARS + Vector((0, 0, 3.0))

def main():
    sc = W0.setup(WID, HEI, SPP, 0.0)
    w = bpy.data.worlds.new('w'); sc.world = w; w.node_tree.nodes['Background'].inputs[0].default_value = (0.004, 0.006, 0.012, 1)
    land(); sea(); route(ease(min(1.0, T * 1.7))); pin(T > 0.55)
    # cool key from the north-west, low; warm kicker
    for loc, en, col in (((-80, 60, 60), 6000, (0.55, 0.68, 1.0)), ((60, -60, 30), 1500, (1.0, 0.7, 0.45))):
        L = bpy.data.lights.new('k', 'AREA'); L.energy = en * 10; L.size = 40; L.color = col
        o = bpy.data.objects.new('k', L); sc.collection.objects.link(o); o.location = loc
        o.rotation_euler = (Vector((-5, 0, 0)) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    t = ease(T)
    a, b = Vector((-14, -95, 85)), SEARS + Vector((4.0, -14.0, 8.0))
    ta, tb = Vector((-9, 6, 0)), SEARS
    cam = W0.camera(tuple(a.lerp(b, t)), tuple(ta.lerp(tb, t)), lens=32 + 8 * t, dof=None)
    W0.render(OUT)

main()
