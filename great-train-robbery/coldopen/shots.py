"""Cold open stills. usage: python shots.py SHOT out.png [W H SPP]"""
import sys, os, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import world as Wd

SHOT, OUT = sys.argv[1], sys.argv[2]
W, H, SPP = (int(a) for a in (sys.argv[3:6] if len(sys.argv) > 5 else (960, 540, 48)))

def base(sky=(0.012, 0.018, 0.04), moon=0.5, mist=0.005, exposure=0.0, avoid=None):
    Wd.setup(W, H, SPP, exposure); Wd.night(sky, moon)
    rz = Wd.railway(); Wd.bushes(side=1, avoid=avoid); Wd.bushes(side=-1, seed=9); Wd.treeline(); Wd.treeline(y=160, seed=8)
    if mist: Wd.mist(mist)
    return rz

def area(loc, target, energy, size, col):
    L = bpy.data.lights.new('key', 'AREA'); L.energy = energy; L.size = size; L.color = col
    o = bpy.data.objects.new('key', L); bpy.context.scene.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    o.visible_camera = False; o.visible_volume_scatter = False; return o


def rig(tgt, key=(-1.5, -3.5, 2.0), kE=220, rim=(-2.5, 3.0, 1.5), rE=500, fE=15, kcol=(0.7, 0.8, 1.0), rcol=(0.6, 0.75, 1.0)):
    """v7-style lighting around a subject at tgt: key, rim from behind, faint fill (offsets relative to tgt)."""
    t = Vector(tgt)
    area(tuple(t + Vector(key)), tgt, kE, 1.5, kcol)
    area(tuple(t + Vector(rim)), tgt, rE, 0.8, rcol)
    if fE: area(tuple(t + Vector((key[0] * 0.3, key[1], -0.5))), tgt, fE, 3.0, (0.55, 0.65, 0.8))

NIGHT = dict(mist=0.005, moon=0.5, exposure=0.0)
GREEN_LAMP = (-3.7, -0.36, 4.22)

def robber_on_platform(gloves=False):
    import figs
    a = figs.figure('robber', 'red', 'boiler', gloves=gloves, loc=(-4.25, -0.12, 2.42), rotz=90,
                    pose={'uarm.L': ('aim', (0.25, -0.3, -1)), 'farm.L': ('aim', (0.1, -0.8, -0.4)), 'head': ('rot', (1, 0, 0), -10)})
    print('reach error m', round(figs.reach(a, GREEN_LAMP), 3))
    return a

def s02():   # trackside signal, green, in light mist
    base(**NIGHT); Wd.signal(green=True, red=False, ladder=True)
    rig((-3.7, 0, 3.0), key=(2.5, -4, 2), kE=300, rim=(-3, 4, 2), rE=600, fE=0)
    Wd.camera((-0.4, -9.0, 1.3), (-3.7, 0, 2.9), lens=35)

def s03a():  # red figure on the platform, reaching for the green lamp
    base(**NIGHT); Wd.signal(green=True, red=False)
    robber_on_platform()
    rig((-4.1, -0.2, 3.5), key=(2.5, -3.2, 1.6), kE=220, rim=(-2.4, 2.0, 0.6), rE=600)
    Wd.camera((-1.7, -4.6, 3.1), (-3.95, -0.15, 3.55), lens=40, dof=(5.0, 4.0))


ROBBER_REACH = {'uarm.R': ('aim', (-0.1, -1, -0.15)), 'farm.R': ('aim', (0.05, -1, 0.05)), 'hand.R': ('aim', (0.1, -1, -0.3)),
                'uarm.L': ('aim', (0.25, -0.3, -1)), 'farm.L': ('aim', (0.1, -0.8, -0.4)),
                'chest': ('rot', (1, 0, 0), 8), 'head': ('rot', (1, 0, 0), 14)}

