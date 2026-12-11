# Realistic test frame, built entirely in code (no AI, no downloaded assets): red blood cells flowing through a vessel.
# Cells use the measured red-blood-cell shape (Evans & Fung 1972 biconcave profile). Rendered with Blender Cycles:
# subsurface scattering on cells and vessel wall, displaced wrinkled wall, thin-lens depth of field, light haze.
# usage: python blood.py out.png [width height samples]
import sys, math, random
import bpy, bmesh
from mathutils import Vector, Euler

out = sys.argv[1] if len(sys.argv) > 1 else "/tmp/blood.png"
W, H = (int(sys.argv[2]), int(sys.argv[3])) if len(sys.argv) > 3 else (1280, 720)
SPP = int(sys.argv[4]) if len(sys.argv) > 4 else 64
rnd = random.Random(7)

bpy.ops.wm.read_factory_settings(use_empty=True)
sc = bpy.context.scene

# ------------------------------------------------------------ red blood cell mesh (units: 1 = 1 micrometre)
def rbc_mesh(name="RBC", R=3.91, nr=40, na=96):
    C0, C2, C4 = 0.81, 7.83, -4.39          # Evans-Fung coefficients (micrometres)
    def half(r):                             # half-thickness at radius r
        x = min(r / R, 1.0)
        return 0.5 * math.sqrt(max(0.0, 1 - x * x)) * (C0 + C2 * x * x + C4 * x ** 4)
    bm = bmesh.new()
    rings_top, rings_bot = [], []
    for i in range(nr + 1):
        # cluster rings toward the rim, where the profile curves fastest
        r = R * math.sin(0.5 * math.pi * i / nr)
        ht = half(r)
        top, bot = [], []
        for j in range(na):
            a = 2 * math.pi * j / na
            if i == nr:
                v = bm.verts.new((r * math.cos(a), r * math.sin(a), 0)); top.append(v); bot.append(v)
            else:
                top.append(bm.verts.new((r * math.cos(a), r * math.sin(a), ht)))
                bot.append(bm.verts.new((r * math.cos(a), r * math.sin(a), -ht)))
        rings_top.append(top); rings_bot.append(bot)
    ct = bm.verts.new((0, 0, half(0))); cb = bm.verts.new((0, 0, -half(0)))
    # centre fans
    for j in range(na):
        k = (j + 1) % na
        bm.faces.new((ct, rings_top[0][j], rings_top[0][k]))
        bm.faces.new((cb, rings_bot[0][k], rings_bot[0][j]))
    for i in range(nr):
        for j in range(na):
            k = (j + 1) % na
            t0, t1 = rings_top[i], rings_top[i + 1]
            b0, b1 = rings_bot[i], rings_bot[i + 1]
            if i + 1 == nr:
                bm.faces.new((t0[j], t1[j], t0[k])) if t1[j] == t1[k] else bm.faces.new((t0[j], t1[j], t1[k], t0[k]))
                bm.faces.new((b0[k], b1[k], b0[j])) if b1[j] == b1[k] else bm.faces.new((b0[k], b1[k], b1[j], b0[j]))
            else:
                bm.faces.new((t0[j], t1[j], t1[k], t0[k]))
                bm.faces.new((b0[k], b1[k], b1[j], b0[j]))
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    return me

# ------------------------------------------------------------ materials
def node_mat(name):
    m = bpy.data.materials.new(name); m.use_nodes = True
    return m, m.node_tree.nodes, m.node_tree.links

def cell_material():
    m, N, L = node_mat("RBC")
    b = N["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.42, 0.018, 0.02, 1)
    b.inputs["Subsurface Weight"].default_value = 0.6
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.18, 0.12)
    b.inputs["Subsurface Scale"].default_value = 0.6
    b.inputs["Roughness"].default_value = 0.32
    b.inputs["Coat Weight"].default_value = 0.25
    b.inputs["Coat Roughness"].default_value = 0.18
    b.inputs["Sheen Weight"].default_value = 0.15
    # fine membrane texture as bump
    tex = N.new("ShaderNodeTexNoise"); tex.inputs["Scale"].default_value = 9.0; tex.inputs["Detail"].default_value = 6
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.08; bump.inputs["Distance"].default_value = 0.02
    L.new(tex.outputs["Fac"], bump.inputs["Height"]); L.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m

