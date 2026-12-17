"""The Raid helpers on top of The Call's studio (common, ph, figures)."""
import bpy, sys, os, math, glob, random
sys.path.insert(0,'/home/user/call/scenes')
from common import *
from mathutils import Vector, Matrix
import figures as FG, ph, bmesh
SF='/home/user/raid/assets/sf'
def link(o): bpy.context.scene.collection.objects.link(o)
def bbox_objs(objs):
    pts=[o.matrix_world@Vector(c) for o in objs if o.type=='MESH' for c in o.bound_box]
    return Vector([min(p[i] for p in pts) for i in range(3)]),Vector([max(p[i] for p in pts) for i in range(3)])
_CACHE={}
def _brown(objs, col=(0.30,0.16,0.07)):
    for o in objs:
        if o.type!='MESH': continue
        for m in o.data.materials:
            if not m or m.get('brown'): continue
            nt=m.node_tree; b=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]
            if b.inputs['Base Color'].links:
                src=b.inputs['Base Color'].links[0].from_socket
                bw=nt.nodes.new('ShaderNodeRGBToBW'); nt.links.new(src,bw.inputs[0])
                mr=nt.nodes.new('ShaderNodeMapRange'); mr.inputs['From Max'].default_value=0.25; mr.inputs['To Min'].default_value=0.55; nt.links.new(bw.outputs[0],mr.inputs['Value'])
                mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1; mx.inputs[6].default_value=(*col,1)
                cc=nt.nodes.new('ShaderNodeCombineColor'); [nt.links.new(mr.outputs[0],cc.inputs[k]) for k in range(3)]; nt.links.new(cc.outputs[0],mx.inputs[7])
                nt.links.new(mx.outputs[2],b.inputs['Base Color'])
            else: b.inputs['Base Color'].default_value=(*col,1)
            m['brown']=1
def sf_model(name, loc=(0,0,0), rz=0.0, length=None, height=None, width=None, axis=None, tilt=(0,0)):
    """import a Sketchfab model (gltf folder or .glb), scale to a target size, sit it on loc (bottom centre), rotate rz deg."""
    f=os.path.join(SF,name,'scene.gltf') if os.path.isdir(os.path.join(SF,name)) else os.path.join(SF,name+'.glb')
    before=set(bpy.data.objects)
    if name in _CACHE:   # duplicate meshes (linked data) instead of re-importing
        src=_CACHE[name]; new=[]
        mp={}
        for o in src:
            c=o.copy(); link(c); mp[o]=c; new.append(c)
        for o in src:
            if o.parent in mp: mp[o].parent=mp[o.parent]
        roots=[mp[o] for o in src if o.parent not in mp]
    else:
        bpy.ops.import_scene.gltf(filepath=f)
        new=[o for o in bpy.data.objects if o not in before]
        _CACHE[name]=new
        if name.startswith('briefcase_classic'): _brown(new)
        roots=[o for o in new if o.parent is None]
    e=bpy.data.objects.new(name,None); link(e)
    for o in roots: o.parent=e
    bpy.context.view_layer.update()
    lo,hi=bbox_objs(new); sz=hi-lo
    if length: k=length/max(sz.x,sz.y)
    elif height: k=height/sz.z
    elif width: k=width/min(sz.x,sz.y)
    else: k=1.0
    e.scale=(k,k,k); bpy.context.view_layer.update(); lo,hi=bbox_objs(new)
    off=Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z))
    for o in roots: o.location-= off/k if False else Vector((0,0,0))
    # move pivot: shift children so bottom centre sits at origin
    for o in roots: o.matrix_world=Matrix.Translation(-off)@o.matrix_world
    bpy.context.view_layer.update()
    e.rotation_euler=(math.radians(tilt[0]),math.radians(tilt[1]),math.radians(rz)); e.location=loc
    bpy.context.view_layer.update()
    e['parts']=[o.name for o in new]
    return e
# --- people: featureless matte-white mannequins (blueprint), real 1980s clothes
def white_skin():
    FG.MQ.REAL_HEAD=False
    FG.init()
    if not FG.MQ.SKIN or FG.MQ.SKIN.name!='mq_white':
        FG.MQ.SKIN=FG.MQ._mat('mq_white',(0.80,0.79,0.77),rough=0.62)
    return FG.MQ.SKIN
def recolor(obj, top, bottom, split=(0.355,0.715), contrast=1.0, rough=0.8):
    """replace garment colour: top = shirt colour (UV x inside split), bottom = trousers; keeps fabric shading"""
    m=obj.data.materials[0]; nt=m.node_tree; N=nt.nodes; L=nt.links; b=N['Principled BSDF']
    ti=[x for x in N if x.type=='TEX_IMAGE' and 'normal' not in x.image.name.lower()][0]
    bw=N.new('ShaderNodeRGBToBW'); L.new(ti.outputs['Color'],bw.inputs[0])
    sh=N.new('ShaderNodeMapRange'); sh.inputs['From Min'].default_value=0.0; sh.inputs['From Max'].default_value=0.5; sh.inputs['To Min'].default_value=0.78; sh.inputs['To Max'].default_value=1.02; L.new(bw.outputs[0],sh.inputs['Value'])
    uv=N.new('ShaderNodeUVMap'); sp=N.new('ShaderNodeSeparateXYZ'); L.new(uv.outputs[0],sp.inputs[0])
    a=N.new('ShaderNodeMath'); a.operation='GREATER_THAN'; a.inputs[1].default_value=split[0]; L.new(sp.outputs[0],a.inputs[0])
    c=N.new('ShaderNodeMath'); c.operation='LESS_THAN'; c.inputs[1].default_value=split[1]; L.new(sp.outputs[0],c.inputs[0])
    mk=N.new('ShaderNodeMath'); mk.operation='MULTIPLY'; L.new(a.outputs[0],mk.inputs[0]); L.new(c.outputs[0],mk.inputs[1])
    mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; L.new(mk.outputs[0],mx.inputs[0]); mx.inputs[6].default_value=(*top,1); mx.inputs[7].default_value=(*bottom,1)
    ml=N.new('ShaderNodeMix'); ml.data_type='RGBA'; ml.blend_type='MULTIPLY'; ml.inputs[0].default_value=1.0
    L.new(mx.outputs[2],ml.inputs[6]); cc=N.new('ShaderNodeCombineColor'); [L.new(sh.outputs[0],cc.inputs[k]) for k in range(3)]; L.new(cc.outputs[0],ml.inputs[7])
    L.new(ml.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough
    return m
SHOES=[('shoes01','shoes01.mhclo',None,0.35)]
def person(name, kind='shirt', top=(0.85,0.85,0.83), bottom=(0.16,0.15,0.14), shoes='shoes01'):
    """kind: shirt (button-down + trousers), safari (jacket with patch pockets, matching trousers), saree-ish (female elegant)"""
    white_skin()
    sh=[(shoes,shoes+'.mhclo',(0.09,0.055,0.035),0.35)]
    if kind=='shirt':
        a=FG.dress(name,[('male_casualsuit01','male_casualsuit01.mhclo',None,0.8)]+sh); recolor(bpy.data.objects[name+'_male_casualsuit01'],top,bottom)
    elif kind=='safari':
        a=FG.dress(name,[('male_casualsuit05','male_casualsuit05.mhclo',None,0.8)]+sh); recolor(bpy.data.objects[name+'_male_casualsuit05'],bottom,top,split=(0.0,1.0))
    elif kind=='dress':
        a=FG.dress(name,[('female_elegantsuit01','female_elegantsuit01.mhclo',None,0.8)]+sh); recolor(bpy.data.objects[name+'_female_elegantsuit01'],top,top,split=(0,1))
    return a
def walk_pose(phase=0.0, case_hand=None, k=1.0):
    """simple walk cycle pose; phase 0..1. front = -Y. case_hand 'R'/'L' keeps that arm straight down"""
    s=math.sin(phase*2*math.pi)*k; c=math.cos(phase*2*math.pi)*k
    P=dict(FG.ARMS_DOWN)
    P['thigh.L']=('aim',(0.05, -0.42*s,-1)); P['thigh.R']=('aim',(-0.05, 0.42*s,-1))
    P['shin.L']=('aim',(0.03, 0.25*max(0,-s)+0.08, -1)); P['shin.R']=('aim',(-0.03, 0.25*max(0,s)+0.08,-1))
    P['uarm.L']=('aim',(0.16, 0.3*s,-1)); P['farm.L']=('aim',(0.07,-0.15+0.35*s,-1))
    P['uarm.R']=('aim',(-0.16,-0.3*s,-1)); P['farm.R']=('aim',(-0.07,-0.15-0.35*s,-1))
    if case_hand=='R': P['uarm.R']=('aim',(-0.13,-0.05,-1)); P['farm.R']=('aim',(-0.05,-0.05,-1)); P['hand.R']=('aim',(-0.03,0,-1))
    if case_hand=='L': P['uarm.L']=('aim',(0.13,-0.05,-1)); P['farm.L']=('aim',(0.05,-0.05,-1)); P['hand.L']=('aim',(0.03,0,-1))
    return P
FOOT=0.818   # armature origin sits this far above the soles
def place(arm, loc, rz, pose=None):
    if pose: FG.MQ.pose(arm,pose)
    arm.location=(loc[0],loc[1],loc[2]+FOOT); arm.rotation_euler=(0,0,math.radians(rz))
    o=bpy.context.object
    if o and o.mode!='OBJECT': bpy.ops.object.mode_set(mode='OBJECT')
    bpy.context.view_layer.update(); return arm
def hand_pos(arm, side='R'):
    pb=arm.pose.bones['hand.'+side]; return arm.matrix_world@pb.tail
def carry(arm, model='briefcase_classic', side='R', size=0.44):
    """briefcase hanging from the hand (handle at palm)"""
    h=hand_pos(arm,side)
    e=sf_model(model,(0,0,0),length=size)
    lo,hi=bbox_objs([bpy.data.objects[n] for n in e['parts']])
    e.location=(h.x,h.y,h.z-(hi.z-lo.z)-0.0); e.rotation_euler=(0,0,arm.rotation_euler.z+math.radians(0))
    bpy.context.view_layer.update(); return e
def head_frame(arm):
    """posed egg-head centre and its world matrix (egg radii x .085, y .099, z .116; face toward local -y)"""
    pb=arm.pose.bones['head']
    hc=FG.MQ.J['head']+Vector((0,-0.012,0.045))
    M=arm.matrix_world@pb.matrix@pb.bone.matrix_local.inverted()
    return M, M@hc
def _on_head(arm, o, local):
    M,c=head_frame(arm); R=M.to_3x3().normalized()
    o.matrix_world=Matrix.Translation(c+R@Vector(local))@R.to_4x4()@o.matrix_world
def shades(arm):
    g=bpy.data.materials.get('shades') or mat('shades',(0.008,0.008,0.01),0.06,metal=0.4)
    for sgn in (-1,1):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=24,ring_count=12)
        o=bpy.context.object; o.name='shade'; o.scale=(0.03,0.012,0.021); o.rotation_euler=(0,0,sgn*math.radians(-14)); o.data.materials.append(g)
        bpy.context.view_layer.update(); _on_head(arm,o,(sgn*0.034,-0.088,0.012))
    bpy.ops.mesh.primitive_cylinder_add(radius=0.0035,depth=0.03); o=bpy.context.object; o.name='shade_br'; o.rotation_euler=(0,math.radians(90),0); o.data.materials.append(g)
    bpy.context.view_layer.update(); _on_head(arm,o,(0,-0.097,0.018))
    for sgn in (-1,1):
        bpy.ops.mesh.primitive_cylinder_add(radius=0.003,depth=0.1); o=bpy.context.object; o.name='shade_arm'; o.rotation_euler=(math.radians(90),0,0); o.data.materials.append(g)
        bpy.context.view_layer.update(); _on_head(arm,o,(sgn*0.083,-0.04,0.015))