def s03b():  # close-up: gloved hand over the green lamp; red now lit
    base(**NIGHT); Wd.signal(green=True, red=True, gstr=1.5, rstr=5.0)
    a = robber_on_platform(gloves=True)
    import figs; figs.move_hand_to(a, (-3.70, -0.40, 4.22))
    rig((-3.75, -0.3, 3.9), key=(1.6, -2.0, 0.8), kE=60, rim=(-1.5, 1.5, 0.5), rE=150, fE=0)
    Wd.camera((-2.9, -2.0, 4.15), (-3.71, -0.3, 4.05), lens=60, dof=(1.9, 4.0))

def s04a():  # far down the line: one headlight
    rz = base(mist=0.004); Wd.signal(green=True, red=False, ladder=False)
    Wd.loco(y=-260, rail_z=rz)
    Wd.camera((-1.0, 12, 1.1), (-2.0, -300, 1.4), lens=85)

def s04b():  # the locomotive emerges, the mail coaches behind
    rz = base(mist=0.006); rig((-2, -45, 2.5), key=(8, 6, 5), kE=3000, rim=(-6, 10, 4), rE=2000, fE=0); rear = Wd.loco(y=-45, rail_z=rz); Wd.coach(rear, rail_z=rz, n=3)
    Wd.camera((1.6, 6, 1.2), (-2.0, -40, 2.3), lens=45)

def s05():   # inside the HVP carriage: sacks to the roof
    import random
    Wd.setup(W, H, SPP, 0.3)
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
    wall = Wd.mat('cwall', (0.16, 0.12, 0.08), 0.7, bump=0.2, noise_col=0.2, scale=6)
    floor = Wd.mat('cfloor', (0.07, 0.05, 0.035), 0.8, bump=0.4, scale=20)
    Wd.box('floor', (2.6, 14, 0.05), (0, 7, -0.025), floor)
    Wd.box('ceil', (2.6, 14, 0.05), (0, 7, 2.35), wall)
    for sx in (-1.32, 1.32): Wd.box('wall%s' % sx, (0.05, 14, 2.4), (sx, 7, 1.18), wall)
    Wd.box('end', (2.6, 0.05, 2.4), (0, 13.5, 1.18), wall)
    sack = Wd.mat('sack', (0.26, 0.23, 0.17), 0.95, bump=0.8, noise_col=0.3, scale=60)
    random.seed(2)
    for yy in [1.6 + i * 0.5 for i in range(23)]:
        for side in (-1, 1):
            for layer in range(6):
                for c in range(2):
                    if yy < 3.0 and c == 1 and layer > 2: continue
                    x = side * (1.05 - c * 0.5) + random.uniform(-0.05, 0.05)
                    z = 0.16 + layer * 0.3 + random.uniform(-0.03, 0.03)
                    bpy.ops.mesh.primitive_cube_add(size=2, location=(x, yy + random.uniform(-0.06, 0.06), z))
                    o = bpy.context.object; o.scale = (0.3 * random.uniform(0.9, 1.15), 0.34 * random.uniform(0.85, 1.25), 0.17 * random.uniform(0.8, 1.1)); o.rotation_euler = (random.uniform(-0.3, 0.3), random.uniform(-0.2, 0.2), random.uniform(-0.5, 0.5))
                    sub = o.modifiers.new('s', 'SUBSURF'); sub.levels = 3; sub.render_levels = 3
                    for p in o.data.polygons: p.use_smooth = True
                    d = o.modifiers.new('d', 'DISPLACE'); t = bpy.data.textures.get('sk') or bpy.data.textures.new('sk', 'CLOUDS'); t.noise_scale = 0.1; d.texture = t; d.strength = 0.09
                    if random.random() < 0.5:  # tied neck
                        Wd.cyl('neck', 0.045, 0.14, (x, o.location.y + o.scale.y * 0.95, z + 0.04), sack, rot=(math.radians(80), 0, 0), verts=10)
                    o.data.materials.append(sack)
    for yy in (3.0, 8.5):
        L = bpy.data.lights.new('bulb', 'POINT'); L.energy = 120; L.color = (1.0, 0.75, 0.45); L.shadow_soft_size = 0.08
        o = bpy.data.objects.new('bulb', L); bpy.context.scene.collection.objects.link(o); o.location = (0, yy, 2.2)
    Wd.camera((0.15, -0.4, 1.35), (0, 8, 1.05), lens=26)

