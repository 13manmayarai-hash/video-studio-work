# Under the bed · the bedroom in Blender (Cycles) with the two hand-drawn Open Peeps characters as flat cut-outs standing in it.
#   blender-as-python:  python scene.py -- '{"still": 1, "out": "/tmp/still_1.png", "samples": 128}'
# Metres, z up. The bed's head is against the back wall (y = +1.9); the camera side is -y. Assets: Poly Haven (CC0), fetched to PH.
import bpy, bmesh, math, os, sys, json
from mathutils import Vector

HERE = os.path.dirname(os.path.abspath(__file__))
PH = os.environ.get("PH", "/home/user/dl/ph")
A = json.loads(sys.argv[sys.argv.index("--") + 1]) if "--" in sys.argv else {}
STILL, OUT, SAMPLES = int(A.get("still", 0)), A.get("out", "/tmp/still.png"), int(A.get("samples", 128))
SCALE = float(A.get("scale", 1.0))

# ---------------- layout (same marks as the cartoon-kit version) ----------------
ROOM = dict(x0=-2.2, x1=2.8, y0=-2.8, y1=1.9, H=3.0)
BED = dict(x0=-0.6, x1=1.0, y0=-0.2, y1=1.85, clear=0.62, rail=0.13, mattress=0.2)
TOP = BED["clear"] + BED["rail"] + BED["mattress"]
PILLOW_HERS, PILLOW_HIS = (-0.17, 1.5), (0.57, 1.5)
WIN = dict(y=0.55, sill=0.95, w=1.15, h=1.3)
NIGHTSTAND, ALMIRAH, DOOR = (1.4, 1.62), (2.25, 1.55), dict(y=-0.9, w=0.95, h=2.15)
SUN_DIR = Vector((-0.88, -0.3, 0.24)).normalized()   # towards the sun: low evening sun outside the left window

# ---------------- render settings ----------------
bpy.ops.wm.read_factory_settings(use_empty=True)
S = bpy.context.scene
S.render.engine = "CYCLES"; S.cycles.device = "CPU"; S.cycles.samples = SAMPLES; S.cycles.use_adaptive_sampling = True
S.cycles.use_denoising = True; S.cycles.denoiser = "OPENIMAGEDENOISE"
S.cycles.max_bounces = 6; S.cycles.diffuse_bounces = 4; S.cycles.glossy_bounces = 2; S.cycles.transparent_max_bounces = 8
S.render.resolution_x, S.render.resolution_y = int(1080 * SCALE), int(1920 * SCALE)
S.view_settings.view_transform = "AgX"; S.view_settings.look = "AgX - Medium High Contrast"; S.view_settings.exposure = float(A.get("exposure", 0.4))
S.render.threads_mode = "AUTO"

# ---------------- helpers ----------------
def link(o): S.collection.objects.link(o); return o
def mesh_obj(name, bm, mat=None, loc=(0, 0, 0), rot=(0, 0, 0), bevel=0.0):
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = link(bpy.data.objects.new(name, me)); o.location = loc; o.rotation_euler = rot
    if mat: me.materials.append(mat)
    if bevel > 0:
        m = o.modifiers.new("bev", "BEVEL"); m.width = bevel; m.segments = 3; m.limit_method = "ANGLE"
    for p in me.polygons: p.use_smooth = bevel > 0
    return o
def box(name, size, loc, mat, bevel=0.01, rot=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts: v.co = Vector((v.co.x * size[0], v.co.y * size[1], v.co.z * size[2]))
    return mesh_obj(name, bm, mat, loc, rot, bevel)
def cyl(name, r, h, loc, mat, r2=None, seg=24, rot=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r2 if r2 is not None else r, depth=h)
    o = mesh_obj(name, bm, mat, loc, rot); [setattr(p, "use_smooth", True) for p in o.data.polygons]; return o
def ball(name, r, loc, mat, s=(1, 1, 1)):
    bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=24, v_segments=14, radius=r)
    for v in bm.verts: v.co = Vector((v.co.x * s[0], v.co.y * s[1], v.co.z * s[2]))
    o = mesh_obj(name, bm, mat, loc); [setattr(p, "use_smooth", True) for p in o.data.polygons]; return o

def mat_flat(name, color, rough=0.6, metal=0.0, emit=None, estr=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1); b.inputs["Roughness"].default_value = rough; b.inputs["Metallic"].default_value = metal
    if emit: b.inputs["Emission Color"].default_value = (*emit, 1); b.inputs["Emission Strength"].default_value = estr
    return m
def hexc(h): h = h.lstrip("#"); c = [int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)]; return tuple(x / 12.92 if x <= 0.04045 else ((x + 0.055) / 1.055) ** 2.4 for x in c)
def find(folder, *keys, skip=(".gltf", ".bin")):
    """first file under `folder` (sub-folders too, e.g. a glTF texture set's textures/) whose name holds one of the keys"""
    for root, _, files in sorted(os.walk(folder)) if os.path.isdir(folder) else []:
        for f in sorted(files):
            if any(k in f.lower() for k in keys) and not f.endswith(skip): return os.path.join(root, f)
    return None
