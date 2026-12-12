"""Close-up test: two mannequins in MakeHuman clothing. usage: python test_mh.py out.png W H SPP"""
import sys, math, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, bpy, bmesh
from mathutils import Vector

OUT, W, H, SPP = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
bpy.ops.wm.read_factory_settings(use_empty=True)
import mannequin as MQ, mhclothes as MC
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Medium High Contrast'
except Exception: pass

MQ.morph({**MQ.MALE, 'macrodetails/universal-male-young-maxmuscle-averageweight': 0.25})
MQ.scale_hands(0.88)
MQ.relax_hands(0.45)
V_mh = np.stack([MQ._V[:, 0], MQ._V[:, 2], -MQ._V[:, 1]], 1)
faces = MQ._F['body']; used = np.unique(np.concatenate([np.array(f) for f in faces]))
remap = -np.ones(len(MQ._V), int); remap[used] = np.arange(len(used))


HAT_FIT = 1.0

def dress(name, items):
    arm = MQ.build(name, {})
    body = bpy.data.objects[name]
    dels = set()
    for folder, mhclo, tint, rough, *ex in items:
        ob, d = MC.fit(folder, mhclo, V_mh, MQ.S, body, arm, sc.collection, tint=tint, rough=rough, name=f'{name}_{folder}', weave=(ex[0] if ex else 0.0), hsv=(ex[1] if len(ex) > 1 else None), dark_tint=(ex[2] if len(ex) > 2 else None), blue_to=(ex[3] if len(ex) > 3 else None), red_to=(ex[4] if len(ex) > 4 else None))
        dels.update(d)
        if folder.startswith('fedora'):   # egg head is larger than MH head: grow hat around head centre
            C = np.array([v.co[:] for v in ob.data.vertices])
            hcen = np.array(MQ.J['head'][:]) + np.array([0, 0, 0.09])
            C = hcen + (C - hcen) * HAT_FIT          # native MakeHuman fit, optionally a touch snugger
            for v, c in zip(ob.data.vertices, C): v.co = Vector(c)
    # hide body under clothes
    from mathutils import kdtree
    kd = kdtree.KDTree(len(body.data.vertices))
    for v in body.data.vertices: kd.insert(v.co, v.index)
    kd.balance()
    bi = set()
    for i in dels:
        co, j, dist = kd.find(Vector(MQ._V[i] * MQ.S))
        if dist < 1e-5: bi.add(j)
    bm = bmesh.new(); bm.from_mesh(body.data); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in bi], context='VERTS'); bm.to_mesh(body.data); bm.free()
    return arm

ARMS_DOWN = {'uarm.L': ('aim', (0.16, 0.02, -1)), 'farm.L': ('aim', (0.07, -0.05, -1)),
             'uarm.R': ('aim', (-0.16, 0.02, -1)), 'farm.R': ('aim', (-0.07, -0.05, -1)),
             'hand.L': ('aim', (0.07, 0.0, -1)), 'hand.R': ('aim', (-0.07, 0.0, -1)),
             'thigh.L': ('aim', (0.05, 0, -1)), 'thigh.R': ('aim', (-0.05, 0, -1))}

butler = dress('butler', [('male_elegantsuit01', 'male_elegantsuit01.mhclo', None, 0.8, 0.35, (0.5, 1.2, 1.0), ((0.07, 0.08, 0.12), 0.45, 0.7)),
                          ('shoes03', 'shoes03.mhclo', None, 0.35),
                          ('fedora01', 'fedora.mhclo', (0.075, 0.048, 0.028), 0.7)])
MQ.pose(butler, {**ARMS_DOWN, 'hips': ('rot', (0, 1, 0), -2.5), 'chest': ('rot', (0, 1, 0), 3),
                  'thigh.R': ('aim', (-0.07, -0.05, -1)), 'shin.R': ('aim', (-0.03, 0.05, -1)),
                  'clav.R': ('rot', (0, 1, 0), -3), 'head': ('rot', (0, 0, 1), -12)})
butler.location = (-0.45, 0, 0.818); butler.rotation_euler = (0, 0, math.radians(18))

robber = dress('robber', [('male_casualsuit05', 'male_casualsuit05.mhclo', None, 0.85, 0.15, (0.5, 0.95, 0.85), None, (0.035, 0.05, 0.11), (0.06, 0.055, 0.05)),
                          ('shoes04', 'shoes04.mhclo', None, 0.5)])
MQ.pose(robber, {**ARMS_DOWN, 'hips': ('rot', (0, 1, 0), 4), 'chest': ('rot', (0, 1, 0), -5),
                  'thigh.L': ('aim', (0.12, -0.08, -1)), 'shin.L': ('aim', (0.05, 0.06, -1)),
                  'thigh.R': ('aim', (0.0, 0, -1)), 'clav.L': ('rot', (0, 1, 0), 4),
                  'neck': ('rot', (1, 0, 0), 6), 'head': ('rot', (0, 1, 0), -5)})
robber.location = (0.45, 0.15, 0.818); robber.rotation_euler = (0, 0, math.radians(-22))

# studio
bpy.ops.mesh.primitive_plane_add(size=30); fl = bpy.context.object
fm = bpy.data.materials.new('floor'); fm.node_tree.nodes['Principled BSDF'].inputs['Base Color'].default_value = (0.05, 0.05, 0.055, 1)
fm.node_tree.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.4; fl.data.materials.append(fm)
world = bpy.data.worlds.new('w'); sc.world = world; world.node_tree.nodes['Background'].inputs[0].default_value = (0.01, 0.011, 0.013, 1)
def area(loc, energy, size, rot, col=(1, 1, 1)):
    l = bpy.data.lights.new('a', 'AREA'); l.energy = energy; l.size = size; l.color = col
    o = bpy.data.objects.new('a', l); sc.collection.objects.link(o); o.location = loc; o.rotation_euler = rot
area((-2.5, -3, 3.2), 900, 2.5, (math.radians(55), 0, math.radians(-38)), (1, 0.95, 0.88))
area((3, 2.5, 2.5), 700, 1.5, (math.radians(-60), 0, math.radians(130)), (0.7, 0.8, 1.0))
area((0.5, -4, 1.2), 120, 4, (math.radians(85), 0, 0))

cd = bpy.data.cameras.new('c'); cd.lens = 50
cam = bpy.data.objects.new('c', cd); sc.collection.objects.link(cam); sc.camera = cam
if os.environ.get('HAND'):
    cd.lens = 100; cam.location = (-1.3, -2.0, 1.0); tgt = Vector((-0.75, -0.05, 0.85))
elif os.environ.get('SIDE'):
    cd.lens = 90; cam.location = (-3.2, -0.6, 1.62); tgt = Vector((-0.45, 0, 1.58))
elif os.environ.get('CLOSE'):
    cd.lens = 80; cam.location = (-0.1, -2.7, 1.62); tgt = Vector((-0.05, 0, 1.52))
else:
    cam.location = (0.2, -5.2, 1.15); tgt = Vector((0, 0, 0.88))
cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), "out"), exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=os.path.join(os.path.dirname(os.path.abspath(__file__)), "out", "mh.blend"))
sc.render.filepath = OUT
import os
if os.environ.get("NORENDER"): sys.exit()
bpy.ops.render.render(write_still=True)
print('saved', OUT)