def s04c():  # the sorting carriage: postal workers at the pigeonholes
    import figs
    Wd.setup(W, H, SPP, 0.4)
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.node_tree.nodes['Background'].inputs[0].default_value = (0, 0, 0, 1)
    wall = Wd.mat('cwall', (0.16, 0.12, 0.08), 0.7, bump=0.2, noise_col=0.2, scale=6)
    wood = Wd.mat('pigeon', (0.2, 0.12, 0.06), 0.6, bump=0.1, scale=8)
    paper = Wd.mat('letters', (0.55, 0.52, 0.45), 0.8)
    Wd.box('floor', (2.6, 14, 0.05), (0, 7, -0.025), Wd.mat('cfloor', (0.07, 0.05, 0.035), 0.8, bump=0.4, scale=20))
    Wd.box('ceil', (2.6, 14, 0.05), (0, 7, 2.35), wall)
    for sx in (-1.32, 1.32): Wd.box('wall%s' % sx, (0.05, 14, 2.4), (sx, 7, 1.18), wall)
    import random; random.seed(4)
    # pigeonhole frame on the left wall
    for i in range(30):
        Wd.box('pv%d' % i, (0.3, 0.015, 1.0), (-1.15, 0.6 + i * 0.3, 1.45), wood)
    for j in range(7):
        Wd.box('ph%d' % j, (0.3, 9.0, 0.015), (-1.15, 5.0, 0.95 + j * 0.166), wood)
    for i in range(29):
        for j in range(6):
            if random.random() < 0.6:
                Wd.box('l%d_%d' % (i, j), (0.2, 0.012 + random.random() * 0.05, 0.12), (-1.18, 0.75 + i * 0.3 + random.uniform(-0.08, 0.08), 0.95 + j * 0.166 + 0.07), paper)
    Wd.box('bench', (0.5, 9.0, 0.05), (-0.85, 5.0, 0.9), wood)
    WORK = {'uarm.R': ('aim', (-0.1, -0.6, -0.6)), 'farm.R': ('aim', (0.0, -1, 0.4)), 'uarm.L': ('aim', (0.1, -0.6, -0.7)), 'farm.L': ('aim', (0.0, -1, 0.2)), 'head': ('rot', (1, 0, 0), 8)}
    for k, yy in enumerate((2.2, 4.4, 6.8)):
        figs.figure('sorter%d' % k, 'white', 'driver', pose=WORK, loc=(-0.25, yy, 0), rotz=-90)
    for yy in (2.0, 5.0, 8.0):
        L = bpy.data.lights.new('bulb', 'POINT'); L.energy = 90; L.color = (1.0, 0.82, 0.6); L.shadow_soft_size = 0.1
        o = bpy.data.objects.new('bulb', L); bpy.context.scene.collection.objects.link(o); o.location = (0, yy, 2.15)
    Wd.camera((0.95, -0.6, 1.6), (-0.6, 6, 1.2), lens=28)

