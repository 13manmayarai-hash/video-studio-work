"""Night railway world for the GTR cold open. Track runs along Y; the Up line is at x=-2, trains travel toward -Y."""
import bpy, bmesh, math, random
from mathutils import Vector

def mat(name, rgb, rough=0.7, emit=None, estr=0.0, bump=0.0, noise_col=0.0, scale=40.0):
    m = bpy.data.materials.get(name)
    if m: return m
    m = bpy.data.materials.new(name); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*rgb, 1); b.inputs['Roughness'].default_value = rough
    if emit:
        b.inputs['Emission Color'].default_value = (*emit, 1); b.inputs['Emission Strength'].default_value = estr
    if bump or noise_col:
        tc = nt.nodes.new('ShaderNodeTexCoord'); n = nt.nodes.new('ShaderNodeTexNoise')
        n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 6
        nt.links.new(tc.outputs['Object'], n.inputs['Vector'])
        if bump:
            bp = nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value = bump
            nt.links.new(n.outputs['Fac'], bp.inputs['Height']); nt.links.new(bp.outputs['Normal'], b.inputs['Normal'])
        if noise_col:
            mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'
            mx.inputs['A'].default_value = (*[c * (1 - noise_col) for c in rgb], 1); mx.inputs['B'].default_value = (*[min(1, c * (1 + noise_col)) for c in rgb], 1)
            nt.links.new(n.outputs['Fac'], mx.inputs['Factor']); nt.links.new(mx.outputs['Result'], b.inputs['Base Color'])
    return m

def obj_from(name, verts, faces, material, smooth=False):
    me = bpy.data.meshes.new(name); me.from_pydata(verts, [], faces)
    for p in me.polygons: p.use_smooth = smooth
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    me.materials.append(material); return o

def box(name, size, loc, material, bevel=0.0, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot); o = bpy.context.object; o.name = name
    o.scale = size; bpy.ops.object.transform_apply(scale=True)
    if bevel:
        m = o.modifiers.new('b', 'BEVEL'); m.width = bevel; m.segments = 3
    o.data.materials.append(material); return o

def cyl(name, r, depth, loc, material, rot=(0, 0, 0), verts=24, caps=True):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=depth, location=loc, rotation=rot, vertices=verts, end_fill_type=('NGON' if caps else 'NOTHING'))
    o = bpy.context.object; o.name = name; o.data.materials.append(material)
    for p in o.data.polygons: p.use_smooth = True
    return o

def extrude_profile(name, prof, y0, y1, material):
    v = [(x, y0, z) for x, z in prof] + [(x, y1, z) for x, z in prof]; n = len(prof)
    f = [(i, i + 1, n + i + 1, n + i) for i in range(n - 1)]
    return obj_from(name, v, f, material)

def setup(W=960, H=540, spp=48, exposure=0.0):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.render.engine = 'CYCLES'; sc.cycles.samples = spp; sc.cycles.use_denoising = True
    sc.cycles.max_bounces = 6; sc.cycles.volume_step_rate = 4; sc.cycles.volume_max_steps = 128
    sc.render.resolution_x, sc.render.resolution_y = W, H
    sc.view_settings.view_transform = 'AgX'; sc.view_settings.exposure = exposure
    try: sc.view_settings.look = 'AgX - Medium High Contrast'
    except Exception: pass
    return sc

def night(sky=(0.012, 0.018, 0.04), moon=1.4):
    sc = bpy.context.scene
    w = bpy.data.worlds.new('w'); sc.world = w; w.node_tree.nodes['Background'].inputs[0].default_value = (*sky, 1)
    l = bpy.data.lights.new('moon', 'SUN'); l.energy = moon; l.color = (0.62, 0.72, 1.0); l.angle = math.radians(1.5)
    o = bpy.data.objects.new('moon', l); sc.collection.objects.link(o); o.rotation_euler = (math.radians(62), 0, math.radians(150))