def turban(arm, col=(0.5,0.36,0.17)):
    m=bpy.data.materials.get('turban') or mat('turban',col,0.85)
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=32,ring_count=16); o=bpy.context.object; o.name='turban'
    o.scale=(0.1,0.112,0.072); o.data.materials.append(m); bpy.ops.object.shade_smooth()
    bpy.ops.mesh.primitive_torus_add(major_radius=0.092,minor_radius=0.024); t=bpy.context.object; t.name='turban_wrap'; t.scale=(1,1.1,1); t.data.materials.append(m); bpy.ops.object.shade_smooth()
    bpy.context.view_layer.update(); _on_head(arm,o,(0,0.008,0.07)); _on_head(arm,t,(0,0.0,0.045))
    return o
# --- set helpers (same as The Call's acts.py)
def sbox(name,size,loc,m=None,rot=(0,0,0),bevel=0.0):
    me=bpy.data.meshes.new(name+'_m'); b=bmesh.new(); b.loops.layers.uv.new('UVMap'); bmesh.ops.create_cube(b,size=1.0,calc_uvs=True); b.to_mesh(me); b.free()
    o=bpy.data.objects.new(name,me); link(o); o.scale=size; o.location=loc; o.rotation_euler=rot
    if m: me.materials.append(m)
    if bevel: bv=o.modifiers.new('b','BEVEL'); bv.width=bevel/max(min(size),1e-3); bv.segments=2
    return o
def cyl(name,r,h,loc,m=None,rot=(0,0,0),verts=24):
    me=bpy.data.meshes.new(name+'_m'); b=bmesh.new(); bmesh.ops.create_cone(b,cap_ends=True,segments=verts,radius1=r,radius2=r,depth=h); b.to_mesh(me); b.free()
    for p in me.polygons: p.use_smooth=True
    o=bpy.data.objects.new(name,me); link(o); o.location=loc; o.rotation_euler=rot
    if m: me.materials.append(m)
    return o
def area(name,W,size,col,loc,look,shape='SQUARE',size_y=None):
    l=bpy.data.lights.new(name,'AREA'); l.energy=W; l.size=size; l.color=col; l.shape=shape
    if size_y: l.shape='RECTANGLE'; l.size_y=size_y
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
def haze(size,loc,dens=0.012,col=(1,1,1),aniso=0.3):
    o=sbox('haze',size,loc); m=bpy.data.materials.new('haze'); nt=m.node_tree; N=nt.nodes
    N.remove(N['Principled BSDF']); v=N.new('ShaderNodeVolumePrincipled'); v.inputs['Density'].default_value=dens; v.inputs['Color'].default_value=(*col,1); v.inputs['Anisotropy'].default_value=aniso
    nt.links.new(v.outputs[0],N['Material Output'].inputs['Volume']); o.data.materials.append(m); return o
def glass_mat(name='glass',tint=(0.9,0.95,0.93),rough=0.02):
    m=bpy.data.materials.new(name); b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*tint,1); b.inputs['Transmission Weight'].default_value=1.0; b.inputs['Roughness'].default_value=rough; b.inputs['IOR'].default_value=1.5
    return m
def text3d(body,size,loc,rot,m,extrude=0.02,name='t',align='CENTER',font='/home/user/fonts/Montserrat-Bold.ttf'):
    cu=bpy.data.curves.new(name,'FONT'); cu.body=body; cu.size=size; cu.extrude=extrude; cu.align_x=align; cu.align_y='CENTER'
    if font and os.path.exists(font): cu.font=bpy.data.fonts.load(font,check_existing=True)
    o=bpy.data.objects.new(name,cu); link(o); o.location=loc; o.rotation_euler=rot; cu.materials.append(m); return o
ROOFZ=1.3
def taxi(loc, rz=0.0):
    """Bombay kaali-peeli taxi: The Call's Ambassador (rSquare, CC BY) painted black with a yellow roof"""
    import lib2; lib2.A=lib2.A if hasattr(lib2,'A') and lib2.A else {}
    car=lib2.make_car(night=False, occ=[], paint=(0.03,0.03,0.03))
    for o in car.children_recursive:
        if o.type!='MESH': continue
        for mm in o.data.materials:
            if not mm or not mm.name.startswith('blinn1') or mm.get('roof'): continue
            nt=mm.node_tree; bb=[n for n in nt.nodes if n.type=='BSDF_PRINCIPLED'][0]
            if not bb.inputs['Base Color'].links: continue
            src=bb.inputs['Base Color'].links[0].from_socket
            g=nt.nodes.new('ShaderNodeNewGeometry'); tc=nt.nodes.new('ShaderNodeTexCoord')
            sn=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Normal'],sn.inputs[0])
            sp=nt.nodes.new('ShaderNodeSeparateXYZ'); nt.links.new(g.outputs['Position'],sp.inputs[0])
            a=nt.nodes.new('ShaderNodeMath'); a.operation='GREATER_THAN'; a.inputs[1].default_value=0.55; nt.links.new(sn.outputs[2],a.inputs[0])
            b=nt.nodes.new('ShaderNodeMath'); b.operation='GREATER_THAN'; b.inputs[1].default_value=ROOFZ; nt.links.new(sp.outputs[2],b.inputs[0])
            k=nt.nodes.new('ShaderNodeMath'); k.operation='MULTIPLY'; nt.links.new(a.outputs[0],k.inputs[0]); nt.links.new(b.outputs[0],k.inputs[1])
            mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; nt.links.new(k.outputs[0],mx.inputs[0]); nt.links.new(src,mx.inputs[6]); mx.inputs[7].default_value=(0.78,0.55,0.03,1)
            nt.links.new(mx.outputs[2],bb.inputs['Base Color']); mm['roof']=1
    car.location=loc; car.rotation_euler=(0,0,math.radians(rz)); bpy.context.view_layer.update(); return car
# ---- 15 Dec v2: blueprint wardrobe and props
def _bone_child(arm, o, bone='hips'):
    mw=o.matrix_world.copy(); o.parent=arm; o.parent_type='BONE'; o.parent_bone=bone; bpy.context.view_layer.update(); o.matrix_world=mw
def _cone(name, r0, r1, z0, z1, sy=0.8, segs=40, m=None, center=(0,0)):
    me=bpy.data.meshes.new(name); b=bmesh.new()
    bmesh.ops.create_cone(b,cap_ends=False,segments=segs,radius1=r1,radius2=r0,depth=z0-z1)
    b.to_mesh(me); b.free(); o=bpy.data.objects.new(name,me); link(o)
    o.scale=(1,sy,1); o.location=(center[0],center[1],(z0+z1)/2)
    sm=o.modifiers.new('s','SOLIDIFY'); sm.thickness=0.006
    for p in me.polygons: p.use_smooth=True
    if m: me.materials.append(m)
    return o
def _cloth(name,col,rough=0.85):
    m=bpy.data.materials.get(name)
    if m: return m
    m=bpy.data.materials.new(name); nt=m.node_tree; b=nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Sheen Weight'].default_value=0.4
    nz=nt.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=180; bm=nt.nodes.new('ShaderNodeBump'); bm.inputs['Strength'].default_value=0.08
    nt.links.new(nz.outputs['Fac'],bm.inputs['Height']); nt.links.new(bm.outputs['Normal'],b.inputs['Normal'])
    return m
def _lathe(name, prof, sy=0.82, segs=48, m=None):
    me=bpy.data.meshes.new(name); b=bmesh.new(); rings=[]
    for (r,z) in prof:
        rings.append([b.verts.new((r*math.cos(2*math.pi*i/segs),r*sy*math.sin(2*math.pi*i/segs),z)) for i in range(segs)])
    for a,c in zip(rings[:-1],rings[1:]):
        for i in range(segs): b.faces.new((a[i],a[(i+1)%segs],c[(i+1)%segs],c[i]))
    b.to_mesh(me); b.free(); o=bpy.data.objects.new(name,me); link(o)
    sm=o.modifiers.new('s','SOLIDIFY'); sm.thickness=0.006; o.modifiers.new('ss','SUBSURF').levels=1
    for p in me.polygons: p.use_smooth=True
    if m: me.materials.append(m)
    return o
def kurta(arm, col=(0.9,0.88,0.8)):
    """knee-length cotton tunic over the trousers (made in code, follows the hips)"""
    hp=arm.matrix_world@arm.pose.bones['hips'].head
    o=_cone(arm.name+'_kurta',0.175,0.245,hp.z+0.12,hp.z-0.42,sy=0.78,m=_cloth('kurta_%d'%int(sum(col)*1000),col))
    o.location.x=hp.x; o.location.y=hp.y; o.rotation_euler=(0,0,arm.rotation_euler.z); bpy.context.view_layer.update(); _bone_child(arm,o)
    return o
def saree(arm, col=(0.42,0.03,0.05), border=(0.75,0.55,0.15)):
    """floor-length saree drape over the blouse: pleated skirt, gold border, pallu across the chest to the left shoulder"""
    hp=arm.matrix_world@arm.pose.bones['hips'].head; rz=arm.rotation_euler.z
    z0=hp.z+0.1; sk=_lathe(arm.name+'_saree',[(0.165,z0),(0.2,z0-0.12),(0.225,z0-0.3),(0.25,z0-0.6),(0.285,0.03)],m=_cloth('saree_%d'%int(sum(col)*1000),col,0.6)); sk.location=(0,0,0)
    # pleats: a wave displacement around the hem
    d=sk.modifiers.new('pl','DISPLACE'); tx=bpy.data.textures.new('pleat','WOOD'); tx.wood_type='RINGS' if False else 'BANDS'; tx.noise_basis_2='SIN'; tx.turbulence=0; d.texture=tx; d.strength=0.012; d.texture_coords='LOCAL'
    bd=_cone(arm.name+'_border',0.283,0.29,0.085,0.03,sy=0.82,segs=48,m=mat('sareeb',border,0.3,metal=0.6))
    bd.location.x=hp.x; bd.location.y=hp.y; bd.rotation_euler=(0,0,rz); sk.location=(hp.x,hp.y,0); sk.rotation_euler=(0,0,rz)
    bpy.context.view_layer.update(); _bone_child(arm,sk); _bone_child(arm,bd)
    # pallu: a flattened band from the right hip over the left shoulder
    ch=arm.matrix_world@arm.pose.bones['chest'].tail
    bpy.ops.mesh.primitive_torus_add(major_radius=0.3,minor_radius=0.06,major_segments=48,minor_segments=8)
    p=bpy.context.object; p.name=arm.name+'_pallu'; p.scale=(0.68,0.6,0.5); bpy.ops.object.shade_smooth()
    p.data.materials.append(_cloth('saree_%d'%int(sum(col)*1000),col,0.6))
    p.location=(ch.x,ch.y,ch.z-0.12); p.rotation_euler=(math.radians(8),math.radians(-38),rz)
    sc=p.modifiers.new('f','SIMPLE_DEFORM'); sc.deform_method='TAPER'; sc.factor=0.0
    bpy.context.view_layer.update(); _bone_child(arm,p,'chest')
    return sk
