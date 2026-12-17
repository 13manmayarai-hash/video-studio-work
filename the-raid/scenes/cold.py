import sys; sys.path.insert(0,'/home/user/raid/scenes')
from sets import *
A=args(); SHOT=A.get('shot','S01'); OUT=A.get('out','/home/user/raid/test/'+SHOT)
os.environ['CALL_FULL']='1'
s=reset()
if os.environ.get('RAID_GPU'):
    # render on the GPU (Kaggle): OptiX where the card has it, CUDA otherwise
    _pr=bpy.context.preferences.addons['cycles'].preferences
    for _dt in ('OPTIX','CUDA'):
        try:
            _pr.compute_device_type=_dt; _pr.get_devices()
            if any(d.type==_dt for d in _pr.devices): break
        except Exception: pass
    for d in _pr.devices: d.use=(d.type!='CPU')
    s.cycles.device='GPU'; print('GPU devices:',[(d.name,d.type,d.use) for d in _pr.devices])
s.cycles.samples=A.get('spp',16); s.render.resolution_percentage=int(A.get('res',0.5)*100)
s.view_settings.look='AgX - Medium High Contrast'
if A.get('expo') is not None: s.view_settings.exposure=A['expo']
random.seed(7)
FPS=24; UPD=[]; WALK=[]
import rlib as _RL; rlib_bone_child=_RL._bone_child
def cam_set(o, loc, look, lens=None, fstop=None, focus=None):
    o.location=loc; aim(o,look)
    if lens: o.data.lens=lens
    if fstop: o.data.dof.use_dof=True; o.data.dof.aperture_fstop=fstop
    if focus: o.data.dof.focus_distance=focus
def repose(arm, loc, rz, P):
    for pb in arm.pose.bones: pb.matrix_basis=Matrix.Identity(4)
    place(arm, loc, rz, P)
def walkers(t):
    # everyone who walks: moves along his heading and his legs keep pace with the distance.
    # Motion-capture walkers take the fast matrix-only pose (one scene refresh per frame for everyone)
    import mocap as _MCf
    cases=[]
    for w in WALK:
        d=w['v']*t; rz=math.radians(w['mdir'])
        loc=(w['x']+math.sin(rz)*d, w['y']-math.cos(rz)*d, w['z'])
        ph=w['ph']+d/w['cyc']
        if w.get('drop'): loc=(loc[0],loc[1],loc[2]-w['drop'](ph))
        P=w['pose'](ph)
        if w.get('mc'):
            P=dict(P)
            w['arm'].location=(loc[0],loc[1],loc[2]+FOOT); w['arm'].rotation_euler=(0,0,math.radians(w['rz']))
            _MCf.fast_pose(w['arm'],P)
        else:
            repose(w['arm'],loc,w['rz'],P)
            if w.get('pitch'): pose_extra(w['arm'],pitch=w['pitch'])
        if w.get('case'): cases.append(w)
    if cases:
        bpy.context.view_layer.update()
        for w in cases:
            e,hs,off,R3=w['case']
            e.matrix_world=Matrix.Translation(fist_pt(w['arm'],hs)+off)@R3.to_4x4()
def fist_pt(arm, side):
    P_=arm.pose.bones; M_=arm.matrix_world; X=side.upper()
    if 'fg31.'+X not in P_: return M_@P_['hand.'+X].tail
    pts=[M_@P_['fg31.'+X].head,M_@P_['fg32.'+X].head,M_@P_['fg33.'+X].head,M_@P_['fg33.'+X].tail]
    return sum(pts,Vector((0,0,0)))/4
def stick(obj_names, arm):
    # props that travel with a walker: parent to the armature object, keeping where they are
    bpy.context.view_layer.update()
    for n in obj_names:
        o=bpy.data.objects[n]
        if o.parent is None:
            mw=o.matrix_world.copy(); o.parent=arm; o.matrix_parent_inverse=arm.matrix_world.inverted(); o.matrix_world=mw
def recruit(i,phase=0.0,case=True,grip=None):
    cols=[(0.86,0.86,0.84),(0.62,0.72,0.82),(0.85,0.8,0.6),(0.86,0.86,0.84),(0.72,0.8,0.7),(0.82,0.7,0.72)]
    pants=[(0.16,0.15,0.14),(0.22,0.2,0.17),(0.12,0.12,0.13),(0.28,0.26,0.22)]
    return person('rec%d'%i,'shirt',top=cols[i%len(cols)],bottom=pants[(i*7)%len(pants)],grip=grip)
def singh(name='singh'):
    # main character: real face and skin; light beige safari jacket over dark brown trousers (Rajiv: dark and light combo)
    a=person(name,'safari',top=(0.62,0.52,0.36),bottom=(0.62,0.52,0.36),face='real',tone=(0.13,0.065,0.035),hair='short02')
    # richer khaki wool jacket over near-black trousers so he stands apart from the white-shirted recruits (Rajiv)
    two_tone(bpy.data.objects[name+'_male_casualsuit05'],top=tuple(A.get('sgTop',(0.42,0.33,0.19))),bottom=(0.04,0.03,0.022),z_split=A.get('zsplit',FG.MQ.J['pelvis'].z-0.03))
    # Dec 17: his face and hair come from Rajiv's reference head sheet (8 views) projected onto the head
    if not A.get('noPhotoFace'): _RL.photo_face(name,a); _RL.hair_strands(name)
    _RL.matte_cloth(bpy.data.objects[name+'_male_casualsuit05'])
    return a
def street_people(n=16,xr=(-40,30),avoid=(-20,4)):
    kinds=[('kurta',(0.9,0.88,0.8),(0.88,0.86,0.8)),('safari',(0.45,0.42,0.36),(0.45,0.42,0.36)),('saree',(0.42,0.03,0.05),None),('kurta',(0.75,0.7,0.55),(0.2,0.18,0.15)),('saree',(0.1,0.3,0.26),None),('safari',(0.62,0.58,0.48),(0.62,0.58,0.48)),('saree',(0.55,0.35,0.05),None),('kurta',(0.92,0.92,0.9),(0.92,0.92,0.9))]
    out=[]
    for i in range(n):
        k=kinds[i%len(kinds)]
        if k[0]=='kurta': a=person('ped%d'%i,'shirt',top=k[1],bottom=k[2])
        elif k[0]=='saree': a=person('ped%d'%i,'dress',top=k[1],bottom=k[1])
        else: a=person('ped%d'%i,k[0],top=k[1],bottom=k[2])
        while True:
            x=random.uniform(*xr)
            if not (avoid[0]<x<avoid[1]): break
        side=random.random()<0.75
        y=random.uniform(-3.4,-0.9) if side else random.uniform(-19,-16.6)
        rz=random.choice((90,-90))+random.uniform(-10,10)
        ph0=random.random(); kk=0.5 if k[0]=='saree' else 1.0
        place(a,(x,y,0.18),rz,walk_pose(ph0,k=kk))
        WALK.append(dict(arm=a,x=x,y=y,z=0.18,rz=rz,mdir=rz,ph=ph0,v=0.8 if k[0]=='saree' else random.uniform(1.0,1.35),cyc=1.0 if k[0]=='saree' else 1.45,pose=(lambda kk: lambda p: walk_pose(p,k=kk))(kk)))
        if k[0]=='kurta': kurta(a,k[1])
        if k[0]=='saree': saree(a,k[1])
        out.append(a)
    return out
