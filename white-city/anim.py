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
if a.get('mood') == 'dusk':
    sun.data.energy = 1.1; sun.data.color = (1.0, 0.58, 0.32); sun.data.angle = math.radians(3)
    sun.rotation_euler = (math.radians(80), 0, math.radians(-120))
    bg = sc.world.node_tree.nodes['Background']; bg.inputs['Strength'].default_value = 0.035
    bg.inputs['Color'].default_value = (0.35, 0.42, 0.62, 1)
    sc.view_settings.exposure = 0.9
    sun.data.energy = 0.6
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
elif SHOT == 'dive':
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import top, dive
    dive.clear_street_trees(top.U0 + 23 * top.BLOCK, top.U0 + 24 * top.BLOCK)
    ts = top.TopShot(sc)
    dv = dive.Dive(ts, N)
    if not a.get('nostreet'):
        import street
        street.clear_road_trees(ts.uc, ts.vc)
        street.detail(ts.uc, ts.vc)
FRAMES = a.get('frames') or range(a['start'], a['end'] + 1)
for f in FRAMES:
    u = f / (N - 1)
    e = u * u * (3 - 2 * u)
    loc = L0.lerp(L1, e); tgt = T0.lerp(T1, e)
    if SHOT == 'top':
        ts.update(f); ts.camera(cam, f, N)
    elif SHOT == 'dive':
        ts.update(f); dv.update(cam, f)
        if a.get('testcam'):
            import math as _m
            from mathutils import Vector as _V
            tc = a['testcam']; _A = top.GRID_A
            W3 = lambda q: _V((q[0] * _m.cos(_A) - q[1] * _m.sin(_A), q[0] * _m.sin(_A) + q[1] * _m.cos(_A), q[2]))
            cam.location = W3([ts.uc + tc['loc'][0], ts.vc + tc['loc'][1], tc['loc'][2]])
            tg = W3([ts.uc + tc['tgt'][0], ts.vc + tc['tgt'][1], tc['tgt'][2]])
            cam.rotation_euler = (tg - cam.location).to_track_quat('-Z', 'Y').to_euler()
            cam.data.lens = tc.get('lens', 24); cam.data.shift_y = 0
        if a.get('cabcam'):                      # camera in taxi-local coordinates (x forward, y left, z up)
            from mathutils import Vector as _V
            bpy.context.view_layer.update()
            M = bpy.data.objects['hero_taxi'].matrix_world
            cc = a['cabcam']; cam.location = M @ _V(cc['loc'])
            cam.rotation_euler = ((M @ _V(cc['tgt'])) - cam.location).to_track_quat('-Z', 'Y').to_euler()
            cam.data.lens = cc.get('lens', 24); cam.data.shift_y = 0
    else:
        cam.location = loc
        cam.rotation_euler = (tgt - loc).to_track_quat('-Z', 'Y').to_euler()
    if SHOT == 'dive' and a.get('cams'):       # round 32: several cameras per scene build: [{"outdir":..., "cabcam":{...} or absent, "samples":N, "frames":[...]}]
        from mathutils import Vector as _V
        for cs in a['cams']:
            if cs.get('frames') and f not in cs['frames']: continue
            dv.update(cam, f)
            if cs.get('cabcam'):
                bpy.context.view_layer.update()
                M = bpy.data.objects['hero_taxi'].matrix_world
                cc = cs['cabcam']; cam.location = M @ _V(cc['loc'])
                cam.rotation_euler = ((M @ _V(cc['tgt'])) - cam.location).to_track_quat('-Z', 'Y').to_euler()
                cam.data.lens = cc.get('lens', 24); cam.data.shift_y = 0
            sc.cycles.samples = cs.get('samples', a.get('samples', 48))
            os.makedirs(cs['outdir'], exist_ok=True)
            sc.render.filepath = os.path.join(cs['outdir'], f'f{f:04d}.png')
            bpy.ops.render.render(write_still=True)
            print('frame', f, cs['outdir'], flush=True)
        continue
    sc.render.filepath = os.path.join(a['outdir'], f'f{f:04d}.png')
    bpy.ops.render.render(write_still=True)
    print('frame', f, flush=True)
print('DONE', flush=True)
