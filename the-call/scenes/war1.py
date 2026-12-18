# Act 1 rebuild (Rajiv, 18 Dec): a new picture for each sentence about the 1971 war, instead of one map.
# W1a/W1b Delhi room, May 1971 (calendar, radio) | W2 Bengali fighters at a dusk riverbank (dramatised)
# W3 refugees on an embankment road | W4 night border camp, crates handed over (dramatised) | W5 Delhi news stand
# Assets: Poly Haven (CC0), MakeHuman (CC0). All paper text is drawn here; no real mastheads.
import bpy, sys, os, math, random
sys.path.insert(0, os.path.dirname(__file__))
_src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'acts.py')).read().split('\n')
_cut=[i for i,l in enumerate(_src) if l.startswith('SEAT_HANDS=')][0]
exec('\n'.join(_src[:_cut+1]).replace("SHOT=A.get('shot','G1')","SHOT=A.get('shot','W1a')").replace("'/home/user/call/test/a_'","'/home/user/call/test/w_'"))
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from mathutils import Matrix
lib2.fnt=bpy.data.fonts.load('/home/user/fonts/Oswald.ttf')
DUR.update({'W1a':4.0,'W1b':4.0,'W2':4.6,'W3':4.8,'W4':4.4,'W5':4.8})
EXPO.update({'W2':0.0,'W4':0.3})
if SHOT in EXPO and A.get('expo') is None: s.view_settings.exposure=EXPO[SHOT]
ZF=0.818   # figure origin sits this far above its soles
HERE=os.path.dirname(os.path.abspath(__file__)); PT=os.path.join(HERE,'ptex','w'+str(os.getpid())); os.makedirs(PT,exist_ok=True)
def _font(n,sz): return ImageFont.truetype('/home/user/fonts/'+n,sz)

def dusk_sky(elev=2.0,rot=90,strength=0.35):
    w=bpy.data.worlds.new('dusk'); bpy.context.scene.world=w; w.use_nodes=True; nt=w.node_tree; N=nt.nodes
    sk=N.new('ShaderNodeTexSky'); sk.sky_type='MULTIPLE_SCATTERING'; sk.sun_elevation=math.radians(elev); sk.sun_rotation=math.radians(rot); sk.air_density=2.5
    for nm in ('aerosol_density','dust_density','ozone_density'):
        if hasattr(sk,nm) and nm!='ozone_density': setattr(sk,nm,4.0)
    nt.links.new(sk.outputs[0],N['Background'].inputs[0]); N['Background'].inputs[1].default_value=strength; return w
# ------------------------------------------------------------------ people: pose once, bake to a still mesh, place many times
def bake(arm,key,recolor=None,hair_keep=True):
    arm.location=(0,0,0); arm.rotation_euler=(0,0,0); objmode(); bpy.context.view_layer.update()
    dg=bpy.context.evaluated_depsgraph_get()
    col=bpy.data.collections.new(key); bpy.context.scene.collection.children.link(col)
    parts=[bpy.data.objects[n] for n in arm['parts']]; zmin=1e9
    for o in parts:
        me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg)
        no=bpy.data.objects.new(o.name+'_b',me); no.matrix_world=o.matrix_world.copy(); col.objects.link(no)
        zmin=min(zmin,min((no.matrix_world@v.co).z for v in me.vertices))
        if recolor and o is not parts[0] and 'shoe' not in o.name and 'hair' not in o.name:
            me.materials.clear(); me.materials.append(recolor)
    hands={X:bone_w(arm,'hand.'+X) for X in 'LR'}; head=FG.bone_world(arm,'head',True); neck=FG.bone_world(arm,'neck',False)
    hip=FG.bone_world(arm,'hips',False); ank=FG.bone_world(arm,'foot.L',False); knee=FG.bone_world(arm,'shin.L',False)
    for o in parts+[arm]: bpy.data.objects.remove(o,do_unlink=True)
    bpy.context.view_layer.layer_collection.children[key].exclude=True
    def put(loc,rz=0.0,sc=1.0):
        e=bpy.data.objects.new(key+'_i',None); e.instance_type='COLLECTION'; e.instance_collection=col
        bpy.context.scene.collection.objects.link(e); e.location=loc; e.rotation_euler=(0,0,math.radians(rz)); e.scale=(sc,sc,sc); return e
    def add(o):
        for c in list(o.users_collection): c.objects.unlink(o)
        col.objects.link(o)
    put.hands=hands; put.head=head; put.neck=neck; put.hip=hip; put.ank=ank; put.knee=knee; put.zf=-zmin; put.add=add; put.col=col
    return put
def bone_w(arm,bn): return (FG.bone_world(arm,bn,False)+FG.bone_world(arm,bn,True))/2
def at(e,p):   # a point given in a figure's own space, in the world
    bpy.context.view_layer.update(); return e.matrix_world@Vector(p)
CLOTH=[('male_casualsuit01','male_casualsuit01.mhclo'),('male_casualsuit03','male_casualsuit03.mhclo'),('male_casualsuit05','male_casualsuit05.mhclo'),('male_worksuit01','male_worksuit01.mhclo')]
def person(name,k,tint,shoes=1,rough=0.85,hsv=None):
    f,c=CLOTH[k]; it=[(f,c,tint,rough,0.25,hsv)]
    if shoes: it.append((f'shoes0{shoes}',f'shoes0{shoes}.mhclo',None,0.5))
    return FG.dress(name,it)
def walk(ph_=0.0,sw=1.0):
    """one moment of a slow walk; ph_ in -1..1 picks which leg is forward"""
    a=0.32*sw*ph_
    return {**FG.ARMS_DOWN,'thigh.L':('aim',(0.05,-a,-1)),'thigh.R':('aim',(-0.05,a,-1)),
            'shin.L':('aim',(0.02,0.08+max(0,-a)*0.9,-1)),'shin.R':('aim',(-0.02,0.08+max(0,a)*0.9,-1)),
            'uarm.L':('aim',(0.14,a*0.5,-1)),'uarm.R':('aim',(-0.14,-a*0.5,-1)),'chest':('rot',(1,0,0),4),'head':('rot',(1,0,0),6)}
def sack(name,loc,size,m,rz=0):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.5,segments=16,ring_count=10,location=loc); o=bpy.context.object; o.name=name
    o.scale=size; o.rotation_euler=(0,0,math.radians(rz)); bpy.ops.object.shade_smooth()
    d=o.modifiers.new('d','DISPLACE'); t=bpy.data.textures.new(name+'t','CLOUDS'); t.noise_scale=0.25; d.texture=t; d.strength=0.06
    o.data.materials.append(m); return o
