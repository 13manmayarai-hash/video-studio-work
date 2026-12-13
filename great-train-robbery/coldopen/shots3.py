"""v3 cold open shots. Every exterior is built by world3.world() with the same arguments -> one consistent place.
usage: python shots3.py SHOT out.png W H SPP [t]   (t = 0..1 position along the shot's camera move; default 0)"""
import sys, os, math, random
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector, Euler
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

EXT_EXPO = 1.0                  # v4b: one exposure for every exterior (continuity); +0.7 stop after "night scenes too dark"
ANIM = T < 0                     # T=-1: render the whole move as an image sequence (FRAMES env, default 100)
NF = int(os.environ.get('FRAMES', '100'))

def move(a, b, ta, tb, lens=35, dof=None, lens_b=None, span=(0.0, 1.0)):
    """camera that travels a->b while looking ta->tb (slow push / drift); placed at the shot's T, or keyframed when ANIM"""
    if not ANIM:
        t = ease(T); return W.camera(lerp(a, b, t), lerp(ta, tb, t), lens=lens if lens_b is None else lens + (lens_b - lens) * t, dof=dof)
    c = W.camera(a, ta, lens=lens, dof=dof); sc = bpy.context.scene; sc.frame_start, sc.frame_end = 1, NF
    fa, fb = max(1, round(1 + (NF - 1) * span[0])), round(1 + (NF - 1) * span[1])   # span: the move happens between these fractions, held either side
    for f, p, q in ((fa, a, ta), (fb, b, tb)):
        c.location = p; c.rotation_euler = (Vector(q) - Vector(p)).to_track_quat('-Z', 'Y').to_euler()
        c.keyframe_insert('location', frame=f); c.keyframe_insert('rotation_euler', frame=f)
        if lens_b is not None:
            c.data.lens = lens if f == fa else lens_b; c.data.keyframe_insert('lens', frame=f)
        if dof is not None and c.data.dof.use_dof:   # v4b: focus rides the move (same subject, nearer camera) so a push-in stays sharp
            c.data.dof.focus_distance = dof[0] * (Vector(p) - Vector(q)).length / (Vector(a) - Vector(ta)).length
            c.data.dof.keyframe_insert('focus_distance', frame=f)
    return c

def alive(seed=1):
    """ANIM only: small breathing / weight shifts on every figure so nobody is frozen"""
    if not ANIM: return
    random.seed(seed)
    for o in bpy.data.objects:
        if o.type != 'ARMATURE' or (o.animation_data and o.animation_data.action): continue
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

def roll_hoods(k=0.38):
    """v4: every balaclava rolled up on the crown like a beanie (only the face shows red)"""
    from mathutils import Matrix
    for h in [o for o in bpy.data.objects if o.name.endswith('_hood')]:
        mw = h.matrix_world.copy(); top = mw.translation + mw.to_3x3() @ Vector((0, 0, 0.135)) if False else mw.translation + Vector((0, 0, 0.135))
        h.matrix_world = Matrix.Translation(top) @ Matrix.Diagonal((1.05, 1.05, k, 1.0)) @ Matrix.Translation(-top) @ mw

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
    a = figs.figure('robber', 'red', 'dark', gloves=gloves, loc=(SX - 0.55, -0.12, 2.42), rotz=90,
                    pose={'uarm.L': ('aim', (0.25, -0.3, -1)), 'farm.L': ('aim', (0.1, -0.8, -0.4)), 'head': ('rot', (1, 0, 0), -10)})
    print('reach error m', round(figs.reach(a, GREEN_LAMP), 3))
    return a

def x03a():  # the red figure on the signal platform reaches for the green lamp
    W.setup(WID, HEI, SPP, EXT_EXPO); W.world(clear=gang_clear, extra_bushes=HIDE_BUSHES, signal_kw=dict(green=True, ladder=True))
    robber_on_platform()
    area((SX + 2.5, -3.4, 5.1), (SX - 0.4, -0.2, 3.5), 220, 1.5, (0.7, 0.8, 1.0)); area((SX - 2.9, 1.8, 4.1), (SX - 0.4, -0.2, 3.5), 600, 0.8, (0.6, 0.75, 1.0), 'rim')
    move((SX + 2.0, -4.6, 3.1), (SX + 1.6, -3.9, 3.3), (SX - 0.25, -0.15, 3.55), (SX - 0.25, -0.15, 3.75), lens=40, dof=(5.0, 4.0))

