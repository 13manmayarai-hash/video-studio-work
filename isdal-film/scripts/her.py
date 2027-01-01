# Her figure in the wool coat with boots, tied-back hair and ribbon, from the finished character files.
from kit import *
import numpy as np
C=f'{ROOT}/chars'
def _hide(cols):
    for n in cols:
        c=bpy.data.collections.get(n)
        if c:
            for o in list(c.objects): bpy.data.objects.remove(o,do_unlink=True)
def _append(path,names):
    with bpy.data.libraries.load(path,link=False) as (a,b): b.objects=[n for n in a.objects if n in names]
    r=[o for o in b.objects if o]
    for o in r: link(o)
    return r
from mathutils import Quaternion
def open_coat():
    """opens the street walk file, strips its studio, fits boots and wig. returns root empty"""
    bpy.ops.wm.open_mainfile(filepath=f'{C}/isdal_woman_street_walk.blend')
    for o in list(sc().objects):
        if o.type in('LIGHT','CAMERA') or o.name in('Floor','Wall') or o.name.startswith('Turntable'): bpy.data.objects.remove(o,do_unlink=True)
    sk=next(o for o in sc().objects if o.type=='ARMATURE')
    for n in ('Body','Hand left','Hand right','Wrist left','Wrist right'):
        o=bpy.data.objects.get(n)
        if o: o.hide_render=True
    sc().frame_set(1); root=link(bpy.data.objects.new('Her',None)); bpy.context.view_layer.update()
    for o in list(sc().objects):
        if o.parent is None and o is not root: o.parent=root
    bo=_append(f'{C}/isdal_outfit_1_paris_saleswoman.blend',['Boots','Soles'])
    for o in bo:
        o.parent=sk; o.matrix_parent_inverse=Matrix(); o.matrix_basis=Matrix()
        for m in o.modifiers:
            if m.type=='ARMATURE': m.object=sk
    wo=_append(f'{C}/isdal_outfit_5_hotel_room_407.blend',['Wig','Wig cap','Hair ribbon bow','Hair ribbon ends'])
    sk5=next(o.parent for o in wo if o.name.startswith('Wig') and o.parent)
    # ribbon ends: take them as they hang in frame 1, bring back to the rest pose, let the head carry them
    en=next(o for o in wo if 'ends' in o.name)
    if sk5.name not in sc().objects: link(sk5)
    sk5.hide_render=True; sc().frame_set(1); bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get(); ks=en.data.shape_keys
    mods=[(m,m.show_viewport) for m in en.modifiers]
    for m,_ in mods: m.show_viewport=False
    dg.update(); ev=en.evaluated_get(dg); me=ev.to_mesh(); co=[v.co.copy() for v in me.vertices]; ev.to_mesh_clear()
    pb=sk5.pose.bones['head']; M=(pb.matrix@pb.bone.matrix_local.inverted()).inverted()
    en.shape_key_clear()
    zs=[(M@c).z for c in co]; lo,hi=min(zs),max(zs)
    for v,c in zip(en.data.vertices,co): v.co=M@c
    for g in list(en.vertex_groups): en.vertex_groups.remove(g)
    gh=en.vertex_groups.new(name='head'); gc=en.vertex_groups.new(name='chest2')
    for v in en.data.vertices:
        t=(v.co.z-lo)/(hi-lo); gh.add([v.index],.55+.45*t,'REPLACE'); gc.add([v.index],.45*(1-t),'REPLACE')
    a=en.modifiers.new('a','ARMATURE'); a.object=sk; en.modifiers.move(len(en.modifiers)-1,0)
    for m,v in mods: m.show_viewport=v
    en.parent=root
    for o in wo:
        if o.name.startswith('Wig'):
            pi=o.matrix_parent_inverse.copy(); mb=o.matrix_basis.copy(); o.parent=sk; o.parent_type='BONE'; o.parent_bone='head'; o.matrix_parent_inverse=pi; o.matrix_basis=mb
        for m in o.modifiers:
            if m.type=='ARMATURE': m.object=sk
        if o.parent is None: o.parent=root
    bpy.data.objects.remove(sk5,do_unlink=True)
    for o in list(sc().objects):
        if o.type=='ARMATURE' and o is not sk: bpy.data.objects.remove(o,do_unlink=True)
    root.location.z=.03
    return root,sk,bo,wo
def slowmo(factor,fend=600):
    """stretch time: film frame f shows clip frame 1+(f-1)*factor"""
    sc().render.frame_map_old=100; sc().render.frame_map_new=int(100/factor)

