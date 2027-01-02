import os
# Bring any cast member into a set, pose or walk it.
from kit import *
import gait
C=f'{ROOT}/chars'; _pl=None
BLAZER=tuple(os.environ.get('BLAZER','receptionist,detective_younger,police_chief,taxi_driver').split(','))
ORIG=tuple(os.environ.get('ORIG','receptionist,detective_younger,detective_older,constable,police_chief,pathologist,scientist,priest,taxi_driver,journalist,chambermaid').split(','))             # men who keep the head, ears, neck and white finish of their own cast file, untouched (Rajiv, Jan 1)
HEADS=tuple(os.environ.get('HEADS','').split(','))           # men who have the remodelled head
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
EV_F=int(os.environ.get('FCALM','0'))
def calm(o,it=24,even=True):
    """same head, same shape: only the small dents and streaks on the front of the face are eased out"""
    import numpy as np
    me=o.data.copy(); o.data=me; n=len(me.vertices); V=np.empty(n*3); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); E=np.empty(len(me.edges)*2,int); me.edges.foreach_get('vertices',E); E=E.reshape(-1,2); M=np.array(o.matrix_basis); W=V@M[:3,:3].T+M[:3,3]; top=W[:,2].max(); hd=W[:,2]>top-.24; cy=(W[hd,1].min()+W[hd,1].max())/2; cx=np.median(W[hd,0]); sm=lambda a,b,x: np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
    k=sm(0,.035,cy-W[:,1])*sm(.074,.056,np.abs(W[:,0]-cx))*sm(top-.255,top-.225,W[:,2]); deg=np.bincount(E.ravel(),minlength=n).clip(1)[:,None]
    for i in range(it):
        for lam in (.6,-.30):
            A=np.zeros_like(V); np.add.at(A,E[:,0],V[E[:,1]]); np.add.at(A,E[:,1],V[E[:,0]]); V=V+lam*k[:,None]*(A/deg-V)
    w2=sm(0,.030,cy-W[:,1])*sm(.080,.062,np.abs(W[:,0]-cx))*sm(top-.222,top-.196,W[:,2])*sm(top-.030,top-.055,W[:,2]); Q=V@M[:3,:3].T+M[:3,3]; ids=np.where(w2>.01)[0] if even else []; ref=np.where((cy-Q[:,1]>.012)&(Q[:,2]>top-.235))[0]; new=Q[:,1].copy(); s_=.0125
    for i in ids:
        dx,dz=Q[ref,0]-Q[i,0],Q[ref,2]-Q[i,2]; e=np.sqrt(np.exp(-(dx*dx+dz*dz)/(2*s_*s_))); g=e>.02
        if g.sum()<14: continue
        A=np.stack([np.ones(g.sum()),dx[g],dz[g],dx[g]**2,dx[g]*dz[g],dz[g]**2],1)*np.array([1,1e2,1e2,1e4,1e4,1e4]); c=np.linalg.lstsq(A*e[g][:,None],Q[ref,1][g]*e[g],rcond=None)[0]; new[i]=Q[i,1]+w2[i]*(c[0]-Q[i,1])
    Q[:,1]=new; V=(Q-M[:3,3])@np.linalg.inv(M[:3,:3]).T
    me.vertices.foreach_set('co',V.ravel()); me.update(); print('CALM',o.name,n,round(float(k.sum())))
def satin(a):
    """the December white, satin instead of gloss: shape untouched, no hot streaks that draw a brow or a mouth"""
    for o in a.children_recursive:
        if o.type!='MESH': continue
        for m in o.data.materials:
            if not m or not m.node_tree: continue
            n=next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
            if m.name.startswith('Mannequin gloss') and n: n.inputs['Roughness'].default_value=.56; n.inputs['Coat Weight'].default_value=.10; n.inputs['Coat Roughness'].default_value=.45; n.inputs['Specular IOR Level'].default_value=.35
            if m.name.startswith('shirt_white') and n and not m.get('cool'):
                m['cool']=1; c=n.inputs['Base Color']
                if not c.is_linked: c.default_value=(.66,.74,.84,1); continue
                k=c.links[0].from_socket; x=m.node_tree.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; x.inputs[7].default_value=(.90,1.02,1.18,1); m.node_tree.links.new(k,x.inputs[6]); m.node_tree.links.new(x.outputs[2],c)