def mat_ph(name, aid, tile=1.0, tint=None, rough_mul=1.0, image=None):
    """Poly Haven texture set (or one of our own images) on box projection in object space; `tile` = metres per repeat."""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    tc = nt.nodes.new("ShaderNodeTexCoord"); mp = nt.nodes.new("ShaderNodeMapping"); mp.inputs["Scale"].default_value = (1 / tile, 1 / tile, 1 / tile)
    nt.links.new(tc.outputs["Object"], mp.inputs["Vector"])
    def tex(path, nonc=False):
        n = nt.nodes.new("ShaderNodeTexImage"); n.image = bpy.data.images.load(path); n.projection = "BOX"; n.projection_blend = 0.25
        if nonc: n.image.colorspace_settings.name = "Non-Color"
        nt.links.new(mp.outputs["Vector"], n.inputs["Vector"]); return n
    d = os.path.join(PH, aid) if aid else None
    diff = image or (d and find(d, "diff", "_col"))
    print("TEX", name, aid, "->", diff, os.listdir(d) if d and os.path.isdir(d) else "no folder", flush=True)
    if diff:
        t = tex(diff)
        if tint:
            mul = nt.nodes.new("ShaderNodeVectorMath"); mul.operation = "MULTIPLY"; mul.inputs[1].default_value = tint
            nt.links.new(t.outputs["Color"], mul.inputs[0]); nt.links.new(mul.outputs[0], b.inputs["Base Color"])
        else: nt.links.new(t.outputs["Color"], b.inputs["Base Color"])
    else: b.inputs["Base Color"].default_value = (*(tint or (0.5, 0.5, 0.5)), 1)
    r = d and find(d, "rough")
    if r:
        t = tex(r, True); mm = nt.nodes.new("ShaderNodeMath"); mm.operation = "MULTIPLY"; mm.inputs[1].default_value = rough_mul
        nt.links.new(t.outputs["Color"], mm.inputs[0]); nt.links.new(mm.outputs[0], b.inputs["Roughness"])
    else: b.inputs["Roughness"].default_value = 0.7 * rough_mul
    n = d and find(d, "nor_gl")
    if n:
        t = tex(n, True); nm = nt.nodes.new("ShaderNodeNormalMap"); nm.inputs["Strength"].default_value = 0.6
        nt.links.new(t.outputs["Color"], nm.inputs["Color"]); nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    return m
def mat_image(name, path, emit=0.0, rough=0.8):
    """a flat drawing on a plane (uses the plane's own UVs, with its alpha): the characters, the notes, the calendar"""
    m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; b = nt.nodes["Principled BSDF"]
    t = nt.nodes.new("ShaderNodeTexImage"); t.image = bpy.data.images.load(path); t.interpolation = "Cubic"
    nt.links.new(t.outputs["Color"], b.inputs["Base Color"]); nt.links.new(t.outputs["Alpha"], b.inputs["Alpha"])
    b.inputs["Roughness"].default_value = rough
    if emit > 0: nt.links.new(t.outputs["Color"], b.inputs["Emission Color"]); b.inputs["Emission Strength"].default_value = emit
    return m
def plane(name, w, h, loc, mat, rot=(0, 0, 0)):
    bm = bmesh.new(); bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=0.5)
    uv = bm.loops.layers.uv.new("UVMap")
    for f in bm.faces:
        for l in f.loops: l[uv].uv = (l.vert.co.x + 0.5, l.vert.co.y + 0.5)
    for v in bm.verts: v.co = Vector((v.co.x * w, v.co.y * h, 0))
    return mesh_obj(name, bm, mat, loc, rot)
def import_model(aid, height, at, rot_z=0.0, z0=0.0, fit="z"):
    """import a Poly Haven glTF model, scale it so its height (or width) matches, stand it on z0 at `at`"""
    d = os.path.join(PH, aid); g = find(d, ".gltf", skip=(".bin",))
    if not g: print("MISSING", aid, flush=True); return None
    before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=g); new = [o for o in bpy.data.objects if o not in before]
    root = bpy.data.objects.new(aid, None); link(root)
    for o in new:
        if o.parent is None: o.parent = root
    bpy.context.view_layer.update()
    pts = [o.matrix_world @ Vector(c) for o in new if o.type == "MESH" for c in o.bound_box]
    lo = Vector((min(p.x for p in pts), min(p.y for p in pts), min(p.z for p in pts))); hi = Vector((max(p.x for p in pts), max(p.y for p in pts), max(p.z for p in pts)))
    size = hi - lo; k = height / (size.z if fit == "z" else max(size.x, size.y))
    root.scale = (k, k, k); root.rotation_euler = (0, 0, rot_z)
    c = (lo + hi) / 2; bpy.context.view_layer.update()
    root.location = Vector((at[0], at[1], z0)) - root.matrix_world.to_3x3() @ Vector((c.x, c.y, lo.z)) * 1.0
    return root

