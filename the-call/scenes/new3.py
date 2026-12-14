# New shots for The Call (v22, Rajiv 14 Dec): text typed onto the page itself, and a new picture wherever the voice moves on.
# Assets: Poly Haven (CC0), MakeHuman (CC0), Ambassador (Sketchfab rSquare CC BY 4.0). All paper text is drawn here.
import bpy, sys, os, math, random
sys.path.insert(0, os.path.dirname(__file__))
_src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'acts.py')).read().split('\n')
_cut=[i for i,l in enumerate(_src) if l.startswith('SEAT_HANDS=')][0]
exec('\n'.join(_src[:_cut+1]).replace("SHOT=A.get('shot','G1')","SHOT=A.get('shot','RP3')").replace("'/home/user/call/test/a_'","'/home/user/call/test/n_'"))
from PIL import Image, ImageDraw, ImageFont, ImageFilter
lib2.fnt=bpy.data.fonts.load('/home/user/fonts/Oswald.ttf')
DUR.update({'RP3':6.0,'STM':6.0,'FILE':4.0,'ACC':6.0,'VA':6.0,'VA2':5.0,'VA3':5.0,'TB':4.5,'PJ':5.0})
EXPO.update({'ACC':0.6,'RP3':-0.9,'STM':-0.8,'FILE':-0.6})
if SHOT in EXPO and A.get('expo') is None: s.view_settings.exposure=EXPO[SHOT]
PER_FRAME=[]          # functions f(tsec) run before each frame (typing on paper)
HERE=os.path.dirname(os.path.abspath(__file__)); PT=os.path.join(HERE,'ptex'); os.makedirs(PT,exist_ok=True)

# ------------------------------------------------------------------ a page that is typed on, frame by frame
def _font(n,s): return ImageFont.truetype('/home/user/fonts/'+n,s)
def typed_page(seed,head,lines,tsec,W=1100,H=1500,col=(220,212,192),cps=17.0,size=46,x0=110,y0=None,lead=1.55,stamp=None):
    """head: list of (text,size,bold) typed in full; lines: list of (t_start, text) typed letter by letter from t_start"""
    rng=random.Random(seed); im=PP._paper_base(W,H,seed,col,0.6)
    L=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(L); y=100
    def put(txt,f,y,n=None):
        r=random.Random(hash((seed,txt))%10007); x=x0; k=0
        for ch in txt:
            if n is not None and k>=n: break
            a=r.randint(175,250); d.text((x+r.uniform(-0.9,0.9),y+r.uniform(-1.2,1.2)),ch,font=f,fill=(26,24,30,a)); x+=d.textlength(ch,font=f); k+=1
        return x
    for txt,sz,b in head:
        f=_font('CourierPrime-Bold.ttf' if b else 'SpecialElite-Regular.ttf',sz)
        if txt=='---': d.line([(x0-10,y+8),(W-x0+10,y+8)],fill=(40,36,34,210),width=3); y+=sz; continue
        for ln in PP._wrap(d,txt,f,W-2*x0): put(ln,f,y); y+=int(sz*1.35)
        y+=int(sz*0.4)
    y=y if y0 is None else y0
    f=_font('SpecialElite-Regular.ttf',size)
    for ts,txt in lines:
        wr=PP._wrap(d,txt,f,W-2*x0); n=int(max(0,tsec-ts)*cps) if tsec>=ts else -1
        for ln in wr:
            if n<0: break
            put(ln,f,y,min(n,len(ln))); n-=len(ln)+1; y+=int(size*lead)
            if n<0: break
        y+=int(size*0.5) if tsec>=ts else 0
        if tsec<ts: y+=0
    if stamp:
        sw=int(W*0.5); s_=Image.new('RGBA',(sw,int(sw*0.26)),(0,0,0,0)); sd=ImageDraw.Draw(s_)
        sd.rectangle((6,6,sw-6,int(sw*0.26)-6),outline=(150,30,28,200),width=7); sf=_font('CourierPrime-Bold.ttf',int(sw*0.12))
        tw=sd.textlength(stamp,font=sf); sd.text(((sw-tw)/2,int(sw*0.05)),stamp,font=sf,fill=(150,30,28,200))
        s_=s_.rotate(8,expand=True); L.alpha_composite(s_,(W-sw-60,H-int(sw*0.6)))
    L=L.filter(ImageFilter.GaussianBlur(0.6)); im=im.convert('RGBA'); im.alpha_composite(L); return im.convert('RGB')
