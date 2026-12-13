# Other cold-open sets: B bank exterior, I doorway with box, H vault, J arrest room, K1 hospital, K2 night road
import bpy, sys, os, math, random
sys.path.insert(0, os.path.dirname(__file__))
from common import *
from props import *
from mathutils import Vector
import figures as FG
import ph
A=args(); SHOT=A.get('shot','B'); OUT=A.get('out','/home/user/call/test/s_'+SHOT); SPP=A.get('spp',12)
FR=A.get('frames',None); RES=A.get('res',1.0)
s=reset(); s.cycles.samples=SPP; s.render.resolution_percentage=int(RES*100)
HERE=os.path.dirname(os.path.abspath(__file__))
fnt=bpy.data.fonts.load('/home/user/fonts/Oswald.ttf')
def text3d(body,size,loc,rot,m,extrude=0.02,name='t',align='CENTER'):
    tc=bpy.data.curves.new(name,'FONT'); tc.body=body; tc.font=fnt; tc.size=size; tc.align_x=align; tc.align_y='CENTER'; tc.extrude=extrude
    o=bpy.data.objects.new(name,tc); link(o); o.location=loc; o.rotation_euler=rot; tc.materials.append(m); return o
def tree(loc, h=6, r=2.6, seed=0):
    random.seed(seed)
    bark=mat('bark',(0.06,0.05,0.04),0.9)
    leaf=noisy_mat('leaf',(0.05,0.09,0.03),0.35,6,0.7,0.3)
    t=cyl('trunk',0.22,h*0.6,(loc[0],loc[1],h*0.3),bark,verts=12)
    for k in range(22):
        p=(loc[0]+random.uniform(-r,r)*0.8,loc[1]+random.uniform(-r,r)*0.6,h*0.62+random.uniform(0,h*0.4))
        bpy.ops.mesh.primitive_ico_sphere_add(radius=random.uniform(0.7,1.3),subdivisions=4,location=p)
        o=bpy.context.object; o.data.materials.append(leaf); bpy.ops.object.shade_smooth()
        d=o.modifiers.new('d','DISPLACE'); tx=bpy.data.textures.new('tn','CLOUDS'); tx.noise_scale=0.35; d.texture=tx; d.strength=0.9; tx.noise_scale=0.22
