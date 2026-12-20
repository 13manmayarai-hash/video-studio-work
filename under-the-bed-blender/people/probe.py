"""Import every character model in a folder and render a lineup, to see what the pack holds."""
import bpy, sys, os, math, json
from mathutils import Vector
a = json.loads(sys.argv[sys.argv.index("--") + 1]); src, out = a["src"], a["out"]
bpy.ops.wm.read_factory_settings(use_empty=True)
files = []
for root, _, fs in os.walk(src):
    for f in sorted(fs):
        if f.lower().endswith((".gltf", ".glb", ".fbx")) and "anim" not in f.lower(): files.append(os.path.join(root, f))
blends = []
for root, _, fs in os.walk(src):
    for f in sorted(fs):
        if f.lower().endswith(".blend"): blends.append(os.path.join(root, f))
print("MODELS", len(files)); [print(" ", os.path.relpath(f, src)) for f in files]
print("BLENDS", len(blends))
for b in blends:
    with bpy.data.libraries.load(b) as (src_d, _):
        print(" ", os.path.relpath(b, src), "objects", list(src_d.objects)[:40], "collections", list(src_d.collections)[:20])
x = 0.0
for f in files[:12]:
    before = set(bpy.data.objects)
    try:
        (bpy.ops.import_scene.fbx if f.lower().endswith(".fbx") else bpy.ops.import_scene.gltf)(filepath=f)
    except Exception as e: print("IMPORT FAIL", f, e); continue
    new = [o for o in bpy.data.objects if o not in before]
    meshes = [o for o in new if o.type == "MESH"]
    print("IMPORTED", os.path.basename(f), "meshes", [m.name for m in meshes][:12], "armature", [o.name for o in new if o.type == "ARMATURE"],
          "shapekeys", sum(len(m.data.shape_keys.key_blocks) if m.data.shape_keys else 0 for m in meshes))
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in meshes for c in o.bound_box]
    if not pts: continue
    h = max(p.z for p in pts) - min(p.z for p in pts); k = 1.7 / h if h > 0 else 1
    roots = [o for o in new if o.parent is None]
    for o in roots: o.scale = [s * k for s in o.scale]; o.location.x += x
    x += 1.0
for b in blends:
    before = set(bpy.data.objects)
    with bpy.data.libraries.load(b) as (d_from, d_to):
        d_to.objects = [n for n in d_from.objects]
    for o in d_to.objects:
        if o is None or o.type not in ("MESH", "ARMATURE"): continue
        bpy.context.scene.collection.objects.link(o)
    new = [o for o in bpy.data.objects if o not in before and o.type == "MESH" and o.name in bpy.context.scene.objects]
    print("APPENDED", os.path.basename(b), [(o.name, len(o.data.vertices), [m.type for m in o.modifiers], o.parent.type if o.parent else None) for o in new][:30])
    for o in new:
        if o.parent is None and max(o.dimensions) > 0.5:
            o.location = (x, 0, 0); x += 1.0
sc = bpy.context.scene; sc.render.engine = "BLENDER_EEVEE_NEXT" if "BLENDER_EEVEE_NEXT" in [e.identifier for e in bpy.types.RenderSettings.bl_rna.properties["engine"].enum_items] else "BLENDER_EEVEE"
sc.render.resolution_x, sc.render.resolution_y = 1600, 900
cam = bpy.data.objects.new("cam", bpy.data.cameras.new("cam")); sc.collection.objects.link(cam); sc.camera = cam
cam.location = ((x - 1) / 2, -max(4.0, x * 0.9), 1.0); cam.rotation_euler = (math.radians(88), 0, 0)
for loc, e in (((2, -4, 5), 800), ((-3, -2, 3), 300)):
    l = bpy.data.objects.new("l", bpy.data.lights.new("l", "AREA")); l.data.energy = e; l.data.size = 3; l.location = loc
    l.rotation_euler = (Vector((0, 0, 1)) - Vector(loc)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(l)
w = bpy.data.worlds.new("w"); sc.world = w; w.use_nodes = True; w.node_tree.nodes["Background"].inputs[0].default_value = (0.6, 0.6, 0.62, 1)
sc.render.filepath = out; bpy.ops.render.render(write_still=True); print("DONE", out)