def lift(names,val=2.4,sheen=.6,tint=None):
    """raise dark cloth so its weave shows under film light"""
    done=set()
    for n in names:
        o=bpy.data.objects.get(n)
        for m in (o.data.materials if o else []):
            if not m or m.name in done: continue
            done.add(m.name); N=m.node_tree.nodes; L=m.node_tree.links; b=next(x for x in N if x.type=='BSDF_PRINCIPLED'); i=b.inputs['Base Color']
            if i.is_linked:
                f=i.links[0].from_socket; h=N.new('ShaderNodeHueSaturation'); h.inputs['Value'].default_value=val; L.new(f,h.inputs['Color']); L.new(h.outputs[0],i)
            else: i.default_value=[min(1,c*val) for c in i.default_value[:3]]+[1]
            b.inputs['Sheen Weight'].default_value=sheen; b.inputs['Sheen Roughness'].default_value=.4; b.inputs['Sheen Tint'].default_value=(*(tint or (.8,.88,1)),1)
COAT=['Coat','Collar','Lapel (wearer right)','Lapel (wearer left)','Pocket flap (right)','Pocket flap (left)','Skirt']
OUT={1:'isdal_outfit_1_paris_saleswoman',2:'isdal_outfit_2_belgian_antique_dealer',3:'isdal_outfit_3_tourist',4:'isdal_outfit_4_rainy_bergen',5:'isdal_outfit_5_hotel_room_407'}
def outfit(k,speed=.42,clip=30.):
    """opens one of her five outfits with its moving cloth. film frame 1 shows clip frame `clip`, time runs at `speed`. returns root, skeleton"""
    bpy.ops.wm.open_mainfile(filepath=f'{C}/{OUT[k]}.blend')
    for o in list(sc().objects):
        if o.type in('LIGHT','CAMERA') or o.name in('Floor','Wall','Skirting board','Dado rail','Picture rail','Runner carpet') or o.name.startswith('Turntable'): bpy.data.objects.remove(o,do_unlink=True)
    sk=next(o for o in sc().objects if o.type=='ARMATURE'); sc().frame_set(1)
    if k in(1,5) and not os.environ.get('NOPUSH'): import legs; legs.hems('Dress' if k==1 else 'Dressing gown')
    return _root(sk,speed,clip)
def coat(speed=.42,clip=30.):
    """the plain wool coat with boots; returns root, skeleton"""
    root,sk,bo,wo=open_coat(); lift(COAT,2.6)
    if not os.environ.get('NOPUSH'): import legs; legs.push(sk,'coat',['Coat','Skirt'],['Boots','Legs and feet'],also=['Topstitching'])
    for o in wo:
        if 'bow' in o.name: o.scale=(1,1,1)
        if 'ribbon' in o.name:
            for m in o.data.materials:
                b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); i=b.inputs['Base Color']
                for l in list(i.links): m.node_tree.links.remove(l)
                i.default_value=(.018,.05,.15,1); b.inputs['Roughness'].default_value=.55
    for o in sc().objects:
        if o.type=='MESH' and o.name.startswith('Lapel'): m=o.modifiers.new('Press','SMOOTH'); m.factor=.5; m.iterations=40; bpy.context.view_layer.objects.active=o; o.modifiers.move(len(o.modifiers)-1,0)
    return _root(sk,speed,clip,root)
def _root(sk,speed,clip,root=None):
    if root is None:
        root=link(bpy.data.objects.new('Her',None))
        for o in list(sc().objects):
            if o.parent is None and o is not root: o.parent=root
        root.location.z=.012
    seen=set(); ids=[sk]+[o.data.shape_keys for o in family(root) if o.type=='MESH' and o.data.shape_keys]+[o for o in family(root) if o.animation_data and o is not sk]
    for i in ids:
        ad=i.animation_data
        if not ad or not ad.action or ad.action.name in seen: continue
        seen.add(ad.action.name)
        for f in fcurves(i):
            n=len(f.keyframe_points); a=[0.]*(2*n); f.keyframe_points.foreach_get('co',a); a[0::2]=[1+(x-clip)/speed for x in a[0::2]]; f.keyframe_points.foreach_set('co',a)
            for kp in f.keyframe_points: kp.interpolation='LINEAR'
            f.update()
    import cast,hands; cast.satin(root)                              # satin skin, no hot streaks, and fingers that hang relaxed, never spread
    for o in family(root):
        if o.type=='MESH' and o.name.lower().startswith('hand') and len(o.data.vertices)>1000 and not any('glove' in m.name.lower() for m in o.data.materials if m):
            try: hands.bend(o,curl=30,close=.72,thumb=16,uneven=.22)
            except Exception as e: print('HANDS',o.name,repr(e)[:120])
    finehair(root); square(root,sk)
    sc().frame_start=1; sc().frame_set(1); bpy.context.view_layer.update(); p=sk.matrix_world@sk.pose.bones['hips'].head; root['y0']=p.y; root['x0']=p.x; return root,sk
