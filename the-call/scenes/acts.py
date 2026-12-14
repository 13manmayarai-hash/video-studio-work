# Acts 3-7 + epilogue sets for The Call. Assets: Poly Haven (CC0), MakeHuman (CC0), Ambassador (Sketchfab rSquare CC BY 4.0).
import bpy, sys, os, math, random
sys.path.insert(0, os.path.dirname(__file__))
from common import *
from props import *
from mathutils import Vector
import figures as FG
import ph, bmesh
import lib2, paper as PP
A=args(); SHOT=A.get('shot','G1'); OUT=A.get('out','/home/user/call/test/a_'+SHOT); SPP=A.get('spp',12)
FR=A.get('frames',None); RES=A.get('res',1.0)
s=reset(); s.cycles.samples=SPP; s.render.resolution_percentage=int(RES*100)
lib2.A=A
if A.get('expo') is not None: s.view_settings.exposure=A['expo']
cam=camera((0,-10,2),(0,0,2),lens=35,fstop=4,focus=10)
EXPO={'PS2':-1.1,'O1':-0.4,'CO':1.3,'G3':-0.2,'TJ':0.6,'RD':0.8,'GH':0.4,'HC':0.2}
if SHOT in EXPO and A.get('expo') is None: s.view_settings.exposure=EXPO[SHOT]
DUR={'PSF':6.0,'CM':5.0,'MG':5.0,'RP':3.5,'RP2':4.5,'TJ':5.0,'JGD':5.0,'LT':5.0,'RD':5.0,'NP':4.0,'HC':6.0,'PH':5.0,'PHD':5.0,'LS':5.0,'LS2':4.5,'CH':3.5,'CT':5.0,'CT2':4.5,'CL':3.0,'ST':3.5,'GH':4.0,'CO':4.5,'RM':5.0,'RM2':4.5,'HN':4.0,'BX':4.5,'G1':5.0,'G2':3.5,'G3':4.0,'G4':7.5,'O1':4.6,'PS1':7.0,'PS2':6.5}

def objmode():
    o=bpy.context.object
    if o and o.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
def sbox(name,size,loc,m=None,rot=(0,0,0),bevel=0.0):
    """box built from data (safe after posing figures)"""
    me=bpy.data.meshes.new(name+'_m'); b=bmesh.new(); b.loops.layers.uv.new('UVMap'); bmesh.ops.create_cube(b,size=1.0,calc_uvs=True); b.to_mesh(me); b.free()
    o=bpy.data.objects.new(name,me); link(o); o.scale=size; o.location=loc; o.rotation_euler=rot
    if m: me.materials.append(m)
    if bevel: bv=o.modifiers.new('b','BEVEL'); bv.width=bevel/max(min(size),1e-3); bv.segments=2
    return o
def uvplane(name,w,h,loc,m,rz=0.0):
    me=bpy.data.meshes.new(name+'_m'); me.from_pydata([(-w/2,-h/2,0),(w/2,-h/2,0),(w/2,h/2,0),(-w/2,h/2,0)],[],[(0,1,2,3)])
    uv=me.uv_layers.new(name='UVMap')
    for i,c in enumerate(((0,0),(1,0),(1,1),(0,1))): uv.data[i].uv=c
    o=bpy.data.objects.new(name,me); link(o); o.location=loc; o.rotation_euler=(0,0,math.radians(rz)); me.materials.append(m); return o
def area(name,W,size,col,loc,look,shape='SQUARE'):
    l=bpy.data.lights.new(name,'AREA'); l.energy=W; l.size=size; l.color=col; l.shape=shape
    o=bpy.data.objects.new(name,l); link(o); o.location=loc; aim(o,look); return o
def point(name,W,col,loc,r=0.05):
    l=bpy.data.lights.new(name,'POINT'); l.energy=W; l.color=col; l.shadow_soft_size=r
    o=bpy.data.objects.new(name,l); link(o); o.location=loc; return o
def spot(name,W,col,loc,look,deg=40,blend=0.5,r=0.05):
    l=bpy.data.lights.new(name,'SPOT'); l.energy=W; l.color=col; l.spot_size=math.radians(deg); l.spot_blend=blend; l.shadow_soft_size=r
    o=bpy.data.objects.new(name,l); link(o); o.location=loc; aim(o,look); return o
def sun(E,rx,rz,col=(1,0.9,0.75),ang=0.8):
    l=bpy.data.lights.new('sun','SUN'); l.energy=E; l.angle=math.radians(ang); l.color=col
    o=bpy.data.objects.new('sun',l); link(o); o.rotation_euler=(math.radians(rx),0,math.radians(rz)); return o
def haze(size,loc,dens=0.012,col=(1,1,1)):
    """light mist so lamps and windows make visible beams"""
    o=sbox('haze',size,loc); m=bpy.data.materials.new('haze'); nt=m.node_tree; N=nt.nodes
    N.remove(N['Principled BSDF']); v=N.new('ShaderNodeVolumePrincipled'); v.inputs['Density'].default_value=A.get('haze',dens); v.inputs['Color'].default_value=(*col,1)
    nt.links.new(v.outputs[0],N['Material Output'].inputs['Volume']); o.data.materials.append(m); return o
def fit_model(asset,loc,width=None,height=None,rot=(0,0,0),axis=0):
    """import a Poly Haven model and scale it to a target width (along axis) or height"""
    e=ph.model(asset,(0,0,0),rot=rot); bpy.context.view_layer.update()
    lo,hi=ph.bbox(e); sz=Vector(hi)-Vector(lo)
    k=(width/sz[axis]) if width else (height/sz[2] if height else 1.0)
    e.scale=(k,k,k); bpy.context.view_layer.update(); lo,hi=ph.bbox(e)
    e.location=Vector(loc)-Vector(((lo[0]+hi[0])/2,(lo[1]+hi[1])/2,lo[2])); bpy.context.view_layer.update(); return e

# --- people
POLICE=[]
def khaki(name):   # 1971 Delhi Police (Rajiv: Indian police uniform): khaki shirt + trousers, peaked cap, leather belt, shoulder straps
    a=lib2.police(name); POLICE.append(a); return a
def grey_staff(name,k=0):
    if k==0: return FG.dress(name,[('male_casualsuit03','male_casualsuit03.mhclo',None,0.8,0.2,(0.0,0.35,1.1),None,(0.11,0.11,0.12),(0.32,0.34,0.4)),('shoes02','shoes02.mhclo',None,0.4)])
    if k==1: return FG.dress(name,[('male_casualsuit05','male_casualsuit05.mhclo',None,0.85,0.2,(0.0,0.6,1.0),None,(0.2,0.17,0.13),None),('shoes04','shoes04.mhclo',None,0.4)])
    return FG.dress(name,[('male_casualsuit01','male_casualsuit01.mhclo',(0.6,0.62,0.64),0.8,0.25,(0.0,0.0,2.6),None,(0.16,0.16,0.17),None),('shoes01','shoes01.mhclo',None,0.4)])
def place(arm,loc,rz,pose=None):
    if pose: FG.MQ.pose(arm,pose)
    arm.location=loc; arm.rotation_euler=(0,0,math.radians(rz)); objmode(); return arm
SEAT_HANDS={**FG.ARMS_DOWN,**FG.SEATED,'uarm.L':('aim',(0.15,-0.25,-1)),'farm.L':('aim',(-0.05,-1,-0.05)),'uarm.R':('aim',(-0.15,-0.25,-1)),'farm.R':('aim',(0.05,-1,-0.05))}

if SHOT=='DIMS':
    for i,a_ in enumerate(A['assets']):
        e=ph.model(a_,(i*10,0,0)); lo,hi=ph.bbox(e); print('DIM',a_,tuple(round(h-l,3) for l,h in zip(lo,hi)),flush=True)
        if A.get('back'):
            bpy.context.view_layer.update(); pts=[]
            for o in [e]+list(e.children_recursive):
                if o.type=='MESH': pts+=[o.matrix_world@v.co for v in o.data.vertices]
            zc=lo.z+0.7*(hi.z-lo.z); up=[p for p in pts if p.z>zc]; lowp=[p for p in pts if p.z<lo.z+0.5*(hi.z-lo.z)]
            cu=sum(up,Vector())/len(up); cl=sum(lowp,Vector())/len(lowp); print('BACK',a_,'upper-centre minus lower-centre',tuple(round(v,3) for v in (cu-cl)), 'seat z approx', round(lo.z+0.48*(hi.z-lo.z),3))
    sys.exit(0)
