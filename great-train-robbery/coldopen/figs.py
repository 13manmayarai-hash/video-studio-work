"""Shared figure helpers for the GTR shots: v7 mannequin + MakeHuman CC0 clothing, skin tinted by group colour."""
import sys, os, math
MQDIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'mannequin')
sys.path.insert(0, os.path.abspath(MQDIR))
import numpy as np, bpy, bmesh
from mathutils import Vector, kdtree
import mannequin as MQ, mhclothes as MC

GROUP = {'red': (0.30, 0.035, 0.03), 'white': (0.42, 0.40, 0.37), 'blue': (0.03, 0.08, 0.30), 'gold': (0.36, 0.24, 0.05), 'glove': (0.035, 0.022, 0.014)}
_ready = False
def _init():
    global _ready, V_mh
    if _ready: return
    MQ.morph({**MQ.MALE, 'macrodetails/universal-male-young-maxmuscle-averageweight': 0.25})
    MQ.scale_hands(0.88); MQ.relax_hands(float(os.environ.get('HAND_CURL', '0.45')))
    V_mh = np.stack([MQ._V[:, 0], MQ._V[:, 2], -MQ._V[:, 1]], 1)
    _ready = True

ARMS_DOWN = {'uarm.L': ('aim', (0.16, 0.02, -1)), 'farm.L': ('aim', (0.07, -0.05, -1)),
             'uarm.R': ('aim', (-0.16, 0.02, -1)), 'farm.R': ('aim', (-0.07, -0.05, -1)),
             'hand.L': ('aim', (0.07, 0.0, -1)), 'hand.R': ('aim', (-0.07, 0.0, -1)),
             'thigh.L': ('aim', (0.05, 0, -1)), 'thigh.R': ('aim', (-0.05, 0, -1))}

OUTFITS = {
  # boiler suit look: work suit tinted blue
  'boiler': [('male_worksuit01', 'male_worksuit01.mhclo', (0.05, 0.09, 0.22), 0.85, 0.2), ('shoes04', 'shoes04.mhclo', None, 0.5)],
  'dark':   [('male_casualsuit05', 'male_casualsuit05.mhclo', (0.018, 0.02, 0.026), 0.9, 0.15), ('shoes04', 'shoes04.mhclo', None, 0.5)],
  'driver': [('male_worksuit01', 'male_worksuit01.mhclo', (0.03, 0.04, 0.07), 0.8, 0.2), ('shoes03', 'shoes03.mhclo', None, 0.4)],
}