def cab(red_ahead=True):
    rz = base(mist=0.004)
    Wd.signal(x=-3.7, y=-70, green=not red_ahead, red=red_ahead, ladder=False)
    dark = Wd.mat('cabint', (0.035, 0.04, 0.038), 0.6, bump=0.15, scale=10)
    metal = Wd.mat('cabmetal', (0.12, 0.12, 0.11), 0.35)
    f = rz + 1.2  # cab floor
    X = -2.0; Y = 0.0
    Wd.box('cfloor', (2.6, 2.4, 0.05), (X, Y, f), dark)
    Wd.box('croof', (2.6, 2.4, 0.05), (X, Y, f + 2.1), dark)
    for sx in (-1.3, 1.3): Wd.box('cside%s' % sx, (0.05, 2.4, 2.1), (X + sx, Y, f + 1.05), dark)
    Wd.box('cback', (2.6, 0.05, 2.1), (X, Y + 1.2, f + 1.05), dark)
    # front wall with two windows
    Wd.box('fl', (2.6, 0.06, 1.05), (X, Y - 1.2, f + 0.52), dark)
    Wd.box('ft', (2.6, 0.06, 0.45), (X, Y - 1.2, f + 1.88), dark)
    for xx, ww in ((-1.2, 0.2), (0.0, 0.3), (1.2, 0.2)): Wd.box('fp%s' % xx, (ww, 0.06, 0.62), (X + xx, Y - 1.2, f + 1.36), dark)
    Wd.box('desk', (2.4, 0.6, 0.2), (X, Y - 0.85, f + 1.0), metal, bevel=0.03)
    Wd.box('deskfront', (2.4, 0.06, 1.0), (X, Y - 0.56, f + 0.5), dark)
    gauge = Wd.mat('gauge', (0.6, 0.55, 0.45), 0.4, emit=(1.0, 0.8, 0.5), estr=0.12)
    for i, xx in enumerate((-0.45, -0.15, 0.15)): Wd.cyl('g%d' % i, 0.06, 0.02, (X + xx, Y - 1.05, f + 1.2), gauge, rot=(math.radians(70), 0, 0))
    L = bpy.data.lights.new('cablamp', 'AREA'); L.energy = 6; L.size = 0.4; L.color = (1, 0.78, 0.5)
    o = bpy.data.objects.new('cablamp', L); bpy.context.scene.collection.objects.link(o); o.location = (X, Y - 0.7, f + 1.9)
    return X, Y, f

def brake_at(p):
    metal = bpy.data.materials['cabmetal']
    X, Y, Z = p
    Wd.box('brake_base', (0.12, 0.12, 0.05), (X, Y - 0.06, Z - 0.17), metal, bevel=0.01)
    Wd.cyl('brake_arm', 0.017, 0.2, (X, Y - 0.03, Z - 0.08), metal, rot=(math.radians(-20), 0, 0))
    Wd.cyl('brake_grip', 0.03, 0.09, (X, Y, Z - 0.02), Wd.mat('knob', (0.02, 0.02, 0.02), 0.3), rot=(0, math.radians(90), 0))

SEATED = {'thigh.L': ('aim', (0.08, -1, -0.12)), 'thigh.R': ('aim', (-0.08, -1, -0.12)),
          'shin.L': ('aim', (0.0, -0.15, -1)), 'shin.R': ('aim', (0.0, -0.15, -1)),
          'uarm.R': ('aim', (-0.05, -0.5, -1)), 'farm.R': ('aim', (0.08, -1, 0.15)), 'hand.R': ('aim', (0.05, -1, 0.0)),
          'uarm.L': ('aim', (0.1, -0.4, -1)), 'farm.L': ('aim', (0.0, -1, 0.1)), 'hand.L': ('aim', (0.0, -1, -0.2)),
          'chest': ('rot', (1, 0, 0), 6)}

def s06():   # cab: driver, hand on the brake, red signal ahead
    import figs
    X, Y, f = cab(red_ahead=True)
    a = figs.figure('mills', 'white', 'driver', pose=SEATED, loc=(X + 0.42, Y - 0.05, f + 0.62 - 0.818), rotz=0)
    brake_at(figs.hand_pos(a, 'R'))
    rig((X + 0.42, Y - 0.05, f + 1.45), key=(-0.9, -0.9, 0.5), kE=25, rim=(0.6, 0.9, 0.4), rE=40, fE=0, kcol=(0.75, 0.82, 1.0), rcol=(1.0, 0.8, 0.55))
    Wd.camera((X - 0.35, Y + 0.95, f + 1.62), (X - 0.1, Y - 3, f + 1.35), lens=24)

