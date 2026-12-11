"""Isdal Woman - prologue still: Ice Valley, 29 Nov 1970, morning fog.
usage: python valley.py out.exr W H SPP
"""
import sys, math
sys.path.insert(0, '/home/user/isdal')
import numpy as np
import bpy
from mathutils import Vector, Euler

OUT, W, H, SPP = sys.argv[1], int(sys.argv[2]), int(sys.argv[3]), int(sys.argv[4])
A = '/home/user/isdal/assets'
rng = np.random.default_rng(11)

bpy.ops.wm.read_factory_settings(use_empty=True)
import mannequin as MQ
sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.samples = SPP; sc.cycles.use_denoising = True
sc.cycles.max_bounces = 6
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.view_settings.view_transform = 'AgX'
try: sc.view_settings.look = 'AgX - Base Contrast'
except Exception: pass
vl = sc.view_layers[0]; vl.use_pass_mist = True
world = bpy.data.worlds.new("w"); sc.world = world
wn = world.node_tree.nodes; wl = world.node_tree.links
env = wn.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(f'{A}/tex/sky.hdr')
wl.new(env.outputs[0], wn["Background"].inputs[0]); wn["Background"].inputs[1].default_value = 1.1
world.mist_settings.start = 4.0; world.mist_settings.depth = 90.0; world.mist_settings.falloff = 'QUADRATIC'

# ---------------------------------------------------------------- terrain
def fbm(x, y, oct=6, s=0.04, seed=0):
    r = np.random.default_rng(seed); tot = 0; amp = 1
    for o in range(oct):
        ph = r.random(4) * 100
        tot = tot + amp * (np.sin(x * s + ph[0]) * np.cos(y * s * 1.3 + ph[1]) + np.sin((x + y) * s * 0.7 + ph[2]) * 0.5)
        s *= 2.03; amp *= 0.5
    return tot

def Hf(x, y):
    side = np.maximum(0, np.abs(x - 0.0) - 7.0)
    return 0.62 * side ** 1.15 + 0.06 * y + 0.9 * fbm(x, y, seed=3) + 0.15 * fbm(x, y, s=0.6, seed=5)

N = 360
xs = np.linspace(-70, 70, N); ys = np.linspace(-20, 150, N)
X, Y = np.meshgrid(xs, ys); Z = Hf(X, Y)
verts = np.column_stack([X.ravel(), Y.ravel(), Z.ravel()])
faces = [(j * N + i, j * N + i + 1, (j + 1) * N + i + 1, (j + 1) * N + i) for j in range(N - 1) for i in range(N - 1)]
me = bpy.data.meshes.new("terrain"); me.from_pydata(verts.tolist(), [], faces)
uv = me.uv_layers.new(); uvd = np.zeros((len(me.loops), 2))
li = np.array([l.vertex_index for l in me.loops]); uvd[:, 0] = verts[li, 0] / 4.0; uvd[:, 1] = verts[li, 1] / 4.0
uv.data.foreach_set("uv", uvd.ravel())
for p in me.polygons: p.use_smooth = True
terrain = bpy.data.objects.new("terrain", me); sc.collection.objects.link(terrain)

def texset(nt, name, coord, scale=1.0):
    n = nt.nodes; out = {}
    mp = n.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (scale, scale, scale)
    nt.links.new(coord, mp.inputs["Vector"])
    for k in ("diff", "nor", "rough"):
        t = n.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(f'{A}/tex/{name}_{k}.jpg')
        if k != "diff": t.image.colorspace_settings.name = 'Non-Color'
        nt.links.new(mp.outputs[0], t.inputs[0]); out[k] = t
    return out