def mist(density=0.012, size=(120, 400, 30), loc=(0, 0, 5), col=(0.75, 0.8, 0.9)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc); o = bpy.context.object; o.name = 'mist'; o.scale = size
    m = bpy.data.materials.new('mist'); nt = m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF'])
    v = nt.nodes.new('ShaderNodeVolumePrincipled'); v.inputs['Density'].default_value = density
    v.inputs['Color'].default_value = (*col, 1)
    # thicker near the ground
    tc = nt.nodes.new('ShaderNodeTexCoord'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); mr = nt.nodes.new('ShaderNodeMapRange')
    mr.inputs['From Min'].default_value = -3; mr.inputs['From Max'].default_value = 6
    mr.inputs['To Min'].default_value = density * 2.5; mr.inputs['To Max'].default_value = density * 0.08
    nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    gz = nt.nodes.new('ShaderNodeAttribute')  # unused; keep simple via world-space z
    geo = nt.nodes.new('ShaderNodeNewGeometry'); sep2 = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(geo.outputs['Position'], sep2.inputs[0]); nt.links.new(sep2.outputs['Z'], mr.inputs['Value'])
    nt.links.new(mr.outputs['Result'], v.inputs['Density'])
    nt.links.new(v.outputs[0], nt.nodes['Material Output'].inputs['Volume'])
    o.data.materials.append(m); return o

def railway(y0=-300, y1=300, tracks=(-2.0, 2.0), sleepers=True):
    grass = mat('grass', (0.025, 0.035, 0.018), 0.9, bump=0.4, noise_col=0.45, scale=8)
    ballast = mat('ballast', (0.09, 0.085, 0.08), 0.95, bump=1.0, noise_col=0.5, scale=160)
    steel = mat('rail', (0.35, 0.33, 0.31), 0.35)
    wood = mat('sleeper', (0.05, 0.04, 0.032), 0.9, bump=0.3, scale=30)
    extrude_profile('embank', [(-80, -2.6), (-8, -2.6), (-4.6, 0.0), (4.6, 0.0), (8, -2.6), (80, -2.6)], y0, y1, grass)
    for tx in tracks:
        extrude_profile(f'ballast{tx}', [(tx - 2.0, 0.0), (tx - 1.5, 0.28), (tx + 1.5, 0.28), (tx + 2.0, 0.0)], y0, y1, ballast)
        for s in (-0.7175, 0.7175):
            box(f'rail{tx}{s}', (0.07, y1 - y0, 0.15), (tx + s, (y0 + y1) / 2, 0.28 + 0.15 + 0.075), steel)
        if sleepers:
            sl = box(f'sleepers{tx}', (2.6, 0.25, 0.14), (tx, y0 + 1, 0.35), wood)
            a = sl.modifiers.new('a', 'ARRAY'); a.count = int((y1 - y0) / 0.75); a.relative_offset_displace = (0, 3.0, 0)
    return 0.43 + 0.075  # rail top z

def bushes(n=60, seed=3, xr=(5.0, 9.0), yr=(-60, 60), side=1, avoid=None):
    random.seed(seed); m = mat('bush', (0.012, 0.022, 0.01), 0.85, bump=0.8, noise_col=0.5, scale=12)
    out = []
    for i in range(n):
        x = side * random.uniform(*xr); y = random.uniform(*yr)
        if avoid and avoid(x, y): continue
        z = -2.6 * max(0, min(1, (abs(x) - 4.6) / 3.4))
        r = random.uniform(0.6, 1.4)
        bpy.ops.mesh.primitive_ico_sphere_add(radius=r, subdivisions=3, location=(x, y, z + r * 0.45))
        o = bpy.context.object; o.scale = (1.0, random.uniform(1, 1.8), random.uniform(0.6, 0.9))
        d = o.modifiers.new('d', 'DISPLACE'); t = bpy.data.textures.new('bt%d' % i, 'CLOUDS'); t.noise_scale = 0.35; d.texture = t; d.strength = 0.45
        for p in o.data.polygons: p.use_smooth = True
        o.data.materials.append(m); out.append(o)
    return out

def treeline(y=-140, n=40, seed=5):
    random.seed(seed); m = mat('trees', (0.006, 0.009, 0.006), 0.9)
    for i in range(n):
        x = random.uniform(-90, 90); r = random.uniform(3, 7)
        if abs(x) < 14: x = math.copysign(14 + random.uniform(0, 20), x if x else 1)
        bpy.ops.mesh.primitive_ico_sphere_add(radius=r, subdivisions=2, location=(x, y + random.uniform(-15, 15), -2.6 + r * 0.9))
        o = bpy.context.object; o.scale = (1, 1, random.uniform(1.0, 1.6)); o.data.materials.append(m)
        for p in o.data.polygons: p.use_smooth = True