# =================================================================== ACT 3
if SHOT in ('G1','G2','G3','G4'):   # Prime Minister's residence: wall, iron gate, sentry (dramatised, not the real gate)
    ph.hdri_world('kloofendal_43d_clear_puresky',strength=A.get('skyS',0.55),rot_z=60)
    sun(A.get('sunE',6.5),A.get('sunX',28),A.get('sunZ',-35))
    sbox('road',(90,40,0.1),(0,-22,-0.05),ph.tex_mat('asph','asphalt_02',scale=1.3,value=0.7))
    sbox('foot',(90,3,0.16),(0,-1.5,0.08),ph.tex_mat('pave','concrete',scale=1.5,value=0.9))
    sbox('lawn',(90,30,0.1),(0,15,0.0),ph.tex_mat('grass','concrete_floor_02',scale=2,tint=(0.35,0.42,0.22),value=0.7))
    wall=ph.tex_mat('wall','plastered_wall',scale=2.2,tint=(1.0,0.93,0.8),value=0.95)
    cap=ph.tex_mat('cap','old_sandstone_02',scale=1.2,tint=(1.0,0.85,0.7),value=0.9)
    for sx in (-1,1):
        sbox(f'wall{sx}',(22,0.4,2.6),(sx*(2.9+11),0.2,1.3),wall); sbox(f'wcap{sx}',(22,0.55,0.14),(sx*(2.9+11),0.2,2.67),cap)
        sbox(f'pil{sx}',(0.8,0.8,3.3),(sx*2.6,0.2,1.65),cap); sbox(f'pcap{sx}',(1.0,1.0,0.2),(sx*2.6,0.2,3.4),cap)
    g=fit_model('large_iron_gate',(0,0.2,0),width=4.4)
    for i,(x,y) in enumerate(((-9,8),(7,8.5),(-17,9),(15,7.5))):
        ph.model('jacaranda_tree' if i%2==0 else 'island_tree_02',(x,y,0),rot=(0,0,i*70),scale=1.2+0.2*i%2)
    # sentry box and sentry
    sb=ph.tex_mat('sbx','plastered_wall',scale=1.0,tint=(0.85,0.8,0.7),value=0.8)
    sbox('sbL',(0.08,1.0,2.3),(3.55,-0.9,1.15),sb); sbox('sbR',(0.08,1.0,2.3),(4.55,-0.9,1.15),sb); sbox('sbB',(1.08,0.08,2.3),(4.05,-0.42,1.15),sb)
    sbox('sbT',(1.3,1.25,0.1),(4.05,-0.9,2.35),mat('sbroof',(0.25,0.12,0.08),0.7))
    sn=place(khaki('sentry'),(3.0,-1.75,0.818+0.16),-15,{**FG.ARMS_DOWN,'head':('rot',(0,0,1),-25)})
    mh=place(FG.malhotra(),(0.25,-1.1,0.818+0.16),180,{**FG.ARMS_DOWN,'head':('rot',(1,0,0),-4)})
    car=lib2.make_car(night=False,occ=[]); car.location=(A.get('carx',-8.0),-4.3,0); car.rotation_euler=(0,0,math.radians(90))
    if SHOT=='G3': area('lawnbounce',A.get('bounceW',50),1.5,(1.0,0.95,0.85),(0.3,0.7,1.7),(0.25,-1.1,1.6))
    def anim(t):
        if SHOT=='G1':
            a=Vector((-5.6,-10.2,1.15)).lerp(Vector((-5.0,-9.3,1.15)),ease(t)); tg=Vector((0.6,0.2,1.6)); return a,tg,30,8,(Vector((0.25,-1.1,1.5))-a).length
        if SHOT=='G2':
            a=Vector((3.6,-2.55,1.75)).lerp(Vector((3.5,-2.5,1.74)),ease(t)); tg=Vector((0.25,-1.1,1.55)); return a,tg,55,2.8,(tg-a).length
        if SHOT=='G3':
            a=Vector((0.32,1.0,1.62)).lerp(Vector((0.3,0.75,1.62)),ease(t)); tg=Vector((0.25,-1.1,1.6)); return a,tg,50,1.8,0.95
        a=Vector((-2.6,-10.5,6.2)).lerp(Vector((-2.0,-9.2,5.4)),ease(t)); tg=Vector((0.25,-1.1,1.0)); return a,tg,40,8,(tg-a).length

if SHOT=='O1':   # back at the bank: staff round an open ledger
    floor=ph.tex_mat('of','floor_tiles_06',scale=1.0,value=0.7); wl=ph.tex_mat('ow','beige_wall_002',scale=2.0,tint=(0.86,0.9,0.8),value=0.75)
    sbox('ofl',(8,8,0.05),(0,0,0),floor); sbox('obk',(8,0.1,3.4),(0,2.6,1.7),wl); sbox('ort',(0.1,8,3.4),(3.2,0,1.7),wl)
    sbox('olw',(0.1,8,3.4),(-3.2,0,1.7),wl); sbox('oce',(8,8,0.1),(0,0,3.45),mat('ceil',(0.6,0.58,0.54),0.9))
    # window cut in left wall: bright pane + warm sun shaft
    sbox('win',(0.05,1.6,1.5),(-3.12,0.3,1.9),mat('wing',(0,0,0),1,emit=(1.0,0.95,0.85),estr=A.get('winE',3)))
    for k in range(4): sbox(f'wbar{k}',(0.06,0.03,1.5),(-3.08,-0.3+k*0.4,1.9),mat('wbr',(0.05,0.05,0.05),0.6))
    area('winkey',A.get('winW',900),1.5,(1.0,0.86,0.66),(-3.0,0.3,1.9),(0.2,0.5,1.0))
    sun(A.get('sunE',3.0),55,-70,col=(1,0.88,0.7),ang=1.0)
    d=fit_model('metal_office_desk',(0,0.7,0),width=1.8)
    lrows=[('20.5','Cash received','Rs. 4,250'),('','Cash paid','Rs. 1,175'),('21.5','Remittance','Rs. 22,000'),('','Chest balance','checked'),('22.5','Cash received','Rs. 3,060'),('','','')]
    rrows=[('24.5','Opening balance','checked'),('','Chest withdrawal','Rs. 60,00,000'),('','Voucher','  ?'),('','',''),('','','')]
    PP.bound_book('ledger',(0,0.68,0.712),0,PP.save(PP.ruled_register(11,lrows,header='CASH BOOK'),'led_l.png'),PP.save(PP.ruled_register(12,rrows),'led_r.png'),w=0.27,h=0.38,cover=(0.22,0.05,0.04),seed=2)
    fit_model('ceiling_fan',(0,0.6,2.85),height=0.5); fit_model('wall_clock',(1.2,2.54,2.3),width=0.35,rot=(90,0,0))
    fit_model('steel_frame_shelves_01',(2.4,2.1,0),height=2.0); fit_model('drawer_cabinet',(-2.3,2.1,0),width=0.8)
    for j in range(2): fit_model('book_encyclopedia_set_01',(2.15+j*0.5,2.1,1.0),width=0.45)
    s0=place(grey_staff('st0',0),(-0.45,0.05,0.818),200,{**FG.ARMS_DOWN,'uarm.L':('aim',(0.15,-0.45,-0.85)),'farm.L':('aim',(-0.15,-0.9,-0.45)),'hand.L':('aim',(-0.1,-0.6,-0.8)),'neck':('rot',(1,0,0),22)})
    s1=place(grey_staff('st1',1),(0.75,0.1,0.818),160,{**FG.ARMS_DOWN,'neck':('rot',(1,0,0),15),'head':('rot',(0,0,1),10)})
    s2=place(grey_staff('st2',2),(0.15,1.45,0.818),0,{**FG.ARMS_DOWN,'neck':('rot',(1,0,0),20),'uarm.L':('aim',(0.18,-0.5,-0.85)),'farm.L':('aim',(0.0,-0.55,-0.85)),'uarm.R':('aim',(-0.18,-0.5,-0.85)),'farm.R':('aim',(0.0,-0.55,-0.85)),'chest':('rot',(1,0,0),12)})
    area('tube',A.get('tubeW',90),1.2,(0.85,0.95,1.0),(0,0.6,3.3),(0,0.6,0),'RECTANGLE')
    area('rim',A.get('rimW',140),0.8,(1,0.9,0.75),(1.6,2.4,2.6),(0,0.8,1.4))
    haze((6.3,5.1,3.3),(0,0,1.7),0.004)
    def anim(t):
        a=Vector((1.6,-2.6,1.95)).lerp(Vector((1.3,-2.1,1.9)),ease(t)); tg=Vector((0,0.75,1.0)); return a,tg,32,4,(tg-a).length

if SHOT in ('PS1','PS2'):   # Parliament Street police station (dramatised room)
    floor=ph.tex_mat('pf','floor_tiles_06',scale=1.1,value=0.55,tint=(0.9,0.85,0.75))
    wl=ph.tex_mat('pw','blue_plaster_weathered',scale=2.2,tint=(0.95,0.9,0.75),value=0.45)
    sbox('pfl',(8,8,0.05),(0,0,0),floor); sbox('pbk',(8,0.1,3.4),(0,2.3,1.7),wl); sbox('plw',(0.1,8,3.4),(-3,0,1.7),wl); sbox('prw',(0.1,8,3.4),(3,0,1.7),wl)
    sbox('pce',(8,8,0.1),(0,0,3.45),mat('pceil',(0.5,0.5,0.47),0.9))
    # tall barred window behind the officers, blown out
    sbox('pwin',(1.7,0.05,1.9),(0.1,2.24,1.9),mat('pwg',(0,0,0),1,emit=(0.85,0.92,1.0),estr=A.get('winE',5)))
    for k in range(6): sbox(f'pbar{k}',(0.03,0.06,1.9),(-0.6+k*0.28,2.2,1.9),mat('pbr',(0.03,0.03,0.03),0.6))
    area('pwinL',A.get('winW',380 if SHOT=='PS1' else 110),1.8,(0.8,0.9,1.0),(0.1,2.15,1.9),(0.1,0,1.1))
    d=fit_model('metal_office_desk',(0,0.85,0),width=2.0)
    for x in (-0.45,0.45): fit_model('painted_wooden_chair_01',(x,1.5,0),height=0.96,rot=(0,0,0))
    fit_model('painted_wooden_chair_01',(0.1,-0.25,0),height=0.96,rot=(0,0,180))
    fit_model('steel_frame_shelves_01',(-2.2,1.9,0),height=2.0)
    for j in range(2): fit_model('book_encyclopedia_set_01',(-2.45+j*0.5,1.9,1.0),width=0.45)
    fit_model('drawer_cabinet',(2.3,1.9,0),width=0.8); fit_model('ceiling_fan',(0,0.6,2.85),height=0.5)
    fit_model('clipboard',(0.55,0.75,0.79),width=0.24); fit_model('stationery_supplies',(-0.6,0.95,0.79),width=0.25)
    lamp=fit_model('desk_lamp_arm_01',(-0.55,0.6,0.79),height=0.45,rot=(0,0,-30))
    point('lampbulb',A.get('lampW',60),(1.0,0.74,0.45),(-0.38,0.45,1.12),r=0.03)
    area('bulbkey',A.get('keyW',220 if SHOT=='PS1' else 25),0.9,(1.0,0.8,0.55),(0.9,-0.6,2.9),(0,1.3,1.2))   # hanging bulb over the visitor's chair: warm key on the officers' faces
    prow_l=[('24.5','9.10 am. Constable on beat duty',''),('','10.40 am. Lost bicycle reported',''),('','11.55 am. Petty quarrel settled',''),('','1.20 pm. Patrol returned',''),('','','')]
    prow_r=[('24.5','2.30 pm. Complainant V.P. Malhotra',''),('','came to P.S. States he was cheated',''),('','of Rs. 60,00,000. Box put in a',''),('','taxi at Sardar Patel Marg.',''),('','Search for the taxi started.','')]
    PP.bound_book('diary',(0,0.62,0.79),0,PP.save(PP.ruled_register(22,prow_l,header='DAILY DIARY'),'dd_l.png'),PP.save(PP.ruled_register(21,prow_r),'dd_r.png'),w=0.24,h=0.34,cover=(0.08,0.1,0.18),seed=4)
    phone((0.5,1.0,0.79),rot_z=200)
    o1=place(khaki('off1'),(-0.45,1.42,0.47),0,{**SEAT_HANDS,'neck':('rot',(1,0,0),6)})
    o2=place(khaki('off2'),(0.45,1.42,0.47),0,{**SEAT_HANDS,'uarm.R':('aim',(-0.1,-0.4,-0.9)),'farm.R':('aim',(0.2,-1,0.0)),'neck':('rot',(1,0,0),12)})
    mh=place(FG.malhotra(),(0.1,-0.17,0.47),180,{**SEAT_HANDS,'neck':('rot',(1,0,0),4)})
    o3=place(khaki('off3'),(1.25,0.55,0.818),120,{**FG.ARMS_DOWN,'head':('rot',(0,0,1),-20)})
    area('rimP',A.get('rimW',120),0.6,(0.8,0.9,1.0),(0,2.0,2.6),(0,1.2,1.3))
    haze((5.9,4.6,3.3),(0,0,1.7),0.014 if SHOT=='PS1' else 0.003)
    def anim(t):
        if SHOT=='PS1':
            a=Vector((-1.4,-2.5,1.05)).lerp(Vector((-1.1,-2.0,1.05)),ease(t)); tg=Vector((0.1,1.2,1.2)); return a,tg,30,4,(Vector((0,1.3,1.3))-a).length
        a=Vector((0.12,0.12,1.22)).lerp(Vector((0.1,0.22,1.15)),ease(t)); tg=Vector((0.06,0.6,0.8)); return a,tg,52,2.8,(tg-a).length