def bus(loc,rz):
    e=sf_model('bus_indian',loc,rz=rz,length=11.0)
    # the model's windscreen comes out as a flat white panel: find it by a ray from in front and make it dark glass
    dg=mat('bus_glass',(0.02,0.025,0.03),0.04,metal=0.0)
    bpy.context.view_layer.update(); dep=bpy.context.evaluated_depsgraph_get()
    fx=loc[0]-5.5*math.cos(math.radians(rz-90)) if False else None
    lo,hi=bbox_objs([bpy.data.objects[n] for n in e['parts'] if bpy.data.objects[n].type=='MESH'])
    front_x=lo.x-3.0 if rz==90 else hi.x+3.0; d=Vector((1,0,0)) if rz==90 else Vector((-1,0,0))
    seen=set()
    for zz in (1.9,2.2,2.5):
        for yy in (-0.6,0,0.6):
            hit,pt,nrm,fi,ob,M=bpy.context.scene.ray_cast(dep,Vector((front_x,loc[1]+yy,zz)),d)
            if hit and ob and ob.type=='MESH':
                o=bpy.data.objects[ob.name]; mi=o.data.polygons[fi].material_index if fi<len(o.data.polygons) else 0
                key=(o.name,mi)
                if key in seen: continue
                seen.add(key); o.data.materials[mi]=dg
    print('bus glass',seen,flush=True)
    return e
if SHOT in ('S01','S02'):
    street(); ph.hdri_world('kloofendal_43d_clear_puresky',A.get('sky',0.32),rot_z=40)
    sun(A.get('sunE',6.0),A.get('sunrx',64),A.get('sunrz',72),col=(1.0,0.82,0.6),ang=0.5)   # low sun raking along the street from the east
    haze((200,60,25),(0,-10,12.5),dens=A.get('haze',0.0025),col=(1,0.92,0.8))
    b=bus((A.get('busx',-5.0),-5.9,0.0),A.get('busrz',90))
    for i,(x,y,rz) in enumerate([(-36,-6.0,90),(-29,-6.0,90),(8,-6.0,90),(15.5,-6.0,90),(-8,-12,-90),(4,-8.5,90),(26,-13,-90)]):
        taxi((x,y,0.0),rz)
if SHOT=='S01':
    street_people(16,avoid=tuple(A.get('avoid',(-20,4))))
    # people walking past the bus, in front of the showroom (clear of the camera's path at y -3.95)
    for i in range(10):
        k=i%4; nm='pfr%d'%i; x=-9+i*1.6+random.uniform(-0.4,0.4); y=random.uniform(-2.7,-0.9)
        rzw=random.choice((90,-90)); ph0=random.random()
        if k in (0,3): a=person(nm,'shirt',top=(0.9,0.88,0.8) if k==0 else (0.78,0.74,0.6),bottom=(0.88,0.86,0.8)); place(a,(x,y,0.18),rzw,walk_pose(ph0)); kurta(a,(0.9,0.88,0.8) if k==0 else (0.78,0.74,0.6)); kk=1.0
        elif k==1: c=[(0.42,0.03,0.05),(0.1,0.3,0.26),(0.55,0.35,0.05)][i%3]; a=person(nm,'dress',top=c,bottom=c); place(a,(x,y,0.18),rzw,walk_pose(ph0,k=0.5)); saree(a,c); kk=0.5
        else: a=person(nm,'safari',top=(0.5,0.46,0.38),bottom=(0.5,0.46,0.38)); place(a,(x,y,0.18),rzw,walk_pose(ph0)); kk=1.0
        WALK.append(dict(arm=a,x=x,y=y,z=0.18,rz=rzw,mdir=rzw,ph=ph0,v=0.8 if kk<1 else random.uniform(1.0,1.3),cyc=1.0 if kk<1 else 1.45,pose=(lambda kk: lambda p: walk_pose(p,k=kk))(kk)))
    if A.get('mocap',1):
        # recorded walks (CMU motion capture) for the people on the pavement
        import mocap as MC
        _cl=[MC.Clip('07_04',0.3,3.7,cycle=True),MC.Clip('02_01',0.2,2.9,cycle=True),MC.Clip('07_04',0.3,3.7,cycle=True,mirror=True),MC.Clip('02_01',0.2,2.9,cycle=True,mirror=True)]
        for i,w in enumerate(WALK):
            c=_cl[i%4]; Pd=c.period/c.fps_in; off=random.uniform(0,Pd); L=MC.leg_length(w['arm'])
            w['pose']=(lambda c,Pd,off: lambda p: c.at(p*Pd+off))(c,Pd,off); w['cyc']=max(0.8,c.stride(L))
            w['drop']=(lambda c,L,Pd,off: lambda p: c.drop(p*Pd+off,L))(c,L,Pd,off); w['mc']=True
            repose(w['arm'],(w['x'],w['y'],w['z']),w['rz'],w['pose'](w['ph']))
    # FPV dive: frame f of 240 (10 s). Still = the frame asked
    p0=Vector((-48,-12,3.7)); p1=Vector(A.get('p1',(-30,-8.5,2.2))); p2=Vector(A.get('p2',(-17.5,-3.5,1.35)))
    door=Vector(A.get('door',(-12.8,-4.8,1.15)))
    def bez(t): return (1-t)**2*p0+2*(1-t)*t*p1+t*t*p2
    def cam01(t):
        c=bez(ease(t)); look=bez(min(1,ease(t)+0.08))+Vector((0,0.0,-0.25))
        if t>0.6: look=look.lerp(door,ease((t-0.6)/0.4))
        return c,look
    # keep the walkers on the shop side of the pavement so none crosses the camera's path to the bus door
    for w in WALK:
        if -4.2<w['y']<-2.2:
            w['y']=random.uniform(-2.1,-0.9); repose(w['arm'],(w['x'],w['y'],w['z']),w['rz'],w['pose'](w['ph']))
    c,look=cam01(A.get('f',90)/240)
    if A.get('probe'): c=Vector(A['probe'][0]); look=Vector(A['probe'][1])
    CAM=camera(tuple(c),tuple(look),lens=A.get('lens',24),fstop=5.6,focus=(look-c).length)
    def upd01(t):
        walkers(t); c,look=cam01(t/10.0); cam_set(CAM,c,look,focus=(look-c).length)
    UPD.append(upd01)
