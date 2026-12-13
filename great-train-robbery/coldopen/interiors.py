"""v3 interiors: the Travelling Post Office sorting carriage, the HVP (high-value packages) coach, the cab, and Leatherslade Farm.
Poly Haven CC0 textures/models (via world3.pbr / prop)."""
import bpy, os, bmesh, math, random, os
from mathutils import Vector, Matrix
import world as W0
import world3 as W
import rolling as R

def prop(asset, loc, rotz=0.0, s=1.0, only=None, skip=()):
    """append a Poly Haven model's objects (keeping their own transforms) under an empty placed at loc/rotz"""
    d = f'{W.PH}/models/{asset}'; f = next(x for x in os.listdir(d) if x.endswith('.blend'))
    with bpy.data.libraries.load(f'{d}/{f}') as (src, dst): dst.objects = list(src.objects)
    for im in bpy.data.images:
        if im.filepath.startswith('//textures/'): im.filepath = f'{d}/' + im.filepath[2:]; im.reload()
    e = bpy.data.objects.new(asset, None); bpy.context.scene.collection.objects.link(e)
    for o in dst.objects:
        if o is None or o.type != 'MESH': continue
        if only and not any(k in o.name for k in only): continue
        if any(k in o.name for k in skip) or 'LOD1' in o.name or 'LOD2' in o.name or 'LOD3' in o.name: continue
        bpy.context.scene.collection.objects.link(o)
        if o.parent is None: o.parent = e
    e.location = loc; e.rotation_euler = (0, 0, rotz); e.scale = (s, s, s)
    return e

def plain_world(col=(0.0, 0.0, 0.0), strength=1.0):
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; bg = w.node_tree.nodes['Background']
    bg.inputs[0].default_value = (*col, 1); bg.inputs[1].default_value = strength

def bulb(loc, energy=25, col=(1.0, 0.72, 0.42), r=0.05, shade=True):
    """practical lamp: glowing bulb + point light (+ a small enamel shade)"""
    em = W0.mat('bulb', (0.9, 0.8, 0.6), 0.3, emit=col, estr=40)
    W0.cyl('bulbglass', r, r * 1.6, loc, em, verts=16)
    if shade:
        sm = W0.mat('shade', (0.55, 0.53, 0.48), 0.35)
        c = W0.cyl('shade', r * 3.2, 0.09, (loc[0], loc[1], loc[2] + 0.07), sm, caps=False, verts=24)
        c.modifiers.new('s', 'SOLIDIFY').thickness = 0.004
    L = bpy.data.lights.new('bulb', 'POINT'); L.energy = energy; L.color = col; L.shadow_soft_size = r
    o = bpy.data.objects.new('bulb', L); bpy.context.scene.collection.objects.link(o); o.location = loc
    return o

# ---------------------------------------------------------------- TPO sorting carriage
def hang_sack(top, cloth, iron, fill=0.3, depth=1.05):
    """an open GPO mailbag hung by its mouth: rectangular mouth held open on two hooks, body sagging, bottom rounded"""
    rings, seg = 14, 20; verts, faces = [], []
    w0, d0 = 0.17, 0.12
    for i in range(rings + 1):
        t = i / rings; z = -t * depth
        bulge = 1.0 + fill * 0.6 * math.sin(math.pi * min(1, t * 1.25)) ** 1.5
        r_end = 1.0 if t < 0.85 else max(0.05, 1 - (t - 0.85) / 0.15)
        for j in range(seg):
            a = 2 * math.pi * j / seg
            if t < 0.06:   # mouth: squarish
                cx = max(-1, min(1, 1.4 * math.cos(a))); cy = max(-1, min(1, 1.4 * math.sin(a)))
            else: cx, cy = math.cos(a), math.sin(a)
            wob = 1 + 0.06 * math.sin(5 * a + 3 * t + top[1] * 7) + 0.09 * abs(math.sin(7 * a + top[1] * 3)) * min(1, t * 3)   # v4b: vertical creases
            verts.append((top[0] + cx * d0 * bulge * r_end * wob, top[1] + cy * w0 * bulge * r_end * wob, top[2] + z))
    for i in range(rings):
        for j in range(seg):
            a, b = i * seg + j, i * seg + (j + 1) % seg
            faces.append((a, b, b + seg, a + seg))
    o = W0.obj_from('mailbag', verts, faces, cloth)
    sd = o.modifiers.new('s', 'SUBSURF'); sd.levels = sd.render_levels = 1
    so = o.modifiers.new('t', 'SOLIDIFY'); so.thickness = 0.004
    tx = bpy.data.textures.get('sackcrumple') or bpy.data.textures.new('sackcrumple', 'CLOUDS')
    tx.noise_scale = 0.06; dp = o.modifiers.new('d', 'DISPLACE'); dp.texture = tx; dp.strength = 0.03; dp.mid_level = 0.5   # crumpled cloth
    for p in o.data.polygons: p.use_smooth = True
    for dy in (-w0 * 0.8, w0 * 0.8): W0.box('hook', (0.02, 0.01, 0.06), (top[0], top[1] + dy, top[2] + 0.02), iron)
    return o