if SHOT=='PSF':   # Fern-style test: the police station, fuller room, sun beams through the bars, people moving
    floor=ph.tex_mat('pf','floor_tiles_06',scale=0.9,value=0.5,tint=(0.9,0.85,0.75))
    wl=ph.tex_mat('pw','blue_plaster_weathered',scale=2.0,tint=(0.95,0.9,0.75),value=0.5)
    low=ph.tex_mat('pwl','damaged_plaster',scale=1.6,tint=(0.55,0.62,0.55),value=0.5)
    sbox('pfl',(9,9,0.05),(0,0,0),floor)
    # back wall with a real window opening so sunlight can come in
    WX0,WX1,WZ0,WZ1=-0.75,0.95,1.0,2.9
    sbox('pbkL',(WX0+3.5,0.2,3.4),((WX0-3.5)/2,2.35,1.7),wl); sbox('pbkR',(3.5-WX1,0.2,3.4),((WX1+3.5)/2,2.35,1.7),wl)
    sbox('pbkB',(WX1-WX0,0.2,WZ0),((WX0+WX1)/2,2.35,WZ0/2),wl); sbox('pbkT',(WX1-WX0,0.2,3.4-WZ1),((WX0+WX1)/2,2.35,(WZ1+3.4)/2),wl)
    for nm,x in (('plw',-3.5),('prw',3.5)): sbox(nm,(0.2,8.6,3.4),(x,-1.95,1.7),wl)
    sbox('pdado',(7,0.02,1.0),(0,2.24,0.5),low); sbox('pdadoL',(0.02,5,1.0),(-3.39,0,0.5),low); sbox('pdadoR',(0.02,5,1.0),(3.39,0,0.5),low)
    sbox('pce',(9,8.6,0.1),(0,-1.95,3.45),mat('pceil',(0.45,0.44,0.4),0.9))
    for k in range(7): sbox(f'pbar{k}',(0.028,0.03,WZ1-WZ0),(WX0+0.12+k*0.24,2.3,(WZ0+WZ1)/2),mat('pbr',(0.03,0.03,0.03),0.5,metal=0.6))
    sbox('psill',(WX1-WX0+0.1,0.32,0.05),((WX0+WX1)/2,2.2,WZ0),mat('sill',(0.3,0.28,0.24),0.7))
    sk=sbox('psky',(14,0.1,10),(0,9,3),mat('skyp',(0,0,0),1,emit=(0.75,0.85,1.0),estr=A.get('skyE',1.6))); sk.visible_shadow=False; sk.visible_volume_scatter=False
    sun(A.get('sunE',25.0),A.get('sunX',-50),A.get('sunZ',4),col=(1.0,0.84,0.62),ang=0.5)   # low afternoon sun through the bars, raking toward the camera
    # furniture
    fit_model('metal_office_desk',(0,0.85,0),width=2.0)
    for x in (-0.45,0.45): fit_model('painted_wooden_chair_01',(x,1.5,0),height=0.96)
    fit_model('painted_wooden_chair_01',(0.1,-0.25,0),height=0.96,rot=(0,0,180))
    fit_model('wooden_bookshelf_worn',(-3.15,0.9,0),height=2.1,rot=(0,0,-90))
    for j in range(3): fit_model('book_encyclopedia_set_01',(-3.18,0.4+j*0.45,1.33),width=0.42,rot=(0,0,-90))
    fit_model('binder_notebook',(-3.1,1.3,0.93),width=0.35,rot=(0,0,-90))
    fit_model('steel_frame_shelves_02',(2.85,1.6,0),height=2.0,rot=(0,0,90))
    for j,z in enumerate((0.05,0.75,1.42)): fit_model('cardboard_box_01',(2.85,1.4+0.35*(j%2),z),width=0.42)
    fit_model('vintage_cabinet_01',(2.9,-0.3,0),height=1.3,rot=(0,0,90))
    fit_model('vintage_radio_transceiver',(2.9,-0.3,1.3),width=0.45,rot=(0,0,90))
    fit_model('painted_wooden_bench',(-2.9,-1.0,0),width=1.6,rot=(0,0,-90))
    fit_model('ceiling_fan',(0,0.4,2.95),height=0.45); fan=bpy.data.objects[[o.name for o in bpy.data.objects if 'ceiling_fan' in o.name.lower() and o.type=='EMPTY'][0]]
    fit_model('caged_hanging_light',(1.0,-0.6,2.9),height=0.5); point('cbulb',A.get('bulbW',45),(1.0,0.72,0.42),(1.0,-0.6,2.55),r=0.03)
    fit_model('wall_clock',(-1.6,2.24,2.5),width=0.35,rot=(math.radians(90),0,0))
    fit_model('metal_trash_can',(1.2,1.7,0),height=0.38)
    # desk dressing: diary, files, tea, phone, lamp
    prow_r=[('24.5','2.30 pm. Complainant V.P. Malhotra',''),('','came to P.S. States he was cheated',''),('','of Rs. 60,00,000. Box put in a',''),('','taxi at Sardar Patel Marg.',''),('','Search for the taxi started.','')]
    prow_l=[('24.5','9.10 am. Constable on beat duty',''),('','10.40 am. Lost bicycle reported',''),('','11.55 am. Petty quarrel settled',''),('','1.20 pm. Patrol returned',''),('','','')]
    PP.bound_book('diary',(-0.35,0.75,0.79),10,PP.save(PP.ruled_register(22,prow_l,header='DAILY DIARY'),'dd_l.png'),PP.save(PP.ruled_register(21,prow_r),'dd_r.png'),w=0.24,h=0.34,cover=(0.08,0.1,0.18),seed=4)
    for k,(x,y) in enumerate(((0.75,1.05),(-0.85,1.1))):
        tp=PP.save(PP.typed(60+k,[('FILE',36,True),('P.S. Parliament Street',26,False)]),f'pf{k}.png')
        PP.stack(f'pst{k}',(x,y,0.79),4+k*3,0.24,0.33,0.06+0.04*k,tp,PP.save(PP.page_edges(5+k),f'pe{k}.png'),seed=7+k)
    fit_model('tea_set_01',(0.35,0.62,0.79),width=0.32)
    phone((0.62,0.7,0.79),rot_z=200)
    # notices pinned on the wall
    for k,(x,z,r) in enumerate(((-2.4,1.7,2),(-2.05,1.55,-3),(-2.25,1.25,1),(1.6,1.6,-2))):
        tp=PP.save(PP.typed(80+k,[('NOTICE' if k%2==0 else 'WANTED',30,True),('---',20,False),('Delhi Police',22,False),('All officers to note',20,False)]),f'nt{k}.png')
        o=uvplane(f'notice{k}',0.3,0.4,(x,2.23,z),PP.img_mat(f'ntm{k}',tp)); o.rotation_euler=(math.radians(90),math.radians(r),0)
    # people
    o1=place(khaki('off1'),(-0.45,1.42,0.47),0,{**SEAT_HANDS,'neck':('rot',(1,0,0),10)})
    o2=place(khaki('off2'),(0.45,1.42,0.47),0,{**SEAT_HANDS,'neck':('rot',(1,0,0),6)})
    mh=place(FG.malhotra(),(0.1,-0.17,0.47),180,{**SEAT_HANDS,'neck':('rot',(1,0,0),4)})
    o3=place(khaki('off3'),(1.55,0.35,0.818),110,{**FG.ARMS_DOWN,'head':('rot',(0,0,1),-20)})
    c4=place(khaki('con4'),(-2.95,-1.0,0.44),90,{**SEAT_HANDS,'neck':('rot',(1,0,0),14)})
    hz_=haze((6.9,4.8,3.4),(0,0,1.7),A.get('hz',0.045)); hz_.data.materials[0].node_tree.nodes['Principled Volume'].inputs['Anisotropy'].default_value=A.get('aniso',0.55)
    area('psfill',A.get('fillW',60),2.5,(0.75,0.82,1.0),(-0.5,-3.2,2.2),(0.1,1.0,1.2))   # soft cool fill from the room so faces read
    dm=mat('dust',(1,1,1),0.5,emit=(1,0.9,0.75),estr=2.0); _r=random.Random(3)
    for k in range(260):
        bpy.ops.mesh.primitive_ico_sphere_add(radius=0.0012,subdivisions=1,location=(_r.uniform(-1.2,1.4),_r.uniform(-0.5,2.1),_r.uniform(0.5,2.8))); bpy.context.object.data.materials.append(dm)
    motes=[o for o in bpy.data.objects if o.name.startswith('Icosphere')]
    mp=[o.location.copy() for o in motes]
    if A.get('dbgsun'):
        bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
        sd=bpy.data.objects['sun'].matrix_world.to_3x3()@Vector((0,0,1))
        print('SUNDIR',tuple(round(c,2) for c in sd))
        for pt in ((0.1,0.6,0.8),(0.0,2.42,2.0),(0.0,3.0,2.8)):
            hit=bpy.context.scene.ray_cast(dg,Vector(pt)+sd*0.01,sd)
            print('RAY',pt,hit[0],hit[4].name if hit[0] else None,tuple(round(c,2) for c in hit[1]) if hit[0] else None)
    state={}
    def turn(arm,bone,axis,deg):
        k=(arm.name,bone); d=deg-state.get(k,0.0)
        if abs(d)>1e-3: FG.MQ.pose(arm,{bone:('rot',axis,d)}); state[k]=deg
    def anim(t):
        ts=t*A.get('dur',6.0)
        fan.rotation_euler=(0,0,ts*2.4)
        for o,p0 in zip(motes,mp): o.location=p0+Vector((0.03*math.sin(ts*0.7+p0.x*9),0.02*ts,0.015*math.sin(ts*0.5+p0.y*7)))
        # off1 writes in the diary
        FG.MQ.pose(o1,{'farm.R':('aim',(0.15+0.06*math.sin(ts*9),-1,-0.05+0.03*math.sin(ts*13)))})
        # off2 looks up at Malhotra, then gestures
        turn(o2,'head',(1,0,0),-10*ease(min(1,ts/1.5)))
        g=ease(max(0,min(1,(ts-2.0)/1.0)))*(1-ease(max(0,min(1,(ts-4.5)/1.0))))
        FG.MQ.pose(o2,{'uarm.R':('aim',(-0.15,-0.25-0.4*g,-1+0.7*g)),'farm.R':('aim',(0.05,-1,-0.05+0.5*g))})
        # Malhotra leans in and talks with his hands
        FG.MQ.pose(mh,{'farm.L':('aim',(-0.05+0.08*math.sin(ts*2.1),-1,0.1+0.12*max(0,math.sin(ts*1.6))))})
        turn(mh,'spine',(1,0,0),6*ease(min(1,ts/3)))
        # off3 turns his head toward the desk; constable on the bench looks over
        turn(o3,'head',(0,0,1),25*ease(max(0,min(1,(ts-1.0)/1.6))))
        turn(c4,'head',(0,0,1),-30*ease(max(0,min(1,(ts-2.5)/1.5))))
        # camera: slow dolly past Malhotra's shoulder with a little handheld drift
        hx=0.012*math.sin(ts*1.3)+0.006*math.sin(ts*3.1); hz=0.008*math.sin(ts*1.7+1)
        a=Vector(A.get('ca',[1.9,-1.9,1.45])).lerp(Vector(A.get('cb',[1.35,-1.55,1.38])),ease(t))+Vector((hx,0,hz)); tg=Vector(A.get('ct',[-0.35,1.25,1.1]))+Vector((hx*0.5,0,0))
        return a,tg,A.get('lens',32),A.get('fstop',2.2),(Vector((0,1.4,1.2))-a).length

