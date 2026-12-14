# Head cashier's cabin, SBI Parliament Street, 24 May 1971, late morning.
import bpy, sys, os, math
sys.path.insert(0, os.path.dirname(__file__))
from common import *
from props import *
from mathutils import Vector
import figures as FG
import ph
A=args(); SHOT=A.get('shot','C'); OUT=A.get('out','/home/user/call/test/cabin'); SPP=A.get('spp',24)
FR=A.get('frames',None); RES=A.get('res',1.0); DARK=SHOT=='L'
s=reset(); s.cycles.samples=SPP; s.cycles.use_fast_gi=A.get('fastgi',False); s.render.resolution_percentage=int(RES*100)
world((0.55,0.5,0.42),0.02 if not DARK else 0.004)
# --- room: x -2.2..2.2, y -3..1.4, z 0..3.2
wall=ph.tex_mat('wall','beige_wall_001',scale=1.6,tint=((1.0,0.9,0.78) if A.get('woman',0) else (0.78,0.92,0.8)),value=0.75)  # Poly Haven CC0 plaster, government green
panel=ph.tex_mat('panel','dark_paneled_wood',scale=1.2,value=0.85)   # Poly Haven CC0
floor=ph.tex_mat('floor','concrete',scale=1.4,value=0.8,rough_mul=0.8)
box('floor',(4.4,4.6,0.02),(0,-0.8,-0.01),floor)
box('ceil',(4.4,4.6,0.02),(0,-0.8,3.2),ph.tex_mat('ceilm','clay_plaster',scale=2.0,value=1.1))
box('backwall',(4.4,0.1,3.2),(0,1.45,1.6),wall)
box('backpanel',(4.4,0.03,1.1),(0,1.39,0.55),panel)
# left wall with window opening x=-2.2, window y -1.4..0.2, z 1.0..2.5
box('lw1',(0.1,1.4,3.2),(-2.2,0.9,1.6),wall); box('lw2',(0.1,1.6,3.2),(-2.2,-2.4,1.6),wall)
box('lw3',(0.1,1.6,1.0),(-2.2,-0.6,0.5),wall); box('lw4',(0.1,1.6,0.7),(-2.2,-0.6,2.85),wall)
box('lpanel',(0.03,4.6,1.1),(-2.14,-0.8,0.55),panel)
# venetian blinds
slat=mat('slat',(0.62,0.6,0.52),0.6)
for k in range(22):
    o=box(f'slat{k}',(0.045,1.58,0.004),(-2.13,-0.6,1.04+k*0.068),slat,rot=(0,math.radians(30),0))
