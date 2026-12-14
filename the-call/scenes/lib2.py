import bpy, sys, os, math, random
sys.path.insert(0, os.path.dirname(__file__))
from common import *
from props import *
from mathutils import Vector
import figures as FG
import ph
A={}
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
DUR={'B':4.1,'I':5.4,'H':9.1,'J':4.1,'K1':3.0,'K2':4.1,'K3':7.6,'K4':7.0,'K5':4.7,'BC':7.6,'CC':8.6,'VS':4.4}
def white_stripes(nm):
    # Rajiv: Nagarwala in all white, black parallel lines on the shirt
    co=bpy.data.objects[nm+'_male_casualsuit03']; mt=co.data.materials[0]; nt=mt.node_tree; N=nt.nodes; Lk=nt.links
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

def make_car(night=True, occ=None, paint=None, roofsign=False):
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
    for x in ((-A.get('hlx',0.68),A.get('hlx',0.68)) if night else ()):
        d=cyl('hl',0.115,0.03,(x,A.get('hly',-2.1),A.get('hlz',0.78)),mat('hlm3',(0,0,0),1,emit=(1,0.93,0.78),estr=80 if night else 0.5),rot=(math.radians(90),0,0)); d.parent=car
        sp=bpy.data.lights.new('spot','SPOT'); sp.energy=A.get('headW',9000) if night else 0; sp.spot_size=math.radians(55); sp.spot_blend=0.6; sp.color=(1,0.93,0.8); sp.shadow_soft_size=0.05
        so=bpy.data.objects.new('spot',sp); link(so); so.parent=car; so.location=(x,A.get('hly',-2.1)-0.07,A.get('hlz',0.78)); so.rotation_euler=(math.radians(93),0,0)
    for x in ((-0.6,0.6) if night else ()):
        d=cyl('tl',0.06,0.02,(x,2.3,0.8),mat('tlm',(0,0,0),1,emit=(1,0.1,0.05),estr=10 if night else 0.3),rot=(math.radians(90),0,0)); d.parent=car
    # people inside, lit by a dim cabin light (driver on the right, as in Indian cars)
    pm=noisy_mat('occ',(0.05,0.04,0.035),0.2,20,0.6,0.1); hm=mat('occh',(0.09,0.06,0.045),0.5)
    for (x,y) in occ:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.095,location=(x,y,1.27),segments=16,ring_count=10); hd=bpy.context.object; hd.scale=(0.9,1.0,1.12); hd.data.materials.append(hm); hd.parent=car
        for pp in hd.data.polygons: pp.use_smooth=True
        cyl('neck',0.045,0.12,(x,y,1.13),hm,verts=10).parent=car
        sh=box('shoulder',(0.44,0.24,0.32),(x,y+0.02,0.98),pm,bevel=0.06); sh.parent=car
    il=bpy.data.lights.new('cabin','POINT'); il.energy=A.get('cabW',14) if night else 0; il.color=(1.0,0.72,0.42); il.shadow_soft_size=0.15
    io=bpy.data.objects.new('cabin',il); link(io); io.parent=car; io.location=A.get('cabL',(0,-0.4,1.42))
    if paint is not None:   # tint the body paint (multiply after the paint texture)
        for o in imp:
            if o.type!='MESH': continue
            for mm in o.data.materials:
                if not mm or not mm.name.startswith('blinn1'): continue
                nt=mm.node_tree; bb=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]
                if not bb.inputs['Base Color'].links: continue
                src=bb.inputs['Base Color'].links[0].from_socket
                mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1.0
                nt.links.new(src,mx.inputs[6]); mx.inputs[7].default_value=(*paint,1); nt.links.new(mx.outputs[2],bb.inputs['Base Color'])
    if roofsign:
        rs=box('roofsign',(0.55,0.22,0.2),(0,0.3,1.62),mat('taxiy',(0.85,0.6,0.02),0.4),bevel=0.02); rs.parent=car
        tx=text3d('TAXI',0.12,(0,0.18,1.63),(math.radians(90),0,0),mat('taxit',(0.02,0.02,0.02),0.5),extrude=0.005,name='taxitxt'); tx.parent=car
    return car