if A.get('dbgm'):
    for o in bpy.data.objects:
        if 'casualsuit' in o.name: print('MATDBG',o.name,[(m.name,len(m.node_tree.nodes)) for m in o.data.materials],o.location[:])

# =================================================================== ACT 4
def tin_mat(): return mat('tinbx',(0.16,0.17,0.15),0.5,metal=0.55)
def img_mat(name,path,rough=0.8):
    m=bpy.data.materials.new(name); N=m.node_tree.nodes; ti=N.new('ShaderNodeTexImage'); ti.image=bpy.data.images.load(path)
    m.node_tree.links.new(ti.outputs['Color'],N['Principled BSDF'].inputs['Base Color']); N['Principled BSDF'].inputs['Roughness'].default_value=rough; return m
def cash_box(loc,open_=True):
    """steel trunk, lid open, full of 100-rupee bundles (one gap)"""
    x,y,z=loc; tm=tin_mat(); W,D,H=0.62,0.42,0.32
    sbox('bxb',(W,D,0.01),(x,y,z+0.005),tm)
    for nm,sz,p in (('bxl',(0.01,D,H),(x-W/2,y,z+H/2)),('bxr',(0.01,D,H),(x+W/2,y,z+H/2)),('bxf',(W,0.01,H),(x,y-D/2,z+H/2)),('bxk',(W,0.01,H),(x,y+D/2,z+H/2))): sbox(nm,sz,p,tm)
    if open_: sbox('lid',(W,0.01,D),(x,y+D/2+0.005,z+H+D/2-0.02),tm,rot=(math.radians(-12),0,0))
    bm=img_mat('bundletop',os.path.join(os.path.dirname(os.path.abspath(__file__)),'tex_bundle_top.png')); fill=mat('bfill',(0.42,0.36,0.33),0.8)
    sbox('bxfill',(W-0.02,D-0.02,H-0.06),(x,y,z+(H-0.06)/2),fill)
    nx,ny=3,5
    for i in range(nx):
        for j in range(ny):
            if (i,j)==(2,4): continue
            uvplane(f'bt{i}{j}',0.18,0.075,(x-W/2+0.02+0.1+i*0.195,y-D/2+0.045+j*0.08,z+H-0.055),bm)
if SHOT=='GH':   # Daryaganj guest house front at night (dramatised building)
    world((0.01,0.012,0.02),0.3)
    brick=ph.tex_mat('gbr','brick_wall_006',scale=1.4,value=0.55); pl=ph.tex_mat('gpl','damaged_plaster',scale=2.0,tint=(1.0,0.92,0.78),value=0.55)
    sbox('gstreet',(30,12,0.1),(0,-5,-0.05),ph.tex_mat('gst','asphalt_02',scale=1.4,value=0.35))
    sbox('gfront',(14,0.5,9),(0,0.25,4.5),pl); sbox('gbase',(14,0.55,1.2),(0,0.2,0.6),brick)
    dark=mat('gdoor',(0.02,0.015,0.01),0.6)
    sbox('gdoorhole',(1.6,0.6,2.6),(0,0.1,1.3),mat('ginside',(0.22,0.14,0.08),0.9))
    for x in (-0.95,0.95): sbox(f'gjamb{x}',(0.3,0.6,2.9),(x,0.15,1.45),brick)
    sbox('gtop',(2.2,0.6,0.35),(0,0.15,3.0),brick)
    for k,x in enumerate((-4.5,-2.6,2.6,4.5)):
        sbox(f'gwin{k}',(1.0,0.1,1.5),(x,-0.02,5.2),mat('gwd',(0.01,0.01,0.012),0.3))
        sbox(f'gwl{k}',(1.0,0.1,1.5),(x,-0.02,2.0),mat('gwl',(0,0,0),1,emit=(1.0,0.62,0.3),estr=1.2) if k==1 else mat('gwd2',(0.01,0.01,0.012),0.3))
    fit_model('caged_hanging_light',(0,-0.35,3.1),height=0.35); point('gbulb',A.get('bulbW',80),(1.0,0.7,0.38),(0,-0.4,2.9),r=0.04)
    area('gin',60,1.2,(1,0.72,0.42),(0,0.6,1.6),(0,-3,1.2))
    sun(0.15,50,20,col=(0.55,0.65,1.0),ang=1)
    fit_model('street_lamp_02',(5.5,-1.2,0),height=5.5); point('glamp',150,(1.0,0.6,0.25),(5.5,-1.6,5.0),r=0.15)
    haze((20,12,8),(0,-3,4),0.008)
    def anim(t):
        a=Vector((-2.6,-9.0,1.4)).lerp(Vector((-2.0,-7.8,1.45)),ease(t)); tg=Vector((0,0,2.0)); return a,tg,32,4,(tg-a).length
if SHOT=='CO':   # guest house corridor: police torches in the dark
    world((0,0,0),0)
    wl=ph.tex_mat('cwl','beige_wall_001',scale=2,value=0.5,tint=(0.95,0.9,0.8)); fl=ph.tex_mat('cfl','floor_tiles_06',scale=0.9,value=0.5)
    sbox('cfl',(3,14,0.05),(0,4,0),fl); sbox('cwL',(0.1,14,3.2),(-1.3,4,1.6),wl); sbox('cwR',(0.1,14,3.2),(1.3,4,1.6),wl); sbox('cce',(3,14,0.1),(0,4,3.2),mat('cce',(0.3,0.28,0.25),0.9))
    for k in range(3): sbox(f'cdoor{k}',(0.06,0.9,2.1),(1.26,2+k*3.2,1.05),mat('cdr',(0.14,0.08,0.04),0.6))
    sbox('cend',(2.6,0.1,3.2),(0,10.5,1.6),wl); sbox('cendd',(0.9,0.06,2.1),(0,10.44,1.05),mat('cdr2',(0.14,0.08,0.04),0.6))
    ps=[place(khaki(f'cp{k}'),(x,y,0.818),180,{**FG.ARMS_DOWN,'uarm.R':('aim',(-0.15,1,-0.2)),'farm.R':('aim',(-0.05,1,0.1))}) for k,(x,y) in enumerate(((-0.4,3.0),(0.45,4.2)))]
    for k,p_ in enumerate(ps):
        bpy.context.view_layer.update(); h=FG.bone_world(p_,'hand.R',tail=True)
        h=h+Vector((0,0.25,0.05)); fit_model('vintage_flashlight',h-Vector((0,0.12,0.02)),width=0.05); spot(f'torch{k}',A.get('torchW',2500),(0.9,0.95,1.0),h,(h.x*0.3,10.4,1.2),deg=22,blend=0.4,r=0.02)
    area('cend_l',15,0.5,(1,0.7,0.4),(0,10.3,0.05),(0,10.3,2))
    fit_model('pull_chain_light_socket',(0,7.0,3.15),height=0.25); point('cbulb',A.get('cbulbW',35),(1.0,0.7,0.4),(0,7.0,2.85),r=0.03)
    haze((3,14,3.2),(0,4,1.6),A.get('haze',0.07))
    area('cfill',25,2.0,(0.6,0.7,1.0),(0,-1.5,2.8),(0,4,1))
    def anim(t):
        a=Vector((0.2,-1.2,1.6)).lerp(Vector((0.15,-0.4,1.6)),ease(t)); tg=Vector((0,10,1.3)); return a,tg,28,4,6