def cloth_mat(name,col,col2=None,scale=0.06):
    m=bpy.data.materials.new(name); nt=m.node_tree; N=nt.nodes; b=N['Principled BSDF']; b.inputs['Roughness'].default_value=0.95; b.inputs['Sheen Weight'].default_value=0.08
    if col2:
        tc=N.new('ShaderNodeTexChecker'); tc.inputs['Scale'].default_value=1/scale; tc.inputs['Color1'].default_value=(*col,1); tc.inputs['Color2'].default_value=(*col2,1)
        tco=N.new('ShaderNodeTexCoord'); nt.links.new(tco.outputs['Object'],tc.inputs['Vector']); nt.links.new(tc.outputs['Color'],b.inputs['Base Color'])
    else: b.inputs['Base Color'].default_value=(*col,1)
    return m
def rifle(name,p0,p1,m_wood,m_steel):
    """a plain bolt-action rifle laid from p0 (butt) to p1 (muzzle)"""
    d=(p1-p0); L=d.length; q=d.to_track_quat('X','Z'); objs=[]
    for nm,frac0,frac1,w,h,mm in (('stock',0.0,0.62,0.045,0.07,m_wood),('fore',0.62,0.8,0.035,0.045,m_wood),('barrel',0.6,1.0,0.016,0.016,m_steel)):
        c=p0+d*((frac0+frac1)/2); o=sbox(name+nm,(L*(frac1-frac0),w,h),tuple(c),mm); o.rotation_mode='QUATERNION'; o.rotation_quaternion=q; objs.append(o)
    return objs
def smoke(name,loc,size,dens,col=(0.32,0.3,0.3),scale=1.2):
    st=sbox(name,size,loc); sm=bpy.data.materials.new(name); nt=sm.node_tree; N=nt.nodes; N.remove(N['Principled BSDF'])
    v=N.new('ShaderNodeVolumePrincipled'); nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=scale; nz.noise_dimensions='4D'
    mr=N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=0.48; mr.inputs['From Max'].default_value=0.72; mr.inputs['To Max'].default_value=dens
    gr=N.new('ShaderNodeTexGradient'); gr.gradient_type='SPHERICAL'; tco=N.new('ShaderNodeTexCoord'); vm=N.new('ShaderNodeVectorMath'); vm.operation='SCALE'; vm.inputs['Scale'].default_value=2.0; nt.links.new(tco.outputs['Object'],vm.inputs[0]); nt.links.new(vm.outputs[0],gr.inputs['Vector'])
    mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; nt.links.new(mr.outputs[0],mu.inputs[0]); nt.links.new(gr.outputs['Fac'],mu.inputs[1])
    nt.links.new(nz.outputs['Fac'],mr.inputs['Value']); nt.links.new(mu.outputs[0],v.inputs['Density']); v.inputs['Color'].default_value=(*col,1)
    nt.links.new(v.outputs[0],N['Material Output'].inputs['Volume']); st.data.materials.append(sm); return nz