tm = bpy.data.materials.new("ground"); nt = tm.node_tree; n = nt.nodes
bs = n["Principled BSDF"]; tc = n.new("ShaderNodeTexCoord")
r = texset(nt, "gray_rocks", tc.outputs["UV"], 1.0)
l = texset(nt, "forest_leaves_02", tc.outputs["UV"], 1.6)
mo = texset(nt, "lichen_rock", tc.outputs["UV"], 0.7)
noi = n.new("ShaderNodeTexNoise"); noi.inputs["Scale"].default_value = 0.08; noi.inputs["Detail"].default_value = 6
nt.links.new(tc.outputs["Object"], noi.inputs["Vector"])
ramp = n.new("ShaderNodeValToRGB"); ramp.color_ramp.elements[0].position = 0.58; ramp.color_ramp.elements[1].position = 0.68
nt.links.new(noi.outputs["Fac"], ramp.inputs[0])
noi2 = n.new("ShaderNodeTexNoise"); noi2.inputs["Scale"].default_value = 0.15
nt.links.new(tc.outputs["Object"], noi2.inputs["Vector"])
ramp2 = n.new("ShaderNodeValToRGB"); ramp2.color_ramp.elements[0].position = 0.55; ramp2.color_ramp.elements[1].position = 0.7
nt.links.new(noi2.outputs["Fac"], ramp2.inputs[0])
def mix3(a, b, c, f1, f2, dtype='RGBA'):
    m1 = n.new("ShaderNodeMix"); m1.data_type = dtype
    nt.links.new(f1, m1.inputs["Factor"]); nt.links.new(a, m1.inputs[6 if dtype == 'RGBA' else 2]); nt.links.new(b, m1.inputs[7 if dtype == 'RGBA' else 3])
    m2 = n.new("ShaderNodeMix"); m2.data_type = dtype
    nt.links.new(f2, m2.inputs["Factor"]); nt.links.new(m1.outputs[2 if dtype == 'RGBA' else 0], m2.inputs[6 if dtype == 'RGBA' else 2]); nt.links.new(c, m2.inputs[7 if dtype == 'RGBA' else 3])
    return m2.outputs[2 if dtype == 'RGBA' else 0]
col = mix3(l["diff"].outputs[0], r["diff"].outputs[0], mo["diff"].outputs[0], ramp.outputs[0], ramp2.outputs[0])
hsv = n.new("ShaderNodeHueSaturation"); hsv.inputs["Saturation"].default_value = 0.75; hsv.inputs["Value"].default_value = 0.85
nt.links.new(col, hsv.inputs["Color"]); nt.links.new(hsv.outputs[0], bs.inputs["Base Color"])
nm = n.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 1.2
nt.links.new(mix3(l["nor"].outputs[0], r["nor"].outputs[0], mo["nor"].outputs[0], ramp.outputs[0], ramp2.outputs[0]), nm.inputs["Color"])
nt.links.new(nm.outputs[0], bs.inputs["Normal"])
bs.inputs["Roughness"].default_value = 0.9
terrain.data.materials.append(tm)

# ---------------------------------------------------------------- assets
def append(blend, names):
    with bpy.data.libraries.load(blend, link=False) as (src, dst):
        dst.objects = [x for x in src.objects if x in names]
    return {o.name: o for o in dst.objects}

LIB = bpy.data.collections.new("lib")  # holds templates, excluded from render
sc.collection.children.link(LIB)
rocks = append(f'{A}/rock_moss_set_01/rock_moss_set_01_2k.blend', [f'rock_moss_set_01_rock0{i}' for i in range(1, 7)])
rocks.update(append(f'{A}/rock_moss_set_02/rock_moss_set_02_2k.blend', [f'rock_moss_set_02_rock{i:02d}' for i in range(7, 14)]))
boulder = append(f'{A}/boulder_01/boulder_01_2k.blend', ['boulder_01_LOD0'])
face = append(f'{A}/rock_face_01/rock_face_01_2k.blend', ['rock_face_01'])
pines = append(f'{A}/pine_tree_01/pine_tree_01_2k.blend', ['pine_tree_01_a_LOD1', 'pine_tree_01_b_LOD1', 'pine_tree_01_c_LOD1'])
dead = append(f'{A}/dead_tree_trunk/dead_tree_trunk_2k.blend', ['dead_tree_trunk'])
shrub = append(f'{A}/shrub_02/shrub_02_2k.blend', ['shrub_02_a_LOD1', 'shrub_02_b_LOD1'])
for d in (rocks, boulder, face, pines, dead, shrub):
    for o in d.values():
        LIB.objects.link(o); o.location = (0, 0, -500)
vl.layer_collection.children["lib"].exclude = True

