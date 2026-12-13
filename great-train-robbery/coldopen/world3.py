"""v3 shared world for the GTR cold open: ONE fixed night railway cutting used by every exterior shot.

Built from Poly Haven CC0 assets (textures, shrub/fern/grass/tree models, moonlit HDRI) fetched with ph_get.py
into $PH (default /home/user/assets_ph). Layout (metres):
  track along Y; trains travel +Y (nose +Y). Up line x=-2, Down line x=+2. Formation z=0.
  cess flat to |x|=5.2, cutting sides rise to z=2.8 at |x|=12, farmland beyond.
  signal at (SIGX=-4.6, 0) in the cess. Gang hide-out: left bank, x -6.5..-8, y 6..16 (shrubs kept clear of their bodies).
"""
import bpy, bmesh, math, random, os
from mathutils import Vector, noise
import world as W0

PH = os.environ.get('PH', '/home/user/assets_ph')
RAIL_TOP = 0.611
SIGX = -4.6
setup, camera, render, box, cyl, mat, signal = W0.setup, W0.camera, W0.render, W0.box, W0.cyl, W0.mat, W0.signal

# ---------------------------------------------------------------- materials
def _img(nt, path, non_color=False):
    n = nt.nodes.new('ShaderNodeTexImage'); n.image = bpy.data.images.load(path, check_existing=True)
    if non_color: n.image.colorspace_settings.name = 'Non-Color'
    return n

def _sock(node, name, typ):
    return next(x for x in node.inputs if x.name == name and x.type == typ and x.enabled) if any(x.name == name and x.type == typ and x.enabled for x in node.inputs) else next(x for x in node.inputs if x.name == name and x.type == typ)

def _rgbmix(nt, a, b, fac, blend='MIX'):
    mx = nt.nodes.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = blend
    for sock, v in ((_sock(mx, 'A', 'RGBA'), a), (_sock(mx, 'B', 'RGBA'), b)):
        if isinstance(v, tuple): sock.default_value = (*v, 1)
        else: nt.links.new(v, sock)
    if isinstance(fac, float): mx.inputs['Factor'].default_value = fac
    else: nt.links.new(fac, mx.inputs['Factor'])
    return next(o for o in mx.outputs if o.type == 'RGBA')

def pbr_nodes(nt, asset, scale=1.0, tint=None, bump=1.0, rough_mul=1.0, coord='Object', sat=1.0):
    """add a Poly Haven texture set to node tree nt; returns (color, roughness, normal, disp) output sockets"""
    d = f'{PH}/textures/{asset}/textures/'
    f = {k: next((d + x for x in os.listdir(d) if f'_{k}_' in x), None) for k in ('diff', 'rough', 'nor_gl', 'disp')}
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (scale,) * 3
    nt.links.new(tc.outputs[coord], mp.inputs['Vector'])
    imgs = {}
    for k, p in f.items():
        if not p: continue
        im = _img(nt, p, non_color=(k != 'diff')); im.projection = 'BOX'; im.projection_blend = 0.3
        nt.links.new(mp.outputs['Vector'], im.inputs['Vector']); imgs[k] = im
    col = imgs['diff'].outputs['Color']
    if sat != 1.0:
        hs = nt.nodes.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value = sat; nt.links.new(col, hs.inputs['Color']); col = hs.outputs['Color']
    if tint: col = _rgbmix(nt, col, tint, 1.0, 'MULTIPLY')
    rough = None
    if 'rough' in imgs:
        mr = nt.nodes.new('ShaderNodeMath'); mr.operation = 'MULTIPLY'; mr.inputs[1].default_value = rough_mul
        nt.links.new(imgs['rough'].outputs['Color'], mr.inputs[0]); rough = mr.outputs[0]
    nor = None
    if 'nor_gl' in imgs:
        nm = nt.nodes.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value = bump
        nt.links.new(imgs['nor_gl'].outputs['Color'], nm.inputs['Color']); nor = nm.outputs['Normal']
    return col, rough, nor, (imgs['disp'].outputs['Color'] if 'disp' in imgs else None)