def turban2(arm, col=(0.2,0.14,0.06)):
    """wrapped pagri: a smooth dome over the head with thin cloth folds crossing diagonally at the front"""
    m=bpy.data.materials.get('turban2') or _cloth('turban2',col,0.85)
    out=[]
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=48,ring_count=24); d=bpy.context.object; d.name='turban_dome'
    for v in d.data.vertices:
        if v.co.z<-0.45: v.co.z=-0.45+(v.co.z+0.45)*0.3
    d.scale=(0.094,0.11,0.075); d.data.materials.append(m); bpy.ops.object.shade_smooth()
    bpy.context.view_layer.update(); _on_head(arm,d,(0,0.012,0.045)); out.append(d)
    zc=0.045
    for k in range(7):
        h=-0.032+k*0.011; z=zc+h; rx=0.094*math.sqrt(max(0.05,1-(h/0.075)**2))
        ang=(8 if k%2==0 else -8)
        bpy.ops.mesh.primitive_torus_add(major_radius=rx+0.003,minor_radius=0.0115,major_segments=48,minor_segments=10)
        t=bpy.context.object; t.name='turban_f%d'%k; t.scale=(1,1.17,1); t.rotation_euler=(math.radians(ang),0,0); t.data.materials.append(m); bpy.ops.object.shade_smooth()
        bpy.context.view_layer.update(); _on_head(arm,t,(0,0.012,z)); out.append(t)
    return out
def badge(arm, card_col=(0.95,0.94,0.9)):
    """laminated ID card on a red lanyard, hung on the chest (blank card, no real emblem)"""
    ch=arm.matrix_world@arm.pose.bones['chest'].tail; rz=arm.rotation_euler.z
    R=Matrix.Rotation(rz,4,'Z')
    fwd=(R@Vector((0,-1,0,0))).xyz
    card=sbox(arm.name+'_badge',(0.065,0.004,0.095),(0,0,0),mat('badge',card_col,0.15))
    stripe=sbox(arm.name+'_bstripe',(0.065,0.005,0.018),(0,0,0),mat('bstripe',(0.55,0.05,0.05),0.3))
    for o,dz in ((card,0),(stripe,0.035)):
        o.location=ch+fwd*(A_BF+A_BFY)+(R@Vector((0.07+A_BSIDE,0,0,0))).xyz+Vector((0,0,0.07+A_BDZ+dz)); o.rotation_euler=(math.radians(-8),0,rz)
    bpy.ops.mesh.primitive_torus_add(major_radius=0.1,minor_radius=0.004,major_segments=32,minor_segments=6)
    ly=bpy.context.object; ly.name=arm.name+'_lanyard'; ly.scale=(0.9,0.75,1.35); ly.data.materials.append(mat('lany',(0.55,0.04,0.04),0.6))
    ly.location=ch+fwd*(A_BF-0.05)+Vector((0,0,0.02)); ly.rotation_euler=(math.radians(-70),0,rz)
    bpy.context.view_layer.update()
    for o in (card,stripe,ly): _bone_child(arm,o,'chest')
    return card
A_LID=115
A_BF=0.19
A_BDZ=-0.05; A_BSIDE=0.025; A_BFY=0.012   # Rajiv: badge a bit away, lower toward the shirt pocket line
def open_case(loc, rz=0.0, tilt=0.0, name='ocase', lid=None, sc=1.0, gold=False):
    """open brown leather case made in code: hollow base and lid with real leather walls, lined inside,
    brass latches and hinge. sc scales it (0.75 = smaller hand-held box)"""
    lea=_leather('case_lea2',(0.42,0.22,0.1),0.18)   # grained brown leather (was a flat brown)
    lin=bpy.data.materials.get('case_lin2') or mat('case_lin2',(0.22,0.025,0.03),0.95)
    br=bpy.data.materials.get('cnt_brass') or mat('cnt_brass',(0.6,0.43,0.17),0.25,metal=1.0)
    par=bpy.data.objects.new(name,None); link(par)
    def ch(o): o.parent=par; return o
    L,Dp,Hb,Hl,t=0.44,0.32,0.08,0.035,0.012     # width, depth, base height, lid height, wall
    # base: floor + four walls (hollow), lining on the floor and inside walls
    ch(sbox(name+'_bf',(L,Dp,t),(0,0,t/2),lea,bevel=0.004))
    for sx in (-1,1): ch(sbox(name+'_bw%d'%sx,(t,Dp,Hb),(sx*(L-t)/2,0,Hb/2),lea,bevel=0.004))
    for sy in (-1,1): ch(sbox(name+'_bd%d'%sy,(L-2*t,t,Hb),(0,sy*(Dp-t)/2,Hb/2),lea,bevel=0.004))
    ch(sbox(name+'_in',(L-2*t,Dp-2*t,0.006),(0,0,t+0.003),lin))
    ch(sbox(name+'_tray',(L-2*t-0.02,0.012,0.03),(0,-0.02,t+0.015),lin))      # a ring tray divider
    # lid: a shallow upside-down tray hinged at the back edge (+y)
    lang=A_LID if lid is None else lid; a=math.radians(lang)
    lp=bpy.data.objects.new(name+'_lidp',None); link(lp); ch(lp)
    lp.location=(0,Dp/2,Hb); lp.rotation_euler=(-a,0,0)
    def lc(o): o.parent=lp; return o
    # parts in lid space: closed lid lies over the base, from y=0 (hinge) to y=-Dp, z 0..Hl
    lc(sbox(name+'_lt',(L,Dp,t),(0,-Dp/2,Hl-t/2),lea,bevel=0.004))
    for sx in (-1,1): lc(sbox(name+'_lw%d'%sx,(t,Dp,Hl),(sx*(L-t)/2,-Dp/2,Hl/2),lea,bevel=0.004))
    for sy in (0,1): lc(sbox(name+'_ld%d'%sy,(L-2*t,t,Hl),(0,-t/2 if sy==0 else -Dp+t/2,Hl/2),lea,bevel=0.004))
    lc(sbox(name+'_lidin',(L-2*t,Dp-2*t,0.005),(0,-Dp/2,Hl-t-0.0025),lin))
    for sx in (-1,1):
        ch(sbox(name+'_latch%d'%sx,(0.03,0.008,0.022),(sx*0.12,-Dp/2-0.004,Hb-0.012),br))
        ch(sbox(name+'_hinge%d'%sx,(0.05,0.01,0.012),(sx*0.13,Dp/2+0.003,Hb),br))
    if gold:
        # gold necklaces and bangles heaped in the case (Rajiv: the montage shot needs gold in the open case)
        items=((-0.12,0.06,'necklace_gold',15,0.26),(0.1,0.07,'necklace_gold',-30,0.24),(-0.02,-0.06,'necklace_gold',100,0.25),
               (0.13,-0.07,'necklace_bangle_01',40,0.13),(-0.14,-0.08,'necklace_bangle_01',-10,0.12),(0.0,0.1,'necklace_bangle_01',70,0.12))
        for j,(gx,gy,gk,gr,gl) in enumerate(items):
            e=sf_model(gk,(0,0,0),length=gl)
            e.rotation_euler=(math.radians(90+random.uniform(-12,12)),math.radians(random.uniform(-10,10)),math.radians(gr)); bpy.context.view_layer.update()
            lo_,hi_=bbox_objs([o for o in e.children_recursive if o.type=='MESH']); e.location.z-=lo_.z; bpy.context.view_layer.update()
            e.parent=par; e.location=(gx,gy,t+0.006+0.006*j)
        gl_=bpy.data.lights.new(name+'_gl','AREA'); gl_.size=0.35; gl_.energy=18; gl_.color=(1.0,0.88,0.66)
        glo=bpy.data.objects.new(name+'_gl',gl_); link(glo); glo.parent=par; glo.location=(0,-0.15,0.45); glo.rotation_euler=(math.radians(-25),0,0)
    par.scale=(sc,sc,sc)
    par.location=loc; par.rotation_euler=(math.radians(tilt),0,math.radians(rz)); bpy.context.view_layer.update()
    return par