if SHOT=='S02':
    street_people(A.get('nped',6),xr=(-60,40),avoid=(-26,6))
    # 27 recruits walking toward the doors (+x) as a loose group of young men, Singh in front.
    # Not a march: each has his own stride, swing, spacing, heading, case hand and head turn (Rajiv's note)
    # the group walks +x at V2 m/s for the 10 s shot; the still (t=0) shows where they start
    R=random.Random(A.get('seed',27)); head=A.get('headx',-9.5); ph_=A.get('phase',0.25); V2=A.get('v2',1.0)
    MOC=A.get('mocap',1)
    if MOC:
        import mocap as MC
        # real recorded walking (CMU motion capture): a man carrying a suitcase in his left hand, and a plain slow walk
        # Mixamo "Walk With Briefcase" (Rajiv's download, case in the right hand) and CMU suitcase walks (left hand)
        _wb=MC.Clip('walk_briefcase',src='mix',loop_all=True); _wbm=MC.Clip('walk_briefcase',src='mix',loop_all=True,mirror=True)
        CL={'R':[_wb,_wb,_wb],'L':[_wbm,_wbm,_wbm]}   # the CMU suitcase walk leaned forward and drooped the head
        SGC=MC.Clip('07_04',0.3,3.7,cycle=True,neck=4)
        def mpose(c,off): 
            Pd=c.period/c.fps_in
            return (lambda p: c.at(p*Pd+off)), Pd
    sg=singh(); place(sg,(head,-1.9,0.18),90,walk_pose(ph_)); shades_real(sg); add_moustache(sg); hero_light(sg)
    for o in [o for o in bpy.data.objects if o.name.startswith('shade')]: rlib_bone_child(sg,o,'head')   # glasses travel with his head
    if MOC:
        fp,Pd=mpose(SGC,0.0); LLs=MC.leg_length(sg)
        WALK.append(dict(arm=sg,x=head,y=-1.9,z=0.18,rz=90,mdir=90,ph=ph_,v=V2,cyc=max(0.8,SGC.stride(LLs)),pose=fp,mc=True,drop=(lambda c,L,Pd: lambda p: c.drop(p*Pd,L))(SGC,LLs,Pd)))
        repose(sg,(head,-1.9,0.18),90,fp(ph_))
    else:
        WALK.append(dict(arm=sg,x=head,y=-1.9,z=0.18,rz=90,mdir=90,ph=ph_,v=V2,cyc=1.5,pose=lambda p: walk_pose(p)))
    x=head-1.35; n=0; prev_y=None
    while n<27:
        grp=R.choice((1,2,2,2,3)) if n<25 else 27-n          # walking alone, in twos or in threes
        grp=min(grp,27-n)
        lanes=R.sample([-0.95,-1.45,-1.95,-2.45,-2.95],grp)
        for j in range(grp):
            y=lanes[j]+R.uniform(-0.2,0.2); xx=x+R.uniform(-0.45,0.45)
            hand=R.choice('RRL')
            yaw=0.0; pitch=0.0
            mood=R.random()
            if grp>1 and mood<0.45:      # talking to the man beside him
                other=lanes[(j+1)%grp]; yaw=R.uniform(30,48)*(1 if other<lanes[j] else -1)
            elif mood<0.6: pitch=R.uniform(8,16)   # eyes down
            elif mood<0.75: yaw=R.uniform(-30,-15)  # glancing at the showroom side
            ph0=R.random(); kk=R.uniform(0.6,1.05); ak=R.uniform(0.5,1.1); le=R.uniform(-2,5); tw=R.uniform(-6,6)
            mk=(lambda kk,ak,hand,yaw,le,tw: lambda p: loose_pose(p,k=kk,arm_k=ak,case_hand=hand,yaw=yaw,lean=le,twist=tw))(kk,ak,hand,yaw,le,tw)
            rzr=90+R.uniform(-7,7)
            if MOC:
                cl=CL[hand][n%3]; fp,Pd=mpose(cl,R.uniform(0,0.3)); mk=fp
            a=recruit(n,grip={hand:CARRY_CURL}); place(a,(xx,y,0.18),rzr,mk(ph0))
            if not MOC: pose_extra(a,pitch=pitch)
            e=carry(a,'briefcase_classic',hand,R.uniform(0.4,0.47))
            if MOC:
                # the case hangs upright from the fist every frame (follows the hand, never tilts with the wrist)
                bpy.context.view_layer.update(); fc=fist_pt(a,hand)
                CASE=(e,hand,e.matrix_world.translation-fc,e.matrix_world.to_3x3().copy())
            else: stick([e.name],a)
            n+=1
            if MOC:
                LLr=MC.leg_length(a)
                WALK.append(dict(arm=a,x=xx,y=y,z=0.18,rz=rzr,mdir=90,ph=ph0,v=V2,cyc=max(0.8,cl.stride(LLr)),pose=mk,pitch=pitch,mc=True,case=CASE,drop=(lambda c,L,Pd: lambda p: c.drop(p*Pd,L))(cl,LLr,Pd)))
            else:
                WALK.append(dict(arm=a,x=xx,y=y,z=0.18,rz=rzr,mdir=90,ph=ph0,v=V2,cyc=1.2+0.5*kk,pose=mk,pitch=pitch))
        x-=R.uniform(0.7,1.9)
    # memory: figures far down the column need no subdivision
    for o in bpy.data.objects:
        if o.type=='MESH' and (o.name.startswith('rec') or o.name.startswith('ped')):
            nm=o.name.split('_')[0]; k=int(''.join(ch for ch in nm if ch.isdigit()) or 0)
            if nm.startswith('ped') or k>=8:
                for md in o.modifiers:
                    if md.type=='SUBSURF': md.render_levels=0
    cx=A.get('camx',head+4.2)
    tgt=Vector((head-2.5,-1.9,1.35)); c=Vector((cx,-4.3,0.62))
    CAM=camera(tuple(c),tuple(tgt),lens=35,fstop=4,focus=(Vector((head,-1.9,1.4))-c).length)
    def upd02(t):
        walkers(t); dx=Vector((V2*t,0,0))
        cam_set(CAM,c+dx,tgt+dx,focus=(Vector((head,-1.9,1.4))+dx-(c+dx)).length)
    UPD.append(upd02)
import lib2
def guard(name):
    lib2.A=A; white_skin(); a=lib2.police(name); mannequin_head(name); return a
def lean(k=22):
    P=dict(FG.ARMS_DOWN); P['chest']=('rot',(1,0,0),k); P['neck']=('rot',(1,0,0),15)
    P['uarm.L']=('aim',(0.15,-0.55,-0.8)); P['farm.L']=('aim',(-0.05,-0.85,-0.45)); P['uarm.R']=('aim',(-0.15,-0.55,-0.8)); P['farm.R']=('aim',(0.05,-0.85,-0.45))
    return P
def reach_fwd(side='R',up=0.0):
    sx=-1 if side=='R' else 1
    return {'uarm.'+side:('aim',(0.12*sx,-0.6,-0.75+up)),'farm.'+side:('aim',(0.02*sx,-0.95,-0.15+up)),'hand.'+side:('aim',(0,-1,-0.1+up))}
def gun_in_hand(arm,side='R'):
    h=hand_pos(arm,side); e=sf_model('revolver_38',(0,0,0),length=0.2)
    e.location=(h.x,h.y,h.z-0.04); e.rotation_euler=(0,0,arm.rotation_euler.z+math.radians(90)); return e