def live_page(name,seed,head,lines,**kw):
    """a texture that changes every frame: returns the image path and a material using it"""
    path=os.path.join(PT,f'live_{name}.png'); typed_page(seed,head,lines,-1,**kw).save(path)
    m=PP.img_mat(name+'_m',path,rough=0.9)
    img=[n for n in m.node_tree.nodes if n.type=='TEX_IMAGE'][0].image
    def upd(tsec):
        typed_page(seed,head,lines,tsec,**kw).save(path); img.reload()
    PER_FRAME.append(upd); return m
TY=A.get('typing',None)   # [[sec, text], ...] from the edit list; defaults below are for stills

def desk(name,size=(2.2,1.4),z=0.75,wood='wood_table_worn',tint=(1.0,0.72,0.5),value=0.6):
    return sbox(name,(size[0],size[1],0.05),(0,0,z),ph.tex_mat(name+'w',wood,scale=0.9,tint=tint,value=value))

# =================================================================== RP3: the commission's findings typed on the report's page
if SHOT=='RP3':
    world((0,0,0),0)
    desk('rdesk')
    lines=TY or [[0.6,'1. The confession should never have been accepted: no evidence backed it.'],[2.4,"2. The Prime Minister's office got in the way of the police inquiry."],[4.2,'3. No evidence that Mrs Gandhi kept any money at the bank.']]
    pm=live_page('rp3',61,[('COMMISSION OF INQUIRY, 1978',44,True),('Nagarwala case: findings (summary)',36,False),('---',30,False)],[tuple(x) for x in lines],size=50,cps=24,lead=1.45)
    PP.sheet('rpage',0.25,0.34,(0.0,0.0,0.777),pm,rz=-4,curl=0.003,lift=0.006,seed=4,bend=0.004)
    tp=PP.save(PP.typed(51,[('',40,False),('GOVERNMENT OF INDIA',46,True),('---',30,False),('REPORT OF THE',44,False),('COMMISSION OF INQUIRY',44,False),('',40,False),('1978',80,False)]),'report_cover.png')
    PP.stack('report',(-0.46,0.32,0.775),14,0.24,0.33,0.06,tp,PP.save(PP.page_edges(3),'edges.png'),seed=2)
    fit_model('magnifying_glass_01',(0.22,-0.12,0.775),width=0.2,rot=(0,0,70))
    fit_model('desk_lamp_arm_01',(-0.55,0.35,0.775),height=0.5,rot=(0,0,40)); point('rbulb',A.get('lampW',28),(1.0,0.74,0.45),(-0.3,0.18,1.1),r=0.03)
    area('rfill',A.get('fillW',14),1.0,(0.6,0.7,1.0),(0.8,-0.8,1.6),(0,0,0.78))
    haze((3,3,2),(0,0,1.2),0.012)
    def anim(t):
        a=Vector((0.10,-0.42,1.13)).lerp(Vector((0.06,-0.34,1.08)),ease(t)); tg=Vector((-0.02,0.04,0.777)); return a,tg,45,4.0,(tg-a).length