def prisoner(name):
    """Indian jail dress (Rajiv): collarless pullover top with no buttons, white with black lines, plain white pyjama"""
    import figures as FG
    arm=FG.dress(name,[('male_casualsuit02','male_casualsuit02.mhclo',None,0.85,0.25,None),('shoes03','shoes03.mhclo',None,0.4)])
    co=bpy.data.objects[name+'_male_casualsuit02']; mt=co.data.materials[0]; nt=mt.node_tree; N=nt.nodes; Lk=nt.links
    bsdf=N['Principled BSDF']
    uv=N.new('ShaderNodeUVMap'); sp=N.new('ShaderNodeSeparateXYZ'); Lk.new(uv.outputs[0],sp.inputs[0])
    # shirt = top band of the UV sheet or the sleeve column
    gv=N.new('ShaderNodeMath'); gv.operation='GREATER_THAN'; gv.inputs[1].default_value=0.59; Lk.new(sp.outputs[1],gv.inputs[0])
    gu=N.new('ShaderNodeMath'); gu.operation='GREATER_THAN'; gu.inputs[1].default_value=0.715; Lk.new(sp.outputs[0],gu.inputs[0])
    gu.inputs[1].default_value=0.735
    lv=N.new('ShaderNodeMath'); lv.operation='LESS_THAN'; lv.inputs[1].default_value=0.40; Lk.new(sp.outputs[1],lv.inputs[0])
    sl=N.new('ShaderNodeMath'); sl.operation='MULTIPLY'; Lk.new(gu.outputs[0],sl.inputs[0]); Lk.new(lv.outputs[0],sl.inputs[1])
    sh=N.new('ShaderNodeMath'); sh.operation='MAXIMUM'; Lk.new(gv.outputs[0],sh.inputs[0]); Lk.new(sl.outputs[0],sh.inputs[1])
    # thin black vertical lines
    fu=N.new('ShaderNodeMath'); fu.operation='MULTIPLY'; fu.inputs[1].default_value=46.0; Lk.new(sp.outputs[0],fu.inputs[0])
    fr=N.new('ShaderNodeMath'); fr.operation='FRACT'; Lk.new(fu.outputs[0],fr.inputs[0])
    ln=N.new('ShaderNodeMapRange'); ln.inputs['From Min'].default_value=0.10; ln.inputs['From Max'].default_value=0.16
    ln.inputs['To Min'].default_value=0.03; ln.inputs['To Max'].default_value=0.80; Lk.new(fr.outputs[0],ln.inputs['Value'])
    # cotton grain so the white isn't flat
    nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=180.0; Lk.new(uv.outputs[0],nz.inputs['Vector'])
    nr=N.new('ShaderNodeMapRange'); nr.inputs['To Min'].default_value=0.93; nr.inputs['To Max'].default_value=1.0; Lk.new(nz.outputs[0],nr.inputs['Value'])
    sw=N.new('ShaderNodeMath'); sw.operation='MULTIPLY'; Lk.new(ln.outputs[0],sw.inputs[0]); Lk.new(nr.outputs[0],sw.inputs[1])
    pw=N.new('ShaderNodeMath'); pw.operation='MULTIPLY'; pw.inputs[0].default_value=0.76; Lk.new(nr.outputs[0],pw.inputs[1])
    mx=N.new('ShaderNodeMix'); mx.data_type='FLOAT'; Lk.new(sh.outputs[0],mx.inputs[0]); Lk.new(pw.outputs[0],mx.inputs[2]); Lk.new(sw.outputs[0],mx.inputs[3])
    cm=N.new('ShaderNodeCombineColor')
    for k,f in enumerate((1.0,0.985,0.95)):
        t=N.new('ShaderNodeMath'); t.operation='MULTIPLY'; t.inputs[1].default_value=f; Lk.new(mx.outputs[0],t.inputs[0]); Lk.new(t.outputs[0],cm.inputs[k])
    Lk.new(cm.outputs[0],bsdf.inputs['Base Color']); bsdf.inputs['Roughness'].default_value=0.9
    return arm

