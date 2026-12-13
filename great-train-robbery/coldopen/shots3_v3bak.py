"""v3 cold open shots. Every exterior is built by world3.world() with the same arguments -> one consistent place.
usage: python shots3.py SHOT out.png W H SPP [t]   (t = 0..1 position along the shot's camera move; default 0)"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import world3 as W

SHOT, OUT = sys.argv[1], sys.argv[2]
WID, HEI, SPP = (int(a) for a in sys.argv[3:6])
T = float(sys.argv[6]) if len(sys.argv) > 6 else 0.0
SX = W.SIGX
GREEN_LAMP = (SX, -0.36, 4.22)

def lerp(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b))
def ease(t): return t * t * (3 - 2 * t)

def g(x, y, dz):
    return (x, y, W.bank_h(x, y) + dz)

ANIM = T < 0                     # T=-1: render the whole move as an image sequence (FRAMES env, default 100)
NF = int(os.environ.get('FRAMES', '100'))

def move(a, b, ta, tb, lens=35, dof=None, lens_b=None):
    """camera that travels a->b while looking ta->tb (slow push / drift); placed at the shot's T, or keyframed when ANIM"""
    if not ANIM:
        t = ease(T); return W.camera(lerp(a, b, t), lerp(ta, tb, t), lens=lens if lens_b is None else lens + (lens_b - lens) * t, dof=dof)
    c = W.camera(a, ta, lens=lens, dof=dof); sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, NF
    for f, p, q in ((1, a, ta), (NF, b, tb)):
        c.location = p; c.rotation_euler = (Vector(q) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()
        c.keyframe_insert('location', frame=f); c.keyframe_insert('rotation_euler', frame=f)
        if lens_b is not None:
            c.data.lens = lens if f == 1 else lens_b; c.data.keyframe_insert('lens', frame=f)
    return c

def alive(seed=1):
    """ANIM only: small breathing / weight shifts on every figure so nobody is frozen"""
    if not ANIM: return
    random.seed(seed)
    for o in bpy.data.objects:
        if o.type != 'ARMATURE': continue
        base_l, base_r = o.location.copy(), o.rotation_euler.copy(); ph = random.uniform(0, 6.28)
        for f in range(1, NF + 1, 12):
            k = math.sin(ph + f * 0.11)
            o.location = base_l + Vector((0, 0, 0.012 * k)); o.rotation_euler = (base_r.x, base_r.y, base_r.z + math.radians(1.8) * k)
            o.keyframe_insert('location', frame=f); o.keyframe_insert('rotation_euler', frame=f)

def group_new(fn, *a, **k):
    """run a builder and parent every new top-level object to one empty (so a whole train can be animated)"""
    before = set(bpy.data.objects); r = fn(*a, **k)
    e = bpy.data.objects.new('grp', None); bpy.context.scene.collection.objects.link(e)
    for o in set(bpy.data.objects) - before:
        if o.parent is None and o is not e: o.parent = e
    return e, r

def area(loc, target, energy, size, col, name='key'):
    L = bpy.data.lights.new(name, 'AREA'); L.energy = energy; L.size = size; L.color = col
    o = bpy.data.objects.new(name, L); bpy.context.scene.collection.objects.link(o); o.location = loc
    o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    o.visible_camera = False; o.visible_volume_scatter = False; return o

# ---------------------------------------------------------------- the gang's hide-out on the left bank
GANG = [(-6.5, 5.2, 26), (-7.5, 6.3, 34), (-6.8, 8.3, 22), (-8.0, 9.2, 30), (-7.0, 11.0, 18)]   # x, y, rotz (facing the line / down-line)
def gang_clear(x, y):   # the hide-out is kept free of random planting; HIDE_BUSHES are placed by hand
    return -11.0 < x < -5.6 and 3.0 < y < 17.5
# low cover between the gang and the line, flanking masses, and a backdrop behind them
HIDE_BUSHES = [(-5.75, 4.3, 0.55), (-5.8, 6.0, 0.6), (-5.7, 7.9, 0.5), (-5.85, 9.7, 0.6), (-5.75, 11.6, 0.55),
               (-7.9, 3.2, 1.1), (-9.6, 4.8, 1.2), (-10.4, 8.0, 1.3), (-10.9, 11.5, 1.1)]
EXT = dict(clear=None, extra_bushes=HIDE_BUSHES)

KNEEL = {'thigh.R': ('aim', (-0.05, 0.05, -1)), 'shin.R': ('aim', (0.0, 1.0, -0.08)), 'foot.R': ('aim', (0, 1, -0.6)),
         'thigh.L': ('aim', (0.1, -1, 0.02)), 'shin.L': ('aim', (0.0, 0.05, -1)),
         'spine': ('rot', (1, 0, 0), 10), 'chest': ('rot', (1, 0, 0), 12), 'head': ('rot', (1, 0, 0), -16),
         'uarm.L': ('aim', (0.12, -0.3, -1)), 'farm.L': ('aim', (0.02, -1, -0.05)), 'hand.L': ('aim', (0.0, -1, -0.4)),
         'uarm.R': ('aim', (-0.18, -0.25, -1)), 'farm.R': ('aim', (-0.05, -0.45, -1)), 'hand.R': ('aim', (0.0, -0.3, -1))}
KNEEL_DROP = 0.50
HOOD_PULL = {**KNEEL, 'uarm.L': ('aim', (0.55, -0.55, 0.15)), 'farm.L': ('aim', (-0.55, -0.1, 0.8)), 'hand.L': ('aim', (-0.4, 0.1, 1)),
             'uarm.R': ('aim', (-0.55, -0.55, 0.15)), 'farm.R': ('aim', (0.55, -0.1, 0.8)), 'hand.R': ('aim', (0.4, 0.1, 1)), 'head': ('rot', (1, 0, 0), -2)}

def gang(pose=KNEEL, hood=False, n=5, stand=False):
    import figs
    out = []
    for i, (x, y, rz) in enumerate(GANG[:n]):
        z = W.bank_h(x, y)
        p = dict(pose)
        if not stand: p['head'] = ('rot', (1, 0, 0), p['head'][2] + random.uniform(-4, 4))
        a = figs.figure('g%d' % i, 'red', 'dark', pose=(p if not stand else {}), loc=(x, y, z - (KNEEL_DROP if not stand else 0.0)), rotz=rz, hood=hood, gloves=True)
        out.append(a)
    return out

import rolling as R

def robber_on_platform(gloves=False):
    import figs
    a = figs.figure('robber', 'red', 'boiler', gloves=gloves, loc=(SX - 0.55, -0.12, 2.42), rotz=90,
                    pose={'uarm.L': ('aim', (0.25, -0.3, -1)), 'farm.L': ('aim', (0.1, -0.8, -0.4)), 'head': ('rot', (1, 0, 0), -10)})
    print('reach error m', round(figs.reach(a, GREEN_LAMP), 3))
    return a

def x03a():  # the red figure on the signal platform reaches for the green lamp
    W.setup(WID, HEI, SPP, 0.3); W.world(clear=gang_clear, extra_bushes=HIDE_BUSHES, signal_kw=dict(green=True, ladder=True))
    robber_on_platform()
    area((SX + 2.5, -3.4, 5.1), (SX - 0.4, -0.2, 3.5), 220, 1.5, (0.7, 0.8, 1.0)); area((SX - 2.9, 1.8, 4.1), (SX - 0.4, -0.2, 3.5), 600, 0.8, (0.6, 0.75, 1.0), 'rim')
    move((SX + 2.0, -4.6, 3.1), (SX + 1.6, -3.9, 3.3), (SX - 0.25, -0.15, 3.55), (SX - 0.25, -0.15, 3.75), lens=40, dof=(5.0, 4.0))

def x03b():  # close: the gloved hand covers the green; the red glows below
    W.setup(WID, HEI, SPP, 0.3); W.world(clear=gang_clear, extra_bushes=HIDE_BUSHES, signal_kw=dict(green=True, red=True, gstr=1.5, rstr=5.0))
    import figs; a = robber_on_platform(gloves=True); figs.move_hand_to(a, (SX + 0.04, -0.36, 4.24))
    area((SX + 1.6, -2.0, 4.7), (SX - 0.05, -0.3, 3.9), 60, 1.5, (0.7, 0.8, 1.0)); area((SX - 1.5, 1.5, 4.4), (SX - 0.05, -0.3, 3.9), 150, 0.8, (0.6, 0.75, 1.0), 'rim')
    move((SX + 0.8, -2.0, 4.15), (SX + 0.65, -1.7, 4.1), (SX - 0.01, -0.3, 4.05), (SX - 0.01, -0.3, 3.95), lens=60, dof=(1.9, 4.0))
def train_stopped(lamps=True, n=4, cab_open=False, y=-7.0):
    rear = R.loco(y=y, lamps=lamps, cab_open=cab_open); R.coach(rear, n=n)

def W0loco(y, **k):
    return R.loco(y=y, **k)

# ---------------------------------------------------------------- shots
def x01():   # aerial: the cutting, the signal, the night (map dissolves into this)
    W.setup(WID, HEI, SPP, 0.3); W.world(clear=gang_clear, extra_bushes=HIDE_BUSHES, signal_kw=dict(green=True, ladder=True))
    move((26, -70, 46), (14, -38, 22), (-3, 30, 0), (-3, 12, 0), lens=30)

def x02():   # the signal glows green; slow push toward the head
    W.setup(WID, HEI, SPP, 0.2); W.world(clear=gang_clear, extra_bushes=HIDE_BUSHES, signal_kw=dict(green=True, ladder=True))
    area((SX + 3, -5, 3), (SX, 0, 3), 250, 2.0, (0.7, 0.8, 1.0))
    move((SX + 3.6, -11, 1.0), (SX + 2.4, -7.0, 1.6), (SX, 0, 3.2), (SX, 0, 3.6), lens=35)

def x04():   # the hide-out: crouched in the bushes, they watch down the line; a light appears far away
    W.setup(WID, HEI, SPP, 0.25); W.world(clear=gang_clear, extra_bushes=HIDE_BUSHES, signal_kw=dict(green=False, red=True, ladder=True))
    gang(); alive(4)
    e, _ = group_new(W0loco, y=-230)
    if ANIM:   # the light comes closer during the shot
        e.location = (0, 0, 0); e.keyframe_insert('location', frame=1); e.location = (0, 70, 0); e.keyframe_insert('location', frame=NF)
    area((-4.0, -1.5, 3.2), (-7.2, 8, 1.1), 220, 2.0, (0.55, 0.68, 1.0), 'rim')   # moonlit edge from down-line
    area((-8.0, 16, 2.6), (-7.2, 8, 1.1), 25, 3.0, (0.5, 0.6, 0.9), 'fill')
    move(g(-8.5, 14.6, 1.25), g(-8.2, 13.6, 1.15), (-3.2, -60, 0.6), (-3.0, -80, 0.7), lens=32, dof=(5.0, 4.0))

def x05():   # rail level: the headlight grows along the rails
    W.setup(WID, HEI, SPP, 0.2); W.world(clear=gang_clear, extra_bushes=HIDE_BUSHES, signal_kw=dict(green=False, red=True, ladder=True))
    W0loco(y=-120)
    move((-1.55, 8, 0.75), (-1.6, 6.5, 0.72), (-2.0, -100, 1.2), (-2.0, -100, 1.3), lens=50, dof=(3.0, 4.0))

def x10():   # close: hands pull the hoods down; the stopped train's light through the leaves
    W.setup(WID, HEI, SPP, 0.2); W.world(clear=gang_clear, extra_bushes=HIDE_BUSHES, signal_kw=dict(green=False, red=True, ladder=True))
    gang(pose=HOOD_PULL, hood=True, n=3)
    train_stopped()
    area((-3.0, -3, 2.0), (-6.9, 7, 1.3), 320, 1.0, (1.0, 0.85, 0.6), 'trainlight')
    area((-9.5, 12, 2.6), (-7.0, 7, 1.3), 160, 1.5, (0.6, 0.72, 1.0), 'rim')
    move((-4.6, 9.8, 1.3), (-5.1, 9.2, 1.3), (-6.9, 7.0, 1.25), (-6.95, 6.9, 1.3), lens=45, dof=(2.6, 2.8))

def x13():   # they rise from the bushes and face the train
    W.setup(WID, HEI, SPP, 0.2); W.world(clear=gang_clear, extra_bushes=HIDE_BUSHES, signal_kw=dict(green=False, red=True, ladder=True))
    gang(hood=True, stand=True)
    train_stopped()
    area((-9.5, 16, 3.0), (-7.2, 8, 1.4), 260, 2.0, (0.6, 0.72, 1.0), 'rim')
    move(g(-10.0, 16.8, 1.7), g(-9.5, 15.6, 1.6), (-2.5, -6, 1.6), (-2.5, -8, 1.6), lens=30)

def dbg_top():  # layout check: top view of the hide-out, flat lit
    W.setup(WID, HEI, SPP, 0.0); W.world(clear=gang_clear, extra_bushes=HIDE_BUSHES, signal_kw=dict(green=False, red=True, ladder=True))
    gang(); L = bpy.data.lights.new('t', 'SUN'); L.energy = 4; o = bpy.data.objects.new('t', L); bpy.context.scene.collection.objects.link(o)
    cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = 24; c = bpy.data.objects.new('c', cd); bpy.context.scene.collection.objects.link(c)
    c.location = (-5, 9, 40); bpy.context.scene.camera = c

def dbg_pose():
    import figs
    W.setup(WID, HEI, SPP, 0.0); w = bpy.data.worlds.new('w'); bpy.context.scene.world = w; w.node_tree.nodes['Background'].inputs[0].default_value = (0.3, 0.3, 0.3, 1)
    W.box('floor', (10, 10, 0.02), (0, 0, -0.01), W.mat('fl', (0.2, 0.2, 0.2)))
    for i, (p, rz) in enumerate(((KNEEL, 0), (KNEEL, 90), (HOOD_PULL, 0))):
        figs.figure('p%d' % i, 'red', 'dark', pose=p, loc=(i * 1.4 - 1.4, 0, -KNEEL_DROP), rotz=rz, hood=(i == 2), gloves=True)
    W.camera((5.5, -5.5, 1.4), (0, 0, 0.6), lens=40)

def dbg_loco():
    W.setup(WID, HEI, SPP, 0.0); W.sky(strength=0.6, moon=2.5); W.track(-2.0)
    rear = R.loco(y=0.0); R.coach(rear, n=1)
    W.camera((5.5, 9, 2.6), (-2, -4, 2.0), lens=30)

import interiors as I

LOCO_Y = -7.0
def cab_front(): return LOCO_Y - 1.9          # front wall of the leading cab
ZF = W.RAIL_TOP + 1.12                         # cab floor

def driver():
    os.environ['HAND_CURL'] = '0.9'
    import figs
    SEATED = {'thigh.L': ('aim', (0.08, -1, -0.12)), 'thigh.R': ('aim', (-0.08, -1, -0.12)),
              'shin.L': ('aim', (0.0, -0.15, -1)), 'shin.R': ('aim', (0.0, -0.15, -1)),
              'uarm.L': ('aim', (0.1, -0.4, -1)), 'farm.L': ('aim', (0.0, -1, 0.1)), 'hand.L': ('aim', (0.0, -1, -0.2)),
              'chest': ('rot', (1, 0, 0), 6)}
    figs.OUTFITS['driver2'] = [('male_casualsuit05', 'male_casualsuit05.mhclo', (0.025, 0.03, 0.05), 0.85, 0.15), ('shoes03', 'shoes03.mhclo', None, 0.4)]
    a = figs.figure('mills', 'white', 'driver2', pose=SEATED, loc=(-2.55, cab_front() - 1.3, ZF + 0.67 - 0.818), rotz=180)
    err = figs.reach(a, tuple(R.BRAKE['knob'] + Vector((0, 0, 0.02))), side='R', bend=0.1); figs.move_hand_to(a, tuple(R.BRAKE['knob'] + Vector((0, 0, 0.03))), 'R'); print('brake reach err', round(err, 3))
    return a

def x08():   # Mills sees red: from behind the driver, through the windscreen, the signal at danger
    W.setup(WID, HEI, SPP, 0.4); W.world(clear=gang_clear, extra_bushes=HIDE_BUSHES, signal_kw=dict(green=False, red=True, ladder=True, rstr=8.0))
    train_stopped(cab_open=True, y=LOCO_Y); a = driver()
    area((-2.0, cab_front() - 0.6, ZF + 2.3), (-2.55, cab_front() - 1.3, ZF + 1.3), 12, 0.6, (1.0, 0.3, 0.25), 'redspill')
    move((-1.85, cab_front() - 1.9, ZF + 1.86), (-1.95, cab_front() - 1.62, ZF + 1.82), (-3.9, 2.0, 3.3), (-4.2, 2.0, 3.4), lens=28, dof=(9.5, 5.6))

def x09():   # extreme close: his hand closes on the brake handle
    W.setup(WID, HEI, SPP, 0.4); W.world(clear=gang_clear, extra_bushes=HIDE_BUSHES, signal_kw=dict(green=False, red=True, ladder=True, rstr=8.0))
    train_stopped(cab_open=True, y=LOCO_Y); a = driver()
    k = R.BRAKE['knob']
    area((k.x + 0.6, k.y + 0.6, k.z + 0.5), tuple(k), 8, 0.4, (1.0, 0.75, 0.5), 'cabkey')
    area((k.x - 0.4, k.y + 1.0, k.z + 0.6), tuple(k), 6, 0.3, (1.0, 0.25, 0.2), 'redrim')
    move((k.x + 0.38, k.y + 0.32, k.z + 0.3), (k.x + 0.32, k.y + 0.27, k.z + 0.25), tuple(k), tuple(k), lens=50, dof=(0.5, 2.0))


def i06():   # inside the sorting carriage: men at the pigeonholes, letters, practical lamps; dolly along the aisle
    import figs
    W.setup(WID, HEI, SPP, 0.9); I.plain_world((0, 0, 0)); info = I.tpo_interior()
    POST = {'uarm.R': ('aim', (-0.25, -0.9, 0.35)), 'farm.R': ('aim', (-0.1, -1, 0.6)), 'hand.R': ('aim', (0, -1, 0.3)),
            'uarm.L': ('aim', (0.1, -0.5, -0.8)), 'farm.L': ('aim', (0.0, -1, 0.1)), 'head': ('rot', (1, 0, 0), -6)}
    for k, (yy, rz) in enumerate(((2.0, -90), (5.1, -90), (8.3, -90))):
        figs.figure('sorter%d' % k, 'white', 'boiler', pose=POST, loc=(-0.45, yy, 0.0), rotz=rz)
    move((0.55, -0.6, 1.55), (0.45, 1.0, 1.5), (-0.9, 6.0, 1.4), (-0.9, 7.5, 1.35), lens=24, dof=(3.2, 2.8))

def i07():   # HVP coach: sacks to the roof, one bulb
    W.setup(WID, HEI, SPP, 0.8); I.plain_world((0, 0, 0)); I.hvp_interior()
    move((0.0, 0.2, 1.45), (0.0, 1.2, 1.35), (0.0, 8.0, 1.0), (0.1, 8.0, 0.9), lens=24, dof=(5.0, 3.5))

def i11():   # Leatherslade Farm at night: one lit window, the same moonlit sky
    W.setup(WID, HEI, SPP, 0.3); W.sky(); t = W.terrain(); W.mist(0.0025)
    I.farmhouse(x=40.0, y=60.0, z0=W.bank_h(40, 60))
    W.bush_masses([(40 + random.choice((-1, 1)) * random.uniform(4, 14), 53 + random.uniform(-2, 2), random.uniform(0.8, 1.4)) for k in range(16)], name='farmhedge')
    W.bush_masses([(25 + random.uniform(-3, 3), 66 + random.uniform(-6, 6), random.uniform(2.0, 3.0)) for k in range(4)], name='farmtrees', leaves_per_m2=500)
    area((52, 42, 9), (40, 60, 3), 600, 6.0, (0.55, 0.65, 1.0), 'moonfill')
    z = W.bank_h(40, 60); move((49, 34, z + 1.7), (47.5, 37, z + 1.8), (40, 60, z + 3.2), (40, 60, z + 3.4), lens=35)

def i12():   # night at the farm: the plan spread on the kitchen table under the oil lamp
    W.setup(WID, HEI, SPP, 0.5); I.plain_world((0.0, 0.0, 0.0), 1.0); c = I.kitchen()
    for o in bpy.data.objects:
        if o.name in ('dawn', 'sunbeam'): o.data.energy *= 0.02     # night: window dark
    I.plans(c); I.bulb((0.75, 0.32, 1.12), energy=35, shade=False)
    move((0.9, -1.0, 1.55), (0.7, -0.75, 1.35), (0.15, 0.0, 0.78), (0.1, 0.05, 0.78), lens=35, dof=(1.3, 2.4))

def i14():   # the kitchen table: the board game, banknotes; slow push in
    W.setup(WID, HEI, SPP, 0.4); I.plain_world((0.02, 0.025, 0.035), 1.0); c = I.kitchen()
    I.board_game(c, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'board_tex.png'))
    move((1.6, -1.5, 1.75), (1.25, -1.1, 1.5), (0.2, 0.0, 0.8), (0.2, 0.0, 0.79), lens=30, dof=(1.9, 2.8))



globals()[SHOT]()
if ANIM:
    sc = bpy.context.scene; sc.render.filepath = OUT; sc.render.image_settings.file_format = 'PNG'; sc.render.use_persistent_data = True
    bpy.ops.render.render(animation=True); print('saved sequence', OUT)
else:
    W.render(OUT)