if SHOT=='S03':
    # blueprint: 2 khaki guards with turbans hand holstered revolvers to 2 recruits; a background recruit switches off the CRT CCTV.
    # OTS behind guard A's khaki shoulder, 50mm, cool fluorescent light
    world((0.55,0.6,0.65),A.get('world3',0.06)); A_INT[0]=A.get('chandW',0); A_INT[1]=A.get('fluoW',260)
    area('pool03',A.get('poolW',420),1.4,(0.8,0.92,1.0),(1.1,3.6,3.1),(1.1,3.6,0),size_y=0.5)   # one tube right over the hand-over
    area('rim03',A.get('rim3',160),0.8,(0.75,0.85,1.0),(1.9,5.6,2.4),(0.6,3.2,1.4))             # cool edge light behind the guards
    showroom(cut=False)
    gA=guard('gA'); gA['grip_r']=(1.25,0.85); place(gA,(0.55,3.0,0),180,{**FG.ARMS_DOWN,**reach_fwd('R'),'neck':('rot',(1,0,0),8)}); turban2(gA)
    rA=recruit(0); place(rA,(0.45,3.85,0),0,{**FG.ARMS_DOWN,**reach_fwd('R',0.05),'neck':('rot',(1,0,0),10)})
    g1=gun_in_fist(gA,'R')
    gB=guard('gB'); gB['grip_r']=(1.25,0.85); place(gB,(1.7,4.2,0),180,{**FG.ARMS_DOWN,**reach_fwd('R')}); turban2(gB)
    rB=recruit(3); place(rB,(1.6,5.05,0),0,{**FG.ARMS_DOWN,**reach_fwd('R',0.05)})
    g2=gun_in_fist(gB,'R')
    sbox('pillar',(0.6,0.6,3.6),(3.95,6.6,1.8),T('pillar','marble_01',1.0))
    sbox('bracket',(0.5,0.35,0.04),(3.5,6.6,1.40),mat('brk',(0.05,0.05,0.05),0.4,metal=0.7))
    crt=sf_model('crt_monitor',(3.4,6.6,1.42),rz=A.get('crtrz',-90),height=0.36)
    # the screen glows on the monitor's own glass (a separate panel floated in front of it, off centre)
    gm=mat('crtg',(0.02,0.03,0.03),0.08,emit=(0.55,0.75,0.65),estr=A.get('crtE',2.0))
    _N=gm.node_tree.nodes; _L=gm.node_tree.links; _b=_N['Principled BSDF']
    _tc=_N.new('ShaderNodeNewGeometry'); _wv=_N.new('ShaderNodeTexWave'); _wv.bands_direction='Z'; _wv.inputs['Scale'].default_value=300.0
    _L.new(_tc.outputs['Position'],_wv.inputs['Vector'])
    _rg=_N.new('ShaderNodeMapRange'); _rg.inputs['To Min'].default_value=0.55; _L.new(_wv.outputs['Fac'],_rg.inputs['Value'])
    _mx=_N.new('ShaderNodeMix'); _mx.data_type='RGBA'; _mx.blend_type='MULTIPLY'; _mx.inputs[0].default_value=1.0
    _mx.inputs[6].default_value=(0.55,0.75,0.65,1); _L.new(_rg.outputs[0],_mx.inputs[7]); _L.new(_mx.outputs[2],_b.inputs['Emission Color'])
    glow=[o for o in crt.children_recursive if o.type=='MESH' and o.data.materials and o.data.materials[0] and 'glass' in o.data.materials[0].name][0]
    glow.data.materials[0]=gm
    def rC_pose(u):   # u 0: arm down, 1: hand on the monitor's switch
        up=Vector(A.get('rCu',(-0.25,-0.5,0.6))); fu=Vector(A.get('rCf',(-0.1,-0.7,0.7)))
        d0=Vector((-0.16,0.02,-1)); f0=Vector((-0.07,-0.05,-1)); e=ease(u)
        return {**FG.ARMS_DOWN,'uarm.R':('aim',tuple(d0.lerp(up,e))),'farm.R':('aim',tuple(f0.lerp(fu,e))),'neck':('rot',(1,0,0),-12*e)}
    rCx=A.get('rCx',2.5); rCrz=A.get('rCrz',90)
    import mocap as MC
    BTN=MC.Clip('button_pushing',src='mix')     # Rajiv's Mixamo download: right hand pushes the switch, arm out at about 1.6 s
    def rC_pose(u):   # u: scene seconds; the push starts at 5.5 s so the hand is on the switch as the screen dies at 7.5 s
        return BTN.at(max(0.0,min(3.2,u-5.5)),loop=False)
    SW=Vector((3.13,6.5,1.45))   # wrist target: fingertips land on the switch at the monitor's front (x 3.21), not inside it
    def push_w(u):
        # how far into the recorded push he is (0 rest .. 1 arm out), read from his recorded forearm
        y=-BTN.at(max(0.0,min(3.2,u-5.5)),loop=False)['farm.R'][1][1]
        return max(0.0,min(1.0,(y-0.42)/0.28))
    def reach_switch(arm,w):
        # two-bone reach of the right arm to the switch, mixed in by w over the recorded push
        if w<=0: return
        bpy.context.view_layer.update(); M=arm.matrix_world; P_=arm.pose.bones
        S=M@P_['uarm.R'].head; Lu=(M@P_['uarm.R'].tail-S).length; Lf=(M@P_['farm.R'].tail-M@P_['farm.R'].head).length
        T=SW.copy(); d=(T-S).length; mx=0.97*(Lu+Lf)
        if d>mx: T=S+(T-S).normalized()*mx; d=mx
        a=(Lu*Lu+d*d-Lf*Lf)/(2*d); hh=math.sqrt(max(Lu*Lu-a*a,0.0)); dr=(T-S).normalized()
        pole=Vector((0,0,-1)); pp=(pole-dr*pole.dot(dr)).normalized(); E=S+dr*a+pp*hh
        Ri=M.to_3x3().normalized().inverted()
        cur={k:(P_[k].tail-P_[k].head).normalized() for k in ('uarm.R','farm.R','hand.R')}
        tgt={'uarm.R':(Ri@(E-S)).normalized(),'farm.R':(Ri@(T-E)).normalized(),'hand.R':(Ri@(T-E)).normalized()}
        FG.MQ.pose(arm,{k:('aim',tuple(cur[k].lerp(tgt[k],w))) for k in ('uarm.R','farm.R','hand.R')})
        if 'fg11.L' in arm.pose.bones: pose_fingers(arm,'r',0.2,0.25)
    rC=recruit(1); rC['grip_r']=(0.2,0.25); place(rC,(rCx,6.55,0),rCrz,rC_pose(7.2)); reach_switch(rC,push_w(7.2))
    c=Vector(A.get('cam',(1.1,0.4,1.75))); tg=Vector(A.get('look',(1.34,4.39,1.46)))
    CAM=camera(tuple(c),tuple(tg),lens=A.get('lens',50),fstop=A.get('fstop',2.8),focus=A.get('focus',3.0))
    gun_pt=bpy.data.objects['gunE'].matrix_world.translation.copy(); sw_pt=Vector((3.2,6.6,1.47))
    def upd03(t):
        # 12 s: slow push over the guard's shoulder; focus racks from the revolver to the switch;
        # the recruit reaches up (2-6.5 s) and the monitor goes dark at 7.5 s
        repose(rC,(rCx,6.55,0),rCrz,rC_pose(t)); reach_switch(rC,push_w(t))
        k=ease(t/12.0); cc=c+(tg-c).normalized()*0.45*k
        r=ease((t-3.5)/3.0); fd=(1-r)*(gun_pt-cc).length+r*(sw_pt-cc).length
        cam_set(CAM,cc,tg+Vector((0.25*r,0.3*r,0.1*r)),focus=fd)
        on=1.0 if t<7.5 else (0.6 if t<7.62 else (0.0 if t>7.75 else 0.3))
        glow.data.materials[0].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=A.get('crtE',2.0)*on
    UPD.append(upd03)
