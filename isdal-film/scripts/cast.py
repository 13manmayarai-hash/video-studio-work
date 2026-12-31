import os
# Bring any cast member into a set, pose or walk it.
from kit import *
import gait
C=f'{ROOT}/chars'; _pl=None
def head_mesh(o,name):
    """swap in the shaped head made once by faces.py (chars/heads.blend)"""
    p=f'{C}/heads.blend'
    if not os.path.exists(p) or not os.environ.get('SHAPED'): return
    if f'head_{name}' not in bpy.data.meshes:
        with bpy.data.libraries.load(p,link=False) as (a,b): b.meshes=[n for n in a.meshes if n==f'head_{name}']
    me=bpy.data.meshes.get(f'head_{name}')
    if not me: print('no shaped head for',name); return
    m=[x for x in o.data.materials]; me=me.copy(); me.materials.clear(); [me.materials.append(x) for x in m[:1]]; o.data=me
    for q in o.modifiers:
        if q.type=='SUBSURF': q.levels=q.render_levels=1
def calm(o,it=24):
    """same head, same shape: only the small dents and streaks on the front of the face are eased out"""
    import numpy as np
    me=o.data.copy(); o.data=me; n=len(me.vertices); V=np.empty(n*3); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); E=np.empty(len(me.edges)*2,int); me.edges.foreach_get('vertices',E); E=E.reshape(-1,2); M=np.array(o.matrix_basis); W=V@M[:3,:3].T+M[:3,3]; top=W[:,2].max(); hd=W[:,2]>top-.24; cy=(W[hd,1].min()+W[hd,1].max())/2; cx=np.median(W[hd,0]); sm=lambda a,b,x: np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
    k=sm(0,.035,cy-W[:,1])*sm(.074,.056,np.abs(W[:,0]-cx))*sm(top-.255,top-.225,W[:,2]); deg=np.bincount(E.ravel(),minlength=n).clip(1)[:,None]
    for i in range(it):
        for lam in (.6,-.30):
            A=np.zeros_like(V); np.add.at(A,E[:,0],V[E[:,1]]); np.add.at(A,E[:,1],V[E[:,0]]); V=V+lam*k[:,None]*(A/deg-V)
    me.vertices.foreach_set('co',V.ravel()); me.update(); print('CALM',o.name,n,round(float(k.sum())))
def actor(name,loc=(0,0,0),rz=0,tag=None):
    """rz: 0 faces -y. returns the armature (its children are the clothes)"""
    with bpy.data.libraries.load(f'{C}/{name}.blend',link=False) as (a,b): b.objects=[n for n in a.objects if n not in('Floor','Wall') and not n.startswith('Turntable')]; 
    obs=[o for o in b.objects if o and o.type in('MESH','ARMATURE','CURVES','EMPTY')]; arm=next(o for o in obs if o.type=='ARMATURE')
    for o in obs:
        if o is arm or o.parent is not None or any(m.type=='ARMATURE' for m in o.modifiers): link(o)
        if o.type=='MESH': o.hide_render=False
        for m in o.modifiers:
            if m.type=='SUBSURF': m.render_levels=min(m.render_levels,2)
    arm.hide_render=True; base=arm.location.z; arm.location=(loc[0],loc[1],loc[2]+base); arm.rotation_euler=(0,0,math.radians(rz)); arm['base']=base; arm.name=tag or name
    if arm.animation_data: arm.animation_data_clear()
    global _pl
    try: _pl.name
    except Exception: _pl=flat('plaster',(.50,.475,.445),.58,noise=.12,nscale=70,bump=.35,spec=.4)
    for o in obs:
        if o.type=='MESH' and any(k in o.name for k in('Head and neck','Hand L','Hand R')) and not any('lov' in m.name.lower() for m in o.data.materials if m):
            for i in range(len(o.data.materials)): o.data.materials[i]=_pl
    for o in obs:
        if o.type=='MESH' and 'Head and neck' in o.name: head_mesh(o,name); calm(o)
    for p in arm.pose.bones: p.rotation_mode='XYZ'
    for o in obs:                                                  # stockings must stay inside the boots
        if o.type=='MESH' and 'socks' in o.name.lower():
            top=max((v.co.z for q in obs if q.type=='MESH' and q.name.startswith('Shoe') for v in q.data.vertices),default=0)-.025
            for sg in (1,-1):
                vs=[v for v in o.data.vertices if v.co.x*sg>0 and v.co.z<top]
                for v in vs:
                    k=min(1,(top-v.co.z)/.03)*.30; nb=[w.co for w in vs if abs(w.co.z-v.co.z)<.012]; cx=sum(c.x for c in nb)/len(nb); cy=sum(c.y for c in nb)/len(nb); v.co.x+=(cx-v.co.x)*k; v.co.y+=(cy-v.co.y)*k
    return arm
def bone(arm,b,x=0,y=0,z=0,frame=None):
    p=arm.pose.bones.get(b)
    if not p: print('no bone',b); return
    p.rotation_mode='XYZ'; p.rotation_euler=[math.radians(a) for a in (x,y,z)]
    if frame is not None: p.keyframe_insert('rotation_euler',frame=frame)
def part(arm,s): return [o for o in arm.children if s.lower() in o.name.lower()]
def breathe(arm,n,amp=.8,seed=0):
    for f in range(1,n+2,6):
        t=f/24
        for b,a in (('chest',amp*.5),('head',amp),('neck',amp*.4)):
            p=arm.pose.bones.get(b)
            if p:
                e=p.rotation_euler.copy(); k=f'_e_{b}'
                if k not in arm: arm[k]=list(e)
                e=arm[k]; p.rotation_euler=(e[0]+math.radians(a*math.sin(t*1.3+seed)),e[1]+math.radians(a*.6*math.sin(t*.9+seed*2)),e[2]+math.radians(a*1.4*math.sin(t*.55+seed*3))); p.keyframe_insert('rotation_euler',frame=f)
def reach(arm,side,target,pole=None,hand_rot=None,frame=None):
    """hand to a point with a two-bone IK; targets are empties that can be keyframed"""
    t=bpy.data.objects.new(f'{arm.name}_h{side}',None); link(t); t.location=target; p=bpy.data.objects.new(f'{arm.name}_e{side}',None); link(p)
    s=1 if side=='L' else -1; m=arm.matrix_world; p.location=pole or m@Vector((s*.55,.45,.9))
    c=arm.pose.bones[f'farm.{side}'].constraints.new('IK'); c.target=t; c.chain_count=2; c.pole_target=p; c.pole_angle=math.radians(-90 if s>0 else -90)
    if hand_rot is not None:
        r=bpy.data.objects.new(f'{arm.name}_r{side}',None); link(r); r.rotation_euler=[math.radians(a) for a in hand_rot]; k=arm.pose.bones[f'hand.{side}'].constraints.new('COPY_ROTATION'); k.target=r; t['rot']=r.name
    return t