DUR={'B':4.1,'I':5.4,'H':9.1,'J':4.1,'K1':3.0,'K2':4.1}
cam=camera((0,-10,2),(0,0,2),lens=35,fstop=4,focus=10)
anim=None
if SHOT=='B':
    world((0.75,0.82,0.95),0.6)
    sand=ph.tex_mat('sand','beige_wall_001',scale=2.5,tint=(1.0,0.93,0.82),value=1.05); sand2=ph.tex_mat('sand2','beige_wall_001',scale=2.0,tint=(0.95,0.88,0.76),value=0.95)
    dark=mat('win',(0.02,0.02,0.025),0.3)
    box('road',(80,40,0.1),(0,-14,-0.05),ph.tex_mat('asph','asphalt_02',scale=3,value=0.8))
    box('foot',(80,4,0.18),(0,-1.5,0.09),ph.tex_mat('pave','concrete',scale=1.5))
    # facade x -14..14, front plane y=0
    box('base',(30,6,1.2),(0,3,0.6),sand2)
    box('body',(30,6,9),(0,3,5.7),sand)
    box('cornice',(30.6,6.6,0.6),(0,3,10.3),sand2,bevel=0.05)
    box('parapet',(30,6,1.0),(0,3,11.1),sand)
    # colonnade at ground floor: arches
    for i in range(11):
        x=-12.5+i*2.5
        box(f'pier{i}',(0.9,0.6,4.6),(x,-0.3,3.5),sand2) if i in (0,10) else None
        cyl(f'col{i}',0.32,4.0,(x,-0.6,3.2),sand,verts=24)
        box(f'cap{i}',(0.8,0.8,0.25),(x,-0.6,5.3),sand2,bevel=0.03); box(f'bs{i}',(0.8,0.8,0.25),(x,-0.6,1.32),sand2,bevel=0.03)
    box('arcade_roof',(30,1.6,0.5),(0,-0.4,5.65),sand2)
    box('arcade_back',(28,0.2,4.2),(0,0.6,3.3),noisy_mat('shade',(0.3,0.25,0.2),0.1,8,0.9,0.1))
    for i in range(10):
        x=-11.25+i*2.5
        box(f'door{i}',(1.2,0.1,2.6),(x,0.52,2.5),mat('doorw',(0.06,0.04,0.025),0.6))
    # upper windows
    for fl in range(2):
        for i in range(11):
            x=-12.5+i*2.5; z=7.0+fl*2.4
            box(f'w{fl}{i}',(1.0,0.2,1.5),(x,-0.02,z),dark)
            box(f'ws{fl}{i}',(1.3,0.35,0.12),(x,-0.15,z-0.82),sand2)
            box(f'shade{fl}{i}',(1.3,0.6,0.08),(x,-0.3,z+0.85),sand2,rot=(math.radians(-20),0,0))
    # sign
    sgn=mat('signbg',(0.02,0.08,0.22),0.5); let=mat('signl',(0.9,0.88,0.82),0.4)
    box('signboard',(12,0.15,1.1),(0,-1.25,6.4),sgn,bevel=0.02)
    text3d('STATE BANK OF INDIA',0.72,(0,-1.34,6.4),(math.radians(90),0,0),let,0.03,'signtxt')
    text3d('PARLIAMENT STREET BRANCH',0.26,(0,-1.34,5.95),(math.radians(90),0,0),let,0.01,'signtxt2')
    ph.model('island_tree_01',(-9,-4.2,0),rot=(0,0,20),scale=1.5); ph.model('island_tree_01',(10,-4.5,0),rot=(0,0,110),scale=1.6)   # Poly Haven CC0 trees
    ph.hdri_world('kloofendal_43d_clear_puresky',strength=A.get('skyS',0.35),rot_z=30)
    # lamp post
    cyl('lamp',0.08,6,(4,-3.3,3),mat('iron',(0.05,0.05,0.05),0.5),verts=12)
    sun=bpy.data.lights.new('sun','SUN'); sun.energy=6; sun.angle=math.radians(0.6); sun.color=(1,0.9,0.75)
    so=bpy.data.objects.new('sun',sun); link(so); so.rotation_euler=(math.radians(22),0,math.radians(30))
    def anim(t):
        a=Vector(A.get('ba',[-3.5,-22,1.4])).lerp(Vector(A.get('bb',[-1.2,-15.5,3.2])),ease(t)); tg=Vector(A.get('bt0',[0,-1,5.6])).lerp(Vector(A.get('bt1',[0,-1,6.1])),ease(t))
        return a,tg,A.get('blens',32),8,(tg-a).length
