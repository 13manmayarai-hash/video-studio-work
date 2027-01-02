# Cloth for posed people: the jacket hangs on a body and is simulated from the standing pose into the final one, so shoulder and elbow fold like
# real wool instead of being bent with the bones. Results are kept in cloth/KEY_*.pc2 and played back in the shots.
import sys,os,struct; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
import numpy as np, mo
DIR=os.environ.get('CLOTHDIR',f'{ROOT}/cloth')
def _co(o,dg=None,mods=True):
    if dg is None: n=len(o.data.vertices); a=np.empty(n*3,np.float32); o.data.vertices.foreach_get('co',a); return a.reshape(-1,3)
    ev=o.evaluated_get(dg); me=ev.to_mesh(); a=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',a); ev.to_mesh_clear(); return a.reshape(-1,3).copy()
def pc2(path,A,start=1):
    A=np.asarray(A,np.float32)
    with open(path,'wb') as f: f.write(struct.pack('<12siiffi',b'POINTCACHE2\0',1,A.shape[1],float(start),1.,A.shape[0])); f.write(A.tobytes())
def bind(P,V,T):
    """each point of a pocket, lapel or button remembers the piece of cloth it sits on"""
    from scipy.spatial import cKDTree
    c=V[T].mean(1); _,ii=cKDTree(c).query(P,k=10); best=np.full(len(P),1e9); K=np.zeros(len(P),int); BC=np.zeros((len(P),3)); H=np.zeros(len(P))
    for k in range(ii.shape[1]):
        t=T[ii[:,k]]; a,b,d=V[t[:,0]],V[t[:,1]],V[t[:,2]]; u,v=b-a,d-a; n=np.cross(u,v); nl=np.linalg.norm(n,axis=1)+1e-12; n/=nl[:,None]; w=P-a; h=(w*n).sum(1); q=w-n*h[:,None]; uu,vv,uv=(u*u).sum(1),(v*v).sum(1),(u*v).sum(1); wu,wv=(q*u).sum(1),(q*v).sum(1); D=uu*vv-uv*uv+1e-18; s=(vv*wu-uv*wv)/D; r=(uu*wv-uv*wu)/D; bc=np.stack([1-s-r,s,r],1); out=np.maximum(0,-bc.min(1))+np.maximum(0,bc.max(1)-1); e=np.abs(h)+out*.03
        m=e<best; best[m]=e[m]; K[m]=ii[m,k]; BC[m]=bc[m]; H[m]=h[m]
    return K,BC,H
def follow(B,V,T):
    K,BC,H=B; t=T[K]; a,b,d=V[t[:,0]],V[t[:,1]],V[t[:,2]]; n=np.cross(b-a,d-a); n/=np.linalg.norm(n,axis=1)[:,None]+1e-12; return a*BC[:,:1]+b*BC[:,1:2]+d*BC[:,2:]+n*H[:,None]
def tris(me): 
    me.calc_loop_triangles(); a=np.empty(len(me.loop_triangles)*3,np.int32); me.loop_triangles.foreach_get('vertices',a); return a.reshape(-1,3)