if SHOT in ('RM','RM2','HN','BX'):   # the room: Nagarwala on the bed, police in the doorway, the box on the floor
    world((0,0,0),0)
    wl=ph.tex_mat('rwl','decrepit_wallpaper',scale=1.6,value=0.45); fl=ph.tex_mat('rfl','floor_tiles_06',scale=0.9,value=0.45)
    sbox('rfl',(5,5,0.05),(0,0,0),fl); sbox('rbk',(5,0.1,3.2),(0,2,1.6),wl); sbox('rlw',(0.1,5,3.2),(-2.2,0,1.6),wl); sbox('rce',(5,5,0.1),(0,0,3.2),mat('rce',(0.3,0.28,0.25),0.9))
    sbox('rrw1',(0.1,1.9,3.2),(2.2,1.05,1.6),wl); sbox('rrw2',(0.1,2.0,3.2),(2.2,-2.0,1.6),wl); sbox('rrw3',(0.1,1.1,1.0),(2.2,-0.45,2.7),wl)
    ph.model('old_bed_frame',(-1.0,1.1,0),rot=(0,0,90),scale=1.0)
    sbox('rmat',(1.9,0.85,0.12),(-1.0,1.1,0.5),noisy_mat('rsheet',(0.5,0.47,0.42),0.15,20,0.9,0.2),bevel=0.04)
    fit_model('vintage_suitcase',(-2.0,1.7,0.56),width=0.55); fit_model('jug_01',(1.4,1.7,0.0),height=0.3)
    fit_model('small_wooden_table_01',(1.4,1.6,0),height=0.7); fit_model('tea_set_01',(1.4,1.6,0.7),width=0.3); fit_model('vintage_oil_lamp',(1.25,1.75,0.7),height=0.3)
    fit_model('painted_wooden_chair_01',(1.6,0.6,0),height=0.9,rot=(0,0,-60))
    fit_model('pull_chain_light_socket',(0,0.4,3.15),height=0.25); point('rbulb',A.get('bulbW',130),(1.0,0.72,0.42),(0,0.4,2.8),r=0.03)
    cash_box((-0.15,-0.25,0.0))
    n=FG.dress('nagarwala',[('male_casualsuit03','male_casualsuit03.mhclo',(0.55,0.07,0.05),0.8,0.2,None),('shoes03','shoes03.mhclo',None,0.4)])
    lib2.white_stripes('nagarwala')   # Rajiv: his own striped shirt before the arrest; jail dress only after
    place(n,(-1.0,0.95,0.56),0,{**FG.ARMS_DOWN,**FG.SEATED,'uarm.L':('aim',(0.15,-0.25,-1)),'farm.L':('aim',(0.02,-1,-0.1)),'hand.L':('aim',(0.0,-1,-0.4)),'uarm.R':('aim',(-0.12,-0.3,-1)),'farm.R':('aim',(-0.02,-0.75,-0.6)),'hand.R':('aim',(0.0,-0.45,-1)),'neck':('rot',(1,0,0),14 if SHOT!='RM2' else 4)})
    bpy.context.view_layer.update(); HAND=FG.bone_world(n,'hand.R',tail=True)
    for k,(x,y) in enumerate(((2.25,-0.15),(2.5,-0.75),(2.9,-0.35))):
        place(khaki(f'rp{k}'),(x,y,0.818),-90,{**FG.ARMS_DOWN,'head':('rot',(0,0,1),-10)})
    sbox('corr',(3,4,0.05),(3.6,-0.4,0),fl)
    spot('rtorch',A.get('torchW',300),(0.85,0.92,1.0),(2.6,-0.5,1.5),(-1.0,0.9,0.9),deg=25,blend=0.5)
    area('rcorr',40,1.0,(0.6,0.7,1.0),(3.4,-0.45,2.6),(2.2,-0.45,1.2))
    haze((4.4,4,3.2),(0,0,1.6),A.get('haze',0.012))
    def anim(t):
        if SHOT=='RM':
            a=Vector((-1.95,-1.85,1.75)).lerp(Vector((-1.8,-1.6,1.7)),ease(t)); tg=Vector((0.9,0.45,1.1)); return a,tg,24,4,(Vector((-1.0,0.95,1.0))-a).length
        if SHOT=='RM2':
            a=Vector((-0.05,-1.45,1.0)).lerp(Vector((-0.2,-1.25,1.02)),ease(t)); tg=Vector((-1.0,0.85,0.95)); return a,tg,40,2.6,(tg-a).length
        if SHOT=='HN':
            tg=HAND+Vector((0.12,0.05,0.12)); a=tg+Vector((0.55,-0.95,0.35)).lerp(Vector((0.45,-0.8,0.3)),ease(t)); return a,tg,50,2.8,(tg-a).length
        a=Vector((0.1,-0.85,1.35)).lerp(Vector((0.05,-0.7,1.15)),ease(t)); tg=Vector((-0.15,-0.25,0.28)); return a,tg,45,3.2,(tg-a).length

# =================================================================== ACT 5
def suit_dark(name,col=(0.08,0.08,0.09)):
    return FG.dress(name,[('male_elegantsuit01','male_elegantsuit01.mhclo',None,0.8,0.35,(0.5,0.15,1.6),(col,0.45,0.7)),('shoes03','shoes03.mhclo',None,0.35)])
if SHOT in ('PH','PHD'):   # Parliament House: the round colonnade (drawn in code)
    night=SHOT=='PH'
    ph.hdri_world('kloppenheim_02_puresky' if night else 'kloofendal_43d_clear_puresky',strength=A.get('skyS',0.6 if night else 0.5),rot_z=40)
    red=ph.tex_mat('psr','large_sandstone_blocks_01',scale=1.6,tint=(1.05,0.62,0.45),value=0.8); buff=ph.tex_mat('psb','old_sandstone_02',scale=1.4,tint=(0.95,0.93,0.86),value=0.85)
    R0=85.0; cx,cy=0,R0+12   # centre of the round building, camera near the south side
    # Rajiv: trees and grass around Parliament. Lawn = Poly Haven leafy_grass (CC0) + scattered grass clumps + trees + hedges
    sbox('lawn',(300,300,0.1),(0,0,-0.05),ph.tex_mat('plawn','leafy_grass',scale=1.8,tint=(0.62,1.0,0.42),value=0.9 if not night else 0.7))
    random.seed(7)
    g1=lib2.instancer('grass_medium_01'); g2=lib2.instancer('grass_medium_02'); g3=lib2.instancer('grass_bermuda_01')
    for i in range(1600):   # clumps in the foreground lawn, inside the camera's view
        d=4+random.random()**1.6*34; a=math.radians(random.uniform(-42,42))+math.atan2(47,18)
        x=-18+d*math.cos(a); y=-37+d*math.sin(a)
        if y>-1.5: continue
        random.choice((g1,g2,g3))((x,y,0.0),random.uniform(0,6.28),random.uniform(1.2,2.2))
    sh1=lib2.instancer('shrub_01'); sh2=lib2.instancer('shrub_02')
    for i,x in enumerate(range(-60,61,3)):   # clipped hedge line along the drive
        (sh1 if i%2 else sh2)((x+random.uniform(-0.4,0.4),-0.8,0),random.uniform(0,6.28),random.uniform(1.8,2.3))
    trees=[lib2.instancer(t) for t in ('island_tree_01','island_tree_02','island_tree_03','jacaranda_tree')]
    for k,(x,y) in enumerate(((-21,-14),(-24,3),(-30,-8),(9,-14),(22,-2),(28,-10),(52,30),(60,20),(-40,-14),(38,8),(-56,30),(56,40))):
        trees[k%4]((x,y,0),k*0.9,random.uniform(1.0,1.4))
    sbox('pdrive',(300,8,0.12),(0,4,0.0),ph.tex_mat('pdr','asphalt_02',scale=1.4,value=0.6))
    def ring(nm,r,h,z0,th,m,a0=-0.55,a1=0.55,seg=72):
        me=bpy.data.meshes.new(nm); b=bmesh.new(); b.loops.layers.uv.new('UVMap')
        ang=[a0+(a1-a0)*i/seg for i in range(seg+1)]; vs=[]
        for a in ang:
            for rr in (r,r+th):
                for zz in (z0,z0+h): vs.append(b.verts.new((cx+rr*math.sin(a),cy-rr*math.cos(a),zz)))
        for i in range(seg):
            q=[vs[i*4+k] for k in range(4)]; p=[vs[(i+1)*4+k] for k in range(4)]
            for f_ in ((q[0],p[0],p[1],q[1]),(q[2],q[3],p[3],p[2]),(q[1],p[1],p[3],q[3]),(q[0],q[2],p[2],p[0])): b.faces.new(f_)
        b.to_mesh(me); b.free(); o=bpy.data.objects.new(nm,me); link(o); me.materials.append(m); return o
    ring('base',R0-0.6,4.0,0,3.2,red); ring('floor1',R0-2,0.6,4.0,4.6,buff); ring('innerwall',R0-2,9.5,4.6,0.6,ph.tex_mat('piw','plastered_wall',scale=2,tint=(1.0,0.9,0.75),value=0.7))
    ring('entab',R0-0.8,1.4,12.2,3.6,red); ring('cornice',R0-1.0,0.35,13.6,4.0,buff); ring('roofw',R0-3,2.2,13.9,1.0,red)
    n=int(2*math.pi*R0/3.4)
    for i in range(n):
        a=i*2*math.pi/n
        if abs(a if a<math.pi else a-2*math.pi)>0.5: continue
        x,y=cx+(R0+1.8)*math.sin(a),cy-(R0+1.8)*math.cos(a)
        cyl(f'col{i}',0.38,7.6,(x,y,4.6+3.8),buff,verts=16)
        if night and i%2==0:
            l=bpy.data.lights.new(f'fl{i}','SPOT'); l.energy=A.get('floodW',4000); l.color=(1.0,0.72,0.42); l.spot_size=math.radians(25); l.spot_blend=0.6
            o=bpy.data.objects.new(f'fl{i}',l); link(o); o.location=(cx+(R0+4.5)*math.sin(a),cy-(R0+4.5)*math.cos(a),0.3); aim(o,(x,y,9))
    for i in range(-14,15):   # lit windows behind the colonnade
        a=i*0.035; x,y=cx+(R0-1.7)*math.sin(a),cy-(R0-1.7)*math.cos(a)
        sbox(f'pw{i}',(1.2,0.1,2.2),(x,y,7.0),mat('pwl',(0,0,0),1,emit=(1.0,0.75,0.45),estr=3.0) if night else mat('pwd',(0.03,0.03,0.035),0.3),rot=(0,0,a))
    if night: sun(0.06,50,200,col=(0.55,0.65,1.0))
    else: sun(5.0,40,-30)
    def anim(t):
        a=Vector((-18,-37,3.0)).lerp(Vector((-15,-33,3.1)),ease(t)); tg=Vector((0,10,6.5)); return a,tg,28,8,45