def pbr(asset, scale=1.0, tint=None, bump=1.0, rough_mul=1.0, coord='Object', disp=0.0, sat=1.0):
    """Material from a Poly Haven texture set (diff / rough / nor_gl / disp), box-projected."""
    name = f'pbr_{asset}_{scale}_{tint}_{sat}'
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    col, rough, nor, dsp = pbr_nodes(nt, asset, scale, tint, bump, rough_mul, coord, sat)
    nt.links.new(col, b.inputs['Base Color'])
    if rough: nt.links.new(rough, b.inputs['Roughness'])
    if nor: nt.links.new(nor, b.inputs['Normal'])
    if disp and dsp:
        dn = nt.nodes.new('ShaderNodeDisplacement'); dn.inputs['Scale'].default_value = disp; dn.inputs['Midlevel'].default_value = 0.5
        nt.links.new(dsp, dn.inputs['Height']); nt.links.new(dn.outputs[0], nt.nodes['Material Output'].inputs['Displacement'])
        m.displacement_method = 'BOTH'
    return m

def ground_mat():
    """grass / forest floor mixed by large-scale noise, darkened slightly for a summer night."""
    if 'ground' in bpy.data.materials: return bpy.data.materials['ground']
    m = bpy.data.materials.new('ground'); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    ca, ra, na, _ = pbr_nodes(nt, 'leafy_grass', 0.45, tint=(0.09, 0.16, 0.05), sat=1.25)
    cb, rb, nb, _ = pbr_nodes(nt, 'forest_ground_04', 0.35, tint=(0.2, 0.2, 0.16))
    tc = nt.nodes.new('ShaderNodeTexCoord'); nz = nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 0.08; nz.inputs['Detail'].default_value = 4
    cr = nt.nodes.new('ShaderNodeMapRange'); cr.inputs['From Min'].default_value = 0.62; cr.inputs['From Max'].default_value = 0.72
    nt.links.new(tc.outputs['Object'], nz.inputs['Vector']); nt.links.new(nz.outputs['Fac'], cr.inputs['Value'])
    fac = cr.outputs['Result']
    nt.links.new(_rgbmix(nt, ca, cb, fac), b.inputs['Base Color'])
    mr = nt.nodes.new('ShaderNodeMix'); mr.data_type = 'FLOAT'; nt.links.new(fac, mr.inputs['Factor'])
    nt.links.new(ra, _sock(mr, 'A', 'VALUE')); nt.links.new(rb, _sock(mr, 'B', 'VALUE')); nt.links.new(next(o for o in mr.outputs if o.type == 'VALUE'), b.inputs['Roughness'])
    mv = nt.nodes.new('ShaderNodeMix'); mv.data_type = 'VECTOR'; nt.links.new(fac, mv.inputs['Factor'])
    nt.links.new(na, _sock(mv, 'A', 'VECTOR')); nt.links.new(nb, _sock(mv, 'B', 'VECTOR')); nt.links.new(next(o for o in mv.outputs if o.type == 'VECTOR'), b.inputs['Normal'])
    return m