def police(name, cap=True, belt=True):
    """1971 Delhi Police: khaki shirt with shoulder straps, khaki trousers, brown leather belt, peaked cap"""
    import figures as FG, bmesh
    arm=FG.dress(name,[('male_casualsuit01','male_casualsuit01.mhclo',(0.66,0.56,0.36),0.85,0.25,(0.5,1.0,2.2),None,None,None),('shoes02','shoes02.mhclo',None,0.4)])
    co=bpy.data.objects[name+'_male_casualsuit01']; mt=co.data.materials[0]; nt=mt.node_tree; N=nt.nodes; Lk=nt.links
    bsdf=N['Principled BSDF']; shirt=bsdf.inputs['Base Color'].links[0].from_socket
    ti=[x for x in N if x.type=='TEX_IMAGE' and 'normal' not in x.image.name.lower()][0]
    uv=N.new('ShaderNodeUVMap'); sp=N.new('ShaderNodeSeparateXYZ'); Lk.new(uv.outputs[0],sp.inputs[0])
    a=N.new('ShaderNodeMath'); a.operation='GREATER_THAN'; a.inputs[1].default_value=0.355; Lk.new(sp.outputs[0],a.inputs[0])
    b=N.new('ShaderNodeMath'); b.operation='LESS_THAN'; b.inputs[1].default_value=0.715; Lk.new(sp.outputs[0],b.inputs[0])
    m=N.new('ShaderNodeMath'); m.operation='MULTIPLY'; Lk.new(a.outputs[0],m.inputs[0]); Lk.new(b.outputs[0],m.inputs[1])
    bw=N.new('ShaderNodeRGBToBW'); Lk.new(ti.outputs['Color'],bw.inputs[0])
    t=N.new('ShaderNodeMapRange'); t.inputs['From Min'].default_value=0.02; t.inputs['From Max'].default_value=0.045; t.inputs['To Min'].default_value=0.12; Lk.new(bw.outputs[0],t.inputs['Value'])
    nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=220.0; Lk.new(uv.outputs[0],nz.inputs['Vector'])
    nr=N.new('ShaderNodeMapRange'); nr.inputs['To Min'].default_value=0.9; Lk.new(nz.outputs[0],nr.inputs['Value'])
    g=N.new('ShaderNodeMath'); g.operation='MULTIPLY'; Lk.new(t.outputs[0],g.inputs[0]); Lk.new(nr.outputs[0],g.inputs[1])
    kc=N.new('ShaderNodeMix'); kc.data_type='RGBA'; kc.blend_type='MULTIPLY'; kc.inputs[0].default_value=1.0; kc.inputs[6].default_value=(0.30,0.235,0.125,1); Lk.new(g.outputs[0],kc.inputs[7])
    mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; Lk.new(m.outputs[0],mx.inputs[0]); Lk.new(shirt,mx.inputs[6]); Lk.new(kc.outputs[2],mx.inputs[7])
    Lk.new(mx.outputs[2],bsdf.inputs['Base Color'])
    for nm_ in [x for x in N if x.type in ('NORMAL_MAP','BUMP')]:   # denim grain off the trousers
        key='Strength'
        if nm_.inputs[key].links: continue
        st=N.new('ShaderNodeMapRange'); st.inputs['To Min'].default_value=nm_.inputs[key].default_value; st.inputs['To Max'].default_value=nm_.inputs[key].default_value*0.15
        Lk.new(m.outputs[0],st.inputs['Value']); Lk.new(st.outputs[0],nm_.inputs[key])
    return arm

