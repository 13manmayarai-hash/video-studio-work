"""Poly Haven CC0 assets: scanned textures and props (polyhaven.com, CC0, no credit needed)."""
import bpy, os, glob, math
from mathutils import Vector
PH='/home/user/dl/ph'
def _img(path, noncolor=False):
    im=bpy.data.images.load(path, check_existing=True)
    if noncolor: im.colorspace_settings.name='Non-Color'
    return im
def tex_mat(name, asset, scale=1.0, tint=None, rough_mul=1.0, bump=1.0, value=1.0, vary=True):
    """box-projected material from a Poly Haven texture set; scale = metres per tile.
    v18: 2k maps when present, AO from the ARM map, stronger relief, large-scale grime variation so tiling never repeats."""
    d=os.path.join(PH,asset,'textures')
    def f(k):
        g=sorted(glob.glob(os.path.join(d,f'*{k}*')))
        two=[x for x in g if '_2k' in x]
        return (two or g or [None])[0]
    m=bpy.data.materials.new(name); nt=m.node_tree; N=nt.nodes; L=nt.links
    b=N['Principled BSDF']
    tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); L.new(tc.outputs['Object'],mp.inputs['Vector'])
    mp.inputs['Scale'].default_value=(1/scale,1/scale,1/scale)
    def tex(path,nc):
        t=N.new('ShaderNodeTexImage'); t.image=_img(path,nc); t.projection='BOX'; t.projection_blend=0.25; L.new(mp.outputs['Vector'],t.inputs['Vector']); return t
    ap=f('_arm'); ta=None
    if ap: ta=tex(ap,True); sp=N.new('ShaderNodeSeparateColor'); L.new(ta.outputs['Color'],sp.inputs[0])
    dp=f('_diff') or f('diffuse') or f('albedo') or f('_col')
    if dp:
        td=tex(dp,False); out=td.outputs['Color']
        if tint or value!=1.0:
            mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=1.0
            L.new(out,mx.inputs[6]); c=tint or (1,1,1); mx.inputs[7].default_value=(c[0]*value,c[1]*value,c[2]*value,1); out=mx.outputs[2]
        if ta is not None:   # ambient occlusion darkens cracks and grout
            ao=N.new('ShaderNodeMix'); ao.data_type='RGBA'; ao.blend_type='MULTIPLY'; ao.inputs[0].default_value=0.85
            L.new(out,ao.inputs[6]); L.new(sp.outputs[0],ao.inputs[7]); out=ao.outputs[2]
        if vary:   # big soft grime/fade patches, world space, so repeats don't show
            gc=N.new('ShaderNodeTexCoord'); nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=0.35; nz.inputs['Detail'].default_value=4.0
            L.new(gc.outputs['Object'],nz.inputs['Vector'])
            rm=N.new('ShaderNodeMapRange'); rm.inputs['From Min'].default_value=0.3; rm.inputs['From Max'].default_value=0.7; rm.inputs['To Min'].default_value=0.72; rm.inputs['To Max'].default_value=1.08
            L.new(nz.outputs['Fac'],rm.inputs['Value'])
            gm=N.new('ShaderNodeMix'); gm.data_type='RGBA'; gm.blend_type='MULTIPLY'; gm.inputs[0].default_value=1.0
            cc=N.new('ShaderNodeCombineColor'); [L.new(rm.outputs[0],cc.inputs[k]) for k in range(3)]
            L.new(out,gm.inputs[6]); L.new(cc.outputs[0],gm.inputs[7]); out=gm.outputs[2]
        L.new(out,b.inputs['Base Color'])
    rp=f('_rough')
    if rp:
        tr=tex(rp,True); mm=N.new('ShaderNodeMath'); mm.operation='MULTIPLY'; mm.inputs[1].default_value=rough_mul; L.new(tr.outputs['Color'],mm.inputs[0]); L.new(mm.outputs[0],b.inputs['Roughness'])
    elif ta is not None:
        mm=N.new('ShaderNodeMath'); mm.operation='MULTIPLY'; mm.inputs[1].default_value=rough_mul; L.new(sp.outputs[1],mm.inputs[0]); L.new(mm.outputs[0],b.inputs['Roughness'])
        L.new(sp.outputs[2],b.inputs['Metallic'])
    np_=f('_nor_gl')
    if np_:
        tn=tex(np_,True); nm=N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value=1.6*bump; L.new(tn.outputs['Color'],nm.inputs['Color']); L.new(nm.outputs[0],b.inputs['Normal'])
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