# ---------------- materials ----------------
WOOD = mat_ph("teak", "dark_wood", tile=1.2, tint=(1.0, 0.72, 0.5))
WOOD_LIGHT = mat_ph("teak_light", "dark_wood", tile=1.2, tint=(1.35, 1.0, 0.7))
FLOOR = mat_ph("floor", "terrazzo_tiles", tile=1.0, rough_mul=0.7)
WALL = mat_ph("wall", "painted_plaster_wall", tile=2.0, tint=hexc("#ecd6a8"))
WALL_LOW = mat_ph("wall_low", "painted_plaster_wall", tile=2.0, tint=hexc("#a8613f"))
CEIL = mat_flat("ceiling", hexc("#f2ede2"), 0.9)
SKIRT = mat_flat("skirting", hexc("#4a2c1c"), 0.5)
GREEN = mat_flat("window_green", hexc("#3f8a5e"), 0.45)
IRON = mat_flat("iron", hexc("#2d3038"), 0.4, 0.6)
BRASS = mat_flat("brass", hexc("#d9a93e"), 0.3, 1.0)
SHEET = mat_flat("sheet", hexc("#e9dcc0"), 0.97)   # plain cotton
MATTRESS = mat_flat("mattress", hexc("#f1e6cf"), 0.9)
PIPING = mat_flat("piping", hexc("#c8343c"), 0.7)
QUILT = mat_flat("quilt", hexc("#2f4f9c"), 0.95)
PILLOW_W, PILLOW_B = mat_flat("pillow_hers", hexc("#fdf8ee"), 0.95), mat_flat("pillow_his", hexc("#f4efe3"), 0.95)
PINK, NAVY = mat_flat("pink", hexc("#e0457b"), 0.7), mat_flat("navy", hexc("#27409a"), 0.7)
DARK = mat_flat("underside", hexc("#3a2416"), 0.9)

# ---------------- the room: floor, walls (left one with the window hole), ceiling, a closed front wall behind the cameras ----------------
x0, x1, y0, y1, H = ROOM["x0"], ROOM["x1"], ROOM["y0"], ROOM["y1"], ROOM["H"]; T = 0.12; W, D = x1 - x0, y1 - y0; DADO = 1.0
box("floor", (W, D, 0.02), ((x0 + x1) / 2, (y0 + y1) / 2, -0.01), FLOOR, 0)
box("ceiling", (W + 2 * T, D + 2 * T, T), ((x0 + x1) / 2, (y0 + y1) / 2, H + T / 2), CEIL, 0)
def wall_y(y, a, b):   # a wall across x at y, from x=a to b, two colours
    box("wall", (b - a, T, H - DADO), ((a + b) / 2, y, DADO + (H - DADO) / 2), WALL, 0); box("wall_low", (b - a, T, DADO), ((a + b) / 2, y, DADO / 2), WALL_LOW, 0)
def wall_x(x, a, b, z0=0, z1=H):
    if z1 > DADO: box("wall", (T, b - a, z1 - max(z0, DADO)), (x, (a + b) / 2, max(z0, DADO) + (z1 - max(z0, DADO)) / 2), WALL, 0)
    if z0 < DADO: box("wall_low", (T, b - a, min(z1, DADO) - z0), (x, (a + b) / 2, z0 + (min(z1, DADO) - z0) / 2), WALL_LOW, 0)
wall_y(y1 + T / 2, x0 - T, x1 + T); wall_y(y0 - T / 2, x0 - T, x1 + T)
wz0, wz1, wy0, wy1 = WIN["sill"], WIN["sill"] + WIN["h"], WIN["y"] - WIN["w"] / 2, WIN["y"] + WIN["w"] / 2
wall_x(x0 - T / 2, y0, wy0); wall_x(x0 - T / 2, wy1, y1); wall_x(x0 - T / 2, wy0, wy1, 0, wz0); wall_x(x0 - T / 2, wy0, wy1, wz1, H)
dy0, dy1 = DOOR["y"] - DOOR["w"] / 2, DOOR["y"] + DOOR["w"] / 2
wall_x(x1 + T / 2, y0, dy0); wall_x(x1 + T / 2, dy1, y1); wall_x(x1 + T / 2, dy0, dy1, DOOR["h"], H)
box("corridor", (0.1, 1.6, 2.4), (x1 + 1.2, DOOR["y"], 1.2), mat_flat("corridor", hexc("#e8d39a"), 0.9), 0)   # the corridor wall seen through the door
for (sx, sy, l, along_x) in [(0, y1 - 0.012, W, True), (x0 + 0.012, 0, D, False), (x1 - 0.012, 0, D, False)]:
    box("skirt", (l, 0.025, 0.09) if along_x else (0.025, l, 0.09), ((x0 + x1) / 2 if along_x else sx, sy if along_x else (y0 + y1) / 2, 0.045), SKIRT, 0.004)
    box("dado_line", (l, 0.02, 0.03) if along_x else (0.02, l, 0.03), ((x0 + x1) / 2 if along_x else sx, sy if along_x else (y0 + y1) / 2, DADO), SKIRT, 0.004)