def x03b():  # close: the glove goes over the green; the red below is still dark (the battery comes in x03c)
    W.setup(WID, HEI, SPP, EXT_EXPO); W.world(clear=gang_clear, extra_bushes=HIDE_BUSHES, signal_kw=dict(green=True, red=False, gstr=1.5))
    import figs; a = robber_on_platform(gloves=True); figs.move_hand_to(a, (SX - 0.02, -0.56, 4.15))
    # the glove hung over the green lens (leather, slumped), the green leaking only round its edge
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=24, ring_count=12, location=(SX + 0.005, -0.475, 4.215))
    gl = bpy.context.object; gl.name = 'coverglove'; gl.scale = (0.105, 0.022, 0.118); gl.rotation_euler = (0, math.radians(12), 0)
    for p_ in gl.data.polygons: p_.use_smooth = True
    gl.data.materials.append(W0.mat('leatherglove', (0.025, 0.018, 0.014), 0.45, bump=0.3))
    gs = bpy.data.objects.get('sig_green')
    if gs: gs.data.energy *= 0.15
    area((SX + 1.6, -2.0, 4.7), (SX - 0.05, -0.3, 3.9), 60, 1.5, (0.7, 0.8, 1.0)); area((SX - 1.5, 1.5, 4.4), (SX - 0.05, -0.3, 3.9), 150, 0.8, (0.6, 0.75, 1.0), 'rim')
    move((SX + 1.0, -2.6, 3.9), (SX + 0.85, -2.25, 3.88), (SX - 0.05, -0.35, 3.95), (SX - 0.05, -0.35, 3.9), lens=50, dof=(2.5, 4.0))   # glove over the green, the red burning below it
def x03c():  # v4: on the platform, a gloved hand snaps a crocodile clip onto the lantern battery - and the red comes on above
    W.setup(WID, HEI, SPP, EXT_EXPO); W.world(clear=gang_clear, extra_bushes=HIDE_BUSHES, signal_kw=dict(green=True, red=True, gstr=1.5, rstr=5.0))
    import figs, interiors as I2
    bz = 2.42
    lean = {**KNEEL, 'spine': ('rot', (1, 0, 0), 38), 'chest': ('rot', (1, 0, 0), 28), 'head': ('rot', (1, 0, 0), -30)}
    a = figs.figure('robber', 'red', 'dark', gloves=True, pose=lean, loc=(SX - 0.72, -0.08, bz - KNEEL_DROP), rotz=90)   # kneeling on the platform, bent over the battery
    figs.reach(a, (SX - 0.3, -0.22, bz + 0.06), side='R', bend=0.3); hp = figs.hand_pos(a, 'R')   # where his hand naturally comes down
    before = set(bpy.data.objects); tips = I2.battery_rig((0.0, 0.0, bz), side=1)
    dx, dy = hp.x - tips[0][0], hp.y - tips[0][1]           # slide the whole kit so the red clip is under his fingers
    for o in set(bpy.data.objects) - before: o.location.x += dx; o.location.y += dy
    tips = [(t[0] + dx, t[1] + dy, t[2]) for t in tips]; bx, by = dx, dy
    print('clip under hand: hand z', round(hp.z - bz, 3))
    red_m = [m for m in bpy.data.materials if m.name.startswith('lamp_red')]; red_l = bpy.data.objects['sig_red'].data; e0 = red_l.energy
    def red(on, f=None):
        red_l.energy = e0 * on
        for m in red_m:
            b = m.node_tree.nodes['Principled BSDF']; b.inputs['Emission Strength'].default_value = 5.0 * on
            if f: b.inputs['Emission Strength'].keyframe_insert('default_value', frame=f)
        if f: red_l.keyframe_insert('energy', frame=f)
    if ANIM:
        for f, on in ((1, 0.0), (int(NF * 0.55), 0.0), (int(NF * 0.6), 1.0), (NF, 1.0)): red(on, f)
    else:
        red(1.0 if T > 0.55 else 0.0)
    area((SX + 1.6, -1.8, 3.6), (bx, by, bz + 0.1), 70, 1.2, (0.6, 0.72, 1.0), 'moonkey')
    if ANIM:   # v4b: the action. His hand comes in from above and presses the clip home (IK target), then settles; he breathes
        alive(3)
        bpy.context.view_layer.update(); hb = a.pose.bones['hand.R']
        tg = bpy.data.objects.new('cliphand', None); bpy.context.scene.collection.objects.link(tg)
        hm = a.matrix_world @ hb.matrix; hm.translation = a.matrix_world @ hb.tail; tg.matrix_world = hm; home = tg.location.copy()
        ik = hb.constraints.new('IK'); ik.target = tg; ik.chain_count = 3; ik.use_rotation = True
        for f, off in ((1, (0.05, -0.03, 0.09)), (8, (0.04, -0.02, 0.07)), (15, (0.0, 0.0, 0.012)), (17, (0.0, 0.0, -0.006)), (20, (0, 0, 0)), (NF, (0, 0, 0.004))):
            tg.location = home + Vector(off); tg.keyframe_insert('location', frame=f)
    tgt = Vector((bx + 0.08, by + 0.08, bz + 0.06))
    move((SX - 0.95, -1.45, 2.95), (SX - 0.85, -1.85, 3.05), tuple(tgt), (SX, -0.45, 3.45), lens=45, dof=(1.3, 2.4), span=(0.2, 0.52)); handheld()   # v4b anim: hold on the clip, tilt, land on the dark lamp before it lights at 0.55. tilt up from the clip to the red aspect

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
    move((SX + 3.2, -10, 1.4), (SX + 2.2, -6.5, 1.9), (SX - 0.3, 0, 2.6), (SX + 0.35, 0, 3.45), lens=40)   # v4b anim: end aim follows the head so frame 100 keeps it in