def sim(key,arm,pose,f0,f1,main,riders,colliders=('Trousers',),pre=44,settle=16,inset=.012,stiff=32.,bend=9.,pin=None,quality=11,slimk=.0,gravity=1.,shrink=0.,soft=.30,body=.03):
    """pose(f) returns a mo.Body for film frame f. main: name of the cloth object. riders: names of the pieces that sit on it."""
    os.makedirs(DIR,exist_ok=True); s=sc(); s.gravity=(0,0,-9.81*gravity); kids={o.name.split('.')[0]:o for o in arm.children if o.type=='MESH'}; J=kids[main]; start=f0-pre-settle; s.frame_start=start; s.frame_end=f1; A0=arm.matrix_world.copy(); arm.matrix_world=Matrix.Translation((0,0,0)); bpy.context.view_layer.update()
    for p in arm.pose.bones: p.rotation_mode='QUATERNION'
    # movement: standing, into the pose, settle, then the film frames
    fin=pose(f0); G1={b:fin.G[b].copy() for b in fin.n}; r1=fin.root.copy(); b0=mo.Body(arm); r0=b0.root.copy()
    for f in range(start,f1+1):
        if f<f0:
            t=min(1,(f-start)/pre); t=t*t*(3-2*t); B=mo.Body(arm); B.G={b:mo.mix(np.eye(3),G1[b],t) for b in B.n}; B.root=r0+(r1-r0)*t
            for sd,g_ in (('L',1),('R',-1)):                    # the arms swing a little out on the way, so sleeve and side never catch
                q=mo.rodr(np.array([0,-g_*math.radians(24)*math.sin(math.pi*min(1,t*1.0))**.8,0]))
                for b in ('uarm.','farm.','hand.'): B.G[b+sd]=q@B.G[b+sd]
        else: B=pose(f)
        B.apply(frame=f)
    M=J.matrix_world
    def bare(o,n,keep=('ARMATURE',)):
        c=o.copy(); c.data=o.data.copy(); c.name=n; link(c); 
        for m in list(c.modifiers):
            if m.type not in keep: c.modifiers.remove(m)
            else: m.use_deform_preserve_volume=True
        if c.data.shape_keys: c.shape_key_clear()
        return c
    cl=bare(J,'SimCloth'); n=len(cl.data.vertices); V=_co(cl); T=tris(cl.data)
    # the body under the jacket: the same cut, a little smaller, and smooth
    bd=bare(J,'SimBody'); bd.data.update(); no=np.empty(n*3,np.float32); bd.data.vertices.foreach_get('normal',no); no=no.reshape(-1,3); E=np.empty(len(bd.data.edges)*2,np.int64); bd.data.edges.foreach_get('vertices',E); E=E.reshape(-1,2); X=V-no*inset; dg=np.bincount(E.ravel(),minlength=n).clip(1)[:,None]
    for lam in (.55,-.57)*8: Q=np.zeros_like(X); np.add.at(Q,E[:,0],X[E[:,1]]); np.add.at(Q,E[:,1],X[E[:,0]]); X=X+lam*(Q/dg-X)
    bd.data.vertices.foreach_set('co',X.astype(np.float32).ravel()); bd.data.update(); C=[bd]
    for q in colliders:
        if q in kids: C.append(bare(kids[q],'Sim'+q))
    for c in C:
        m=c.modifiers.new('Collision','COLLISION'); c.collision.thickness_outer=.0025; c.collision.thickness_inner=.02; c.collision.cloth_friction=.8; c.collision.damping=.5
    g=cl.vertex_groups.new(name='simpin'); W=np.array([(M@Vector(v))[:] for v in V]); w=pin(W) if pin else np.clip((.105-np.abs(W[:,0]))/.03,0,1)*np.clip((W[:,2]-1.375)/.03,0,1)
    w=np.maximum(w,body)
    arms={}                                                     # cuffs stay at the wrist: they follow the forearm
    for sd in 'LR':
        a_,b_=np.array(arm.data.bones['farm.'+sd].head_local),np.array(arm.data.bones['farm.'+sd].tail_local); L_=b_-a_; tt=((W-a_)@L_)/(L_@L_); dd=np.linalg.norm(W-a_-tt[:,None]*L_,axis=1); w=np.maximum(w,np.maximum(np.clip((tt-.80)/.14,0,1)*.9,np.clip((tt+.9)/.5,0,1)*soft)*(dd<.095))
    for i in np.where(w>.01)[0]: g.add([int(i)],float(w[i]),'REPLACE')
    m=cl.modifiers.new('Cloth','CLOTH'); S=m.settings; S.quality=quality; S.mass=.32; S.air_damping=1.2; S.tension_stiffness=S.compression_stiffness=stiff; S.shear_stiffness=stiff*.45; S.bending_model='ANGULAR'; S.bending_stiffness=bend; S.tension_damping=S.compression_damping=8; S.shear_damping=8; S.bending_damping=.8; S.vertex_group_mass='simpin'; S.pin_stiffness=1.; S.shrink_min=shrink; K=m.collision_settings; K.use_collision=True; K.collision_quality=4; K.distance_min=.0022; K.use_self_collision=False; m.point_cache.frame_start=start; m.point_cache.frame_end=f1
    sk=bare(J,'SimSkin'); sk.hide_render=True; e0=np.linalg.norm(V[E[:,0]]-V[E[:,1]],axis=1)+1e-9
    R={q:kids[q] for q in kids if any(q.startswith(x) for x in riders)}; BD={}
    s.frame_set(start); 
    for q,o in R.items():
        Mo=np.array(M.inverted()@o.matrix_world); P=_co(o)@Mo[:3,:3].T+Mo[:3,3]; BD[q]=bind(P,V,T)
    import time; t0=time.time(); OUT=[]; RO={q:[] for q in R}
    for f in range(start,f1+1):
        s.frame_set(f); dgr=bpy.context.evaluated_depsgraph_get()
        if f>=f0:
            v=_co(cl,dgr); z=_co(sk,dgr); r=np.linalg.norm(v[E[:,0]]-v[E[:,1]],axis=1)/e0; rz=np.linalg.norm(z[E[:,0]]-z[E[:,1]],axis=1)/e0; bad=np.clip((r/np.maximum(rz,1.)-1.55)/.45,0,1); h=np.zeros(n); np.maximum.at(h,E[:,0],bad); np.maximum.at(h,E[:,1],bad)     # where the cloth has caught or torn it goes back to the tailored shape
            for _ in range(7): q=h.copy(); np.maximum.at(q,E[:,0],h[E[:,1]]*.985); np.maximum.at(q,E[:,1],h[E[:,0]]*.985); h=q
            for _ in range(14): q=np.zeros(n); np.add.at(q,E[:,0],h[E[:,1]]); np.add.at(q,E[:,1],h[E[:,0]]); h=.5*h+.5*q/dg[:,0]
            v=v+(z-v)*h[:,None]; print('MENDED',f,round(float((h>.5).mean()),3)) if f in(f0,f1) else None
            for lam in (.5,-.52,.5,-.52,.5,-.52): Q=np.zeros_like(v); np.add.at(Q,E[:,0],v[E[:,1]]); np.add.at(Q,E[:,1],v[E[:,0]]); v=v+lam*(Q/dg-v)
            OUT.append(v)
            for q,o in R.items(): Mi=np.array(o.matrix_world.inverted()@M); p=follow(BD[q],v,T); RO[q].append(p@Mi[:3,:3].T+Mi[:3,3])
    print('CLOTH',key,main,n,'verts',f1-start,'frames',round(time.time()-t0),'s'); pc2(f'{DIR}/{key}_{main}.pc2',OUT,f0)
    for q in R: pc2(f'{DIR}/{key}_{q}.pc2',RO[q],f0)
    for c in [cl,sk]+C: bpy.data.objects.remove(c,do_unlink=True)
    arm.matrix_world=A0; [p.keyframe_delete('location') for p in []]; return OUT