# window frame bars
for yy in (-1.4,-0.6,0.2): box(f'wf{yy}',(0.08,0.05,1.5),(-2.2,yy,1.75),panel)
# right wall with door
box('rw1',(0.1,3.0,3.2),(2.2,0.0,1.6),wall); box('rw2',(0.1,0.6,3.2),(2.2,-2.7,1.6),wall); box('rw3',(0.1,1.0,1.0),(2.2,-1.9,2.7),wall)
door=bpy.data.objects.new('door',None); link(door); door.location=(2.17,-1.4,0)
dp=box('doorp',(0.05,1.0,2.2),(0,-0.5,1.1),panel); dp.parent=door
fg=box('frost',(0.06,0.6,0.8),(0,-0.5,1.5),None); fg.parent=door
fm=bpy.data.materials.new('frost'); fm.use_nodes=True; bb=fm.node_tree.nodes['Principled BSDF']
bb.inputs['Transmission Weight'].default_value=1; bb.inputs['Roughness'].default_value=0.45; bb.inputs['Base Color'].default_value=(0.85,0.9,0.85,1)
fg.data.materials.append(fm)
door.rotation_euler=(0,0,math.radians(A.get('door',-35)))
# front wall (behind camera)
box('frontwall',(4.4,0.1,3.2),(0,-3.05,1.6),wall)
# --- desk
teak=ph.tex_mat('teak','wood_table_worn',scale=0.9,tint=(1.0,0.72,0.5),value=0.85)   # Poly Haven CC0
box('desktop',(1.5,0.8,0.05),(0,-0.45,0.745),teak,bevel=0.01)
box('deskL',(0.45,0.75,0.72),(-0.5,-0.42,0.36),teak); box('deskR',(0.45,0.75,0.72),(0.5,-0.42,0.36),teak)
box('modesty',(0.6,0.03,0.5),(0,-0.1,0.45),teak)
box('blotter',(0.55,0.38,0.006),(-0.05,-0.6,0.773),noisy_mat('blot',(0.05,0.12,0.07),0.2,60,0.7,0.05))
# ledgers
box('ledger1',(0.3,0.22,0.05),(-0.52,-0.38,0.795),noisy_mat('led',(0.25,0.05,0.04),0.15,30,0.6,0.05),bevel=0.004)
box('ledger2',(0.28,0.21,0.04),(-0.5,-0.37,0.84),noisy_mat('led2',(0.08,0.1,0.18),0.15,30,0.6,0.05),bevel=0.004)
box('files',(0.25,0.33,0.08),(0.55,-0.2,0.81),noisy_mat('files',(0.6,0.52,0.36),0.1,30,0.9,0.02))
# desk calendar block "24 MAY"
cal=box('cal',(0.11,0.06,0.1),(-0.2,-0.3,0.82),mat('calb',(0.04,0.04,0.04),0.5),rot=(math.radians(-15),0,0))
fnt=bpy.data.fonts.load('/home/user/fonts/Oswald.ttf')
def text(body,size,loc,rot,col,emit=0,name='t',align='CENTER'):
    tc=bpy.data.curves.new(name,'FONT'); tc.body=body; tc.font=fnt; tc.size=size; tc.align_x=align; tc.align_y='CENTER'
    o=bpy.data.objects.new(name,tc); link(o); o.location=loc; o.rotation_euler=rot
    tc.materials.append(mat(name+'m',col,0.6,emit=col if emit else None,estr=emit)); return o
cp=box('calpage',(0.095,0.004,0.085),(-0.2,-0.333,0.825),mat('calp',(0.8,0.78,0.72),0.8),rot=(math.radians(-15),0,0))
text('24',0.045,(-0.2,-0.337,0.832),(math.radians(75),0,0),(0.06,0.06,0.06),name='c24')
text('MAY',0.016,(-0.2,-0.343,0.797),(math.radians(75),0,0),(0.5,0.05,0.04),name='cmay')
# pen stand, bell
cyl('penstand',0.03,0.05,(0.15,-0.25,0.795),mat('brass',(0.6,0.42,0.18),0.3,metal=1))
cyl('pen',0.004,0.14,(0.16,-0.25,0.86),mat('penb',(0.02,0.02,0.02),0.3),rot=(0.2,0.1,0))
# phone
PH=phone((0.42,-0.6,0.77),rot_z=math.radians(-18))
# --- wall clock 11:45
clk=bpy.data.objects.new('clock',None); link(clk); clk.location=(0.9,1.39,2.35); clk.rotation_euler=(math.radians(90),0,0)
o=cyl('clkface',0.18,0.03,(0,0,0),mat('clkf',(0.78,0.75,0.68),0.6)); o.parent=clk
o=cyl('clkrim',0.195,0.04,(0,0,-0.005),panel); o.parent=clk
def hand_(nm,L,w,ang):
    h=box(nm,(w,L,0.004),(0,0,0.025),mat(nm+'m',(0.02,0.02,0.02),0.5)); h.parent=clk
    h.data.transform(__import__('mathutils').Matrix.Translation((0,L/2*0.85,0))); h.rotation_euler=(0,0,-ang)