def x04():   # the hide-out: nine men crouched on the embankment slope, eyes at rail level; far down the line the lamps of the train appear
    W.setup(WID, HEI, SPP, EXT_EXPO); W.world(clear=gang_clear, extra_bushes=HIDE_BUSHES, signal_kw=dict(green=False, red=True, ladder=True))
    hide_cover(); gang(hood=True); roll_hoods(); alive(4)
    e, _ = group_new(W0loco, y=-150)
    if ANIM:   # the lamps come closer during the shot
        e.location = (0, 0, 0); e.keyframe_insert('location', frame=1); e.location = (0, 70, 0); e.keyframe_insert('location', frame=NF)
    area((SX + 0.6, -0.6, 3.6), (-2.0, -5.0, 0.6), 35, 0.4, (1.0, 0.12, 0.08), 'redpool')   # the red aspect spills on the rails
    area((-13.0, -2.0, 4.5), (-6.5, 10, 0.0), 160, 3.0, (0.55, 0.68, 1.0), 'rim')   # moonlit edge from the field side, down-line
    area((-8.0, 20, 1.6), (-7.2, 10, -0.2), 10, 3.0, (0.5, 0.6, 0.9), 'fill')
    move((-4.45, 20.5, 1.05), (-4.55, 19.3, 1.0), (-3.0, -40, 0.65), (-3.1, -40, 0.6), lens=32, dof=(10.0, 5.6))

def x05():   # rail level: the headlight grows along the rails
    W.setup(WID, HEI, SPP, EXT_EXPO); W.world(clear=gang_clear, extra_bushes=HIDE_BUSHES, signal_kw=dict(green=False, red=True, ladder=True))
    W0loco(y=-120)
    move((-1.55, 8, 0.75), (-1.6, 6.5, 0.72), (-2.0, -100, 1.2), (-2.0, -100, 1.3), lens=50, dof=(3.0, 4.0))

def arm_to(a, target, side, out, fwd, elbow=(0.09, 0.22, -0.2)):
    """two-bone placement: elbow pushed out/forward/down from the shoulder, forearm to the target. Returns hand error (m)."""
    import figs; MQ = figs.MQ
    bpy.context.view_layer.update()
    pu, pf = a.pose.bones['uarm.' + side], a.pose.bones['farm.' + side]
    sh = a.matrix_world @ pu.head; L1, L2 = pu.length, pf.length
    tgt = Vector(target); best = None
    for k in range(40):   # slide the elbow along its preferred direction until the forearm length fits
        d = (out * elbow[0] + fwd * elbow[1] + Vector((0, 0, elbow[2]))).normalized()
        E = sh + d * L1; err = abs((tgt - E).length - L2)
        if best is None or err < best[0]: best = (err, E)
        elbow = (elbow[0], elbow[1], elbow[2] + 0.03)
    E = best[1]; inv = a.matrix_world.inverted().to_3x3()
    MQ.pose(a, {'uarm.' + side: ('aim', tuple(inv @ (E - sh))), 'farm.' + side: ('aim', tuple(inv @ (tgt - E))), 'hand.' + side: ('aim', tuple(inv @ (Vector((0, 0, -0.7)) - out * 0.55 + fwd * 0.25)))})   # fingers curl down over the edge
    bpy.context.view_layer.update()
    import figs; return (figs.hand_pos(a, side) - tgt).length

