# archive, petrol bottle, lab screens (shots 114 115 118 119 120 121 124 to 127 131 133 to 135 138 to 140)
from kit import *
G_mod=None
def use(G):
    global G_mod; import garments; G_mod=garments
    globals().update({k:v for k,v in G.items() if not k.startswith('__') and k not in('archive','bottle_','lab','home')})
def rack(x0,x1,y,z0=0,n=4,seed=1,arts=None,depth=.46,step=.42,skip=()):
    """steel shelf rack with archive boxes; every label is the 1970 set"""
    st=pbr('green_metal_rust',.9,(.22,.24,.24),rough=.6,sat=.4,key='rackm'); b=MB(); hh=.36; w=x1-x0; rr=random.Random(seed)
    for k in range(n+1): z=z0+.12+k*hh; b.box((x0,y,z-.022),(x1,y+depth,z),st,0); b.box((x0,y-.004,z-.040),(x1,y+.002,z+.004),st,0)
    k=0
    while x0+k*1.30<=x1+.01: x=min(x1,x0+k*1.30); b.box((x-.022,y-.006,z0),(x+.022,y+.03,z0+.12+n*hh+.05),st,2); b.box((x-.022,y+depth-.03,z0),(x+.022,y+depth,z0+.12+n*hh+.05),st,2); k+=1
    b.obj('Rack',.0015); A=arts or [f'box_{i}' for i in range(6)]+['box_plain']
    for r in range(n):
        x=x0+.24
        while x<x1-.2:
            if (r,round((x-x0-.24)/step)) not in skip: box_(A[rr.randrange(len(A))],(x+rr.uniform(-.012,.012),y+.215+rr.uniform(-.015,.02),z0+.12+r*hh),rr.uniform(-2.5,2.5),w=.36,h=.245,d=.40)
            x+=step
def archive(S,G):
    use(G); fl=pbr('concrete_wall_006',.5,(.16,.16,.16),rough=.8,key='afl'); b=MB(); b.box((-5,-4,-.05),(6,3,0),fl,0); b.box((-5,1.6,0),(6,1.7,3),fl,0); b.obj('Room'); world((.10,.16,.26),.06)
    if S in(118,119):
        sk={(2,3)}; rack(-1.6,2.2,0,arts=['box_plain','box_0','box_2','box_4'],skip=sk,seed=6); X=-1.6+.24+3*.42; Z=.12+2*.36; box_('box_six' if S==118 else 'box_cold',(X,.19,Z),0,w=.38,h=.2533,d=.40,lid=False); motes((X-.35,-.55,Z-.1),(X+.35,-.03,Z+.4),420)
        sp=torchbeam((X-.75,-1.1,Z+.55),(X-.25,0,Z+.13),EV('KEY',62.),17); 
        for f,dx in ((1,-.34),(14,-.02),(40,.10)): aim(sp,(X+dx,0,Z+.13)); sp.keyframe_insert('rotation_euler',frame=f)
        area((X+1.6,-1.4,Z+1.2),(X,0,Z+.1),2.0,.5,(.40,.60,1)); fog((-3,-2.4,0),(4,-.02,2.4),.16,(1,.95,.86),.55)
        if S==118: shoot([(1,(X+.10,-.72,Z+.17),(X+.005,0,Z+.135)),(26,(X+.06,-.60,Z+.16),(X+.0,0,Z+.135))],45,2.8,[(1,(X,-.01,Z+.13)),(26,(X,-.01,Z+.13))])
        else: shoot([(1,(X-.10,-.62,Z+.10),(X-.0,0,Z+.135)),(40,(X-.05,-.50,Z+.11),(X+.0,0,Z+.135))],48,2.8,[(1,(X,-.01,Z+.13)),(40,(X,-.01,Z+.13))])
    elif S==120:
        for y,s in ((.35,3),): pass
        import mathutils
        for sd in (-1,1):                                            # two long racks facing the aisle
            before=set(sc().objects); rack(-.3,5.5,0,n=5,seed=4+sd,step=.43); new=set(sc().objects)-before; R0=link(bpy.data.objects.new('Aisle',None))
            for o in new:
                if o.parent is None: o.parent=R0
            R0.rotation_euler=(0,0,math.radians(90 if sd<0 else -90)); R0.location=(sd*.62,-1.6 if sd<0 else 3.6,0)
        b=MB(); b.box((-3,3.5,0),(3,3.6,3),fl,0); b.obj('End'); torchbeam((.30,-2.9,1.40),(-.62,.35,1.05),EV('KEY',900.),40); area((0,3.2,2.4),(0,0,1),EV('BACK',90.),.6,(.42,.62,1)); area((.1,-2.2,2.5),(.5,.6,1.0),EV('FR',14.),.5,(.50,.66,1)); fog((-.60,-3.5,0),(.60,3.4,2.4),.045,(1,.95,.86),.55); motes((-.4,-2.4,.7),(.4,0,1.7),700); shoot([(1,(.10,-3.0,1.22),(-.04,1.5,1.12)),(72,(.04,-2.3,1.20),(-.06,1.6,1.10))],32,2.8,[(1,(-.5,-.6,1.1)),(72,(-.5,-.2,1.1))])
    else:
        rack(-1.6,2.2,0,arts=['box_1','box_3','box_5','box_0'],seed=2); X=-1.6+.24+3*.42; Z=.12+2*.36; motes((X-.35,-.45,Z-.1),(X+.35,-.03,Z+.4),420); sp=torchbeam((X+.8,-1.0,Z+.5),(X+.1,0,Z+.12),EV('KEY',55.),20); sp.keyframe_insert('rotation_euler',frame=1); aim(sp,(X-.12,0,Z+.12)); sp.keyframe_insert('rotation_euler',frame=90); area((X-1.6,-1.4,Z+1.0),(X,0,Z+.1),2.0,.5,(.40,.60,1)); fog((-3,-2.4,0),(4,-.02,2.4),.14,(1,.95,.86),.55); shoot([(1,(X+.34,-.52,Z+.18),(X+.03,0,Z+.12)),(90,(X+.18,-.50,Z+.17),(X-.02,0,Z+.12))],50,2.4,[(1,(X,-.02,Z+.12)),(90,(X,-.02,Z+.12))])