def holster(gun):
    """brown leather holster over the barrel and cylinder of a revolver empty; the grip stays out"""
    ms=[o for o in gun.children_recursive if o.type=='MESH']
    lo,hi=bbox_objs(ms); sz=hi-lo; ax=0 if sz.x>sz.y else 1
    # grip end = the half that reaches lower
    import numpy as np
    pts=[o.matrix_world@v.co for o in ms for v in o.data.vertices]
    mid=(lo[ax]+hi[ax])/2
    lowA=min(p.z for p in pts if p[ax]<mid); lowB=min(p.z for p in pts if p[ax]>=mid)
    barrel_hi = lowA < lowB   # grip on the low side -> barrel toward hi
    L=sz[ax]*0.80; c=Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,(lo.z+hi.z)/2+sz.z*0.08))
    off=(sz[ax]/2-L/2)*(1 if barrel_hi else -1)
    c[ax]+=off
    size=[0,0,sz.z*0.6]; size[ax]=L; size[1-ax]=max(sz[1-ax]*1.15,0.035)
    # rounded leather pouch: a tapered, flattened tube with closed ends over barrel and cylinder (not a box)
    sgn=1 if barrel_hi else -1
    me=bpy.data.meshes.new('holster_m'); bm=bmesh.new()
    # a real pouch: many rings along its length (long thin faces drew ribs), tapering to a rounded, closed muzzle end
    NR,NS=28,40; rings=[]
    for i in range(NR+1):
        s=i/NR; z=s-0.5
        rad=0.5*(1.0-0.32*s)
        if s>0.82: rad*=math.sqrt(max(0.0,1.0-((s-0.82)/0.18)**2))
        rad=max(rad,0.004)
        ring=[]
        for j in range(NS):
            ang=2*math.pi*j/NS
            ring.append(bm.verts.new((rad*math.cos(ang), rad*math.sin(ang)-0.10*s*s, z)))
        rings.append(ring)
    for i in range(NR):
        for j in range(NS):
            bm.faces.new((rings[i][j],rings[i][(j+1)%NS],rings[i+1][(j+1)%NS],rings[i+1][j]))
    bm.faces.new(list(reversed(rings[0])))          # closed at the grip end, under the hand
    bmesh.ops.remove_doubles(bm,verts=rings[-1],dist=0.006)
    bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
    bm.to_mesh(me); bm.free()
    for pg in me.polygons: pg.use_smooth=True
    h=bpy.data.objects.new('holster',me); link(h)
    m=_leather('holster_lea4',(0.62,0.34,0.15),0.12)
    me.materials.append(m)
    sm=h.modifiers.new('s','SUBSURF'); sm.levels=1; sm.render_levels=1
    # tube axis (local z) along the gun's barrel axis, flattened across the gun's thickness
    from mathutils import Matrix as _Mh
    axv=Vector((1,0,0)) if ax==0 else Vector((0,1,0)); axv*=sgn
    side=Vector((0,1,0)) if ax==0 else Vector((1,0,0))
    up=axv.cross(side).normalized()
    if up.z<0: up=-up; side=-side
    R=_Mh((side,up,axv)).transposed().to_4x4()
    S=_Mh.Diagonal((size[1-ax]*1.15,sz.z*0.62,L,1.0))
    me.transform(S); me.update()        # bake the size into the mesh so the leather grain is not stretched into stripes
    # wrap the leather round the pouch (cylinder UVs in metres) instead of projecting it from the sides, which drew stripes
    uvl=me.uv_layers.new(name='UVMap')
    for pg in me.polygons:
        for li in pg.loop_indices:
            co=me.vertices[me.loops[li].vertex_index].co
            ang=math.atan2(co.y,co.x); rr=math.hypot(co.x,co.y)
            uvl.data[li].uv=(ang*max(rr,0.01), co.z)
    nt=m.node_tree
    if not m.get('uvwrap'):
        for n in list(nt.nodes):
            if n.type=='TEX_COORD':
                uv=nt.nodes.new('ShaderNodeUVMap')
                for lk in list(n.outputs['Object'].links): nt.links.new(uv.outputs[0],lk.to_socket)
            if n.type=='TEX_IMAGE': n.projection='FLAT'
        m['uvwrap']=1
    h.matrix_world=_Mh.Translation(c)@R
    return h
# ---- 15 Dec v3: faces (Rajiv: mannequins get jaw, ears, forehead, no eyes or nose; main characters get a real face and skin)
MHD=os.environ.get('MHDATA','/home/user/mhdata/x/usr/share/makehuman/data')
def eye_centres():
    MQ=FG.MQ; out=[]
    for s in 'lr':
        fs=MQ._F.get('helper-%s-eye'%s)
        if fs:
            u=sorted({i for f in fs for i in f}); out.append(Vector((MQ._V[u]*MQ.S).mean(0)))
    return out
def smooth_face(body, iters=120):
    """faceless mannequin head on the real MakeHuman head: keeps jaw, chin, cheeks, ears and forehead,
    and replaces eyes, nose and mouth with one smooth surface fitted to the face around them"""
    import numpy as np, scipy.sparse as sp
    ec=eye_centres(); me=body.data
    if len(ec)<2: return
    e=(ec[0]+ec[1])/2
    bm=bmesh.new(); bm.from_mesh(me)   # cut away the inside of the mouth, then close the opening
    ins=lambda v: abs(v.co.x)<0.045 and -0.118<v.co.z-e.z<-0.045 and v.co.y-e.y>-0.012 and v.co.y-e.y<0.11
    cf=[f for f in bm.faces if all(ins(v) for v in f.verts)]
    print('mouth faces cut',len(cf),flush=True)
    if cf: bmesh.ops.delete(bm,geom=cf,context='FACES')
    lv=[v for v in bm.verts if not v.link_faces]
    if lv: bmesh.ops.delete(bm,geom=lv,context='VERTS')
    bnd=[ed for ed in bm.edges if ed.is_boundary and all(abs(v.co.x)<0.07 and -0.14<v.co.z-e.z<0.06 and v.co.y-e.y<0.12 for v in ed.verts)]
    if bnd:
        r=bmesh.ops.holes_fill(bm,edges=bnd,sides=0)
        if r.get('faces'): bmesh.ops.triangulate(bm,faces=r['faces'])
        bmesh.ops.recalc_face_normals(bm,faces=bm.faces[:])
        print('mouth holes filled',len(r.get('faces',[])),'edges',len(bnd),flush=True)
    bm.to_mesh(me); bm.free(); me.update()
    P=np.array([v.co[:] for v in me.vertices]); x=P[:,0]; y=P[:,1]-e.y; z=P[:,2]-e.z
    R=(np.abs(x)<0.075)&(z>-0.125)&(z<0.055)&(y<0.07)
    feat=((np.abs(x)<0.062)&(np.abs(z)<0.03)) | ((np.abs(x)<0.032)&(z>-0.075)&(z<0.012)) | ((np.abs(x)<0.04)&(z>-0.112)&(z<-0.055))
    S=R&~feat&(y<0.0)
    def basis(x,z): return np.stack([x**a*z**b for a in range(0,5,2) for b in range(5) if a+b<=5],1)   # symmetric in x
    coef,*_=np.linalg.lstsq(basis(np.abs(x[S]),z[S]),y[S],rcond=None)
    f=basis(np.abs(x),z)@coef
    # weight: 1 over the features and inside the head, easing to 0 at the edge of the face region
    ex=np.clip((0.075-np.abs(x))/0.02,0,1)*np.clip((z+0.125)/0.02,0,1)*np.clip((0.055-z)/0.02,0,1)
    w=np.where(R,ex,0.0); w=np.where(R&(feat|(y>0.0)),np.maximum(w,np.where(feat|(y>0),1.0,0)),w)
    Y=y.copy(); Y[R]=(1-w[R])*y[R]+w[R]*f[R]
    Q=P.copy(); Q[:,1]=Y+e.y
    E=np.array([ed.vertices[:] for ed in me.edges]); n=len(P)
    Adj=sp.coo_matrix((np.ones(2*len(E)),(np.r_[E[:,0],E[:,1]],np.r_[E[:,1],E[:,0]])),shape=(n,n)).tocsr()
    deg=np.asarray(Adj.sum(1)).ravel(); deg[deg==0]=1; Lm=sp.diags(1/deg)@Adj
    Wt=(R*0.5)[:,None]
    for _ in range(iters):
        Q=Q+Wt*(Lm@Q-Q); Q[R,1]=np.minimum(Q[R,1],np.maximum(Q[R,1],f[R]+e.y-0.002)) if False else Q[R,1]
    x=Q[:,0]; z=Q[:,2]-e.z; f2=basis(np.abs(x),z)@coef+e.y
    fz=R&(((np.abs(x)<0.062)&(np.abs(z)<0.03)) | ((np.abs(x)<0.032)&(z>-0.075)&(z<0.012)) | ((np.abs(x)<0.045)&(z>-0.118)&(z<-0.05)))
    Q[fz,1]=f2[fz]   # nothing left in front of or behind the fitted face over the eyes, nose and mouth
    Wt2=(R*0.5)[:,None]
    for _ in range(80):
        Q=Q+Wt2*(Lm@Q-Q); Q[fz,1]=f2[fz]
    for i in np.nonzero(R)[0]: me.vertices[i].co=Q[i]
    me.update()
def drop_eyes(name):
    for s in 'lr':
        o=bpy.data.objects.get('%s_eye_%s'%(name,s))
        if o: bpy.data.objects.remove(o,do_unlink=True)