if SHOT=='I':
    world((0.6,0.6,0.6),0.0)
    hall=ph.tex_mat('hall','beige_wall_001',scale=1.8,tint=(0.85,0.8,0.7),value=0.6)
    box('hfloor',(6,14,0.05),(0,0,0),ph.tex_mat('marble','concrete_floor_02',scale=1.2,value=0.8,rough_mul=0.5))
    box('hwallL',(0.2,14,4.5),(-2,0,2.25),hall); box('hwallR',(0.2,14,4.5),(2,0,2.25),hall)
    box('hceil',(6,14,0.2),(0,0,4.5),hall)
    # end wall with doorway at y=6
    box('endL',(1.4,0.3,4.5),(-1.3,6,2.25),hall); box('endR',(1.4,0.3,4.5),(1.3,6,2.25),hall); box('endT',(1.2,0.3,1.6),(0,6,3.7),hall)
    # outside bright
    bpy.ops.mesh.primitive_plane_add(size=30,location=(0,14,3),rotation=(math.radians(90),0,0))
    op=bpy.context.object; op.data.materials.append(mat('out',(0,0,0),1,emit=(1,0.93,0.8),estr=9))
    box('step',(1.6,1.2,0.12),(0,6.8,0.06),noisy_mat('stp',(0.6,0.55,0.48),0.2,30,0.9,0.1))
    sun=bpy.data.lights.new('sun','SUN'); sun.energy=9; sun.angle=math.radians(1); sun.color=(1,0.9,0.75)
    so=bpy.data.objects.new('sun',sun); link(so); so.rotation_euler=(math.radians(-62),0,0)
    m=FG.malhotra()
    FG.MQ.pose(m,{**FG.ARMS_DOWN,'uarm.L':('aim',(0.12,-0.55,-0.8)),'farm.L':('aim',(-0.45,-0.9,0.1)),'uarm.R':('aim',(-0.12,-0.55,-0.8)),'farm.R':('aim',(0.45,-0.9,0.1)),
        'hand.L':('aim',(-0.6,-0.6,0.2)),'hand.R':('aim',(0.6,-0.6,0.2)),'thigh.L':('aim',(0.05,-0.25,-1)),'shin.L':('aim',(0.03,0.05,-1)),'thigh.R':('aim',(-0.05,0.2,-1)),'shin.R':('aim',(-0.03,0.35,-1)),'chest':('rot',(1,0,0),4)})
    m.location=(0,5.4,0.818); m.rotation_euler=(0,0,math.radians(162))
    bpy.context.view_layer.update()
    hl=FG.bone_world(m,'hand.L',True); hr=FG.bone_world(m,'hand.R',True)
    bc=(hl+hr)/2+Vector((0,0,0.08))
    tin=mat('tin',(0.2,0.22,0.2),0.45,metal=0.6)
    box('cashbox',(0.5,0.36,0.32),tuple(bc),tin,bevel=0.01)
    def anim(t):
        a=Vector((0.35,-1.5,1.5)).lerp(Vector((0.15,1.4,1.35)),ease(t)); tg=Vector((0,5.8,1.25)); return a,tg,40,2.8,(tg-a).length
if SHOT=='H':
    world((0.5,0.5,0.5),0.0)
    steel=ph.tex_mat('steel','metal_plate_02',scale=0.8,value=0.8)
    box('vfloor',(8,8,0.05),(0,0,0),ph.tex_mat('vf','concrete_floor_02',scale=1.2,value=0.6))
    box('vwall',(8,0.2,3.2),(0,1.2,1.6),ph.tex_mat('vw','metal_plate',scale=1.4,value=0.55))
    # shelves
    ttop=bpy.data.images.load(HERE+'/tex_bundle_top.png'); tside=bpy.data.images.load(HERE+'/tex_bundle_side.png')
    def texmat(name,img):
        m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links
        t=N.new('ShaderNodeTexImage'); t.image=img; L.new(t.outputs[0],N['Principled BSDF'].inputs['Base Color']); N['Principled BSDF'].inputs['Roughness'].default_value=0.85; return m
    mt=texmat('bt',ttop)
    ms=bpy.data.materials.new('bs'); ms.use_nodes=True; N=ms.node_tree.nodes; L=ms.node_tree.links
    tc=N.new('ShaderNodeTexCoord'); g=N.new('ShaderNodeSeparateXYZ'); nn=N.new('ShaderNodeSeparateXYZ')
    L.new(tc.outputs['Generated'],g.inputs[0]); L.new(tc.outputs['Normal'],nn.inputs[0])
    def M(op,a,b=None):
        n=N.new('ShaderNodeMath'); n.operation=op; L.new(a,n.inputs[0])
        if b is not None: L.new(b,n.inputs[1])
        return n.outputs[0]
    u=M('ADD',M('MULTIPLY',g.outputs[0],M('ABSOLUTE',nn.outputs[1])),M('MULTIPLY',g.outputs[1],M('ABSOLUTE',nn.outputs[0])))
    cc=N.new('ShaderNodeCombineXYZ'); L.new(u,cc.inputs[0]); L.new(g.outputs[2],cc.inputs[1])
    ti=N.new('ShaderNodeTexImage'); ti.image=tside; L.new(cc.outputs[0],ti.inputs[0]); L.new(ti.outputs[0],N['Principled BSDF'].inputs['Base Color'])
    N['Principled BSDF'].inputs['Roughness'].default_value=0.85
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=0.3; L.new(ti.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],N['Principled BSDF'].inputs['Normal'])
    # one bundle mesh: cube with uv default (each face full uv)
    bpy.ops.mesh.primitive_cube_add(size=1); bd=bpy.context.object; bd.scale=(0.157,0.073,0.1); bpy.ops.object.transform_apply(scale=True)
    bd.data.materials.append(ms); bd.data.materials.append(mt)
    for p in bd.data.polygons: p.material_index=1 if abs(p.normal.z)>0.5 else 0
    bd.hide_render=True; bd.hide_viewport=True
    random.seed(5)
    for lvl in range(4):
        z=0.35+lvl*0.62
        box(f'shelf{lvl}',(4.5,0.6,0.03),(0,0.8,z),steel)
        for i in range(24):
            for j in range(3):
                for k in range(4 if lvl<3 else random.randint(1,4)):
                    o=bpy.data.objects.new('b',bd.data); link(o)
                    o.location=(-2.1+i*0.175+random.uniform(-0.01,0.01),0.6+j*0.16,z+0.065+k*0.101); o.rotation_euler=(0,0,math.radians(90+random.uniform(-3,3)))
    for x in (-2.25,2.25):
        for y in (0.5,1.1): box('post',(0.04,0.04,2.8),(x,y,1.4),steel)
    # caged lamp
    lt=bpy.data.lights.new('bulb','POINT'); lt.energy=40; lt.color=(1,0.72,0.42); lt.shadow_soft_size=0.05
    lo=bpy.data.objects.new('bulb',lt); link(lo); lo.location=(0.2,-0.2,2.3)
    lt2=bpy.data.lights.new('fill','AREA'); lt2.energy=15; lt2.size=3; lt2.color=(0.6,0.75,1)
    lo2=bpy.data.objects.new('fill',lt2); link(lo2); lo2.location=(-2,-2.5,1.5); aim(lo2,(0,0.8,1))
    def anim(t):
        a=Vector((-1.3,0.05,1.12)).lerp(Vector((0.6,0.12,1.05)),ease(t)); tg=a+Vector((0.55,0.6,-0.12)); return a,tg,45,1.8,0.78