def wall_material():
    m, N, L = node_mat("Wall")
    b = N["Principled BSDF"]
    co = N.new("ShaderNodeTexCoord")
    mp = N.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1.0, 1.0, 0.35)
    L.new(co.outputs["Object"], mp.inputs["Vector"])
    # long fibrous streaks along the vessel + mottling
    wave = N.new("ShaderNodeTexWave"); wave.wave_type = "BANDS"; wave.bands_direction = "Z"
    wave.inputs["Scale"].default_value = 0.35; wave.inputs["Distortion"].default_value = 9.0; wave.inputs["Detail"].default_value = 8
    L.new(mp.outputs["Vector"], wave.inputs["Vector"])
    noi = N.new("ShaderNodeTexNoise"); noi.inputs["Scale"].default_value = 0.6; noi.inputs["Detail"].default_value = 10
    L.new(co.outputs["Object"], noi.inputs["Vector"])
    ramp = N.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color = (0.16, 0.008, 0.012, 1)
    ramp.color_ramp.elements[1].color = (0.62, 0.10, 0.10, 1)
    mix = N.new("ShaderNodeMath"); mix.operation = "MULTIPLY_ADD"
    mix.inputs[1].default_value = 0.65; L.new(wave.outputs["Fac"], mix.inputs[0]); L.new(noi.outputs["Fac"], mix.inputs[2])
    L.new(mix.outputs[0], ramp.inputs["Fac"]); L.new(ramp.outputs["Color"], b.inputs["Base Color"])
    b.inputs["Subsurface Weight"].default_value = 0.8
    b.inputs["Subsurface Radius"].default_value = (1.0, 0.25, 0.18)
    b.inputs["Subsurface Scale"].default_value = 1.5
    b.inputs["Roughness"].default_value = 0.42
    b.inputs["Coat Weight"].default_value = 0.35; b.inputs["Coat Roughness"].default_value = 0.25   # wet sheen
    bump = N.new("ShaderNodeBump"); bump.inputs["Strength"].default_value = 0.35
    L.new(wave.outputs["Fac"], bump.inputs["Height"]); L.new(bump.outputs["Normal"], b.inputs["Normal"])
    # wrinkles as real displacement
    disp = N.new("ShaderNodeDisplacement"); disp.inputs["Scale"].default_value = 0.9; disp.inputs["Midlevel"].default_value = 0.5
    L.new(mix.outputs[0], disp.inputs["Height"])
    L.new(disp.outputs["Displacement"], N["Material Output"].inputs["Displacement"])
    m.displacement_method = "BOTH"
    return m

# ------------------------------------------------------------ vessel: a gently curving tube, camera inside
def vessel(radius=14.0, length=220.0, seg=160, rings=260):
    bm = bmesh.new(); rows = []
    for i in range(rings + 1):
        z = -length * i / rings
        bend = Vector((10 * math.sin(z * 0.012), 7 * math.sin(z * 0.009 + 1.0), 0))
        rr = radius * (1 + 0.06 * math.sin(z * 0.05) + 0.04 * math.sin(z * 0.13 + 2))
        row = []
        for j in range(seg):
            a = 2 * math.pi * j / seg
            row.append(bm.verts.new(bend + Vector((rr * math.cos(a), rr * math.sin(a), z))))
        rows.append(row)
    for i in range(rings):
        for j in range(seg):
            k = (j + 1) % seg
            bm.faces.new((rows[i][j], rows[i][k], rows[i + 1][k], rows[i + 1][j]))
    me = bpy.data.meshes.new("Vessel"); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    ob = bpy.data.objects.new("Vessel", me); sc.collection.objects.link(ob)
    sub = ob.modifiers.new("sub", "SUBSURF"); sub.levels = sub.render_levels = 1
    ob.data.materials.append(wall_material())
    return ob

def centre(z):
    return Vector((10 * math.sin(z * 0.012), 7 * math.sin(z * 0.009 + 1.0), z))

V = vessel()
cell_me = rbc_mesh(); cm = cell_material(); cell_me.materials.append(cm)

# cells: a few hero cells near camera, a stream further down the vessel
placed = []
def add_cell(p, rot, s=1.0):
    for q, qs in placed:
        if (q - p).length < 7.6 * max(s, qs): return False
    ob = bpy.data.objects.new("cell", cell_me); ob.location = p; ob.rotation_euler = rot; ob.scale = (s, s, s)
    sc.collection.objects.link(ob); placed.append((p, s)); return ob