if SHOT=='S04':
    # blueprint: 27 figures in disciplined, symmetric spacing - 16 leaning over glass counters packing gold into briefcases,
    # 4 guarding exits, Singh supervising at the centre; ornate showroom floating in a dark void; 45 deg isometric crane, 35mm
    world((0,0,0),0.0)
    A_INT[0]=A.get('chandW',90); A_INT[1]=A.get('fluoW',8)
    for sx in (-1,1):
        for yy in (4.0,6.5,9.0,11.5):
            spot('cspot',A.get('spotW',420),(1.0,0.8,0.55),(sx*8.0,yy,3.2),(sx*8.5,yy,1.0),deg=34,blend=0.45,r=0.08)
    for (xx,yy) in ((-2.6,7.7),(2.6,7.7),(-3,14.4),(3,14.4)):
        spot('cspot',A.get('spotW',420),(1.0,0.8,0.55),(xx,yy-0.4,3.2),(xx,yy,1.0),deg=34,blend=0.45,r=0.08)
    showroom(cut=True,wall_h=2.2)
    # ornate dressing: marble mosaic border, pilasters with brass capitals, ornate mirrors, brass vases, carved elephants, a grand chandelier
    sbox('sr_border',(19.2,15.2,0.004),(0,8,0.003),T('sr_border','marble_mosaic_tiles',0.8,value=0.9))
    sbox('sr_border_in',(16.2,12.2,0.006),(0,8,0.004),T('sr_floor2','terrazzo_tiles',1.6,value=0.9))
    sbox('sr_inlay2',(14,9,0.008),(0,8.5,0.005),T('sr_inlay2','marble_01',1.4,value=0.85,tint=(1.0,0.95,0.88)))
    pm=T('pil','marble_01',0.8,value=0.95); brs=mat('pil_brass',(0.6,0.43,0.17),0.25,metal=1.0)
    for sx in (-1,1):
        for yy in (2.0,5.5,9.0,12.5):
            sbox('pil',(0.3,0.25,2.2),(sx*9.82,yy,1.1),pm); sbox('pilc',(0.4,0.32,0.14),(sx*9.8,yy,2.13),brs); sbox('pilb',(0.4,0.32,0.14),(sx*9.8,yy,0.07),brs)
        for yy in (3.75,7.25,10.75):
            ph_fit('ornate_mirror_01',(sx*9.84,yy,1.15),height=1.0,rz=-90*sx)
    for xx in (-6.5,-3.25,0,3.25,6.5):
        sbox('pilB',(0.3,0.25,2.2),(xx,15.82,1.1),pm); sbox('pilBc',(0.4,0.32,0.14),(xx,15.8,2.13),brs)
    for (x,y) in ((-8.6,2.0),(8.6,2.0),(-8.6,14.2),(8.6,14.2),(-4.9,7.7),(4.9,7.7),(-0.3,7.7),(0.3,7.7)):
        ph_fit('brass_vase_01' if x<0 else 'brass_vase_02',(x,y,0),height=0.55)
    for sx in (-1,1): ph_fit('carved_wooden_elephant',(sx*2.0,1.0,0),height=0.75,rz=180)
    CH3=ph_fit('Chandelier_03',(0,8.0,1.35),height=1.0)
    point('grand',A.get('grandW',25),(1.0,0.82,0.58),(0,8.0,1.6),r=0.3)
    P=[]
    for i in range(5): P.append(((-7.75,3.5+i*2.2),-90,'lean'))
    for i in range(5): P.append(((7.75,3.5+i*2.2),90,'lean'))
    for x in (-2.0,2.0): P.append(((x,13.65),0,'lean'))
    for x in (-3.6,-1.6,1.6,3.6): P.append(((x,6.95),180,'lean'))
    for (x,y) in ((-1.3,0.8),(1.3,0.8),(-9.0,15.0),(9.0,15.0)): P.append(((x,y),180 if y<5 else 0,'guard'))
    for (x,y,rz) in ((-5.0,4.0,0),(5.0,4.0,0),(-5.0,11.0,180),(5.0,11.0,180),(-3.0,10.2,90),(3.0,10.2,-90)): P.append(((x,y),rz,'case'))
    for k,((x,y),rz,kind) in enumerate(P):
        a=recruit(k,grip={'R':CARRY_CURL} if kind=='case' else None)
        if kind=='lean':
            place(a,(x,y,0),rz,lean())
            fwd=Vector((math.sin(math.radians(rz)),-math.cos(math.radians(rz)),0))
            # an open briefcase on the glass top in front of him, being packed with gold
            open_case(Vector((x,y,1.235))+fwd*0.62,rz=math.degrees(math.atan2(fwd.y,fwd.x))+90+180,name='oc%d'%k,gold=True)
        elif kind=='guard': place(a,(x,y,0),rz,{**FG.ARMS_DOWN,'uarm.L':('aim',(0.3,0.25,-0.9)),'farm.L':('aim',(-0.4,0.3,-0.3)),'uarm.R':('aim',(-0.3,0.25,-0.9)),'farm.R':('aim',(0.4,0.3,-0.3))})
        else: place(a,(x,y,0),rz,walk_pose(0.25,case_hand='R')); carry(a,'briefcase_classic','R',0.44)
    sg=singh(); place(sg,(0,7.7,0),180,{**FG.ARMS_DOWN,'uarm.L':('aim',(0.3,0.3,-0.9)),'farm.L':('aim',(-0.45,0.35,-0.2)),'uarm.R':('aim',(-0.3,0.3,-0.9)),'farm.R':('aim',(0.45,0.35,-0.2))}); shades_real(sg); add_moustache(sg); hero_light(sg,key=A.get('heroK',30),rim=A.get('heroR',80))
    ang=math.radians(A.get('orbit',-38)); R=A.get('R',21); el=A.get('el',17)
    c=Vector((R*math.sin(ang),8-R*math.cos(ang),el)); CAM=camera(tuple(c),(0,7.6,0),lens=35,fstop=8,focus=(c-Vector((0,8,0))).length)
    def upd04(t):
        # 10 s slow crane orbit round the roofless showroom
        k=t/10.0; an=math.radians(-52+28*k); e_=18.5-2.5*ease(k); RR=R-1.0*ease(k)
        cc=Vector((RR*math.sin(an),8-RR*math.cos(an),e_)); cam_set(CAM,cc,(0,7.6,0),focus=(cc-Vector((0,8,0))).length)
    UPD.append(upd04)
    for (x,y) in ((-5,4),(5,4),(0,9),(-5,12),(5,12)): spot('show',A.get('spotW',1500),(1.0,0.82,0.55),(x,y,9),(x,y,0),deg=55,blend=0.8,r=0.3)