# =================================================================== STM: what he told the police, typed on a statement sheet
if SHOT=='STM':
    world((0,0,0),0)
    desk('sdesk',wood='metal_plate',tint=(0.55,0.6,0.55),value=0.5)
    lines=TY or [[0.4,'There was no Haksar on the line.'],[2.2,'There was no Prime Minister.'],[3.8,'Both voices were mine.']]
    pm=live_page('stm',72,[('DELHI POLICE',44,True),('Statement of R. S. Nagarwala, 24 May 1971',34,False),('(as reported)',30,False),('---',30,False)],[tuple(x) for x in lines],size=58,cps=20)
    PP.sheet('spage',0.21,0.30,(0.02,0.0,0.777),pm,rz=6,curl=0.002,lift=0.004,seed=7)
    PP.sheet('scarbon',0.21,0.30,(0.06,0.05,0.776),PP.plain('carb',(0.08,0.08,0.1)),rz=-3,curl=0.001,lift=0.0,seed=8)
    fit_model('vintage_stapler',(0.24,0.12,0.775),width=0.14,rot=(0,0,-30))
    cyl('pencil',0.0035,0.17,(-0.17,-0.1,0.781),mat('pnc',(0.6,0.45,0.1),0.5),verts=6,rot=(0,math.radians(90),math.radians(25)))
    fit_model('caged_hanging_light',(0.05,0.1,1.75),height=0.3); point('sbulb',A.get('bulbW',30),(1.0,0.7,0.4),(0.05,0.1,1.45),r=0.02)
    haze((3,3,2.2),(0,0,1.2),0.02)
    def anim(t):
        a=Vector((0.16,-0.40,1.10)).lerp(Vector((0.11,-0.32,1.05)),ease(t)); tg=Vector((0.03,0.03,0.777)); return a,tg,42,3.5,(tg-a).length

# =================================================================== FILE: the investigating officer's case file
if SHOT=='FILE':
    world((0,0,0),0)
    desk('fdesk')
    cov=PP._paper_base(1100,1500,83,(178,146,96),0.9); pth=PP.save(cov,'kashyap_cover.png')
    PP.sheet('fcover',0.24,0.32,(0,0,0.786),PP.img_mat('fcov',pth,rough=0.8),rz=-5,curl=0.0,lift=0.002,seed=3,thick=0.01)
    lab=typed_page(84,[('DELHI POLICE',64,True),('---',30,False),('STATE vs. R. S. NAGARWALA',54,False),('Investigating officer:',54,False),('D. K. KASHYAP',80,True)],[],-1,W=1400,H=820,col=(232,226,208),x0=80)
    PP.sheet('flabel',0.17,0.10,(0.006,0.05,0.7875),PP.img_mat('flab',PP.save(lab,'kashyap_label.png'),rough=0.85),rz=-5,curl=0.0,lift=0.0,seed=5)
    fit_model('round_spectacles',(0.2,0.1,0.775),width=0.13,rot=(0,0,-20))
    fit_model('desk_lamp_arm_01',(-0.5,0.32,0.775),height=0.5,rot=(0,0,40)); lamp=point('fbulb',A.get('lampW',60),(1.0,0.74,0.45),(-0.28,0.16,1.1),r=0.03)
    area('ffill',A.get('fillW',5),1.0,(0.6,0.7,1.0),(0.8,-0.8,1.6),(0,0,0.78))
    haze((3,3,2),(0,0,1.2),0.012)
    def anim(t):
        lamp.data.energy=A.get('lampW',60)*(1.0 if t<0.7 else max(0.08,1-(t-0.7)/0.3))   # the light goes down: the man who knew the case best is gone
        a=Vector((0.08,-0.36,1.12)).lerp(Vector((0.04,-0.26,1.04)),ease(t)); tg=Vector((0.0,0.04,0.787)); return a,tg,45,3.5,(tg-a).length