if SHOT=='J':
    world((0.1,0.15,0.3),0.0)
    wl=ph.tex_mat('jw','concrete',scale=1.6,tint=(0.85,0.82,0.75),value=0.7); dk=noisy_mat('cw',(0.05,0.06,0.08),0.1,10,0.9,0.1)
    box('jfloor',(8,8,0.05),(0,0,0),ph.tex_mat('jf','concrete',scale=1.2,value=0.5))
    box('jleft',(0.2,4,3.2),(-2.2,0,1.6),wl); box('jright',(0.2,4,3.2),(2.4,0,1.6),wl)
    box('jback',(4.8,0.2,3.2),(0.1,1.7,1.6),wl)
    # iron bars of the lockup, between camera and Nagarwala
    iron=mat('iron',(0.05,0.05,0.055),0.35,metal=0.85)
    BY=A.get('bar_y',-0.35)
    for i in range(int(4.6/0.16)):
        cyl(f'bar{i}',0.017,3.2,(-2.1+i*0.16,BY,1.6),iron,verts=10)
    for z in (0.12,1.15,2.3):
        box(f'band{z}',(4.6,0.05,0.07),(0.15,BY,z),iron)
    box('corrfloor',(3,3,0.05),(1.5,3.2,0.0),dk); box('corrwall',(3,0.2,3.2),(1.5,4.4,1.6),dk)
    cot=ph.model('old_bed_frame',(-0.6,0.95,0),rot=(0,0,90),scale=1.0)   # Poly Haven CC0 iron bed
    hl_=ph.model('hanging_industrial_lamp',(-0.7,-0.05,3.2),scale=0.8)
    box('mattress',(1.9,0.85,0.12),(-0.6,0.95,A.get('mz',0.5)),noisy_mat('sheet',(0.5,0.47,0.42),0.15,20,0.9,0.2),bevel=0.04)
    box('jbox',(0.5,0.36,0.32),(0.25,0.1,0.16),mat('tin',(0.2,0.22,0.2),0.45,metal=0.6),bevel=0.01)
    n=FG.dress('nagarwala',[('male_casualsuit03','male_casualsuit03.mhclo',(0.55,0.07,0.05),0.8,0.2,None),('shoes03','shoes03.mhclo',None,0.4)])
    FG.MQ.pose(n,{**FG.ARMS_DOWN,**FG.SEATED,'uarm.L':('aim',(0.15,-0.25,-1)),'farm.L':('aim',(0.0,-1,-0.25)),'uarm.R':('aim',(-0.15,-0.25,-1)),'farm.R':('aim',(0.0,-1,-0.25)),'neck':('rot',(1,0,0),-6),'head':('rot',(0,0,1),25)})
    n.location=(-0.7,0.55,0.45+0.15); n.rotation_euler=(0,0,math.radians(0))
    # Rajiv: Nagarwala in all white, black parallel lines on the shirt
    co=bpy.data.objects['nagarwala_male_casualsuit03']; mt=co.data.materials[0]; nt=mt.node_tree; N=nt.nodes; Lk=nt.links
    ti=[x for x in N if x.type=='TEX_IMAGE' and 'normal' not in x.image.name][0]; bsdf=N['Principled BSDF']
    sp=N.new('ShaderNodeSeparateColor'); Lk.new(ti.outputs['Color'],sp.inputs[0])
    bw=N.new('ShaderNodeRGBToBW'); Lk.new(ti.outputs['Color'],bw.inputs[0])
    jb=N.new('ShaderNodeMath'); jb.operation='SUBTRACT'; Lk.new(sp.outputs[2],jb.inputs[0]); Lk.new(sp.outputs[0],jb.inputs[1])
    jm=N.new('ShaderNodeMapRange'); jm.inputs['From Min'].default_value=0.05; jm.inputs['From Max'].default_value=0.15; Lk.new(jb.outputs[0],jm.inputs['Value'])   # 1 = trousers
    st=N.new('ShaderNodeMapRange'); st.inputs['From Min'].default_value=0.09; st.inputs['From Max'].default_value=0.22
    st.inputs['To Min'].default_value=0.82; st.inputs['To Max'].default_value=0.02; Lk.new(bw.outputs[0],st.inputs['Value'])   # shirt: white cloth, black stripes
    tr=N.new('ShaderNodeMapRange'); tr.inputs['From Min'].default_value=0.0; tr.inputs['From Max'].default_value=0.6
    tr.inputs['To Min'].default_value=0.62; tr.inputs['To Max'].default_value=0.85; Lk.new(bw.outputs[0],tr.inputs['Value'])   # trousers: plain white
    mx=N.new('ShaderNodeMix'); mx.data_type='FLOAT'; Lk.new(jm.outputs[0],mx.inputs[0]); Lk.new(st.outputs[0],mx.inputs[2]); Lk.new(tr.outputs[0],mx.inputs[3])
    cm=N.new('ShaderNodeCombineColor'); 
    for k in range(3): Lk.new(mx.outputs[0],cm.inputs[k])
    Lk.new(cm.outputs[0],bsdf.inputs['Base Color'])
    for i,(x,y,r) in enumerate([(1.55,-0.95,25),(2.15,-1.35,35)]):
        p=FG.visitor(f'police{i}'); FG.MQ.pose(p,{**FG.ARMS_DOWN}); p.location=(x,y,0.818); p.rotation_euler=(0,0,math.radians(r))
    lt=bpy.data.lights.new('bulb','POINT'); lt.energy=A.get('bulbW',60); lt.color=(1,0.62,0.32); lt.shadow_soft_size=0.04; lo=bpy.data.objects.new('bulb',lt); link(lo); lo.location=(-0.7,-0.05,2.1)
    lb=bpy.data.lights.new('corr','AREA'); lb.energy=A.get('corrW',380); lb.size=1.6; lb.color=(0.3,0.5,1.0); ob=bpy.data.objects.new('corr',lb); link(ob); ob.location=(2.6,-2.4,2.6); aim(ob,(-0.6,0.8,0.9))
    def anim(t):
        a=Vector(A.get('ja',[-1.0,-2.6,1.5])).lerp(Vector(A.get('jb',[-0.85,-2.15,1.42])),ease(t)); tg=Vector(A.get('jt',[-0.35,0.7,1.0])); return a,tg,A.get('jlens',32),4,(Vector((-0.6,0.6,1))-a).length