def inner(arm):
    """what lies under a jacket stays under it: shoulders' plaster goes, the neck narrows inside the collar, the shirt is trimmed"""
    arm['inner']=1; n=1; zn=arm.data.bones['neck'].head_local.z
    for o in arm.children:                                       # nor the plaster of the shoulders
        if o.type=='MESH' and 'Head and neck' in o.name and n:
            import bmesh; o.data=o.data.copy(); bm=bmesh.new(); bm.from_mesh(o.data); Mw=arm.matrix_world.inverted()@o.matrix_world; top=max((Mw@v.co).z for v in bm.verts); bmesh.ops.delete(bm,geom=[v for v in bm.verts if (Mw@v.co).z<top-.285 and math.hypot((Mw@v.co).x,((Mw@v.co).y-.06))>.068],context='VERTS')
            for v in bm.verts:                                     # the neck narrows inside the shirt collar
                q=Mw@v.co; x,y=q.x,q.y-.062; r=math.hypot(x,y); b_=max(0,min(1,(y+.03)/.06)); m=.066-.020*max(0,min(1,(zn-.052+.040*b_-q.z)/.045))
                if q.z<zn-(.012 if arm.get('longneck') else 0) and r>m: v.co=Mw.inverted()@Vector((x*m/r,.062+y*m/r,q.z))
            if arm.get('longneck'):                                # the slim part of the cast file's own neck goes on down into the collar, it no longer widens into the shoulders above it
                L_=[Mw@v.co for v in bm.verts]; th=[(math.degrees(math.atan2(abs(q.x),-(q.y-.055))),math.hypot(q.x,q.y-.055)) for q in L_ if top-.212<q.z<top-.188]; Aq=list(range(0,181,15)); Rq=[max([r for a_,r in th if abs(a_-q)<14] or [.060]) for q in Aq]
                for v in bm.verts:
                    q=Mw@v.co; x,y=q.x,q.y-.055; r=math.hypot(x,y); m=float(np.interp(math.degrees(math.atan2(abs(x),-y)),Aq,Rq))+.0012+max(0,top-.212-q.z)*.10
                    if q.z<top-.200 and r>m: k_=min(1,max(0,(top-.200-q.z)/.014)); r2=r+(m-r)*k_; v.co=Mw.inverted()@Vector((x*r2/r,.055+y*r2/r,q.z))
                print('LONGNECK thin radius',[round(q,3) for q in Rq])
            sc=next((w for w in arm.children if w.type=='MESH' and w.name.startswith('Shirt collar')),None)
            if sc:                                                 # and stays inside it all round, so the collar shows unbroken from the tie to the nape
                import tailor; C=tailor.co(arm,sc); cy=C[:,1].mean(); ca=np.degrees(np.arctan2(C[:,0],-(C[:,1]-cy))); cr=np.hypot(C[:,0],C[:,1]-cy); tab=[]
                for a_ in range(-180,180,6): k_=np.abs((ca-a_+180)%360-180)<8; zt=np.percentile(C[k_][:,2],98); t_=k_&(C[:,2]>zt-.012); tab.append((zt,np.percentile(cr[t_],15)))
                tab=np.array(tab+tab[:1]); tab=(np.vstack([tab[-4:-1],tab,tab[1:4]])); tab=np.stack([np.convolve(tab[:,q_],np.ones(5)/5,'same') for q_ in(0,1)],1)[3:-3]; A_=np.arange(-180,181,6); mv=0
                for v in bm.verts:
                    q=Mw@v.co; x,y=q.x,q.y-cy; r=math.hypot(x,y); an=math.degrees(math.atan2(x,-y)); zt=np.interp(an,A_,tab[:,0]); m=np.interp(an,A_,tab[:,1])-.0035+max(0,q.z-zt)*.55
                    if r>m and q.z<zt+.05 and abs(an)>20 and not arm.get('longneck'): mv=max(mv,r-m); v.co=Mw.inverted()@Vector((x*m/r,cy+y*m/r,q.z))
                print('NECK inside collar, most mm',round(mv*1000,1))
            bm.to_mesh(o.data); bm.free()
            if sc:                                                 # buttoned up: the collar closes on the neck all round, a finger's width of nothing nowhere
                X=tailor.co(arm,o); xa=np.degrees(np.arctan2(X[:,0],-(X[:,1]-cy))); xr=np.hypot(X[:,0],X[:,1]-cy); ab=np.abs(ca); dl=[]; top=[]; bot=[]
                for q_ in range(0,181,6):
                    k_=np.abs(ab-max(q_,14))<8; zt=C[k_][:,2].max(); t_=k_&(C[:,2]>zt-.007); m_=(np.abs(np.abs(xa)-q_)<8)&(np.abs(X[:,2]-zt)<.006); dl.append(max(-.013 if arm.get('longneck') else -.001,np.percentile(cr[t_],8)-(xr[m_].max()+.0022)) if m_.any() else 0); top.append(zt); bot.append(C[k_][:,2].min())
                sm_=lambda u_:np.convolve(np.pad(u_,3,mode='reflect'),np.ones(5)/5,'same')[3:-3]; dl,top,bot=[sm_(np.array(u_)) for u_ in(dl,top,bot)]; Q_=np.arange(0,181,6); D_=np.interp(ab,Q_,dl); T_=np.interp(ab,Q_,top); B_=np.interp(ab,Q_,bot); w_=np.clip((C[:,2]-B_)/(T_-B_),0,1); w_=.55+.45*w_; sc.data=sc.data.copy(); Mi=sc.matrix_world.inverted()@arm.matrix_world
                for v,p_,r_,d_ in zip(sc.data.vertices,C,cr,D_*w_): v.co=Mi@Vector((p_[0]*(r_-d_)/r_,cy+(p_[1]-cy)*(r_-d_)/r_,p_[2]))
                sc.data.update(); print('COLLAR closed by mm',np.round(dl*1000,1)[::5])
    for o in arm.children:                                       # the shirt lies under the jacket, never through it
        if o.type=='MESH' and o.name.startswith(('Shirt','White collar')) and n:
            o.data=o.data.copy(); import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); Mw=arm.matrix_world.inverted()@o.matrix_world; cut=[v for v in bm.verts if abs((Mw@v.co).x)>.088 or (abs((Mw@v.co).x)>.066 and (Mw@v.co).z<zn-.05)]; bmesh.ops.delete(bm,geom=cut,context='VERTS'); bm.to_mesh(o.data); bm.free()