def x10():   # v4 close: one man, crouched at the crest; the balaclava rolled on his crown is pulled down over his face
    W.setup(WID, HEI, SPP, EXT_EXPO); W.world(clear=gang_clear, extra_bushes=HIDE_BUSHES, signal_kw=dict(green=False, red=True, ladder=True))
    random.seed(3); a = gang(pose=KNEEL, hood=True, n=3)[2]
    train_stopped()
    bpy.context.view_layer.update(); pb = a.pose.bones['head']; head = a.matrix_world @ (pb.head + (pb.tail - pb.head) * 0.45)
    f = Vector((math.sin(math.radians(40)), -math.cos(math.radians(40)), 0)); side = Vector((f.y, -f.x, 0))   # side = his right
    h = bpy.data.objects['g2_hood']; from mathutils import Matrix; mw = h.matrix_world.copy()
    top = mw.translation + Vector((0, 0, 0.135)); full = 2 * 0.135
    def state(s):   # s = 1: rolled up on the crown (face bare); s = 0: pulled fully down
        k = 1.0 - 0.62 * s
        h.matrix_world = Matrix.Translation(top) @ Matrix.Diagonal((1.0 + 0.08 * s, 1.0 + 0.08 * s, k, 1.0)) @ Matrix.Translation(-top) @ mw
        edge = top - Vector((0, 0, full * k - 0.02))
        e = [arm_to(a, tuple(edge + side * sg * 0.105 + f * 0.01), sd, side * sg, f) for sd, sg in (('R', 1), ('L', -1))]
        return e
    if ANIM:
        for fr, s_ in ((1, 1.0), (int(NF * 0.2), 1.0), (int(NF * 0.35), 0.8), (int(NF * 0.5), 0.45), (int(NF * 0.65), 0.1), (int(NF * 0.72), 0.0), (NF, 0.0)):
            state(s_); bpy.context.view_layer.update()
            for prop in ('location', 'rotation_euler', 'scale'): h.keyframe_insert(prop, frame=fr)
            for bn in ('uarm.R', 'farm.R', 'hand.R', 'uarm.L', 'farm.L', 'hand.L'):
                pbn = a.pose.bones[bn]; pbn.keyframe_insert('rotation_quaternion', frame=fr) if pbn.rotation_mode == 'QUATERNION' else pbn.keyframe_insert('rotation_euler', frame=fr)
    else:
        print('hand err', [round(x, 3) for x in state(1.0 - ease(min(1.0, max(0.0, (T - 0.2) / 0.52))))])
    area((-3.0, -3, 2.4), tuple(head), 120, 1.0, (1.0, 0.8, 0.55), 'trainlight')           # the stopped train's lamps, down-line
    area(tuple(head + Vector((-1.6, 1.2, 1.2))), tuple(head), 40, 1.2, (0.55, 0.68, 1.0), 'rim')   # moon from behind
    area(tuple(head + f * 1.2 + side * 0.6 + Vector((0, 0, 0.3))), tuple(head), 3, 1.0, (0.6, 0.7, 1.0), 'fill')
    cam = head + f * 1.25 + side * 0.3 + Vector((0, 0, 0.0))
    move(tuple(cam), tuple(cam - f * 0.12), tuple(head - Vector((0, 0, 0.06))), tuple(head - Vector((0, 0, 0.05))), lens=50, dof=(1.25, 2.4))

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

def driver(curl=0.9):
    os.environ['HAND_CURL'] = str(curl)
    import figs
    SEATED = {'thigh.L': ('aim', (0.08, -1, -0.12)), 'thigh.R': ('aim', (-0.08, -1, -0.12)),
              'shin.L': ('aim', (0.0, -0.15, -1)), 'shin.R': ('aim', (0.0, -0.15, -1)),
              'uarm.L': ('aim', (0.1, -0.4, -1)), 'farm.L': ('aim', (0.0, -1, 0.1)), 'hand.L': ('aim', (0.0, -1, -0.2)),
              'chest': ('rot', (1, 0, 0), 6)}
    figs.OUTFITS['driver2'] = [('male_casualsuit05', 'male_casualsuit05.mhclo', (0.025, 0.03, 0.05), 0.85, 0.15), ('shoes03', 'shoes03.mhclo', None, 0.4)]
    a = figs.figure('mills', 'white', 'driver2', pose=SEATED, loc=(-2.55, cab_front() - 1.3, ZF + 0.67 - 0.818), rotz=180, cap=True)
    err = figs.reach(a, tuple(R.BRAKE['knob'] + Vector((0, 0, 0.02))), side='R', bend=0.1); figs.move_hand_to(a, tuple(R.BRAKE['knob'] + Vector((0, 0, 0.03))), 'R'); print('brake reach err', round(err, 3))
    return a

def cab_ride(dist=25.0):
    """ANIM: everything new since the mark (train, driver, cab lights, camera) rides one empty forward, decelerating"""
    if not ANIM: return
    e = bpy.data.objects.new('ride', None); bpy.context.scene.collection.objects.link(e)
    for o in bpy.data.objects:
        if o is e or o.parent is not None or o.name in RIDE_SKIP: continue
        o.parent = e
    e.location = (0, -dist, 0); e.keyframe_insert('location', frame=1)
    e.location = (0, 0, 0); e.keyframe_insert('location', frame=NF)
    for fc in fcurves_of(e):
        for k in fc.keyframe_points: k.interpolation = 'SINE'; k.easing = 'EASE_OUT'

RIDE_SKIP = set()
def handheld(amp_deg=0.22, scale=14.0):
    """ANIM: a slow operator drift on the camera's aim (noise on rotation), so held frames still breathe"""
    if not ANIM: return
    c = bpy.context.scene.camera
    if not c.animation_data: c.keyframe_insert('rotation_euler', frame=1)
    for i, fc in enumerate(x for x in fcurves_of(c) if x.data_path == 'rotation_euler'):
        m = fc.modifiers.new('NOISE'); m.scale = scale; m.strength = math.radians(amp_deg) * 2; m.phase = 3.0 + 7 * i; m.blend_in = 0