KEEP_CLEAR = [(-2.3, 0.2, 3.0), (0.4, 7.4, 2.2)]  # camera, family
def place(tmpl, x, y, s=1.0, rz=None, sink=0.0, rx=0.0, force=False):
    if not force and any((x - a) ** 2 + (y - b) ** 2 < (r + 0.5 * s) ** 2 for a, b, r in KEEP_CLEAR):
        return None
    o = tmpl.copy(); sc.collection.objects.link(o)
    o.location = (x, y, float(Hf(np.array(x), np.array(y))) - sink * s)
    o.rotation_euler = (rx, rx * 0.5, rng.random() * 6.283 if rz is None else rz)
    o.scale = (s, s, s); return o

rk = list(rocks.values())
# scree: rocks scattered up the valley and on slopes
for _ in range(420):
    x = rng.normal(0, 16); y = rng.uniform(-2, 110)
    s = rng.uniform(0.6, 2.6) * (1.6 if abs(x) > 8 else 1.0)
    place(rk[rng.integers(len(rk))], x, y, s, sink=0.15, rx=rng.normal(0, 0.3))
# the boulder field in the foreground right where the discovery happens
for (x, y, s) in [(4.2, 7.6, 1.5), (5.6, 9.4, 1.9), (3.0, 10.4, 1.1), (6.8, 6.2, 1.2), (2.3, 4.2, 0.8), (7.0, 12.5, 2.4)]:
    place(boulder['boulder_01_LOD0'], x, y, s, sink=0.25 + 0.06 * max(0, x - 5), force=True)
place(boulder['boulder_01_LOD0'], 5.2, 1.4, 2.2, sink=0.3, force=True)  # big foreground occluder (right)
# cliffs left & right
for (x, y, s, rz) in [(-22, 30, 9, 1.2), (24, 40, 10, -1.9), (-28, 70, 12, 1.4), (30, 85, 13, -1.6), (-18, 110, 14, 1.0), (16, 120, 15, -2.2)]:
    place(face['rock_face_01'], x, y, s, rz=rz, sink=0.2)
# pines on the slopes, a few on the floor; dead trunks; shrubs
pl = list(pines.values())
for _ in range(70):
    side = rng.choice([-1, 1]); x = side * rng.uniform(9, 40); y = rng.uniform(5, 140)
    place(pl[rng.integers(3)], x, y, rng.uniform(0.7, 1.2), sink=0.1)
for (x, y) in [(-6.5, 16), (8.5, 22), (-3, 34), (11, 46), (-9, 52)]:
    place(pl[rng.integers(3)], x, y, rng.uniform(0.8, 1.1), sink=0.1)
for _ in range(14):
    place(dead['dead_tree_trunk'], rng.normal(0, 10), rng.uniform(14, 70), rng.uniform(0.8, 1.4), sink=0.1, rx=rng.uniform(1.2, 1.5))
sh = list(shrub.values())
for _ in range(80):
    place(sh[rng.integers(2)], rng.normal(0, 12), rng.uniform(-1, 60), rng.uniform(0.6, 1.3), sink=0.05)

# ---------------------------------------------------------------- the family
def stand(arm, x, y, face_to, scale=1.0):
    h = float(Hf(np.array(x), np.array(y)))
    arm.location = (x, y, h + 0.818 * scale)
    d = Vector((face_to[0], face_to[1], 0)) - Vector((x, y, 0)); arm.rotation_euler = (0, 0, math.atan2(d.x, -d.y))

LEGS = {'thigh.L': ('aim', (0.04, 0, -1)), 'thigh.R': ('aim', (-0.04, 0, -1)),
        'shin.L': ('aim', (0.0, 0.03, -1)), 'shin.R': ('aim', (0.0, 0.03, -1))}
dad = MQ.build('dad', {'jacket': (0.10, 0.13, 0.08), 'trousers': (0.16, 0.15, 0.14), 'boots': (0.08, 0.05, 0.03), 'cap': (0.32, 0.07, 0.05)})
MQ.pose(dad, {**LEGS,
              'thigh.R': ('aim', (-0.04, -0.25, -1)), 'shin.R': ('aim', (0.0, 0.05, -1)),   # mid-step, frozen
              'chest': ('rot', (1, 0, 0), 6),
              'neck': ('rot', (1, 0, 0), 22), 'head': ('rot', (0, 0, 1), -8),
              'uarm.L': ('aim', (0.55, 0.55, -0.62)), 'farm.L': ('aim', (0.45, 0.65, -0.55)),   # arm back: stay behind me
              'uarm.R': ('aim', (-0.12, -0.12, -1)), 'farm.R': ('aim', (-0.05, -0.35, -1))})