# =================================================================== ACC: a car crashed into a tree on a dark road (dramatised; no people shown)
if SHOT=='ACC':
    ph.hdri_world('narrow_moonlit_road',strength=A.get('skyS',0.12),rot_z=0)
    sbox('rroad',(7,300,0.1),(0,100,-0.05),ph.tex_mat('rr','asphalt_02',scale=1.6,value=0.4))
    sbox('rshoulder',(60,300,0.08),(0,100,-0.09),ph.tex_mat('rsh','concrete_floor_02',scale=3,tint=(0.5,0.45,0.35),value=0.5))
    for i in range(30): sbox(f'rd{i}',(0.12,2.5,0.01),(0,i*8-4,0.005),mat('rdash',(0.6,0.6,0.55),0.5))
    tr=fit_model('island_tree_02',(4.9,14.6,-0.05),height=9.0,rot=(0,0,40))
    for k,(x,y) in enumerate(((-6.5,30),(7.5,34),(-7,6),(8,-2))): fit_model('island_tree_01',(x,y,-0.05),height=8,rot=(0,0,k*70))
    car=lib2.make_car(night=True,occ=[])
    car.location=(3.9,12.35,0.0); car.rotation_euler=(math.radians(4),math.radians(-2.5),math.radians(180-24))   # nose into the tree trunk, off the road
    for o in car.children_recursive:   # one headlight dead, the other still on
        if o.name.startswith(('spot','hl')) and o.location.x<0: o.hide_render=True; (setattr(o.data,'energy',0) if o.type=='LIGHT' else None)
    random.seed(4); gl=mat('glass',(0.7,0.75,0.8),0.05,metal=0.0)
    for i in range(70):   # broken glass on the road
        bpy.ops.mesh.primitive_ico_sphere_add(radius=random.uniform(0.006,0.018),subdivisions=1,location=(3.1+random.uniform(-1.4,1.0),12.0+random.uniform(-1.6,1.2),0.006))
        g=bpy.context.object; g.scale=(1,1,0.25); g.data.materials.append(gl)
    fit_model('old_tyre',(1.4,10.6,0.0),height=0.22,rot=(math.radians(90),0,math.radians(20)))
    st=sbox('steam',(1.8,1.8,2.2),(4.4,14.2,1.3)); sm=bpy.data.materials.new('steam'); nt=sm.node_tree; N=nt.nodes; N.remove(N['Principled BSDF'])
    v=N.new('ShaderNodeVolumePrincipled'); nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=2.5; mr=N.new('ShaderNodeMapRange'); mr.inputs['From Min'].default_value=0.5; mr.inputs['From Max'].default_value=0.75
    mr.inputs['To Max'].default_value=A.get('steamD',0.9); nt.links.new(nz.outputs['Fac'],mr.inputs['Value']); nt.links.new(mr.outputs[0],v.inputs['Density']); v.inputs['Color'].default_value=(0.8,0.82,0.85,1)
    nt.links.new(v.outputs[0],N['Material Output'].inputs['Volume']); st.data.materials.append(sm)
    for i in range(3):
        ph.model('street_lamp_01',(-4.2,0+i*30,0),rot=(0,0,-90),scale=1.0); point(f'rl{i}',A.get('rlampW',260),(1.0,0.62,0.28),(-4.0,0+i*30,3.6),r=0.15)
    sun(0.15,60,30,col=(0.55,0.65,1.0)); haze((30,140,10),(0,60,5),A.get('haze',0.006))
    def anim(t):
        nz.noise_dimensions='4D'; nz.inputs['W'].default_value=t*1.2
        a=Vector(A.get('aa',[-0.8,6.0,1.0])).lerp(Vector(A.get('ab',[0.2,8.4,1.05])),ease(t)); tg=Vector(A.get('at',[4.1,13.6,0.8])); return a,tg,A.get('alens',32),5,(Vector((3.6,13.4,0.8))-a).length