def _mat(nm,col,rough=0.6,metal=0.0):
    m=bpy.data.materials.get(nm)
    if m: return m
    m=bpy.data.materials.new(nm); b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; return m

def police_kit(arm, cap=True, belt=True, straps=False):
    """call AFTER posing + placing: peaked cap on the head, leather belt with brass buckle, shoulder straps"""
    import bmesh
    from mathutils import Matrix, Vector
    def Diag(v): return Matrix.Diagonal(Vector(v))
    bpy.context.view_layer.update()
    sc=bpy.context.scene.collection
    def obj(nm,me,mat):
        o=bpy.data.objects.new(arm.name+'_'+nm,me); sc.objects.link(o); me.materials.append(mat); return o
    def parent_keep(o,bn):
        mw=o.matrix_world.copy(); o.parent=arm; o.parent_type='BONE'; o.parent_bone=bn; bpy.context.view_layer.update(); o.matrix_world=mw
    MW=arm.matrix_world; rz=arm.rotation_euler[2]
    Rz=Matrix.Rotation(rz,4,'Z')
    # body points from the evaluated skin + clothes
    dg=bpy.context.evaluated_depsgraph_get()
    pts=[]
    for pn in arm.get('parts',[]):
        ob=bpy.data.objects.get(pn)
        if not ob or ob.type!='MESH': continue
        ev=ob.evaluated_get(dg); me=ev.to_mesh()
        pts+=[ev.matrix_world@v.co for v in me.vertices]; ev.to_mesh_clear()
    inv=Rz.inverted(); loc=MW.translation
    L=[inv@(p-loc) for p in pts]   # figure frame: facing -y
    made=[]
    pb=arm.pose.bones
    if cap:
        hb=pb['head']; h0=MW@hb.head; h1=MW@hb.tail; up=(h1-h0).normalized()
        hp=[p for p in pts if (p-h0).dot(up)>0.02 and ((p-h0)-up*(p-h0).dot(up)).length<0.13]
        top=max(hp,key=lambda p:(p-h0).dot(up)) if hp else h1
        ht=(top-h0).dot(up)
        root=bpy.data.objects.new(arm.name+'_capr',None); sc.objects.link(root)
        # peaked cap crown: straight band, then flaring to a wide top that rises at the front (saddle)
        me=bpy.data.meshes.new('cap'); b=bmesh.new(); SEG=40; rings=[]
        prof=[(-0.06,1.0,0.0),(-0.022,1.0,0.0),(0.004,1.12,0.006),(0.026,1.33,0.018),(0.034,1.35,0.022),(0.038,1.25,0.023),(0.041,0.8,0.022),(0.042,0.0,0.02)]
        for z,k,fr in prof:
            ring=[]
            for j in range(SEG):
                a=2*math.pi*j/SEG; x=math.sin(a); y=-math.cos(a)   # j=0 is the front (-y)
                front=max(0.0,-y)
                ring.append(b.verts.new((0.1*k*x,0.11*k*y,z+fr*front**1.5)))
            rings.append(ring)
        for r0,r1 in zip(rings,rings[1:]):
            for j in range(SEG): b.faces.new((r0[j],r0[(j+1)%SEG],r1[(j+1)%SEG],r1[j]))
        bmesh.ops.remove_doubles(b,verts=b.verts,dist=1e-5); bmesh.ops.recalc_face_normals(b,faces=b.faces)
        b.to_mesh(me); b.free()
        cr=obj('cap',me,_mat('cap_khaki3',(0.15,0.11,0.055),0.85)); cr.parent=root
        for p_ in me.polygons: p_.use_smooth=True
        b=bmesh.new(); bmesh.ops.create_cone(b,cap_ends=False,segments=32,radius1=0.099,radius2=0.1,depth=0.034); b.to_mesh(me:=bpy.data.meshes.new('band')); b.free()
        for p_ in me.polygons: p_.use_smooth=True
        bd=obj('band',me,_mat("cap_band2",(0.012,0.014,0.035),0.5)); bd.parent=root; bd.location=(0,0.0,-0.042); bd.scale=(1.012,1.11,1)
        b=bmesh.new(); bmesh.ops.create_circle(b,cap_ends=True,segments=32,radius=0.095); b.to_mesh(me:=bpy.data.meshes.new('peak')); b.free()
        pk=obj('peak',me,_mat('cap_peak',(0.01,0.01,0.01),0.2)); pk.parent=root; pk.location=(0,-0.075,-0.058); pk.rotation_euler=(math.radians(22),0,0); pk.scale=(1.05,0.85,1)
        pk.modifiers.new('s','SOLIDIFY').thickness=0.004
        b=bmesh.new(); bmesh.ops.create_circle(b,cap_ends=True,segments=14,radius=0.012); b.to_mesh(me:=bpy.data.meshes.new('cb')); b.free()
        cb=obj('capbadge',me,_mat('brass',(0.8,0.58,0.22),0.3,1.0)); cb.parent=root; cb.location=(0,-0.116,-0.005); cb.rotation_euler=(math.radians(84),0,0)
        cb.modifiers.new('s','SOLIDIFY').thickness=0.003
        z=up; fw=Rz@Vector((0,-1,0)); x=(-fw).cross(z).normalized(); y=z.cross(x).normalized()
        R=Matrix((x,y,z)).transposed().to_4x4()
        sl=[p for p in hp if abs((p-h0).dot(up)-(ht-0.06))<0.008]   # head slice at band height: fit the cap to it
        Ri=R.to_3x3().inverted(); base=h0+up*(ht-0.06)
        if sl:
            lp=[Ri@(p-base) for p in sl]
            xs_=[q.x for q in lp]; ys_=[q.y for q in lp]
            cx_=(max(xs_)+min(xs_))/2; cy_=(max(ys_)+min(ys_))/2
            rx_=(max(xs_)-min(xs_))/2+0.007; ry_=(max(ys_)-min(ys_))/2+0.007
        else: cx_=cy_=0.0; rx_=0.08; ry_=0.1
        cen=base+R.to_3x3()@Vector((cx_,cy_,0))
        cr.scale=(rx_/0.1,ry_/0.11,1); bd.scale=(rx_/0.099*1.025,ry_/0.099*1.025,1)
        pk.location=(0,-ry_+0.004,-0.056); pk.scale=(rx_/0.095*0.92,0.7,1); pk.rotation_euler=(math.radians(32),0,0); cb.location=(0,-ry_*1.1-0.002,-0.008)
        root.matrix_world=Matrix.Translation(cen+up*0.042)@R@Matrix.Rotation(math.radians(4),4,'X')
        bpy.context.view_layer.update(); parent_keep(root,'head'); made.append(root)
    if belt:
        hz=(MW@pb['hips'].head).z; z0=hz+0.03-loc.z
        band=[p for p in L if abs(p.z-z0)<0.012 and abs(p.x)<0.19]
        if band:
            xs=[p.x for p in band]; ys=[p.y for p in band]
            cx=(max(xs)+min(xs))/2; cy=(max(ys)+min(ys))/2; rx=(max(xs)-min(xs))/2+0.006; ry=(max(ys)-min(ys))/2+0.006
            b=bmesh.new(); bmesh.ops.create_cone(b,cap_ends=False,segments=40,radius1=1,radius2=1,depth=0.042); b.to_mesh(me:=bpy.data.meshes.new('belt')); b.free()
            bt=obj('belt',me,_mat('belt_leather',(0.055,0.028,0.014),0.4)); bt.scale=(rx,ry,1); bt.modifiers.new('s','SOLIDIFY').thickness=0.004
            bt.matrix_world=Matrix.Translation(loc)@Rz@Matrix.Translation((cx,cy,z0))@Diag((rx,ry,1,1))
            b=bmesh.new(); bmesh.ops.create_cube(b,size=1); b.to_mesh(me:=bpy.data.meshes.new('buckle')); b.free()
            bk=obj('buckle',me,_mat('brass',(0.8,0.58,0.22),0.3,1.0))
            bk.matrix_world=Matrix.Translation(loc)@Rz@Matrix.Translation((cx,cy-ry-0.004,z0))@Diag((0.055,0.008,0.045,1))
            bpy.context.view_layer.update(); parent_keep(bt,'hips'); parent_keep(bk,'hips'); made+=[bt,bk]
    if straps:
        for X in 'LR':
            c=pb['clav.'+X]; a0=MW@c.head; a1=MW@c.tail
            sh=[p for p in pts if (p-a1).length<0.09]
            topz=max(p.z for p in sh) if sh else a1.z+0.05
            mid=a0.lerp(a1,0.62); d=(a1-a0); d.z=0; d.normalize()
            b=bmesh.new(); bmesh.ops.create_cube(b,size=1); b.to_mesh(me:=bpy.data.meshes.new('strap')); b.free()
            st=obj('strap'+X,me,_mat('strap_khaki',(0.36,0.29,0.16),0.8))
            side=Vector((d.y,-d.x,0)); R=Matrix((d,side,Vector((0,0,1)))).transposed().to_4x4()
            st.matrix_world=Matrix.Translation((mid.x,mid.y,topz+0.002))@R@Diag((0.13,0.05,0.008,1))
            bv=st.modifiers.new('b','BEVEL'); bv.width=0.15; bv.segments=2
            b=bmesh.new(); bmesh.ops.create_uvsphere(b,u_segments=10,v_segments=6,radius=0.5); b.to_mesh(me:=bpy.data.meshes.new('btn')); b.free()
            bn=obj('stbtn'+X,me,_mat('brass',(0.8,0.58,0.22),0.3,1.0))
            bn.matrix_world=Matrix.Translation(a0.lerp(a1,0.38)+Vector((0,0,topz-a1.z+0.011)))@Diag((0.014,0.014,0.008,1))
            # chevron / IPS-style shoulder letters: brass bar near the arm end
            b=bmesh.new(); bmesh.ops.create_cube(b,size=1); b.to_mesh(me:=bpy.data.meshes.new('bar')); b.free()
            br=obj('stbar'+X,me,_mat('brass',(0.8,0.58,0.22),0.3,1.0))
            br.matrix_world=Matrix.Translation(a0.lerp(a1,0.86)+Vector((0,0,topz-a1.z+0.011)))@R@Diag((0.008,0.036,0.004,1))
            bpy.context.view_layer.update()
            for o in (st,bn,br): parent_keep(o,'clav.'+X)
            made+=[st,bn,br]
    return made

def instancer(asset, key=None):
    """one hidden copy of a Poly Haven model, placed many times as cheap instances"""
    import ph
    key=key or asset+'_col'
    tc=bpy.data.collections.get(key)
    if tc is None:
        tpl=ph.model(asset,(0,0,0))
        tc=bpy.data.collections.new(key); bpy.context.scene.collection.children.link(tc)
        for o in [tpl]+list(tpl.children_recursive):
            for c in list(o.users_collection): c.objects.unlink(o)
            tc.objects.link(o)
        bpy.context.view_layer.layer_collection.children[key].exclude=True
    def put(loc,rz=0.0,s=1.0):
        e=bpy.data.objects.new(key+'_i',None); e.instance_type='COLLECTION'; e.instance_collection=tc
        bpy.context.scene.collection.objects.link(e); e.location=loc; e.rotation_euler=(0,0,rz); e.scale=(s,s,s); return e
    return put