# ---------------- the window: green frame, iron grill, open shutters, stone sill, a tulsi pot ----------------
cx = x0 + 0.02
for z in (wz0 - 0.035, wz1 + 0.035): box("win_frame", (0.16, WIN["w"] + 0.14, 0.07), (cx, WIN["y"], z), GREEN)
for s in (-1, 1): box("win_frame", (0.16, 0.07, WIN["h"] + 0.14), (cx, WIN["y"] + s * (WIN["w"] / 2 + 0.035), (wz0 + wz1) / 2), GREEN)
box("win_bar", (0.06, WIN["w"], 0.05), (x0 - 0.02, WIN["y"], (wz0 + wz1) / 2 + 0.05), GREEN)
for k in range(1, 9): cyl("grill", 0.011, WIN["h"], (x0 - 0.04, wy0 + k / 9 * WIN["w"], (wz0 + wz1) / 2), IRON, seg=10)
box("sill", (0.28, WIN["w"] + 0.3, 0.04), (x0 + 0.08, WIN["y"], wz0 - 0.085), mat_flat("stone", hexc("#d9cdb8"), 0.6))
for s in (-1, 1):
    sh = box("shutter", (0.04, WIN["w"] / 2 - 0.02, WIN["h"] - 0.04), (0, 0, 0), GREEN, 0.008)
    piv = link(bpy.data.objects.new("shutter_pivot", None)); piv.location = (x0 + 0.06, WIN["y"] + s * (WIN["w"] / 2 + 0.06), (wz0 + wz1) / 2); piv.rotation_euler = (0, 0, -s * 1.05)
    sh.parent = piv; sh.location = (0, -s * (WIN["w"] / 4 - 0.01), 0)
cyl("tulsi_pot", 0.075, 0.13, (x0 + 0.1, WIN["y"] - 0.34, wz0 + 0.0), mat_flat("clay", hexc("#b5532f"), 0.8), r2=0.09)
for k in range(9): a = k * 2.4; ball("tulsi", 0.045, (x0 + 0.1 + math.cos(a) * 0.05, WIN["y"] - 0.34 + math.sin(a) * 0.05, wz0 + 0.12 + (k % 3) * 0.04), mat_flat("leaf", hexc("#3e8f45"), 0.8), (1, 1, 0.7))
cyl("curtain_rod", 0.012, WIN["w"] + 1.0, (x0 + 0.13, WIN["y"], wz1 + 0.21), BRASS, rot=(math.pi / 2, 0, 0), seg=10)
CURT = mat_flat("curtain", hexc("#e9b23a"), 0.95); CURT.node_tree.nodes["Principled BSDF"].inputs["Subsurface Weight"].default_value = 0.0
for s in (-1, 1):   # gathered curtains: a wavy strip on each side of the window
    bm = bmesh.new(); prev = None; Wc, Hc, n = 0.45, 1.75, 28
    verts = [[bm.verts.new((0.035 * math.sin(i / n * Wc * 38), (i / n - 0.5) * Wc, z)) for z in (0, Hc)] for i in range(n + 1)]
    for i in range(n): bm.faces.new((verts[i][0], verts[i + 1][0], verts[i + 1][1], verts[i][1]))
    mesh_obj("curtain", bm, CURT, (x0 + 0.13, WIN["y"] + s * (WIN["w"] / 2 + 0.3), wz1 + 0.2 - Hc))

# ---------------- the bed: a classic palang that reads as a bed from any angle ----------------
bx0, bx1, by0, by1, clear, rail, mt = BED["x0"], BED["x1"], BED["y0"], BED["y1"], BED["clear"], BED["rail"], BED["mattress"]; bw, bd = bx1 - bx0, by1 - by0
def post(x, y, h):
    cyl("post", 0.058, h, (x, y, h / 2), WOOD, r2=0.05, seg=20); cyl("post_cap", 0.07, 0.05, (x, y, 0.025), BRASS)
    for z in (clear * 0.3, clear * 0.7, TOP + 0.08): ball("post_ring", 0.082, (x, y, z), WOOD, (1, 1, 0.62))
    ball("finial", 0.07, (x, y, h + 0.04), WOOD); cyl("finial_neck", 0.03, 0.05, (x, y, h + 0.1), WOOD, seg=12); ball("finial_tip", 0.035, (x, y, h + 0.14), BRASS)