def square(root,sk,x1=.196):
    """her coat, dress and jacket: the shoulder runs straight down from the neck and turns tightly at the joint, never a half circle. the same small move on every frame of the moving cloth"""
    import numpy as np; ms=[o for o in family(root) if o.type=='MESH']
    if any(o.name.startswith(('Rain cape','Arms')) for o in ms) or os.environ.get('ROUND'): return
    sc().frame_set(1); bpy.context.view_layer.update(); H=lambda b: np.array(sk.matrix_world@sk.pose.bones[b].head); J={1:H('uarm.L'),-1:H('uarm.R')}; cx=(J[1][0]+J[-1][0])/2; flip=1 if J[1][0]>J[-1][0] else -1; n=0; ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
    def base(o):
        sv=[(m,m.show_viewport) for m in o.modifiers if m.type!='ARMATURE']; [setattr(m,'show_viewport',False) for m,_ in sv]; bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); ev=o.evaluated_get(dg); me=ev.to_mesh(); V=np.array([tuple(ev.matrix_world@v.co) for v in me.vertices]); ev.to_mesh_clear(); [setattr(m,'show_viewport',v) for m,v in sv]; return V
    main=next((o for o in ms if o.data.shape_keys and o.name.split('.')[0] in('Coat','Dress','Jacket','Dressing gown')),None)
    if main is None: print('SQUARE no garment'); return
    M=base(main); E={}
    for sd in(1,-1): x=(M[:,0]-cx)*sd*flip; E[sd]=float(x[np.abs(M[:,2]-J[sd][2])<.012].max())
    for o in ms:
        if o.hide_render: continue
        if o.data.shape_keys:
            V=base(o)
            if len(V)!=len(o.data.vertices): continue
            D=np.zeros_like(V)
            for sd in(1,-1):
                x=(V[:,0]-cx)*sd*flip; z=V[:,2]-J[sd][2]; x0=.128; k=(x1-x0)/(E[sd]-x0); w=ss(-.25,-.02,z); q=np.maximum(0,x-x0); D[:,0]+=np.where(x>0,-(q*(1-k)*w)*sd*flip,0); D[:,2]+=np.where(x>0,-.009*np.exp(-((x-.150)/.030)**2)*ss(-.02,.05,z),0)
            i=np.where(np.abs(D).sum(1)>2e-5)[0]
            if not len(i): continue
            L=D@np.array(o.matrix_world.inverted().to_3x3()).T; m=len(V)
            for kb in o.data.shape_keys.key_blocks: c=np.empty(m*3,np.float32); kb.data.foreach_get('co',c); c=c.reshape(-1,3)+L.astype(np.float32); kb.data.foreach_set('co',c.ravel())
            o.data.update(); n+=1
        elif o.name.startswith(('Roll-neck','Blouse','Head and neck','Head, neck')):       # what lies under the cloth there goes, so nothing shows through
            import bmesh; V=base(o); x=np.abs(V[:,0]-cx); z=V[:,2]-(J[1][2]+J[-1][2])/2; cut=(x>.105)&(z<.12)
            if len(V)==len(o.data.vertices) and cut.any():
                o.data=o.data.copy(); bm=bmesh.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.verts[j] for j in np.where(cut)[0]],context='VERTS'); bm.to_mesh(o.data); bm.free()
    sc().frame_set(1); print('SQUARE',main.name,'parts',n,'edge',{k:round(v,3) for k,v in E.items()},'->',x1)