def tpo_interior(length=14.0, letters=True, seed=4):
    """inside a TPO sorting van, aisle along Y: pigeonhole frames on the -X wall, mailbag racks with hung sacks on the +X wall.
    floor z=0, inner width 2.6, curved roof up to 2.45. Returns dict of useful points."""
    random.seed(seed)
    floor = W.pbr('old_wooden_floor_02', 0.8, tint=(0.55, 0.45, 0.35))
    wall = W.pbr('painted_plaster_wall', 0.7, tint=(0.95, 0.88, 0.7))
    wood = W.pbr('kitchen_wood', 1.6, tint=(0.6, 0.42, 0.25))
    hess = W.pbr('hessian_230', 2.5, tint=(0.75, 0.62, 0.42))
    paper = W0.mat('letter', (0.72, 0.7, 0.62), 0.6, bump=0.05, noise_col=0.15, scale=8)
    label = W0.mat('label', (0.6, 0.55, 0.42), 0.6)
    iron = W0.mat('rackiron', (0.03, 0.03, 0.03), 0.5)
    # shell: inner Mk1 profile, flipped normals by building as a section and using backface-safe materials
    prof = R.mk1_profile(2.6, 2.15, 0.0, roof=0.12, n=14)   # v4: flatter ceiling, less tunnel
    shell = R.section('tpo_shell', prof, -1.0, length + 1.0, wall)
    W0.box('tpo_floor', (2.58, length + 2, 0.04), (0, length / 2, 0.0), floor)
    for yy in (-1.0, length + 1.0): W0.box('endwall', (2.7, 0.06, 2.8), (0, yy, 1.4), wall)
    # varnished dado on both walls
    for s in (-1.27, 1.27): W0.box('dado', (0.03, length + 2, 0.9), (s, length / 2, 0.45), wood)
    # pigeonhole frames on the -X wall: 4 bays of 6 x 8 compartments, sloping table in front
    cw, ch, depth = 0.16, 0.13, 0.32
    for b in range(4):
        y0 = 0.8 + b * 3.1; x0 = -1.27 + depth / 2
        cols, rows = 15, 7; z0 = 1.05
        W0.box('ph_back', (0.02, cols * cw + 0.04, rows * ch + 0.04), (-1.27 + 0.01, y0 + cols * cw / 2, z0 + rows * ch / 2), wood)
        for r in range(rows + 1):
            W0.box('ph_shelf', (depth, cols * cw + 0.02, 0.012), (x0, y0 + cols * cw / 2, z0 + r * ch), wood)
            if r < rows:
                for c in range(cols):
                    if random.random() < 0.45:   # brass-edged label strip
                        W0.box('ph_label', (0.004, cw * 0.7, 0.02), (x0 + depth / 2 + 0.002, y0 + c * cw + cw / 2, z0 + r * ch + 0.02), label)
                    if letters and random.random() < 0.55:   # letters standing in the hole
                        nlet = random.randint(1, 6)
                        for k in range(nlet):
                            W0.box('let', (0.2, 0.004, 0.09 + random.uniform(-0.01, 0.02)),
                                   (x0 + 0.02, y0 + c * cw + 0.03 + k * 0.012, z0 + r * ch + 0.06), paper,
                                   rot=(0, 0, math.radians(90 + random.uniform(-6, 6))))
        for c in range(cols + 1):
            W0.box('ph_div', (depth, 0.01, rows * ch), (x0, y0 + c * cw, z0 + rows * ch / 2), wood)
        W0.box('ph_table', (0.5, cols * cw, 0.04), (-1.27 + 0.26, y0 + cols * cw / 2, 0.98), wood, rot=(0, math.radians(-8), 0))
        # loose letters on the table
        if letters:
            for k in range(14):
                W0.box('tlet', (0.11, 0.16, 0.003), (-1.27 + random.uniform(0.12, 0.42), y0 + random.uniform(0.1, cols * cw - 0.1), 1.0 + 0.003 * k),
                       paper, rot=(0, math.radians(-8), random.uniform(-0.5, 0.5)))
    canvas = W.pbr('hessian_230', 4.0, tint=(0.4, 0.38, 0.33), sat=0.3)   # GPO bags: grey canvas (v4b darker so they don't read as pale bodies)
    # v4 mailbag racks on the +X wall: iron frame, sacks hung OPEN by the mouth from hooks (letters are dropped in)
    for b in range(5):
        yb = 0.6 + b * 2.7
        for zz in (1.62, 0.25):
            W0.box('rack_rail', (0.03, 2.3, 0.03), (0.78, yb + 1.1, zz), iron); W0.box('rack_back', (0.03, 2.3, 0.03), (1.22, yb + 1.1, zz), iron)
        for yy in (yb - 0.05, yb + 2.25): W0.box('rack_post', (0.03, 0.03, 1.62), (0.78, yy, 0.81), iron)
        for k in range(4):
            yy = yb + 0.25 + k * 0.55
            hang_sack((1.0, yy, 1.6), canvas, iron, fill=random.uniform(0.15, 0.45), depth=random.uniform(0.42, 0.58))
    # v4 practicals: one shaded lamp over each sorting frame (the key), dim roof lamps between
    lights = [bulb((-0.75, info_y + 1.2, 2.12), energy=38) for info_y in (0.8 + b * 3.1 for b in range(4))]
    lights += [bulb((0.35, 1.8 + k * 3.1, 2.2), energy=12) for k in range(4)]
    # windows (dark night outside) high on the +X side
    glass = W0.mat('nightglass', (0.004, 0.006, 0.01), 0.05)
    for k in range(5): W0.box('twin', (0.02, 0.6, 0.4), (1.29, 1.6 + k * 2.7, 1.95), glass)
    return {'ph_face_x': -1.27 + 0.32, 'bays_y': [0.8 + b * 3.1 for b in range(4)]}