for x in (bx0 + 0.05, bx1 - 0.05): post(x, by0 + 0.05, TOP + 0.3); post(x, by1 - 0.05, clear + 1.1)
box("rail_foot", (bw, 0.07, rail), ((bx0 + bx1) / 2, by0 + 0.04, clear + rail / 2), WOOD, 0.015)
for x in (bx0 + 0.04, bx1 - 0.04): box("rail_side", (0.07, bd, rail), (x, (by0 + by1) / 2, clear + rail / 2), WOOD, 0.015)
box("moulding", (bw + 0.02, 0.09, 0.025), ((bx0 + bx1) / 2, by0 + 0.04, clear + rail), WOOD_LIGHT, 0.008)
for x in (bx0 + 0.04, bx1 - 0.04): box("moulding", (0.09, bd, 0.025), (x, (by0 + by1) / 2, clear + rail), WOOD_LIGHT, 0.008)
box("foot_bar", (bw - 0.1, 0.06, 0.06), ((bx0 + bx1) / 2, by0 + 0.05, TOP + 0.24), WOOD, 0.02)
for k in range(1, 8):
    x = bx0 + 0.05 + k / 8 * (bw - 0.1); zc = (TOP + 0.22 + clear + rail) / 2
    cyl("spindle", 0.018, TOP + 0.22 - (clear + rail), (x, by0 + 0.05, zc), WOOD, seg=12); ball("spindle_knob", 0.03, (x, by0 + 0.05, zc), WOOD, (1, 1, 1.6))
box("headboard", (bw - 0.1, 0.07, 0.95), ((bx0 + bx1) / 2, by1 - 0.04, clear + 0.62), WOOD, 0.02)
cyl("headboard_crest", bw / 2 - 0.05, 0.07, ((bx0 + bx1) / 2, by1 - 0.04, clear + 1.08), WOOD, rot=(math.pi / 2, 0, 0), seg=48)
for k in (-1, 0, 1): box("headboard_panel", (0.4, 0.02, 0.45), ((bx0 + bx1) / 2 + k * 0.48, by1 - 0.085, clear + 0.72), WOOD_LIGHT, 0.01)
box("slats", (bw - 0.08, bd - 0.12, 0.025), ((bx0 + bx1) / 2, (by0 + by1) / 2, clear + 0.012), DARK, 0)
box("mattress", (bw - 0.08, bd - 0.12, mt), ((bx0 + bx1) / 2, (by0 + by1) / 2, clear + rail + mt / 2), MATTRESS, 0.05)
box("sheet_top", (bw - 0.05, bd - 0.1, 0.025), ((bx0 + bx1) / 2, (by0 + by1) / 2, TOP + 0.005), SHEET, 0.012)
for x in (bx0 + 0.018, bx1 - 0.018):
    box("sheet_side", (0.012, bd - 0.12, 0.1), (x, (by0 + by1) / 2, TOP - 0.045), SHEET, 0); box("piping", (0.02, bd - 0.12, 0.018), (x, (by0 + by1) / 2, TOP - 0.095), PIPING, 0.006)
box("sheet_foot", (bw - 0.06, 0.012, 0.1), ((bx0 + bx1) / 2, by0 + 0.065, TOP - 0.045), SHEET, 0); box("piping", (bw - 0.06, 0.02, 0.018), ((bx0 + bx1) / 2, by0 + 0.065, TOP - 0.095), PIPING, 0.006)
box("quilt", (bw - 0.16, 0.42, 0.09), ((bx0 + bx1) / 2, by0 + 0.45, TOP + 0.06), QUILT, 0.04); box("quilt_edge", (bw - 0.15, 0.43, 0.025), ((bx0 + bx1) / 2, by0 + 0.45, TOP + 0.025), PIPING, 0.01)
for (px, py), m, e in ((PILLOW_HERS, PILLOW_W, PINK), (PILLOW_HIS, PILLOW_B, NAVY)):
    box("pillow", (0.6, 0.38, 0.15), (px, py, TOP + 0.085), m, 0.07); box("pillow_edge", (0.62, 0.4, 0.02), (px, py, TOP + 0.085), e, 0.01)
# under the bed: a steel trunk on the far side, a shoe box
box("trunk", (0.75, 0.5, 0.32), (bx1 - 0.48, by1 - 0.55, 0.16), mat_flat("trunk", hexc("#4c6a96"), 0.4, 0.4), 0.02)
box("shoebox", (0.34, 0.22, 0.14), (bx1 - 0.3, by1 - 1.25, 0.07), mat_flat("shoebox", hexc("#e0a64a"), 0.8), 0.01)

