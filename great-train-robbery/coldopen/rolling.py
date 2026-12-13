"""v3 rolling stock: an English Electric Type 4 (Class 40)-style diesel in BR green and BR Mk1-style maroon mail coaches.
Built from extruded cross-sections with bevels, bogies with wheels, buffers, grilles and lamps (no text or logos).
Convention: track along Y, nose at y facing +Y, body extends toward -Y. rail_z = rail top."""
import bpy, bmesh, math
from mathutils import Vector
import world as W0
import world3 as W

def _m(name, rgb, rough=0.45, metal=0.0, coat=0.0, bump=0.08, scale=25):
    m = W0.mat(name, rgb, rough, bump=bump, noise_col=0.12, scale=scale)
    b = m.node_tree.nodes['Principled BSDF']; b.inputs['Metallic'].default_value = metal
    if coat: b.inputs['Coat Weight'].default_value = coat; b.inputs['Coat Roughness'].default_value = 0.25
    return m

def section(name, prof, y0, y1, material, bevel=0.0, x=0.0, cap1=True):
    """closed extrusion of an XZ profile from y0 to y1 with end caps"""
    bm = bmesh.new(); n = len(prof)
    a = [bm.verts.new((px + x, y0, z)) for px, z in prof]; b = [bm.verts.new((px + x, y1, z)) for px, z in prof]
    for i in range(n): bm.faces.new((a[i], a[(i + 1) % n], b[(i + 1) % n], b[i]))
    bm.faces.new(list(reversed(a)))
    if cap1: bm.faces.new(b)
    me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o); me.materials.append(material)
    if bevel:
        bv = o.modifiers.new('b', 'BEVEL'); bv.width = bevel; bv.segments = 3; bv.limit_method = 'ANGLE'
    for p in me.polygons: p.use_smooth = False
    return o

def mk1_profile(w=2.82, h=2.55, z0=0.0, roof=0.42, n=10):
    """BR Mk1-ish body section: slight tumblehome, rounded cant rail, shallow roof arc"""
    hw = w / 2; pts = [(-hw + 0.06, z0), (hw - 0.06, z0), (hw, z0 + 0.5), (hw, z0 + h - 0.25)]
    for i in range(1, n):
        t = i / n; ang = t * math.pi
        x = math.cos(ang) * (hw - 0.05); z = z0 + h - 0.25 + math.sin(ang) * roof + (0.18 * math.sin(ang) ** 0.4)
        pts.append((x, z))
    pts += [(-hw, z0 + h - 0.25), (-hw, z0 + 0.5)]
    return pts

def bogie(x, y, rail_z, axles=3, pitch=2.1, frame=None, wheel_r=0.46):
    frame = frame or _m('bogie', (0.02, 0.02, 0.018), 0.75, metal=0.3, bump=0.3)
    wheel = _m('wheel', (0.05, 0.045, 0.04), 0.5, metal=0.6, bump=0.2)
    L = pitch * (axles - 1) + 1.4
    for s in (-1, 1):
        W0.box('bf', (0.12, L, 0.42), (x + s * 1.02, y, rail_z + wheel_r + 0.05), frame, bevel=0.03)
        for k in range(axles):
            yy = y - (axles - 1) * pitch / 2 + k * pitch
            W0.cyl('wh', wheel_r, 0.13, (x + s * 0.72, yy, rail_z + wheel_r - 0.02), wheel, rot=(0, math.radians(90), 0), verts=32)
            W0.cyl('spring', 0.09, 0.3, (x + s * 1.02, yy, rail_z + wheel_r + 0.38), frame, verts=12)
    for k in range(axles):
        yy = y - (axles - 1) * pitch / 2 + k * pitch
        W0.cyl('axle', 0.08, 1.6, (x, yy, rail_z + wheel_r - 0.02), frame, rot=(0, math.radians(90), 0), verts=12)
    W0.box('bolster', (2.0, 0.5, 0.25), (x, y, rail_z + wheel_r + 0.35), frame)

