import sys, os, math
MQDIR='/home/user/video-studio-work/mannequin'
sys.path.insert(0, MQDIR)
import numpy as np, bpy, bmesh
from mathutils import Vector, kdtree
import mannequin as MQ, mhclothes as MC
_ready=False
def init():
    global _ready, V_mh
    if _ready: return
    MQ.morph({**MQ.MALE, 'macrodetails/universal-male-young-maxmuscle-averageweight': 0.25})
    MQ.scale_hands(0.88); MQ.relax_hands(0.45)
    V_mh = np.stack([MQ._V[:, 0], MQ._V[:, 2], -MQ._V[:, 1]], 1)
    _ready=True
def dress(name, items):
    init()
    sc=bpy.context.scene
    arm = MQ.build(name, {})
    body = bpy.data.objects[name]
    dels = set(); objs=[body]
    for folder, mhclo, tint, rough, *ex in items:
        ob, d = MC.fit(folder, mhclo, V_mh, MQ.S, body, arm, sc.collection, tint=tint, rough=rough, name=f'{name}_{folder}', weave=(ex[0] if ex else 0.0), hsv=(ex[1] if len(ex) > 1 else None), dark_tint=(ex[2] if len(ex) > 2 else None), blue_to=(ex[3] if len(ex) > 3 else None), red_to=(ex[4] if len(ex) > 4 else None))
        dels.update(d); objs.append(ob)
    kd = kdtree.KDTree(len(body.data.vertices))
    for v in body.data.vertices: kd.insert(v.co, v.index)
    kd.balance()
    bi = set()
    for i in dels:
        co, j, dist = kd.find(Vector(MQ._V[i] * MQ.S))
        if dist < 1e-5: bi.add(j)
    bm = bmesh.new(); bm.from_mesh(body.data); bm.verts.ensure_lookup_table()
    bmesh.ops.delete(bm, geom=[bm.verts[i] for i in bi], context='VERTS'); bm.to_mesh(body.data); bm.free()
    arm['parts']=[o.name for o in objs]
    return arm
ARMS_DOWN = {'uarm.L': ('aim', (0.16, 0.02, -1)), 'farm.L': ('aim', (0.07, -0.05, -1)),
             'uarm.R': ('aim', (-0.16, 0.02, -1)), 'farm.R': ('aim', (-0.07, -0.05, -1)),
             'hand.L': ('aim', (0.07, 0.0, -1)), 'hand.R': ('aim', (-0.07, 0.0, -1)),
             'thigh.L': ('aim', (0.05, 0, -1)), 'thigh.R': ('aim', (-0.05, 0, -1))}
SEATED = {'thigh.L': ('aim', (0.1, -1, -0.05)), 'thigh.R': ('aim', (-0.1, -1, -0.05)),
          'shin.L': ('aim', (0.02, 0.12, -1)), 'shin.R': ('aim', (-0.02, 0.12, -1)),
          'foot.L': ('aim', (0.05, -1, -0.3)), 'foot.R': ('aim', (-0.05, -1, -0.3))}
def bone_world(arm, bn, tail=False):
    pb=arm.pose.bones[bn]
    return arm.matrix_world @ (pb.tail if tail else pb.head)
def joint(name): return MQ.J[name]
# outfits (colour key: WHITE Malhotra, GREY bank staff/visitor, RED Nagarwala)
def malhotra(name='malhotra'):
    return dress(name, [('male_casualsuit01','male_casualsuit01.mhclo',(0.9,0.89,0.85),0.8,0.25,(0.0,0.0,3.2),None,(0.09,0.09,0.095),None),
                        ('shoes01','shoes01.mhclo',None,0.4)])
def visitor(name='visitor'):
    return dress(name, [('male_elegantsuit01','male_elegantsuit01.mhclo',None,0.8,0.35,(0.5,0.15,1.6),((0.16,0.16,0.17),0.45,0.7)),
                        ('shoes03','shoes03.mhclo',None,0.35)])
import inspect, textwrap
def grip(side='r', curl=1.0):
    """extra finger curl on one hand of the shared base mesh (call after init, before dress)."""
    init()
    src=inspect.getsource(MQ.relax_hands).replace("def relax_hands(curl=1.0):","def _g(curl=1.0):").replace("for s in 'lr':",f"for s in '{side}':")
    ns=dict(MQ.__dict__); exec(src,ns); ns['_g'](curl)
def clear_pose(arm):
    from mathutils import Matrix
    for pb in arm.pose.bones: pb.matrix_basis=Matrix.Identity(4)
    bpy.context.view_layer.update()
def hand_frame(arm, side='R'):
    """posed palm centre, along dir (wrist->knuckles), palm normal (palm side), using deformed body verts near the hand"""
    body=bpy.data.objects[arm.name] if arm.name in bpy.data.objects and bpy.data.objects[arm.name].type=='MESH' else None
    return None
FEMALE={f'macrodetails/{e}-female-young': 1/3 for e in ('african','asian','caucasian')}
def init_grip(along_f=0.72, n_off=0.36, tilt=18, r=0.17, female=False):
    """mesh with left hand relaxed and right hand wrapped round a receiver handle; returns handle in rest scene coords"""
    global _ready, V_mh
    import wrap as WR
    MQ.morph(FEMALE if female else {**MQ.MALE, 'macrodetails/universal-male-young-maxmuscle-averageweight': 0.25})
    MQ.scale_hands(0.88)
    src=inspect.getsource(MQ.relax_hands).replace("def relax_hands(curl=1.0):","def _g(curl=1.0):").replace("for s in 'lr':","for s in 'l':")
    ns=dict(MQ.__dict__); exec(src,ns); ns['_g'](0.45)
    C,axis,n=WR.handle_rest(along_f,n_off,tilt)
    rep=WR.wrap(C,axis,r=r)
    V_mh = np.stack([MQ._V[:, 0], MQ._V[:, 2], -MQ._V[:, 1]], 1)
    _ready=True
    return {'C':(C*MQ.S).tolist(),'axis':axis.tolist(),'n':n.tolist(),'r':r*MQ.S,'report':rep}

def woman(name='caller'):
    """a woman on the phone for the split screen; shown only heavily blurred, never as a likeness"""
    return dress(name, [('female_elegantsuit01','female_elegantsuit01.mhclo',(0.75,0.72,0.66),0.8,0.3,None),
                        ('shoes02','shoes02.mhclo',None,0.4)])