def water(name,size,loc,col=(0.05,0.07,0.07),rough=0.06):
    o=box(name,size,loc); m=bpy.data.materials.new(name); nt=m.node_tree; N=nt.nodes; b=N['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough
    nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=6; bm=N.new('ShaderNodeBump'); bm.inputs['Strength'].default_value=0.08
    nt.links.new(nz.outputs['Fac'],bm.inputs['Height']); nt.links.new(bm.outputs['Normal'],b.inputs['Normal']); o.data.materials.append(m); return o
def calendar_img(path):
    W,H=900,1250; im=PP._paper_base(W,H,7,(200,190,166),0.9).convert('RGBA'); d=ImageDraw.Draw(im)
    d.rectangle((0,0,W,330),fill=(122,34,30,255))
    f=_font('Oswald.ttf',150); tw=d.textlength('MAY 1971',font=f); d.text(((W-tw)/2,70),'MAY 1971',font=f,fill=(244,236,220,255))
    fw=_font('CourierPrime-Bold.ttf',44); fd=_font('Oswald.ttf',78)
    days='SMTWTFS'; cw=(W-80)/7
    for i,c in enumerate(days): d.text((40+i*cw+cw/2-14,360),c,font=fw,fill=(150,32,28,255) if i==0 else (40,36,34,255))
    for n in range(1,32):
        k=n+5; r,c=divmod(k,7); x=40+c*cw; y=440+r*135   # 1 May 1971 was a Saturday
        d.text((x+cw/2-d.textlength(str(n),font=fd)/2,y),str(n),font=fd,fill=(150,32,28,255) if c==0 else (34,32,30,255))
        d.line([(x+6,y+120),(x+cw-6,y+120)],fill=(120,110,100,120),width=2)
    im=im.convert('RGB').filter(ImageFilter.GaussianBlur(0.5)); im.save(path); return path
def paper_img(path,lines,seed=3,W=1000,H=1350):
    """a folded news sheet with no masthead: date line, big headline, columns of grey type"""
    im=PP._paper_base(W,H,seed,(214,208,190),0.7).convert('RGBA'); d=ImageDraw.Draw(im); r=random.Random(seed)
    d.text((60,40),'NEW DELHI   ·   MAY 1971   ·   EVENING EDITION',font=_font('CourierPrime-Bold.ttf',30),fill=(40,38,36,255)); d.line([(50,92),(W-50,92)],fill=(30,30,30,255),width=4)
    y=120
    for txt,sz in lines:
        f=_font('Oswald.ttf',sz)
        for ln in PP._wrap(d,txt,f,W-120): d.text((60,y),ln,font=f,fill=(22,22,24,255)); y+=int(sz*1.12)
        y+=18
    d.line([(50,y),(W-50,y)],fill=(30,30,30,255),width=2); y+=26
    for c in range(3):
        x=60+c*((W-120)/3); yy=y
        while yy<H-60:
            w=r.uniform(0.6,1.0)*((W-120)/3-30); d.rectangle((x,yy,x+w,yy+9),fill=(70,68,64,150)); yy+=22
            if r.random()<0.08: yy+=22
    im=im.convert('RGB').filter(ImageFilter.GaussianBlur(0.7)); im.save(path); return path

# =================================================================== W1a / W1b: a Delhi room, May 1971: wall calendar, radio, tea
if SHOT in ('W1a','W1b'):
    world((0.02,0.025,0.03),1)
    wall=ph.tex_mat('w1w','clay_plaster',scale=1.6,tint=(0.85,0.8,0.7),value=0.62)
    box('w1wall',(6,0.2,3.2),(0,1.0,1.6),wall)
    box('w1floor',(6,6,0.1),(0,-1.5,-0.05),ph.tex_mat('w1f','floor_tiles_06',scale=0.9,value=0.6))
    desk=sbox('w1desk',(1.5,0.75,0.05),(0.3,0.45,0.76),ph.tex_mat('w1d','wood_table_worn',scale=0.9,tint=(1.0,0.72,0.5),value=0.6))
    for sx in (-0.68,0.68):
        for sy in (0.12,0.78): sbox(f'w1leg{sx}{sy}',(0.05,0.05,0.74),(0.3+sx,sy,0.37),ph.tex_mat('w1d','wood_table_worn',scale=0.9,tint=(1.0,0.72,0.5),value=0.5))
    cal=PP.img_mat('w1cal',calendar_img(os.path.join(PT,'cal_may71.png')),rough=0.85)
    cp=uvplane('w1calp',0.42,0.58,(-0.55,0.885,1.62),cal); cp.rotation_euler=(math.radians(90),0,0)
    sbox('w1nail',(0.012,0.02,0.012),(-0.55,0.88,1.93),mat('nail',(0.2,0.2,0.2),0.4,metal=1))
    fit_model('vintage_radio_transceiver',(0.55,0.55,0.785),width=0.46,rot=(0,0,-12))
    fit_model('tea_set_01',(-0.05,0.35,0.785),width=0.34,rot=(0,0,20))
    fit_model('mantel_clock_01',(0.98,0.75,0.785),height=0.24,rot=(0,0,-25))
    fit_model('vintage_oil_lamp',(-0.32,0.68,0.785),height=0.3)
    pp=PP.img_mat('w1np',paper_img(os.path.join(PT,'w1_news.png'),[('REFUGEES POUR INTO INDIA',88),('Camps open along the eastern border',40)],seed=12),rough=0.9)
    PP.sheet('w1paper',0.36,0.48,(0.12,0.18,0.787),pp,rz=12,curl=0.004,lift=0.004,seed=3,bend=0.003)
    # window light from the left, warm, low; dark room
    spot('w1win',A.get('winW',900),(1.0,0.74,0.46),(-3.2,-1.2,2.6),(-0.3,0.85,1.3),deg=40,blend=0.15,r=0.02)
    for k in range(7): sbox(f'w1bar{k}',(0.04,0.04,2.4),(-2.0,-1.4+k*0.22,1.6),mat('bar',(0.02,0.02,0.02),0.5))
    sbox('w1sill',(0.05,1.8,0.05),(-2.0,-0.75,1.2),mat('bar',(0.02,0.02,0.02),0.5))
    area('w1fill',A.get('fillW',6),2.0,(0.6,0.7,1.0),(1.8,-1.8,1.8),(0,0.6,1))
    haze((6,5,3.2),(0,-1.5,1.6),A.get('haze',0.02))
    def anim(t):
        if SHOT=='W1a':
            a=Vector(A.get('aa',[0.25,-1.0,1.3])).lerp(Vector(A.get('ab',[-0.15,-0.45,1.45])),ease(t)); tg=Vector((-0.5,0.88,1.5)).lerp(Vector((-0.55,0.88,1.6)),ease(t)); return a,tg,A.get('alens',38),2.8,(Vector((-0.55,0.88,1.6))-a).length
        a=Vector((1.15,-0.25,1.05)).lerp(Vector((0.95,0.0,0.98)),ease(t)); tg=Vector((0.5,0.55,0.9)); return a,tg,45,2.4,(tg-a).length

# =================================================================== W2: Bengali fighters behind a mud bank at dusk (dramatised)
if SHOT=='W2':
    dusk_sky(A.get('elev',1.5),A.get('skyR',180),A.get('skyS',0.4))
    mud=ph.tex_mat('w2m','grass_ground',scale=2.0,tint=(0.62,0.5,0.36),value=0.55)
    box('w2bank',(40,2.4,1.5),(0,6.0,0.45),mud,bevel=0.3)
    box('w2field',(200,200,0.1),(0,80,-0.05),ph.tex_mat('w2g','leafy_grass',scale=2.5,tint=(0.6,0.75,0.4),value=0.5))
    water('w2river',(300,300,0.1),(0,160,0.0),col=(0.04,0.045,0.05))
    box('w2far',(30,300,0.4),(95,0,0.1),mud)
    putA=lib2.instancer('island_tree_01'); putB=lib2.instancer('island_tree_03'); putC=lib2.instancer('island_tree_02')
    random.seed(5)
    for i in range(26): [putA,putB,putC][i%3]((random.uniform(85,105),random.uniform(-60,60),0.3),random.uniform(0,6.3),random.uniform(1.0,1.6))
    for i in range(8): [putA,putB][i%2]((random.uniform(-14,-6),random.uniform(9,16),0.0),random.uniform(0,6.3),random.uniform(0.9,1.3))
    g1=lib2.instancer('grass_medium_01'); g2=lib2.instancer('grass_medium_02')
    for i in range(40): (g1 if i%2 else g2)((random.uniform(-6,6),random.uniform(5.5,6.5),1.18),random.uniform(0,6.3),random.uniform(0.8,1.4))
    nz=smoke('w2smoke',(45,62,9),(16,16,18),A.get('smokeD',0.45),col=(0.25,0.22,0.22),scale=0.9)
    nz2=smoke('w2smoke2',(70,30,7),(12,12,14),A.get('smokeD',0.45)*0.7,col=(0.25,0.22,0.22),scale=1.1)
    glow=point('w2fire',A.get('fireW',9000),(1.0,0.42,0.12),(40,60,1.5),r=3); glow.visible_camera=False; glow.visible_glossy=False
    sun_=sun(A.get('sunE',2.0),85,A.get('sunZ',10),col=(1.0,0.45,0.2),ang=2)
    wd=mat('rwood',(0.12,0.06,0.03),0.6); st=mat('rsteel',(0.04,0.04,0.045),0.35,metal=1)
    # three men: shirt and trousers in plain cloth, rifles; standing in the ditch, only chests up over the bank
    pose_aim={**FG.ARMS_DOWN,'uarm.R':('aim',(-0.15,-0.55,-0.8)),'farm.R':('aim',(0.35,-0.9,0.05)),'uarm.L':('aim',(0.3,-0.75,-0.55)),'farm.L':('aim',(0.05,-1,0.15)),
              'chest':('rot',(1,0,0),14),'head':('rot',(0,0,1),-5)}
    pose_low={**FG.ARMS_DOWN,'uarm.R':('aim',(-0.2,-0.3,-0.9)),'farm.R':('aim',(0.1,-0.9,0.3)),'uarm.L':('aim',(0.25,-0.4,-0.85)),'farm.L':('aim',(-0.1,-0.9,0.35)),
              'chest':('rot',(1,0,0),8),'head':('rot',(0,0,1),18)}
    men=[]
    for i,(k,tint,pose_,loc,rz) in enumerate(((1,(0.35,0.36,0.3),pose_aim,(-1.0,4.9,ZF+0.3),178),(0,(0.6,0.56,0.46),pose_low,(0.35,4.75,ZF+0.22),195),(2,(0.25,0.27,0.22),pose_aim,(1.6,5.0,ZF+0.28),170))):
        a=person(f'ft{i}',k,tint,shoes=0); FG.MQ.pose(a,pose_); bpy.context.view_layer.update()
        hR=bone_w(a,'hand.R'); hL=bone_w(a,'hand.L'); put=bake(a,f'ftc{i}'); e=put(loc,rz)
        p0=at(e,hR)+ (at(e,hR)-at(e,hL)).normalized()*0.35; p1=at(e,hL)+(at(e,hL)-at(e,hR)).normalized()*0.55
        rifle(f'rf{i}',p0,p1,wd,st); men.append(e)
    # a cloth band on the head of one man
    haze((80,60,20),(20,10,6),A.get('haze',0.004),col=(1.0,0.8,0.65))
    def anim(t):
        nz.inputs['W'].default_value=t*0.6; nz2.inputs['W'].default_value=t*0.5
        a=Vector(A.get('aa',[-1.6,10.0,1.3])).lerp(Vector(A.get('ab',[-0.9,9.2,1.35])),ease(t)); tg=Vector(A.get('at',[0.2,5.0,1.45])); return a,tg,A.get('alens',38),4.0,(Vector((0.2,5.2,1.5))-a).length

# =================================================================== W3: refugees pour across the border: crowd, livestock, barbed wire, villages burning behind
if SHOT=='W3':
    import people71 as P7
    ph.hdri_world('kloofendal_43d_clear_puresky',strength=A.get('skyS',0.3),rot_z=A.get('skyR',60))
    mud=ph.tex_mat('w3m','muddy_tracks',scale=4.0,tint=(0.9,0.85,0.78),value=0.8)
    box('w3field',(160,240,0.1),(0,60,-0.05),ph.tex_mat('w3f','farm_soil',scale=1.6,tint=(0.85,0.8,0.7),value=0.75,bump=2.5))
    box('w3road',(5.0,240,0.4),(0,60,-0.05),mud,bevel=0.3)
    for sx in (-1,1):
        box(f'w3track{sx}',(9,240,0.06),(sx*7,60,0.0),ph.tex_mat(f'w3t{sx}','brown_mud_leaves_01',scale=1.3,tint=(0.85,0.8,0.7),value=0.7,bump=2.5))
    for i,(x,y,w,l) in enumerate(((-9,6,4,7),(10,3,5,6),(-14,20,6,9),(12,24,5,8))): water(f'w3pud{i}',(w,l,0.1),(x,y,-0.02),col=(0.08,0.08,0.07),rough=0.15)
    random.seed(9)
    putA=lib2.instancer('island_tree_01'); putB=lib2.instancer('island_tree_03'); putC=lib2.instancer('jacaranda_tree')
    for i in range(16): [putA,putB,putC][i%3]((random.choice((-1,1))*random.uniform(14,45),random.uniform(30,90),0),random.uniform(0,6.3),random.uniform(1.0,1.5))
    g1=lib2.instancer('grass_medium_01'); g2=lib2.instancer('grass_medium_02')
    for i in range(160): (g1 if i%2 else g2)((random.choice((-1,1))*random.uniform(2.8,30),random.uniform(-6,45),0.0),random.uniform(0,6.3),random.uniform(0.7,1.5))
    g3=lib2.instancer('grass_bermuda_01'); sh=lib2.instancer('shrub_01')
    for i in range(120): [g1,g2,g3][i%3]((random.uniform(2.8,12),random.uniform(-4,12),0.0),random.uniform(0,6.3),random.uniform(0.6,1.2))
    for i in range(70): [g1,g3][i%2]((random.uniform(-12,-2.8),random.uniform(-4,12),0.0),random.uniform(0,6.3),random.uniform(0.6,1.2))
    for i in range(140): g3((random.choice((-1,1))*random.uniform(2.7,25),random.uniform(-6,40),0.0),random.uniform(0,6.3),random.uniform(0.8,1.3))
    for i in range(14): sh((random.choice((-1,1))*random.uniform(9,30),random.uniform(5,40),0.0),random.uniform(0,6.3),random.uniform(0.6,1.1))
    # ---- barbed wire across the fields, with the road gap and a trampled section
    wood=mat('post',(0.16,0.11,0.07),0.85); wire=mat('wire',(0.25,0.24,0.22),0.45,metal=0.8)
    FY=A.get('fy',2.2); posts=[]
    for k in range(-16,17):
        x=k*2.6+random.uniform(-0.3,0.3)
        if abs(x)<3.2: continue
        lean=math.radians(random.uniform(-6,6)) if not (-10<x<-4) else math.radians(random.uniform(35,70))
        h=1.5; pz=h/2*math.cos(lean)
        cyl(f'fp{k}',0.05,h,(x,FY+random.uniform(-0.2,0.2),pz),wood,rot=(lean,0,random.uniform(-0.2,0.2)),verts=8); posts.append((x,FY,lean))
    bpy.ops.mesh.primitive_cube_add(size=1); barb=bpy.context.object; barb.scale=(0.07,0.008,0.008); bpy.ops.object.transform_apply(scale=True); barb.data.materials.append(wire)
    bm_=barb.data; barb.hide_render=True; barb.hide_viewport=True
    for side in (-1,1):
        ps=sorted([p for p in posts if p[0]*side>0],key=lambda p:abs(p[0]))
        for zz in (0.35,0.7,1.05,1.35):
            pts=[]
            for (x,y,lean) in ps:
                z=zz*math.cos(lean) if lean<0.3 else zz*0.4
                pts.append(Vector((x,y+zz*math.sin(lean)*0.5,z)))
            for a_,b_ in zip(pts[:-1],pts[1:]):
                seg=[a_.lerp(b_,u)+Vector((0,0,-0.08*math.sin(u*math.pi))) for u in (0,0.25,0.5,0.75,1.0)]
                tube(f'bw{side}{zz}{a_.x:.1f}',seg,0.006,wire,seg=5)
                n=int((b_-a_).length/0.25)
                for j in range(n):
                    u=(j+0.5)/n; c=a_.lerp(b_,u)+Vector((0,0,-0.08*math.sin(u*math.pi)))
                    o=bpy.data.objects.new('barb',bm_); link(o); o.location=c; o.rotation_euler=(random.uniform(0,3),random.uniform(0,3),random.uniform(0,3))
    # ---- villages burning beyond the fence (fire71: flames in tongues, embers, smoke columns)
    import fire71
    fire71.render_settings(s)
    straw=cloth_mat('straw',(0.42,0.33,0.18))
    FCB=[]
    for i,(x,y,rz,sm) in enumerate(((-13,34,150,True),(-5,44,200,True),(9,38,120,True),(17,50,240,True),(-24,54,170,False),(2,60,210,False))):
        FCB+=fire71.burning_hut(f'hut{i}',(x,y,0),rz=rz,seed=i,wind_deg=60,smoke=sm,smoke_height=30,intensity=A.get('fireI',1.2))
    # ---- people: men, women, old people, children; then animals
    SARI=[cloth_mat('s0',(0.38,0.07,0.05)),cloth_mat('s1',(0.5,0.4,0.2)),cloth_mat('s2',(0.12,0.22,0.17)),cloth_mat('s3',(0.6,0.58,0.52)),cloth_mat('s4',(0.3,0.12,0.12)),cloth_mat('s5',(0.45,0.42,0.36))]
    SHIRT=[cloth_mat('t0',(0.58,0.56,0.5)),cloth_mat('t1',(0.3,0.33,0.38)),cloth_mat('t2',(0.42,0.36,0.26)),cloth_mat('t3',(0.52,0.5,0.46)),cloth_mat('t4',(0.28,0.24,0.2))]
    LUNGI=[cloth_mat('l0',(0.14,0.2,0.32),(0.24,0.29,0.36),0.025),cloth_mat('l1',(0.13,0.22,0.16),(0.24,0.29,0.22),0.025),cloth_mat('l2',(0.5,0.48,0.43))]
    GREY=(0.33,0.31,0.28)
    def wrap_skirt(put,top_z,bot_z,r0,r1,m_,name):
        bpy.ops.mesh.primitive_cone_add(vertices=20,radius1=r1,radius2=r0,depth=top_z-bot_z,location=(0,0.01,(top_z+bot_z)/2),end_fill_type='NOTHING'); o=bpy.context.object; o.name=name
        sd=o.modifiers.new('sd','SOLIDIFY'); sd.thickness=0.01; o.data.materials.append(m_); bpy.ops.object.shade_smooth(); put.add(o)
    def hood(put,m_,name):
        h=put.head; bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=16,ring_count=10,location=(h.x,h.y+0.025,h.z-0.1)); o=bpy.context.object; o.name=name
        o.scale=(0.115,0.125,0.11); o.data.materials.append(m_); bpy.ops.object.shade_smooth(); put.add(o)
    def bundle(put,m_,name):
        h=put.head; sack(name,(h.x,h.y,h.z+0.06),(0.4,0.32,0.2),m_,random.uniform(0,90)); put.add(bpy.data.objects[name])
    V=[]   # (putter, kind)
    rng=random.Random(4)
    SPEC=[('male','young','male_casualsuit01','short',0.9,'lungi'),('male','young','male_casualsuit03','short4',-0.7,'bundle'),('male','old','male_casualsuit05','short3',0.5,'old'),
          ('male','young','male_casualsuit02','short',-0.3,'umb'),('male','young','male_worksuit01','short3',0.8,'lungi'),('male','old','male_casualsuit01','short4',-0.9,'lungi'),
          ('female','young','female_casualsuit01','long',0.6,'sari'),('female','young','female_casualsuit02','braid',-0.8,'sarihood'),('female','old','female_casualsuit01','bob',0.4,'sarihood'),
          ('female','young','female_casualsuit01','pony',-0.5,'saribundle'),('female','old','female_casualsuit02','long',0.9,'sarihood'),
          ('male','child','male_casualsuit03','short',0.8,'kid'),('female','child','female_casualsuit01','braid',-0.6,'girl'),('male','child','male_casualsuit01','short4',-0.9,'kid'),('female','child','female_casualsuit02','pony',0.7,'girl'),
          ('male','young','male_casualsuit03','short',0.0,'sit'),('female','young','female_casualsuit01','long',0.0,'sitw')]
    for i,(sx,ag,cl,hr,ph_,kind) in enumerate(SPEC):
        eth=(rng.uniform(0.1,0.4),rng.uniform(0.45,0.75),rng.uniform(0.05,0.2))
        a=P7.person(f'r{i}',sx,ag,cl,hr,hair_col=GREY if ag=='old' else (0.02,0.016,0.012),eth=eth)
        pz=walk(ph_,sw=0.8 if ag!='old' else 0.5)
        if kind in ('bundle','saribundle'): pz.update({'uarm.R':('aim',(-0.35,-0.15,0.9)),'farm.R':('aim',(0.35,0.0,0.95))})
        if kind=='umb': pz.update({'uarm.R':('aim',(-0.1,-0.35,-0.9)),'farm.R':('aim',(0.0,-1,0.55))})
        if kind=='old': pz.update({'chest':('rot',(1,0,0),16),'head':('rot',(1,0,0),8)})
        if kind in ('sit','sitw'): pz={**FG.ARMS_DOWN,'thigh.L':('aim',(0.12,-1,0.08)),'thigh.R':('aim',(-0.12,-1,0.08)),'shin.L':('aim',(0.04,0.08,-1)),'shin.R':('aim',(-0.04,0.08,-1)),
                                        'uarm.L':('aim',(0.18,-0.45,-0.85)),'farm.L':('aim',(-0.15,-1,-0.25)),'uarm.R':('aim',(-0.18,-0.45,-0.85)),'farm.R':('aim',(0.15,-1,-0.25)),'chest':('rot',(1,0,0),14),'head':('rot',(1,0,0),18)}
        FG.MQ.pose(a,pz); bpy.context.view_layer.update()
        rc=(SARI[i%len(SARI)] if sx=='female' else SHIRT[i%len(SHIRT)])
        put=bake(a,f'rv{i}',recolor=rc)
        if sx=='female' and kind not in ('girl','sitw'): wrap_skirt(put,put.hip.z+0.14,put.ank.z-0.04,0.17,0.3 if kind!='sitw' else 0.2,rc,f'sk{i}')
        if kind in ('sit','sitw'):
            hp_=put.hip; sack(f'seat{i}',(hp_.x,hp_.y+0.08,hp_.z-0.2),(0.5,0.44,0.42),[SARI[1],LUNGI[0]][i%2],10); put.add(bpy.data.objects[f'seat{i}'])
        if kind=='girl': wrap_skirt(put,put.hip.z+0.08,put.knee.z-0.05,0.12,0.2,SARI[(i+2)%len(SARI)],f'sk{i}')
        if kind in ('lungi','old'): wrap_skirt(put,put.hip.z+0.12,put.ank.z+0.1,0.17,0.22,LUNGI[i%len(LUNGI)],f'lg{i}')
        if kind in ('bundle','saribundle'): bundle(put,[SARI[1],LUNGI[0],SHIRT[2]][i%3],f'bn{i}')
        if kind=='umb':
            hp=put.hands['R']; cy=cyl(f'ust{i}',0.008,0.62,(hp.x,hp.y,hp.z+0.28),mat('umb',(0.03,0.03,0.03),0.6)); put.add(cy)
            bpy.ops.mesh.primitive_cone_add(vertices=8,radius1=0.36,depth=0.17,location=(hp.x,hp.y,hp.z+0.64)); u=bpy.context.object; u.data.materials.append(mat('umb',(0.03,0.03,0.03),0.6)); put.add(u)
        V.append((put,kind))
    def animal(glb,height,key,tints):
        before=set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=glb); new=[o for o in bpy.data.objects if o not in before]
        bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); meshes=[]
        for o in new:
            if o.type=='MESH' and not o.name.startswith('Icosphere'):
                me=bpy.data.meshes.new_from_object(o.evaluated_get(dg),preserve_all_data_layers=True,depsgraph=dg); me.transform(o.matrix_world); meshes.append(me)
        for o in new: bpy.data.objects.remove(o,do_unlink=True)
        vs=[v.co for me in meshes for v in me.vertices]; lo=[min(v[i] for v in vs) for i in range(3)]; hi=[max(v[i] for v in vs) for i in range(3)]
        k=height/(hi[2]-lo[2]); T=Matrix.Scale(k,4)@Matrix.Translation((-(lo[0]+hi[0])/2,-(lo[1]+hi[1])/2,-lo[2]))
        for me in meshes: me.transform(T)
        puts=[]
        for ti,tint in enumerate(tints):
            col=bpy.data.collections.new(f'{key}{ti}'); bpy.context.scene.collection.children.link(col)
            for j,me in enumerate(meshes):
                m2=me.copy()
                for si,mt in enumerate(m2.materials):
                    if mt is None: continue
                    mt2=mt.copy(); m2.materials[si]=mt2; nt=mt2.node_tree; b=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED']
                    if b:
                        b=b[0]; src=b.inputs['Base Color'].links[0].from_socket if b.inputs['Base Color'].links else None
                        mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1.0; mx.inputs[7].default_value=(*tint,1)
                        if src: nt.links.new(src,mx.inputs[6])
                        else: mx.inputs[6].default_value=b.inputs['Base Color'].default_value
                        nt.links.new(mx.outputs[2],b.inputs['Base Color'])
                ob=bpy.data.objects.new(f'{key}{ti}_{j}',m2); col.objects.link(ob)
            bpy.context.view_layer.layer_collection.children[col.name].exclude=True
            def put(loc,rz=0.0,sc=1.0,col=col):
                e=bpy.data.objects.new(col.name+'_i',None); e.instance_type='COLLECTION'; e.instance_collection=col
                bpy.context.scene.collection.objects.link(e); e.location=loc; e.rotation_euler=(0,0,math.radians(rz)); e.scale=(sc,sc,sc); return e
            puts.append(put)
        return puts
    COWS=animal('/home/user/call/assets/sf/zebu_bull.glb',1.42,'cow',[(1,1,1),(1.25,1.2,1.1),(0.55,0.45,0.38),(0.8,0.7,0.6)])
    GOATS=animal('/home/user/call/assets/sf/goat.glb',0.78,'goat',[(1,1,1),(0.12,0.1,0.09),(0.5,0.36,0.24)])
    # ---- place: the road crowd streams through the gap towards the camera, more people cross the fields and the trampled wire
    rng=random.Random(21); walkers=[i for i,(p,k) in enumerate(V) if k not in ('sit','sitw')]
    def put_person(i,x,y,rz):
        p,k=V[i]; return p((x,y,(0.2 if abs(x)<2.4 else 0.03)+p.zf),rz)
    for n in range(int(A.get('crowd',95))):
        zone=rng.random()
        if zone<0.55: x=rng.uniform(-2.4,2.4); y=rng.uniform(-3.0,26.0)
        elif zone<0.8: x=rng.uniform(-9.5,-3.5); y=rng.uniform(-3,22)          # through the trampled wire
        else: x=rng.uniform(3.6,12); y=rng.uniform(FY+0.8,28)                  # still on the far side of the wire
        rz=rng.uniform(-25,25)+(math.degrees(math.atan2(x*0.15,1)) if abs(x)>3 else 0)
        put_person(rng.choice(walkers),x,y,rz)
    for (x,y,rz,i) in ((-2.6,-1.2,25,15),(-3.4,0.2,-20,16),(2.6,-0.6,-40,16),(2.4,5.5,30,15)): put_person(i,x,y,rz)
    junk=[lib2.instancer('cardboard_box_01'),lib2.instancer('vintage_suitcase')]
    for n in range(12): junk[n%2]((rng.uniform(-8,4),rng.uniform(-2,18),0.02 if rng.random()<0.6 else 0.2),rng.uniform(0,6.3),rng.uniform(0.7,1.0))
    for n in range(10): sack(f'jsk{n}',(rng.uniform(-8,4),rng.uniform(-2,18),0.12),(0.5,0.38,0.26),[SARI[1],LUNGI[0],SHIRT[2],SHIRT[4]][n%4],rng.uniform(0,90))
    for n in range(9): COWS[n%4]((rng.uniform(-8,8),rng.uniform(2,24),0.03 if rng.random()<0.5 else 0.2),rng.uniform(-40,40)+(0 if n%3 else 180)*0)
    for n in range(14): GOATS[n%3]((rng.uniform(-6,6),rng.uniform(0,22),0.03),rng.uniform(-60,60))
    sun_=sun(A.get('sunE',2.2),68,A.get('sunZ',200),col=(1.0,0.72,0.45),ang=2)
    haze((80,120,25),(0,40,10),A.get('haze',0.0025),col=(1.0,0.9,0.8))
    def anim(t):
        for f_ in FCB: f_(t*DUR['W3'])
        a=Vector(A.get('aa',[5.2,-4.2,1.5])).lerp(Vector(A.get('ab',[4.6,-3.0,1.45])),ease(t)); tg=Vector(A.get('at',[-1.5,12.0,1.2])); return a,tg,A.get('alens',28),5,(Vector((0.5,6,1.2))-a).length

