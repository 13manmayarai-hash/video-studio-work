"""v3 cold open shots. Every exterior is built by world3.world() with the same arguments -> one consistent place.
usage: python shots3.py SHOT out.png W H SPP [t]   (t = 0..1 position along the shot's camera move; default 0)"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
import world3 as W
import world as W0

SHOT, OUT = sys.argv[1], sys.argv[2]
WID, HEI, SPP = (int(a) for a in sys.argv[3:6])
T = float(sys.argv[6]) if len(sys.argv) > 6 else 0.0
SX = W.SIGX
GREEN_LAMP = (SX, -0.36, 4.22)

def lerp(a, b, t): return tuple(x + (y - x) * t for x, y in zip(a, b))
def ease(t): return t * t * (3 - 2 * t)

def g(x, y, dz):
    return (x, y, W.bank_h(x, y) + dz)

EXT_EXPO = 0.3                  # v4: one exposure for every exterior (continuity)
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
GANG = [(-5.9, 5.2, 40), (-6.7, 6.4, 34), (-6.1, 8.2, 40), (-7.1, 9.3, 30), (-6.3, 11.0, 36),
        (-7.4, 12.5, 30), (-6.2, 13.9, 38), (-7.2, 15.2, 32), (-6.5, 16.6, 36)]   # v4: nine, just below the embankment crest, heads at rail level, facing the line / down-line
def gang_clear(x, y):   # the hide-out is kept free of random planting; HIDE_BUSHES are placed by hand
    return -11.0 < x < -5.6 and 3.0 < y < 21.8
# low cover between the gang and the line, flanking masses, and a backdrop behind them
HIDE_BUSHES = [(-5.3, 4.3, 0.42), (-5.35, 6.4, 0.45), (-5.3, 8.9, 0.4), (-5.35, 11.4, 0.45), (-5.3, 13.8, 0.42), (-5.35, 16.0, 0.4),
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

def hide_cover(seed=4):
    """v4: chest-high nettles / ferns / long grass filling the hide-out around (not on) the crouched men"""
    random.seed(seed)
    nett = W.lib('nettle_plant', ['nettle_plant_tall_a_LOD1', 'nettle_plant_tall_b_LOD1', 'nettle_plant_medium_a_LOD1'])   # asset is ~0.2 m: scaled to 1-1.4 m
    fern = W.lib('fern_02', ['fern_02_a', 'fern_02_b', 'fern_02_c'])
    for k in range(260):
        x, y = random.uniform(-10.8, -5.7), random.uniform(3.2, 18.3)
        if min((x - gx) ** 2 + (y - gy) ** 2 for gx, gy, _ in GANG) < 0.55 ** 2: continue
        me = random.choice(nett) if random.random() < 0.55 else random.choice(fern)
        W.place(me, (x, y, W.bank_h(x, y) - 0.05), random.uniform(0, 6.28), random.uniform(3.6, 4.8) if me in nett else random.uniform(1.1, 1.7), 'cover')

def gang(pose=KNEEL, hood=False, n=9, stand=False):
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
    W.setup(WID, HEI, SPP, EXT_EXPO); W.world(clear=gang_clear, extra_bushes=HIDE_BUSHES, signal_kw=dict(green=True, ladder=True))
    robber_on_platform()
    area((SX + 2.5, -3.4, 5.1), (SX - 0.4, -0.2, 3.5), 220, 1.5, (0.7, 0.8, 1.0)); area((SX - 2.9, 1.8, 4.1), (SX - 0.4, -0.2, 3.5), 600, 0.8, (0.6, 0.75, 1.0), 'rim')
    move((SX + 2.0, -4.6, 3.1), (SX + 1.6, -3.9, 3.3), (SX - 0.25, -0.15, 3.55), (SX - 0.25, -0.15, 3.75), lens=40, dof=(5.0, 4.0))

def x03b():  # close: the gloved hand covers the green; the red glows below
    W.setup(WID, HEI, SPP, EXT_EXPO); W.world(clear=gang_clear, extra_bushes=HIDE_BUSHES, signal_kw=dict(green=True, red=True, gstr=1.5, rstr=5.0))
    import figs; a = robber_on_platform(gloves=True); figs.move_hand_to(a, (SX + 0.04, -0.36, 4.24))
    area((SX + 1.6, -2.0, 4.7), (SX - 0.05, -0.3, 3.9), 60, 1.5, (0.7, 0.8, 1.0)); area((SX - 1.5, 1.5, 4.4), (SX - 0.05, -0.3, 3.9), 150, 0.8, (0.6, 0.75, 1.0), 'rim')
    move((SX + 0.8, -2.0, 4.15), (SX + 0.65, -1.7, 4.1), (SX - 0.01, -0.3, 4.05), (SX - 0.01, -0.3, 3.95), lens=60, dof=(1.9, 4.0))
def train_stopped(lamps=True, n=4, cab_open=False, y=-7.0):
    rear = R.loco(y=y, lamps=lamps, cab_open=cab_open); R.coach(rear, n=n)

def W0loco(y, **k):
    return R.loco(y=y, **k)

# ---------------------------------------------------------------- shots
def x01():   # aerial: the cutting, the signal, the night (map dissolves into this)
    W.setup(WID, HEI, SPP, EXT_EXPO); W.world(clear=gang_clear, extra_bushes=HIDE_BUSHES, signal_kw=dict(green=True, ladder=True))
    move((26, -70, 46), (14, -38, 22), (-3, 30, 0), (-3, 12, 0), lens=30)

def x02():   # the signal glows green; slow push toward the head
    W.setup(WID, HEI, SPP, EXT_EXPO); W.world(clear=gang_clear, extra_bushes=HIDE_BUSHES, signal_kw=dict(green=True, ladder=True))
    area((SX + 3, -5, 3), (SX, 0, 3), 250, 2.0, (0.7, 0.8, 1.0))
    move((SX + 3.6, -11, 1.0), (SX + 2.4, -7.0, 1.6), (SX, 0, 3.2), (SX, 0, 3.6), lens=35)

def x04():   # the hide-out: nine men crouched on the embankment slope, eyes at rail level; far down the line the lamps of the train appear
    W.setup(WID, HEI, SPP, EXT_EXPO); W.world(clear=gang_clear, extra_bushes=HIDE_BUSHES, signal_kw=dict(green=False, red=True, ladder=True))
    hide_cover(); gang(); alive(4)
    e, _ = group_new(W0loco, y=-150)
    if ANIM:   # the lamps come closer during the shot
        e.location = (0, 0, 0); e.keyframe_insert('location', frame=1); e.location = (0, 70, 0); e.keyframe_insert('location', frame=NF)
    area((SX + 0.6, -0.6, 3.6), (-2.0, -5.0, 0.6), 35, 0.4, (1.0, 0.12, 0.08), 'redpool')   # the red aspect spills on the rails
    area((-4.0, -1.5, 3.2), (-7.2, 8, 0.0), 90, 2.0, (0.55, 0.68, 1.0), 'rim')   # moonlit edge from down-line
    area((-8.0, 20, 1.6), (-7.2, 10, -0.2), 25, 3.0, (0.5, 0.6, 0.9), 'fill')
    move((-4.45, 20.5, 1.05), (-4.55, 19.3, 1.0), (-3.0, -40, 0.65), (-3.1, -40, 0.6), lens=32, dof=(10.0, 5.6))

def x05():   # rail level: the headlight grows along the rails
    W.setup(WID, HEI, SPP, EXT_EXPO); W.world(clear=gang_clear, extra_bushes=HIDE_BUSHES, signal_kw=dict(green=False, red=True, ladder=True))
    W0loco(y=-120)
    move((-1.55, 8, 0.75), (-1.6, 6.5, 0.72), (-2.0, -100, 1.2), (-2.0, -100, 1.3), lens=50, dof=(3.0, 4.0))

def x10():   # close: hands pull the hoods down; the stopped train's light through the leaves
    W.setup(WID, HEI, SPP, EXT_EXPO); W.world(clear=gang_clear, extra_bushes=HIDE_BUSHES, signal_kw=dict(green=False, red=True, ladder=True))
    gang(pose=HOOD_PULL, hood=True, n=3)
    train_stopped()
    area((-3.0, -3, 2.0), (-6.9, 7, 1.3), 320, 1.0, (1.0, 0.85, 0.6), 'trainlight')
    area((-9.5, 12, 2.6), (-7.0, 7, 1.3), 160, 1.5, (0.6, 0.72, 1.0), 'rim')
    move((-4.6, 9.8, 1.3), (-5.1, 9.2, 1.3), (-6.9, 7.0, 1.25), (-6.95, 6.9, 1.3), lens=45, dof=(2.6, 2.8))

def x13():   # the train has stopped; they rise out of the bushes, every hooded head turned to the cab
    import figs
    W.setup(WID, HEI, SPP, EXT_EXPO); W.world(clear=gang_clear, extra_bushes=HIDE_BUSHES, signal_kw=dict(green=False, red=True, ladder=True))
    hide_cover()
    cab = (-2.0, LOCO_Y - 3.0)
    for i, (x, y, _) in enumerate(GANG):
        rz = math.degrees(math.atan2(cab[0] - x, -(cab[1] - y)))
        risen = i % 3 != 1                       # two in three already up, the rest still crouched, about to go
        pose = {} if risen else KNEEL
        a = figs.figure('g%d' % i, 'red', 'dark', pose=pose, loc=(x, y, W.bank_h(x, y) - (0.0 if risen else KNEEL_DROP)), rotz=rz + random.uniform(-6, 6), hood=True, gloves=True)
    alive(5)
    train_stopped()
    area((SX + 0.6, -0.6, 3.6), (-2.0, -5.0, 0.6), 35, 0.4, (1.0, 0.12, 0.08), 'redpool')
    area((-9.5, 22, 3.0), (-6.5, 10, 0.8), 160, 2.0, (0.6, 0.72, 1.0), 'rim')
    move(g(-7.7, 20.9, 0.5), g(-7.6, 20.1, 1.2), (-3.5, -4, 1.4), (-3.4, -6, 1.6), lens=30, dof=(12.0, 4.0))

def dbg_top():  # layout check: top view of the hide-out, flat lit
    W.setup(WID, HEI, SPP, EXT_EXPO); W.world(clear=gang_clear, extra_bushes=HIDE_BUSHES, signal_kw=dict(green=False, red=True, ladder=True))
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
    W.setup(WID, HEI, SPP, EXT_EXPO); W.world(clear=gang_clear, extra_bushes=HIDE_BUSHES, signal_kw=dict(green=False, red=True, ladder=True, rstr=8.0))
    train_stopped(cab_open=True, y=LOCO_Y); a = driver()
    area((-2.0, cab_front() - 0.6, ZF + 2.3), (-2.55, cab_front() - 1.3, ZF + 1.3), 12, 0.6, (1.0, 0.3, 0.25), 'redspill')
    move((-1.85, cab_front() - 1.9, ZF + 1.86), (-1.95, cab_front() - 1.62, ZF + 1.82), (-3.9, 2.0, 3.3), (-4.2, 2.0, 3.4), lens=28, dof=(9.5, 5.6))

def x09():   # extreme close: his hand closes on the brake handle
    W.setup(WID, HEI, SPP, EXT_EXPO); W.world(clear=gang_clear, extra_bushes=HIDE_BUSHES, signal_kw=dict(green=False, red=True, ladder=True, rstr=8.0))
    train_stopped(cab_open=True, y=LOCO_Y); a = driver()
    k = R.BRAKE['knob']
    area((k.x + 0.6, k.y + 0.6, k.z + 0.5), tuple(k), 8, 0.4, (1.0, 0.75, 0.5), 'cabkey')
    area((k.x - 0.4, k.y + 1.0, k.z + 0.6), tuple(k), 6, 0.3, (1.0, 0.25, 0.2), 'redrim')
    move((k.x + 0.38, k.y + 0.32, k.z + 0.3), (k.x + 0.32, k.y + 0.27, k.z + 0.25), tuple(k), tuple(k), lens=50, dof=(0.5, 2.0))


SORT_POSES = [
    {'uarm.R': ('aim', (-0.25, -0.9, 0.35)), 'farm.R': ('aim', (-0.1, -1, 0.6)), 'hand.R': ('aim', (0, -1, 0.3)), 'uarm.L': ('aim', (0.1, -0.5, -0.8)), 'farm.L': ('aim', (0.0, -1, 0.1)), 'head': ('rot', (1, 0, 0), -6)},
    {'uarm.R': ('aim', (-0.15, -0.8, -0.5)), 'farm.R': ('aim', (-0.1, -1, 0.0)), 'uarm.L': ('aim', (0.15, -0.8, -0.5)), 'farm.L': ('aim', (0.1, -1, 0.0)), 'head': ('rot', (1, 0, 0), 22), 'chest': ('rot', (1, 0, 0), 10)},
    {'uarm.R': ('aim', (-0.3, -0.6, 0.6)), 'farm.R': ('aim', (-0.1, -0.7, 0.9)), 'uarm.L': ('aim', (0.25, -0.7, -0.3)), 'farm.L': ('aim', (0.0, -1, 0.2)), 'head': ('rot', (1, 0, 0), -14)},
]
def sorters(n=7):
    import figs
    figs.OUTFITS['shirt'] = [('male_casualsuit02', 'male_casualsuit02.mhclo', (0.5, 0.48, 0.42), 0.8, 0.1), ('shoes03', 'shoes03.mhclo', None, 0.4)]
    spots = [(-0.45, 1.5, -90), (-0.5, 2.6, -95), (-0.45, 4.6, -88), (-0.5, 5.9, -92), (-0.45, 7.8, -90), (0.55, 9.1, 90), (-0.48, 10.9, -86)]
    out = []
    for k, (x, y, rz) in enumerate(spots[:n]):
        out.append(figs.figure('sorter%d' % k, 'white', 'shirt' if k % 3 else 'boiler', pose=SORT_POSES[k % 3], loc=(x, y, 0.0), rotz=rz))
    return out

def sway(amp=0.6):
    """ANIM: the carriage rocks: the camera rolls a little (the whole van moves with it)"""
    if not ANIM: return
    c = bpy.context.scene.camera
    for f in range(1, NF + 1, 6):
        bpy.context.scene.frame_set(f); c.rotation_euler.y += math.radians(amp) * math.sin(f * 0.21); c.keyframe_insert('rotation_euler', index=1, frame=f)

def i06():   # aisle dolly in the sorting carriage: frames lit by their own lamps, men sorting, open bags on the racks
    W.setup(WID, HEI, SPP, 0.9); I.plain_world((0, 0, 0)); info = I.tpo_interior()
    sorters(); alive(7)
    move((0.25, -0.7, 1.62), (0.2, 0.6, 1.58), (-0.45, 7.0, 1.3), (-0.45, 8.2, 1.28), lens=28, dof=(3.0, 2.8)); sway()

def i06b():  # hands close-up: letters flicked into the pigeonholes
    W.setup(WID, HEI, SPP, 0.6); I.plain_world((0, 0, 0)); info = I.tpo_interior()
    import figs
    ss = sorters(3); a = ss[0]
    hole = (-0.86, 1.72, 1.47)                          # a pigeonhole at chest height in front of him
    figs.reach(a, hole, side='R', bend=0.2); hp = figs.hand_pos(a, 'R')
    paper = W0.mat('letter2', (0.78, 0.76, 0.68), 0.6)
    W0.box('inhand', (0.16, 0.004, 0.095), (hp.x - 0.05, hp.y + 0.02, hp.z + 0.02), paper, rot=(0, math.radians(-10), math.radians(90)))
    for k in range(5): W0.box('lstack', (0.16, 0.1, 0.003), (hp.x + 0.35, hp.y - 0.1, 1.02 + k * 0.004), paper, rot=(0, math.radians(-8), 0.2 * k))
    alive(8)
    move((-0.5, 2.45, 1.62), (-0.52, 2.38, 1.6), tuple(hp), tuple(hp), lens=45, dof=(0.8, 2.0)); sway(0.3)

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

def lamp_key(energy=60.0):
    """the oil lamp is the only key: warm point light in its glass, flickering in ANIM"""
    L = bpy.data.lights.new('oillamp', 'POINT'); L.energy = energy; L.color = (1.0, 0.66, 0.34); L.shadow_soft_size = 0.03
    o = bpy.data.objects.new('oillamp', L); bpy.context.scene.collection.objects.link(o); o.location = (0.75, 0.32, 0.78 + 0.27)
    if ANIM:
        random.seed(3)
        for f in range(1, NF + 1, 3):
            L.energy = energy * (1 + random.uniform(-0.08, 0.08)); L.keyframe_insert('energy', frame=f)
    for o in bpy.data.objects:
        if o.name in ('dawn', 'sunbeam'): o.data.energy = 0.0    # night: no daylight left on
    for ch in bpy.data.objects:
        if ch.name.startswith('vintage_oil_lamp'): ch.visible_shadow = False   # the glass chimney/shade must not trap the flame light
    return o

def players(c, gloves=False):
    """three of the gang seated at the table, bare hands on the board (no gloves at the farm)"""
    import figs
    SEAT = {'thigh.L': ('aim', (0.08, -1, -0.12)), 'thigh.R': ('aim', (-0.08, -1, -0.12)),
            'shin.L': ('aim', (0.0, -0.15, -1)), 'shin.R': ('aim', (0.0, -0.15, -1)), 'chest': ('rot', (1, 0, 0), 14), 'head': ('rot', (1, 0, 0), 18)}
    out = []
    for i, (cx, cy, rz) in enumerate(I.CHAIRS[1:]):
        fwd = Vector((math.sin(rz), -math.cos(rz), 0))
        a = figs.figure('p%d' % i, 'red', 'dark', pose=SEAT, loc=(cx - fwd.x * 0.04, cy - fwd.y * 0.04, 0.47 - 0.818 + 0.03), rotz=math.degrees(rz))
        tgtR = c + fwd * 0.0 + Vector((random.uniform(-0.12, 0.12), random.uniform(-0.12, 0.12), 0.02)) - fwd * 0.0
        hand = Vector((cx, cy, 0.8)) + fwd * 0.42 + Vector((-fwd.y, fwd.x, 0)) * -0.12
        figs.reach(a, tuple(hand), side='R', bend=0.25)
        figs.reach(a, tuple(Vector((cx, cy, 0.8)) + fwd * 0.36 + Vector((-fwd.y, fwd.x, 0)) * 0.16), side='L', bend=0.3)
        out.append(a)
    return out

def i14():   # the board game at Leatherslade: oil lamp, three of them round the table, real money for the game
    W.setup(WID, HEI, SPP, 0.5); I.plain_world((0.004, 0.005, 0.008), 1.0); c = I.kitchen()
    here = os.path.dirname(os.path.abspath(__file__))
    I.board_game(c, os.path.join(here, 'board_tex.png')); I.bundles(c, here)
    lamp_key(60.0); players(c); alive(6)
    bpy.data.objects['oillamp'].data.shadow_soft_size = 0.03
    move((0.85, -1.15, 1.08), (0.75, -0.98, 1.04), (0.1, 0.3, 0.98), (0.1, 0.28, 0.95), lens=35, dof=(1.3, 2.2))

globals()[SHOT]()
if ANIM:
    sc = bpy.context.scene; sc.render.filepath = OUT; sc.render.image_settings.file_format = 'PNG'; sc.render.use_persistent_data = True
    bpy.ops.render.render(animation=True); print('saved sequence', OUT)
else:
    W.render(OUT)