def fcurves_of(o):
    """F-curves of an object's action: Blender 5 keeps them in layered actions (layers > strips > channelbags)"""
    act = o.animation_data.action
    if hasattr(act, 'fcurves'): return list(act.fcurves)
    out = []
    for ly in act.layers:
        for st in ly.strips:
            for cb in st.channelbags: out += list(cb.fcurves)
    return out
def mark_world():
    RIDE_SKIP.clear(); RIDE_SKIP.update(o.name for o in bpy.data.objects)

def x08():   # over Mills's shoulder: through the windscreen, far ahead, a red light where there should be green
    global LOCO_Y
    LOCO_Y = -40.0
    W.setup(WID, HEI, SPP, EXT_EXPO); W.world(clear=gang_clear, extra_bushes=HIDE_BUSHES, signal_kw=dict(green=False, red=True, ladder=True, rstr=10.0))
    mark_world()
    train_stopped(cab_open=True, y=LOCO_Y); a = driver()
    area((-2.0, cab_front() - 0.6, ZF + 2.3), (-2.55, cab_front() - 1.3, ZF + 1.3), 6, 0.6, (1.0, 0.3, 0.25), 'redspill')
    cl = bpy.data.objects.get('cablamp')
    if cl: cl.data.energy = 1.5                       # v4: no hotspot on the cab pillar; he sits in near-darkness
    bpy.context.view_layer.update(); pb = a.pose.bones['head']; hd = a.matrix_world @ pb.head
    area(tuple(hd + Vector((-0.3, 0.7, 0.5))), tuple(hd), 5, 0.4, (1.0, 0.25, 0.2), 'capedge')   # the signal's red picks out the cap and shoulder
    # v4: from behind his left shoulder - cap and shoulder on the right third, the far red signal through the glass on the left-centre
    cam = (hd.x + 0.36, hd.y - 0.95, hd.z + 0.4)   # over his right shoulder: cap on the left third, windscreen and the far red centre-right
    move(cam, (cam[0] + 0.01, cam[1] + 0.1, cam[2]), (SX + 1.2, 0.0, -5.4), (SX + 1.2, 0.0, -5.6), lens=24, dof=(25.0, 4.0))
    cab_ride(25.0); LOCO_Y = -7.0

def x08b():  # his face: the red comes up on it
    W.setup(WID, HEI, SPP, EXT_EXPO); W.world(clear=gang_clear, extra_bushes=HIDE_BUSHES, signal_kw=dict(green=False, red=True, ladder=True, rstr=10.0))
    train_stopped(cab_open=True, y=LOCO_Y); a = driver()
    bpy.context.view_layer.update(); pb = a.pose.bones['head']; head = a.matrix_world @ (pb.head + (pb.tail - pb.head) * 0.45)
    k = area((-2.7, cab_front() + 0.4, ZF + 1.9), tuple(head), 14, 0.5, (1.0, 0.08, 0.05), 'redface')
    area(tuple(head + Vector((0.6, -0.3, 0.25))), tuple(head), 18, 0.8, (0.6, 0.7, 1.0), 'coolrim')   # v4: cool edge on the far cheek so the white mannequin shows under the red
    area((-1.6, cab_front() - 1.6, ZF + 2.0), tuple(head), 3, 0.4, (1.0, 0.75, 0.5), 'gaugeglow')
    if ANIM:
        k.data.energy = 2; k.data.keyframe_insert('energy', frame=1); k.data.energy = 18; k.data.keyframe_insert('energy', frame=NF)
    move(tuple(head + Vector((-0.35, 0.75, -0.06))), tuple(head + Vector((-0.3, 0.68, -0.06))), tuple(head - Vector((0, 0, 0.05))), tuple(head - Vector((0, 0, 0.05))), lens=50, dof=(0.8, 2.0))

def brake_lever_to(p):
    """v4: rebuild the vacuum brake handle so its grip sits in his closed hand at p"""
    for n in ('bvarm', 'bvknob'):
        o = bpy.data.objects.get(n)
        if o: bpy.data.objects.remove(o)
    piv = R.BRAKE['pivot']; d = Vector(p) - piv
    chrome = bpy.data.materials.get('chrome'); wood = W0.mat('gripwood', (0.06, 0.035, 0.02), 0.35)
    lv = W0.box('bvlever', (0.035, d.length, 0.022), tuple((piv + Vector(p)) / 2), chrome, bevel=0.006)
    lv.rotation_euler = (0, 0, math.atan2(-d.x, d.y))
    ang = math.atan2(-d.x, d.y)
    W0.cyl('bvgrip', 0.019, 0.11, tuple(Vector(p)), wood, rot=(0, math.radians(90), ang), verts=16)   # v4: horizontal handle across the palm
    brass = W0.mat('brass', (0.6, 0.45, 0.2), 0.3)
    q = W0.cyl('bvquadrant', 0.09, 0.01, tuple(piv - Vector((0, 0, 0.035))), brass, verts=32)   # the brass quadrant plate the handle sweeps over
    q.scale = (1.0, 1.0, 1.0)