if SHOT in ('LS','LS2','CH'):   # a chamber in session (dramatised, not the real Lok Sabha)
    world((0.01,0.01,0.012),0.2)
    sbox('lfl',(30,30,0.1),(0,0,-0.05),ph.tex_mat('lfl','dark_paneled_wood',scale=1.2,value=0.4))
    green=mat('lgr',(0.03,0.12,0.05),0.55); wood=ph.tex_mat('lwd','dark_paneled_wood',scale=0.8,value=0.6)
    sbox('lback',(30,0.3,9),(0,9,4.5),wood)
    for r in range(5):   # curved rows rising away from camera
        rad=6+r*1.6; z=r*0.45
        for k in range(-7,8):
            a=k*0.11; x,y=rad*math.sin(a),-4+rad*math.cos(a)
            sbox(f'lb{r}{k}',(1.0,0.55,0.45),(x,y,z+0.22),green,rot=(0,0,-a)); sbox(f'lbk{r}{k}',(1.0,0.12,0.9),(x+0.3*math.sin(a),y+0.3*math.cos(a),z+0.45),wood,rot=(0,0,-a))
            sbox(f'ls{r}{k}',(1.05,0.6,z+0.01),(x,y,z/2),wood,rot=(0,0,-a)) if z>0 else None
    sbox('ldesk',(3.0,1.0,1.0),(0,-2.5,0.5),wood); sbox('lchair',(0.8,0.7,1.6),(0,-4.4,0.8),green)
    figs=[]
    pos=[(-2.2,3.0,1),(-1.0,4.5,2),(1.4,3.1,1),(2.6,4.6,2),(-3.4,6.0,3),(0.3,6.1,3),(3.6,7.6,4)]
    for k,(x,y,r) in enumerate(pos):
        up=k%2==0
        p=place(grey_staff(f'mp{k}',k%3),(x,y,0.818+r*0.45),180+math.degrees(math.atan2(x,y))*0.6,
            {**FG.ARMS_DOWN,'uarm.R':('aim',(-0.2,0.1,1)) if up else ('aim',(-0.15,0.02,-1)),'farm.R':('aim',(-0.1,0,1)) if up else ('aim',(-0.07,-0.05,-1))})
    for k,x in enumerate((-4,0,4)):
        area(f'lpool{k}',A.get('poolW',260),1.4,(1.0,0.82,0.6),(x,4,8.5),(x,4.5,0))
    area('lrim',A.get('rimW',500),3,(1.0,0.85,0.65),(0,12,7),(0,3,1.5))
    sbox('ltex',(0.01,0.01,0.01),(0,0,0))
    haze((30,30,10),(0,0,5),0.006)
    def anim(t):
        if SHOT=='LS': a=Vector((-1.2,-6.5,5.6)).lerp(Vector((-0.6,-5.6,5.1)),ease(t)); tg=Vector((0,4.5,1.2)); return a,tg,28,8,9
        if SHOT=='LS2': a=Vector((-5,1.0,1.7)).lerp(Vector((-4.2,1.8,1.9)),ease(t)); tg=Vector((1,5,2.0)); return a,tg,35,4,6
        a=Vector((0.9,0.1,1.25)).lerp(Vector((0.7,0.35,1.2)),ease(t)); tg=Vector((0,2.0,0.5)); return a,tg,45,2.8,(tg-a).length
if SHOT in ('CT','CT2','CL'):   # Delhi courtroom, 27 May 1971 (dramatised room)
    world((0.01,0.01,0.012),0.15)
    wood=ph.tex_mat('cwd','dark_paneled_wood',scale=0.9,value=0.55); wl=ph.tex_mat('cwl2','plastered_wall',scale=2,tint=(0.95,0.9,0.78),value=0.55)
    sbox('cfl',(12,14,0.1),(0,0,-0.05),ph.tex_mat('cfl2','floor_tiles_06',scale=1.0,value=0.45))
    sbox('cbk',(12,0.2,7),(0,5,3.5),wl); sbox('cpan',(12,0.25,2.0),(0,4.9,1.0),wood)
    sbox('cdais',(5,2,0.9),(0,3.6,0.45),wood); sbox('cbench',(4.6,0.8,0.65),(0,2.8,1.225),wood,bevel=0.02)
    fit_model('ceiling_fan',(0,0,5.6),height=0.6)
    for k,x in enumerate((-3.3,3.3)):   # tall windows behind the judge
        sbox(f'cwin{k}',(1.4,0.1,3.4),(x,4.88,3.6),mat('cwg',(0,0,0),1,emit=(0.8,0.88,1.0),estr=A.get('winE',4)))
        area(f'cwinL{k}',A.get('winW',900),1.4,(0.8,0.88,1.0),(x,4.7,3.6),(x*0.3,-1,0.6),'RECTANGLE').data.size_y=3.4
    fit_model('mantel_clock_01',(1.6,2.75,2.1),width=0.34)
    j=place(suit_dark('judge'),(0,3.68,0.9+0.47),0,{**SEAT_HANDS,'neck':('rot',(1,0,0),8)})
    fit_model('painted_wooden_chair_01',(0,3.75,0.9),height=0.96)
    # the dock: a wooden rail box
    for nm,sz,p in (('dk1',(1.2,0.06,1.0),(-2.4,-1.2,0.5)),('dk2',(1.2,0.06,1.0),(-2.4,-2.4,0.5)),('dk3',(0.06,1.2,1.0),(-3.0,-1.8,0.5)),('dk4',(0.06,1.2,1.0),(-1.8,-1.8,0.5))): sbox(nm,sz,p,wood)
    n=lib2.prisoner('nagarwala')   # Rajiv: Indian jail dress, no buttons
    if SHOT!='CT2' or not A.get('emptydock'): place(n,(-2.4,-1.8,0.818),-25,{**FG.ARMS_DOWN,'neck':('rot',(1,0,0),6)})
    for k,y in enumerate((-1.4,0.4)): fit_model('painted_wooden_bench',(4.6,y,0),width=2.0,rot=(0,0,90))
    spot('benchfill',A.get('benchW',350),(1.0,0.82,0.6),(1.0,-1.5,2.6),(0,2.4,1.2),deg=35,blend=0.6)
    spot('judgekey',A.get('judgeW',500),(1.0,0.84,0.62),(1.5,0.5,4.2),(0,3.7,2.0),deg=28,blend=0.5)
    spot('dockkey',A.get('dockW',700),(1.0,0.86,0.66),(-0.5,-0.6,3.2),(-2.4,-1.8,1.3),deg=30,blend=0.5)
    haze((12,14,7),(0,0,3.5),0.012)
    def anim(t):
        if SHOT=='CT': a=Vector((1.2,-5.6,1.95)).lerp(Vector((1.0,-4.8,1.9)),ease(t)); tg=Vector((-0.5,2.8,1.9)); return a,tg,32,6,7
        if SHOT=='CT2': a=Vector((-1.2,-3.9,1.55)).lerp(Vector((-1.35,-3.6,1.55)),ease(t)); tg=Vector((-2.4,-1.8,1.45)); return a,tg,45,2.8,(tg-a).length
        a=Vector((1.25,2.15,2.25)).lerp(Vector((1.35,2.3,2.22)),ease(t)); tg=Vector((1.6,2.75,2.18)); return a,tg,55,2.0,(tg-a).length
if SHOT=='ST':   # the stamp hits the file: DISPOSED
    world((0,0,0),0)
    sbox('sdesk',(2,1.2,0.05),(0,0,0.75),ph.tex_mat('sdk','wood_table_worn',scale=0.9,tint=(1.0,0.72,0.5),value=0.7))
    tp=PP.save(PP.typed(31,[('STATE vs. R. S. NAGARWALA',40,True),('---',30,False),('Court of the Magistrate, Delhi',30,False),('Date of hearing: 27 May 1971',30,False),('Plea: guilty',30,False),('Sentence: four years',30,False)],stamp='DISPOSED'),'casefile.png')
    PP.folder('cfile',(0,0,0.778),0,tp,seed=3,w=0.25,h=0.33)
    tA=min(1,max(0,(A.get('t',0.5))))
    wd_=mat('sw',(0.22,0.1,0.04),0.35); handle=cyl('shandle',0.016,0.09,(0.05,-0.02,0.0),wd_,verts=20); bpy.ops.mesh.primitive_uv_sphere_add(radius=0.026,location=(0,0,0)); knob=bpy.context.object; knob.data.materials.append(wd_); knob.scale=(1,1,0.8)
    for p_ in knob.data.polygons: p_.use_smooth=True
    sbase=sbox('sbase',(0.12,0.05,0.022),(0.05,-0.02,0.0),wd_,bevel=0.004); srub=sbox('srub',(0.118,0.048,0.006),(0.05,-0.02,0.0),mat('srb',(0.45,0.06,0.05),0.8))
    def place_stamp(z):
        srub.location=(0.05,-0.02,z+0.003); sbase.location=(0.05,-0.02,z+0.017); handle.location=(0.05,-0.02,z+0.072); knob.location=(0.05,-0.02,z+0.128)
    fit_model('desk_lamp_arm_01',(-0.7,0.35,0.775),height=0.5,rot=(0,0,40)); point('sbulb',A.get('lampW',60),(1.0,0.74,0.45),(-0.45,0.2,1.15),r=0.03)
    def anim(t):
        z=0.79+max(0,0.25*(1-t/0.35)) if t<0.35 else (0.79 if t<0.6 else 0.79+0.3*(t-0.6)/0.4)
        place_stamp(z); a=Vector((0.25,-0.55,1.3)); tg=Vector((0,0,0.78)); return a,tg,45,3,(tg-a).length