# ---------------------------------------------------------------- HVP coach: sacks stacked to the roof
def sack(name, L, R0, cloth, tie, seal=None, seed=None):
    """a filled GPO mailbag lying on its side: body along local +Y, flat-ish underside at z=0, neck gathered and tied at +Y end."""
    rings, seg = 18, 20; verts, faces = [], []
    ph = random.uniform(0, 10)
    for i in range(rings + 1):
        t = i / rings; y = t * L
        r = R0 * (math.sin(math.pi * min(t / 0.12, 1) / 2) ** 0.6)            # rounded closed bottom
        if t > 0.7: r *= 1 - 0.78 * ((t - 0.7) / 0.3) ** 1.3                     # gathered towards the neck
        for j in range(seg):
            a = 2 * math.pi * j / seg; cx, cz = math.cos(a), math.sin(a)
            w = 1.0 + 0.12 * math.sin(3 * a + ph + 4 * t) + 0.06 * math.sin(7 * a + 2 * ph) - 0.07 * abs(math.sin(5 * a + ph + 9 * t))   # v4b: folds
            px, pz = r * cx * 1.18 * w, r * cz * 0.8 * w
            pz = max(pz, -r * 0.55)                                               # slumps flat on the floor / sack below
            verts.append((px, y, pz + r * 0.55))
    for i in range(rings):
        for j in range(seg):
            a, b = i * seg + j, i * seg + (j + 1) % seg
            faces.append((a, b, b + seg, a + seg))
    o = W0.obj_from(name, verts, faces, cloth)
    sd = o.modifiers.new('s', 'SUBSURF'); sd.levels = sd.render_levels = 1
    tx = bpy.data.textures.get('sackcrumple') or bpy.data.textures.new('sackcrumple', 'CLOUDS'); tx.noise_scale = 0.06
    dp = o.modifiers.new('d', 'DISPLACE'); dp.texture = tx; dp.strength = 0.025; dp.mid_level = 0.5   # crumpled canvas, not a pillow
    for p in o.data.polygons: p.use_smooth = True
    neck = W0.cyl('neck', R0 * 0.2, 0.12, (0, L + 0.04, R0 * 0.55), cloth, rot=(math.radians(90), 0, 0), verts=12); neck.parent = o
    cord = W0.cyl('cord', R0 * 0.24, 0.025, (0, L - 0.01, R0 * 0.55), tie, rot=(math.radians(90), 0, 0), verts=12); cord.parent = o
    if seal is not None:
        sl = W0.cyl('seal', 0.022, 0.012, (0, L + 0.1, R0 * 0.55), seal, rot=(math.radians(90), 0, 0), verts=12); sl.parent = o
    return o

def hvp_interior(seed=7):
    random.seed(seed)
    wall = W.pbr('worn_planks', 1.0, tint=(0.55, 0.42, 0.3))
    floor = W.pbr('old_wooden_floor_02', 0.8, tint=(0.45, 0.38, 0.3))
    hess = W.pbr('hessian_230', 2.5, tint=(0.55, 0.5, 0.42), sat=0.6)
    R.section('hvp_shell', R.mk1_profile(2.6, 2.1, 0.0, roof=0.32, n=14), -1.0, 9.0, wall)
    W0.box('hvp_floor', (2.58, 10, 0.04), (0, 4, 0.0), floor)
    W0.box('hvp_end', (2.7, 0.06, 2.8), (0, 9.0, 1.4), wall)
    tie = W0.mat('tie', (0.12, 0.1, 0.07), 0.8)
    seal = W0.mat('seal', (0.35, 0.03, 0.02), 0.4)
    # mailbags lying in rows, three/four deep, necks outward: lofted sack meshes (gathered tied neck, slumped flat underside)
    slots = []
    for side in (-1, 1):
        for row in range(11):
            for layer in range(4 if row % 3 else 3):
                slots.append((side * random.uniform(1.08, 1.2), 1.6 + row * 0.58 + random.uniform(-0.1, 0.1), layer, side))
    for k in range(10):
        for layer in range(4): slots.append((-0.9 + k * 0.2 + random.uniform(-0.05, 0.05), 8.9 + random.uniform(-0.2, 0.2), layer, 0))
    for x, y, layer, side in slots:
        L = random.uniform(0.75, 0.95); R0 = random.uniform(0.2, 0.25)
        rz = (side * math.pi / 2 if side else math.pi + random.uniform(-0.4, 0.4)) + random.uniform(-0.3, 0.3)
        o = sack(f'hvpsack', L, R0, hess, tie, seal if random.random() < 0.6 else None)
        o.location = (x, y, 0.02 + layer * R0 * 1.25); o.rotation_euler = (random.uniform(-0.12, 0.12), random.uniform(-0.15, 0.15), rz)
    bulb((0.0, 2.5, 2.25), energy=70); return bulb((0.0, 6.0, 2.25), energy=60)