def buffers(x, y, z, facing=1):
    steel = _m('bufsteel', (0.25, 0.25, 0.25), 0.35, metal=0.9, bump=0.05)
    black = _m('bufblack', (0.015, 0.015, 0.015), 0.6)
    for s in (-0.87, 0.87):
        W0.cyl('bufstock', 0.12, 0.35, (x + s, y + facing * 0.17, z), black, rot=(math.radians(90), 0, 0))
        W0.cyl('bufhead', 0.19, 0.05, (x + s, y + facing * 0.37, z), steel, rot=(math.radians(90), 0, 0), verts=32)
    W0.box('beam', (2.7, 0.15, 0.45), (x, y, z), _m('beam', (0.012, 0.012, 0.012), 0.6))

def clearglass():
    m = bpy.data.materials.get('clearglass')
    if m: return m
    m = bpy.data.materials.new('clearglass'); b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.9, 0.95, 0.95, 1); b.inputs['Roughness'].default_value = 0.03
    b.inputs['Transmission Weight'].default_value = 1.0; b.inputs['IOR'].default_value = 1.05
    return m

BRAKE = {}
def cab_desk(x, yfront, zf):
    """driver's desk across the front of the cab (driver on the left, -X): gauges, brake valve handle, power controller"""
    desk = _m('desk', (0.03, 0.035, 0.03), 0.55, bump=0.1)
    face = W0.mat('gauge', (0.42, 0.4, 0.34), 0.35, emit=(1.0, 0.85, 0.6), estr=0.015)
    chrome = _m('chrome', (0.5, 0.5, 0.5), 0.2, metal=1.0, bump=0.02)
    black = _m('knob', (0.01, 0.01, 0.01), 0.35)
    W0.box('desk', (2.5, 0.55, 0.9), (x, yfront - 0.45, zf + 0.75), desk, bevel=0.03)
    W0.box('desktop', (2.5, 0.6, 0.06), (x, yfront - 0.55, zf + 1.22), desk, rot=(math.radians(-18), 0, 0), bevel=0.01)
    W0.box('gaugepanel', (1.0, 0.04, 0.3), (x - 0.6, yfront - 0.39, zf + 1.38), desk, rot=(math.radians(-30), 0, 0), bevel=0.01)
    for k, gx in enumerate((-0.85, -0.6, -0.35)):   # flat dial faces with ticks and a needle (smooth-shaded caps read as balls)
        e = bpy.data.objects.new('gauge%d' % k, None); bpy.context.scene.collection.objects.link(e)
        parts = [W0.cyl('gface', 0.06, 0.012, (0, 0, 0), face, verts=32),
                 W0.cyl('bezel', 0.068, 0.03, (0, 0, 0.004), chrome, verts=32, caps=False),
                 W0.box('needle', (0.006, 0.05, 0.003), (0.012, 0.018, 0.008), black, rot=(0, 0, math.radians(-35 + 40 * k)))]
        for t in range(9):
            a = math.radians(-135 + t * 33.75)
            parts.append(W0.box('tick', (0.003, 0.012, 0.002), (0.048 * math.sin(a), 0.048 * math.cos(a), 0.007), black, rot=(0, 0, -a)))
        for o in parts:
            for p in o.data.polygons: p.use_smooth = False
            o.parent = e
        e.location = (x + gx, yfront - 0.42, zf + 1.40); e.rotation_euler = (math.radians(60), 0, 0)
    # brake valve: pedestal, quadrant, handle arm with a black knob (driver's right hand)
    bx, by, bz = x - 0.2, yfront - 0.7, zf + 1.3
    W0.cyl('bvbody', 0.07, 0.12, (bx, by, bz), chrome, verts=20)
    W0.box('bvarm', (0.04, 0.26, 0.025), (bx, by - 0.12, bz + 0.07), chrome, bevel=0.008, rot=(0, 0, math.radians(-20)))
    W0.cyl('bvknob', 0.032, 0.07, (bx + 0.08, by - 0.24, bz + 0.1), black, verts=16)
    BRAKE['knob'] = Vector((bx + 0.08, by - 0.24, bz + 0.1)); BRAKE['pivot'] = Vector((bx, by, bz + 0.07))
    W0.box('seat', (0.5, 0.45, 0.1), (x - 0.55, yfront - 1.35, zf + 0.62), _m('seatlth', (0.03, 0.02, 0.015), 0.5, bump=0.3))
    W0.box('seatback', (0.5, 0.08, 0.55), (x - 0.55, yfront - 1.6, zf + 0.95), _m('seatlth', (0.03, 0.02, 0.015), 0.5, bump=0.3))
    L = bpy.data.lights.new('cablamp', 'POINT'); L.energy = 6; L.color = (1.0, 0.75, 0.45); L.shadow_soft_size = 0.1
    o = bpy.data.objects.new('cablamp', L); bpy.context.scene.collection.objects.link(o); o.location = (x - 0.2, yfront - 1.0, zf + 2.2)