def signal(x=-3.7, y=0.0, green=True, red=False, ladder=True, gstr=5.0, rstr=5.0):
    """British 3-aspect colour-light signal, 4.5 m tall overall (green top, yellow, red bottom).
    Head 0.45 m wide x 1.25 m tall from 3.2 m; lenses 0.2 m; platform at 2.4 m with ladder and handrail."""
    black = mat('sigblack', (0.012, 0.012, 0.012), 0.5); post = mat('sigpost', (0.08, 0.08, 0.075), 0.6, bump=0.2)
    cyl('post', 0.08, 3.25, (x, y, 1.625), post)
    box('head', (0.45, 0.28, 1.25), (x, y, 3.85), black, bevel=0.05)
    box('cap', (0.5, 0.34, 0.05), (x, y, 4.49), black, bevel=0.02)
    lamps = {}
    for nm, z, on, col, es in (('green', 4.22, green, (0.1, 1.0, 0.35), gstr), ('yellow', 3.85, False, (1.0, 0.7, 0.1), 0),
                               ('red', 3.48, red, (1.0, 0.06, 0.03), rstr)):
        lm = mat('lamp_%s_%s' % (nm, es if on else 0), [c * 0.08 for c in col], 0.2, emit=col, estr=(es if on else 0.0))
        lamps[nm] = cyl('lamp_' + nm, 0.1, 0.03, (x, y - 0.15, z), lm, rot=(math.radians(90), 0, 0))
        hood = cyl('hood_' + nm, 0.125, 0.32, (x, y - 0.30, z + 0.015), black, rot=(math.radians(90), 0, 0), caps=False)
        sol = hood.modifiers.new('s', 'SOLIDIFY'); sol.thickness = 0.01
        if on:
            L = bpy.data.lights.new('sig_' + nm, 'SPOT'); L.energy = 80 * es; L.color = col; L.spot_size = math.radians(70); L.shadow_soft_size = 0.08
            o = bpy.data.objects.new('sig_' + nm, L); bpy.context.scene.collection.objects.link(o)
            o.location = (x, y - 0.25, z); o.rotation_euler = (math.radians(-90), 0, 0)
    # v4: identification plate (white enamel, black band) and the signal-post telephone box at shoulder height on the post
    plate = mat('sigplate', (0.75, 0.74, 0.7), 0.4); band = mat('sigband', (0.02, 0.02, 0.02), 0.5)
    box('sig_plate', (0.26, 0.02, 0.18), (x, y - 0.09, 2.95), plate, bevel=0.01)
    box('sig_plate_band', (0.26, 0.022, 0.04), (x, y - 0.09, 2.95), band)
    tel = mat('sigtel', (0.06, 0.07, 0.06), 0.5, bump=0.1)
    box('sig_tel', (0.22, 0.14, 0.3), (x, y - 0.15, 1.45), tel, bevel=0.015)
    box('sig_tel_lid', (0.25, 0.17, 0.03), (x, y - 0.15, 1.61), tel, bevel=0.01)
    box('sig_tel_diamond', (0.09, 0.01, 0.09), (x, y - 0.225, 1.45), plate, rot=(0, math.radians(45), 0))
    if ladder:
        for s in (-0.2, 0.2):
            box('lrail%s' % s, (0.035, 0.035, 2.4), (x - 0.75 + s, y + 0.05, 1.2), post)
        for i in range(8):
            box('rung%d' % i, (0.4, 0.03, 0.03), (x - 0.75, y + 0.05, 0.25 + i * 0.3), post)
        box('platform', (1.0, 0.8, 0.06), (x - 0.6, y - 0.05, 2.4), post)
        for gx in range(9): box('grating', (0.02, 0.78, 0.065), (x - 1.05 + gx * 0.11, y - 0.05, 2.4), black)   # v4b: open-grid deck
        for px, py in ((-1.08, -0.43), (-1.08, 0.33), (-0.12, -0.43)):
            box('rail_post', (0.03, 0.03, 1.0), (x + px, y + py, 2.9), post)
        box('handrail', (0.96, 0.03, 0.03), (x - 0.6, y - 0.43, 3.4), post)
        box('handrail2', (0.03, 0.76, 0.03), (x - 1.08, y - 0.05, 3.4), post)
    return lamps