hand_('hh',0.1,0.012,math.radians((11+45/60)*30)); hand_('mh',0.15,0.008,math.radians(45*6))
for k in range(12):
    a=math.radians(k*30); t=box(f'tick{k}',(0.008,0.025,0.003),(0.15*math.sin(a),0.15*math.cos(a),0.02),mat('tk',(0.02,0.02,0.02),0.5)); t.parent=clk; t.rotation_euler=(0,0,-a)
# wall calendar / notice board
box('notice',(0.6,0.02,0.45),(-0.8,1.38,1.85),noisy_mat('cork',(0.35,0.22,0.12),0.3,80,0.9,0.2))
for i,(x,z,c) in enumerate([(-0.95,1.95,(0.85,0.82,0.72)),(-0.7,1.8,(0.75,0.72,0.6)),(-0.85,1.72,(0.9,0.88,0.8))]):
    box(f'paper{i}',(0.14,0.004,0.18),(x,1.365,z),mat(f'pp{i}',c,0.9),rot=(0,math.radians(i*4-3),0))
# steel almirah
box('almirah',(0.9,0.5,1.9),(1.6,1.1,0.95),ph.tex_mat('steelal','blue_metal_plate',scale=1.0,tint=(0.6,0.85,0.7),value=0.7),bevel=0.01)
box('almline',(0.005,0.505,1.8),(1.6,1.1,0.95),mat('dk',(0.02,0.02,0.02),0.5))
# ceiling fan (Poly Haven CC0)
fan=ph.model('ceiling_fan',(0,-0.5,3.19),scale=1.0)
# filing drawers along the back wall (Poly Haven CC0)
ph.model('vintage_wooden_drawer_01',(-1.25,1.05,0),rot=(0,0,180),scale=0.9)
ph.model('binder_notebook',(0.45,-0.12,0.855),rot=(0,0,-75))
# chairs
def chair(loc, rz):
    c=bpy.data.objects.new('chair',None); link(c); c.location=loc; c.rotation_euler=(0,0,rz)
    for o in [box('seat',(0.48,0.46,0.05),(0,0,0.45),teak,0.01), box('back',(0.48,0.04,0.5),(0,0.22,0.75),teak,0.01)]+\
             [box('leg',(0.04,0.04,0.45),(sx*0.21,sy*0.2,0.22),teak) for sx in (-1,1) for sy in (-1,1)]:
        o.parent=c
    return c
chair((0,0.12,0),0)
chair((-0.05,-1.25,0),math.radians(180+8))
# --- Act 2: notepad with the code words (handwriting, Kalam OFL font)
if SHOT in ('N','X'):
    from PIL import Image as _I, ImageDraw as _D, ImageFont as _F
    pw,ph_=900,1200; im=_I.new('RGB',(pw,ph_),(236,230,212)); d=_D.Draw(im)
    for yy in range(140,ph_,62): d.line([(40,yy),(pw-40,yy)],fill=(150,175,200),width=2)
    d.line([(110,0),(110,ph_)],fill=(210,120,120),width=3)
    f=_F.truetype('/home/user/fonts/Kalam-Bold.ttf',92)
    d.text((130,250),'Bangladesh',font=f,fill=(30,40,110)); d.text((130,370),'ka babu',font=f,fill=(30,40,110)); d.text((150,560),'— Bar-at-Law',font=f,fill=(30,40,110))
    d.line([(130,490),(700,482)],fill=(30,40,110),width=4)
    tp='/home/user/call/scenes/tex_notepad.png'; im.save(tp)
    nm=bpy.data.materials.new('pad'); nm.use_nodes=True; nt=nm.node_tree; ti=nt.nodes.new('ShaderNodeTexImage'); ti.image=bpy.data.images.load(tp)
    nt.links.new(ti.outputs[0],nt.nodes['Principled BSDF'].inputs['Base Color']); nt.nodes['Principled BSDF'].inputs['Roughness'].default_value=0.85
    import paper as PP
    pad=PP.sheet('pad',0.15,0.2,(-0.22,-0.64,0.7785),nm,rz=-12,curl=0.0015,lift=0.006,seed=2,thick=0.0003)
    box('padback',(0.165,0.215,0.006),(-0.22,-0.64,0.774),mat('card',(0.35,0.25,0.15),0.8),rot=(0,0,math.radians(-12)))
    pen=cyl('pen',0.0045,0.13,(-0.1,-0.58,0.781),mat('penm',(0.02,0.02,0.03),0.3),rot=(0,math.radians(90),math.radians(30)))