def finehair(root):
    """her wigs had 17,000 equal thick strands, which read as one solid shell: twice as many, a third as thick, in locks of slightly different colour with uneven ends"""
    import hair,numpy as np
    for o in [o for o in family(root) if o.type=='CURVES' and o.name.split('.')[0]=='Wig']:
        c=o.data; n=len(c.curves); N=len(c.points); K=N//n
        if K*n!=N: print('HAIR uneven curves'); continue
        P=np.empty(N*3,np.float32); c.attributes['position'].data.foreach_get('vector',P); P=P.reshape(n,K,3).astype(float); S=float(np.linalg.norm(np.ptp(P.reshape(-1,3),axis=0)))/.33; r=np.random.default_rng(7); cen=P.reshape(-1,3).mean(0); Q=[]
        for j in range(3):
            p=P.copy(); rt=P[:,0]; t=np.linspace(0,1,K)[None,:,None]; lock=np.stack([hair.vnoise(rt/S,70.,11+a) for a in range(3)],1)[:,None]; big=np.stack([hair.vnoise(rt/S,26.,31+a) for a in range(3)],1)[:,None]
            out=p-cen; out/=np.linalg.norm(out,axis=2)[:,:,None]; p=p+S*((.0035*lock+.0030*big)*t**1.2+.0007*r.normal(size=(n,1,3))+out*(.0006+.0014*j*r.random((n,1,1)))*np.clip(t*4,0,1)); L=r.uniform(.90,1.02,n); x=np.linspace(0,1,K)[None]*L[:,None]*(K-1); i=np.clip(x.astype(int),0,K-2); f=(x-i)[...,None]; I=np.arange(n)[:,None]; Q.append(p[I,i]*(1-f)+p[I,i+1]*f)
        Q=np.concatenate(Q); R=S*np.full(Q.shape[:2],.000095*EV_('HAIRR',1.))*r.uniform(.75,1.3,(len(Q),1)); R*=np.where(np.linspace(0,1,K)>.85,1-(np.linspace(0,1,K)-.85)*5,1.)[None]; m=c.materials[0].copy(); h=next(x for x in m.node_tree.nodes if x.type=='BSDF_HAIR_PRINCIPLED'); h.inputs['Random Color'].default_value=.55; h.inputs['Random Roughness'].default_value=.35; h.inputs['Roughness'].default_value=.38; h.inputs['Radial Roughness'].default_value=.55; h.inputs['Melanin'].default_value*=1.12; dark=h.inputs['Melanin'].default_value>.5; h.inputs['Melanin'].default_value=max(.88,h.inputs['Melanin'].default_value) if dark else h.inputs['Melanin'].default_value; h.inputs['Melanin Redness'].default_value*=.35 if dark else 1
        if dark: h.parametrization='COLOR'; h.inputs['Color'].default_value=tuple(float(x) for x in os.environ.get('HAIRC','.018,.0128,.0098').split(','))+(1,)           # melanin glows orange with a light behind it: brown black instead
        if dark:                                                    # the cap under the strands: dark brown, not orange, when a light comes from behind
            for cp in [x for x in family(root) if x.name.startswith('Wig cap') and x.data.materials]: b_=next((x for x in cp.data.materials[0].node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None); b_ and not b_.inputs['Base Color'].is_linked and b_.inputs['Base Color'].default_value.__setitem__(slice(0,3),(.0080,.0050,.0034))
        q=hair.curves(Q,R,m,'Wig fine'); q.parent=o.parent; q.parent_type=o.parent_type; q.parent_bone=o.parent_bone; q.matrix_parent_inverse=o.matrix_parent_inverse.copy(); q.matrix_basis=o.matrix_basis.copy(); q.location=o.location
        for cl in o.users_collection:
            if q.name not in cl.objects: cl.objects.link(q)
        o.hide_render=o.hide_viewport=True; print('HAIR fine strands',len(Q),'scale',round(S,3),[m_.type for m_ in o.modifiers])
def place(root,x,y,rz=0,z=0.):
    """puts her hips at x,y in frame 1, walking towards -y turned by rz"""
    a=math.radians(rz); c,s=math.cos(a),math.sin(a); X,Y=root['x0'],root['y0']; root.rotation_euler=(0,0,a); root.location=(x-(c*X-s*Y),y-(s*X+c*Y),root.location.z+z)
def carry(sk,side='R',loc=(0,0,0),rz=0,scale=.8,which='_01_',drop=.50):
    """a case hangs upright from her closed hand: the handle runs through the hollow of the fist"""
    import hands; from stage import curve
    top=sk
    while top.parent: top=top.parent
    H={('R' if 'right' in o.name.lower() else 'L'):o for o in family(top) if o.type=='MESH' and o.name.lower().startswith('hand') and len(o.data.vertices)>1000}
    for o in H.values(): o.hide_viewport=False; o.hide_set(False); o.hide_render=False      # hands that a cape covers still hold the case
    sk['holds']=sk.get('holds','')+side
    for k,o in H.items():
        if k==side or k not in sk['holds']: hands.bend(o,**(dict(curl=165,close=.95,thumb=40) if k==side else dict(curl=24,close=.6,thumb=14)))
    for fc in fcurves(sk):                                          # the weight pulls hand and forearm into one straight line
        if fc.data_path.startswith(f'pose.bones["hand.{side}"]') and not fc.mute: fc.mute=True; sk.pose.bones[f'hand.{side}'].matrix_basis=Matrix()
    bpy.context.view_layer.update(); pb=sk.pose.bones[f'hand.{side}']; fb=sk.pose.bones[f'farm.{side}']; o=H[side]; V_=np.array(o['rest0']).reshape(-1,3); W_=sk.matrix_world@pb.matrix@pb.bone.matrix_local.inverted()@sk.matrix_world.inverted()@o.matrix_world
    zt=V_[:,2].max(); zl=np.percentile(V_[:,2],40); top=W_@Vector(V_[V_[:,2]>zt-.012].mean(0)); mid=W_@Vector(V_[abs(V_[:,2]-zl)<.006].mean(0)); dh=(mid-top).normalized(); df=(sk.matrix_world@fb.tail-sk.matrix_world@fb.head).normalized(); q_=dh.rotation_difference(df); q_=Quaternion().slerp(q_,EV_('WR',.75)); print('WRIST',side,'bend',round(math.degrees(dh.angle(df)),1),'->',round(math.degrees((q_@dh).angle(df)),1))
    M_=(sk.matrix_world.to_3x3().inverted()@q_.to_matrix()@sk.matrix_world.to_3x3()@pb.matrix.to_3x3()).to_4x4(); M_.translation=pb.matrix.translation; pb.matrix=M_; bpy.context.view_layer.update()
    bpy.context.view_layer.update(); o=H[side]; n=len(o.data.vertices); R=np.array(o['rest0']).reshape(-1,3); E=np.empty(len(o.data.edges)*2,int); o.data.edges.foreach_get('vertices',E); th,F=hands._parts(R,E.reshape(-1,2),next(k for k in hands._c if k.startswith(o.name))); ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); b=sk.pose.bones[f'hand.{side}']; M=sk.matrix_world@b.matrix@b.bone.matrix_local.inverted(); V=[M@(sk.matrix_world.inverted()@(o.matrix_world@v.co)) if 0 else None for v in ()]
    q=[]; B=b.bone.matrix_local; W=sk.matrix_world@b.matrix@B.inverted()@sk.matrix_world.inverted()@o.matrix_world                  # mesh -> world in this frame (rigid with the hand bone)
    for m,zs in F: i=np.where(m)[0]; i=i[np.argsort(R[i,2])]; q+=[W@o.data.vertices[int(k)].co for k in (*i[:12],*i[-12:])]
    c=sum(q,Vector())/len(q); print('FIST',tuple(round(x,3) for x in c)); a=link(bpy.data.objects.new('Fist',None)); a.parent=sk; a.parent_type='BONE'; a.parent_bone=b.name; bpy.context.view_layer.update(); a.matrix_world=Matrix.Translation(c)
    e=asset('vintage_suitcase',(0,0,0),0,scale,pick=which); f=link(bpy.data.objects.new('Carry',None)); g=link(bpy.data.objects.new('Case turn',None)); g.parent=f; g.rotation_euler=(0,0,math.radians(rz)); e.parent=g; [setattr(x,'hide_render',True) for x in family(e) if '_handle' in x.name]; e.location=(loc[0],loc[1],-e['dim'][2]-.030+loc[2]); lh=flat('grip',(.045,.026,.013),.6,coat=.05,noise=.2); curve([(-.064,0,-.036),(-.060,0,-.007),(-.040,0,.002),(0,0,.004),(.040,0,.002),(.060,0,-.007),(.064,0,-.036)],.0085,lh,'Case handle').parent=g; c_=f.constraints.new('COPY_LOCATION'); c_.target=a; return f