def skin_mat(tone=(0.36,0.22,0.15)):
    m=bpy.data.materials.get('real_skin_%d'%int(sum(tone)*1000))
    if m: return m
    m=bpy.data.materials.new('real_skin_%d'%int(sum(tone)*1000)); nt=m.node_tree; N=nt.nodes; L=nt.links; b=N['Principled BSDF']
    nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=60; nz.inputs['Detail'].default_value=8
    cr=N.new('ShaderNodeMix'); cr.data_type='RGBA'; cr.inputs[6].default_value=(*[c*0.86 for c in tone],1); cr.inputs[7].default_value=(*[min(1,c*1.08) for c in tone],1)
    L.new(nz.outputs['Fac'],cr.inputs[0]); L.new(cr.outputs[2],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=0.58; b.inputs['Subsurface Weight'].default_value=0.0
    b.inputs['Subsurface Radius'].default_value=(1.0,0.35,0.2); b.inputs['Subsurface Scale'].default_value=0.01
    pz=N.new('ShaderNodeTexNoise'); pz.inputs['Scale'].default_value=900; bm=N.new('ShaderNodeBump'); bm.inputs['Strength'].default_value=0.05
    L.new(pz.outputs['Fac'],bm.inputs['Height']); L.new(bm.outputs['Normal'],b.inputs['Normal'])
    return m
def _fit_extra(name, arm, kind, folder, mhclo, tex, col=None, alpha=True, rough=0.5):
    """fit a MakeHuman proxy (eyes, eyebrows, hair) to the body with its own texture (CC0 MakeHuman data)"""
    MC=FG.MC; old=MC.CLOTHES; MC.CLOTHES=os.path.join(MHD,kind)
    try:
        ob,d=MC.fit(folder,mhclo,FG.V_mh,FG.MQ.S,bpy.data.objects[name],arm,bpy.context.scene.collection,name=f'{name}_{folder}')
    finally: MC.CLOTHES=old
    for mm in [x for x in ob.modifiers if x.type=='SOLIDIFY']: ob.modifiers.remove(mm)
    m=bpy.data.materials.new(f'{name}_{folder}_m2'); nt=m.node_tree; b=nt.nodes['Principled BSDF']
    ti=nt.nodes.new('ShaderNodeTexImage'); ti.image=bpy.data.images.load(tex)
    out=ti.outputs['Color']
    if col:
        mx=nt.nodes.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1
        nt.links.new(out,mx.inputs[6]); mx.inputs[7].default_value=(*col,1); out=mx.outputs[2]
    nt.links.new(out,b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough
    if alpha: nt.links.new(ti.outputs['Alpha'],b.inputs['Alpha'])
    ob.data.materials.clear(); ob.data.materials.append(m)
    return ob
def real_face(name, arm, tone=(0.13,0.065,0.035), hair='short02', brows='eyebrow001', eyes='brown'):
    """main character: real MakeHuman face with skin, eyes, eyebrows and hair (all CC0 MakeHuman data, no AI)"""
    sk=skin_mat(tone)
    for o in [bpy.data.objects.get(n) for n in (name,name+'_neck',name+'_head',name+'_ear_l',name+'_ear_r')]:
        if o and o.type=='MESH': o.data.materials.clear(); o.data.materials.append(sk)
    drop_eyes(name)
    _fit_extra(name,arm,'eyes','high-poly','high-poly.mhclo',os.path.join(MHD,'eyes','materials',eyes+'_eye.png'),alpha=False,rough=0.15)
    _fit_extra(name,arm,'eyebrows',brows,brows+'.mhclo',os.path.join(MHD,'eyebrows',brows,brows+'.png'),col=(0.06,0.05,0.045))
    if hair: _fit_extra(name,arm,'hair',hair,hair+'.mhclo',os.path.join(MHD,'hair',hair,hair+'_diffuse.png'),col=(0.07,0.065,0.065),rough=0.45)
def white_skin():
    FG.MQ.REAL_HEAD=True
    FG.init()
    if not FG.MQ.SKIN or FG.MQ.SKIN.name!='mq_white':
        FG.MQ.SKIN=FG.MQ._mat('mq_white',(0.80,0.79,0.77),rough=0.62)
    return FG.MQ.SKIN
_person_v2=person
def person(name, kind='shirt', top=(0.85,0.85,0.83), bottom=(0.16,0.15,0.14), shoes='shoes01', face='mannequin', tone=(0.36,0.22,0.15), hair='short02'):
    a=_person_v2(name,kind,top,bottom,shoes)
    if face=='real': real_face(name,a,tone,hair=hair)
    else: smooth_face(bpy.data.objects[name]); drop_eyes(name)
    return a
def two_tone(obj, top, bottom, z_split=None):
    """recolour a whole outfit garment light/dark by height on the body (rest pose): top above z_split, bottom below"""
    me=obj.data
    if z_split is None: z_split=FG.MQ.J['pelvis'].z+0.02 if 'pelvis' in FG.MQ.J else 0.1
    at=me.attributes.get('restz') or me.attributes.new('restz','FLOAT','POINT')
    for i,v in enumerate(me.vertices): at.data[i].value=v.co.z
    m=obj.data.materials[0]; nt=m.node_tree; N=nt.nodes; L=nt.links; b=N['Principled BSDF']
    ti=[x for x in N if x.type=='TEX_IMAGE' and 'normal' not in x.image.name.lower()][0]
    bw=N.new('ShaderNodeRGBToBW'); L.new(ti.outputs['Color'],bw.inputs[0])
    sh=N.new('ShaderNodeMapRange'); sh.inputs['From Min'].default_value=0.0; sh.inputs['From Max'].default_value=0.5; sh.inputs['To Min'].default_value=0.78; sh.inputs['To Max'].default_value=1.02; L.new(bw.outputs[0],sh.inputs['Value'])
    an=N.new('ShaderNodeAttribute'); an.attribute_name='restz'
    gt=N.new('ShaderNodeMath'); gt.operation='GREATER_THAN'; gt.inputs[1].default_value=z_split; L.new(an.outputs['Fac'],gt.inputs[0])
    mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; L.new(gt.outputs[0],mx.inputs[0]); mx.inputs[6].default_value=(*bottom,1); mx.inputs[7].default_value=(*top,1)
    ml=N.new('ShaderNodeMix'); ml.data_type='RGBA'; ml.blend_type='MULTIPLY'; ml.inputs[0].default_value=1.0
    L.new(mx.outputs[2],ml.inputs[6]); cc=N.new('ShaderNodeCombineColor'); [L.new(sh.outputs[0],cc.inputs[k]) for k in range(3)]; L.new(cc.outputs[0],ml.inputs[7])
    L.new(ml.outputs[2],b.inputs['Base Color'])
    return m

SHADE_OUT=0.028
def shades_real(arm):
    """dark 1980s sunglasses sitting on the real face: lenses centred on the eyes"""
    g=bpy.data.materials.get('shades') or mat('shades',(0.008,0.008,0.01),0.06,metal=0.4)
    hc=FG.MQ.J['head']+Vector((0,-0.012,0.045)); ec=eye_centres()
    for c0 in ec:
        bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=24,ring_count=12)
        o=bpy.context.object; o.name='shade'; o.scale=(0.022,0.008,0.017); o.data.materials.append(g)
        bpy.context.view_layer.update(); _on_head(arm,o,(c0.x-hc.x,c0.y-hc.y-SHADE_OUT,c0.z-hc.z))
    m=(ec[0]+ec[1])/2
    bpy.ops.mesh.primitive_cylinder_add(radius=0.0025,depth=abs(ec[0].x-ec[1].x)-0.035); o=bpy.context.object; o.name='shade_br'; o.rotation_euler=(0,math.radians(90),0); o.data.materials.append(g)
    bpy.context.view_layer.update(); _on_head(arm,o,(0,m.y-hc.y-SHADE_OUT-0.004,m.z-hc.z+0.006))
    for c0 in ec:
        sgn=1 if c0.x>0 else -1
        bpy.ops.mesh.primitive_cylinder_add(radius=0.0025,depth=0.1); o=bpy.context.object; o.name='shade_arm'; o.rotation_euler=(math.radians(90),0,0); o.data.materials.append(g)
        o.scale=(1,1,1.2); bpy.context.view_layer.update(); _on_head(arm,o,(c0.x-hc.x+sgn*0.032,c0.y-hc.y+0.035-(SHADE_OUT-0.016)/2,c0.z-hc.z+0.004))

# ---- 15 Dec v4: Rajiv's reference mannequin - smooth oval faceless head with ears, a clean chin and jaw, satin warm-grey finish
MANNEQUIN_RGB=(0.38,0.36,0.33)
# head profile traced from Rajiv's reference mannequin (height 1 = chin bottom to crown)
_MQ_Z =[0.0, 0.03,0.08,0.15,0.22,0.30,0.40,0.55,0.70,0.82,0.90,0.96,1.0]
_MQ_W =[0.0, 0.13,0.20,0.26,0.30,0.33,0.35,0.365,0.36,0.325,0.26,0.17,0.0]     # half width (front view)
_MQ_YF=[-0.27,-0.33,-0.37,-0.39,-0.40,-0.41,-0.42,-0.42,-0.41,-0.36,-0.28,-0.17,0.02] # face (front, flat plane)
_MQ_YB=[-0.25,-0.12,0.04,0.17,0.28,0.37,0.43,0.46,0.46,0.42,0.34,0.22,0.02]   # back of the skull; jaw underside low down
def _ss(e0,e1,x):
    t=min(1.0,max(0.0,(x-e0)/(e1-e0))); return t*t*(3-2*t)
def _mq_slice(h):
    """smooth analytic head profile (no kinks, no ridges): returns half width, face y, back y at height h (0 chin .. 1 crown)"""
    hm=0.55
    if h>=hm: u=(h-hm)/(1-hm); e=max(0.0,1-u**2.2)**(1/2.2)      # round crown
    else:     u=(hm-h)/hm;     e=max(0.0,1-u**3.0)**(1/3.0)      # blunt, rounded chin
    s=_ss(0.52,0.06,h)                                            # 0 above the cheeks, 1 at the chin
    w=0.36*e*(1-0.23*s)
    yf=-0.42*e*(1-0.06*s)
    yb=0.46*e*(1-0.55*s)
    shift=0.03*_ss(0.6,1.0,h)-0.02*s                              # crown sits a touch back, chin a touch forward
    return w, yf+shift, yb+shift
def _mq_shape(x,y,z,W,D,H):
    h=(z+1.0)/2.0
    w,yf,yb=_mq_slice(h)
    r=math.hypot(x,y)
    c,sn=(0.0,0.0) if r<1e-9 else (x/r,y/r)
    bl=_ss(0.35,-0.35,sn)
    n=2.1+0.4*bl                     # a slightly flatter face plane in front, blended so no seam
    ym=(yf+yb)/2.0; df=ym-yf; db=yb-ym
    px=math.copysign(abs(c)**(2.0/n),c)*w
    py=math.copysign(abs(sn)**(2.0/n),sn)*(df if sn<0 else db)+ym
    return px*W, py*D, (h-0.5)*H
def _mq_inside(p,W,H,zc):
    """superellipse value of local point p against the new head (1 = on the surface)"""
    h=(p.z-zc)/H+0.5
    if h<0 or h>1: return 9.0
    w,yf,yb=_mq_slice(h); ym=(yf+yb)/2.0
    y=p.y/W-ym; n=2.4 if y<0 else 2.1
    dy=(ym-yf) if y<0 else (yb-ym)
    if w<1e-4 or dy<1e-4: return 9.0
    return (abs(p.x/W)/w)**n+(abs(y)/dy)**n
def mannequin_head(name, W=0.225, D=0.225, H=0.225, zc=-0.002):
    """display-mannequin head like his reference: rounded dome, straight sides, flat face plane,
    blunt rounded chin, fuller back of the skull, real ears. No eyes, nose or mouth."""
    o=bpy.data.objects.get(name+'_head')
    if not o: return
    old=[v.co.copy() for v in o.data.vertices]
    import bmesh as _bm
    nm=bpy.data.meshes.new(name+'_headmesh'); bm=_bm.new()
    _bm.ops.create_uvsphere(bm,u_segments=128,v_segments=96,radius=1.0)
    for v in bm.verts: v.co=Vector((v.co.x*0.085,v.co.y*0.099,v.co.z*0.116))
    bm.to_mesh(nm); bm.free()
    for p in nm.polygons: p.use_smooth=True
    for m_ in o.data.materials: nm.materials.append(m_)
    o.data=nm; me=nm
    for v in me.vertices:
        d=Vector((v.co.x/0.085,v.co.y/0.099,v.co.z/0.116))
        if d.length<1e-6: continue
        d.normalize()
        X,Y,Z=_mq_shape(d.x,d.y,d.z,W,D,H)
        v.co=(X,Y,Z+zc)
    me.update()
    if not o.modifiers.get('sub'):
        m=o.modifiers.new('sub','SUBSURF'); m.levels=0; m.render_levels=1
    nk=bpy.data.objects.get(name+'_neck')
    if nk:   # neck top ring sits inside the new skull (no rim showing at the back)
        zs=[v.co.z for v in nk.data.vertices]; zt=max(zs)
        top=[v for v in nk.data.vertices if v.co.z>zt-1e-4]
        cy=sum(v.co.y for v in top)/len(top); cx=sum(v.co.x for v in top)/len(top)
        for v in top:
            v.co.x=cx+(v.co.x-cx)*0.9; v.co.y=cy-0.006+(v.co.y-cy)*0.8
        nk.data.update()
    # ears: move each ear vertex by the shift of the nearest head-surface points, so the ear stays seated
    from mathutils import kdtree
    newold=[]
    for c0 in old:
        d=Vector((c0.x/0.085,c0.y/0.099,c0.z/0.116)); d.normalize(); X,Y,Z=_mq_shape(d.x,d.y,d.z,W,D,H); newold.append(Vector((X,Y,Z+zc)))
    kd=kdtree.KDTree(len(old))
    for i,c in enumerate(old): kd.insert(c,i)
    kd.balance()
    hc=FG.MQ.J['head']+Vector((0,-0.012,0.045))
    for side in 'lr':
        eo=bpy.data.objects.get(f"{name}_ear_{side}")
        if not eo: continue
        for v in eo.data.vertices:
            p=v.co-hc; acc=Vector((0,0,0)); wsum=0.0
            for c,i,dist in kd.find_n(p,6):
                w=1.0/(dist+1e-4); acc+=(newold[i]-old[i])*w; wsum+=w
            v.co=v.co+acc/wsum
            q=v.co-hc; f=_mq_inside(q,W,H,zc)
            if f<1.04:      # skin patch around the ear: tuck it just inside the head
                k=(0.93/max(f,1e-3))**(1.0/2.3)
                v.co=hc+Vector((q.x*k,q.y*k,q.z))
            else:           # the ear itself stands a little proud, as on a display mannequin
                v.co.x+=math.copysign(EAR_OUT*min(1.0,(f-1.04)/0.2),q.x)
        # small stray bits of skin left outside the head (not the ear itself): tuck them in too
        me_=eo.data; nv=len(me_.vertices)
        out=[_mq_inside(v.co-hc,W,H,zc)>=1.0 for v in me_.vertices]
        par_=list(range(nv))
        def fd(i):
            while par_[i]!=i: par_[i]=par_[par_[i]]; i=par_[i]
            return i
        for e in me_.edges:
            a_,b_=e.vertices
            if out[a_] and out[b_]: par_[fd(a_)]=fd(b_)
        cnt={}
        for i in range(nv):
            if out[i]: cnt[fd(i)]=cnt.get(fd(i),0)+1
        big=max(cnt.values()) if cnt else 0
        for i,v in enumerate(me_.vertices):
            if out[i] and cnt[fd(i)]<big:
                q=v.co-hc; f=_mq_inside(q,W,H,zc); k=(0.93/max(f,1e-3))**(1.0/2.3)
                v.co=hc+Vector((q.x*k,q.y*k,q.z))
        eo.data.update()
def mannequin_mat():
    m=bpy.data.materials.get('mq_satin')
    if m: return m
    m=bpy.data.materials.new('mq_satin'); b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*MANNEQUIN_RGB,1); b.inputs['Roughness'].default_value=0.34
    b.inputs['Coat Weight'].default_value=0.25; b.inputs['Coat Roughness'].default_value=0.25
    return m