def s07():   # extreme close: hand on the brake handle
    import figs
    X, Y, f = cab(red_ahead=True)
    a = figs.figure('mills', 'white', 'driver', pose=SEATED, loc=(X + 0.42, Y - 0.05, f + 0.62 - 0.818), rotz=0)
    hp = figs.hand_pos(a, 'R'); brake_at(hp)
    Wd.camera((hp.x - 0.35, hp.y + 0.25, hp.z + 0.22), hp, lens=50, dof=(0.47, 2.2))

STAND = {}
CROUCH = {'thigh.L': ('aim', (0.15, -1, -0.2)), 'shin.L': ('aim', (0.05, 0.2, -1)), 'thigh.R': ('aim', (-0.1, -0.6, -1)), 'shin.R': ('aim', (0, 1, -0.6)),
          'chest': ('rot', (1, 0, 0), 25), 'head': ('rot', (1, 0, 0), -15)}

def gang_world(red=True, avoid=None, headlight=True, rstr=5.0):
    rz = base(mist=0.004, avoid=avoid)
    Wd.signal(green=not red, red=red, ladder=True, rstr=rstr)
    rear = Wd.loco(y=-6, rail_z=rz, headlight=headlight); Wd.coach(rear, rail_z=rz, n=3)
    return rz

def s08():   # wide: train halted; red figures rise along the embankment
    import figs
    gang_world(avoid=lambda x, y: -45 < y < -8 and x < 8.5)
    for i, (x, y, rz, crouch) in enumerate(((5.6, -14, 100, False), (6.4, -20, 95, True), (5.2, -27, 110, False), (6.8, -33, 90, False), (5.8, -40, 100, True))):
        z = -2.6 * max(0, min(1, (x - 4.6) / 3.4))
        figs.figure('g%d' % i, 'red', 'dark', pose=(CROUCH if crouch else {}), loc=(x, y, z - (0.35 if crouch else 0)), rotz=rz, hood=True)
    rig((5.9, -26, -0.6), key=(7, 4, 4), kE=900, rim=(-3, -7, 3), rE=900, fE=0)
    Wd.camera((10.5, -14, -1.6), (5.8, -26, -0.6), lens=42)

def s09():   # slow push in on hooded silhouettes
    import figs
    gang_world()
    for i, (x, y, rz) in enumerate(((5.0, -8, 75), (5.6, -9.6, 85), (6.3, -7.2, 70))):
        z = -2.6 * max(0, min(1, (x - 4.6) / 3.4))
        figs.figure('h%d' % i, 'red', 'dark', loc=(x, y, z), rotz=rz, hood=True, pose={'head': ('rot', (1, 0, 0), -5)})
    rig((5.6, -8.3, 0.6), key=(4, -2.5, 2.5), kE=260, rim=(-2.5, 3, 2), rE=500, fE=0)
    Wd.camera((10.5, -12.5, -0.6), (5.4, -8.2, 0.4), lens=50)

def s10():   # the gang moves in, silhouettes against the red signal
    import figs
    gang_world(headlight=False, rstr=10.0)
    WALK = {'thigh.L': ('aim', (0.05, -0.45, -1)), 'shin.L': ('aim', (0, 0.1, -1)), 'thigh.R': ('aim', (-0.05, 0.35, -1)), 'shin.R': ('aim', (0, 0.6, -1)),
            'uarm.L': ('aim', (0.16, 0.35, -1)), 'uarm.R': ('aim', (-0.16, -0.35, -1))}
    for i, (x, y) in enumerate(((1.4, -1.0), (2.3, -2.6), (0.6, -3.4), (3.1, -0.4))):
        figs.figure('w%d' % i, 'red', 'dark', pose=WALK, loc=(x, y, 0.0), rotz=-20, hood=True)
    rig((1.8, -1.8, 1.2), key=(3, -4, 2), kE=60, rim=(-4, 2, 2), rE=200, fE=0, rcol=(1.0, 0.25, 0.2))
    Wd.camera((4.2, -6.5, 0.7), (-2.6, 0.5, 2.5), lens=30)