# ---------------- furniture from Poly Haven (CC0): nightstand, cabinet as the almirah, ceiling fan, wall clock ----------------
import_model("ClassicNightstand_01", 0.62, NIGHTSTAND, rot_z=math.pi)
# a teak almirah: carcass, cornice, plinth, two panelled doors, brass handles
ax, ay = ALMIRAH; aw, ad, ah = 1.0, 0.55, 1.95
box("almirah", (aw, ad, ah - 0.1), (ax, ay, 0.1 + (ah - 0.1) / 2), WOOD, 0.01)
box("almirah_plinth", (aw + 0.04, ad + 0.03, 0.1), (ax, ay, 0.05), DARK, 0.005)
box("almirah_cornice", (aw + 0.08, ad + 0.06, 0.07), (ax, ay, ah + 0.035), WOOD, 0.015)
for sx in (-1, 1):
    cx = ax + sx * aw / 4
    box("almirah_door", (aw / 2 - 0.03, 0.025, ah - 0.26), (cx, ay - ad / 2 - 0.012, 0.13 + (ah - 0.26) / 2), WOOD, 0.006)
    for zc, hh in ((0.62, 0.7), (1.42, 0.62)):
        box("almirah_panel", (aw / 2 - 0.16, 0.012, hh), (cx, ay - ad / 2 - 0.028, zc), WOOD_LIGHT, 0.01)
    cyl("almirah_handle", 0.012, 0.16, (ax + sx * 0.05, ay - ad / 2 - 0.045, 1.05), BRASS)
fan = import_model("ceiling_fan", 0.55, ((bx0 + bx1) / 2, 0.8), z0=H - 0.55)
clock = import_model("wall_clock", 0.32, (1.9, y1 - 0.03), rot_z=0.0, z0=2.1, fit="xy")
# the lamp on the nightstand: brass stem, glowing cream shade, a warm bulb
nx, ny = NIGHTSTAND; cyl("lamp_base", 0.07, 0.03, (nx - 0.1, ny, 0.655), BRASS); cyl("lamp_stem", 0.016, 0.3, (nx - 0.1, ny, 0.8), BRASS)
SHADE = mat_flat("shade", hexc("#fff1d0"), 0.9, emit=hexc("#ffc46a"), estr=3.0)
cyl("lamp_shade", 0.16, 0.2, (nx - 0.1, ny, 1.02), SHADE, r2=0.1, seg=32)
L = bpy.data.lights.new("lamp", "POINT"); L.energy = 110; L.color = (1.0, 0.72, 0.42); L.shadow_soft_size = 0.05; o = link(bpy.data.objects.new("lamp", L)); o.location = (nx - 0.1, ny, 0.98)
# his keys and a steel tumbler on the nightstand
cyl("tumbler", 0.032, 0.1, (nx + 0.13, ny - 0.08, 0.68), mat_flat("steel", hexc("#c8ccd4"), 0.15, 1.0), r2=0.037)
box("key_tag", (0.045, 0.03, 0.006), (nx + 0.02, ny - 0.15, 0.636), mat_flat("tag", hexc("#d63a3a"), 0.6), 0.003)

# ---------------- flat painted things: calendar, rug, slippers, the door ----------------
plane("calendar", 0.34, 0.51, (x0 + 0.01, 1.45, 1.75), mat_image("calendar", os.path.join(HERE, "tex", "calendar.png")), rot=(math.pi / 2, 0, math.pi / 2))
plane("rug", 1.1, 1.65, (1.6, 0.2, 0.004), mat_image("rug", os.path.join(HERE, "tex", "rug.png"), rough=0.98), rot=(0, 0, 0.08))
def slipper(col, strap, x, y, rz):
    a = box("slipper", (0.1, 0.25, 0.022), (x, y, 0.011), mat_flat("slip", hexc(col), 0.7), 0.01); a.rotation_euler = (0, 0, rz)
    b = box("strap", (0.105, 0.03, 0.035), (x - math.sin(rz) * 0.05, y + math.cos(rz) * 0.05, 0.03), mat_flat("strap", hexc(strap), 0.6), 0.012); b.rotation_euler = (0.2, 0, rz)
slipper("#f48fb1", "#e0457b", -0.82, -0.18, 0.3); slipper("#f48fb1", "#e0457b", -0.68, -0.24, 0.12)
slipper("#8a5a3a", "#5a3520", 1.45, -0.15, -0.2); slipper("#8a5a3a", "#5a3520", 1.62, -0.2, -0.4)
door = box("door", (0.045, DOOR["w"] - 0.03, DOOR["h"] - 0.02), (0, 0, 0), WOOD, 0.01)
dp = link(bpy.data.objects.new("door_pivot", None)); dp.location = (x1, dy0, DOOR["h"] / 2); dp.rotation_euler = (0, 0, 1.15); door.parent = dp; door.location = (0, DOOR["w"] / 2, 0)

# ---------------- light: the sun through the window, the sky, a soft bounce in the room ----------------
w = bpy.data.worlds.new("W"); S.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes["Background"]
hdr = find(os.path.join(PH, "kloppenheim_06_puresky"), ".hdr", ".exr")
if hdr:
    env = nt.nodes.new("ShaderNodeTexEnvironment"); env.image = bpy.data.images.load(hdr); nt.links.new(env.outputs["Color"], bg.inputs["Color"])