# =================================================================== W4: night, a border camp: crates handed over under a lamp (dramatised)
if SHOT=='W4':
    ph.hdri_world('rogland_clear_night',strength=A.get('skyS',0.1),rot_z=0)
    box('w4gnd',(80,80,0.1),(0,10,-0.05),ph.tex_mat('w4g','grass_ground',scale=1.6,tint=(0.55,0.5,0.4),value=0.5))
    putA=lib2.instancer('island_tree_01'); putB=lib2.instancer('island_tree_03'); random.seed(3)
    for i in range(12): (putA if i%2 else putB)((random.uniform(-25,25),random.uniform(12,30),0),random.uniform(0,6.3),random.uniform(1.1,1.5))
    canvas=cloth_mat('tent',(0.22,0.24,0.15))
    for sx in (-1,1): box(f'w4tent{sx}',(2.0,3.4,0.05),(-4.4+sx*0.85,5.6,1.25),canvas,rot=(0,math.radians(sx*-52),0))
    cyl('w4pole',0.03,2.1,(-4.4,3.88,1.05),mat('pole',(0.15,0.1,0.05),0.7))
    crate=ph.tex_mat('w4c','dark_wood',scale=0.6,tint=(0.7,0.76,0.5),value=0.8)
    random.seed(7)
    for i,(x,y,z) in enumerate(((0.9,4.0,0.25),(1.55,4.05,0.25),(1.22,4.0,0.75),(2.2,4.3,0.25),(0.95,4.7,0.25))):
        sbox(f'cr{i}',(0.6,0.42,0.5),(x,y,z),crate,rot=(0,0,math.radians(random.uniform(-6,6))),bevel=0.01)
        for dx in (-0.2,0.2): sbox(f'crs{i}{dx}',(0.04,0.43,0.51),(x+dx,y,z),mat('slat',(0.08,0.05,0.03),0.7))
    olive=(0.27,0.3,0.18)
    PORTER=lambda nm,t: person(nm,3,t,shoes=2)
    pa=PORTER('cpA',olive); FG.MQ.pose(pa,{**FG.ARMS_DOWN,'uarm.L':('aim',(0.25,-0.7,-0.7)),'farm.L':('aim',(-0.2,-1,0.1)),'uarm.R':('aim',(-0.25,-0.7,-0.7)),'farm.R':('aim',(0.2,-1,0.1)),'chest':('rot',(1,0,0),18),'thigh.L':('aim',(0.12,-0.2,-1)),'thigh.R':('aim',(-0.12,0.1,-1))})
    bpy.context.view_layer.update(); hL=bone_w(pa,'hand.L'); hR=bone_w(pa,'hand.R'); A_=bake(pa,'cpAc'); ea=A_((-0.15,3.0,ZF),90)
    pb_=PORTER('cpB',(0.35,0.36,0.3)); FG.MQ.pose(pb_,{**FG.ARMS_DOWN,'uarm.L':('aim',(0.25,-0.7,-0.7)),'farm.L':('aim',(-0.2,-1,0.1)),'uarm.R':('aim',(-0.25,-0.7,-0.7)),'farm.R':('aim',(0.2,-1,0.1)),'chest':('rot',(1,0,0),12),'head':('rot',(0,0,1),10)})
    B_=bake(pb_,'cpBc'); eb=B_((1.0,3.05,ZF),-90)
    m1=at(ea,(hL+hR)/2); m2=at(eb,(hL+hR)/2); gap=m2.x-m1.x; eb.location.x-=gap-0.62; bpy.context.view_layer.update(); m2=at(eb,(hL+hR)/2); mid=(m1+m2)/2
    cb=sbox('carry',(0.6,0.42,0.42),(mid.x,mid.y,mid.z+0.02),crate,bevel=0.01)
    for dx in (-0.2,0.2): sbox(f'carrys{dx}',(0.04,0.43,0.43),(mid.x+dx,mid.y,mid.z+0.02),mat('slat',(0.08,0.05,0.03),0.7))
    pc=PORTER('cpC',olive); FG.MQ.pose(pc,{**FG.ARMS_DOWN,'uarm.R':('aim',(-0.2,-0.6,0.75)),'farm.R':('aim',(0.0,-0.4,1.0)),'head':('rot',(0,0,1),-15)})
    bpy.context.view_layer.update(); hc=bone_w(pc,'hand.R'); C_=bake(pc,'cpCc'); ec=C_((2.6,2.6,ZF),-150)
    lp=at(ec,hc); fit_model('vintage_oil_lamp',(lp.x,lp.y,lp.z-0.32),height=0.32); lantern=point('w4lant',A.get('lampW',14),(1.0,0.6,0.28),(lp.x,lp.y,lp.z-0.2),r=0.05)
    fit_model('hanging_industrial_lamp',(0.6,3.7,2.6),height=0.4); hl=point('w4hang',A.get('hangW',110),(1.0,0.66,0.35),(0.6,3.7,2.45),r=0.08)
    cyl('w4lpole',0.03,2.9,(0.6,4.2,1.45),mat('pole',(0.15,0.1,0.05),0.7)); sbox('w4arm',(0.03,0.55,0.03),(0.6,3.95,2.88),mat('pole',(0.15,0.1,0.05),0.7))
    fit_model('vintage_radio_transceiver',(-1.6,3.4,0.0),width=0.45,rot=(0,0,20))
    sun(0.12,60,30,col=(0.5,0.6,1.0)); haze((30,30,8),(0,8,3),A.get('haze',0.008),col=(0.9,0.9,1.0))
    def anim(t):
        a=Vector(A.get('aa',[0.0,-1.4,1.45])).lerp(Vector(A.get('ab',[0.6,-0.6,1.4])),ease(t)); tg=Vector(A.get('at',[0.6,3.6,1.0])); return a,tg,A.get('alens',35),3.2,(Vector((0.5,3.1,1.0))-a).length