def figure(name, group, outfit, pose=None, loc=(0, 0, 0), rotz=0, hood=False, gloves=False, cap=False):
    _init(); sc = bpy.context.scene
    MQ.SKIN = MQ._mat('skin_' + group, GROUP[group], rough=0.45)
    arm = MQ.build(name, {})
    body = bpy.data.objects[name]; dels = set()
    for folder, mhclo, tint, rough, *ex in OUTFITS[outfit]:
        ob, d = MC.fit(folder, mhclo, V_mh, MQ.S, body, arm, sc.collection, tint=tint, rough=rough,
                       name=f'{name}_{folder}', weave=(ex[0] if ex else 0.0))
        dels.update(d)
    kd = kdtree.KDTree(len(body.data.vertices))
    for v in body.data.vertices: kd.insert(v.co, v.index)
    kd.balance(); bi = set()
    for i in dels:
        co, j, dist = kd.find(Vector(MQ._V[i] * MQ.S))
        if dist < 1e-5: bi.add(j)
    bm = bmesh.new(); bm.from_mesh(body.data); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in bi], context='VERTS'); bm.to_mesh(body.data); bm.free()
    if gloves:  # leather gloves: faces weighted mostly to the hand bones
        gm = MQ._mat('glove', (0.035, 0.022, 0.014), rough=0.5)
        me = body.data; me.materials.append(gm); gi = len(me.materials) - 1
        hg = {body.vertex_groups[n].index for n in ('hand.L', 'hand.R') if n in body.vertex_groups}
        hv = set()
        for v in me.vertices:
            w = sum(g.weight for g in v.groups if g.group in hg)
            if w > 0.5: hv.add(v.index)
        for p in me.polygons:
            if sum(1 for i in p.vertices if i in hv) >= len(p.vertices) - 1: p.material_index = gi
    if hood:   # balaclava: dark knit shell over the head
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=48, ring_count=24)
        h = bpy.context.object; h.name = name + '_hood'
        import bmesh as _bm   # v4: eye slit at the front (-Y) so the face shows through the black wool
        bm = _bm.new(); bm.from_mesh(h.data)
        cut = [f for f in bm.faces if f.calc_center_median().y < -0.6 and 0.04 < f.calc_center_median().z < 0.24 and abs(f.calc_center_median().x) < 0.6]
        _bm.ops.delete(bm, geom=cut, context='FACES'); bm.to_mesh(h.data); bm.free()
        sol = h.modifiers.new('t', 'SOLIDIFY'); sol.thickness = 0.008
        for v in h.data.vertices: v.co.x *= 0.098; v.co.y *= 0.112; v.co.z *= 0.135
        for p in h.data.polygons: p.use_smooth = True
        hc = MQ.J['head'] + Vector((0, -0.008, 0.05)); h.location = hc
        h.data.materials.append(MQ._mat('hood', (0.01, 0.01, 0.012), rough=0.97, sheen=0.08))
        h.parent = arm; h.parent_type = 'BONE'; h.parent_bone = 'head'
        from mathutils import Matrix; h.matrix_world = Matrix.Translation(hc)
    if cap:   # v4: BR footplate cap: dark crown + shiny peak (pointing -Y, the way he faces)
        hc = MQ.J['head'] + Vector((0, 0.005, 0.085))
        cm = MQ._mat('capcloth', (0.012, 0.014, 0.022), rough=0.8); pk = MQ._mat('cappeak', (0.004, 0.004, 0.005), rough=0.15)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.112, segments=32, ring_count=16, location=hc + Vector((0, 0, 0.02))); cr = bpy.context.object; cr.name = name + '_cap'
        cr.scale = (0.95, 1.02, 0.76); cr.data.materials.append(cm)
        for p in cr.data.polygons: p.use_smooth = True
        bpy.ops.mesh.primitive_cylinder_add(radius=0.11, depth=0.008, vertices=32, location=hc + Vector((0, -0.075, -0.026))); pe = bpy.context.object
        pe.scale = (0.85, 0.55, 1.0); pe.rotation_euler = (math.radians(-12), 0, 0); pe.data.materials.append(pk)
        bpy.ops.mesh.primitive_cylinder_add(radius=0.104, depth=0.07, vertices=32, end_fill_type='NOTHING', location=hc + Vector((0, 0.0, -0.015))); bd = bpy.context.object
        bd.scale = (0.97, 1.08, 1.0); bd.data.materials.append(cm); bd.modifiers.new('s', 'SOLIDIFY').thickness = 0.006   # the cloth band between peak and crown
        for p in bd.data.polygons: p.use_smooth = True
        from mathutils import Matrix
        for o in (cr, pe, bd):
            mw = o.matrix_world.copy(); o.parent = arm; o.parent_type = 'BONE'; o.parent_bone = 'head'; o.matrix_world = mw
    MQ.pose(arm, {**ARMS_DOWN, **(pose or {})})
    arm.location = (loc[0], loc[1], loc[2] + 0.818); arm.rotation_euler = (0, 0, math.radians(rotz))
    return arm

def hand_pos(arm, side='R'):
    bpy.context.view_layer.update()
    pb = arm.pose.bones['hand.' + side]
    return arm.matrix_world @ ((pb.head + pb.tail) / 2)

def move_hand_to(arm, target, side='R'):
    """translate the whole figure so its hand lands on target"""
    d = Vector(target) - hand_pos(arm, side); arm.location += d; bpy.context.view_layer.update(); return d

def reach(arm, target, side='R', bend=0.15):
    """aim the upper arm, forearm and hand along shoulder -> target (slight elbow bend)"""
    bpy.context.view_layer.update()
    pb = arm.pose.bones['uarm.' + side]
    sh = arm.matrix_world @ pb.head
    d = (Vector(target) - sh)
    inv = arm.matrix_world.inverted().to_3x3(); da = (inv @ d).normalized()
    MQ.pose(arm, {'uarm.' + side: ('aim', tuple(da - Vector((0, 0, bend)))), 'farm.' + side: ('aim', tuple(da + Vector((0, 0, bend * 0.5)))),
                  'hand.' + side: ('aim', tuple(da))})
    bpy.context.view_layer.update()
    return (hand_pos(arm, side) - Vector(target)).length
