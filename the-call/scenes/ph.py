"""Poly Haven CC0 assets: scanned textures and props (polyhaven.com, CC0, no credit needed)."""
import bpy, os, glob, math
from mathutils import Vector
PH='/home/user/dl/ph'
def _img(path, noncolor=False):
    im=bpy.data.images.load(path, check_existing=True)
    if noncolor: im.colorspace_settings.name='Non-Color'
    return im
def tex_mat(name, asset, scale=1.0, tint=None, rough_mul=1.0, bump=1.0, value=1.0):
    """box-projected material from a Poly Haven texture set; scale = metres per tile"""
    d=os.path.join(PH,asset,'textures')
    f=lambda k: (glob.glob(os.path.join(d,f'*{k}*')) or [None])[0]
    m=bpy.data.materials.new(name); nt=m.node_tree; N=nt.nodes; L=nt.links
    b=N['Principled BSDF']
    tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); L.new(tc.outputs['Object'],mp.inputs['Vector'])
    mp.inputs['Scale'].default_value=(1/scale,1/scale,1/scale)
    def tex(path,nc):
        t=N.new('ShaderNodeTexImage'); t.image=_img(path,nc); t.projection='BOX'; t.projection_blend=0.25; L.new(mp.outputs['Vector'],t.inputs['Vector']); return t
    dp=f('_diff') or f('diffuse')
    if dp:
        td=tex(dp,False); out=td.outputs['Color']
        if tint or value!=1.0:
            mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1.0
            L.new(out,mx.inputs[6]); c=tint or (1,1,1); mx.inputs[7].default_value=(c[0]*value,c[1]*value,c[2]*value,1); out=mx.outputs[2]
        L.new(out,b.inputs['Base Color'])
    rp=f('_rough'); ap=f('_arm')
    if rp:
        tr=tex(rp,True); mm=N.new('ShaderNodeMath'); mm.operation='MULTIPLY'; mm.inputs[1].default_value=rough_mul; L.new(tr.outputs['Color'],mm.inputs[0]); L.new(mm.outputs[0],b.inputs['Roughness'])
    elif ap:
        ta=tex(ap,True); sp=N.new('ShaderNodeSeparateColor'); L.new(ta.outputs['Color'],sp.inputs[0])
        mm=N.new('ShaderNodeMath'); mm.operation='MULTIPLY'; mm.inputs[1].default_value=rough_mul; L.new(sp.outputs[1],mm.inputs[0]); L.new(mm.outputs[0],b.inputs['Roughness'])
        L.new(sp.outputs[2],b.inputs['Metallic'])
    np_=f('_nor_gl')
    if np_:
        tn=tex(np_,True); nm=N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value=bump; L.new(tn.outputs['Color'],nm.inputs['Color']); L.new(nm.outputs[0],b.inputs['Normal'])
    return m
def model(asset, loc=(0,0,0), rot=(0,0,0), scale=1.0, name=None, parent=None):
    """import a Poly Haven gltf prop under an empty; returns the empty"""
    g=glob.glob(os.path.join(PH,asset,'*.gltf'))[0]
    before=set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=g)
    new=[o for o in bpy.data.objects if o not in before]
    e=bpy.data.objects.new(name or asset,None); bpy.context.scene.collection.objects.link(e)
    for o in new:
        if o.parent is None: o.parent=e
    e.location=loc; e.rotation_euler=[math.radians(a) for a in rot]; e.scale=(scale,scale,scale)
    if parent: e.parent=parent
    bpy.context.view_layer.update()
    return e
def bbox(e):
    pts=[]
    for o in [e]+list(e.children_recursive):
        if o.type=='MESH': pts+= [o.matrix_world@Vector(c) for c in o.bound_box]
    mn=Vector((min(p.x for p in pts),min(p.y for p in pts),min(p.z for p in pts))); mx=Vector((max(p.x for p in pts),max(p.y for p in pts),max(p.z for p in pts)))
    return mn,mx
def hdri_world(asset, strength=1.0, rot_z=0.0):
    """Poly Haven CC0 sky as the world light"""
    p=glob.glob(os.path.join(PH,asset,'*.hdr'))[0]
    w=bpy.data.worlds.new('phsky'); nt=w.node_tree; N=nt.nodes; L=nt.links
    bg=N['Background']; te=N.new('ShaderNodeTexEnvironment'); te.image=bpy.data.images.load(p)
    tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value=(0,0,math.radians(rot_z))
    L.new(tc.outputs['Generated'],mp.inputs['Vector']); L.new(mp.outputs['Vector'],te.inputs['Vector']); L.new(te.outputs['Color'],bg.inputs['Color'])
    bg.inputs['Strength'].default_value=strength; bpy.context.scene.world=w; return w