if SHOT=='K1':
    world((0.3,0.4,0.4),0.0)
    wl=ph.tex_mat('hw','blue_plaster_weathered',scale=2.2,tint=(0.8,0.95,0.9),value=0.8)
    box('hf',(4,10,0.05),(0,2,0),ph.tex_mat('hfl','concrete',scale=1.2,value=0.75,rough_mul=0.5))
    ph.model('wheelchair_01',(-1.05,2.6,0),rot=(0,0,35))
    box('hl',(0.2,10,3),(-1.6,2,1.5),wl); box('hr',(0.2,10,3),(1.6,2,1.5),wl); box('hc',(4,10,0.1),(0,2,3),wl)
    box('hend',(4,0.2,3),(0,6.5,1.5),wl)
    # bed
    met=mat('bedm',(0.7,0.72,0.72),0.3,metal=0.8)
    box('hbed',(0.95,2.0,0.12),(0,3.5,0.62),met); 
    for x in (-0.45,0.45):
        for y in (2.55,4.45): cyl('leg',0.02,0.6,(x,y,0.3),met,verts=10)
    box('hboard',(0.95,0.04,0.5),(0,4.5,0.95),met)
    box('hsheet',(1.0,2.0,0.12),(0,3.5,0.74),noisy_mat('hs',(0.75,0.76,0.74),0.08,12,0.9,0.4),bevel=0.05)
    box('pillow',(0.6,0.35,0.12),(0,4.2,0.86),noisy_mat('pl',(0.8,0.8,0.78),0.05,8,0.9,0.3),bevel=0.05)
    # tube light
    for y in (1.0,4.0):
        ph.model('mounted_fluorescent_lights',(0,y,2.95),rot=(0,0,90),scale=1.3)
        lt=bpy.data.lights.new('tl','AREA'); lt.energy=18; lt.shape='RECTANGLE'; lt.size=0.1; lt.size_y=1.2; lt.color=(0.8,0.95,1.0)
        lo=bpy.data.objects.new('tl',lt); link(lo); lo.location=(0,y,2.85)
    def anim(t):
        a=Vector((0.25,-0.8,1.45)).lerp(Vector((0.15,0.6,1.3)),ease(t)); tg=Vector((0,3.6,0.8)); return a,tg,35,4,(tg-a).length