def loco(y=0.0, x=-2.0, rail_z=W.RAIL_TOP, lamps=True, beam=250.0, cab_open=False):   # v4: 1963 diesels had no headlight; marker lamps + headcode only, faint spill
    """Class 40-style 1Co-Co1 diesel, 21.2 m. Returns rear y."""
    green = _m('brgreen', (0.022, 0.07, 0.035), 0.32, coat=0.4)
    roof = _m('roofgrey', (0.06, 0.06, 0.058), 0.6, bump=0.15)
    under = _m('under3', (0.012, 0.012, 0.011), 0.7, bump=0.25)
    glass = _m('glass', (0.01, 0.012, 0.015), 0.04); glass.node_tree.nodes['Principled BSDF'].inputs['Specular IOR Level'].default_value = 0.8
    grille = _m('grille', (0.008, 0.012, 0.009), 0.7, bump=0.6, scale=90)
    L = 21.2; zf = rail_z + 1.12   # floor / solebar top
    nose_len, cab_len = 1.9, 2.3
    # main body between the cabs
    body_y1 = y - nose_len - cab_len; body_y0 = y - L + nose_len + cab_len
    prof = mk1_profile(2.78, 2.55, zf, roof=0.28)
    section('loco_body', prof, body_y0, body_y1, green, bevel=0.03, x=x)
    # cabs at both ends (full height, raked windscreen) and noses
    for end, sgn in ((y, 1), (y - L, -1)):
        cy0 = end - sgn * nose_len; cy1 = cy0 - sgn * cab_len
        c = section('cab', mk1_profile(2.78, 2.55, zf, roof=0.28), min(cy0, cy1), max(cy0, cy1), green, bevel=0.03, x=x, cap1=not (cab_open and sgn > 0))
        # rake the windscreen: pull the upper front edge back
        for v in c.data.vertices:
            if abs(v.co.y - cy0) < 1e-4 and v.co.z > zf + 1.55 and not (cab_open and sgn > 0): v.co.y -= sgn * 0.32 * (v.co.z - zf - 1.55) / 1.3
        # nose: low bonnet with rounded front
        nprof = [(-1.32, zf), (1.32, zf), (1.38, zf + 0.6), (1.3, zf + 1.25), (1.0, zf + 1.42), (-1.0, zf + 1.42), (-1.3, zf + 1.25), (-1.38, zf + 0.6)]
        n = section('nose', nprof, min(end, cy0), max(end, cy0), green, bevel=0.0, x=x)
        bv = n.modifiers.new('b', 'BEVEL'); bv.width = 0.35; bv.segments = 6; bv.limit_method = 'ANGLE'
        for p in n.data.polygons: p.use_smooth = True
        # headcode panel on the nose top, front windows, marker lamps
        W0.box('headcode', (0.95, 0.3, 0.32), (x, end - sgn * 0.55, zf + 1.55), _m('hcbox', (0.012, 0.012, 0.012), 0.5), bevel=0.04)
        if sgn > 0 and lamps:
            hc = W0.mat('hclit', (0.05, 0.05, 0.05), 0.3, emit=(1.0, 0.95, 0.85), estr=6.0)
            W0.box('hcglass', (0.85, 0.02, 0.22), (x, end - 0.39, zf + 1.56), hc)
        for s in (-0.55, 0.55):
            wb = W0.box('wind', (0.82, 0.04, 0.6), (x + s, cy0 - sgn * 0.08 - sgn * 0.12 if not (cab_open and sgn > 0) else cy0 - 0.03, zf + 1.9), glass, rot=((math.radians(-14 * sgn), 0, 0) if not (cab_open and sgn > 0) else (0, 0, 0)))
            if cab_open and sgn > 0: wb.hide_render = True   # open window frame: no pane, so the night sky stays the camera sky
        if cab_open and sgn > 0:   # open front: rebuild the front wall as frame pieces around two windscreen openings
            fy = cy0 - 0.03
            W0.box('cf_low', (2.76, 0.06, 1.6), (x, fy, zf + 0.8), green)
            W0.box('cf_top', (2.6, 0.06, 0.5), (x, fy, zf + 2.45), green)
            for px, pw in ((0.0, 0.28), (-1.17, 0.42), (1.17, 0.42)): W0.box('cf_pillar', (pw, 0.06, 0.62), (x + px, fy, zf + 1.9), green)
            cab_desk(x, cy0, zf)
        for s in (-1.4, 1.4):
            W0.box('cabside', (0.04, 0.7, 0.55), (x + s, (cy0 + cy1) / 2, zf + 1.85), glass)
        buffers(x, end, rail_z + 1.06, facing=sgn)
        if sgn > 0 and lamps:
            lm = W0.mat('marker', (0.2, 0.2, 0.2), 0.2, emit=(1.0, 0.93, 0.8), estr=60.0)
            for s in (-0.95, 0.95):
                W0.cyl('marker', 0.09, 0.08, (x + s, end + 0.05, zf + 0.35), lm, rot=(math.radians(90), 0, 0))
    # side grilles and roof
    for s in (-1.395, 1.395):
        for k in range(6):
            W0.box('gr', (0.03, 1.1, 0.5), (x + s, body_y1 - 1.0 - k * 2.0, zf + 2.0), grille)
    W0.box('roofpanel', (2.0, body_y1 - body_y0 - 0.4, 0.04), (x, (body_y0 + body_y1) / 2, zf + 2.55 + 0.27), roof)
    # underframe: solebar, fuel tank, battery boxes, bogies
    W0.box('solebar', (2.7, L - 0.3, 0.3), (x, y - L / 2, zf - 0.15), under)
    W0.box('tank', (2.0, 5.5, 0.7), (x, y - L / 2, zf - 0.6), under, bevel=0.08)
    for by in (y - 4.3, y - L + 4.3): bogie(x, by, rail_z, axles=4, pitch=1.75)
    if lamps and beam:
        S = bpy.data.lights.new('beam', 'SPOT'); S.energy = beam; S.spot_size = math.radians(40); S.spot_blend = 0.8; S.color = (1, 0.92, 0.78)
        S.shadow_soft_size = 0.3
        o = bpy.data.objects.new('beam', S); bpy.context.scene.collection.objects.link(o)
        o.location = (x, y + 0.4, zf + 0.5); o.rotation_euler = (math.radians(96), 0, 0)
    return y - L