if SHOT=='S05':
    world((0,0,0),0.0)
    sbox('floor',(80,60,0.1),(0,10,-0.05),T('cfloor','concrete_floor_02',2.0,value=0.6))
    sbox('back',(80,0.3,20),(0,9,10),T('cwall','concrete_block_wall',2.0,value=0.35))
    Nn=26; sp_=0.78
    for i in range(Nn):
        x=-sp_*(Nn-1)/2+i*sp_-0.8
        # blueprint: frozen in a row holding open briefcases and badges
        # held out on both palms, clear of the chest (Rajiv: the box must not sink into the body)
        HP={**FG.ARMS_DOWN,'uarm.L':('aim',(0.12,-0.12,-1)),'farm.L':('aim',(-0.09,-1,-1.05)),'uarm.R':('aim',(-0.12,-0.12,-1)),'farm.R':('aim',(0.09,-1,-1.05)),
            'hand.L':('aim',(-0.05,-1,-0.1)),'hand.R':('aim',(0.05,-1,-0.1))}
        a=recruit(i,grip={'L':BOX_CURL,'R':BOX_CURL}); place(a,(x,0,0),0,HP); badge(a)
        h=hand_pos(a,'R'); hl=hand_pos(a,'L'); open_case(((h.x+hl.x)/2,(h.y+hl.y)/2-0.06,(h.z+hl.z)/2+0.012),0,name='oc%d'%i,lid=100,sc=0.72)
    sg=singh(); xs=sp_*(Nn-1)/2-0.8+sp_*1.6; place(sg,(xs,0,0),0,FG.ARMS_DOWN); shades_real(sg); add_moustache(sg)
    if A.get('gone'):
        for o in [o for o in bpy.data.objects if o.name.startswith('singh') or o.name.startswith('shade')]: o.hide_render=True
    # Singh dissolves into smoke from the head down
    thr=A.get('dissolve',1.05); DIS=[]
    bpy.context.scene.cycles.transparent_max_bounces=64   # many cloth layers: too few bounces showed as black cut-outs
    _dn=set(sg['parts']+['singh_head']+[o.name for o in bpy.data.objects if o.name.startswith('shade') or o.name.startswith('singh')]+[o.name for o in sg.children_recursive])
    for nm in sorted(_dn):
        o=bpy.data.objects.get(nm)
        if not o or o.type!='MESH': continue
        for si,m0 in enumerate(o.data.materials):
            if not m0: continue
            m=m0.copy(); o.data.materials[si]=m
            if not m or m.get('dis'): continue
            nt=m.node_tree; out=nt.nodes['Material Output']; src=out.inputs['Surface'].links[0].from_socket
            g=nt.nodes.new('ShaderNodeNewGeometry'); sp=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Position'],sp.inputs[0])
            nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=9; nz.inputs['Detail'].default_value=6; nt.links.new(g.outputs['Position'],nz.inputs['Vector'])
            # the whole figure breaks up at once into specks (no headless moment, Rajiv): noise plus a slight height bias
            zb=nt.nodes.new('ShaderNodeMath'); zb.operation='MULTIPLY'; nt.links.new(sp.outputs[2],zb.inputs[0]); zb.inputs[1].default_value=0.15
            ad=nt.nodes.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; nt.links.new(nz.outputs['Fac'],ad.inputs[0]); ad.inputs[1].default_value=1.0; nt.links.new(zb.outputs[0],ad.inputs[2])
            gt=nt.nodes.new('ShaderNodeMath'); gt.operation='GREATER_THAN'; gt.inputs[1].default_value=thr; nt.links.new(ad.outputs[0],gt.inputs[0]); DIS.append(gt)
            tr=nt.nodes.new('ShaderNodeBsdfTransparent'); mx=nt.nodes.new('ShaderNodeMixShader')
            nt.links.new(gt.outputs[0],mx.inputs[0]); nt.links.new(src,mx.inputs[1]); nt.links.new(tr.outputs[0],mx.inputs[2]); nt.links.new(mx.outputs[0],out.inputs['Surface']); m['dis']=1
    sm=sbox('smoke',tuple(A.get('smokeS',(2.4,2.0,3.0))),(xs,0,A.get('smokeZ',1.9))); m=bpy.data.materials.new('smoke'); nt=m.node_tree; N=nt.nodes; N.remove(N['Principled BSDF'])
    v=N.new('ShaderNodeVolumePrincipled'); v.inputs['Color'].default_value=(0.85,0.85,0.86,1)
    tc=N.new('ShaderNodeTexCoord'); nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=A.get('smokeN',2.2); nz.inputs['Detail'].default_value=8; nz.inputs['Distortion'].default_value=A.get('smokeDist',1.2); nt.links.new(tc.outputs['Object'],nz.inputs['Vector'])
    gr=N.new('ShaderNodeTexGradient'); gr.gradient_type='SPHERICAL'; vs=N.new('ShaderNodeVectorMath'); vs.operation='SCALE'; vs.inputs['Scale'].default_value=A.get('smokeK',2.2); nt.links.new(tc.outputs['Object'],vs.inputs[0]); nt.links.new(vs.outputs[0],gr.inputs['Vector'])
    mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; nt.links.new(nz.outputs['Fac'],mu.inputs[0]); nt.links.new(gr.outputs['Fac'],mu.inputs[1])
    mr=N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=A.get('smokeLo',0.12); mr.inputs['From Max'].default_value=A.get('smokeHi',0.45); mr.inputs['To Max'].default_value=A.get('smokeD',14.0); nt.links.new(mu.outputs[0],mr.inputs['Value'])
    nt.links.new(mr.outputs[0],v.inputs['Density']); nt.links.new(v.outputs[0],N['Material Output'].inputs['Volume']); sm.data.materials.append(m)
    spot('top',A.get('topW',9000),(1.0,0.96,0.9),(A.get('topx',3),-0.5,11),(A.get('topx',3),0,0),deg=A.get('deg',95),blend=0.35,r=0.4)
    haze((60,30,14),(0,0,7),dens=A.get('haze',0.02),col=(1,1,1))
    if A.get('rimW',0)>0: spot('rim',A.get('rimW',0),(0.8,0.85,1.0),(xs+1.5,4,3.5),(xs,0,1.6),deg=30,blend=0.6)
    c=Vector(A.get('cam',(xs+7.5,-7.8,1.5))); CAM=camera(tuple(c),tuple(A.get('look',(xs-7.0,0.3,1.2))),lens=A.get('lens',35),fstop=A.get('fstop',4),focus=A.get('focus',(c-Vector((xs-3,0,1.3))).length))
    SG_OBJ=[o for o in bpy.data.objects if o.name.startswith('singh') or o.name.startswith('shade')]
    SMK=bpy.data.objects['smoke']; SMK_D=mr.inputs['To Max']; SMK_D0=SMK_D.default_value
    XS=[-sp_*(Nn-1)/2+i*sp_-0.8 for i in range(Nn)]
    PUNCH=[10,12,14,16,18,20,22,24]        # recruits the punch-ins land on (inside the overhead light), walking down the line toward Singh
    def upd05(t):
        # 8 s: 0-2 s wide, slow push; 2-6.8 s eight 0.6 s whip punch-ins down the line; 6.8-8 s the empty space.
        # Singh dissolves into smoke from the head down between 0.4 s and 5.5 s.
        d=ease((t-0.4)/5.1); th=1.05-0.95*d
        for g in DIS: g.inputs[1].default_value=th
        for o in SG_OBJ: o.hide_render=(t>=6.8)
        SMK_D.default_value=SMK_D0*(0.25+0.75*min(1.0,(t-0.2)/2.0) if t>0.2 else 0.25)
        if t<2.0:
            w0=Vector((14.5,-8.0,1.7)); l0=Vector((5.0,0,1.2)); k=ease(t/2.0)*0.12
            cc=w0.lerp(l0,k); cam_set(CAM,cc,l0,lens=35,fstop=4,focus=(cc-Vector((5.0,0,1.2))).length*0.98)
        else:
            if t<6.8: i=min(7,int((t-2.0)/0.6)); u=((t-2.0)-0.6*i)/0.6; x=XS[PUNCH[i]]; endshot=False
            else: u=(t-6.8)/1.2; x=xs; endshot=True
            # whip: each punch-in starts 1.4 m further back and 0.35 m to the side, snaps in over the first 0.15 s, then drifts
            snap=ease_out(min(1.0,u/0.25)) if not endshot else ease_out(min(1.0,u/0.4))
            off=Vector((0.35,-1.4,0.08))*(1-snap)
            cc=Vector((x+0.79,-4.1,1.52))+off+Vector((0,0.08*u,0))
            lk=Vector((x,0,1.32 if not endshot else 1.0))
            cam_set(CAM,cc,lk,lens=85,fstop=2.8,focus=(cc-Vector((x,0,1.32))).length)
    UPD.append(upd05)