def loco(y=0.0, x=-2.0, headlight=True, rail_z=0.5):
    """Class-40-like diesel. Nose (front) at y, facing +Y; body extends toward -Y. Returns y of the rear end."""
    body = mat('locobody', (0.03, 0.06, 0.035), 0.45)
    under = mat('under', (0.01, 0.01, 0.01), 0.8)
    L = 21.0; z0 = rail_z + 1.0
    box('loco_body', (2.75, L - 2.4, 2.75), (x, y - L / 2 - 1.2, z0 + 1.375), body, bevel=0.12)
    box('loco_nose', (2.6, 1.6, 1.5), (x, y - 0.8, z0 + 0.75), body, bevel=0.35)
    box('loco_cab', (2.75, 1.2, 1.35), (x, y - 1.8, z0 + 2.05), body, bevel=0.2)
    box('loco_under', (2.4, L, 0.9), (x, y - L / 2, rail_z + 0.55), under)
    win = mat('cabwin', (0.02, 0.02, 0.02), 0.05, emit=(1.0, 0.75, 0.45), estr=1.5)
    for s in (-0.6, 0.6): box('cabwin%s' % s, (0.9, 0.05, 0.55), (x + s, y - 1.18, z0 + 2.2), win)
    if headlight:
        hl = mat('headlamp', (0.2, 0.2, 0.2), 0.1, emit=(1.0, 0.92, 0.75), estr=400)
        cyl('headlamp', 0.16, 0.08, (x, y + 0.02, z0 + 0.95), hl, rot=(math.radians(90), 0, 0))
        S = bpy.data.lights.new('headbeam', 'SPOT'); S.energy = 30000; S.spot_size = math.radians(30); S.spot_blend = 0.6; S.color = (1, 0.93, 0.8)
        o = bpy.data.objects.new('headbeam', S); bpy.context.scene.collection.objects.link(o)
        o.location = (x, y + 0.3, z0 + 0.95); o.rotation_euler = (math.radians(95), 0, 0)
    return y - L

def coach(y, x=-2.0, rail_z=0.5, n=1, lit=True):
    """Travelling Post Office coaches behind a loco whose rear end is at y (they extend toward -Y)."""
    red = mat('tpo', (0.09, 0.012, 0.01), 0.5); under = bpy.data.materials.get('under') or mat('under', (0.01, 0.01, 0.01), 0.8)
    winm = mat('tpowin', (0.02, 0.02, 0.02), 0.1, emit=(1.0, 0.78, 0.5), estr=(3.0 if lit else 0.0))
    for k in range(n):
        y0 = y - k * 20.6 - 0.6
        box('coach%d' % k, (2.75, 19.8, 2.8), (x, y0 - 9.9, rail_z + 1.0 + 1.4), red, bevel=0.15)
        box('cund%d' % k, (2.3, 19.8, 0.8), (x, y0 - 9.9, rail_z + 0.5), under)
        for j in range(6):
            for s in (-1.38, 1.38):
                box('w%d_%d_%s' % (k, j, s), (0.03, 0.9, 0.6), (x + s, y0 - 2 - j * 3.1, rail_z + 2.7), winm)

def camera(loc, target, lens=35, dof=None):
    sc = bpy.context.scene
    cd = bpy.data.cameras.new('cam'); cd.lens = lens; cd.clip_end = 2000
    if dof:
        cd.dof.use_dof = True; cd.dof.focus_distance = dof[0]; cd.dof.aperture_fstop = dof[1]
    c = bpy.data.objects.new('cam', cd); sc.collection.objects.link(c); sc.camera = c
    c.location = loc; c.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return c

def render(path):
    bpy.context.scene.render.filepath = path; bpy.ops.render.render(write_still=True); print('saved', path)