def padded(p,o,arm,key):
    """the stored cloth with the jacket's new shoulders, turned with the arm as it hangs in this pose"""
    at=o.data.attributes.get('shd')
    if at is None: return p
    n=len(o.data.vertices); D=np.empty(n*3,np.float32); at.data.foreach_get('vector',D); D=D.reshape(-1,3); raw=open(p,'rb').read(); hd=raw[:32]; X=np.frombuffer(raw[32:],'<f4').reshape(-1,n,3).copy(); bpy.context.view_layer.update(); A=np.zeros((n,3,3)); S=np.zeros(n); nm={g.index:g.name for g in o.vertex_groups}; R={b.name:np.array((b.matrix@b.bone.matrix_local.inverted()).to_3x3()) for b in arm.pose.bones}
    for v in o.data.vertices:
        if abs(D[v.index]).max()<1e-5: continue
        for g in v.groups:
            k=nm[g.group]
            if k in R: A[v.index]+=g.weight*R[k]; S[v.index]+=g.weight
    M=np.array((o.matrix_world.inverted()@arm.matrix_world).to_3x3()); d=np.einsum('nij,nj->ni',A/np.maximum(S,1e-6)[:,None,None],D)@M.T; X+=d[None].astype(np.float32); q=f'/tmp/pad_{os.getpid()}_{key}_{o.name.split(".")[0].replace(" ","_")}.pc2'; open(q,'wb').write(hd+X.astype('<f4').tobytes()); print('PADDED',key,len(X)); return q