# ---- 16 Dec: Rajiv's shot rules: no far-away shots; close/medium frames with slow camera moves (push-in, side slide);
# long scenes cut into short angles; the action plays in slow motion. Each sub-shot: duration, scene time at its start (T0),
# slow-motion rate (k: scene seconds per real second), camera start/end (position, look-at, lens).
def _V(*a): return Vector(a)
SUBS={}
if SHOT=='S01':
    SUBS={'a':dict(dur=3.5,T0=4.0,k=0.15,c0=(_V(-14.6,-3.5,1.55),_V(-10.4,-5.7,1.55),35),c1=(_V(-13.7,-3.9,1.5),_V(-10.4,-5.7,1.55),40)),
          'b':dict(dur=3.0,T0=5.0,k=0.15,c0=(_V(-7.0,-4.25,1.5),_V(-5.2,-1.2,1.35),32),c1=(_V(-5.6,-4.25,1.5),_V(-3.8,-1.2,1.35),32)),
          'c':dict(dur=3.5,T0=6.0,k=0.15,c0=(_V(-4.6,-3.6,1.5),_V(-1.8,-0.6,1.5),35),c1=(_V(-4.0,-3.0,1.5),_V(-1.8,-0.6,1.5),40))}
if SHOT=='S02':
    def _hx(tm): return head+V2*tm
    SUBS={'a':dict(dur=3.5,T0=3.0,k=0.15,rel=True,c0=(_V(-3.6,-4.4,0.35),_V(-3.6,-2.0,0.42),45),c1=(_V(-2.9,-4.4,0.35),_V(-2.9,-2.0,0.42),45)),
          'b':dict(dur=3.0,T0=3.5,k=0.15,rel=True,c0=(_V(1.7,-3.3,1.66),_V(0.0,-1.9,1.62),50),c1=(_V(1.35,-3.0,1.66),_V(0.0,-1.9,1.63),55)),
          'm2':dict(dur=1.6,T0=6.0,k=0.15,rel=True,c0=(_V(0.9,-3.4,1.65),_V(0.0,-1.9,1.68),62),c1=(_V(0.75,-3.2,1.66),_V(0.0,-1.9,1.7),68)),
          'c':dict(dur=3.5,T0=4.0,k=0.15,rel=True,c0=(_V(-3.6,-4.7,1.45),_V(-3.6,-1.9,1.3),45),c1=(_V(-2.6,-4.7,1.45),_V(-2.6,-1.9,1.3),45))}
if SHOT=='S03':
    gp=gun_pt
    SUBS={'a':dict(dur=3.0,T0=0.5,k=0.1,c0=(_V(1.3,2.3,1.72),gp,50),c1=(_V(1.2,2.55,1.66),gp,55)),
          'b':dict(dur=3.0,T0=1.0,k=0.1,c0=(_V(1.45,3.0,1.15),gp,60),c1=(_V(1.4,3.45,1.12),gp,60)),
          'c':dict(dur=3.0,T0=5.3,k=0.6,c0=(_V(2.55,4.7,1.62),_V(2.95,6.5,1.5),32),c1=(_V(2.65,5.0,1.6),_V(2.98,6.5,1.5),36)),
          'd':dict(dur=3.0,T0=6.9,k=0.4,c0=(_V(2.2,5.85,1.55),_V(3.22,6.6,1.59),55),c1=(_V(2.45,6.05,1.55),_V(3.22,6.6,1.59),60))}
if SHOT=='S04':
    SUBS={'a':dict(dur=3.5,T0=0,k=0.1,c0=(_V(-6.8,6.3,1.75),_V(-8.35,7.9,1.25),45),c1=(_V(-7.2,6.8,1.65),_V(-8.35,7.9,1.25),50)),
          'b':dict(dur=3.0,T0=0,k=0.1,c0=(_V(-6.5,3.9,1.55),_V(-8.2,4.9,1.2),35),c1=(_V(-6.5,5.6,1.55),_V(-8.2,6.6,1.2),35)),
          'm1':dict(dur=1.6,T0=0,k=0.1,c0=(_V(-7.55,7.35,1.62),_V(-8.37,7.9,1.25),60),c1=(_V(-7.7,7.5,1.55),_V(-8.37,7.9,1.25),70)),
          'c':dict(dur=3.5,T0=0,k=0.1,hideobj=True,c0=(_V(1.0,9.7,1.6),_V(0.0,7.7,1.5),50),c1=(_V(0.7,9.2,1.58),_V(0.0,7.7,1.5),55))}