# =================================================================== VA, VA2, VA3: the currency chest, 12:30 PM (dramatised room)
def bundles_setup():
    ttop=bpy.data.images.load(HERE+'/tex_bundle_top.png'); tside=bpy.data.images.load(HERE+'/tex_bundle_side.png')
    mt=bpy.data.materials.new('bt'); N=mt.node_tree.nodes; Lk=mt.node_tree.links; tt=N.new('ShaderNodeTexImage'); tt.image=ttop; Lk.new(tt.outputs[0],N['Principled BSDF'].inputs['Base Color']); N['Principled BSDF'].inputs['Roughness'].default_value=0.85
    ms=bpy.data.materials.new('bs'); N=ms.node_tree.nodes; Lk=ms.node_tree.links
    tc=N.new('ShaderNodeTexCoord'); g=N.new('ShaderNodeSeparateXYZ'); nn=N.new('ShaderNodeSeparateXYZ'); Lk.new(tc.outputs['Generated'],g.inputs[0]); Lk.new(tc.outputs['Normal'],nn.inputs[0])
    def M(op,a,b=None):
        n=N.new('ShaderNodeMath'); n.operation=op; Lk.new(a,n.inputs[0])
        if b is not None: Lk.new(b,n.inputs[1])
        return n.outputs[0]
    u=M('ADD',M('MULTIPLY',g.outputs[0],M('ABSOLUTE',nn.outputs[1])),M('MULTIPLY',g.outputs[1],M('ABSOLUTE',nn.outputs[0])))
    cc=N.new('ShaderNodeCombineXYZ'); Lk.new(u,cc.inputs[0]); Lk.new(g.outputs[2],cc.inputs[1])
    ti=N.new('ShaderNodeTexImage'); ti.image=tside; Lk.new(cc.outputs[0],ti.inputs[0]); Lk.new(ti.outputs[0],N['Principled BSDF'].inputs['Base Color']); N['Principled BSDF'].inputs['Roughness'].default_value=0.85
    me=bpy.data.meshes.new('bundle'); import bmesh as _b; b=_b.new(); _b.ops.create_cube(b,size=1.0); b.to_mesh(me); b.free()
    for v_ in me.vertices: v_.co=(v_.co.x*0.157,v_.co.y*0.073,v_.co.z*0.1)
    uvl=me.uv_layers.new(name='UVMap')
    for p_ in me.polygons:   # every face gets the whole picture (top: the note face, sides: the edge stripes)
        for k,li in enumerate(p_.loop_indices): uvl.data[li].uv=((1,0),(0,0),(0,1),(1,1))[k%4]
    me.materials.append(ms); me.materials.append(mt)
    for p in me.polygons: p.material_index=1 if abs(p.normal.z)>0.5 else 0
    return me
def bundle(me,loc,rz=0.0,rot=None):
    o=bpy.data.objects.new('b',me); link(o); o.location=loc; o.rotation_euler=rot or (0,0,math.radians(rz)); return o