def s11():   # farmhouse kitchen, daylight; a board game on the table
    Wd.setup(W, H, SPP, 0.0)
    w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.node_tree.nodes['Background'].inputs[0].default_value = (0.5, 0.55, 0.6, 1); w.node_tree.nodes['Background'].inputs[1].default_value = 0.6
    plaster = Wd.mat('plaster', (0.55, 0.5, 0.42), 0.9, bump=0.3, noise_col=0.12, scale=3)
    floor = Wd.mat('tiles', (0.25, 0.12, 0.08), 0.7, bump=0.2, noise_col=0.25, scale=4)
    wood = Wd.mat('table', (0.22, 0.13, 0.07), 0.55, bump=0.15, noise_col=0.3, scale=2)
    Wd.box('floor', (6, 6, 0.05), (0, 0, -0.025), floor)
    Wd.box('wallb', (6, 0.1, 2.6), (0, 2.5, 1.3), plaster)
    Wd.box('walll_a', (0.1, 6, 0.9), (-2.4, 0, 0.45), plaster); Wd.box('walll_b', (0.1, 6, 0.7), (-2.4, 0, 2.25), plaster)
    Wd.box('walll_c', (0.1, 2.4, 1.0), (-2.4, -1.8, 1.4), plaster); Wd.box('walll_d', (0.1, 2.4, 1.0), (-2.4, 1.8, 1.4), plaster)
    Wd.box('table', (1.6, 1.0, 0.06), (0, 0.3, 0.76), wood, bevel=0.01)
    for lx in (-0.72, 0.72):
        for ly in (-0.12, 0.72): Wd.box('leg', (0.06, 0.06, 0.73), (lx, ly, 0.365), wood)
    # generic board (no logo, no text): coloured squares around the edge
    p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'board_tex.png')  # made by make_board.py
    bm = bpy.data.materials.new('board'); nt = bm.node_tree; tx = nt.nodes.new('ShaderNodeTexImage'); tx.image = bpy.data.images.load(p)
    nt.links.new(tx.outputs['Color'], nt.nodes['Principled BSDF'].inputs['Base Color']); nt.nodes['Principled BSDF'].inputs['Roughness'].default_value = 0.45
    bpy.ops.mesh.primitive_plane_add(size=0.5, location=(0.05, 0.25, 0.795)); bo = bpy.context.object; bo.rotation_euler = (0, 0, math.radians(8)); bo.data.materials.append(bm)
    sol = bo.modifiers.new('s', 'SOLIDIFY'); sol.thickness = 0.006
    mug = Wd.mat('mug', (0.75, 0.73, 0.68), 0.3)
    Wd.cyl('mug', 0.045, 0.1, (-0.5, 0.55, 0.84), mug); Wd.cyl('mug2', 0.045, 0.1, (0.55, 0.05, 0.84), mug)
    sun = bpy.data.lights.new('sun', 'SUN'); sun.energy = 4.0; sun.color = (1, 0.93, 0.82); sun.angle = math.radians(2)
    o = bpy.data.objects.new('sun', sun); bpy.context.scene.collection.objects.link(o); o.rotation_euler = (math.radians(55), 0, math.radians(-75))
    Wd.camera((0.85, -1.25, 1.55), (0.02, 0.25, 0.78), lens=40, dof=(1.75, 4.0))

SHOTS = {k: v for k, v in globals().items() if k.startswith('s0') or k.startswith('s1')}
SHOTS[SHOT]()
if os.environ.get('SAVE'): bpy.ops.wm.save_as_mainfile(filepath=OUT.replace('.png', '.blend'))
Wd.render(OUT)