# ---------------------------------------------------------------- Leatherslade Farm
def farmhouse(x=0.0, y=0.0, lit_window=True, z0=0.0):
    """two-storey rendered farmhouse with slate roof, chimneys, sash windows, a lean-to; front faces -Y."""
    render = W.pbr('white_plaster_rough_01', 0.5, tint=(0.62, 0.6, 0.55))
    slate = W.pbr('roof_slates_02', 0.6, tint=(0.4, 0.42, 0.45))
    brick = W.pbr('red_brick_03', 0.8, tint=(0.6, 0.45, 0.4))
    wood = W0.mat('sash', (0.55, 0.53, 0.48), 0.5)
    glass = W0.mat('farmglass', (0.01, 0.012, 0.016), 0.05)
    warm = W0.mat('farmwarm', (0.05, 0.04, 0.03), 0.3, emit=(1.0, 0.72, 0.4), estr=5.0)
    w, d, h = 10.0, 6.0, 5.6
    e = bpy.data.objects.new('farm_root', None); bpy.context.scene.collection.objects.link(e)
    before = set(bpy.data.objects)
    W0.box('fh_walls', (w, d, h + 0.6), (x, y, h / 2 - 0.3), render)
    # pitched roof (ridge along X)
    me = bpy.data.meshes.new('roof'); ov = 0.35; rh = 2.6
    v = [(-w / 2 - ov, -d / 2 - ov, h), (w / 2 + ov, -d / 2 - ov, h), (w / 2 + ov, 0, h + rh), (-w / 2 - ov, 0, h + rh),
         (-w / 2 - ov, d / 2 + ov, h), (w / 2 + ov, d / 2 + ov, h)]
    me.from_pydata([(a + x, b + y, c) for a, b, c in v], [], [(0, 1, 2, 3), (3, 2, 5, 4)])
    ro = bpy.data.objects.new('roof', me); bpy.context.scene.collection.objects.link(ro); me.materials.append(slate)
    ro.modifiers.new('s', 'SOLIDIFY').thickness = 0.12
    W0.extrude_profile('gable', [(-d / 2, h), (0, h + rh), (d / 2, h)], 0, 0, render)
    for gx in (-w / 2, w / 2):   # gable triangles
        gm = bpy.data.meshes.new('g'); gm.from_pydata([(x + gx, y - d / 2, h), (x + gx, y + d / 2, h), (x + gx, y, h + rh)], [], [(0, 1, 2)])
        go = bpy.data.objects.new('gable', gm); bpy.context.scene.collection.objects.link(go); gm.materials.append(render)
        W0.box('chimney', (0.7, 0.9, 2.0), (x + gx * 0.92, y, h + rh + 0.2), brick)
    # sash windows: 3 up, 2 down + door
    def window(wx, wz, lit=False):
        W0.box('wframe', (0.95, 0.12, 1.25), (x + wx, y - d / 2 - 0.03, wz), wood)
        W0.box('wglass', (0.8, 0.13, 1.1), (x + wx, y - d / 2 - 0.035, wz), warm if lit else glass)
        W0.box('wbar', (0.8, 0.14, 0.04), (x + wx, y - d / 2 - 0.04, wz), wood)
        W0.box('sill', (1.05, 0.2, 0.06), (x + wx, y - d / 2 - 0.1, wz - 0.65), render)
        if lit:
            L = bpy.data.lights.new('winlight', 'AREA'); L.energy = 60; L.size = 0.8; L.color = (1.0, 0.7, 0.4)
            o = bpy.data.objects.new('winlight', L); bpy.context.scene.collection.objects.link(o)
            o.location = (x + wx, y - d / 2 - 0.2, wz); o.rotation_euler = (math.radians(90), 0, 0)
    for wx in (-3.2, 0.0, 3.2): window(wx, 4.2, lit=(lit_window and wx == 3.2))   # v4: an upstairs room lit too
    window(-3.2, 1.5, lit=lit_window); window(3.2, 1.5)
    W0.box('door', (1.0, 0.12, 2.1), (x, y - d / 2 - 0.03, 1.05), W0.mat('farmdoor', (0.12, 0.08, 0.05), 0.6, bump=0.2))
    # lean-to outbuilding
    W0.box('leanto', (4.0, 4.0, 2.8), (x + w / 2 + 2.0, y + 0.5, 1.4), brick)
    lt = W0.box('leanto_roof', (4.4, 4.6, 0.08), (x + w / 2 + 2.0, y + 0.5, 2.95), W.pbr('rusty_metal_02', 1.0, tint=(0.5, 0.45, 0.4)), rot=(math.radians(-8), 0, 0))
    for o in set(bpy.data.objects) - before:
        if o.parent is None and o is not e: o.location.z += z0

# ---------------------------------------------------------------- v4: Leatherslade's yard (the lane, the gate, the barn, the vehicles painted army green)
def _wheel(name, loc, r, w, rubber, hub):
    W0.cyl(name, r, w, loc, rubber, rot=(0, math.radians(90), 0), verts=24)
    W0.cyl(name + 'hub', r * 0.55, w + 0.01, loc, hub, rot=(0, math.radians(90), 0), verts=16)

def landrover(x, y, z, rz=0.0, tilt=True):
    """Series-II-style 88in Land Rover, army green: flat panels, bonnet spare wheel, canvas tilt over the back. Faces -Y at rz=0."""
    g = W0.mat('armygreen', (0.05, 0.065, 0.035), 0.55, bump=0.1, noise_col=0.08); canvas = W0.mat('tilt', (0.09, 0.1, 0.07), 0.9, bump=0.2)
    rub = W0.mat('tyre', (0.012, 0.012, 0.012), 0.85); glass = W0.mat('rglass', (0.01, 0.012, 0.015), 0.05)
    e = bpy.data.objects.new('landrover', None); bpy.context.scene.collection.objects.link(e); before = set(bpy.data.objects)
    W0.box('lr_body', (1.6, 3.6, 0.75), (0, 0.15, 0.95), g, bevel=0.03)
    W0.box('lr_bonnet', (1.35, 1.2, 0.25), (0, -1.05, 1.42), g, bevel=0.03)
    W0.box('lr_grille', (1.0, 0.05, 0.45), (0, -1.66, 1.1), W0.mat('grille', (0.02, 0.02, 0.02), 0.6))
    W0.box('lr_screen', (1.5, 0.06, 0.5), (0, -0.4, 1.78), glass, rot=(math.radians(-8), 0, 0))
    W0.box('lr_screenframe', (1.56, 0.08, 0.06), (0, -0.4, 2.04), g)
    if tilt: W0.box('lr_tilt', (1.58, 2.6, 0.95), (0, 0.65, 1.8), canvas, bevel=0.08)
    _wheel('lr_spare', (0, -1.05, 1.62), 0.36, 0.2, rub, g); bpy.data.objects['lr_spare'].rotation_euler = (0, 0, 0)
    for wx in (-0.68, 0.68):
        for wy in (-1.1, 1.15): _wheel('lr_wheel', (wx, wy, 0.37), 0.37, 0.2, rub, g)
    for o in set(bpy.data.objects) - before:
        if o.parent is None: o.parent = e
    e.location = (x, y, z); e.rotation_euler = (0, 0, rz); return e