# =================================================================== W5: a Delhi street news stand, summer haze
if SHOT=='W5':
    ph.hdri_world('kloofendal_43d_clear_puresky',strength=A.get('skyS',0.6),rot_z=A.get('skyR',120))
    box('w5road',(30,60,0.1),(0,0,-0.05),ph.tex_mat('w5r','asphalt_02',scale=3,value=0.55))
    box('w5pav',(30,5,0.16),(0,6.0,0.03),ph.tex_mat('w5p','concrete',scale=1.4,tint=(1.0,0.92,0.8),value=0.7))
    wl=ph.tex_mat('w5w','damaged_plaster',scale=2.5,tint=(1.0,0.88,0.66),value=1.0)
    box('w5bldg',(30,1.0,7),(0,8.6,3.5),wl)
    for k in range(5): box(f'w5door{k}',(2.2,0.1,2.6),(-8+k*4,8.07,1.4),ph.tex_mat('w5d','blue_plaster_weathered',scale=1.2,tint=(0.7,0.8,0.85),value=0.6))
    box('w5awn',(4.4,1.6,0.05),(0.4,7.3,2.55),cloth_mat('awn',(0.55,0.15,0.1),(0.85,0.78,0.6),0.25),rot=(math.radians(14),0,0))
    tw=ph.tex_mat('w5t','wood_table_worn',scale=0.9,tint=(1.0,0.75,0.55),value=0.6)
    sbox('w5table',(2.4,0.9,0.06),(0.2,5.6,0.82),tw)
    for sx in (-1.1,1.1):
        for sy in (5.25,5.95): sbox(f'w5leg{sx}{sy}',(0.06,0.06,0.8),(0.2+sx,sy,0.42),mat('lg',(0.1,0.07,0.05),0.7))
    HEADS=[[('BANGLADESH',160),('The fight goes on in the east',46)],[('REFUGEES POUR INTO INDIA',100),('Camps open along the border',44)],
           [('SOLIDARITY WITH BANGLA DESH',90),('Delhi stands with the people of East Bengal',40)],[('BANGLADESH',160),('Fighters hold out',50)],[('REFUGEES: AID APPEAL',100),('Help for the camps in the east',44)]]
    for i,(x,y,rz) in enumerate(((-0.25,5.45,-6),(0.25,5.6,4),(0.72,5.42,-3),(-0.75,5.65,7),(1.15,5.7,2))):
        pm=PP.img_mat(f'w5n{i}',paper_img(os.path.join(PT,f'w5_news{i}.png'),HEADS[i],seed=30+i),rough=0.9)
        PP.sheet(f'w5s{i}',0.42,0.57,(x,y,0.852+i*0.002),pm,rz=rz,curl=0.004,lift=0.004,seed=i,bend=0.004)
        for k in range(4): sbox(f'w5u{i}{k}',(0.41,0.56,0.0015),(x+0.003*k,y-0.002*k,0.851-0.0016*k),mat('pp',(0.62,0.6,0.55),0.9),rot=(0,0,math.radians(rz)))
    rd=person('reader',0,(0.88,0.86,0.8),shoes=1)
    FG.MQ.pose(rd,{**FG.ARMS_DOWN,'uarm.L':('aim',(0.2,-0.35,-0.9)),'farm.L':('aim',(-0.15,-0.9,0.45)),'uarm.R':('aim',(-0.2,-0.35,-0.9)),'farm.R':('aim',(0.15,-0.9,0.45)),'head':('rot',(1,0,0),14)})
    bpy.context.view_layer.update(); hL=bone_w(rd,'hand.L'); hR=bone_w(rd,'hand.R'); R_=bake(rd,'rdc'); er=R_((1.0,6.55,0.11+ZF),-8)
    a_=at(er,hL); b_=at(er,hR); c_=(a_+b_)/2+Vector((0,0,0.1))
    pr=PP.img_mat('w5held',paper_img(os.path.join(PT,'w5_held.png'),[('BANGLADESH',150),('Refugees cross the border',44)],seed=44),rough=0.9)
    hp=uvplane('w5hp',max(0.42,(a_-b_).length+0.08),0.56,tuple(c_),pr); hp.rotation_euler=(math.radians(70),0,math.atan2((a_-b_).y,(a_-b_).x))
    sbox('w5hpb',(max(0.42,(a_-b_).length+0.08),0.003,0.56),tuple(c_+Vector((0,0.01,0))),mat('pp2',(0.6,0.58,0.53),0.9),rot=hp.rotation_euler[:])
    ph.model('street_lamp_01',(-3.6,4.2,0.1),rot=(0,0,90))
    putA=lib2.instancer('jacaranda_tree'); putA((-7,5.0,0.1),0.5,1.0); putA((7,4.8,0.1),2.0,1.1)
    sun(A.get('sunE',4.5),45,A.get('sunZ',25),col=(1.0,0.84,0.62)); haze((40,30,10),(0,6,5),A.get('haze',0.006),col=(1.0,0.92,0.8))
    def anim(t):
        a=Vector(A.get('aa',[-0.75,4.55,1.45])).lerp(Vector(A.get('ab',[0.05,4.6,1.4])),ease(t)); tg=Vector(A.get('at',[-0.15,5.6,0.86])).lerp(Vector((0.45,5.6,0.9)),ease(t)); return a,tg,A.get('alens',35),2.8,(Vector((0.0,5.55,0.86))-a).length

# ------------------------------------------------------------------ render
FPS=24; NF=int(A.get('dur',DUR[SHOT])*FPS); frames=FR if FR is not None else list(range(NF))
os.makedirs(OUT,exist_ok=True)
for f in frames:
    t=f/max(1,NF-1)
    a,tg,lens,fs,fd=anim(t); cam.location=a; aim(cam,tg); cam.data.lens=lens; cam.data.dof.aperture_fstop=fs; cam.data.dof.focus_distance=fd
    s.render.filepath=f'{OUT}/{f:04d}.png'; bpy.ops.render.render(write_still=True); print('frame',f,flush=True)