def coach(y, x=-2.0, rail_z=W.RAIL_TOP, n=1, lit=True, gap=0.9):
    """BR Mk1-style maroon mail coaches behind rear y; small high windows, lit warm inside."""
    maroon = _m('maroon', (0.075, 0.012, 0.012), 0.35, coat=0.3)
    roof = _m('roofgrey2', (0.05, 0.05, 0.05), 0.6, bump=0.15)
    under = _m('under3', (0.012, 0.012, 0.011), 0.7, bump=0.25)
    win = W0.mat('tpowin3', (0.03, 0.03, 0.03), 0.1, emit=(1.0, 0.76, 0.45), estr=(4.0 if lit else 0.0))
    zf = rail_z + 1.12; Lc = 19.65
    for k in range(n):
        y1 = y - gap - k * (Lc + gap); y0 = y1 - Lc
        section('coach%d' % k, mk1_profile(2.82, 2.5, zf, roof=0.3), y0, y1, maroon, bevel=0.03, x=x)
        W0.box('croof%d' % k, (2.2, Lc - 0.6, 0.04), (x, (y0 + y1) / 2, zf + 2.5 + 0.3), roof)
        W0.box('gangway%d' % k, (0.9, gap + 0.2, 2.0), (x, y1 + gap / 2, zf + 1.1), under)
        W0.box('cuf%d' % k, (2.5, Lc - 1.0, 0.5), (x, (y0 + y1) / 2, zf - 0.25), under)
        for j in range(9):
            for s in (-1.415, 1.415):
                W0.box('cw', (0.03, 0.75, 0.45), (x + s, y1 - 1.6 - j * 2.05, zf + 1.75), win)
        for by in (y1 - 2.6, y0 + 2.6): bogie(x, by, rail_z, axles=2, pitch=2.6)