def x09():   # extreme close: his hand closes on the brake handle and pulls it round
    W.setup(WID, HEI, SPP, EXT_EXPO); W.world(clear=gang_clear, extra_bushes=HIDE_BUSHES, signal_kw=dict(green=False, red=True, ladder=True, rstr=8.0))
    train_stopped(cab_open=True, y=LOCO_Y); a = driver(curl=1.3)
    import figs
    bpy.context.view_layer.update(); pb = a.pose.bones['hand.R']
    tip = a.matrix_world @ pb.tail; hp = figs.hand_pos(a, 'R')
    gp = a.matrix_world @ (pb.head + (pb.tail - pb.head) * 1.9)   # the bone stops at the knuckles: the fingers close further out
    brake_lever_to(gp + Vector((0.0, 0.0, -0.01)))   # v4: grip in the curl of the fingers
    k = hp
    if ANIM:   # v4b: the pull. Lever + grip swing about the pivot; an IK target on the grip drags his forearm with it
        piv = Vector(R.BRAKE['pivot']); sw = bpy.data.objects.new('bvswing', None); sw.location = piv; bpy.context.scene.collection.objects.link(sw)
        tg = bpy.data.objects.new('bvhandtgt', None); bpy.context.scene.collection.objects.link(tg)
        hm = a.matrix_world @ pb.matrix; hm.translation = a.matrix_world @ pb.tail; tg.matrix_world = hm   # knuckles, with the hand's own orientation
        bpy.context.view_layer.update()
        for n in ('bvlever', 'bvgrip', 'bvhandtgt'):
            o = bpy.data.objects[n]; mw = o.matrix_world.copy(); o.parent = sw; o.matrix_world = mw
        ik = a.pose.bones['hand.R'].constraints.new('IK'); ik.target = tg; ik.chain_count = 3; ik.use_rotation = True   # hand turns with the lever
        chest = a.matrix_world @ a.pose.bones['chest'].head
        def grip_at(deg):   # where the grip would be after swinging deg about the pivot
            v = Vector(gp) - piv; v.rotate(Euler((0, 0, math.radians(deg)))); return piv + v
        sgn = 1 if (grip_at(35) - chest).length < (grip_at(-35) - chest).length else -1   # pull toward his body
        for f, deg in ((1, 0), (int(NF * 0.3), 0), (int(NF * 0.7), 38 * sgn), (NF, 40 * sgn)):
            sw.rotation_euler = (0, 0, math.radians(deg)); sw.keyframe_insert('rotation_euler', frame=f)
    area((k.x + 0.6, k.y + 0.6, k.z + 0.5), tuple(k), 8, 0.4, (1.0, 0.75, 0.5), 'cabkey')
    area((k.x - 0.4, k.y + 1.0, k.z + 0.6), tuple(k), 6, 0.3, (1.0, 0.25, 0.2), 'redrim')
    move((k.x - 0.3, k.y + 0.48, k.z + 0.42), (k.x - 0.26, k.y + 0.42, k.z + 0.38), tuple(k - Vector((0.04, 0, 0.02))), tuple(k - Vector((0.04, 0, 0.02))), lens=45, dof=(0.8, 2.4))   # wider: sleeve, hand, handle and quadrant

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
    W.setup(WID, HEI, SPP, 1.3); I.plain_world((0, 0, 0)); info = I.tpo_interior()
    sorters(); alive(7)
    move((0.25, -0.7, 1.62), (0.2, 0.6, 1.58), (-0.45, 7.0, 1.3), (-0.45, 8.2, 1.28), lens=28, dof=(3.0, 2.8)); sway()

def i06b():  # hands close-up: letters flicked into the pigeonholes
    W.setup(WID, HEI, SPP, 1.0); I.plain_world((0, 0, 0)); info = I.tpo_interior()
    import figs
    ss = sorters(3); a = ss[0]
    hole = (-0.86, 1.72, 1.47)                          # a pigeonhole at chest height in front of him
    figs.reach(a, hole, side='R', bend=0.2); hp = figs.hand_pos(a, 'R')
    paper = W0.mat('letter2', (0.78, 0.76, 0.68), 0.6)
    W0.box('inhand', (0.15, 0.002, 0.09), (hp.x - 0.06, hp.y + 0.01, hp.z + 0.01), paper, rot=(0, math.radians(-10), math.radians(90)))
    for k in range(5): W0.box('lstack', (0.16, 0.1, 0.003), (hp.x + 0.35, hp.y - 0.1, 1.02 + k * 0.004), paper, rot=(0, math.radians(-8), 0.2 * k))
    alive(8)
    move((-0.25, 2.65, 1.7), (-0.28, 2.55, 1.68), tuple(hp + Vector((0.08, 0, -0.02))), tuple(hp + Vector((0.08, 0, -0.02))), lens=40, dof=(1.0, 2.4)); sway(0.3)   # v4: back 25 cm - sleeve, hand, letter, the pigeonholes