# =================================================================== ACT 6
def handwritten_page(path,lines,seed=0,col=(214,204,176)):
    from PIL import Image as _I, ImageDraw as _D, ImageFont as _F
    im=_I.new('RGB',(800,1100),col); d=_D.Draw(im); f=_F.truetype('/home/user/fonts/Kalam-Bold.ttf',46)
    y=90
    for ln in lines: d.text((70,y),ln,font=f,fill=(30,30,70)); y+=78
    im.save(path); return path
if SHOT in ('TJ','JGD'):   # a jail compound (drawn, not the real Tihar layout)
    night=SHOT=='TJ'
    ph.hdri_world('rogland_clear_night' if night else 'kloofendal_43d_clear_puresky',strength=A.get('skyS',0.5 if night else 0.45),rot_z=30)
    cw=ph.tex_mat('jw','concrete_wall_008',scale=2.0,tint=(0.95,0.92,0.85),value=0.75 if not night else 0.6)
    sbox('jground',(200,200,0.1),(0,0,-0.05),ph.tex_mat('jg','concrete_floor_02',scale=2.5,value=0.5))
    for sx in (-1,1): sbox(f'jwall{sx}',(40,0.6,6.5),(sx*(3.2+20),0,3.25),cw)
    sbox('jtopwall',(6.4,0.6,1.5),(0,0,5.75),cw); sbox('jgatefr',(6.6,0.8,0.4),(0,0,5.0),cw)
    g=fit_model('large_iron_gate',(0,0.0,0),width=6.0)
    tw=ph.tex_mat('jt','concrete_wall_008',scale=1.5,value=0.55)
    sbox('tower',(3,3,11),(12,2.5,5.5),tw); sbox('towercab',(4,4,2.4),(12,2.5,12.2),tw); sbox('towerroof',(4.8,4.8,0.3),(12,2.5,13.55),mat('tr',(0.12,0.1,0.08),0.7))
    sbox('towerwin',(3.6,0.05,0.9),(12,0.48,12.3),mat('tww',(0,0,0),1,emit=(1.0,0.75,0.4),estr=6 if night else 0) if night else mat('twd',(0.02,0.02,0.02),0.3))
    sbox('blk',(30,10,8),(0,12,4),tw)
    sbox('litwin',(1.0,0.05,1.2),(-3.5,6.97,6),mat('lw',(0,0,0),1,emit=(1.0,0.72,0.38),estr=5) if night else mat('lwd',(0.02,0.02,0.02),0.3))
    for k,x in enumerate((-12,-4,4,12)): ph.model('modular_chainlink_fence',(x,-0.5,6.5),scale=1.0)
    if night:
        sp=spot('searchlight',A.get('searchW',30000),(0.9,0.95,1.0),(12,1.0,12.8),(A.get('sx',-26),-8,3),deg=5,blend=0.2,r=0.05)
        sun(0.2,55,200,col=(0.55,0.65,1.0)); haze((90,60,30),(0,-10,15),A.get('haze',0.004))
        for k,x in enumerate((-12,-6,6)): point(f'wl{k}',220,(1.0,0.65,0.3),(x,-0.6,5.2),r=0.1); fit_model('security_light',(x,-0.4,5.2),height=0.45)
        point('gatelamp',300,(1.0,0.65,0.3),(4.0,-0.6,4.5),r=0.1); fit_model('security_light',(4.0,-0.4,4.5),height=0.5)
    else:
        sun(6.0,30,-40)
        for k,x in enumerate((-1.4,-2.2)): place(grey_staff(f'fr{k}',k),(x,-2.2-0.3*k,0.818),20+15*k,{**FG.ARMS_DOWN,'neck':('rot',(1,0,0),12)})
        place(khaki('jguard'),(1.2,-0.9,0.818),160,{**FG.ARMS_DOWN})
    def anim(t):
        if SHOT=='TJ': a=Vector((-14,-34,2.0)).lerp(Vector((-11,-30,2.2)),ease(t)); tg=Vector((2,4,6)); return a,tg,30,8,30
        a=Vector((3.5,-9.5,1.5)).lerp(Vector((3.0,-8.6,1.5)),ease(t)); tg=Vector((-0.8,0,1.5)); return a,tg,35,5,9
if SHOT=='LT':   # letters piling up on a cell table, an oil lamp
    world((0,0,0),0)
    sbox('ltbl',(1.0,0.6,0.04),(0,0,0.72),ph.tex_mat('ltw','wood_table_worn',scale=0.8,tint=(1.0,0.75,0.55),value=0.6))
    sbox('lwall',(4,0.1,3),(0,0.6,1.5),ph.tex_mat('lwl','concrete_wall_008',scale=1.5,value=0.35))
    top=['Tihar Jail, Delhi','','Sir,','I wish to state that the','truth must come out.','When it does it will be','a great eye-opener for','the nation.','','R. S. Nagarwala']
    pool=[['Sir,','I again request that my','appeal be heard.','','R. S. N.'],['To the Superintendent,','Sir,','I have more to tell','about this matter.'],['Sir,','Kindly forward the','enclosed to the proper','authority.'],
          ['June 1971','','Sir,','I wish to withdraw the','statement made by me'],['Sir,','I do not wish to','apply for bail.','','R. S. N.'],['July 1971','Sir,','I request an interview','at the earliest.'],['Sir,','The truth will come','out in time.'],['Sir,','I have written before','and write again.']]
    rng=random.Random(3)
    for k in range(9):
        lines_=top if k==8 else pool[k%len(pool)]
        tp=PP.save(PP.handwriting(100+k,lines_,ink=((28,30,82) if k%3 else (20,20,24)),size=44 if k==8 else rng.randint(40,48),ruled=(k%2==0)),f'letter{k}.png')
        PP.sheet(f'letter{k}',0.21,0.29,(rng.uniform(-0.16,0.1),rng.uniform(-0.1,0.07),0.743+k*0.0032),PP.img_mat(f'let{k}',tp),rz=rng.uniform(-22,22),curl=0.0012,lift=0.0035 if k==8 else 0.0015,seed=k)
    fit_model('vintage_oil_lamp',(0.33,0.15,0.74),height=0.32); point('oilflame',A.get('flameW',9),(1.0,0.62,0.25),(0.33,0.15,0.98),r=0.012)
    cyl('pen',0.006,0.14,(0.05,-0.2,0.75),mat('penm',(0.02,0.02,0.02),0.3),rot=(0,math.radians(90),math.radians(30)))
    area('moonwin',A.get('moonW',25),0.6,(0.55,0.65,1.0),(-1.2,-0.8,2.2),(0,0,0.74))
    def anim(t):
        a=Vector((0.15,-0.62,1.18)).lerp(Vector((0.08,-0.45,1.05)),ease(t)); tg=Vector((-0.03,-0.02,0.74)); return a,tg,45,2.2,(tg-a).length
if SHOT=='RD':   # empty road at night, one pair of headlights (no crash is shown)
    ph.hdri_world('narrow_moonlit_road',strength=A.get('skyS',0.15),rot_z=0)
    sbox('rroad',(7,300,0.1),(0,100,-0.05),ph.tex_mat('rr','asphalt_02',scale=1.6,value=0.4))
    sbox('rshoulder',(60,300,0.08),(0,100,-0.09),ph.tex_mat('rsh','concrete_floor_02',scale=3,tint=(0.5,0.45,0.35),value=0.5))
    for i in range(30): sbox(f'rd{i}',(0.12,2.5,0.01),(0,i*8-4,0.005),mat('rdash',(0.6,0.6,0.55),0.5))
    tpl=ph.model('island_tree_02',(0,-500,0))
    for i in range(10):
        sx=-1 if i%2 else 1; inst=bpy.data.objects.new(f'tr{i}',None); inst.instance_type='COLLECTION'
        if i==0:
            tc=bpy.data.collections.new('treecol'); bpy.context.scene.collection.children.link(tc)
            for o in [tpl]+list(tpl.children_recursive):
                for c in list(o.users_collection): c.objects.unlink(o)
                tc.objects.link(o)
            tpl.location=(0,0,0); tc.hide_render=False
            bpy.context.view_layer.layer_collection.children['treecol'].exclude=True
        inst.instance_collection=tc; link(inst); inst.location=(sx*random.uniform(6,9),i*14+4,0); inst.rotation_euler=(0,0,i*0.8); inst.scale=(1.1,1.1,1.1)
    car=lib2.make_car(night=True,occ=[(-0.34,0.05)])
    for i in range(5):
        ph.model('street_lamp_01',(4.2,8+i*30,0),rot=(0,0,90),scale=1.0); point(f'rl{i}',A.get('rlampW',350),(1.0,0.62,0.28),(4.0,8+i*30,3.6),r=0.15)
    sun(0.15,60,30,col=(0.55,0.65,1.0)); haze((30,140,10),(0,60,5),A.get('haze',0.004))
    def anim(t):
        car.location=(-1.6,120-90*ease(t),0)
        a=Vector((1.2,-6,1.2)); tg=Vector((-0.8,60,1.0)); return a,tg,40,4,30
if SHOT=='NP':   # a newspaper front page drawn in code (no real masthead), Bangladesh is born
    world((0,0,0),0)
    tp=PP.save(PP.newspaper(7,'NEW DELHI  ·  FRIDAY, DECEMBER 17, 1971','PAKISTAN ARMY','SURRENDERS IN DACCA','A new nation, Bangladesh, is born'),'news.png')
    PP.sheet('paper',0.56,0.76,(0,0,0.752),PP.img_mat('paperm',tp,rough=0.92),rz=-8,curl=0.01,lift=0.03,seed=5,nx=36,ny=48,bend=0.012,bend_axis='x')
    PP.sheet('paper2',0.56,0.76,(0.1,0.06,0.751),PP.plain('np2',(0.78,0.75,0.68)),rz=4,curl=0.006,lift=0.0,seed=6)
    sbox('ntbl',(1.6,1.2,0.05),(0,0,0.725),ph.tex_mat('ntw','wood_table_worn',scale=0.9,tint=(1.0,0.75,0.55),value=0.55))
    area('rake',A.get('rakeW',160),0.5,(1.0,0.86,0.66),(-1.4,0.3,0.95),(0,0,0.75))
    def anim(t):
        a=Vector((0.05,-0.55,1.25)).lerp(Vector((0.02,-0.42,1.12)),ease(t)); tg=Vector((0,0.05,0.75)); return a,tg,40,3.5,(tg-a).length