# --- figures
on_phone = SHOT in ('E','F','G1')
WOMAN=A.get('woman',0)
if on_phone: FG.init_grip(female=bool(WOMAN))
m=FG.woman() if WOMAN else FG.malhotra()
DESK_L={'uarm.L':('aim',(0.18,-0.3,-1)),'farm.L':('aim',(-0.15,-1,0.12)),'hand.L':('aim',(-0.2,-1,-0.1))}
DESK_R={'uarm.R':('aim',(-0.2,-0.25,-1)),'farm.R':('aim',(0.18,-1,-0.03)),'hand.R':('aim',(0.2,-1,-0.1))}
EAR_R={'uarm.R':('aim',(-0.45,-0.4,-0.4)),'farm.R':('aim',(0.6,0.2,0.82)),'hand.R':('aim',(0.25,0.35,1))}
pose={**FG.ARMS_DOWN,**FG.SEATED,**DESK_L,**(EAR_R if on_phone else DESK_R),'chest':('rot',(1,0,0),-4),'neck':('rot',(1,0,0),6)}
if on_phone: pose['head']=('rot',(0,1,0),-8)
m.location=(0,0.08,0.41+0.04)
if SHOT=='X':   # Malhotra on his feet behind the desk, excusing himself
    pose={**FG.ARMS_DOWN,'uarm.R':('aim',(-0.25,-0.45,-0.85)),'farm.R':('aim',(0.1,-1,0.15)),'hand.R':('aim',(0.1,-1,0.1)),'neck':('rot',(1,0,0),4),'head':('rot',(0,0,1),-6)}
    m.location=(0.15,0.5,0.818)
bpy.context.view_layer.update()
GR=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'grip2_f.json' if A.get('woman',0) else 'grip2.json')))
if on_phone:
    pr=GR['prm']; pose['uarm.R']=('aim',tuple(pr[0:3])); pose['farm.R']=('aim',tuple(pr[3:6])); pose['hand.R']=('aim',tuple(pr[6:9]))
FG.MQ.pose(m,pose)
if on_phone:
    from mathutils import Matrix, Quaternion
    pb=m.pose.bones['hand.R']; ax=(pb.tail-pb.head).normalized()
    pb.matrix=Matrix.Translation(pb.head)@Quaternion(ax,math.radians(pr[9])).to_matrix().to_4x4()@Matrix.Translation(-pb.head)@pb.matrix
bpy.context.view_layer.update()
if DARK:
    for n in m['parts']: bpy.data.objects[n].hide_render=True
if WOMAN:   # simple dark hair in a bun, so the blurred figure reads as a woman
    hd=FG.bone_world(m,'head'); ht=FG.bone_world(m,'head',tail=True); up=(ht-hd).normalized()
    hair=mat('hair',(0.015,0.012,0.012),0.45)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.098,location=hd+up*0.075+Vector((0,0.018,0)),segments=24,ring_count=16); hc=bpy.context.object; hc.scale=(1.0,1.06,0.9); hc.data.materials.append(hair)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=0.05,location=hd+up*0.045+Vector((0,0.105,0)),segments=16,ring_count=10); hb=bpy.context.object; hb.data.materials.append(hair)
    for o_ in (hc,hb):
        for pp in o_.data.polygons: pp.use_smooth=True