CARRY = {'uarm.R': ('aim', (-0.2, -0.6, -0.75)), 'farm.R': ('aim', (0.1, -1, 0.25)), 'uarm.L': ('aim', (0.2, -0.6, -0.75)), 'farm.L': ('aim', (-0.1, -1, 0.25)),
         'spine': ('rot', (1, 0, 0), 8), 'head': ('rot', (1, 0, 0), 10)}
STOOP = {'spine': ('rot', (1, 0, 0), 28), 'chest': ('rot', (1, 0, 0), 20), 'uarm.R': ('aim', (-0.1, -0.5, -1)), 'farm.R': ('aim', (0, -0.4, -1)),
         'uarm.L': ('aim', (0.1, -0.5, -1)), 'farm.L': ('aim', (0, -0.4, -1)), 'head': ('rot', (1, 0, 0), 15)}
def i07():   # v4 HVP coach: sacks stacked along both sides, two GPO men loading, the bulb behind camera
    W.setup(WID, HEI, SPP, 1.4); I.plain_world((0, 0, 0)); I.hvp_interior()
    for o in list(bpy.data.objects):   # the near practical moves behind the lens: its light falls on the sacks, the bulb itself is out of frame
        if o.name.split('.')[0] in ('bulbglass', 'shade', 'bulb') and abs(o.location.y - 2.5) < 0.1:
            o.location.y = -0.4
            if o.type == 'LIGHT': o.data.energy = 220
    area((0.0, 3.6, 2.15), (0.0, 3.6, 0.0), 45, 1.6, (1.0, 0.74, 0.46), 'bounce')   # warm bounce off the low roof onto the men and the sacks
    import figs
    figs.OUTFITS['shirt'] = [('male_casualsuit02', 'male_casualsuit02.mhclo', (0.5, 0.48, 0.42), 0.8, 0.1), ('shoes03', 'shoes03.mhclo', None, 0.4)]
    hess = W.pbr('hessian_230', 2.5, tint=(0.55, 0.5, 0.42), sat=0.6); tie = W0.mat('tie', (0.12, 0.1, 0.07), 0.8)
    a = figs.figure('gpo1', 'white', 'shirt', pose=CARRY, loc=(0.15, 5.2, 0.0), rotz=15)       # carrying a sack toward the far stack
    s = I.sack('carried', 0.8, 0.21, hess, tie, None); bpy.context.view_layer.update()
    hp = (figs.hand_pos(a, 'R') + figs.hand_pos(a, 'L')) / 2; s.location = (hp.x, hp.y, hp.z - 0.05); s.rotation_euler = (0.1, 0, 0.4)
    figs.figure('gpo2', 'white', 'boiler', pose=STOOP, loc=(-0.35, 3.4, 0.0), rotz=-95)        # stooped over the left-hand stack
    alive(9)
    move((0.25, 0.3, 1.5), (0.2, 1.1, 1.45), (0.0, 7.0, 0.9), (0.05, 7.0, 0.85), lens=26, dof=(3.6, 3.0)); sway(0.4)

def i11():   # v4 Leatherslade Farm at night: push through the open field gate, up the lane to the yard - the lorry, the Land Rovers, one lit window
    W.setup(WID, HEI, SPP, 1.1); W.sky(); t = W.terrain(); W.mist(0.0025)
    fx, fy = 40.0, 60.0; z = W.bank_h(fx, fy)
    I.farmhouse(x=fx, y=fy, z0=z); I.farm_yard(fx, fy, z)
    random.seed(21)
    hedge = [(fx + sgn * random.uniform(2.6, 16), fy - 20 + random.uniform(-0.4, 0.4), random.uniform(0.7, 1.1)) for sgn in (-1, 1) for k in range(9)]
    W.bush_masses(hedge, name='farmhedge')
    trees = W.sapling_trees()
    for k in range(9):
        tx, ty = fx + random.uniform(-22, 22), fy + random.uniform(6, 16)
        W.place(random.choice(trees), (tx, ty, W.bank_h(tx, ty) - 0.1), random.uniform(0, 6.28), random.uniform(0.85, 1.15), 'farmtree')
    for k in range(4):
        tx, ty = fx + random.choice((-1, 1)) * random.uniform(14, 24), fy - random.uniform(4, 14)
        W.place(random.choice(trees), (tx, ty, W.bank_h(tx, ty) - 0.1), random.uniform(0, 6.28), random.uniform(0.8, 1.0), 'farmtree')
    area((fx + 18, fy - 30, 14), (fx, fy - 6, 2), 550, 8.0, (0.55, 0.65, 1.0), 'moonfill')
    area((fx, fy + 4, 9), (fx, fy - 8, 1.2), 350, 10.0, (0.5, 0.62, 1.0), 'moonrim')   # moon behind the house: edges on the lorry, the Land Rovers, the roofline
    area((fx - 3.2, fy - 4.5, z + 1.5), (fx - 2, fy - 9, z + 0.5), 60, 1.0, (1.0, 0.7, 0.4), 'windowspill')
    area((fx - 14, fy - 22, z + 10), (fx, fy - 3, z + 3), 1400, 10.0, (0.58, 0.68, 1.0), 'moonface')   # moonlight raking across the rendered front so the house reads   # the window's glow on the yard
    move((fx + 0.6, fy - 27, z + 1.55), (fx + 0.4, fy - 18.5, z + 1.6), (fx - 1.0, fy, z + 2.0), (fx - 1.5, fy, z + 2.3), lens=30, dof=(14.0, 5.6))