def actor(name,loc=(0,0,0),rz=0,tag=None):
    """rz: 0 faces -y. returns the armature (its children are the clothes)"""
    with bpy.data.libraries.load(f'{C}/{name}.blend',link=False) as (a,b): b.objects=[n for n in a.objects if n not in('Floor','Wall') and not n.startswith('Turntable')]; 
    obs=[o for o in b.objects if o and o.type in('MESH','ARMATURE','CURVES','EMPTY')]; arm=next(o for o in obs if o.type=='ARMATURE')
    for o in obs:
        if o is arm or o.parent is not None or any(m.type=='ARMATURE' for m in o.modifiers): link(o)
        if o.type=='MESH': o.hide_render=False
        for m in o.modifiers:
            if m.type=='SUBSURF': m.render_levels=min(m.render_levels,int(os.environ.get('ACTSUB',2)))
    arm.hide_render=True; base=arm.location.z; arm.location=(loc[0],loc[1],loc[2]+base); arm.rotation_euler=(0,0,math.radians(rz)); arm['base']=base; arm.name=tag or name
    if arm.animation_data: arm.animation_data_clear()
    global _pl
    try: _pl.name
    except Exception: _pl=flat('plaster',(.50,.475,.445),.58,noise=.10,nscale=70,bump=.10,spec=.4)
    for o in obs:
        if name in ORIG: break
        if o.type=='MESH' and any(k in o.name for k in('Head and neck','Hand L','Hand R')) and not any('lov' in m.name.lower() for m in o.data.materials if m):
            for i in range(len(o.data.materials)): o.data.materials[i]=_pl
    for o in obs:
        if o.type=='MESH' and 'Head and neck' in o.name and name not in ORIG: head_mesh(o,name); calm(o,EV_F if name in('father',) else 48,even=name!='father')          # the father keeps the face Rajiv liked
    if name in ORIG and os.environ.get('EVEN','1')=='1':
        import faceeven; [faceeven.rigid(faceeven.even(o),ease=name!='receptionist') for o in obs if o.type=='MESH' and 'Head and neck' in o.name]
    satin(arm)
    for p in arm.pose.bones: p.rotation_mode='XYZ'
    for o in obs:                                                  # stockings must stay inside the boots
        if o.type=='MESH' and 'socks' in o.name.lower():
            top=max((v.co.z for q in obs if q.type=='MESH' and q.name.startswith('Shoe') for v in q.data.vertices),default=0)-.025
            for sg in (1,-1):
                vs=[v for v in o.data.vertices if v.co.x*sg>0 and v.co.z<top]
                for v in vs:
                    k=min(1,(top-v.co.z)/.03)*.30; nb=[w.co for w in vs if abs(w.co.z-v.co.z)<.012]; cx=sum(c.x for c in nb)/len(nb); cy=sum(c.y for c in nb)/len(nb); v.co.x+=(cx-v.co.x)*k; v.co.y+=(cy-v.co.y)*k
    if name in HEADS:
        import head; [head.swap(arm,o) for o in obs if o.type=='MESH' and 'Head and neck' in o.name]; [o.data.materials.__setitem__(i,head.satin()) for o in obs if o.type=='MESH' and o.name.startswith(('Hand L','Hand R')) for i in range(len(o.data.materials)) if o.data.materials[i]==_pl]
    if os.environ.get('TAILOR','1')=='1':
        import tailor,drape,necktie
        if name in ORIG: arm['longneck']=1                          # the neck of the cast file stays in view above the collar
        if name=='detective_younger': arm['wool']=(.020,.026,.042)   # his navy suit
        if name=='police_chief': arm['wool']=(.010,.012,.020); arm['tunic']=1
        tailor.press(arm)
        if name in BLAZER: import blazer; blazer.refit(arm)
        elif not name.startswith('isdal'): tailor.pad(arm)
        if tailor.refit(arm): drape.inner(arm); (name in BLAZER) and (blazer.shirtfill(arm),name in ORIG and blazer.neckfit(arm))                     # crisp collar, flat lapels, smooth chest
        necktie.tie(arm); arm['tie_done']=1                        # woven tie, small folded knot
    if name in('detective_older','constable') and os.environ.get('SLOPE','1')=='1':
        import blazer,tailor; J_=next((o for o in arm.children if o.type=='MESH' and o.name.startswith(('Overcoat','Winter coat')) and not o.hide_render),None); bpy.context.view_layer.update(); J_ and blazer.coatslope(arm,J_,0,x1=.235 if name=='detective_older' else .250)
    if arm.get('longneck') and name not in BLAZER: import blazer; bpy.context.view_layer.update(); blazer.finish(arm)      # shirt collar closed on the neck, tucked under the coat
    if name=='chambermaid': import blazer; bpy.context.view_layer.update(); blazer.slope(arm)
    import hands; hands.hands(arm,dict(curl=18),dict(curl=22))      # relaxed fingers, never spread
    return arm