show_visitor = SHOT in ('C','X')
if show_visitor:
    v=FG.visitor(); FG.MQ.pose(v,{**FG.ARMS_DOWN,**FG.SEATED,'uarm.L':('aim',(0.15,-0.2,-1)),'farm.L':('aim',(-0.05,-1,-0.2)),'uarm.R':('aim',(-0.15,-0.2,-1)),'farm.R':('aim',(0.05,-1,-0.2)),'neck':('rot',(1,0,0),5)})
    v.location=(-0.05,-1.33,0.45); v.rotation_euler=(0,0,math.radians(180+8))
    if SHOT=='X':
        FG.clear_pose(v); FG.MQ.pose(v,{**FG.ARMS_DOWN,'neck':('rot',(1,0,0),3)})
        v.location=(-0.4,-1.2,0.818); v.rotation_euler=(0,0,math.radians(180+14))
# handset placement
hs=PH['handset']
if on_phone:
    hs.parent=None
    from mathutils import Matrix
    d=Vector(GR['axis']).normalized(); mid=Vector(GR['C'])
    med=Vector((1,0,0)); med=(med-d*med.dot(d)).normalized(); zl=-med; yl=zl.cross(d)
    R=Matrix((d,yl,zl)).transposed()
    hs.location=mid; hs.rotation_mode='QUATERNION'; hs.rotation_quaternion=R.to_quaternion()
    bpy.context.view_layer.update()
if on_phone and A.get('rig_hand',0):
    # downloaded hand: "Hand Rig" by CreativeMachine (Sketchfab), CC BY 4.0, fingers wrapped by hrgrip.py
    import numpy as np
    HD=np.load('/home/user/call/assets/handrig_grip.npz')
    hv=HD['V']; hC=HD['C']; hax=HD['axis']; hn=HD['n']; ha=HD['a']; hw=HD['wrist']; HL=float(HD['L'])
    keep=((hv-hw)@ha) > -A.get('fore',0.6)*HL
    e1=hax/np.linalg.norm(hax); e2=hn-e1*(hn@e1); e2/=np.linalg.norm(e2); e3=np.cross(e1,e2)
    sc=A.get('hand_sc',0.2)
    pbh=m.pose.bones['hand.R']; pbf=m.pose.bones['farm.R']
    mhw=np.array(m.matrix_world@pbh.head); mfd=np.array((m.matrix_world.to_3x3()@(pbf.tail-pbf.head)).normalized())
    fdir=-ha/np.linalg.norm(ha)
    best=None
    for sg in (1,-1):
      for th in np.radians(np.arange(-180,180,3)):
        dd=Matrix.Rotation(th,3,d)
        f1=-sg*d; f2=dd@med; f3=f1.cross(f2)
        Rm=np.array(Matrix((f1,f2,f3)).transposed())@np.array([e1,e2,e3])
        w=np.array(mid)+sc*Rm@(hw-hC)
        off=mhw-w; t=float(np.clip(off@np.array(d),-0.04,0.04))
        err=np.linalg.norm(off-t*np.array(d))+0.04*(1-float((Rm@fdir)@(-mfd)))
        if best is None or err<best[0]: best=(err,Rm,t,th,sg)
    err,Rm,t,th,sg=best; print('RIGHAND err',err,'roll',math.degrees(th),'sign',sg,'shift',t)
    P=np.array(mid)+t*np.array(d)+sc*(hv-hC)@Rm.T
    # bend the downloaded forearm at the wrist so it runs up the sleeve along Malhotra's own forearm
    wW=np.array(mid)+t*np.array(d)+sc*Rm@(hw-hC)
    cur=Vector(Rm@fdir).normalized(); tgt=Vector(-mfd).normalized()
    q=cur.rotation_difference(tgt); RW=np.array(q.to_matrix())
    w20=np.clip(HD['W20'],0,1); along=np.clip(((hw-hv)@ha)/(0.12*HL),0,1)
    wb=np.maximum(w20,along)[:,None]
    P=P+wb*(((P-wW)@RW.T+wW)-P)
    idx=-np.ones(len(hv),int); idx[keep]=np.arange(keep.sum())
    FF=[tuple(idx[f]) for f in HD['F'] if (idx[f]>=0).all()]
    hm=bpy.data.meshes.new('righand'); hm.from_pydata([tuple(p) for p in P[keep]],[],FF); hm.update()
    for p_ in hm.polygons: p_.use_smooth=True
    ho=bpy.data.objects.new('righand',hm); link(ho); hm.materials.append(FG.MQ.SKIN)
    sm=ho.modifiers.new('soft','SMOOTH'); sm.factor=A.get('hsm',0.8); sm.iterations=A.get('hsi',15)
    body=[bpy.data.objects[n] for n in m['parts'] if 'hand.R' in bpy.data.objects[n].vertex_groups and n==m.get('body_name',m['parts'][0])]
    for b in body:
        mk=b.modifiers.new('hidehand','MASK'); mk.vertex_group='hand.R'; mk.invert_vertex_group=True; mk.threshold=A.get('mask_t',0.5)
    print('RIGHAND masked',[b.name for b in body])