def farm_table(players_on=True):
    """v4 shared set-up for the planning shots: the kitchen at night, the survey sheet, the battery kit, lamp key, the gang round it"""
    W.setup(WID, HEI, SPP, 1.3); I.plain_world((0.004, 0.005, 0.008), 1.0); c = I.kitchen()
    I.plans(c); tips = I.battery_rig((c.x + 0.18, c.y - 0.04, c.z + 0.004))
    lamp_key(70.0)
    area((c.x - 1.2, c.y - 0.6, c.z + 1.4), tuple(c), 6, 1.5, (0.55, 0.65, 1.0), 'nightwin')   # cold spill from the window opposite the lamp
    if players_on: players(c); alive(12)
    return c, tips

def i12a():  # high over the table: the survey sheet under the lamp, hands round it
    c, _ = farm_table()
    move((c.x + 0.25, c.y - 0.95, c.z + 1.25), (c.x + 0.15, c.y - 0.75, c.z + 1.05), (c.x - 0.02, c.y + 0.02, c.z), (c.x - 0.02, c.y + 0.05, c.z), lens=32, dof=(1.3, 2.8))

def i12b():  # the red ring: the signal, the bridge, the line between (slow push onto the pencil marks)
    c, _ = farm_table(players_on=False)
    ring = Vector((c.x - 0.02, c.y + 0.10, c.z + 0.004))
    move(tuple(ring + Vector((0.12, -0.42, 0.36))), tuple(ring + Vector((0.08, -0.3, 0.27))), tuple(ring - Vector((0, 0.05, 0))), tuple(ring - Vector((0, 0.03, 0))), lens=50, dof=(0.5, 2.4))

def i12c():  # the kit: a lantern battery, two leads, crocodile clips - the whole trick on the kitchen table
    c, tips = farm_table(players_on=False)
    t = Vector(tips[0]); bat = Vector((c.x + 0.18, c.y - 0.04, c.z + 0.06))
    mid = (t + bat) / 2 + Vector((0, 0, 0.035))
    move(tuple(mid + Vector((0.42, -0.5, 0.42))), tuple(mid + Vector((0.34, -0.42, 0.36))), tuple(mid), tuple(mid + Vector((0, 0, 0.02))), lens=50, dof=(0.75, 2.8))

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
    W.setup(WID, HEI, SPP, 1.1); I.plain_world((0.004, 0.005, 0.008), 1.0); c = I.kitchen()
    here = os.path.dirname(os.path.abspath(__file__))
    I.board_game(c, os.path.join(here, 'board_tex.png')); I.bundles(c, here)
    lamp_key(60.0); players(c); alive(6)
    bpy.data.objects['oillamp'].data.shadow_soft_size = 0.03
    move((0.85, -1.15, 1.08), (0.75, -0.98, 1.04), (0.1, 0.3, 0.98), (0.1, 0.28, 0.95), lens=35, dof=(1.3, 2.2))

globals()[SHOT]()
if ANIM:
    sc = bpy.context.scene; sc.render.filepath = OUT; sc.render.image_settings.file_format = 'PNG'; sc.render.use_persistent_data = True
    sc.render.use_motion_blur = True; sc.render.motion_blur_shutter = 0.5          # v4b: 180-degree shutter, so moves don't strobe
    alive(11)                                                                     # every figure breathes (figures already keyframed are left alone)
    cam = sc.camera
    if not any(m.type == 'NOISE' for fc in (fcurves_of(cam) if cam.animation_data and cam.animation_data.action else []) for m in fc.modifiers):
        if SHOT not in ('i06', 'i06b', 'i07'): handheld(0.15)                      # carriage shots already rock with sway()
    fs = os.environ.get('FRAMESET')   # e.g. "1,50,100": test only those frames of the move
    if fs:
        for f in (int(x) for x in fs.split(',')):
            sc.frame_set(f); sc.render.filepath = '%s%04d.png' % (OUT, f); bpy.ops.render.render(write_still=True); print('saved', sc.render.filepath)
    else:
        bpy.ops.render.render(animation=True); print('saved sequence', OUT)
else:
    W.render(OUT)
