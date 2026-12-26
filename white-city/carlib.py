# Extract the cars from the CC BY "Generic passenger car pack" (Comrade1280, Sketchfab) into one mesh per car.
import bpy, bmesh, sys
import numpy as np
from mathutils import Vector, Matrix
src, out = sys.argv[sys.argv.index('--') + 1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=src)
dg = bpy.context.evaluated_depsgraph_get()
meshes = [o for o in bpy.context.scene.objects if o.type == 'MESH']
def wbox(o):
    P = np.array([o.matrix_world @ v.co for v in o.data.vertices])
    return P.min(0), P.max(0)
bodies = [o for o in meshes if 'Body_Body' in o.name or 'body_Body' in o.name]
res = {}
for b in bodies:
    kind = b.name.split(' ')[0].lower()
    lo, hi = wbox(b)
    prefix = b.name.split('_')[0]
    parts = [o for o in meshes if o.name.split('_')[0] == prefix]
    for o in meshes:
        if not o.name.startswith('Wheel'): continue
        l2, h2 = wbox(o); c = (l2 + h2) / 2
        if all(lo[i] + 0.02 <= c[i] <= hi[i] - 0.02 for i in range(2)):
            parts.append(o)
    # join copies
    bm = bmesh.new(); mats = []
    for o in parts:
        me = o.data.copy(); me.transform(o.matrix_world)
        for m in me.materials:
            if m not in mats: mats.append(m)
        remap = [mats.index(m) for m in me.materials]
        for p in me.polygons: p.material_index = remap[p.material_index] if remap else 0
        bm.from_mesh(me)
    nm = bpy.data.meshes.new('car_' + kind); bm.to_mesh(nm); bm.free()
    for m in mats: nm.materials.append(m)
    P = np.array([v.co[:] for v in nm.vertices]); lo, hi = P.min(0), P.max(0)
    ext = hi - lo
    # long axis -> x
    M = Matrix.Translation(Vector((-(lo[0] + hi[0]) / 2, -(lo[1] + hi[1]) / 2, -lo[2])))
    nm.transform(M)
    if ext[1] > ext[0]: nm.transform(Matrix.Rotation(-np.pi / 2, 4, 'Z'))
    P = np.array([v.co[:] for v in nm.vertices]); ext = P.max(0) - P.min(0)
    print('CAR', kind, [o.name for o in parts], 'size', np.round(ext, 2), [m.name for m in mats])
    o = bpy.data.objects.new('car_' + kind, nm); bpy.context.scene.collection.objects.link(o)
    o.use_fake_user = True; nm.use_fake_user = True
    res[kind] = o
for o in list(bpy.context.scene.objects):
    if not o.name.startswith('car_'): bpy.data.objects.remove(o)
for i, (k, o) in enumerate(sorted(res.items())):
    o.location = (0, i * 3.0, 0)
bpy.ops.wm.save_as_mainfile(filepath=out)