cord_start=PH['root'].matrix_world @ Vector((-0.09,0.05,0.03))
bpy.context.view_layer.update()
cord_end=hs.matrix_world @ Vector((0.095,0,-0.03))
CM=gold_cord_mat()
if on_phone:
    pts=coil_points(cord_start,cord_end,mid=((cord_start+cord_end)/2+Vector((0.05,0.0,-0.2))),coil_r=0.0065,pitch=0.005)
else:
    pts=coil_points(cord_start,cord_end,sag=0.04,mid=(cord_start+Vector((-0.12,-0.12,-0.02))),coil_r=0.0065,pitch=0.005)
cord=tube('cord',pts,0.0019,CM,seg=6)
# --- lights
sun=bpy.data.lights.new('sun','SUN'); sun.energy=7.5 if not DARK else 0; sun.angle=math.radians(0.8); sun.color=(1,0.86,0.66)
so=bpy.data.objects.new('sun',sun); link(so); so.rotation_euler=(math.radians(A.get('sx',62)),0,math.radians(A.get('sz',-93)))
bounce=bpy.data.lights.new('bounce','AREA'); bounce.energy=35 if not DARK else 0; bounce.size=2.5; bounce.color=(1,0.85,0.65)
bo=bpy.data.objects.new('bounce',bounce); link(bo); bo.location=(-0.8,-0.5,0.05); bo.rotation_euler=(math.radians(180),0,0)
fill=bpy.data.lights.new('fill','AREA'); fill.energy=18 if not DARK else 0; fill.size=2; fill.color=(0.75,0.85,1.0)
fo=bpy.data.objects.new('fill',fill); link(fo); fo.location=(1.5,-2.5,2.6); aim(fo,(0,0,1))
if DARK:
    moon=bpy.data.lights.new('moon','AREA'); moon.energy=25; moon.size=1.5; moon.color=(0.45,0.6,1.0)
    mo=bpy.data.objects.new('moon',moon); link(mo); mo.location=(-2.6,-0.6,1.8); aim(mo,(0,-0.4,0.8))
    lampg=bpy.data.lights.new('glow','POINT'); lampg.energy=2.5; lampg.color=(1,0.6,0.2); lampg.shadow_soft_size=0.05
    lg=bpy.data.objects.new('glow',lampg); link(lg); lg.location=(0.35,-0.7,0.8)