stand(dad, 1.1, 7.0, (4.6, 8.4))
g1 = MQ.build('girl1', {'jacket': (0.55, 0.06, 0.04), 'trousers': (0.10, 0.11, 0.18), 'boots': (0.08, 0.05, 0.03), 'cap': (0.85, 0.72, 0.25)}, scale=0.72, head_scale=1.18)
MQ.pose(g1, {**LEGS, 'neck': ('rot', (1, 0, 0), 8),
             'uarm.R': ('aim', (-0.3, -0.7, -0.6)), 'farm.R': ('aim', (-0.1, -0.9, -0.3)),   # reaching for dad's hand
             'uarm.L': ('aim', (0.12, 0.05, -1)), 'farm.L': ('aim', (0.05, -0.2, -1))})
stand(g1, 0.25, 7.95, (3.5, 8.2), 0.72)
g2 = MQ.build('girl2', {'jacket': (0.10, 0.25, 0.42), 'trousers': (0.18, 0.13, 0.10), 'boots': (0.08, 0.05, 0.03), 'cap': (0.75, 0.75, 0.72)}, scale=0.64, head_scale=1.2)
MQ.pose(g2, {**LEGS, 'head': ('rot', (0, 0, 1), 15),
             'uarm.L': ('aim', (0.15, 0.05, -1)), 'farm.L': ('aim', (0.05, -0.2, -1)),
             'uarm.R': ('aim', (-0.15, 0.05, -1)), 'farm.R': ('aim', (-0.05, -0.2, -1))})
stand(g2, -0.55, 7.2, (3.0, 9.5), 0.64)

# ---------------------------------------------------------------- title in the valley
fc = bpy.data.curves.new("title", 'FONT'); fc.body = "ICE VALLEY"
fc.font = bpy.data.fonts.load('/usr/share/fonts/opentype/inter/Inter-Bold.otf')
fc.size = 7.5; fc.extrude = 0.25; fc.align_x = 'CENTER'; fc.space_character = 1.12
title = bpy.data.objects.new("title", fc)  # not linked: title is 2D in post
title.location = (-1.0, 58.0, float(Hf(np.array(-1.0), np.array(58.0))) + 3.0)
title.rotation_euler = (math.radians(90), 0, math.radians(8))
tmat = bpy.data.materials.new("titlem"); tb = tmat.node_tree.nodes["Principled BSDF"]
tb.inputs["Base Color"].default_value = (0.9, 0.92, 0.95, 1); tb.inputs["Roughness"].default_value = 0.6
tb.inputs["Emission Color"].default_value = (0.9, 0.95, 1.0, 1); tb.inputs["Emission Strength"].default_value = 0.6
title.data.materials.append(tmat)

# ---------------------------------------------------------------- camera
cd = bpy.data.cameras.new("cam"); cd.lens = 35; cd.dof.use_dof = True; cd.dof.aperture_fstop = 4.0
cam = bpy.data.objects.new("cam", cd); sc.collection.objects.link(cam); sc.camera = cam
cx, cy = -2.3, 0.2
cam.location = (cx, cy, float(Hf(np.array(cx), np.array(cy))) + 1.2)
tgt = Vector((1.8, 12.0, float(Hf(np.array(1.8), np.array(12.0))) + 1.45))
cam.rotation_euler = (tgt - cam.location).to_track_quat('-Z', 'Y').to_euler()
cd.dof.focus_object = dad

try:
    prefs = bpy.context.preferences.addons['cycles'].preferences
    for dt in ('OPTIX', 'CUDA', 'HIP', 'METAL', 'ONEAPI'):
        try:
            prefs.compute_device_type = dt; prefs.get_devices()
            if any(d.type == dt for d in prefs.devices):
                for d in prefs.devices: d.use = True
                sc.cycles.device = 'GPU'; break
        except Exception: pass
except Exception: pass

try: sc.render.image_settings.media_type = 'MULTI_LAYER_IMAGE'
except Exception as e: print('media_type', e)
sc.render.image_settings.file_format = 'OPEN_EXR_MULTILAYER'
sc.render.image_settings.color_depth = '16'
sc.render.filepath = OUT
bpy.ops.render.render(write_still=True)
print("saved", OUT)