hero = [ ((-4.5, 5.0, -24), (0.4, 1.0, 0.2), 1.0), ((9.0, 6.0, -30), (1.45, -0.5, 1.0), 1.0)]
hero_obs = []
for p, r, s in hero:
    hero_obs.append(add_cell(centre(p[2]) + Vector((p[0], p[1], 0)), Euler(r), s))
n = 0
while n < 120:
    z = -rnd.uniform(26, 200)
    a = rnd.uniform(0, 2 * math.pi); rr = 11.0 * math.sqrt(rnd.uniform(0, 1))
    p = centre(z) + Vector((rr * math.cos(a), rr * math.sin(a), 0))
    if add_cell(p, Euler((rnd.uniform(0, math.pi), rnd.uniform(0, math.pi), rnd.uniform(0, math.pi)))): n += 1

# ------------------------------------------------------------ camera, lights, world
cam_d = bpy.data.cameras.new("Cam"); cam = bpy.data.objects.new("Cam", cam_d); sc.collection.objects.link(cam); sc.camera = cam
cam.location = centre(0) + Vector((0, -1.5, 0))
look = centre(-60) + Vector((2, 0, 0))
cam.rotation_euler = (look - cam.location).to_track_quat("-Z", "Y").to_euler()
cam_d.lens = 24; cam_d.sensor_width = 36
# hero cell placed in the camera's own frame: right of centre, slightly low, ~11 units from the lens
Rm = cam.rotation_euler.to_matrix()
fwd, right, up = Rm @ Vector((0, 0, -1)), Rm @ Vector((1, 0, 0)), Rm @ Vector((0, 1, 0))
hp = cam.location + fwd * 15.0 + right * 4.6 + up * (-0.9)
placed[:] = [q for q in placed if (q[0] - hp).length > 7.0]
for ob in list(sc.collection.objects):
    if ob.name.startswith("cell") and (ob.location - hp).length < 7.0: bpy.data.objects.remove(ob)
hero_ob = bpy.data.objects.new("cell_hero", cell_me); hero_ob.location = hp
hero_ob.rotation_euler = (fwd.to_track_quat("Z", "Y") @ Euler((0.95, 0.35, 0.2)).to_quaternion()).to_euler()
sc.collection.objects.link(hero_ob)
cam_d.dof.use_dof = True; cam_d.dof.focus_object = hero_ob   # keep the hero cell sharp
cam_d.dof.aperture_fstop = 0.09   # scene units are micrometres-as-metres, so a very wide aperture gives macro-lens blur

def light(kind, loc, energy, color, size=2.0):
    ld = bpy.data.lights.new(kind, kind); ld.energy = energy; ld.color = color
    if kind in ("POINT", "SPOT"): ld.shadow_soft_size = size
    ob = bpy.data.objects.new(kind, ld); ob.location = loc; sc.collection.objects.link(ob); return ob
light("POINT", centre(-2) + Vector((-4, 6, 0)), 9000, (1.0, 0.86, 0.8), 3)        # key light near the lens
light("POINT", centre(-70), 60000, (1.0, 0.45, 0.4), 6)                          # glow deep down the vessel
light("POINT", centre(-130), 90000, (1.0, 0.4, 0.38), 8)
light("POINT", centre(-35) + Vector((8, -6, 0)), 6000, (1.0, 0.7, 0.65), 2)

world = bpy.data.worlds.new("W"); sc.world = world; world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value = (0.02, 0.0, 0.0, 1)
# faint haze inside the vessel (volume on the world)
vol = world.node_tree.nodes.new("ShaderNodeVolumePrincipled")
vol.inputs["Density"].default_value = 0.0012; vol.inputs["Color"].default_value = (1.0, 0.45, 0.4, 1)
world.node_tree.links.new(vol.outputs[0], world.node_tree.nodes["World Output"].inputs["Volume"])

# ------------------------------------------------------------ render
sc.render.engine = "CYCLES"
sc.cycles.device = "CPU"
sc.cycles.samples = SPP
sc.cycles.use_denoising = True
sc.cycles.max_bounces = 8; sc.cycles.volume_bounces = 1
sc.cycles.volume_step_rate = 4.0
sc.render.resolution_x, sc.render.resolution_y = W, H
sc.view_settings.view_transform = "AgX"; sc.view_settings.look = "AgX - Medium High Contrast"
sc.render.image_settings.file_format = "PNG"
sc.render.filepath = out
bpy.ops.render.render(write_still=True)
print("wrote", out)