# outside bright (seen through blinds)
bpy.ops.mesh.primitive_plane_add(size=6,location=(-3.5,-0.6,1.6),rotation=(0,math.radians(90),0))
op=bpy.context.object; op.data.materials.append(mat('outside',(0,0,0),1,emit=(1,0.92,0.78),estr=6 if not DARK else 0.3))
op.visible_shadow=False
EMPTY=SHOT in ('EC','EP','ER')
if EMPTY:   # epilogue: the cabin empty, late light, dust in the beam
    for nm_ in m.get('parts',[]): bpy.data.objects[nm_].hide_render=True
    m.hide_render=True
    sl=bpy.data.lights.new('latesun','SPOT'); sl.energy=A.get('beamW',9000); sl.color=(1.0,0.78,0.5); sl.spot_size=math.radians(14); sl.spot_blend=0.3; sl.shadow_soft_size=0.02
    so_=bpy.data.objects.new('latesun',sl); bpy.context.scene.collection.objects.link(so_); so_.location=(-5.5,-2.2,2.6); aim(so_,PH['root'].matrix_world.translation)
    hz=bpy.data.meshes.new('hz'); import bmesh as _bm; _b=_bm.new(); _bm.ops.create_cube(_b,size=1.0); _b.to_mesh(hz); _b.free()
    ho=bpy.data.objects.new('haze',hz); bpy.context.scene.collection.objects.link(ho); ho.scale=(6,6,3); ho.location=(0,0,1.5)
    hm=bpy.data.materials.new('hzm'); _N=hm.node_tree.nodes; _N.remove(_N['Principled BSDF']); _v=_N.new('ShaderNodeVolumePrincipled'); _v.inputs['Density'].default_value=A.get('haze',0.03)
    hm.node_tree.links.new(_v.outputs[0],_N['Material Output'].inputs['Volume']); hz.materials.append(hm)
    import random as _r; _r.seed(4); dm=mat('dust',(0,0,0),1,emit=(1,0.85,0.6),estr=A.get('dustE',8))
    pc_=PH['root'].matrix_world.translation
    for k in range(160):
        u=_r.random(); p=Vector((-5.5,-2.2,2.6)).lerp(pc_,0.55+0.45*u)+Vector((_r.gauss(0,0.12),_r.gauss(0,0.12),_r.gauss(0,0.12)))
        bpy.ops.mesh.primitive_ico_sphere_add(radius=0.0008,subdivisions=1,location=p); bpy.context.object.data.materials.append(dm)
# --- cameras per shot  (t in 0..1 over shot)
DUR={'EC':7.0,'EP':6.0,'ER':6.0,'C':8.4,'D':6.6,'E':6.7,'F':5.1,'G1':3.4,'L':8.6,'N':13.0,'X':6.3,'P':4.8}
head=FG.bone_world(m,'head')
phone_c=PH['root'].matrix_world.translation+Vector((0,0,0.07))
def cam_at(t):
    if SHOT=='C':
        a=Vector((1.05,-2.55,1.22)).lerp(Vector((0.55,-2.35,1.18)),ease(t)); tg=Vector((0.02,0.0,1.0)); return a,tg,38,2.8,(tg-a).length
    if SHOT=='D':
        a=Vector((0.95,-1.25,1.0)).lerp(Vector((0.74,-1.02,0.93)),ease(t)); tg=phone_c; return a,tg,60,2.0,(tg-a).length
    if SHOT=='E':
        a=Vector((-1.25,-1.6,1.25)).lerp(Vector((-1.0,-1.35,1.22)),ease(t)); tg=head+Vector((-0.05,-0.05,-0.08)); return a,tg,50,2.2,(tg-a).length
    if SHOT=='F':
        p=pts[int(len(pts)*0.62)]; a=p+Vector((-0.05,-0.42,0.06)).lerp(Vector((0.06,-0.3,0.05)),ease(t)); tg=p+Vector((0.03*t,0,0)); return a,tg,90,2.8,(tg-a).length
    if SHOT=='G1':
        tg=head+Vector(A.get('g1t',[-0.08,-0.05,0.0])); a=tg+Vector(A.get('g1a',[-0.52,-0.52,0.0])).lerp(Vector(A.get('g1b',[-0.45,-0.45,0.0])),ease(t)); return a,tg,A.get('g1lens',45),2.8,(tg-a).length
    if SHOT=='N':
        pc=Vector((-0.22,-0.64,0.78)); a=pc+Vector((0.05,-0.42,0.42)).lerp(Vector((0.02,-0.3,0.3)),ease(t)); return a,pc,50,2.4,(pc-a).length
    if SHOT=='P':   # the line goes dead: phone back on its cradle, the gold cord fades
        a=Vector((0.85,-1.15,1.02)).lerp(Vector((0.7,-0.98,0.96)),ease(t)); tg=phone_c; return a,tg,55,2.2,(tg-a).length
    if SHOT=='X':
        a=Vector((1.3,-2.75,1.5)).lerp(Vector((1.0,-2.55,1.45)),ease(t)); tg=Vector((-0.1,-0.5,1.2)); return a,tg,30,4,(tg-a).length
    if SHOT=='EC':
        a=Vector((1.35,-2.7,1.55)).lerp(Vector((1.1,-2.35,1.5)),ease(t)); tg=Vector((-0.1,0.1,0.95)); return a,tg,30,4,(tg-a).length
    if SHOT=='EP':
        a=phone_c+Vector((0.6,-0.75,0.22)).lerp(Vector((0.5,-0.62,0.18)),ease(t)); tg=phone_c; return a,tg,50,2.0,(tg-a).length
    if SHOT=='ER':
        a=phone_c+Vector((0.32,-0.4,0.12)).lerp(Vector((0.2,-0.25,0.08)),ease(t)); tg=phone_c+Vector((0,0,0.03)); return a,tg,60,2.0,(tg-a).length
    if SHOT=='L':
        a=Vector((0.15,-1.95,1.25)).lerp(Vector((0.3,-1.45,1.08)),ease(t)); tg=phone_c; return a,tg,45,2.4,(tg-a).length