def wear(key,arm,f0=1):
    """plays the stored cloth on the person in a shot"""
    n=0
    for o in arm.children:
        p=f'{DIR}/{key}_{o.name.split(".")[0]}.pc2'
        if o.type!='MESH' or not os.path.exists(p): continue
        cut='sim' in o.vertex_groups                              # tailored parts (collar, lapels, chest) keep their cut: the folds come in only where the group 'sim' says
        for m in list(o.modifiers):
            if m.type=='ARMATURE' and not cut: o.modifiers.remove(m)
        p=padded(p,o,arm,key); m=o.modifiers.new('Cloth','MESH_CACHE'); m.cache_format='PC2'; m.filepath=p; m.frame_start=f0; m.interpolation='LINEAR'; m.deform_mode='OVERWRITE'
        if cut: m.vertex_group='sim'
        with bpy.context.temp_override(object=o,active_object=o): bpy.ops.object.modifier_move_to_index(modifier='Cloth',index=1 if cut else 0)
        if 'ease' in o.vertex_groups:                              # where tailored cloth meets folding cloth, no puckers
            e=o.modifiers.new('Ease','SMOOTH'); e.factor=.5; e.iterations=34; e.vertex_group='ease'
            with bpy.context.temp_override(object=o,active_object=o): bpy.ops.object.modifier_move_to_index(modifier='Ease',index=2 if cut else 1)
        n+=1
    if n and not arm.get('inner'): inner(arm)
    print('WEAR',key,n); return n
JACKET=('Collar and lapels','Front band','Breast pocket','Pocket flap','Button')