def lorry(x, y, z, rz=0.0):
    """ex-army 3-ton lorry, painted green: bonnetted cab, canvas tilt over the body. Faces -Y."""
    g = W0.mat('armygreen', (0.05, 0.065, 0.035), 0.55, bump=0.1, noise_col=0.08); canvas = W0.mat('tilt', (0.09, 0.1, 0.07), 0.9, bump=0.2)
    rub = W0.mat('tyre', (0.012, 0.012, 0.012), 0.85); glass = W0.mat('rglass', (0.01, 0.012, 0.015), 0.05)
    e = bpy.data.objects.new('lorry', None); bpy.context.scene.collection.objects.link(e); before = set(bpy.data.objects)
    W0.box('lo_chassis', (1.9, 6.6, 0.35), (0, 0.2, 0.85), W0.mat('under', (0.01, 0.01, 0.01), 0.8))
    W0.box('lo_bonnet', (1.2, 1.4, 0.8), (0, -2.55, 1.45), g, bevel=0.06)
    W0.box('lo_wings', (2.2, 1.3, 0.25), (0, -2.55, 1.15), g, bevel=0.08)
    W0.box('lo_cab', (2.2, 1.5, 1.4), (0, -1.15, 1.85), g, bevel=0.06)
    W0.box('lo_screen', (1.9, 0.05, 0.55), (0, -1.91, 2.2), glass)
    W0.box('lo_body', (2.3, 4.0, 0.6), (0, 1.8, 1.35), g, bevel=0.02)
    W0.box('lo_tilt', (2.3, 4.0, 1.5), (0, 1.8, 2.4), canvas, bevel=0.12)
    for wy in (-2.5, 1.2, 2.6):
        for wx in (-0.95, 0.95): _wheel('lo_wheel', (wx, wy, 0.48), 0.48, 0.3, rub, g)
    for o in set(bpy.data.objects) - before:
        if o.parent is None: o.parent = e
    e.location = (x, y, z); e.rotation_euler = (0, 0, rz); return e

def field_gate(x, y, z, open_deg=70.0, width=3.6):
    """five-bar timber field gate between two posts; hinged on the left (-X) post, swung inward (+Y)"""
    wood = W.pbr('worn_planks', 1.5, tint=(0.42, 0.4, 0.36))
    for px in (x - width / 2 - 0.1, x + width / 2 + 0.1): W0.box('gatepost', (0.2, 0.2, 1.6), (px, y, z + 0.6), wood)
    e = bpy.data.objects.new('gate', None); bpy.context.scene.collection.objects.link(e); parts = []
    for k in range(5): parts.append(W0.box('gbar', (width, 0.05, 0.1), (width / 2, 0, 0.25 + k * 0.22), wood))
    for gx in (0.05, width - 0.05, width / 2): parts.append(W0.box('gstile', (0.1, 0.06, 1.15), (gx, 0, 0.7), wood))
    import math as _m; L = _m.hypot(width, 0.9)
    parts.append(W0.box('gbrace', (L, 0.05, 0.1), (width / 2, 0, 0.7), wood, rot=(0, -_m.atan2(0.9, width), 0)))
    for p_ in parts: p_.parent = e
    e.location = (x - width / 2, y, z); e.rotation_euler = (0, 0, math.radians(open_deg)); return e