bg.inputs["Strength"].default_value = float(A.get("sky", 0.4))
sun = bpy.data.lights.new("sun", "SUN"); sun.energy = float(A.get("sun", 6.0)); sun.angle = math.radians(1.2); sun.color = (1.0, 0.6, 0.32)
so = link(bpy.data.objects.new("sun", sun)); so.rotation_euler = SUN_DIR.to_track_quat("Z", "Y").to_euler()
fill = bpy.data.lights.new("bounce", "AREA"); fill.shape = "RECTANGLE"; fill.size, fill.size_y = 3.0, 3.0; fill.energy = float(A.get("fill", 45)); fill.color = (1.0, 0.84, 0.68)
fo = link(bpy.data.objects.new("bounce", fill)); fo.location = (0.3, -0.6, H - 0.05)

# ---------------- the shot's own pieces: notes, characters, feet ----------------
def facing(obj_loc, cam_loc):   # z rotation so a vertical plane (made in x-z) faces the camera
    d = Vector(cam_loc) - Vector(obj_loc); return math.atan2(d.y, d.x) + math.pi / 2
def cutout(name, png, head_at, head_px, head_m, cam_loc, aspect=1.0):
    """a drawn character as a flat card standing in the room, turned to the camera. head_px = (x, y, width) of the head in the
    704-wide drawing; the card is scaled so the head is head_m metres wide and placed so the head centre lands on head_at."""
    w = head_m * 704 / head_px[2]; h = w * aspect; rz = facing(head_at, cam_loc)
    dx = (0.5 - head_px[0] / 704) * w; dz = -(0.5 - head_px[1] / (704 * aspect)) * h
    right = Vector((math.cos(rz), math.sin(rz), 0)); c = Vector(head_at) + right * dx + Vector((0, 0, dz))
    o = plane(name, w, h, (0, 0, 0), mat_image(name, os.path.join(HERE, "cast", png), emit=float(A.get("card_glow", 0.25))), rot=(math.pi / 2, 0, rz))
    o.location = c; return o
CAMS = {   # position, target, vertical field of view (deg)
    0: ((1.12, 0.6, 1.48), (0.55, 1.42, 0.98), 50),
    1: ((0.5, -1.45, 0.52), (0.2, 0.0, 0.5), 56),
    2: ((0.85, -0.95, 1.4), (1.45, 0.72, 1.3), 50),
    3: ((0.1, -0.6, 1.45), (1.48, 0.7, 1.35), 48),
    4: ((0.75, -1.75, 1.05), (0.2, 0.3, 0.5), 56),
    7: ((0.28, -2.6, 1.25), (0.28, -0.45, 1.05), 54),   # face test: the two of them side by side in front of the bed
    9: ((2.6, -2.6, 2.8), (-0.6, 1.0, 0.5), 70),   # a look at the whole room (a check, not a shot)
    8: ((2.6, -2.6, 2.8), (-0.6, 1.0, 0.5), 70),   # the same, lit by the sun alone (a check of where the sun falls)
}
cam_loc, cam_tgt, fov = CAMS[STILL]
if STILL == 8: sun.energy = 30; fill.energy = 0; bg.inputs["Strength"].default_value = 0.05
note1 = plane("note1", 0.28, 0.2, (PILLOW_HIS[0], PILLOW_HIS[1] - 0.05, TOP + 0.175), mat_image("note1", os.path.join(HERE, "tex", "note1.png")))
note1.rotation_euler = (math.radians(28), 0, math.radians(-6))
if STILL == 4: note1.data.materials[0] = mat_image("note2", os.path.join(HERE, "tex", "note2.png"))
PEOPLE = A.get("people")   # the kit's people layer for this shot (a transparent PNG from the same camera): composited after
MASK = bool(A.get("mask"))  # render where the people layer shows through the room (white) instead of the room itself
PEOPLE_AT = {1: (0.12, -0.08, 0.3), 2: (1.45, 0.72, 1.3), 3: (1.45, 0.72, 1.3), 4: (0.12, -0.12, 0.15), 7: (0.28, -0.45, 1.2)}
if PEOPLE: pass
elif STILL == 1:
    cutout("wife", "wife_peek.png", (0.12, -0.08, 0.27), (440, 380, 300), 0.27, cam_loc)
elif STILL == 2:
    cutout("husband", "husband_note.png", (1.45, 0.72, 1.56), (411, 352, 300), 0.27, cam_loc, aspect=1150 / 704)
elif STILL == 3:
    cutout("husband", "husband_phone.png", (1.45, 0.72, 1.56), (411, 352, 300), 0.27, cam_loc, aspect=1150 / 704)