cam=camera((0,-2,1.2),(0,0,1),lens=40,fstop=2.8,focus=2)
if EMPTY:
    for o in bpy.data.objects:
        if o.type=='MESH' and any(ms and ms.name.startswith('hair') for ms in o.data.materials): o.hide_render=True
bn=CM.node_tree.nodes
FPS=24; N=int(A.get('dur',DUR[SHOT])*FPS)
frames=FR if FR is not None else list(range(N))
os.makedirs(OUT,exist_ok=True)
hs_rest=hs.rotation_euler.copy() if not on_phone else None
for f in frames:
    t=f/max(1,N-1); tsec=f/FPS
    a,tg,lens,fs,fd=cam_at(t); cam.location=a; aim(cam,tg); cam.data.lens=lens; cam.data.dof.aperture_fstop=fs; cam.data.dof.focus_distance=fd
    # fan turns slowly
    fan.rotation_euler=(0,0,tsec*2.2)
    # ringing jiggle (UK style double ring)
    if SHOT=='D':
        cyc=tsec%3.0; ring=(cyc<0.4) or (0.6<cyc<1.0)
        j=0.035*math.sin(tsec*95) if ring else 0
        hs.rotation_euler=(j*0.5,j,0); hs.location=(0,0.075,PH['H']+0.05+abs(j)*0.08)
    # gold pulse
    if SHOT in ('E','F','G1'):
        st={'E':3.8,'F':0.0,'G1':0.0}[SHOT]
        g=ease((tsec-st)/1.2)*(5 if SHOT!='G1' else 5+10*ease((tsec-1.4)/0.6))
        bn['glow'].outputs[0].default_value=g; bn['phase'].outputs[0].default_value=tsec*0.35
        bn['base'].outputs[0].default_value=(0.3 if SHOT=='G1' else 0.0)*ease(tsec/1)
    if SHOT=='P':
        bn['glow'].outputs[0].default_value=6*(1-ease((tsec-0.6)/1.6)); bn['phase'].outputs[0].default_value=tsec*0.3
        bn['base'].outputs[0].default_value=0.6*(1-ease((tsec-0.6)/1.8))
    if SHOT=='L':
        bn['glow'].outputs[0].default_value=6*(1-ease(t*1.3)); bn['phase'].outputs[0].default_value=tsec*0.2
        bn['base'].outputs[0].default_value=0.6*(1-ease(t*1.1))
    s.render.filepath=f'{OUT}/{f:04d}.png'
    bpy.ops.render.render(write_still=True); print('frame',f,flush=True)