EAR_OUT=0.007
_WANT_REAL=[False]
def white_skin():
    FG.MQ.REAL_HEAD=_WANT_REAL[0]
    FG.init()
    if not FG.MQ.SKIN or FG.MQ.SKIN.name!='mq_satin':
        FG.MQ.SKIN=mannequin_mat()
    return FG.MQ.SKIN
def person(name, kind='shirt', top=(0.85,0.85,0.83), bottom=(0.16,0.15,0.14), shoes='shoes01', face='mannequin', tone=(0.13,0.065,0.035), hair='short02'):
    _WANT_REAL[0]=(face=='real')
    a=_person_v2(name,kind,top,bottom,shoes)
    _WANT_REAL[0]=False; FG.MQ.REAL_HEAD=False
    if face=='real': real_face(name,a,tone,hair=hair)
    else: mannequin_head(name)
    return a

# ---- v4: loose, natural walking (Rajiv: "They are not army", no marching in the same position)
def loose_pose(phase, k=1.0, arm_k=None, case_hand=None, yaw=0.0, pitch=0.0, lean=0.0, twist=0.0, rng=None):
    """walk_pose with its own stride, arm swing, head turn (yaw, + = to his left), head tilt (pitch, + = looks down),
    forward lean and a small chest twist, so no two men in the group move the same"""
    P=walk_pose(phase, case_hand=case_hand, k=k)
    ak=k if arm_k is None else arm_k
    s=math.sin(phase*2*math.pi)*ak
    if case_hand!='L': P['uarm.L']=('aim',(0.16, 0.3*s,-1)); P['farm.L']=('aim',(0.07,-0.15+0.35*s,-1))
    if case_hand!='R': P['uarm.R']=('aim',(-0.16,-0.3*s,-1)); P['farm.R']=('aim',(-0.07,-0.15-0.35*s,-1))
    if lean: P['spine']=('rot',(1,0,0),-lean)
    if twist: P['chest']=('rot',(0,0,1),twist)
    if yaw or pitch:
        P['neck']=('rot',(0,0,1),yaw*0.4)
        P['head']=('rot',(0,0,1),yaw*0.6)
    return P
def pose_extra(arm, yaw=0.0, pitch=0.0):
    """apply head yaw and pitch after the walk pose (pose() takes one spec per bone)"""
    sp={}
    if pitch: sp['head']=('rot',(1,0,0),-pitch)
    if sp: FG.MQ.pose(arm,sp)

# ---- v6: fingers (Rajiv: "you cannot control fingers properly"). The shared rig had no finger bones and the hands were
# curled by bending the mesh, which crumpled them. Here every figure gets 15 finger bones per hand, skinned with the rest
# of the body, and the fingers are posed with them: relaxed by default, closed round a handle, or cupped round a box.
import numpy as _np
_MQ=FG.MQ
if not any(b[0].startswith('fg') for b in _MQ.BONES):
    for _s in 'lr':
        _X=_s.upper()
        for _f in range(1,6):
            for _j in (1,2,3):
                _MQ.BONES.append((f'fg{_f}{_j}.{_X}', f'{_s}-finger-{_f}-{_j}', f'{_s}-finger-{_f}-{_j+1}', f'hand.{_X}' if _j==1 else f'fg{_f}{_j-1}.{_X}'))
def _fg_init():
    if FG._ready: return
    _MQ.morph({**_MQ.MALE, 'macrodetails/universal-male-young-maxmuscle-averageweight': 0.25})
    _MQ.scale_hands(0.88)                     # no mesh curl: fingers are posed with bones now
    FG.V_mh=_np.stack([_MQ._V[:,0],_MQ._V[:,2],-_MQ._V[:,1]],1); FG._ready=True
FG.init=_fg_init
_FAX={}
def _finger_axes():
    if _FAX: return _FAX
    J=_MQ.J
    for s in 'lr':
        jt=lambda f,j: Vector(J[f'{s}-finger-{f}-{j}']); hand=Vector(J[f'{s}-hand'])
        across=jt(2,1)-jt(5,1); along=jt(3,1)-hand; n=across.cross(along).normalized()
        if (jt(1,4)-hand).dot(n)<0: n=-n
        for f in range(2,6):
            fd=jt(f,4)-jt(f,1); ax=fd.cross(n).normalized()
            tip=jt(f,4)-jt(f,1); 
            from mathutils import Quaternion as _Q
            if (_Q(ax,0.3)@tip - tip).dot(n)<0: ax=-ax
            _FAX[(s,f)]=ax
        c=jt(1,1); ax=(jt(1,4)-c).cross(jt(2,2)-c).normalized(); _FAX[(s,1)]=ax
    return _FAX
FINGER_ANG={2:(30,45,25),3:(34,50,28),4:(38,55,30),5:(44,60,32)}
THUMB_ANG=(32,18,18)
def pose_fingers(arm, side, curl=0.45, tcurl=0.45, spread=0.0):
    """bend the fingers of one hand with bones. curl 0.45 relaxed, ~1.3 closed round a handle; tcurl the thumb"""
    X=side.upper(); s=side.lower(); ax=_finger_axes()
    pb=arm.pose.bones['hand.'+X]; Rh=(pb.matrix.to_3x3()@arm.data.bones['hand.'+X].matrix_local.to_3x3().inverted())
    sp={}
    for f in range(2,6):
        a=Rh@ax[(s,f)]
        for j in (1,2,3): sp[f'fg{f}{j}.{X}']=('rot',tuple(a),FINGER_ANG[f][j-1]*curl)
    a=Rh@ax[(s,1)]
    for j in (1,2,3): sp[f'fg1{j}.{X}']=('rot',tuple(a),THUMB_ANG[j-1]*tcurl)
    FG.MQ.pose(arm,sp)
_place_v5=place
def place(arm, loc, rz, pose=None):
    if pose:
        for pbn in arm.pose.bones:
            if pbn.name.startswith('fg'): pbn.matrix_basis=Matrix.Identity(4)
    r=_place_v5(arm,loc,rz,pose)
    if 'fg11.L' in arm.pose.bones:
        for side in 'lr':
            c=tuple(arm.get('grip_'+side,(0.45,0.45))); pose_fingers(arm,side,c[0],c[1])
        bpy.context.view_layer.update()
    return r
_person_v4=person
def person(name, kind='shirt', top=(0.85,0.85,0.83), bottom=(0.16,0.15,0.14), shoes='shoes01', face='mannequin', tone=(0.13,0.065,0.035), hair='short02', grip=None):
    a=_person_v4(name,kind,top,bottom,shoes,face=face,tone=tone,hair=hair)
    for side,c in (grip or {}).items(): a['grip_'+side.lower()]=c if isinstance(c,tuple) else (c,0.5)
    return a
CARRY_CURL=(1.35,0.9); BOX_CURL=(0.75,0.5)
_carry_v5=carry
def carry(arm, model='briefcase_classic', side='R', size=0.44):
    """briefcase hanging from the hand, its handle inside the closed fingers"""
    e=_carry_v5(arm,model,side,size)
    pbn='fg32.'+side
    if pbn in arm.pose.bones:
        P_=arm.pose.bones; M_=arm.matrix_world
        pts=[M_@P_['fg31.'+side].head,M_@P_['fg32.'+side].head,M_@P_['fg33.'+side].head,M_@P_['fg33.'+side].tail]
        g=sum(pts,Vector((0,0,0)))/4; g.z+=0.0
        h=hand_pos(arm,side)
        lo,hi=bbox_objs([bpy.data.objects[n] for n in e['parts']])
        cx=(lo.x+hi.x)/2; cy=(lo.y+hi.y)/2
        e.location.x+=g.x-cx; e.location.y+=g.y-cy; e.location.z+=(g.z+0.012)-hi.z
        bpy.context.view_layer.update()
    return e

# ---- 16 Dec: a guard's revolver held in his closed hand by the leather holster, grip sticking out (close shots show the hand)
def gun_in_fist(arm, side='R'):
    from mathutils import Matrix as _M
    e=sf_model('revolver_38',(0,0,0),length=0.2); h=holster(e)
    bpy.context.view_layer.update()
    ms=[o for o in e.children_recursive if o.type=='MESH']
    lo,hi=bbox_objs(ms); sz=hi-lo; gc=(lo+hi)/2
    u=Vector((1,0,0)) if sz.x>sz.y else Vector((0,1,0))
    hc=h.matrix_world.translation.copy()
    if (hc-gc).dot(u)<0: u=-u                      # u points from the grip toward the barrel
    u=-u   # grip end toward the index finger: the grip sticks up out of the fist
    P_=arm.pose.bones; M_=arm.matrix_world; X=side.upper()
    pts=[M_@P_['fg31.'+X].head,M_@P_['fg32.'+X].head,M_@P_['fg33.'+X].head,M_@P_['fg33.'+X].tail]
    g=sum(pts,Vector((0,0,0)))/4
    fwd=((M_@P_['hand.'+X].tail)-(M_@P_['hand.'+X].head)).normalized()
    pb=P_['hand.'+X]; Rh=(pb.matrix.to_3x3()@arm.data.bones['hand.'+X].matrix_local.to_3x3().inverted())
    ax=(M_.to_3x3()@Rh@_finger_axes()[(side.lower(),3)]).normalized()
    z=Vector((0,0,1)); d=(-fwd-ax*(-fwd).dot(ax)).normalized()
    Bs=_M((u,z,u.cross(z))).transposed(); Bd=_M((ax,d,ax.cross(d))).transposed()
    R=(Bd@Bs.inverted()).to_4x4()
    E=bpy.data.objects.new('gunE',None); link(E)
    for o in (e,h):
        mw=o.matrix_world.copy(); o.parent=E; o.matrix_parent_inverse=_M.Identity(4); o.matrix_world=mw
    E.matrix_world=_M.Translation(g)@R@_M.Translation(-hc)
    bpy.context.view_layer.update()
    return E