elif STILL == 4:   # his two big bare feet, toes up, out from under the foot of the bed, striped pyjama legs going in
    SKIN, TOE, PJ, PJ2 = mat_flat("skin", hexc("#b97d52"), 0.6), mat_flat("toe", hexc("#c78a5e"), 0.6), mat_flat("pyj", hexc("#3d5fa8"), 0.9), mat_flat("pyj2", hexc("#e9eef8"), 0.9)
    for s in (-1, 1):
        x = (bx0 + bx1) / 2 - 0.08 + s * 0.2
        cyl("pyjama", 0.1, 1.0, (x, by0 + 0.25, 0.12), PJ, rot=(math.pi / 2, 0, 0)); [cyl("pyj_stripe", 0.102, 0.04, (x, yy, 0.12), PJ2, rot=(math.pi / 2, 0, 0)) for yy in (0.05, -0.1, 0.25, 0.45)]
        ball("sole", 0.16, (x, by0 - 0.3, 0.17), SKIN, (0.85, 0.55, 1.2))
        for k in range(5):
            a = -0.9 + k * 0.45; r = 0.045 if k == (0 if s > 0 else 4) else 0.032
            ball("toe", r, (x - s * math.sin(a) * 0.09, by0 - 0.33, 0.34 + math.cos(a) * 0.02 - abs(a) * 0.03), TOE, (1, 0.9, 1.1))

c = bpy.data.cameras.new("C"); c.sensor_fit = "VERTICAL"; c.sensor_height = 24; c.lens = 12 / math.tan(math.radians(fov) / 2); c.clip_start = 0.02
co = link(bpy.data.objects.new("Cam", c)); S.camera = co; co.location = cam_loc
co.rotation_euler = (Vector(cam_tgt) - Vector(cam_loc)).to_track_quat("-Z", "Y").to_euler()
if PEOPLE and MASK:
    # a sheet filling the camera's view at the people's depth: white where the people layer is opaque. Everything else in the room
    # turns black, so whatever stands between the camera and the people (the bed rail, the floor) covers them.
    fwd = (Vector(cam_tgt) - Vector(cam_loc)).normalized(); d = (Vector(PEOPLE_AT[STILL]) - Vector(cam_loc)).dot(fwd)
    hh = 2 * d * math.tan(math.radians(fov) / 2); ww = hh * S.render.resolution_x / S.render.resolution_y
    me = bpy.data.meshes.new("people"); me.from_pydata([(-ww / 2, -hh / 2, 0), (ww / 2, -hh / 2, 0), (ww / 2, hh / 2, 0), (-ww / 2, hh / 2, 0)], [], [(0, 1, 2, 3)])
    uv = me.uv_layers.new(); [setattr(uv.data[k], "uv", c) for k, c in enumerate(((0, 0), (1, 0), (1, 1), (0, 1)))]
    pm = bpy.data.materials.new("people"); pm.use_nodes = True; nt2 = pm.node_tree; nt2.nodes.clear()
    tx = nt2.nodes.new("ShaderNodeTexImage"); tx.image = bpy.data.images.load(PEOPLE); tx.interpolation = "Linear"
    em = nt2.nodes.new("ShaderNodeEmission"); em.inputs["Color"].default_value = (1, 1, 1, 1); tr = nt2.nodes.new("ShaderNodeBsdfTransparent")
    mx = nt2.nodes.new("ShaderNodeMixShader"); out = nt2.nodes.new("ShaderNodeOutputMaterial")
    nt2.links.new(tx.outputs["Alpha"], mx.inputs[0]); nt2.links.new(tr.outputs[0], mx.inputs[1]); nt2.links.new(em.outputs[0], mx.inputs[2]); nt2.links.new(mx.outputs[0], out.inputs["Surface"])
    black = bpy.data.materials.new("black"); black.use_nodes = True; bn = black.node_tree; bn.nodes.clear()
    be = bn.nodes.new("ShaderNodeEmission"); be.inputs["Color"].default_value = (0, 0, 0, 1); bo = bn.nodes.new("ShaderNodeOutputMaterial"); bn.links.new(be.outputs[0], bo.inputs["Surface"])
    for o in list(bpy.data.objects):
        if o.type == "MESH":
            o.data.materials.clear(); o.data.materials.append(black)
            for slot in o.material_slots: slot.link = "OBJECT"; slot.material = black
    po = bpy.data.objects.new("people", me); link(po); me.materials.append(pm); po.parent = co; po.location = (0, 0, -d)
    S.world.node_tree.nodes["Background"].inputs["Strength"].default_value = 0.0
    S.cycles.samples = 24; S.cycles.use_denoising = False; S.cycles.use_adaptive_sampling = False
    S.view_settings.view_transform = "Standard"; S.view_settings.look = "None"; S.view_settings.exposure = 0.0
S.render.filepath = OUT; bpy.ops.render.render(write_still=True); print("DONE", OUT, flush=True)