def slim(arm,k=.86,shoulder=.93):
    """jacket sleeves closer to the arm, so they don't puff when the elbows bend"""
    A=arm.matrix_world
    for o in arm.children:
        if o.type!='MESH' or not any(t in o.name.lower() for t in ('jacket','coat','dress','tunic','uniform','shirt','jumper')) or len(o.data.vertices)<3000: continue
        o.data=o.data.copy(); nm={g.index:g.name for g in o.vertex_groups}; M=o.matrix_basis; Mi=M.inverted(); B={n:(arm.data.bones[n].head_local.copy(),arm.data.bones[n].tail_local.copy()) for n in ('uarm.L','farm.L','uarm.R','farm.R')}
        for v in o.data.vertices:
            w=[(nm.get(g.group,''),g.weight) for g in v.groups]; s=sum(q for n,q in w if n[:4] in('uarm','farm'))
            if s<.25: continue
            n=max((x for x in w if x[0] in B),key=lambda x:x[1])[0]; a,b=B[n]; p=M@v.co; d=(b-a).normalized(); c=a+d*(p-a).dot(d); f=1-(1-k)*min(1,max(0,(s-.25)/.6)); v.co=Mi@(c+(p-c)*f)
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
def turn(arm,side,finger,palm):
    """sets the way a hand points and which way its palm faces, in the world"""
    s=1 if side=='R' else -1; F=Vector(finger).normalized(); P=Vector(palm); P=(P-F*P.dot(F)).normalized(); X=P*s; Z=-F; Y=Z.cross(X); M=Matrix((X,Y,Z)).transposed()
    r=link(bpy.data.objects.new(f'{arm.name}_turn{side}',None)); r.rotation_mode='QUATERNION'; r.rotation_quaternion=(M@arm.data.bones['hand.'+side].matrix_local.to_3x3()).to_quaternion(); k=arm.pose.bones['hand.'+side].constraints.new('COPY_ROTATION'); k.target=r; return r

def _handmesh(arm,side):
    o=next(q for q in arm.children if q.type=='MESH' and (q.name.split('.')[0].endswith('Hand '+side) or q.name.split('.')[0]==('Hand left' if side=='L' else 'Hand right'))); ss=[(m,m.show_viewport) for m in o.modifiers if m.type=='SUBSURF']
    for m,_ in ss: m.show_viewport=False
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); dg.update(); ev=o.evaluated_get(dg); me=ev.to_mesh(); V=[ev.matrix_world@v.co for v in me.vertices]; ev.to_mesh_clear()
    for m,v in ss: m.show_viewport=v
    return o,V
def rest(arm,side,target,z,tries=3):
    """lets the hand come down until it lies on the surface at height z. target: what reach() returned"""
    for _ in range(tries): o,V=_handmesh(arm,side); d=z+.0006-min(v.z for v in V); target.location.z+=d; bpy.context.view_layer.update()
    print('REST',arm.name,side,round(d,4))
def hold(arm,side,target,point,tries=4,into=.5):
    """moves the hand until the hollow between its curled fingers and its palm lies on this point"""
    import hands as Hn,numpy as np
    for _ in range(tries):
        o,V=_handmesh(arm,side); R=np.array(o['rest0']).reshape(-1,3); E=np.empty(len(o.data.edges)*2,int); o.data.edges.foreach_get('vertices',E); th,F=Hn._parts(R,E.reshape(-1,2),next(k for k in Hn._c if k.startswith(o.name)) if any(k.startswith(o.name) for k in Hn._c) else o.name+str(len(R)))
        tips=[]; roots=[]
        for m,zs in F: i=np.where(m)[0]; i=i[np.argsort(R[i,2])]; tips+=[V[k] for k in i[:12]]; roots+=[V[k] for k in i[-12:]]
        c=(sum(tips,Vector())/len(tips)).lerp(sum(roots,Vector())/len(roots),into); d=Vector(point)-c; target.location+=d; bpy.context.view_layer.update()
    print('HOLD',arm.name,side,round(d.length,4))

def pinch(arm,side):
    """the point between the thumb and first finger tips"""
    import hands as Hn,numpy as np
    o,V=_handmesh(arm,side); R=np.array(o['rest0']).reshape(-1,3); th,F=Hn._parts(R,None,next(k for k in Hn._c if k.startswith(o.name))); a=np.where(th[0])[0]; a=a[np.argsort(R[a,1])][:10]; m=F[0][0]; b=np.where(m)[0]; b=b[np.argsort(R[b,2])][:10]; return (sum((V[i] for i in a),Vector())/len(a)+sum((V[i] for i in b),Vector())/len(b))/2