if SHOT in ('VA','VA2','VA3'):
    world((0,0,0),0)
    steel=ph.tex_mat('steel','metal_plate_02',scale=0.8,value=0.8)
    sbox('vfloor',(9,9,0.05),(0,0,0),ph.tex_mat('vf','concrete_floor_02',scale=1.2,value=0.55))
    vw=ph.tex_mat('vw','metal_plate',scale=1.4,value=0.5)
    sbox('vback',(7,0.2,3.2),(0,2.2,1.6),vw); sbox('vleft',(0.2,5,3.2),(-3.4,0,1.6),vw); sbox('vright',(0.2,5,3.2),(3.4,0,1.6),vw); sbox('vceil',(7,5,0.1),(0,0,3.2),vw)
    me=bundles_setup(); random.seed(5)
    GAP=(SHOT=='VA3')
    for side,(x0,x1) in enumerate(((-3.1,-0.9),(0.9,3.1))):   # two banks of steel shelves, full of hundred-rupee bundles
        for lvl in range(5):
            z=0.25+lvl*0.52; sbox(f'sh{side}{lvl}',(x1-x0,0.62,0.03),((x0+x1)/2,1.75,z),steel)
            n=int((x1-x0)/0.175)
            for i in range(n):
                xx=x0+0.09+i*0.175
                if GAP and side==1 and lvl in (1,2,3) and 1.25<xx<2.65: continue   # the empty space where the sixty lakh were
                for j in range(3):
                    for k in range(3 if lvl<4 else random.randint(1,3)):
                        bundle(me,(xx+random.uniform(-0.008,0.008),1.6+j*0.16-0.02,z+0.065+k*0.101),90+random.uniform(-3,3))
        for x in (x0,x1):
            for y in (1.45,2.05): sbox('post',(0.04,0.04,2.8),(x,y,1.4),steel)
    # the grille between the chest and the corridor
    iron=mat('iron',(0.05,0.05,0.055),0.35,metal=0.85)
    for i in range(44):
        x=-3.3+i*0.15
        if -0.45<x<0.45 and SHOT!='VA3': continue   # the gate stands open
        cyl(f'bar{i}',0.014,3.1,(x,-1.6,1.55),iron,verts=8)
    for z in (0.1,1.1,2.2,3.05): sbox(f'gb{z}',(6.8,0.04,0.05),(0,-1.6,z),iron)
    # the steel box on the floor, open, being filled
    tin=mat('tin3',(0.06,0.065,0.06),0.4,metal=0.6)
    BX=Vector((0.15,0.35,0.0))
    for nm,sz,dl in (('tb',(0.62,0.42,0.02),(0,0,0.01)),('tl',(0.02,0.42,0.36),(-0.3,0,0.18)),('tr',(0.02,0.42,0.36),(0.3,0,0.18)),('tf',(0.62,0.02,0.36),(0,-0.2,0.18)),('tk',(0.62,0.02,0.36),(0,0.2,0.18))):
        sbox(nm,sz,tuple(BX+Vector(dl)),tin,bevel=0.004)
    lid=sbox('tlid',(0.62,0.02,0.42),tuple(BX+Vector((0,0.43,0.56))),tin,bevel=0.004); lid.rotation_euler=(math.radians(-18),0,0)
    inbox=[]
    for k in range(3):
        for i in range(3):
            for j in range(5):
                inbox.append(bundle(me,tuple(BX+Vector((-0.19+i*0.19,-0.16+j*0.08,0.06+k*0.1))),0))
    # people: Malhotra watching, the deputy cashier lifting bundles off the shelf (dramatised)
    if SHOT=='VA':
        mh=FG.malhotra(); place(mh,(-0.85,-0.55,0.818),20,{**FG.ARMS_DOWN,'head':('rot',(0,0,1),-20),'neck':('rot',(1,0,0),10)})
        dc=grey_staff('deputy',0); place(dc,(1.15,1.05,0.818),180+25,{**FG.ARMS_DOWN,'uarm.L':('aim',(0.1,0.6,-0.2)),'farm.L':('aim',(0.05,1,0.2)),'uarm.R':('aim',(-0.1,0.6,-0.2)),'farm.R':('aim',(-0.05,1,0.2)),'neck':('rot',(1,0,0),-8)})
        bpy.context.view_layer.update(); hl=FG.bone_world(dc,'hand.L',True); hr=FG.bone_world(dc,'hand.R',True)
        held=bundle(me,tuple((hl+hr)/2+Vector((0,0,0.04))),0); held.rotation_euler=(0,0,math.atan2((hl-hr).y,(hl-hr).x))
        cl=grey_staff('clerk2',1); place(cl,(0.75,-0.05,0.818),160,{**FG.ARMS_DOWN,'head':('rot',(0,0,1),10),'neck':('rot',(1,0,0),18)})
    fit_model('caged_hanging_light',(0.1,0.3,3.15),height=0.45); point('vbulb',A.get('bulbW',380),(1.0,0.7,0.4),(0.1,0.3,2.7),r=0.04)
    area('vcorr',A.get('corrW',90),1.5,(0.55,0.7,1.0),(0,-3.5,2.2),(0,0.5,1.0))
    area('vrim',A.get('rimW',40),0.8,(1.0,0.85,0.6),(2.6,1.0,2.6),(0,0.3,1.0))
    haze((7,5,3.2),(0,0,1.6),A.get('haze',0.03))
    drops=inbox[-6:]   # VA2: the last bundles drop into the box one by one
    if SHOT=='VA2':
        home=[Vector(b_.location) for b_ in drops]
    def anim(t):
        if SHOT=='VA':
            a=Vector((-2.4,-3.6,1.55)).lerp(Vector((-1.2,-2.7,1.6)),ease(t)); tg=Vector((0.3,0.8,1.0)); return a,tg,30,4,(tg-a).length
        if SHOT=='VA2':
            for i,(b_,h) in enumerate(zip(drops,home)):
                u=max(0,min(1,(t-0.1-i*0.13)/0.12)); b_.location=h+Vector((0.05*(1-u),-0.05*(1-u),0.55*(1-u)**2)); b_.hide_render=(t<0.1+i*0.13-0.06)
            a=Vector((0.55,-0.45,0.95)).lerp(Vector((0.45,-0.3,0.85)),ease(t)); tg=BX+Vector((0,0,0.2)); return a,tg,40,2.5,(tg-a).length
        a=Vector((1.6,-1.1,1.45)).lerp(Vector((1.85,0.2,1.35)),ease(t)); tg=Vector((1.95,1.75,1.2)); return a,tg,32,3,(tg-a).length