if SHOT=='S05':
    SUBS={'a':dict(dur=2.0,T0=0.2,k=0.2,c0=(_V(XS[14]-0.3,-2.7,1.45),_V(XS[14]-0.3,0,1.3),40),c1=(_V(XS[14]+0.9,-2.7,1.45),_V(XS[14]+0.9,0,1.3),40)),
          'b':dict(dur=2.0,T0=0.6,k=0.2,c0=(_V(XS[18]+0.45,-2.5,1.6),_V(XS[18],0,1.55),60),c1=(_V(XS[18]+0.3,-2.1,1.6),_V(XS[18],0,1.55),65)),
          'c':dict(dur=2.5,T0=1.2,k=0.9,c0=(_V(xs+0.9,-3.3,1.6),_V(xs,0,1.4),50),c1=(_V(xs+0.6,-2.9,1.6),_V(xs,0,1.4),55)),
          'm3':dict(dur=1.6,T0=1.4,k=1.0,c0=(_V(xs+0.7,-3.0,1.6),_V(xs,0,1.45),55),c1=(_V(xs+0.55,-2.75,1.6),_V(xs,0,1.45),60)),
          'm4':dict(dur=1.6,T0=0.4,k=0.1,c0=(_V(XS[16]+0.35,-1.25,1.38),_V(XS[16]+0.08,0,1.3),70),c1=(_V(XS[16]+0.3,-1.05,1.36),_V(XS[16]+0.08,0,1.3),80)),
          'm5':dict(dur=1.6,T0=7.0,k=0.2,c0=(_V(xs-0.9,-3.6,1.5),_V(xs-0.6,0,1.2),35),c1=(_V(xs-0.8,-3.2,1.48),_V(xs-0.6,0,1.2),40)),
          'd':dict(dur=1.5,T0=7.0,k=0.2,c0=(_V(xs+1.2,-3.4,1.5),_V(xs-0.4,0,1.25),35),c1=(_V(xs+1.0,-3.0,1.48),_V(xs-0.4,0,1.25),40))}
def sub_update(S, t):
    tm=S['T0']+S['k']*t
    if S.get('hideobj'):
        for o in [CH3]+list(CH3.children_recursive): o.visible_camera=False   # keep its light, hide it from the lens
    for u in UPD: u(tm)
    e=ease(t/S['dur']); off=Vector((0,0,0))
    if S.get('rel'): off=Vector((_hx(tm),0,0))
    (p0,l0,f0),(p1,l1,f1)=S['c0'],S['c1']
    cc=p0.lerp(p1,e)+off; lk=l0.lerp(l1,e)+off
    cam_set(CAM,cc,lk,lens=f0+(f1-f0)*e,fstop=A.get('fstop',2.8),focus=(lk-cc).length)
if A.get('sub'):
    S=SUBS[A['sub']]; os.makedirs(OUT,exist_ok=True)
    fr=A.get('frames',[0])
    import time as _tm
    # the scene refresh between frames evaluates viewport subdivision; the render uses its own levels, so skip it here
    for _o in bpy.data.objects:
        for _md in getattr(_o,'modifiers',[]):
            if _md.type=='SUBSURF': _md.levels=0
    for f in fr:
        _t0=_tm.time(); sub_update(S,f/FPS); bpy.context.view_layer.update(); _t1=_tm.time()
        s.render.filepath=os.path.join(OUT,'%s%s_%04d.png'%(SHOT,A['sub'],f)); bpy.ops.render.render(write_still=True)
        print('frame',SHOT+A['sub'],f,'update %.1fs render %.1fs'%(_t1-_t0,_tm.time()-_t1),flush=True)
    print('DONE',OUT,flush=True); sys.exit(0) if not A.get('stills_all') else None
if A.get('look2') and SHOT=='S04':
    # Dec 17 look test (after Rajiv: "everything very bad"): light it like a film set, not a shop.
    # one motivated key on Singh from the dark side of the frame, everything else falls off; haze gives depth and beams;
    # long lens, shallow focus; grading happens after (grade.py cine)
    for o in bpy.data.objects:
        if o.type!='LIGHT': continue
        n=o.name
        if n.startswith('fluo'): o.data.energy*=A.get('fluoK',0.0)
        elif n.startswith('cspot'): o.data.energy*=A.get('spotK',0.7)
        elif n.startswith('show'): o.data.energy*=A.get('showK',0.15)
        elif n.startswith('chand'): o.data.energy*=A.get('chandK',0.35)
        elif n.startswith('grand'): o.data.energy*=A.get('grandK',1.6)
    HEAD=Vector((0,7.7,1.62))
    for nm,W,sz,col,loc in (('hero_key',A.get('keyW',150),0.6,(1.0,0.84,0.66),(-1.4,8.8,2.15)),
                            ('hero_rim',A.get('rimW',260),0.35,(0.75,0.85,1.0),(0.95,6.3,2.25))):
        o=bpy.data.objects.get(nm)
        if o is None: continue
        o.parent=None; o.location=loc; aim(o,tuple(HEAD)); o.data.energy=W; o.data.size=sz; o.data.color=col
    haze((24,20,5.5),(0,8,2.7),dens=A.get('haze',0.018),col=(1.0,0.95,0.88),aniso=0.5)
    SUBS['c']=dict(dur=3.5,T0=0,k=0.1,hideobj=True,c0=(_V(0.8,9.75,1.64),HEAD,A.get('lens0',75)),c1=(_V(0.62,9.4,1.63),HEAD,A.get('lens1',85)))
if A.get('hide'):
    for o in bpy.data.objects:
        if any(o.name.startswith(h) for h in A['hide']): o.hide_render=True
if A.get('stills_all'):
    os.makedirs(OUT,exist_ok=True)
    for k_,S in SUBS.items():
        if A.get('only') and k_ not in A['only']: continue
        for tt in A.get('times',[0.0,1.0]):
            sub_update(S,tt*S['dur']); bpy.context.view_layer.update()
            s.render.filepath=os.path.join(OUT,'%s%s_%s.png'%(SHOT,k_,'end' if tt>0.5 else 'start')); bpy.ops.render.render(write_still=True)
            print('still',SHOT+k_,tt,flush=True)
    print('DONE',OUT,flush=True); sys.exit(0)
if A.get('frames') is not None:
    os.makedirs(OUT,exist_ok=True)
    for f in A['frames']:
        t=f/FPS
        for u in UPD: u(t)
        bpy.context.view_layer.update()
        s.render.filepath=os.path.join(OUT,'%s_%04d.png'%(SHOT,f)); bpy.ops.render.render(write_still=True)
        print('frame',SHOT,f,flush=True)
else:
    if A.get('t') is not None:
        for u in UPD: u(A['t'])
    s.render.filepath=OUT; bpy.ops.render.render(write_still=True)
print('DONE',OUT,flush=True)