def rail_mat():
    """rusty bullhead rail with a polished running band on top of the head (z above RAIL_TOP-0.012)."""
    if 'railsteel' in bpy.data.materials: return bpy.data.materials['railsteel']
    rust = pbr('rusty_metal_02', 3.0, tint=(0.55, 0.5, 0.48))
    m = rust.copy(); m.name = 'railsteel'; nt = m.node_tree; b = nt.nodes['Principled BSDF']; out = nt.nodes['Material Output']
    shiny = nt.nodes.new('ShaderNodeBsdfPrincipled'); shiny.inputs['Base Color'].default_value = (0.62, 0.62, 0.64, 1)
    shiny.inputs['Metallic'].default_value = 1.0; shiny.inputs['Roughness'].default_value = 0.22
    geo = nt.nodes.new('ShaderNodeNewGeometry'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(geo.outputs['Position'], sep.inputs[0])
    st = nt.nodes.new('ShaderNodeMath'); st.operation = 'GREATER_THAN'; st.inputs[1].default_value = RAIL_TOP - 0.012
    nt.links.new(sep.outputs['Z'], st.inputs[0])
    mx = nt.nodes.new('ShaderNodeMixShader'); nt.links.new(st.outputs[0], mx.inputs[0]); nt.links.new(b.outputs[0], mx.inputs[1])
    nt.links.new(shiny.outputs[0], mx.inputs[2]); nt.links.new(mx.outputs[0], out.inputs['Surface'])
    return m

# ---------------------------------------------------------------- sky
def sky(hdri='rogland_moonlit_night', strength=0.045, rot=200.0, moon=0.35):
    """HDRI for light only; camera rays see a dark gradient sky with faint stars and moon glow (flat English horizon)."""
    sc = bpy.context.scene; w = bpy.data.worlds.new('w'); sc.world = w; nt = w.node_tree; out = nt.nodes['World Output']
    env = nt.nodes.new('ShaderNodeTexEnvironment'); env.image = bpy.data.images.load(f'{PH}/hdris/{hdri}/{hdri}_2k.exr')
    tc = nt.nodes.new('ShaderNodeTexCoord'); mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value[2] = math.radians(rot)
    nt.links.new(tc.outputs['Generated'], mp.inputs['Vector']); nt.links.new(mp.outputs['Vector'], env.inputs['Vector'])
    bg = nt.nodes['Background']; bg.inputs['Strength'].default_value = strength; nt.links.new(env.outputs['Color'], bg.inputs['Color'])
    # visible sky: gradient by elevation + stars + moon glow
    sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(tc.outputs['Generated'], sep.inputs[0])
    ramp = nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(sep.outputs['Z'], ramp.inputs['Fac'])
    e = ramp.color_ramp.elements; e[0].position = 0.0; e[0].color = (0.030, 0.040, 0.070, 1); e[1].position = 0.35; e[1].color = (0.004, 0.007, 0.018, 1)
    vor = nt.nodes.new('ShaderNodeTexVoronoi'); vor.inputs['Scale'].default_value = 420; nt.links.new(tc.outputs['Generated'], vor.inputs['Vector'])
    st = nt.nodes.new('ShaderNodeMapRange'); st.inputs['From Min'].default_value = 0.035; st.inputs['From Max'].default_value = 0.0
    st.inputs['To Max'].default_value = 0.6; nt.links.new(vor.outputs['Distance'], st.inputs['Value'])
    add = nt.nodes.new('ShaderNodeMath'); add.operation = 'MULTIPLY'; nt.links.new(st.outputs[0], add.inputs[0]); nt.links.new(sep.outputs['Z'], add.inputs[1])
    sky_col = _rgbmix(nt, ramp.outputs['Color'], (0.8, 0.85, 1.0), add.outputs[0], 'ADD')
    vis = nt.nodes.new('ShaderNodeBackground'); vis.inputs['Strength'].default_value = 1.0; nt.links.new(sky_col, vis.inputs['Color'])
    lp = nt.nodes.new('ShaderNodeLightPath'); mx = nt.nodes.new('ShaderNodeMixShader')
    cam_or_tr = nt.nodes.new('ShaderNodeMath'); cam_or_tr.operation = 'MAXIMUM'; cam_or_tr.use_clamp = True
    nt.links.new(lp.outputs['Is Camera Ray'], cam_or_tr.inputs[0]); nt.links.new(lp.outputs['Is Transmission Ray'], cam_or_tr.inputs[1])
    nt.links.new(cam_or_tr.outputs[0], mx.inputs[0]); nt.links.new(bg.outputs[0], mx.inputs[1]); nt.links.new(vis.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs['Surface'])
    if moon:
        l = bpy.data.lights.new('moon', 'SUN'); l.energy = moon; l.color = (0.55, 0.65, 1.0); l.angle = math.radians(1.0)
        o = bpy.data.objects.new('moon', l); sc.collection.objects.link(o); o.rotation_euler = (math.radians(62), 0, math.radians(rot - 25))

# ---------------------------------------------------------------- terrain
def bank_h(x, y=0.0):
    ax = abs(x)
    # v4: the line runs on an EMBANKMENT (narration: 'crouching in the bushes along the embankment'); fields 2.6 m below rail level
    if ax < 5.2: h = 0.0
    elif ax < 12: t = (ax - 5.2) / 6.8; h = -2.6 * (t * t * (3 - 2 * t))
    else: h = -2.6 - 0.01 * (ax - 12)
    return h + (0.25 * noise.noise(Vector((x * 0.05, y * 0.05, 0.3))) if ax > 5.6 else 0.0)

def terrain(y0=-320, y1=320, xmax=90):
    xs = sorted(set([round(-xmax + i * 2.0, 3) for i in range(int(xmax / 2) * 2 + 1) if abs(-xmax + i * 2.0) > 14] +
                    [round(-14 + i * 0.25, 3) for i in range(113)]))
    ys = [y0 + i * (1.0 if abs(y0 + i) < 60 else 1.0) for i in range(int(y1 - y0) + 1)]
    bm = bmesh.new(); grid = []
    for y in ys:
        row = [bm.verts.new((x, y, bank_h(x, y) - (0.02 if abs(x) < 5.2 else 0))) for x in xs]; grid.append(row)
    for j in range(len(ys) - 1):
        for i in range(len(xs) - 1):
            if abs(xs[i]) < 4.2 and abs(xs[i + 1]) < 4.2: continue   # under the ballast
            bm.faces.new((grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i]))
    me = bpy.data.meshes.new('terrain'); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new('terrain', me); bpy.context.scene.collection.objects.link(o); me.materials.append(ground_mat())
    # cess strips: trodden gravel between ballast shoulder and bank toe
    cess = pbr('gravel_floor_02', 0.6, tint=(0.15, 0.145, 0.14))
    for s in (-1, 1):
        W0.extrude_profile('cess%d' % s, [(s * 4.0, 0.0), (s * 5.4, 0.005)] if s > 0 else [(s * 5.4, 0.005), (s * 4.0, 0.0)], y0, y1, cess)
    return o