def bottle_(S,G):
    """114, 115: the petrol bottle on wet stone, one drip"""
    use(G); import bottle as BT; world((.20,.30,.44),.10); gr=pbr('old_stone_wall',1.0,(.16,.16,.17),rough=.35,bump=1.6,key='ws'); b=MB(); n=90; import mathutils
    hz=lambda x,y:.010*mathutils.noise.noise(Vector((x*7,y*7,1)))+.004*mathutils.noise.noise(Vector((x*24,y*24,3)))
    for i in range(n):
        for j in range(n): x0,x1=-1.1+2.2*i/n,-1.1+2.2*(i+1)/n; y0,y1=-.8+2.4*j/n,-.8+2.4*(j+1)/n; b.quad([(x,y,hz(x,y)) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))],gr,[(x,y) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))])
    b.keepn=1; b.obj('Wet stone',smooth=True); wm=bpy.data.materials.new('Pud'); wm.use_nodes=True; P=wm.node_tree.nodes['Principled BSDF']; P.inputs['Base Color'].default_value=(.02,.025,.03,1); P.inputs['Roughness'].default_value=.03; P.inputs['Alpha'].default_value=.45; q=MB(); q.quad([(-1.1,-.8,-.0035),(1.1,-.8,-.0035),(1.1,1.6,-.0035),(-1.1,1.6,-.0035)],wm); q.obj('Puddle')
    z0=.080; o=BT.bottle((0,0,0),0,heat=0,level=0,cap=(.05,.10,.22)); [setattr(c,'hide_render',True) for c in o.children_recursive if c.name.startswith('Cap')]; pm=flat('PetrolP',(.55,.36,.10),.0,trans=1.); pm.node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value=1.38; q=MB(); yl=-.006; nz_=60; na=28   # petrol lies in the lower half, up to the neck
    def sec(z):
        R=BT.rad(z)-.0016; a0=math.asin(max(-1,min(1,yl/R))) if R>abs(yl) else -math.pi/2; return [(R*math.cos(math.pi-a0+(math.pi+2*a0)*t/na),R*math.sin(math.pi-a0+(math.pi+2*a0)*t/na),z) for t in range(na+1)]
    Zs=[.004+.206*t/nz_ for t in range(nz_+1)]; SS=[sec(z) for z in Zs]
    for A,B in zip(SS,SS[1:]):
        for t in range(na): q.quad([A[t],A[t+1],B[t+1],B[t]],pm)
        q.quad([A[na],A[0],B[0],B[na]],pm)
    q.quad(SS[0],pm,[(0,0)]*len(SS[0])); q.quad(SS[-1][::-1],pm,[(0,0)]*len(SS[0])); pt=q.obj('Petrol',smooth=False); pt.parent=o; o.rotation_euler=(math.radians(90+5),0,math.radians(90-32)); o.location=(-.06,.045,z0+.050); bpy.context.view_layer.update(); W=o.matrix_world; lip=W@Vector((0,-.0150,.2165)); by=min((W@v.co).z for v in next(c for c in o.children_recursive if c.name.startswith('Bottle body')).data.vertices); print('LIP',lip[:],by); dp=flat('Petrol drip',(.62,.46,.20),.03,trans=.95,spec=.8)
    c0=W@Vector((0,0,.075)); q_=asset('namaqualand_boulder_05',(0,0,0),20,1.); k=.24/max(q_['dim'][0],q_['dim'][1]); q_.scale=(k,k,k); q_.location=(c0.x,c0.y,-.05); vm=[c for c in o.children_recursive if c.type=='MESH']; bpy.context.view_layer.update(); from mathutils.bvhtree import BVHTree; g_=[]; T_=[]
    for c in q_.children_recursive:
        if c.type=='MESH' and not c.hide_render: T_.append(BVHTree.FromPolygons([c.matrix_world@v.co for v in c.data.vertices],[tuple(p.vertices) for p in c.data.polygons]))
    for t in range(24):
        for u in (-.02,0,.02):
            p=W@Vector((u,-math.sqrt(max(0,(BT.rad(.008+.19*t/23))**2-u*u)),.008+.19*t/23)); hs=[x[0].z for x in (T.ray_cast(Vector((p.x,p.y,1)),Vector((0,0,-1))) for T in T_) if x[0]]; g_+=[p.z-max(hs)] if hs else []
    o.location.z-=min(g_)-.0005; bpy.context.view_layer.update(); W=o.matrix_world; lip=W@Vector((0,-.0150,.2165)); print('REST',min(g_),lip[:]); mt=next(c for c in vm if c.name.startswith('Bottle body')).data.materials[0]; next(n for n in mt.node_tree.nodes if n.type=='MAP_RANGE').inputs['To Min'].default_value=.90
    for ob in q_.children_recursive:
        for sl in ob.material_slots:
            m=sl.material.copy(); bb=next((x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None); sl.link='OBJECT'; sl.material=m
            if bb: [m.node_tree.links.remove(l) for l in list(bb.inputs['Roughness'].links)]; bb.inputs['Roughness'].default_value=.26
    dr=lathe([(0,-.0062),(.0030,-.0050),(.0042,-.0020),(.0036,.0012),(.0020,.0045),(.0008,.0080),(0,.0100)],dp,28,'Drop'); T=[(1,0),(24,.0),(34,.012),(52,lip.z-.004)] if S==114 else [(1,.002),(16,.004),(40,.016),(55,.030)]
    for f,dz in T: dr.location=lip+Vector((0,0,-.004-dz)); dr.keyframe_insert('location',frame=f)
    wt=MB(); wt.cyl((lip.x,lip.y,.0030),(lip.x,lip.y,.0036),.024,dp,48); None
    area((.55,.60,.42),(0,0,.08),EV('KEY',9.),.25,(.66,.82,1)); area((-.6,.35,.30),(0,0,.08),4.,.2,(1,.74,.46)); area((0,-.7,.6),(0,0,.06),1.4,.4,(.7,.82,1)); fog((-1,-.75,0),(1,1.5,.8),.18,(.8,.88,1),.5)
    for r_ in range(26): x,y=random.uniform(-.7,.7),random.uniform(.25,1.3); asset('rock_09',(x,y,hz(x,y)-.01),random.random()*360,random.uniform(.05,.16)*2)
    M=lip
    if S==114: shoot([(1,(M.x+.10,M.y-.50,.22),(M.x*.45,M.y*.35,.095)),(60,(M.x+.10,M.y-.42,.18),(M.x*.62,M.y*.60,.085))],46,3.6,[(1,(0,0,.10)),(24,(0,0,.10)),(60,tuple(M))])
    else: shoot([(1,(M.x+.05,M.y-.17,M.z-.012),(M.x-.004,M.y,M.z-.010)),(55,(M.x+.045,M.y-.16,M.z-.035),(M.x-.002,M.y,M.z-.034))],62,3.6,[(1,tuple(M)),(55,(M.x,M.y,.04))],shake=.0005)
def screen(art,w=.40,h=.30,tilt=8,shift=0.):
    """old lab monitor with a deep bezel; the picture glows and is the only thing it shows"""
    bz=flat('bezel',(.055,.055,.058),.5,noise=.1,bump=.2,nscale=700); e=link(bpy.data.objects.new('Monitor',None)); b=MB(); m_=.028
    for lo,hi in (((-w/2-m_,-.02,-m_),(w/2+m_,.05,0)),((-w/2-m_,-.02,h),(w/2+m_,.05,h+m_)),((-w/2-m_,-.02,0),(-w/2,.05,h)),((w/2,-.02,0),(w/2+m_,.05,h)),((-w/2-m_,.045,-m_),(w/2+m_,.075,h+m_)),((-.04,.03,-.16),(.04,.06,0)),((-.13,-.05,-.17),(.13,.14,-.155))): b.box(lo,hi,bz,0)
    b.obj('Bezel',.004).parent=e; m=picture('Scr',f'{A2}/{art}.png',.2,0,emit=EV('SCR',2.2)); q=MB(); q.quad([(-w/2,0,0),(w/2,0,0),(w/2,0,h),(-w/2,0,h)],m,[(0,0),(1,0),(1,1),(0,1)]); o=q.obj('Picture'); o.parent=e; g=MB(); g.quad([(-w/2,-.004,0),(w/2,-.004,0),(w/2,-.004,h),(-w/2,-.004,h)],glass('Scrglass',.03)); g.obj('Front glass').parent=e; e.location=(0,0,.17); e.rotation_euler=(math.radians(-tilt),0,0); return e
def vial(loc,rz=0,fill=(.30,.12,.03),cap=(.05,.07,.10),label=True,parent=None,tilt=(0,0)):
    g=glass('VialGlass',.01,(.93,.97,.97)); e=link(bpy.data.objects.new('Vial',None)); R=.0062; [setattr(q,'parent',e) for q in (lathe([(0,0),(R-.001,0),(R,.001),(R,.027),(.0048,.030),(.0048,.034)],g,40,'Glass'),lathe([(0,.0012),(R-.0012,.0012),(R-.0011,.014),(0,.0140)],flat('Fluid',fill,.05,trans=.75,spec=.6),32,'Fluid'),lathe([(0,.0325),(.0058,.0325),(.0060,.0335),(.0060,.0405),(.0052,.0415),(.0025,.0412),(0,.0405)],flat('Vcap',cap,.45,noise=.1),36,'Cap'))]
    if label: l=lathe([(R+.00015,.0055),(R+.00015,.0225)],flat('Vlabel',(.62,.61,.57),.85,bump=.2,nscale=900),40,'Label'); l.parent=e
    e.location=loc; e.rotation_euler=(math.radians(tilt[0]),math.radians(tilt[1]),math.radians(rz)); e.parent=parent; return e
def poly_():
    """thin clear polythene: you see through it, soft creased highlights on top"""
    m=bpy.data.materials.new('Polythene'); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; N.clear(); o=N.new('ShaderNodeOutputMaterial'); mx=N.new('ShaderNodeMixShader'); t=N.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(.93,.95,.96,1); g=N.new('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.16; lw=N.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.3; f=N.new('ShaderNodeMath'); f.operation='MULTIPLY_ADD'; f.inputs[1].default_value=.45; f.inputs[2].default_value=.05; tc=N.new('ShaderNodeTexCoord'); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=38; n.inputs['Detail'].default_value=3; L.new(tc.outputs['Object'],n.inputs[0]); b=N.new('ShaderNodeBump'); b.inputs['Strength'].default_value=.35; b.inputs['Distance'].default_value=.002; L.new(n.outputs[0],b.inputs['Height']); L.new(b.outputs[0],g.inputs['Normal']); L.new(b.outputs[0],lw.inputs['Normal']); L.new(lw.outputs['Facing'],f.inputs[0]); L.new(f.outputs[0],mx.inputs[0]); sc().cycles.transparent_max_bounces=24; L.new(t.outputs[0],mx.inputs[1]); L.new(g.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],o.inputs[0]); return m
def gloveblue(): return flat('Nitrile',(.050,.125,.27),.47,noise=.04,nscale=1800,bump=.08,spec=.36)
def bench():
    tp=flat('benchtop',(.46,.48,.49),.30,noise=.05,nscale=30,coat=.15); wl=pbr('painted_plaster_wall',.5,(.44,.50,.53),rough=.8,key='lw'); b=MB(); b.box((-1.6,-.5,-.04),(1.6,.75,0),tp,0); b.box((-1.6,.72,-.04),(1.6,.80,2.2),wl,0); b.box((-1.4,.50,.62),(1.4,.74,.64),flat('shelf',(.40,.43,.45),.5),0); b.obj('Bench',.003)
    for i,(n_,x,s) in enumerate((('chemistry_set',.75,.9),)): asset(n_,(x,.56,.64),0,s*.8)
def lab(S,G):
    use(G)
    if S in(126,127,138,139,140): world((.45,.60,.80),.05); bench()
    if S==126:
        sm=screen('scr_iso',.42,.42*.6); sm.location=(.16,.34,.17); asset('industrial_microscope',(-.52,.30,0),200,1.0); rk=flat('rack',(.10,.22,.30),.5); b=MB(); b.box((-.20,-.02,.0),(.06,.07,.004),rk,0); b.box((-.20,-.02,.022),(.06,.07,.025),rk,0); [b.box((x,-.02,0),(x+.004,.07,.025),rk,0) for x in(-.20,.056)]; b.obj('Vial rack',.001); r=random.Random(4)
        for i in range(8):
            for j in range(3):
                if r.random()<.86: vial((-.183+i*.031,-.002+j*.027,.004),r.random()*360,cap=((.05,.07,.10),(.32,.04,.03),(.42,.42,.40))[r.randrange(3)],fill=(.34,.17,.05) if r.random()<.6 else (.50,.48,.40))
        page('rep_2',.21,.297,(.44,.0,.0005),-14,seed=4) if 0 else None; area((-.7,-.3,1.0),(0,.05,0),EV('KEY',15.),.35,(.86,.94,1)); area((.8,-.2,.6),(0,.1,.1),2.5,.3,(1,.86,.68)); shoot([(1,(-.34,-.52,.27),(.03,.14,.135)),(66,(-.26,-.48,.25),(.05,.14,.140))],30,2.8,[(1,(-.08,.02,.03)),(30,(-.08,.02,.03)),(66,(.12,.33,.26))])
    elif S==127:
        import glovehand as GH; v=vial((0,0,.140),20,tilt=(-5,-9)); v.keyframe_insert('rotation_euler',frame=1); v.rotation_euler[2]=math.radians(44); v.keyframe_insert('rotation_euler',frame=50); v.rotation_euler[2]=math.radians(33); bpy.context.view_layer.update(); g=tuple(v.matrix_basis@Vector((0,0,.0215))); ax=(v.matrix_basis.to_3x3()@Vector((0,0,-1))).normalized(); ps=dict(index=(54,48,16),middle=(58,52,20),ring=(64,56,26),little=(70,56,28)); w_,f_,p_=GH.hold(g,tuple(ax),(1,-.25,0),ps,.0120); hand('R',w_,f_,p_,70,.95,46,sleeve='white',mat=gloveblue(),knitted=True,elbow=tuple(Vector(w_)+Vector((.27,.10,.10))),pinch=g,gap=.0120,pose=ps); sm=screen('scr_iso',.42,.25); sm.location=(-.20,.46,.10); area((-.35,.05,.42),(0,0,.16),3.0,.14,(.90,.96,1)); area((.25,-.30,.34),(0,0,.17),1.4,.16,(1,.90,.78)); shoot([(1,(-.065,-.400,.196),(.008,.02,.184)),(50,(-.045,-.355,.188),(.006,.02,.180))],56,3.4,[(1,(0,-.004,.168))],shake=.0005)
    elif S in(138,139):
        sm=screen('scr_dna',.44,.264,4); bpy.context.view_layer.update(); W=sm.matrix_world; at=lambda x,z:tuple(W@Vector((x,-.004,z))); area((-.6,-.3,.8),(0,0,.25),1.6,.3,(.6,.8,1)); area((.7,-.4,.5),(0,0,.25),.8,.3,(1,.8,.6)); [vial((-.27+.03*k,-.10,0),k*50) for k in range(3)]
        if S==138: shoot([(1,(-.20,-.60,.34),at(-.01,.138)),(81,(-.13,-.45,.32),at(.0,.136))],36,2.8,[(1,at(0,.13)),(81,at(.02,.12))])
        else: shoot([(1,(.02,-.26,.27),at(.07,.060)),(58,(.06,-.22,.25),at(.09,.050))],52,2.6,[(1,at(.07,.06)),(58,at(.09,.05))],shake=.0008)
    elif S==140:                                             # the glow on a white sleeve and a sealed sample bag
        sm=screen('scr_dna',.44,.264,4); sm.rotation_euler=(math.radians(-4),0,math.radians(28)); sm.location=(-.22,.26,.17); hand('R',(.135,-.055,.062),(-.92,.36,-.20),(-.10,-.45,-.88),58,.85,40,sleeve='white',mat=gloveblue(),knitted=True,elbow=(.52,-.30,.16),pinch=(-.018,.009,.0215)); pg=poly_(); import mathutils; m=MB(); n=40
        def z_(u,v,t): e_=min(u,1-u,v,1-v); return .002+t*.0055*min(1,e_*6)*(1+.5*mathutils.noise.noise(Vector((u*5,v*6,t*3))))
        for t in(0,1):
            for i in range(n):
                for j in range(n): m.quad([(-.045+.09*u,-.065+.13*v,z_(u,v,t)) for u,v in ((i/n,j/n),((i+1)/n,j/n),((i+1)/n,(j+1)/n),(i/n,(j+1)/n))],pg)
        o=m.obj('Sample bag',smooth=True); import bmesh; bm_=bmesh.new(); bm_.from_mesh(o.data); bmesh.ops.remove_doubles(bm_,verts=bm_.verts,dist=.00001); bmesh.ops.recalc_face_normals(bm_,faces=bm_.faces); [setattr(f_,'smooth',True) for f_ in bm_.faces]; bm_.to_mesh(o.data); bm_.free(); o.location=(-.055,-.005,0); o.rotation_euler=(0,0,math.radians(16)); bpy.context.view_layer.update(); PI=o.matrix_world.inverted()@Vector((-.018,.009,.0215)); cz=z_(min(1,max(0,(PI.x+.045)/.09)),min(1,max(0,(PI.y+.065)/.13)),.5); LF=lambda x,y:(PI.z-cz)*math.exp(-((x-PI.x)**2+(y-PI.y)**2)/(2*.021**2)); [setattr(v_.co,'z',v_.co.z+LF(v_.co.x,v_.co.y)) for v_ in o.data.vertices]; print('BAG',PI[:]); q=MB(); q.box((-.045,.048,.0055),(.045,.060,.0075),flat('Seal',(.40,.03,.02),.5),0); bl=flat('BagLab',(.62,.61,.57),.85,bump=.2,nscale=900); q.keepn=1; [q.quad([(x,y,z_((x+.045)/.09,(y+.065)/.13,1)+.0002) for x,y in ((x0,y0),(x0+.0026,y0),(x0+.0026,y0+.0021),(x0,y0+.0021))],bl) for x0 in [-.040+.0026*k for k in range(21)] for y0 in [-.052+.0021*k for k in range(18)]]; w_=q.obj('Seal strip'); w_.parent=o; [setattr(v_.co,'z',v_.co.z+LF(v_.co.x,v_.co.y)) for v_ in w_.data.vertices]; v=vial((0,.015,.0095),0,tilt=(0,90)); v.parent=o; v.location=(-.026,.024,.0072)
        area((-.45,.10,.42),(-.02,-.02,.03),EV('KEY',5.2),.35,(.45,.85,.80)); area((.6,.25,.5),(.05,-.05,.03),1.5,.25,(1,.78,.55)); area((-.10,-.45,.10),(.02,-.02,.04),.9,.30,(.70,.90,1)); shoot([(1,(-.02,-.40,.23),(-.0,.0,.035)),(72,(-.08,-.37,.21),(-.01,.0,.035))],46,2.8,[(1,(-.03,-.05,.02)),(72,(-.04,-.03,.02))])
    elif S in(124,125):                                      # the boxes are opened under bright light
        world((.70,.82,1.0),.045); tb=flat('exam',(.52,.54,.55),.34,noise=.05,nscale=20); b=MB(); b.box((-1.5,-.7,-.04),(1.5,.9,0),tb,0); b.obj('Exam table',.004); box_('box_1',(0,.10,0),-6,lid=False); [box_('box_0' if k else 'box_4',(x,y,0),r) for k,(x,y,r) in enumerate(((.62,.32,14),(-.66,.36,-12)))]; Zt=.255
        st=flat('shelfsteel',(.20,.23,.24),.5,.6,noise=.3,nscale=30); b=MB(); [b.box((x-.02,1.75,-.8),(x+.02,1.79,2.2),st,2) for x in (-2.1,-.7,.7,2.1)]; [b.box((-2.2,1.72,z-.03),(2.2,2.25,z),st,0) for z in (-.02,.48,.98,1.48)]; b.box((-4,2.5,-1),(4,2.6,3),flat('archwall',(.16,.19,.20),.9),0); b.obj('Steel shelves',.002); rs=random.Random(8); [box_(('box_0','box_4','box_2')[rs.randrange(3)] if 0 else ('box_0' if rs.random()<.5 else 'box_4'),(x+rs.uniform(-.02,.02),1.98+rs.uniform(-.04,.03),z+.002),rs.uniform(-4,4)) for z in (-.02,.48,.98) for x in (-1.75,-1.28,-.45,.02,.46,1.0,1.45,1.9) if rs.random()<.86]; area((1.6,1.0,2.1),(.6,2.,.7),26.,.3,(1,.66,.34)); area((-1.9,1.1,2.1),(-.9,2.,.6),14.,.3,(.62,.80,1))
        for k,(x,y,r) in enumerate(((-.05,.12,-5),(.03,.10,3),(-.01,.09,-7))): folder((x,y,Zt-.075+k*.012),r+90,w=.30,h=.22,open_=False)
        G_=bpy.data.objects.new('fill',None); page('cover',.24,.33,(0,.10,Zt-.050),84,seed=3); [page('rep_1',.21,.297,(.01,.10,Zt-.056-.003*k),80+4*k,seed=k) for k in range(3)]
        cb=pbr('grey_plaster',1.1,(.36,.25,.14),rough=.95,bump=.3,sat=.2,key='archbox'); L_=link(bpy.data.objects.new('LidUp',None)); q=MB(); w,d,t=.39,.41,.004; q.box((-w/2,-d/2,.041),(w/2,d/2,.045),cb,0); [q.box(a,c,cb,0) for a,c in (((-w/2,-d/2,0),(w/2,-d/2+t,.045)),((-w/2,d/2-t,0),(w/2,d/2,.045)),((-w/2,-d/2,0),(-w/2+t,d/2,.045)),((w/2-t,-d/2,0),(w/2,d/2,.045)))]; q.obj('Lid held',.0015).parent=L_
        hs=[]                                                        # thumb flat on top of the lid, four fingers under its rim: how a deep box lid is lifted
        import glovehand as GH; ps=dict(index=(16,20,8),middle=(18,21,9),ring=(21,23,10),little=(21,24,11))
        for sd,x_ in (('L',-1),('R',1)): m_=Vector((x_,1,1)); w_,f_,p_=[tuple(Vector(q)*m_) for q in GH.hold((.164,-.045,.0225),(-1,.16,.10),(0,0,1),ps,.0460)]; pn=(x_*.164,-.045,.0225); print('GRIP',sd,'wrist',[round(c,3) for c in w_],'hand',[round(c,2) for c in f_],'palm',[round(c,2) for c in p_]); hs.append(hand(sd,w_,f_,p_,40,.8,26,sleeve='white',mat=gloveblue(),knitted=True,elbow=tuple(Vector(w_)+(-Vector(f_).normalized()*.85+Vector((x_*.62,-.42,.28)).normalized()*.15)*.30),pinch=pn,gap=.0460,pose=ps,wr=.0345))
        for h_ in hs: h_.parent=L_
        for f,z,a in ((1,.262,0),(30,.335,-7),(60,.42,-16)): L_.location=(0,.10+.03*(z-.225)/.2,z); L_.rotation_euler=(math.radians(a),0,math.radians(-6)); L_.keyframe_insert('location',frame=f); L_.keyframe_insert('rotation_euler',frame=f)
        area((-.95,.75,1.05),(0,.05,.30),EV("KEY",36.),.30,(1,.90,.76)); area((1.1,.85,.9),(0,.1,.3),22,.3,(.62,.80,1)); area((.2,-1.0,.9),(0,.1,.25),2.2,.6,(.80,.90,1)); fog((-1.4,-.65,0),(1.4,.85,1.2),.035,(.92,.97,1),.5)
        if S==124: shoot([(1,(.10,-1.15,.66),(.0,.06,.28)),(60,(.04,-1.0,.68),(.0,.06,.30))],40,3.2,[(1,(0,-.10,.28)),(60,(0,-.10,.32))])
        else: area((0,.12,.21),(0,.10,1),2.6,.30,(1,.97,.90)); shoot([(1,(-.34,-.66,.50),(.05,.04,.25)),(56,(-.28,-.60,.54),(.06,.04,.29))],39,5.6,[(1,(.12,-.05,.28)),(56,(.12,-.05,.33))])
def home(S,G):
    """131, 133, 134, 135: a German street through the glass, children's coats on hooks; a child's shoe and an empty frame"""
    use(G); world((.55,.60,.70),.08); wp=pbr('quatrefoil_jacquard_fabric',1.4,(.42,.36,.24),rough=.95,bump=.25,sat=.5,key='hwp'); pn=pbr('white_planks_clean',1.2,(.36,.33,.26),rough=.6,bump=.5,key='hpn'); wd=pbr('dark_wood',.8,(.55,.42,.34),rough=.5,key='hwd'); br=flat('hbr',(.45,.31,.12),.35,1,noise=.2)
    if S==131:
        import street; b=MB(); b.box((-.2,1.0,0),(3.2,1.12,1.15),pn,2); b.box((-.2,1.0,1.15),(3.2,1.12,2.7),wp,0); b.box((-.2,.975,1.12),(3.2,1.0,1.18),wd,0); b.box((.10,.965,1.50),(1.95,1.0,1.60),wd,0); b.box((-2.6,-3,-.05),(3.2,1.1,0),pbr('dark_wood',.7,(.45,.36,.28),rough=.5,key='hfl'),0)
        for x in (.32,.78,1.24,1.70): b.cyl((x,.97,1.55),(x,.90,1.55),.007,br,12); b.cyl((x,.90,1.55),(x,.885,1.585),.006,br,12); b.cyl((x,.885,1.583),(x,.885,1.595),.010,br,14)
        f=pn; b.box((-2.4,1.0,0),(-1.85,1.12,2.7),wp,2); b.box((-.35,1.0,0),(-.2,1.12,2.7),wd,2); b.box((-1.85,1.0,0),(-.35,1.12,.55),pn,2); b.box((-1.85,1.0,2.25),(-.35,1.12,2.7),wp,0)
        for lo,hi in (((-1.85,1.02,.55),(-1.78,1.08,2.25)),((-.42,1.02,.55),(-.35,1.08,2.25)),((-1.13,1.02,.55),(-1.07,1.08,2.25)),((-1.85,1.02,.55),(-.35,1.08,.62)),((-1.85,1.02,2.18),(-.35,1.08,2.25)),((-1.85,1.03,1.55),(-.35,1.07,1.60))): b.box(lo,hi,pn,2)
        b.obj('Hall wall',.003); g=MB(); g.quad([(-1.85,1.05,.55),(-.35,1.05,.55),(-.35,1.05,2.25),(-1.85,1.05,2.25)],glass('Pane',.02)); g.obj('Pane')
        for k,(x,mk,w) in enumerate(((.78,'coat',.52),(1.24,'jumper',.50))):
            o=getattr(G_mod,mk)((0,0,0),0); fit(o,(x,.90,1.05 if k==0 else 1.22),0,w); bpy.context.view_layer.update(); P=[c.matrix_world@Vector(q) for c in o.children_recursive if c.type=='MESH' for q in c.bound_box]; cy=max(p.y for p in P); s_=o.scale[0]; o.rotation_euler=(math.radians(90),0,0); bpy.context.view_layer.update(); P=[c.matrix_world@Vector(q) for c in o.children_recursive if c.type=='MESH' for q in c.bound_box]; o.location+=Vector((x-(min(p.x for p in P)+max(p.x for p in P))/2,.955-max(p.y for p in P),1.585-max(p.z for p in P)))
        M=street.mats(); M['_sill']=[]; M['nightroom']=flat('nr',(.02,.022,.026),.6); M['lace_lit']=M['lace']; h=street.house(1,0,2.5,5.2,M,'ochre',5.2,(4.2,),[(.95,1.35),(2.6,1.35),(.95,3.45),(2.6,3.45),(4.1,3.45)],[],'door2'); h.matrix_world=Matrix.Translation((-7.6,4.4,-.7))@Matrix.Rotation(math.radians(0),4,'Z')@Matrix.Rotation(math.radians(180),4,'Z'); q=MB(); q.box((-16,1.6,-.8),(7,9,-.7),pbr('cobblestone_floor_04',.5,(.40,.40,.40),rough=.5,key='gs'),0); q.quad([(-40,14,-1),(10,14,-1),(10,14,12),(-40,14,12)],flat('hazesky',(.5,.55,.6),1,emit=1.6,ecol=(.80,.88,1))); q.obj('Street')
        area((-1.1,3.2,3.4),(-1.1,6,1.0),900,2.,(.86,.92,1)); area((-1.1,1.6,1.9),(.8,.2,.9),EV('KEY',260.),1.0,(.84,.92,1)); area((-.35,.45,1.75),(1.1,.92,1.25),EV('RAKE',16.),.22,(.80,.90,1)); area((-3.2,3.6,3.2),(-7.6,4.6,1.6),EV('STREET',420.),1.,(.86,.92,1)); area((2.5,.2,2.1),(1.1,1.,1.2),EV('FILL',11.),.25,(1,.68,.38)); area((-.9,.1,2.2),(1.05,.95,1.2),EV('S',14.),.4,(.84,.92,1)); fog((-2.4,-2.5,0),(3,.99,2.6),.014,(1,.97,.9),.4); fog((-9,1.7,-.7),(7,13,8),.06,(.85,.90,1),.3); shoot([(1,(1.95,-.62,1.34),(.58,1.0,1.24)),(82,(1.72,-.48,1.32),(.60,1.0,1.24))],32,2.8,[(1,(1.0,.9,1.3)),(82,(1.0,.9,1.3))])
    else:
        table('wood_table_worn',1.0,(.36,.31,.28),.7); import kidboot; shoe=kidboot.boot(); shoe.scale=(.92,)*3; shoe.location=(-.105,-.030,0); shoe.rotation_euler=(0,0,math.radians(38)); fr=frame(); fr.location=(.085,.095,0); fr.rotation_euler=(0,0,math.radians(-14)); G_mod.folded((.02,.20,0),6,flat('linenH',(.40,.36,.29),.95,bump=.5,nscale=500),.62,.30,1,.002,4) if 0 else None
        b=MB(); b.box((-2,1.1,-.5),(2,1.2,2.5),wp,2); b.obj('Back wall'); bpy.context.view_layer.update(); W=fr.matrix_world
        if S==133:
            area((-.95,-.10,.62),(0,.03,.08),EV('KEY',17.),.34,(.74,.86,1)); area((.7,.5,.55),(0,0,.08),10.,.25,(1,.72,.42)); area((.1,-.9,.5),(0,.05,.1),.8,.5,(.8,.88,1)); area((-.6,.3,1.3),(0,1.1,.5),20,.4,(1,.72,.45)); dustfog(.12); shoot([(1,(-.05,-.74,.30),(-.005,.03,.095)),(72,(-.03,-.60,.26),(-.005,.03,.095))],46,3.2,[(1,(-.10,-.06,.04)),(72,(.08,.07,.12))])
        elif S==134:
            C=Vector((.30,-.36,.22)); F=W@Vector((0,0,.115)); n_=(W.to_3x3()@fr['n'].to_track_quat('Z','Y').to_matrix()@Vector((0,0,1))) if 0 else (W.to_3x3()@Vector(fr['n'])).normalized(); d=(F-C).normalized(); r_=d-2*d.dot(n_)*n_; P=F+r_*1.5; u=Vector((0,0,1)); x=r_.cross(u).normalized(); u=x.cross(r_).normalized(); m=flat('winref',(.7,.8,1),1,emit=EV('WIN',3.2),ecol=(.72,.84,1)); q=MB()
            for a,c in ((-.33,-.02),(.02,.33)):
                for e_,h_ in ((-.42,-.03),(.02,.42)): q.quad([tuple(P+x*a+u*e_),tuple(P+x*c+u*e_),tuple(P+x*c+u*h_),tuple(P+x*a+u*h_)],m)
            o=q.obj('Window'); area((-.7,-.3,.6),tuple(F),8.,.3,(.74,.86,1)); area((.55,.5,.5),tuple(F),7.,.2,(1,.72,.42)); dustfog(.10); C2=C+Vector((-.03,-.03,.012)); shoot([(1,tuple(C),tuple(F)),(85,tuple(C2),tuple(F+Vector((-.01,0,.006))))],58,4.0,[(1,tuple(F)),(85,tuple(F))])
        else:
            area((-.75,.30,.34),(-.10,-.03,.04),EV('KEY',11.),.20,(.74,.86,1)); area((-.35,-.50,.30),(-.1,-.03,.04),2.4,.25,(.80,.88,1)); area((.5,-.25,.35),(-.1,-.03,.04),4.,.2,(1,.74,.46)); motes((-.3,-.3,.01),(.1,.1,.25),160); dustfog(.14); shoot([(1,(-.04,-.40,.085),(-.105,-.03,.055)),(60,(-.10,-.37,.078),(-.105,-.03,.055))],58,5.0,[(1,(-.100,-.055,.06)),(60,(-.105,-.055,.06))])
def childshoe(k=.72):
    """a worn laced child's shoe, taken off its owner and set down empty"""
    import cast; a=cast.actor('daughter_older',(0,0,0),0); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); r=link(bpy.data.objects.new('Shoe',None)); L=[]; lt=pbr('brown_leather',5.,(.34,.17,.09),rough=.62,bump=.8,key='kidshoe') if os.path.exists(f'{A}/tex/brown_leather') else flat('kidshoe',(.12,.050,.026),.55,noise=.55,nscale=26,bump=.7,spec=.4); du=flat('dustlace',(.30,.25,.19),.95,bump=.6,nscale=1400)
    for o in list(a.children):
        t=o.name.split('.')[0]
        if t in('Shoe L','Sole L','Laces L','Eyelets L'):
            ev=o.evaluated_get(dg); me=bpy.data.meshes.new_from_object(ev,depsgraph=dg); n=link(bpy.data.objects.new('Kid '+t,me)); n.matrix_world=o.matrix_world.copy(); L.append(n)
            if t=='Shoe L': me.materials.clear(); me.materials.append(lt)
            if t=='Laces L': me.materials.clear(); me.materials.append(du)
    for o in list(a.children)+[a]: bpy.data.objects.remove(o,do_unlink=True)
    bpy.context.view_layer.update(); V=[n.matrix_world@v.co for n in L for v in n.data.vertices]; c=Vector(((min(v.x for v in V)+max(v.x for v in V))/2,(min(v.y for v in V)+max(v.y for v in V))/2,min(v.z for v in V)))
    for n in L: n.data.transform(Matrix.Scale(k,4)@Matrix.Translation(-c)@n.matrix_world); n.matrix_world=Matrix(); n.parent=r
    sh=next(n for n in L if 'Shoe' in n.name); zt=max(v.co.z for v in sh.data.vertices); print('SHOE',[round(x,3) for x in sh.dimensions],zt); return r
def frame(w=.150,h=.200,lean=12):
    """a standing photo frame: thin brass edge on dark wood, an empty mount card behind the glass"""
    wd=pbr('dark_wood',2.2,(.50,.38,.30),rough=.42,key='frw'); br=flat('frb',(.46,.32,.13),.32,1,noise=.25,nscale=90); cd=flat('mount',(.46,.42,.33),.92,noise=.10,nscale=30,bump=.25); in_=flat('empty',(.20,.175,.135),.95,noise=.22,nscale=14,bump=.2); e=link(bpy.data.objects.new('Frame',None)); q=link(bpy.data.objects.new('FrameTilt',None)); q.parent=e; m=.021; b=MB()
    for lo,hi in (((-w/2-m,-.012,0),(w/2+m,.004,m)),((-w/2-m,-.012,h+m),(w/2+m,.004,h+2*m)),((-w/2-m,-.012,m),(-w/2,.004,h+m)),((w/2,-.012,m),(w/2+m,.004,h+m))): b.box(lo,hi,wd,0 if hi[0]-lo[0]>.1 else 2)
    b.box((-w/2-.01,.0035,.008),(w/2+.01,.0065,h+2*m-.008),wd,0); b.obj('Moulding',.0022).parent=q; b=MB()
    for lo,hi in (((-w/2,-.0135,m-.0005),(w/2,-.0095,m+.0025)),((-w/2,-.0135,h+m-.0025),(w/2,-.0095,h+m+.0005)),((-w/2-.0005,-.0135,m),(-w/2+.0025,-.0095,h+m)),((w/2-.0025,-.0135,m),(w/2+.0005,-.0095,h+m))): b.box(lo,hi,br,0)
    b.obj('Brass').parent=q; b=MB(); c_=.022
    for lo,hi in (((-w/2,-.0030,m),(w/2,-.0018,m+c_)),((-w/2,-.0030,h+m-c_),(w/2,-.0018,h+m)),((-w/2,-.0030,m+c_),(-w/2+c_,-.0018,h+m-c_)),((w/2-c_,-.0030,m+c_),(w/2,-.0018,h+m-c_))): b.box(lo,hi,cd,0)
    b.box((-w/2,-.0012,m),(w/2,-.0002,h+m),in_,0); b.obj('Mount').parent=q; b=MB(); b.quad([(-w/2,-.0052,m),(w/2,-.0052,m),(w/2,-.0052,h+m),(-w/2,-.0052,h+m)],glass('FrGlass',.015)); b.obj('Glass').parent=q
    b=MB(); b.quad([(-.028,.006,h*.70),(.028,.006,h*.70),(.036,.085,.0),(-.036,.085,.0)],wd); s_=b.obj('Strut'); s_.modifiers.new('s','SOLIDIFY').thickness=.003; s_.parent=q; q.rotation_euler=(math.radians(-lean),0,0); q.location=(0,0,.0022); s_.rotation_euler=(math.radians(-6),0,0); e['n']=[0,-math.cos(math.radians(lean)),math.sin(math.radians(lean))]; return e