EV_=lambda k,d: type(d)(os.environ.get(k,d))
def _weld(o):
    import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); o.data.update()
def mirror_arm(sk,src='R',dst='L',f=24,out=15.):
    """both arms hang alike, a little out from the body, each with a case; taken from one moment of her walk"""
    B=('uarm','farm','hand'); K={}; sc().frame_set(f); bpy.context.view_layer.update()
    for b in B: pb=sk.pose.bones[f'{b}.{src}']; K[b]=(pb.matrix@pb.bone.matrix_local.inverted()).to_3x3()     # the bone's turn in the person's own space
    S=Matrix(((-1,0,0),(0,1,0),(0,0,1)))
    for c in fcurves(sk):
        if any(c.data_path.startswith(f'pose.bones["{b}.{d}"]') for b in B for d in (src,dst)): c.mute=True
    for d in (src,dst):
        for b in B:
            pb=sk.pose.bones[f'{b}.{d}']; R=K[b] if d==src else S@K[b]@S; sg=1 if pb.bone.head_local.x<0 else -1; R=Matrix.Rotation(math.radians(sg*out*(1. if b=='uarm' else .9 if b=='farm' else .3)),3,'Y')@R; bpy.context.view_layer.update(); h=pb.head.copy(); M=(R@pb.bone.matrix_local.to_3x3()).to_4x4(); M.translation=h; pb.matrix=M; bpy.context.view_layer.update()
    for n in ('Wrist left','Wrist right'):
        o=bpy.data.objects.get(n)
        if o: o.hide_render=o.hide_viewport=False
    sc().frame_set(1); bpy.context.view_layer.update(); wool=pbr('wool_boucle' if 0 else 'quatrefoil_jacquard_fabric',6.,(.10,.085,.07),rough=.95,bump=.3,sat=.2,key='armwool')
    for d in (src,dst):                                             # the arm goes on up under the cape in its jumper sleeve: no hand ends in the air
        e_=np.array(sk.matrix_world@sk.pose.bones['farm.'+d].head); w_=np.array(sk.matrix_world@sk.pose.bones['hand.'+d].head); t_=(w_-e_)/np.linalg.norm(w_-e_); u_=np.cross(t_,[0,1.,0]); u_/=np.linalg.norm(u_); v_=np.cross(t_,u_); L_=np.linalg.norm(w_-e_); b_=MB(); pv=None; rr_=random.Random(3)
        prof=[(-.06,.050),(.0,.049),(.06,.046),(.11,.043),(L_-.05,.0385),(L_-.012,.0365),(L_+.006,.0372),(L_+.008,.0350),(L_-.03,.0330)]; prof=[(x,r+(.0012*math.sin(k*2.3) if 1<k<5 else 0)) for k,(x,r) in enumerate(prof)]
        for k,(x,r) in enumerate(prof):
            ring=[tuple(e_+t_*x+(u_*math.cos(6.2832*j/28)*r+v_*math.sin(6.2832*j/28)*r*1.08)) for j in range(28)]
            if pv: [b_.quad([pv[j],pv[(j+1)%28],ring[(j+1)%28],ring[j]],wool,[(j/28,k*.1),((j+1)/28,k*.1),((j+1)/28,k*.1+.1),(j/28,k*.1+.1)]) for j in range(28)]
            pv=ring
        o=b_.obj('Jumper arm '+d,smooth=True); _weld(o); o.parent=sk; o.parent_type='BONE'; o.parent_bone='farm.'+d; bpy.context.view_layer.update(); o.matrix_world=Matrix.Identity(4)
        s0=np.array(sk.matrix_world@sk.pose.bones['uarm.'+d].head); t2=(e_-s0)/np.linalg.norm(e_-s0); u2=np.cross(t2,[0,1.,0]); u2/=np.linalg.norm(u2); v2=np.cross(t2,u2); b2=MB(); pv=None; L2=np.linalg.norm(e_-s0)
        for x,r in [(0,.045),(L2*.5,.052)]+[(L2+.050*math.sin(q),.050*math.cos(q)+.0005) for q in np.linspace(0,1.55,9)]:            # down to a round elbow
            ring=[tuple(s0+t2*x+(u2*math.cos(6.2832*j/28)*r+v2*math.sin(6.2832*j/28)*r)) for j in range(28)]
            if pv: [b2.quad([pv[j],pv[(j+1)%28],ring[(j+1)%28],ring[j]],wool,[(j/28,x),((j+1)/28,x),((j+1)/28,x+.05),(j/28,x+.05)]) for j in range(28)]
            pv=ring
        o=b2.obj('Jumper upper arm '+d,smooth=True); _weld(o); o.parent=sk; o.parent_type='BONE'; o.parent_bone='uarm.'+d; bpy.context.view_layer.update(); o.matrix_world=Matrix.Identity(4)
    bpy.context.view_layer.update(); print('ARMS',[[round(v,3) for v in sk.matrix_world@sk.pose.bones['hand.'+d].head] for d in (src,dst)])