# ---- 16 Dec: Rajiv: "Singh's character should have a moustache". A thick dark moustache along the upper lip,
# fitted to his real face by casting rays at it, then fixed to the head bone so it moves with him.
def add_moustache(arm, prefix='singh'):
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); sc=bpy.context.scene
    M,c=head_frame(arm); R=M.to_3x3().normalized(); hc=FG.MQ.J['head']+Vector((0,-0.012,0.045)); ec=eye_centres()
    ez=(ec[0].z+ec[1].z)/2-hc.z; ey=(ec[0].y+ec[1].y)/2-hc.y
    fwd=R@Vector((0,-1,0))
    def hit(lx,lz):
        o0=c+R@Vector((lx,ey-0.25,lz)); d=-fwd
        for _ in range(6):
            ok,loc,nrm,idx,ob,mx=sc.ray_cast(dg,o0,d)
            if not ok: return None
            if ob.name.startswith(prefix) and 'hair' not in ob.name: return loc+nrm*0.0025
            o0=loc+d*0.0005
        return None
    pts=[]
    for i in range(11):
        u=-1+2*i/10; lx=u*0.032; lz=ez-0.049-0.010*abs(u)**1.6      # ends droop a little
        p=hit(lx,lz)
        if p is not None: pts.append((p,u))
    if len(pts)<5: print('moustache: face not found'); return None
    cu=bpy.data.curves.new(prefix+'_moustache','CURVE'); cu.dimensions='3D'; cu.bevel_depth=0.0055; cu.bevel_resolution=4; cu.use_fill_caps=True
    sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1)
    for k,(p,u) in enumerate(pts):
        sp.points[k].co=(p.x,p.y,p.z,1); sp.points[k].radius=max(0.25,1.0-0.75*abs(u)**1.5)
    o=bpy.data.objects.new(prefix+'_moustache',cu); link(o)
    hm=bpy.data.materials.get('moustache') or mat('moustache',(0.018,0.013,0.01),0.55)
    cu.materials.append(hm)
    # make it a mesh (the dissolve in scene 05 works on meshes)
    bpy.context.view_layer.update(); me=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    mo=bpy.data.objects.new(prefix+'_moustache',me); link(mo); mo.matrix_world=o.matrix_world.copy()
    bpy.data.objects.remove(o); bpy.data.curves.remove(cu)
    for pg in me.polygons: pg.use_smooth=True
    _bone_child(arm,mo,'head'); return mo

# ---- 16 Dec night: Rajiv: "the whole looks plain, no textures, briefcase looks like plain paper, lit evenly".
# Real scanned (Poly Haven, CC0) leather and fabric on everything close to the camera.
def _leather(name='leather_case', tint=(0.55,0.32,0.17), scale=0.22):
    m=bpy.data.materials.get(name)
    if m: return m
    m=ph.tex_mat(name,'brown_leather',scale,tint=tint,vary=False)
    b=m.node_tree.nodes['Principled BSDF']; b.inputs['Coat Weight'].default_value=0.25; b.inputs['Coat Roughness'].default_value=0.35
    return m
def leatherize(e, tint=(0.55,0.32,0.17), name='leather_case'):
    """put grained leather on a model's non-metal parts (a briefcase's flat tan body)"""
    lm=_leather(name,tint)
    for o in [e]+list(e.children_recursive):
        if o.type!='MESH': continue
        for i,m in enumerate(o.data.materials):
            if m is None: continue
            nm=m.name.lower()
            if 'lock' in nm or 'metal' in nm or 'brass' in nm or 'gold' in nm: continue
            o.data.materials[i]=lm