# ---------------------------------------------------------------- track
RAIL_PROF = [(-0.035, 0.0), (0.035, 0.0), (0.035, 0.022), (0.012, 0.04), (0.010, 0.10), (0.036, 0.114), (0.036, 0.146),
             (-0.036, 0.146), (-0.036, 0.114), (-0.010, 0.10), (-0.012, 0.04), (-0.035, 0.022)]   # BS bullhead-ish, 146 mm

def _closed_extrude(name, prof, x0, z0, y0, y1, material):
    n = len(prof); v = [(x0 + x, y0, z0 + z) for x, z in prof] + [(x0 + x, y1, z0 + z) for x, z in prof]
    f = [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    o = W0.obj_from(name, v, f, material); return o

def _oily(m):
    """darken the ballast in a 1 m strip under each track centre (oil/brake dust), |abs(x)-2| < 0.5"""
    if m.name.endswith('_oily'): return m
    if m.name + '_oily' in bpy.data.materials: return bpy.data.materials[m.name + '_oily']
    m = m.copy(); m.name = m.name + '_oily'; nt = m.node_tree; b = nt.nodes['Principled BSDF']
    lk = b.inputs['Base Color'].links[0]; src = lk.from_socket; nt.links.remove(lk)
    geo = nt.nodes.new('ShaderNodeNewGeometry'); sep = nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(geo.outputs['Position'], sep.inputs[0])
    a1 = nt.nodes.new('ShaderNodeMath'); a1.operation = 'ABSOLUTE'; nt.links.new(sep.outputs['X'], a1.inputs[0])
    a2 = nt.nodes.new('ShaderNodeMath'); a2.operation = 'SUBTRACT'; nt.links.new(a1.outputs[0], a2.inputs[0]); a2.inputs[1].default_value = 2.0
    a3 = nt.nodes.new('ShaderNodeMath'); a3.operation = 'ABSOLUTE'; nt.links.new(a2.outputs[0], a3.inputs[0])
    mr = nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value = 0.25; mr.inputs['From Max'].default_value = 0.6
    mr.inputs['To Min'].default_value = 0.35; mr.inputs['To Max'].default_value = 1.0; nt.links.new(a3.outputs[0], mr.inputs['Value'])
    mul = nt.nodes.new('ShaderNodeVectorMath'); mul.operation = 'SCALE'; nt.links.new(src, mul.inputs[0]); nt.links.new(mr.outputs['Result'], mul.inputs['Scale'])
    nt.links.new(mul.outputs['Vector'], b.inputs['Base Color']); return m

def track(tx, y0=-320, y1=320, spacing=0.72):
    ballast = pbr('rocky_gravel', 0.9, tint=(0.55, 0.56, 0.58), bump=1.2, sat=0.15)
    sleeper = pbr('weathered_planks', 1.2, tint=(0.38, 0.33, 0.3), bump=1.0)
    iron = mat('chairiron', (0.035, 0.03, 0.028), 0.7, bump=0.3, noise_col=0.3, scale=60)
    key = mat('woodkey', (0.07, 0.05, 0.035), 0.85, bump=0.2, scale=50)
    # ballast bed: shoulders + crib level just below sleeper tops, with gentle lumps
    prof = [(tx - 2.6, -0.25), (tx - 2.0, 0.12), (tx - 1.65, 0.27), (tx - 1.35, 0.33), (tx - 0.4, 0.325), (tx + 0.4, 0.325), (tx + 1.35, 0.33), (tx + 1.65, 0.27), (tx + 2.0, 0.12), (tx + 2.6, -0.25)]
    # v4: dense rings along Y so the stone displacement actually shows; shoulder down the embankment top
    ys = [y0 + i * 0.5 for i in range(int((y1 - y0) / 0.5) + 1)]; npf = len(prof)
    verts = [(x, yy, z) for yy in ys for x, z in prof]
    faces = [(j * npf + i, j * npf + i + 1, (j + 1) * npf + i + 1, (j + 1) * npf + i) for j in range(len(ys) - 1) for i in range(npf - 1)]
    bl = W0.obj_from('ballast%g' % tx, verts, faces, _oily(ballast))
    sd = bl.modifiers.new('sub', 'SUBSURF'); sd.subdivision_type = 'SIMPLE'; sd.levels = sd.render_levels = 2
    t = bpy.data.textures.get('ballast_lumps') or bpy.data.textures.new('ballast_lumps', 'VORONOI'); t.noise_scale = 0.05
    d = bl.modifiers.new('d', 'DISPLACE'); d.texture = t; d.strength = 0.045; d.texture_coords = 'GLOBAL'
    n = int((y1 - y0) / spacing)
    sl = box('sleepers%g' % tx, (2.6, 0.25, 0.13), (tx, y0 + 0.5, 0.30), sleeper, bevel=0.01)
    a = sl.modifiers.new('a', 'ARRAY'); a.count = n; a.use_relative_offset = False; a.use_constant_offset = True; a.constant_offset_displace = (0, spacing, 0)
    for s in (-0.7175, 0.7175):
        ch = box('chair%g%g' % (tx, s), (0.34, 0.19, 0.11), (tx + s, y0 + 0.5, 0.365 + 0.055), iron, bevel=0.02)
        a = ch.modifiers.new('a', 'ARRAY'); a.count = n; a.use_relative_offset = False; a.use_constant_offset = True; a.constant_offset_displace = (0, spacing, 0)
        ky = box('key%g%g' % (tx, s), (0.05, 0.17, 0.07), (tx + s + (0.07 if s > 0 else -0.07), y0 + 0.5, 0.365 + 0.13), key, bevel=0.008)
        a = ky.modifiers.new('a', 'ARRAY'); a.count = n; a.use_relative_offset = False; a.use_constant_offset = True; a.constant_offset_displace = (0, spacing, 0)
        _closed_extrude('rail%g%g' % (tx, s), RAIL_PROF, tx + s, RAIL_TOP - 0.146, y0, y1, rail_mat())

# ---------------------------------------------------------------- vegetation (Poly Haven models, instanced)
_lib = {}
def lib(asset, names):
    """append mesh datablocks from a Poly Haven model .blend; returns list of meshes for names (substring match, first hit)."""
    if asset not in _lib:
        f = next(p for p in os.listdir(f'{PH}/models/{asset}') if p.endswith('.blend'))
        with bpy.data.libraries.load(f'{PH}/models/{asset}/{f}') as (src, dst):
            dst.objects = [o for o in src.objects]
        for im in bpy.data.images:
            if im.filepath.startswith('//textures/'):
                im.filepath = f'{PH}/models/{asset}/' + im.filepath[2:]; im.reload()
        _lib[asset] = {o.name: o for o in dst.objects if o and o.type == 'MESH'}
    out = []
    for nm in names:
        o = _lib[asset].get(nm) or next(v for k, v in _lib[asset].items() if nm in k)
        out.append(o.data)
    return out

def place(me, loc, rotz=0.0, s=1.0, name='inst', tilt=0.0):
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    o.location = loc; o.rotation_euler = (tilt, 0, rotz); o.scale = (s, s, s); return o

TREE_SPOTS = []
def sapling_trees(path='/home/user/assets_gen/sapling_trees.blend'):
    if 'sapling' not in _lib:
        with bpy.data.libraries.load(path) as (src, dst): dst.objects = [n for n in src.objects if n.startswith('tree_')]
        _lib['sapling'] = [o.data for o in dst.objects if o]
    return _lib['sapling']
def vegetation(seed=11, yr=(-120, 90), clear=None, dense=1.0):
    """Shrubs on both cutting sides, ferns/grass along the cess edge, trees on top. clear(x,y)->True keeps a spot empty."""
    random.seed(seed); clear = clear or (lambda x, y: False)
    shrubs = lib('shrub_02', ['shrub_02_a_LOD1', 'shrub_02_b_LOD1', 'shrub_02_c_LOD1', 'shrub_02_d_LOD1'])
    ferns = lib('fern_02', ['fern_02_a', 'fern_02_b', 'fern_02_c', 'fern_02_d'])
    grass = lib('grass_medium_02', ['grass_medium_02_a', 'grass_medium_02_b', 'grass_medium_02_c', 'grass_medium_02_d', 'grass_medium_02_e'])
    firs = sapling_trees()   # v4: English field trees generated with Blender's Sapling Tree Gen (gen_trees.py)
    small = lib('tree_small_02', ['tree_small_02_LOD1'])
    y = yr[0]
    while y < yr[1]:
        near = abs(y) < 70
        for side in (-1, 1):
            # shrub band on the bank (thicker near the action)
            for k in range(int((5 if near else 2) * dense)):
                x = side * random.uniform(5.8, 12.5); yy = y + random.uniform(-1.2, 1.2)
                if clear(x, yy): continue
                place(random.choice(shrubs), (x, yy, bank_h(x, yy) - 0.1), random.uniform(0, 6.28), random.uniform(1.1, 2.0), 'shrub')
            if near:
                for k in range(int(6 * dense)):
                    x = side * random.uniform(5.0, 7.5); yy = y + random.uniform(-1.2, 1.2)
                    if clear(x, yy): continue
                    if random.random() < 0.45: place(random.choice(ferns), (x, yy, bank_h(x, yy)), random.uniform(0, 6.28), random.uniform(0.9, 1.5), 'fern')
                    else: place(random.choice(grass), (x, yy, bank_h(x, yy)), random.uniform(0, 6.28), random.uniform(1.4, 2.4), 'grass')
            # trees above the cutting
            if random.random() < (0.55 if near else 0.35):
                x = side * random.uniform(13.5, 30); yy = y + random.uniform(-1, 1)
                if not clear(x, yy):
                    if random.random() < 0.3: place(random.choice(firs), (x, yy, bank_h(x, yy) - 0.2), random.uniform(0, 6.28), random.uniform(0.8, 1.15), 'fir')
                    else: TREE_SPOTS.append((x, yy, random.uniform(1.8, 3.0)))
        y += 2.5
    # far woods so the horizon is always the same treeline
    for k in range(170):
        x = random.choice((-1, 1)) * random.uniform(30, 90); yy = random.uniform(-320, 320)
        place(random.choice(firs), (x, yy, bank_h(x, yy) - 0.2), random.uniform(0, 6.28), random.uniform(0.85, 1.2), 'farfir')

def _coll(name, meshes):
    c = bpy.data.collections.get(name)
    if c: return c
    c = bpy.data.collections.new(name)
    for i, me in enumerate(meshes):
        o = bpy.data.objects.new(f'{name}_{i}', me); c.objects.link(o)
    return c

def _scatter(obj, coll, count, size, size_rand, seed=1, vgroup=None, align_up=True, name='ps'):
    ps = obj.modifiers.new(name, 'PARTICLE_SYSTEM').particle_system; st = ps.settings
    st.type = 'HAIR'; st.use_advanced_hair = True; st.count = count; st.hair_length = 1.0
    st.render_type = 'COLLECTION'; st.instance_collection = coll; st.use_collection_pick_random = True
    st.particle_size = size; st.size_random = size_rand; st.use_rotations = True
    st.rotation_mode = 'GLOB_Z' if align_up else 'NOR'; st.phase_factor_random = 2.0; st.rotation_factor_random = (0.08 if align_up else 1.0)
    st.emit_from = 'FACE'; st.use_emit_random = True; st.distribution = 'RAND'; ps.seed = seed
    if vgroup: ps.vertex_group_density = vgroup
    return ps

def bush_masses(spots, seed=5, leaves_per_m2=900, name='bushmass'):
    """dense hawthorn/bramble-like bush masses: lumpy blobs (dark core) covered in real leaf instances (Poly Haven tree_small_02 leaves).
    spots: list of (x, y, radius)."""
    random.seed(seed); bm = bmesh.new(); area = 0.0
    for x, y, r in spots:
        z = bank_h(x, y)
        m = bmesh.ops.create_icosphere(bm, subdivisions=3, radius=r)
        sx, sy, sz = random.uniform(0.9, 1.3), random.uniform(1.0, 1.8), random.uniform(0.55, 0.8)
        for v in m['verts']:
            v.co.x *= sx; v.co.y *= sy; v.co.z *= sz
            v.co += v.co.normalized() * 0.25 * r * noise.noise(Vector((v.co.x + x, v.co.y + y, v.co.z)) * 1.2)
            v.co += Vector((x, y, z + r * sz * 0.35))
        area += 4 * math.pi * r * r * (sx * sy + sy * sz + sx * sz) / 3
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth = True
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    me.materials.append(mat('bushcore', (0.006, 0.012, 0.005), 0.9))
    leaves = lib('tree_small_02', ['tree_small_02_leaves_a_LOD0', 'tree_small_02_leaves_b_LOD0', 'tree_small_02_leaves_c_LOD0', 'tree_small_02_leaves_d_LOD0'])
    k = float(os.environ.get('LEAF', '0.5'))   # memory guard: leaf instances dominate RAM; fewer but larger leaves keep the mass
    _scatter(o, _coll('leafset', leaves), int(area * leaves_per_m2 * k / 3), 1.6 / math.sqrt(max(k, 0.25)) ** 0.5, 0.5, seed, align_up=False, name='leaves')
    return o

def long_grass(yr=(-90, 70), per_m2=22.0, xr=(4.9, 17.0), seed=3):
    """summer long grass on the banks and cess edge (Poly Haven grass clumps) scattered over a carrier strip that follows the terrain."""
    bm = bmesh.new(); area = 0.0
    for side in (-1, 1):
        xs = [xr[0] + i * 0.5 for i in range(int((xr[1] - xr[0]) / 0.5) + 1)]; ys = [yr[0] + j * 1.0 for j in range(int(yr[1] - yr[0]) + 1)]
        g = [[bm.verts.new((side * x, y, bank_h(side * x, y) - 0.03)) for x in xs] for y in ys]
        for j in range(len(ys) - 1):
            for i in range(len(xs) - 1): bm.faces.new((g[j][i], g[j][i + 1], g[j + 1][i + 1], g[j + 1][i]) if side > 0 else (g[j][i], g[j + 1][i], g[j + 1][i + 1], g[j][i + 1]))
        area += (xr[1] - xr[0]) * (yr[1] - yr[0])
    me = bpy.data.meshes.new('grasscarrier'); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new('grasscarrier', me); bpy.context.scene.collection.objects.link(o); o.show_instancer_for_render = False
    gr = lib('grass_medium_02', ['grass_medium_02_a', 'grass_medium_02_b', 'grass_medium_02_c', 'grass_medium_02_d', 'grass_medium_02_e'])
    gr += lib('grass_medium_01', ['grass_medium_01_large_a_LOD1'])
    _scatter(o, _coll('grassset', gr), int(area * per_m2), 2.6, 0.5, seed, name='grass')
    return o

def mist(density=0.004):
    return W0.mist(density, size=(200, 640, 30), loc=(0, 0, 8), col=(0.42, 0.5, 0.7))

def world(clear=None, dense=1.0, mist_d=0.0028, signal_kw=None, vegetation_on=True, yr=(-120, 90), extra_bushes=()):
    """Build the full exterior. Every exterior shot calls this with the same arguments -> same world."""
    sky(); t = terrain(); track(-2.0); track(2.0)
    if vegetation_on:
        vegetation(clear=clear, dense=dense, yr=yr)
        random.seed(21); spots = []
        for side in (-1, 1):
            y = yr[0]
            while y < yr[1]:
                x = side * random.uniform(6.6, 11.5)
                if not (clear and clear(x, y)): spots.append((x, y, random.uniform(0.9, 1.7)))
                y += random.uniform(1.4, 3.2)
        bush_masses(spots + list(extra_bushes))
        long_grass(yr=(max(yr[0], -90), min(yr[1], 70)))
        bush_masses(TREE_SPOTS, seed=7, leaves_per_m2=500, name='treecrowns')
        hedges = []
        for hx in (-42, 44, -80, 78):
            for k in range(0, 640, 3): hedges.append((hx + random.uniform(-0.6, 0.6), -320 + k, random.uniform(1.0, 1.6)))
        for hy in (-150, -60, 40, 130):
            for k in range(-90, 90, 3):
                if abs(k) > 14: hedges.append((k, hy + random.uniform(-0.6, 0.6), random.uniform(1.0, 1.5)))
        bush_masses(hedges, seed=8, leaves_per_m2=70, name='hedgerows')
    if mist_d: mist(mist_d)
    return signal(x=SIGX, y=0.0, **(signal_kw or {}))