if SHOT=='K2':
    # Delhi street at night, Nov 1971: old buildings, sodium street lamps, wet road, an Ambassador coming at us
    random.seed(7)
    world((0.012,0.018,0.035),A.get('k2w',0.45))
    road=ph.tex_mat('as3','asphalt_02',scale=4,value=0.35,rough_mul=A.get('wet',1.0))
    box('road3',(9,260,0.1),(0,90,-0.05),road)
    pav=ph.tex_mat('pav','concrete',scale=1.5,value=0.55)
    for sx in (-1,1):
        box(f'pav{sx}',(3.2,260,0.18),(sx*6.1,90,0.04),pav); box(f'curb{sx}',(0.2,260,0.2),(sx*4.55,90,0.05),mat('curb',(0.3,0.29,0.27),0.7))
    for i in range(45): box(f'dash{i}',(0.12,2.2,0.012),(0,i*6-12,0.006),mat('dash3',(0.55,0.55,0.5),0.5))
    plasters=[(0.42,0.33,0.22),(0.36,0.3,0.24),(0.3,0.28,0.25),(0.45,0.38,0.28),(0.33,0.25,0.2),(0.4,0.36,0.31)]
    win_d=mat('windark',(0.02,0.02,0.025),0.2)
    win_l=mat('winlit',(0,0,0),1,emit=(1.0,0.62,0.28),estr=A.get('winE',4))
    win_c=mat('winblue',(0,0,0),1,emit=(0.55,0.7,1.0),estr=2.5)
    shut=noisy_mat('shutter',(0.2,0.2,0.21),0.2,60,0.5,0.4)
    rail=mat('rail',(0.04,0.04,0.04),0.5,metal=0.6)
    for sx in (-1,1):
        y=-14
        while y<190:
            w=random.uniform(5,9); h=random.uniform(7,13); col=random.choice(plasters)
            fx=sx*(7.7+0.0); cx=sx*(7.7+4)
            box(f'bld{sx}{int(y)}',(8,w-0.15,h),(cx,y+w/2,h/2),ph.tex_mat(f'pl{sx}{int(y)}',random.choice(['clay_plaster','beige_wall_001','brick_wall_001']),scale=2.2,tint=tuple(c*2.0 for c in col),value=0.7))
            # ground-floor shop shutters
            ph.model('rollershutter_door',(fx-sx*0.05,y+0.5 if sx>0 else y+w-0.5,0),rot=(0,0,90*sx),scale=min(1.0,(w-1.0)/3.1))
            # upper floors: windows + small balconies
            fl=int((h-3.2)/3.0)
            for k in range(fl):
                zc=3.2+1.6+k*3.0
                nw=max(1,int((w-1)/1.9))
                for j in range(nw):
                    wy=y+0.7+(j+0.5)*(w-1.4)/nw
                    r=random.random(); m_=win_l if r<A.get('litp',0.22) else (win_c if r<0.33 else win_d)
                    box(f'w{sx}{int(y)}{k}{j}',(0.1,0.9,1.4),(fx-sx*0.0,wy,zc),m_)
                if random.random()<0.6:
                    box(f'bal{sx}{int(y)}{k}',(0.9,w*0.7,0.12),(fx+sx*-0.45,y+w/2,zc-0.85),noisy_mat('balc',col,0.2,10,0.9,0.2))
                    box(f'rl{sx}{int(y)}{k}',(0.04,w*0.7,0.8),(fx+sx*-0.88,y+w/2,zc-0.4),rail)
            y+=w
    # sodium street lamps + poles and sagging wires
    pole=mat('pole',(0.08,0.08,0.08),0.5,metal=0.5)
    for i in range(12):
        yy=-6+i*16; sx=1 if i%2==0 else -1
        ph.model('street_lamp_01',(sx*4.9,yy,0),rot=(0,0,90 if sx>0 else -90),scale=1.0)
        L=bpy.data.lights.new(f'sl{i}','POINT'); L.energy=A.get('lampW',260); L.color=A.get('lampC',(0.85,0.92,1.0)); L.shadow_soft_size=0.25
        lo=bpy.data.objects.new(f'sl{i}',L); link(lo); lo.location=(sx*4.9,yy,3.6)
    for sx in (-1,1):
        pts=[Vector((sx*7.6,yy*1.0,7.0-0.6*math.sin(((yy+6)%16)/16*math.pi))) for yy in [i*1.0 for i in range(-8,185)]]
        tube(f'wire{sx}',pts,0.012,mat('wire',(0.02,0.02,0.02),0.5),seg=4)
    # the car: Hindustan Ambassador (Sketchfab, rSquare, CC BY 4.0)
    before=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath='/home/user/dl/amb/hindustan_ambassador.glb')
    imp=[o for o in bpy.data.objects if o not in before]
    car=bpy.data.objects.new('car',None); link(car)
    import numpy as _np
    for o in imp:   # the model's parking-light lenses are textured green; make them amber
        if o.type!='MESH': continue
        for mm in o.data.materials:
            if not mm or not mm.name.startswith('blinn1'): continue
            for nd in mm.node_tree.nodes:
                if nd.type=='TEX_IMAGE' and nd.image and nd.image.colorspace_settings.name=='sRGB' and not nd.image.get('amber'):
                    im=nd.image; im.pixels[0]
                    px=_np.empty(im.size[0]*im.size[1]*4,_np.float32); im.pixels.foreach_get(px); px=px.reshape(-1,4)
                    g=(px[:,1]>px[:,0]+0.06)&(px[:,1]>px[:,2]+0.06)
                    v=px[g,1]; px[g,0]=_np.clip(v*4.0,0,1); px[g,1]=_np.clip(v*1.6,0,1); px[g,2]=0.01
                    im.pixels.foreach_set(px.ravel()); im.update(); im['amber']=1; print('AMBER px',im.name,int(g.sum()))
    for o in imp:
        if o.type=='MESH':
            for mm in o.data.materials:
                if mm and mm.name.startswith('blinn2'):   # windows: make the glass see-through so the people show
                    bb=[n for n in mm.node_tree.nodes if n.type=='BSDF_PRINCIPLED'][0]
                    for lk in list(bb.inputs['Alpha'].links): mm.node_tree.links.remove(lk)
                    bb.inputs['Alpha'].default_value=A.get('glassA',0.22); bb.inputs['Roughness'].default_value=0.05
                    for lk in list(bb.inputs['Base Color'].links): mm.node_tree.links.remove(lk)
                    bb.inputs['Base Color'].default_value=(0.05,0.055,0.06,1)
    for o in imp:
        if o.parent is None: o.parent=car
    # model front is +x; turn it to face the camera (-y)
    for o in imp:
        if o.parent==car: o.rotation_mode='XYZ'; o.rotation_euler.z+=math.radians(-90)
    for x in (-A.get('hlx',0.68),A.get('hlx',0.68)):
        d=cyl('hl',0.115,0.03,(x,A.get('hly',-2.1),A.get('hlz',0.78)),mat('hlm3',(0,0,0),1,emit=(1,0.93,0.78),estr=80),rot=(math.radians(90),0,0)); d.parent=car
        sp=bpy.data.lights.new('spot','SPOT'); sp.energy=A.get('headW',9000); sp.spot_size=math.radians(55); sp.spot_blend=0.6; sp.color=(1,0.93,0.8); sp.shadow_soft_size=0.05
        so=bpy.data.objects.new('spot',sp); link(so); so.parent=car; so.location=(x,A.get('hly',-2.1)-0.07,A.get('hlz',0.78)); so.rotation_euler=(math.radians(93),0,0)
    for x in (-0.6,0.6):
        d=cyl('tl',0.06,0.02,(x,2.3,0.8),mat('tlm',(0,0,0),1,emit=(1,0.1,0.05),estr=10),rot=(math.radians(90),0,0)); d.parent=car
    # people inside, lit by a dim cabin light (driver on the right, as in Indian cars)
    pm=noisy_mat('occ',(0.05,0.04,0.035),0.2,20,0.6,0.1); hm=mat('occh',(0.09,0.06,0.045),0.5)
    for (x,y) in A.get('occ',[(-0.34,0.05),(0.34,0.05),(0.3,0.95)]):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.095,location=(x,y,1.27),segments=16,ring_count=10); hd=bpy.context.object; hd.scale=(0.9,1.0,1.12); hd.data.materials.append(hm); hd.parent=car
        for pp in hd.data.polygons: pp.use_smooth=True
        cyl('neck',0.045,0.12,(x,y,1.13),hm,verts=10).parent=car
        sh=box('shoulder',(0.44,0.24,0.32),(x,y+0.02,0.98),pm,bevel=0.06); sh.parent=car
    il=bpy.data.lights.new('cabin','POINT'); il.energy=A.get('cabW',14); il.color=(1.0,0.72,0.42); il.shadow_soft_size=0.15
    io=bpy.data.objects.new('cabin',il); link(io); io.parent=car; io.location=A.get('cabL',(0,-0.4,1.42))
    moon=bpy.data.lights.new('moon','SUN'); moon.energy=A.get('k2m',0.25); moon.color=(0.55,0.65,1)
    mo=bpy.data.objects.new('moon',moon); link(mo); mo.rotation_euler=(math.radians(55),0,math.radians(30))
    def anim(t):
        car.location=(1.6,95-88*t**1.25,0)
        a=Vector(A.get('k2a',[3.4,-6.0,1.05])); tg=Vector(A.get('k2t',[0.6,30,2.2])); return a,tg,A.get('k2lens',35),5,(car.location-a).length
FPS=24; N=int(A.get('dur',DUR[SHOT])*FPS); frames=FR if FR is not None else list(range(N))
os.makedirs(OUT,exist_ok=True)
for f in frames:
    t=f/max(1,N-1)
    a,tg,lens,fs,fd=anim(t); cam.location=a; aim(cam,tg); cam.data.lens=lens; cam.data.dof.aperture_fstop=fs; cam.data.dof.focus_distance=fd
    s.render.filepath=f'{OUT}/{f:04d}.png'; bpy.ops.render.render(write_still=True); print('frame',f,flush=True)