def fabric_detail(obj, asset, reps=12.0, bump=0.35, mix=0.55, sheen=0.35):
    """woven fabric on a MakeHuman garment (UV mapped): weave in the colour, bump on top of the fold normals, cloth sheen"""
    d=os.path.join(ph.PH,asset,'textures'); g=sorted(glob.glob(os.path.join(d,'*_diff_2k*')) or glob.glob(os.path.join(d,'*diff*')))
    if not g: return
    for m in obj.data.materials:
        if m is None or m.get('fabric'): continue
        nt=m.node_tree; N=nt.nodes; L=nt.links; b=[n for n in N if n.type=='BSDF_PRINCIPLED'][0]
        uv=N.new('ShaderNodeUVMap'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(reps,reps,reps); L.new(uv.outputs[0],mp.inputs['Vector'])
        ti=N.new('ShaderNodeTexImage'); ti.image=bpy.data.images.load(g[0],check_existing=True); L.new(mp.outputs[0],ti.inputs['Vector'])
        bw=N.new('ShaderNodeRGBToBW'); L.new(ti.outputs['Color'],bw.inputs[0])
        rg=N.new('ShaderNodeMapRange'); rg.inputs['From Min'].default_value=0.15; rg.inputs['From Max'].default_value=0.75; rg.inputs['To Min'].default_value=0.78; rg.inputs['To Max'].default_value=1.12; L.new(bw.outputs[0],rg.inputs['Value'])
        lk=b.inputs['Base Color'].links
        if lk:
            src=lk[0].from_socket; mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=mix
            L.new(src,mx.inputs[6]); L.new(rg.outputs[0],mx.inputs[7]); L.new(mx.outputs[2],b.inputs['Base Color'])
        bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=0.002; L.new(bw.outputs[0],bp.inputs['Height'])
        nl=b.inputs['Normal'].links
        if nl: L.new(nl[0].from_socket,bp.inputs['Normal'])
        L.new(bp.outputs[0],b.inputs['Normal'])
        try: b.inputs['Sheen Weight'].default_value=sheen; b.inputs['Sheen Roughness'].default_value=0.45
        except Exception: pass
        m['fabric']=1
_person_v10=person
def person(name, kind='shirt', top=(0.85,0.85,0.83), bottom=(0.16,0.15,0.14), shoes='shoes01', face='mannequin', tone=(0.13,0.065,0.035), hair='short02', grip=None):
    a=_person_v10(name,kind,top,bottom,shoes,face=face,tone=tone,hair=hair,grip=grip)
    asset={'shirt':('rough_linen',11.0),'safari':('poly_wool_herringbone',9.0)}.get(kind)
    if asset:
        for o in bpy.data.objects:
            if o.type=='MESH' and o.name.startswith(name+'_male_casualsuit'): fabric_detail(o,asset[0],asset[1])
    return a
_carry_v10=carry
def carry(arm, model='briefcase_classic', side='R', size=0.44):
    e=_carry_v10(arm,model,side,size); leatherize(e); return e
def hero_light(arm, key=70, rim=110, col_key=(1.0,0.86,0.7), col_rim=(0.85,0.9,1.0)):
    """Singh's own light so he stands out: a soft key from the front-left and a rim from behind, both travel with him"""
    bpy.context.view_layer.update(); M=arm.matrix_world; h=M@Vector((0,0,1.55))
    out=[]
    for nm,W,col,loc,sz in (('hero_key',key,col_key,(-0.9,-1.3,1.9),0.7),('hero_rim',rim,col_rim,(0.7,1.1,2.1),0.4)):
        o=area(nm,W,sz,col,tuple(M@Vector(loc)),tuple(h))
        mw=o.matrix_world.copy(); o.parent=arm; o.matrix_parent_inverse=M.inverted(); o.matrix_world=mw; out.append(o)
    return out
# ---- 17 Dec: Singh's face from Rajiv's reference head sheet (8 views). Each view was warped (by face landmarks)
# onto this code-built head as seen from the same direction; here each skin/hair vertex gets that view's
# projection as a UV map and a weight for how squarely it faces that view, and the shader blends the photos.
PFACE='/home/user/raid/assets/singh_face'
PF_W={'f':1.0,'l45':0.85,'r45':0.85,'l90':0.0,'r90':0.0,'b':0.7}
def _pf_shader(m, views, img_dir, tag, base_col=None, hair=False):
    import json as _j
    m=m.copy(); m.name=tag; nt=m.node_tree; N=nt.nodes; L=nt.links; b=[n for n in N if n.type=='BSDF_PRINCIPLED'][0]
    bi=b.inputs['Base Color']
    if base_col is not None:
        rgb=N.new('ShaderNodeRGB'); rgb.outputs[0].default_value=(*base_col,1); base=rgb.outputs[0]
    elif bi.links: base=bi.links[0].from_socket
    else:
        rgb=N.new('ShaderNodeRGB'); rgb.outputs[0].default_value=bi.default_value; base=rgb.outputs[0]
    num=None; den=None
    for v in views:
        uv=N.new('ShaderNodeUVMap'); uv.uv_map='pf_'+v
        ti=N.new('ShaderNodeTexImage'); ti.image=bpy.data.images.load(os.path.join(img_dir,'w_%s.png'%v),check_existing=True); ti.extension='CLIP'
        ti.image.colorspace_settings.name='sRGB'; L.new(uv.outputs[0],ti.inputs['Vector'])
        at=N.new('ShaderNodeAttribute'); at.attribute_name='pfw_'+v
        w=N.new('ShaderNodeMath'); w.operation='MULTIPLY'; L.new(at.outputs['Fac'],w.inputs[0]); L.new(ti.outputs['Alpha'],w.inputs[1])
        if hair:   # on the hair, only take the photo where it shows dark hair (not his forehead or the backdrop)
            bw=N.new('ShaderNodeRGBToBW'); L.new(ti.outputs['Color'],bw.inputs[0])
            hm=N.new('ShaderNodeMapRange'); hm.inputs['From Min'].default_value=0.16; hm.inputs['From Max'].default_value=0.05; L.new(bw.outputs[0],hm.inputs['Value'])
            w2=N.new('ShaderNodeMath'); w2.operation='MULTIPLY'; L.new(w.outputs[0],w2.inputs[0]); L.new(hm.outputs[0],w2.inputs[1]); w=w2
        sc=N.new('ShaderNodeVectorMath'); sc.operation='SCALE'; L.new(ti.outputs['Color'],sc.inputs[0]); L.new(w.outputs[0],sc.inputs['Scale'])
        if num is None: num=sc.outputs[0]; den=w.outputs[0]
        else:
            a1=N.new('ShaderNodeVectorMath'); a1.operation='ADD'; L.new(num,a1.inputs[0]); L.new(sc.outputs[0],a1.inputs[1]); num=a1.outputs[0]
            a2=N.new('ShaderNodeMath'); a2.operation='ADD'; L.new(den,a2.inputs[0]); L.new(w.outputs[0],a2.inputs[1]); den=a2.outputs[0]
    mx_=N.new('ShaderNodeMath'); mx_.operation='MAXIMUM'; mx_.inputs[1].default_value=1e-4; L.new(den,mx_.inputs[0])
    inv=N.new('ShaderNodeMath'); inv.operation='DIVIDE'; inv.inputs[0].default_value=1.0; L.new(mx_.outputs[0],inv.inputs[1])
    col=N.new('ShaderNodeVectorMath'); col.operation='SCALE'; L.new(num,col.inputs[0]); L.new(inv.outputs[0],col.inputs['Scale'])
    fac=N.new('ShaderNodeMath'); fac.operation='MULTIPLY'; fac.use_clamp=True; fac.inputs[1].default_value=4.0; L.new(den,fac.inputs[0])
    mix=N.new('ShaderNodeMix'); mix.data_type='RGBA'; L.new(fac.outputs[0],mix.inputs[0]); L.new(base,mix.inputs[6]); L.new(col.outputs[0],mix.inputs[7])
    L.new(mix.outputs[2],bi)
    if hair:
        b.inputs['Roughness'].default_value=0.75
        if 'Specular IOR Level' in b.inputs:
            for lk in list(b.inputs['Specular IOR Level'].links): L.remove(lk)
            b.inputs['Specular IOR Level'].default_value=0.25
        for nm_ in ('Sheen Weight','Anisotropic'):
            if nm_ in b.inputs: b.inputs[nm_].default_value=0.0
        for lk in list(b.inputs['Roughness'].links): L.remove(lk)
        if 'Coat Weight' in b.inputs: b.inputs['Coat Weight'].default_value=0.0
    return m
def photo_face(name, arm, img_dir=PFACE, power=5.0, neck_z=1.40, skin=(0.52,0.27,0.18), hair_col=(0.008,0.0065,0.006)):
    import json as _j, numpy as _np
    cams=_j.load(open(os.path.join(img_dir,'cams.json')))
    sv=(arm.location.copy(),arm.rotation_euler.copy())
    arm.location=(0,0,FOOT); arm.rotation_euler=(0,0,0)
    subs=[]
    for o in bpy.data.objects:
        for m_ in getattr(o,'modifiers',[]):
            if m_.type=='SUBSURF' and m_.show_viewport: m_.show_viewport=False; subs.append(m_)
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
    hair=[o for o in bpy.data.objects if o.name.startswith(name+'_') and o.type=='MESH' and ('short' in o.name or 'hair' in o.name)]
    eyes=[o for o in bpy.data.objects if o.name.startswith(name+'_high-poly')]
    targets=[bpy.data.objects[name]]+eyes
    # the hair cap stays plain dark and matte under real strands (painted photo hair looked bad - Rajiv),
    # and is trimmed back to his own hairline: cap vertices that the front photos show as skin are removed
    hm=bpy.data.materials.get(name+'_haircap') or mat(name+'_haircap',hair_col,0.9)
    import numpy as _np, bmesh as _bm
    imgs={}
    for v in ('f','l45','r45'):
        im=bpy.data.images.load(os.path.join(img_dir,'w_%s.png'%v),check_existing=True); W_,H_=im.size
        imgs[v]=(_np.array(im.pixels[:]).reshape(H_,W_,4),W_,H_)
    for o in hair:
        e=o.evaluated_get(dg); me=e.to_mesh(); M=o.matrix_world; N3=M.to_3x3().inverted().transposed()
        kill=set()
        for i,vv in enumerate(me.vertices):
            p=M@vv.co; n=(N3@vv.normal).normalized(); best=None
            for v,(px,W_,H_) in imgs.items():
                c=cams[v]; R3=Matrix(c['mat']); right=R3.col[0]; up=R3.col[1]; back=R3.col[2]; loc=Vector(c['loc']); OS=c['os']
                f_=n.dot(back)
                if f_<0.35: continue
                d=p-loc; u=d.dot(right)/OS+0.5; w_=d.dot(up)/OS+0.5
                x=int(u*W_); y=int(w_*H_)
                if 0<=x<W_ and 0<=y<H_ and (best is None or f_>best[0]): best=(f_,px[y,x])
            if best is not None:
                rgba_=best[1]; lum=0.2126*rgba_[0]+0.7152*rgba_[1]+0.0722*rgba_[2]
                warm=rgba_[0]-rgba_[1]>0.07 and rgba_[0]>0.35        # skin, not a grey highlight on the hair
                if rgba_[3]>0.5 and warm and p.z<1.725: kill.add(i)
        e.to_mesh_clear()
        if kill:
            bm=_bm.new(); bm.from_mesh(o.data); bm.verts.ensure_lookup_table()
            _bm.ops.delete(bm,geom=[bm.verts[i] for i in kill if i<len(bm.verts)],context='VERTS'); bm.to_mesh(o.data); bm.free()
        print('haircap trimmed',o.name,len(kill))
        o.data.materials.clear(); o.data.materials.append(hm)
    for o in targets:
        e=o.evaluated_get(dg); me=e.to_mesh(); M=o.matrix_world; N3=M.to_3x3().inverted().transposed()
        P=[M@v.co for v in me.vertices]; Nn=[(N3@v.normal).normalized() for v in me.vertices]
        e.to_mesh_clear()
        md=o.data
        for v,c in cams.items():
            R3=Matrix(c['mat']); right=R3.col[0]; up=R3.col[1]; back=R3.col[2]; loc=Vector(c['loc']); OS=c['os']
            uvl=md.uv_layers.get('pf_'+v) or md.uv_layers.new(name='pf_'+v)
            at=md.attributes.get('pfw_'+v) or md.attributes.new('pfw_'+v,'FLOAT','POINT')
            us=[];ws=[]
            for p,n in zip(P,Nn):
                d=p-loc; us.append((d.dot(right)/OS+0.5, d.dot(up)/OS+0.5))
                w=max(0.0,n.dot(back))**power*PF_W.get(v,0.5)
                w*=max(0.0,min(1.0,(p.z-neck_z)/0.07))      # fade out down the neck
                ws.append(w)
            for i,w in enumerate(ws): at.data[i].value=w
            for lp in md.loops: uvl.data[lp.index].uv=us[lp.vertex_index]
        ish=o in hair; isb=(o.name==name)
        for i,m in enumerate(md.materials):
            if m is not None: md.materials[i]=_pf_shader(m,list(cams.keys()),img_dir,m.name+'_pf_'+name,base_col=hair_col if ish else (skin if isb else None),hair=ish)
    for m_ in subs: m_.show_viewport=True
    for o in bpy.data.objects:
        if o.name.startswith(name+'_eyebrow'): o.hide_render=True     # his own brows are in the photos
    arm.location,arm.rotation_euler=sv; bpy.context.view_layer.update()
    arm['photo_face']=1
_add_moustache_v1=add_moustache
def add_moustache(arm):
    if arm.get('photo_face'): return None      # the reference photos already carry his moustache
    return _add_moustache_v1(arm)
def hair_strands(name, count=8000, length=0.018, children=24, col_melanin=0.97):
    """real strands on top of the hair cap (Rajiv: painted hair "looks bad"): short hair combed back, black-brown"""
    em=[o for o in bpy.data.objects if o.name.startswith(name+'_') and o.type=='MESH' and ('short' in o.name or 'hair' in o.name)]
    if not em: return None
    o=em[0]
    ps=o.modifiers.new('strands','PARTICLE_SYSTEM'); P=ps.particle_system.settings
    P.type='HAIR'; P.count=count; P.hair_length=length; P.hair_step=6; P.render_step=6; P.display_step=3
    P.use_advanced_hair=True; P.emit_from='FACE'; P.use_emit_random=True
    # advanced hair takes its length from these speeds (metres): a little out from the scalp, mostly back
    k=length/2.7; P.normal_factor=0.4*k; P.object_align_factor=(0.0,0.55*k,-0.08*k)   # (measured: strands come out ~4.5x the speed sum)
    P.factor_random=0.06*k
    P.child_type='INTERPOLATED'; P.child_percent=4; P.rendered_child_count=children
    P.clump_factor=0.35; P.clump_shape=0.1; P.child_length=1.0; P.child_length_threshold=0.15
    P.roughness_1=0.0015; P.roughness_1_size=1.0; P.roughness_endpoint=0.002; P.roughness_2=0.001; P.child_radius=0.006
    if hasattr(P,'radius_scale'): P.radius_scale=0.00035
    if hasattr(P,'root_radius'): P.root_radius=1.0; P.tip_radius=0.25
    m=bpy.data.materials.new(name+'_strands'); nt=m.node_tree; N=nt.nodes
    N.remove(N['Principled BSDF'])
    hb=N.new('ShaderNodeBsdfHairPrincipled')
    try: hb.parametrization='MELANIN'
    except Exception: pass
    for k,v in (('Melanin',col_melanin),('Melanin Redness',0.08),('Roughness',0.55),('Radial Roughness',0.7),('Coat',0.0)):
        if k in hb.inputs: hb.inputs[k].default_value=v
    nt.links.new(hb.outputs[0],N['Material Output'].inputs['Surface'])
    o.data.materials.append(m); P.material=len(o.data.materials)
    return ps

def matte_cloth(obj, crease=0.5, weave_bump=0.9):
    """cotton drill, not plastic (Rajiv): fully rough, low shine, soft cloth sheen, big soft creases and a visible weave"""
    for m in obj.data.materials:
        if m is None: continue
        nt=m.node_tree; N=nt.nodes; L=nt.links; b=[n for n in N if n.type=='BSDF_PRINCIPLED'][0]
        for k,v in (('Roughness',0.92),('Specular IOR Level',0.18),('Sheen Weight',0.55),('Sheen Roughness',0.6),('Coat Weight',0.0)):
            if k in b.inputs:
                for lk in list(b.inputs[k].links): L.remove(lk)
                b.inputs[k].default_value=v
        for n in N:
            if n.type=='BUMP': n.inputs['Strength'].default_value=weave_bump
        # big soft creases on top of whatever normal is there
        tc=N.new('ShaderNodeTexCoord'); nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=9.0; nz.inputs['Detail'].default_value=3.0
        if 'Distortion' in nz.inputs: nz.inputs['Distortion'].default_value=0.6
        L.new(tc.outputs['Object'],nz.inputs['Vector'])
        bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=crease; bp.inputs['Distance'].default_value=0.01
        L.new(nz.outputs['Fac'],bp.inputs['Height'])
        nl=b.inputs['Normal'].links
        if nl: L.new(nl[0].from_socket,bp.inputs['Normal'])
        L.new(bp.outputs['Normal'],b.inputs['Normal'])