if SHOT=='HC':   # hospital corridor, March 1972: flickering tubes, a trolley, an empty bed
    world((0,0,0),0)
    wl=ph.tex_mat('hw','blue_plaster_wall',scale=2.0,tint=(0.8,0.92,0.88),value=0.38); fl=ph.tex_mat('hf','long_white_tiles',scale=1.0,value=0.55)
    sbox('hfl',(3.4,24,0.05),(0,10,0),fl); sbox('hwl',(0.1,24,3.1),(-1.7,10,1.55),wl); sbox('hwr',(0.1,24,3.1),(1.7,10,1.55),wl); sbox('hce',(3.4,24,0.1),(0,10,3.1),mat('hce',(0.55,0.56,0.55),0.9))
    for i in range(6):
        y=2+i*4; fit_model('mounted_fluorescent_lights',(0,y,3.04),width=0.9)
        on = i not in (2,)
        if on: area(f'tube{i}',A.get('tubeW',40)*(0.5 if i==4 else 1.0),0.9,(0.82,0.95,1.0),(0,y,3.0),(0,y,0),'RECTANGLE')
    for k in range(4): sbox(f'hdoor{k}',(0.06,1.0,2.1),(1.66,3.5+k*5,1.05),mat('hdr',(0.45,0.5,0.48),0.6))
    ph.model('old_bed_frame',(0.6,6.0,0),rot=(0,0,0),scale=1.0); sbox('hmat',(0.85,1.9,0.12),(0.6,6.0,0.52),mat('hsheet',(0.75,0.76,0.74),0.9),bevel=0.03)
    fit_model('wheelchair_01',(-0.9,9.0,0),height=1.0,rot=(0,0,30)); fit_model('metal_trash_can',(-1.2,3.0,0),height=0.6,rot=(0,0,90))
    fit_model('vintage_crutches_01',(1.5,11.5,0),height=1.5)
    sbox('hend',(3.4,0.1,3.1),(0,22,1.55),mat('hdk',(0.01,0.01,0.01),0.9))
    haze((3.4,24,3.1),(0,10,1.55),0.01)
    def anim(t):
        a=Vector((-0.3,-1.2,1.55)).lerp(Vector((-0.25,0.2,1.55)),ease(t)); tg=Vector((0.2,14,1.2)); return a,tg,28,5,6

# =================================================================== ACT 7
if SHOT=='CM':   # a commission room, 1977 (dramatised): long table, empty chairs, files
    world((0,0,0),0)
    sbox('mfl',(10,10,0.05),(0,0,0),ph.tex_mat('mfl','floor_tiles_06',scale=1.0,value=0.45)); wl=ph.tex_mat('mwl','plastered_wall',scale=2,tint=(0.95,0.9,0.78),value=0.5)
    sbox('mbk',(10,0.1,4),(0,3,2),wl); sbox('mlw',(0.1,10,4),(-3.2,0,2),wl); sbox('mrw',(0.1,10,4),(3.2,0,2),wl); sbox('mce',(10,10,0.1),(0,0,4),mat('mce',(0.4,0.38,0.35),0.9))
    for k in range(2):
        sbox(f'mwin{k}',(0.05,1.2,2.0),(-3.12,-1.0+k*2.2,2.1),mat('mwg',(0,0,0),1,emit=(1.0,0.95,0.85),estr=4))
        area(f'mwinL{k}',A.get('winW',700),1.2,(1.0,0.88,0.7),(-3.0,-1.0+k*2.2,2.1),(0.5,-0.5+k*2.2,0.8))
    tbl=ph.tex_mat('mtb','wood_table_worn',scale=1.0,tint=(1.0,0.72,0.5),value=0.6)
    sbox('mtop',(4.2,1.3,0.06),(0,0.4,0.76),tbl)
    for x in (-1.9,1.9):
        for y in (-0.15,0.95): sbox(f'mleg{x}{y}',(0.07,0.07,0.73),(x,y,0.365),tbl)
    for k,x in enumerate((-1.5,-0.5,0.5,1.5)):
        for side,y,r in ((0,-0.4,180),(1,1.2,0)): fit_model('painted_wooden_chair_01',(x,y,0),height=0.96,rot=(0,0,r+[-6,4,-3,7][k]*(1 if side else -1)))
    for k in range(5): fit_model('binder_notebook',(-1.4+k*0.7,0.35,0.795),width=0.45,rot=(0,0,90+k*7))
    fit_model('book_encyclopedia_set_01',(1.2,0.8,0.79),width=0.5); fit_model('desk_lamp_arm_01',(1.85,0.9,0.79),height=0.45,rot=(0,0,-40))
    fit_model('ceiling_fan',(0,0.4,3.4),height=0.5)
    haze((6.4,6,4),(0,0,2),0.012)
    def anim(t):
        a=Vector((2.6,-2.8,1.7)).lerp(Vector((2.2,-2.3,1.6)),ease(t)); tg=Vector((-0.4,0.5,0.85)); return a,tg,28,4,(tg-a).length
if SHOT=='MG':   # a magazine on a coffee table: no real masthead
    world((0,0,0),0)
    from PIL import Image as _I, ImageDraw as _D, ImageFont as _F
    im=_I.new('RGB',(1000,1340),(32,30,34)); d=_D.Draw(im)
    g=_I.effect_noise((1000,700),50).filter(__import__('PIL.ImageFilter',fromlist=['x']).GaussianBlur(6)).point(lambda v:int(v*0.35)+10); im.paste(_I.merge('RGB',(g,g,g)),(0,640))
    d.rectangle((0,0,1000,120),fill=(150,24,24)); d.text((40,22),'1977',font=_F.truetype('/home/user/fonts/Oswald.ttf',64),fill=(240,236,226))
    fH=_F.truetype('/home/user/fonts/Oswald.ttf',170)
    for i,ln in enumerate(['IS THE','TRUTH','BURIED?']): d.text((60,180+i*190),ln,font=fH,fill=(240,236,226))
    d.text((64,1150),'The Nagarwala case: a con man, or a courier?',font=_F.truetype('/home/user/fonts/CormorantGaramond-SemiBold.ttf',44),fill=(220,214,200))
    tp=PP.save(im,'magazine.png')
    PP.sheet('mag',0.21,0.28,(0,0,0.455),PP.img_mat('magm',tp,rough=0.28,sheen=0.0,translucent=0.0),rz=12,curl=0.0015,lift=0.005,seed=8,thick=0.0015)
    PP.sheet('mag_under',0.2,0.27,(0.06,0.05,0.452),PP.img_mat('mag2',PP.save(PP.typed(44,[('ANNUAL REPORT',40,True),('---',30,False),('Department of Records',28,False)]),'under.png')),rz=-6,curl=0.002,lift=0.0,seed=9)
    fit_model('coffee_table_round_01',(0,0,0),height=0.45)
    fit_model('round_spectacles',(0.17,-0.08,0.45),width=0.13,rot=(0,0,30)); fit_model('vintage_lighter',(-0.13,0.18,0.45),height=0.05)
    sbox('mfloor',(6,6,0.05),(0,0,0),ph.tex_mat('mf2','dark_paneled_wood',scale=1.0,value=0.35))
    point('mlamp',A.get('lampW',70),(1.0,0.72,0.42),(0.6,0.5,0.95),r=0.1)
    area('mwin',A.get('winW',8),1.0,(0.55,0.65,1.0),(-1.5,-1.0,1.8),(0,0,0.45))
    def anim(t):
        a=Vector((0.12,-0.48,0.95)).lerp(Vector((0.06,-0.36,0.85)),ease(t)); tg=Vector((0.0,0.02,0.45)); return a,tg,40,2.8,(tg-a).length
if SHOT in ('RP','RP2'):   # 1978: the report lands on the desk
    world((0,0,0),0)
    sbox('rdesk',(2,1.2,0.05),(0,0,0.75),ph.tex_mat('rdk','wood_table_worn',scale=0.9,tint=(1.0,0.72,0.5),value=0.6))
    tp=PP.save(PP.typed(51,[('',40,False),('GOVERNMENT OF INDIA',46,True),('---',30,False),('REPORT OF THE',44,False),('COMMISSION OF INQUIRY',44,False),('',40,False),('1978',80,False)]),'report_cover.png')
    PP.stack('report',(0,0,0.775),3,0.24,0.33,0.075,tp,PP.save(PP.page_edges(3),'edges.png'),seed=2)
    fit_model('magnifying_glass_01',(0.3,0.08,0.775),width=0.22,rot=(0,0,60))
    fit_model('desk_lamp_arm_01',(-0.55,0.35,0.775),height=0.5,rot=(0,0,40)); point('rbulb2',A.get('lampW',70),(1.0,0.74,0.45),(-0.32,0.2,1.15),r=0.03)
    haze((3,3,2),(0,0,1.2),0.02)
    def anim(t):
        if SHOT=='RP': a=Vector((0.35,-0.65,1.2)); tg=Vector((0,0,0.82)); return a,tg,40,3.2,(tg-a).length
        a=Vector((0.02,-0.25,1.25)).lerp(Vector((0.0,-0.18,1.1)),ease(t)); tg=Vector((0,0.02,0.85)); return a,tg,50,3.0,(tg-a).length

for _p in POLICE: lib2.police_kit(_p)
FPS=24; N=int(A.get('dur',DUR[SHOT])*FPS); frames=FR if FR is not None else list(range(N))
os.makedirs(OUT,exist_ok=True)
for f in frames:
    t=f/max(1,N-1)
    a,tg,lens,fs,fd=anim(t); cam.location=a; aim(cam,tg); cam.data.lens=lens; cam.data.dof.aperture_fstop=fs; cam.data.dof.focus_distance=fd
    s.render.filepath=f'{OUT}/{f:04d}.png'; bpy.ops.render.render(write_still=True); print('frame',f,flush=True)