# =================================================================== TB, PJ: a wide leafy road in the diplomatic quarter / outside the police station (dramatised)
if SHOT in ('TB','PJ'):
    ph.hdri_world('kloofendal_43d_clear_puresky',strength=A.get('skyS',0.4),rot_z=200)
    box_=box; box_('road',(12,200,0.1),(0,60,-0.05),ph.tex_mat('as','asphalt_02',scale=4,value=0.45))
    pav=ph.tex_mat('pav','concrete',scale=1.5,value=0.6)
    for sx in (-1,1):
        box_(f'pav{sx}',(4,200,0.16),(sx*8,60,0.03),pav); box_(f'curb{sx}',(0.25,200,0.18),(sx*6.1,60,0.04),mat('curb',(0.42,0.4,0.37),0.7))
        box_(f'lawn{sx}',(30,200,0.06),(sx*25,60,0.0),ph.tex_mat(f'gr{sx}','leafy_grass',scale=1.5,tint=(0.7,1.0,0.5),value=0.8))
    random.seed(11); putA=lib2.instancer('island_tree_01'); putB=lib2.instancer('island_tree_03')
    for i in range(10):
        for sx in (-1,1): (putA if (i+sx)%2 else putB)((sx*(11+random.uniform(-1,1)),-8+i*14+random.uniform(-2,2),0),random.uniform(0,6.3),random.uniform(1.3,1.6))
    if SHOT=='TB':
        sbox('standsign',(0.05,0.05,2.2),(7.0,9.2,1.1),mat('ss',(0.1,0.1,0.1),0.5))
        sg=sbox('standboard',(0.9,0.04,0.45),(7.0,9.2,2.2),mat('sgy',(0.85,0.62,0.05),0.5))
        lib2.text3d('TAXI STAND',0.13,(7.0,9.17,2.2),(math.radians(90),0,0),mat('sgt',(0.03,0.03,0.03),0.5),extrude=0.004,name='tstxt')
        taxi=lib2.make_car(night=False,occ=[(0.34,0.05)],paint=(0.06,0.06,0.06),roofsign=True); taxi.location=(4.6,11.0,0); taxi.rotation_euler=(0,0,math.radians(180))
        bank=lib2.make_car(night=False,occ=[]); bank.location=(4.6,4.2,0); bank.rotation_euler=(0,0,math.radians(180))
        def objm():
            if bpy.context.object and bpy.context.object.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
        mh=FG.malhotra()
        FG.MQ.pose(mh,{**FG.ARMS_DOWN,'uarm.R':('aim',(-0.42,-0.05,-0.9)),'farm.R':('aim',(-0.5,-0.05,-0.85)),'chest':('rot',(0,1,0),-5)})
        mh.location=(5.75,8.0,0.818+0.13); mh.rotation_euler=(0,0,math.radians(0)); objm()
        n=FG.dress('nagarwala',[('male_casualsuit03','male_casualsuit03.mhclo',(0.55,0.07,0.05),0.8,0.2,None),('shoes03','shoes03.mhclo',None,0.4)])
        FG.MQ.pose(n,{**FG.ARMS_DOWN,'uarm.L':('aim',(0.42,-0.05,-0.9)),'farm.L':('aim',(0.5,-0.05,-0.85)),'chest':('rot',(0,1,0),5)})
        n.location=(4.75,8.05,0.818+0.13); n.rotation_euler=(0,0,math.radians(0)); objm()
        lib2.white_stripes('nagarwala') if hasattr(lib2,'white_stripes') else None
        bpy.context.view_layer.update(); ha=FG.bone_world(mh,'hand.R',True); hb=FG.bone_world(n,'hand.L',True)
        L_=(ha-hb).length; bx=sbox('cashbox',(max(0.45,L_-0.06),0.4,0.32),tuple((ha+hb)/2+Vector((0,0,-0.07))),mat('tin2',(0.05,0.055,0.05),0.45,metal=0.5),bevel=0.008)
        bx.rotation_euler=(0,0,math.atan2((ha-hb).y,(ha-hb).x))
    else:
        pcar=lib2.make_car(night=False,occ=[(0.34,0.05),(-0.34,0.05)],paint=(0.55,0.62,0.42))
        rb=sbox('polboard',(0.9,0.3,0.24),(0,0.3,1.7),mat('polb',(0.02,0.08,0.3),0.4),bevel=0.02); rb.parent=pcar
        for sgn,ry in ((1,-0.111),(-1,0.111)):
            pt=lib2.text3d('POLICE',0.15,(0,0.3+ry*1.37,1.7),(math.radians(90),0,math.radians(0 if sgn>0 else 180)),mat('polt',(0.95,0.95,0.92),0.4),extrude=0.003,name='poltxt'); pt.parent=pcar
        wl=ph.tex_mat('psw','beige_wall_001',scale=2.5,tint=(1.0,0.93,0.82),value=0.9); wl2=ph.tex_mat('psw2','beige_wall_001',scale=2.0,tint=(0.9,0.84,0.72),value=0.8)
        st=box('psbldg',(14,10,8),(-15,30,4),wl); box('pscorn',(14.6,10.6,0.5),(-15,30,8.2),wl2)
        for fl in range(2):
            for k in range(6):
                box(f'psw{fl}{k}',(0.2,1.1,1.6),(-7.95,25.5+k*1.8,2.4+fl*3.2),mat('pwin',(0.03,0.03,0.035),0.25))
                box(f'pss{fl}{k}',(0.6,1.4,0.1),(-7.7,25.5+k*1.8,3.35+fl*3.2),wl2,rot=(0,math.radians(15),0))
        box('psboard2',(0.08,4.2,0.7),(-7.85,29.5,6.0),mat('pbd',(0.02,0.08,0.22),0.5))
        tx=lib2.text3d('POLICE STATION',0.42,(-7.79,29.5,6.0),(math.radians(90),0,math.radians(90)),mat('pbl',(0.9,0.88,0.82),0.4),extrude=0.01,name='pstxt')
        sbox('psgate',(0.3,0.3,2.2),(-6.9,26.5,1.1),mat('pg',(0.6,0.58,0.52),0.7)); sbox('psgate2',(0.3,0.3,2.2),(-6.9,31.5,1.1),mat('pg',(0.6,0.58,0.52),0.7))
    sun_=sun(A.get('sunE',4.5),35,A.get('sunZ',140 if SHOT=='TB' else 320))
    def anim(t):
        if SHOT=='TB':
            a=Vector(A.get('tba',[1.2,2.0,1.6])).lerp(Vector(A.get('tbb',[1.6,3.4,1.6])),ease(t)); tg=Vector(A.get('tbt',[5.2,9.2,1.1])); return a,tg,A.get('tblens',35),6,(Vector((5.2,8.0,1))-a).length
        u=min(1,t*0.85); k=min(1,u*1.7); ke=k*k*(3-2*k)
        pcar.location=(-6.2+8.0*ke,28.5-26*u**1.3,0); pcar.rotation_euler=(0,0,math.radians(-90*(1-ke)))
        a=Vector((3.2,13.5,1.15)).lerp(Vector((3.6,12.0,1.2)),ease(t)); tg=pcar.location+Vector((0,0,0.8)); return a,tg,30,5,(tg-a).length

# ------------------------------------------------------------------ render
for _p in POLICE: lib2.police_kit(_p)
FPS=24; NF=int(A.get('dur',DUR[SHOT])*FPS); frames=FR if FR is not None else list(range(NF))
os.makedirs(OUT,exist_ok=True)
for f in frames:
    t=f/max(1,NF-1)
    for fn in PER_FRAME: fn(f/FPS)
    a,tg,lens,fs,fd=anim(t); cam.location=a; aim(cam,tg); cam.data.lens=lens; cam.data.dof.aperture_fstop=fs; cam.data.dof.focus_distance=fd
    s.render.filepath=f'{OUT}/{f:04d}.png'; bpy.ops.render.render(write_still=True); print('frame',f,flush=True)