def barn(x, y, z, rz=0.0):
    """corrugated-iron Dutch barn / shed, open front, rusted"""
    iron = W.pbr('rusty_metal_02', 1.2, tint=(0.45, 0.4, 0.36)); post = W0.mat('barnpost', (0.08, 0.07, 0.06), 0.7)
    e = bpy.data.objects.new('barn', None); bpy.context.scene.collection.objects.link(e); before = set(bpy.data.objects)
    W0.box('barn_back', (12, 0.1, 5.0), (0, 3.5, 2.5), iron); W0.box('barn_side', (0.1, 7, 5.0), (-6, 0, 2.5), iron); W0.box('barn_side', (0.1, 7, 5.0), (6, 0, 2.5), iron)
    W0.box('barn_roof', (12.6, 7.6, 0.08), (0, 0, 5.4), iron, rot=(math.radians(6), 0, 0))
    for px in (-6, -2, 2, 6): W0.box('barn_post', (0.25, 0.25, 5.2), (px, -3.5, 2.6), post)
    for k in range(10): W0.box('bale', (1.0, 0.5, 0.45), (-4.5 + (k % 5) * 1.05, 2.6, 0.23 + (k // 5) * 0.46), W0.mat('straw', (0.4, 0.33, 0.16), 0.9, bump=0.4))
    for o in set(bpy.data.objects) - before:
        if o.parent is None: o.parent = e
    e.location = (x, y, z); e.rotation_euler = (0, 0, rz); return e

def farm_yard(fx, fy, z0):
    """the yard in front of the farmhouse at (fx, fy): gravel lane up from the gate, barn, lorry and two Land Rovers"""
    grav = W.pbr('gravel_floor_02', 1.2, tint=(0.07, 0.066, 0.06), sat=0.5)
    W0.box('lane', (3.4, 19.2, 0.04), (fx, fy - 21.5, z0 + 0.018), grav)   # v4b: ends where the yard starts (overlapping coplanar boxes rendered black)
    W0.box('yard', (18, 9, 0.04), (fx, fy - 7.5, z0 + 0.02), grav)
    field_gate(fx, fy - 20, z0)
    barn(fx - 13, fy - 1, z0, rz=math.radians(90))
    lorry(fx + 6.5, fy - 7.5, z0, rz=math.radians(-75))
    landrover(fx - 4.5, fy - 8.5, z0, rz=math.radians(70)); landrover(fx - 6.0, fy - 5.6, z0, rz=math.radians(80))   # parked side-on: the profile reads
    # curtains half-drawn in the lit window (dark heavy cloth either side of the glow)
    cur = W0.mat('curtain', (0.09, 0.03, 0.02), 0.9, bump=0.3)
    for wx_, wz_ in ((-3.2, 1.5), (3.2, 4.2)):
        for cx in (-0.33, 0.33): W0.box('curtain', (0.22, 0.03, 1.1), (fx + wx_ + cx, fy - 3.11, z0 + wz_), cur)

# ---------------------------------------------------------------- the farmhouse kitchen
def chair(xy, rz):
    """plain farmhouse kitchen chair: seat 0.45 m, four legs, two back posts, three slats"""
    wood = W.pbr('kitchen_wood', 2.0, tint=(0.5, 0.36, 0.22))
    e = bpy.data.objects.new('chair', None); bpy.context.scene.collection.objects.link(e)
    parts = [W0.box('seat', (0.42, 0.4, 0.035), (0, 0, 0.45), wood, bevel=0.008)]
    for lx, ly in ((-0.18, -0.17), (0.18, -0.17), (-0.18, 0.17), (0.18, 0.17)):
        parts.append(W0.cyl('leg', 0.018, 0.45, (lx, ly, 0.225), wood, verts=10))
    for lx in (-0.18, 0.18): parts.append(W0.cyl('post', 0.02, 0.5, (lx, 0.18, 0.7), wood, verts=10))
    for k in range(3): parts.append(W0.box('slat', (0.36, 0.02, 0.05), (0, 0.185, 0.62 + k * 0.12), wood, bevel=0.005))
    for sx, sy in (((0.36, 0.02, 0.02), (0, -0.17, 0.15)), ((0.36, 0.02, 0.02), (0, 0.17, 0.15))): parts.append(W0.box('rung', sx, sy, wood))
    for p in parts: p.parent = e
    e.location = (xy[0], xy[1], 0); e.rotation_euler = (0, 0, rz)

CHAIRS = ((0.2, -0.72, math.pi), (0.2, 0.72, 0.0), (-0.85, 0.05, math.pi / 2 + 0.2), (1.25, 0.0, -math.pi / 2 - 0.15))
def kitchen(board=True, plans=False, seed=3):
    """low-ceilinged farmhouse kitchen 4.6 x 4.0 x 2.5 m; window on the -X wall (cool dawn light), table centre with props.
    Returns the table-top centre."""
    random.seed(seed)
    wall = W.pbr('painted_plaster_wall', 0.6, tint=(0.82, 0.78, 0.66))
    floor = W.pbr('old_wooden_floor_02', 0.7, tint=(0.5, 0.42, 0.34))
    beam = W.pbr('dark_wooden_planks', 1.0, tint=(0.4, 0.3, 0.22))
    brick = W.pbr('red_brick_03', 0.9, tint=(0.55, 0.42, 0.36))
    X, Y, H = 4.6, 4.0, 2.5
    W0.box('k_floor', (X, Y, 0.05), (0, 0, -0.025), floor)
    W0.box('k_ceil', (X, Y, 0.05), (0, 0, H), wall)
    for i in range(5): W0.box('k_beam', (X, 0.18, 0.2), (0, -1.6 + i * 0.8, H - 0.1), beam)
    W0.box('k_back', (X, 0.1, H), (0, Y / 2, H / 2), wall)
    W0.box('k_right', (0.1, Y, H), (X / 2, 0, H / 2), wall)
    # window wall with an opening (four boxes around a 1.0 x 0.9 m hole)
    for sz, loc in (((0.1, Y, 0.95), (-X / 2, 0, 0.475)), ((0.1, Y, H - 1.85), (-X / 2, 0, (1.85 + H) / 2)),
                    ((0.1, 1.5, 0.9), (-X / 2, -1.25, 1.4)), ((0.1, 1.5, 0.9), (-X / 2, 1.25, 1.4))):
        W0.box('k_left', sz, loc, wall)
    W0.box('k_sill', (0.3, 1.1, 0.05), (-X / 2 + 0.08, 0, 0.95), beam)
    for z in (1.4,): W0.box('k_bar', (0.04, 1.0, 0.03), (-X / 2, 0, z), beam)
    W0.box('k_bar2', (0.04, 0.03, 0.9), (-X / 2, 0, 1.4), beam)
    # dawn light through the window + soft sky fill
    L = bpy.data.lights.new('dawn', 'AREA'); L.energy = 260; L.size = 1.0; L.color = (0.72, 0.8, 1.0)
    o = bpy.data.objects.new('dawn', L); bpy.context.scene.collection.objects.link(o); o.location = (-X / 2 - 0.3, 0, 1.45); o.rotation_euler = (0, math.radians(-90), 0)
    S = bpy.data.lights.new('sunbeam', 'SPOT'); S.energy = 900; S.spot_size = math.radians(18); S.spot_blend = 0.3; S.color = (1.0, 0.82, 0.62); S.shadow_soft_size = 0.05
    o = bpy.data.objects.new('sunbeam', S); bpy.context.scene.collection.objects.link(o); o.location = (-X / 2 - 2.5, -0.6, 2.6)
    o.rotation_euler = (Vector((0.2, 0.3, 0.78)) - Vector(o.location)).to_track_quat('-Z', 'Y').to_euler()
    # range / fireplace on the back wall
    W0.box('k_chimneybreast', (1.6, 0.5, H), (1.0, Y / 2 - 0.25, H / 2), brick)
    W0.box('k_range', (1.1, 0.55, 0.85), (1.0, Y / 2 - 0.55, 0.425), W0.mat('range', (0.02, 0.02, 0.02), 0.45, bump=0.2))
    # furniture (Poly Haven)
    prop('WoodenTable_01', (0.2, 0.0, 0.0), rotz=0.0)
    for cx, cy, rz in CHAIRS: chair((cx, cy), rz)   # v4: chairs face the table (seat front is local -Y)
    prop('Shelf_01', (X / 2 - 0.2, -1.2, 0.0), rotz=math.pi / 2)
    prop('vintage_oil_lamp', (0.75, 0.32, 0.78), rotz=0.3)
    prop('tea_set_01', (0.02, 0.32, 0.78), rotz=0.2, s=0.8, only=('teapot_01', 'cup', 'saucer_circular_04', 'sugar'))
    prop('wine_bottles_01', (1.45, 1.6, 0.86), rotz=0.0)
    prop('metal_jug', (1.6, 1.55, 0.86))
    prop('wooden_crate_01', (-1.6, 1.4, 0.0), rotz=0.4)
    return Vector((0.2, 0.0, 0.78))

def _imgmat(name, path, rough=0.6):
    if name in bpy.data.materials: return bpy.data.materials[name]
    m = bpy.data.materials.new(name); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(path); nt.links.new(im.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = rough; return m

def note_plane(mat, loc, rz, w=0.151, h=0.084, bend=0.0):
    """one banknote: a UV-mapped plane, slightly curled"""
    n = 6; verts, faces, uvs = [], [], []
    for i in range(n + 1):
        for j in range(2):
            u = i / n; x = (u - 0.5) * w; y = (j - 0.5) * h
            verts.append((x, y, bend * (2 * u - 1) ** 2))
    for i in range(n): faces.append((i * 2, (i + 1) * 2, (i + 1) * 2 + 1, i * 2 + 1))
    o = W0.obj_from('note', verts, faces, mat); uv = o.data.uv_layers.new()
    for poly in o.data.polygons:
        for li in poly.loop_indices:
            vi = o.data.loops[li].vertex_index; uv.data[li].uv = ((vi // 2) / n, vi % 2)
    o.location = loc; o.rotation_euler = (0, 0, rz); return o

def bundles(c, here):
    """bundles of notes with paper bands, and loose notes, around point c"""
    mats = [_imgmat('n1', f'{here}/tex/note_1.png'), _imgmat('n5', f'{here}/tex/note_5.png'), _imgmat('n10', f'{here}/tex/note_10s.png')]
    band = W0.mat('band', (0.7, 0.66, 0.55), 0.7)
    for k, (dx, dy, rz) in enumerate(((0.3, -0.18, 0.2), (0.34, -0.02, -0.1), (-0.32, 0.12, 0.5), (0.26, 0.2, 1.4))):
        m = mats[k % 3]
        for j in range(14): note_plane(m, (c.x + dx, c.y + dy, c.z + 0.001 + j * 0.0011), rz + random.uniform(-0.03, 0.03))
        W0.box('band', (0.035, 0.088, 0.017), (c.x + dx, c.y + dy, c.z + 0.0085), band, rot=(0, 0, rz))
    for k in range(16):   # loose, slightly curled
        a = random.uniform(0, 6.28); r = random.uniform(0.28, 0.42)
        note_plane(mats[k % 3], (c.x + math.cos(a) * r, c.y + math.sin(a) * r * 0.8, c.z + 0.003 + 0.0012 * k), random.uniform(0, 3.14), bend=0.006)

def board_game(c, tex):
    """generic property-trading board (no brand), dice, tokens, cards and real banknotes, on the table at c"""
    m = bpy.data.materials.new('board'); nt = m.node_tree; b = nt.nodes['Principled BSDF']
    im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(tex); nt.links.new(im.outputs['Color'], b.inputs['Base Color'])
    b.inputs['Roughness'].default_value = 0.45
    bd = W0.box('board', (0.5, 0.5, 0.008), (c.x, c.y, c.z + 0.004), m)
    bd.rotation_euler = (0, 0, math.radians(8))
    # uv: simple planar from the cube's default UVs is per-face; replace with top-face projection
    me = bd.data; uv = me.uv_layers.active
    for poly in me.polygons:
        for li in poly.loop_indices:
            v = me.vertices[me.loops[li].vertex_index].co; uv.data[li].uv = (v.x / 0.5 + 0.5, v.y / 0.5 + 0.5)
    note = W0.mat('banknote', (0.32, 0.4, 0.36), 0.6, bump=0.03, noise_col=0.25, scale=30)
    note5 = W0.mat('banknote5', (0.5, 0.48, 0.5), 0.6, bump=0.03, noise_col=0.2, scale=30)
    here_ = os.path.dirname(os.path.abspath(__file__))
    nm = [_imgmat('n1', f'{here_}/tex/note_1.png'), _imgmat('n5', f'{here_}/tex/note_5.png'), _imgmat('n10', f'{here_}/tex/note_10s.png')]
    for k in range(18):   # v4: the real (printed) notes as the game's money, fanned beside each player
        a = random.uniform(0, 6.28); r = random.uniform(0.3, 0.42)
        note_plane(nm[k % 3], (c.x + math.cos(a) * r, c.y + math.sin(a) * r * 0.9, c.z + 0.003 + 0.0015 * (k % 4)), random.uniform(0, 3.14), bend=0.004)
    dice = W0.mat('dice', (0.75, 0.72, 0.66), 0.3)
    for k in range(2): W0.box('die', (0.016, 0.016, 0.016), (c.x + 0.05 + k * 0.03, c.y - 0.12, c.z + 0.016), dice, bevel=0.003, rot=(0, 0, random.uniform(0, 1)))
    tok = W0.mat('token', (0.5, 0.5, 0.52), 0.25); tok.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value = 1.0
    for k in range(4): W0.cyl('tok', 0.008, 0.025, (c.x - 0.18 + k * 0.03, c.y - 0.2, c.z + 0.02), tok, verts=12)
    card = W0.mat('cards', (0.62, 0.55, 0.3), 0.5)
    for k in range(2): W0.box('deck', (0.09, 0.06, 0.012), (c.x - 0.05 + k * 0.12, c.y + 0.04, c.z + 0.014), card, rot=(0, 0, math.radians(8)))

def battery_rig(p, seed=3, side=-1):
    """the signal trick's kit: a 6-volt lantern battery, two leads ending in crocodile clips, a hand lamp; returns the clip tips"""
    random.seed(seed)
    body = W0.mat('battbody', (0.5, 0.33, 0.06), 0.45, noise_col=0.1); top = W0.mat('batttop', (0.03, 0.03, 0.03), 0.4)
    brass = W0.mat('brass', (0.6, 0.45, 0.2), 0.3); steel = W0.mat('clipsteel', (0.45, 0.45, 0.46), 0.25)
    redw = W0.mat('redlead', (0.45, 0.03, 0.02), 0.5); blkw = W0.mat('blklead', (0.02, 0.02, 0.02), 0.5)
    x, y, z = p
    W0.box('battery', (0.067, 0.067, 0.11), (x, y, z + 0.055), body, bevel=0.004)
    W0.box('batttop', (0.069, 0.069, 0.008), (x, y, z + 0.112), top)
    tips = []
    for k, (dx, wm) in enumerate(((-0.018, redw), (0.018, blkw))):
        # coil-spring terminal
        for i in range(6): W0.cyl('spring', 0.006, 0.003, (x + dx, y, z + 0.118 + i * 0.006), brass, verts=10, caps=False)
        # the lead: a sagging curve from the terminal out across the table to the clip
        ex, ey = x + 0.16 + k * 0.05, y + side * (0.12 - k * 0.08)
        pts = []
        for i in range(0, 13):   # v4: off the spring top, arched up clear of the battery, then down to the table
            t = i / 12; pts.append((x + dx + (ex - x - dx) * t, y + (ey - y) * t, z + 0.006 + 0.144 * (1 - t ** 2.5) + 0.045 * math.sin(math.pi * t)))
        cu = bpy.data.curves.new('lead', 'CURVE'); cu.dimensions = '3D'; cu.bevel_depth = 0.0025
        sp = cu.splines.new('POLY'); sp.points.add(len(pts) - 1)
        for i, q in enumerate(pts): sp.points[i].co = (*q, 1)
        o = bpy.data.objects.new('lead', cu); bpy.context.scene.collection.objects.link(o); cu.materials.append(wm)
        # crocodile clip: two jaws open a little, sleeve in the lead colour
        rz = math.atan2(ey - y, ex - x)
        W0.box('clipsleeve', (0.03, 0.012, 0.012), (ex, ey, z + 0.008), wm, rot=(0, 0, rz), bevel=0.003)
        tx, ty = ex + 0.03 * math.cos(rz), ey + 0.03 * math.sin(rz)
        W0.box('jaw_a', (0.035, 0.008, 0.003), (tx, ty, z + 0.012), steel, rot=(0, math.radians(-8), rz))
        W0.box('jaw_b', (0.035, 0.008, 0.003), (tx, ty, z + 0.005), steel, rot=(0, math.radians(6), rz))
        tips.append((tx + 0.017 * math.cos(rz), ty + 0.017 * math.sin(rz), z + 0.009))
    return tips

def plans(c, seed=9):
    """the planning table: an unfolded survey-style map (generic, no text), timetable sheets, a notebook, pencil, mugs"""
    random.seed(seed)
    # v4: the survey sheet itself (tex/survey_map.png: fictional, made by make_map_tex.py), unfolded, slightly lifted at the folds
    m = _imgmat('surveymap', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tex', 'survey_map.png'), rough=0.75)
    mp = note_plane(m, (c.x - 0.05, c.y, c.z + 0.003), math.radians(-5), w=0.85, h=0.6, bend=0.004); mp.name = 'map'
    paper = W0.mat('sheet', (0.75, 0.73, 0.66), 0.65, bump=0.02, noise_col=0.08, scale=10)
    for k in range(4): W0.box('sheet', (0.21, 0.297, 0.001), (c.x + 0.5 + random.uniform(-0.05, 0.05), c.y - 0.15 + k * 0.03, c.z + 0.003 + k * 0.001), paper, rot=(0, 0, random.uniform(-0.3, 0.3)))
    W0.box('notebook', (0.15, 0.21, 0.012), (c.x - 0.55, c.y - 0.12, c.z + 0.006), W0.mat('nbcover', (0.08, 0.1, 0.16), 0.5), rot=(0, 0, 0.25))
    W0.cyl('pencil', 0.0035, 0.17, (c.x - 0.4, c.y + 0.12, c.z + 0.004), W0.mat('pencilw', (0.5, 0.35, 0.05), 0.5), rot=(0, math.radians(90), 0.6), verts=6)
    mug = W0.mat('mug', (0.7, 0.68, 0.6), 0.3)
    for mx_, my_ in ((-0.45, 0.28), (0.62, 0.25)):
        mg = W0.cyl('mug', 0.04, 0.09, (c.x + mx_, c.y + my_, c.z + 0.045), mug, caps=False, verts=24); mg.modifiers.new('s', 'SOLIDIFY').thickness = 0.005
