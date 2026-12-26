# Render frames of a slow camera push over the white city.
# usage: python3 anim.py -- '{"blend":"city.blend","start":0,"end":239,"outdir":"frames","samples":48,"res":[1920,1080]}'
import bpy, sys, json, math, os
from mathutils import Vector
a = json.loads(sys.argv[sys.argv.index('--') + 1])
bpy.ops.wm.open_mainfile(filepath=a['blend'])
sc = bpy.context.scene; cam = sc.camera
cam.data.lens = 27; cam.data.shift_y = -0.04
sun = bpy.data.objects['sun']
sun.data.energy = 7; sun.data.angle = math.radians(1.5)
sun.rotation_euler = (math.radians(55), 0, math.radians(-120))
sc.world.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.25
sc.view_settings.exposure = 0.25
for mn, col in {'land': (0.2, 0.205, 0.21), 'road': (0.14, 0.145, 0.15), 'rail': (0.1, 0.105, 0.11)}.items():
    for nd in bpy.data.materials[mn].node_tree.nodes:
        if nd.type == 'BSDF_PRINCIPLED': nd.inputs['Base Color'].default_value = (*col, 1)
sc.cycles.samples = a.get('samples', 48)
sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = a.get('res', [1920, 1080])
sc.render.threads_mode = 'AUTO'
N = a.get('total', 240)
L0, L1 = Vector((60, -1250, 1050)), Vector((20, -860, 760))
T0, T1 = Vector((170, 140, 0)), Vector((130, 190, 40))
os.makedirs(a['outdir'], exist_ok=True)
SHOT = a.get('shot', 'push')
if SHOT == 'top':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import top
    ts = top.TopShot(sc)
for f in range(a['start'], a['end'] + 1):
    u = f / (N - 1)
    e = u * u * (3 - 2 * u)
    loc = L0.lerp(L1, e); tgt = T0.lerp(T1, e)
    if SHOT == 'top':
        ts.update(f); ts.camera(cam, f, N)
    else:
        cam.location = loc
        cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(a['outdir'], f'f{f:04d}.png')
    bpy.ops.render.render(write_still=True)
    print('frame', f, flush=True)
print('DONE', flush=True)
