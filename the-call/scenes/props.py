import bpy, bmesh, math
from mathutils import Vector, Matrix
from common import mat
def link(o): bpy.context.scene.collection.objects.link(o); return o
def box(name, size, loc, m=None, bevel=0.0, rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(size=1, location=loc, rotation=rot)
    o=bpy.context.object; o.name=name; o.scale=size
    bpy.ops.object.transform_apply(scale=True)
    if bevel:
        b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=3; b.limit_method='ANGLE'
    if m: o.data.materials.append(m)
    return o
def cyl(name, r, d, loc, m=None, rot=(0,0,0), verts=32):
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d, location=loc, rotation=rot, vertices=verts)
    o=bpy.context.object; o.name=name
    if m: o.data.materials.append(m)
    return o
def wood_mat(name, c1=(0.09,0.04,0.018), c2=(0.2,0.1,0.045), scale=3.0, rough=0.35):
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links
    b=N['Principled BSDF']; b.inputs['Roughness'].default_value=rough
    tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale*0.25,scale*0.25,scale*4)
    L.new(tc.outputs['Object'],mp.inputs[0])
    nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=2.0; nz.inputs['Detail'].default_value=6
    L.new(mp.outputs[0],nz.inputs[0])
    wv=N.new('ShaderNodeTexWave'); wv.inputs['Scale'].default_value=2.2; wv.inputs['Distortion'].default_value=7; wv.inputs['Detail'].default_value=3
    wv.wave_type='RINGS'
    L.new(mp.outputs[0],wv.inputs[0])
    mix=N.new('ShaderNodeMath'); mix.operation='MULTIPLY'; L.new(wv.outputs['Fac'],mix.inputs[0]); L.new(nz.outputs['Fac'],mix.inputs[1])
    cr=N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(*c1,1); cr.color_ramp.elements[1].color=(*c2,1)
    L.new(mix.outputs[0],cr.inputs[0]); L.new(cr.outputs[0],b.inputs['Base Color'])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=0.08; L.new(mix.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    return m
def noisy_mat(name, base, var=0.15, scale=40, rough=0.8, bump=0.1):
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links
    b=N['Principled BSDF']; b.inputs['Roughness'].default_value=rough
    nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=scale; nz.inputs['Detail'].default_value=8
    cr=N.new('ShaderNodeValToRGB')
    cr.color_ramp.elements[0].color=(*[c*(1-var) for c in base],1); cr.color_ramp.elements[1].color=(*[min(1,c*(1+var)) for c in base],1)
    L.new(nz.outputs['Fac'],cr.inputs[0]); L.new(cr.outputs[0],b.inputs['Base Color'])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; L.new(nz.outputs['Fac'],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    return m
def tube(name, pts, r, m=None, seg=6, uv=True):
    """mesh tube along points; UV u = arc length fraction"""
    bm=bmesh.new(); rings=[]
    n=len(pts); L=[0.0]
    for i in range(1,n): L.append(L[-1]+(pts[i]-pts[i-1]).length)
    tot=L[-1] or 1
    up=Vector((0,0,1))
    for i,p in enumerate(pts):
        t=(pts[min(n-1,i+1)]-pts[max(0,i-1)]).normalized()
        a=t.cross(up)
        if a.length<1e-4: a=t.cross(Vector((1,0,0)))
        a.normalize(); b2=t.cross(a)
        rings.append([bm.verts.new(p+(a*math.cos(2*math.pi*k/seg)+b2*math.sin(2*math.pi*k/seg))*r) for k in range(seg)])
    uvl=bm.loops.layers.uv.new()
    for i in range(n-1):
        for k in range(seg):
            f=bm.faces.new((rings[i][k],rings[i][(k+1)%seg],rings[i+1][(k+1)%seg],rings[i+1][k]))
            for lp,(u,v) in zip(f.loops,[(L[i]/tot,k/seg),(L[i]/tot,(k+1)/seg),(L[i+1]/tot,(k+1)/seg),(L[i+1]/tot,k/seg)]):
                lp[uvl].uv=(u,v)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(name,me); link(o)
    for p in me.polygons: p.use_smooth=True
    if m: me.materials.append(m)
    return o
def coil_points(A, B, sag=0.15, coil_r=0.007, pitch=0.0045, mid=None):
    A=Vector(A); B=Vector(B)
    M=Vector(mid) if mid else (A+B)/2+Vector((0,0,-sag))
    # quadratic bezier path
    path=[]; K=400
    for i in range(K+1):
        t=i/K; path.append((1-t)**2*A+2*(1-t)*t*M+t*t*B)
    length=sum((path[i+1]-path[i]).length for i in range(K))
    turns=int(length/pitch); N=turns*10
    out=[]
    up=Vector((0,0,1))
    for j in range(N+1):
        t=j/N; idx=t*K; i=min(K-1,int(idx)); f=idx-i
        p=path[i].lerp(path[i+1],f); tg=(path[i+1]-path[i]).normalized()
        a=tg.cross(up); 
        if a.length<1e-4: a=tg.cross(Vector((1,0,0)))
        a.normalize(); b2=tg.cross(a)
        ang=2*math.pi*j/10
        e=min(1,t*30,(1-t)*30)  # straight ends
        out.append(p+(a*math.cos(ang)+b2*math.sin(ang))*coil_r*e)
    return out
def gold_cord_mat(name='cord'):
    """black rubber cord with travelling gold pulses. inputs: node 'phase' value, 'glow' value"""
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links
    b=N['Principled BSDF']; b.inputs['Base Color'].default_value=(0.012,0.012,0.012,1); b.inputs['Roughness'].default_value=0.35
    b.inputs['Emission Color'].default_value=(1.0,0.5,0.1,1)
    uvn=N.new('ShaderNodeUVMap'); sep=N.new('ShaderNodeSeparateXYZ'); L.new(uvn.outputs[0],sep.inputs[0])
    ph=N.new('ShaderNodeValue'); ph.name='phase'; ph.outputs[0].default_value=0
    gl=N.new('ShaderNodeValue'); gl.name='glow'; gl.outputs[0].default_value=0
    base=N.new('ShaderNodeValue'); base.name='base'; base.outputs[0].default_value=0
    sub=N.new('ShaderNodeMath'); sub.operation='SUBTRACT'; L.new(sep.outputs[0],sub.inputs[0]); L.new(ph.outputs[0],sub.inputs[1])
    mul=N.new('ShaderNodeMath'); mul.operation='MULTIPLY'; mul.inputs[1].default_value=6.0; L.new(sub.outputs[0],mul.inputs[0])
    fr=N.new('ShaderNodeMath'); fr.operation='FRACT'; L.new(mul.outputs[0],fr.inputs[0])
    pw=N.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=8.0; L.new(fr.outputs[0],pw.inputs[0])
    m2=N.new('ShaderNodeMath'); m2.operation='MULTIPLY'; L.new(pw.outputs[0],m2.inputs[0]); L.new(gl.outputs[0],m2.inputs[1])
    ad=N.new('ShaderNodeMath'); ad.operation='ADD'; L.new(m2.outputs[0],ad.inputs[0]); L.new(base.outputs[0],ad.inputs[1])
    L.new(ad.outputs[0],b.inputs['Emission Strength'])
    return m
def phone(loc, rot_z=0.0, cord_end=None, handset_on=True):
    """Black rotary desk phone. Returns dict of objects. base front faces -Y."""
    bak=mat('bakelite',(0.008,0.008,0.009),0.18); bak.node_tree.nodes['Principled BSDF'].inputs['Coat Weight'].default_value=0.6
    chrome=mat('chrome',(0.8,0.8,0.8),0.15,metal=1.0)
    white=mat('dialwhite',(0.75,0.72,0.66),0.4)
    root=bpy.data.objects.new('phone',None); link(root); root.location=loc; root.rotation_euler=(0,0,rot_z)
    # base: tapered body
    bm=bmesh.new(); W,D,H=0.2,0.23,0.085
    bot=[(-W/2,-D/2,0),(W/2,-D/2,0),(W/2,D/2,0),(-W/2,D/2,0)]
    top=[(-W*0.38,-D*0.22,H),(W*0.38,-D*0.22,H),(W*0.38,D*0.42,H*1.05),(-W*0.38,D*0.42,H*1.05)]
    vb=[bm.verts.new(v) for v in bot]; vt=[bm.verts.new(v) for v in top]
    bm.faces.new(vb[::-1]); bm.faces.new(vt)
    for i in range(4): bm.faces.new((vb[i],vb[(i+1)%4],vt[(i+1)%4],vt[i]))
    me=bpy.data.meshes.new('pbase'); bm.to_mesh(me); bm.free()
    base=bpy.data.objects.new('pbase',me); link(base); base.parent=root; me.materials.append(bak)
    bv=base.modifiers.new('b','BEVEL'); bv.width=0.018; bv.segments=5
    base.modifiers.new('s','SUBSURF').levels=1
    for p in me.polygons: p.use_smooth=True
    # dial on front slope
    slope=math.atan2(H,(D/2-D*0.22))
    dial=bpy.data.objects.new('dial',None); link(dial); dial.parent=root
    dial.location=(0,-D*0.36,H*0.52); dial.rotation_euler=(slope*0.95,0,0)
    o=cyl('dialplate',0.055,0.006,(0,0,0),white); o.parent=dial
    o=cyl('dialring',0.064,0.008,(0,0,0.002),chrome); o.parent=dial
    # finger wheel with holes (transparent clear plastic approx as chrome-black ring with holes)
    fw=cyl('fwheel',0.058,0.006,(0,0,0.006),mat('wheel',(0.01,0.01,0.01),0.2)); fw.parent=dial
    for k in range(10):
        a=math.radians(60+k*27)
        h=cyl(f'h{k}',0.0085,0.03,(0.042*math.cos(a),0.042*math.sin(a),0.006),None,verts=16)
        bo=fw.modifiers.new(f'b{k}','BOOLEAN'); bo.object=h; bo.operation='DIFFERENCE'; h.hide_render=True; h.hide_viewport=True; h.parent=dial
    o=cyl('center',0.02,0.004,(0,0,0.01),white); o.parent=dial
    stop=box('stop',(0.006,0.03,0.006),(0.05,-0.035,0.012),chrome); stop.parent=dial; stop.rotation_euler=(0,0,0.6)
    # cradle prongs
    for sx in (-1,1):
        o=box(f'prong{sx}',(0.03,0.035,0.035),(sx*0.075,0.075,H+0.015),bak,bevel=0.008); o.parent=root
    # handset
    hs=bpy.data.objects.new('handset',None); link(hs); hs.parent=root
    hs.location=(0,0.075,H+0.05)
    pts=[]
    for i in range(41):
        t=i/40; x=-0.095+0.19*t; z=0.012*math.sin(math.pi*t)*-1+0.0
        pts.append(Vector((x,0,z+0.008)))
    hb=tube('hbar',pts,0.0165,bak,seg=20); hb.parent=hs
    for sx,nm in ((-1,'ear'),(1,'mouth')):
        o=cyl(nm,0.03,0.038,(sx*0.095,0,-0.012),bak,verts=32); o.parent=hs
        bv=o.modifiers.new('b','BEVEL'); bv.width=0.01; bv.segments=4
        for p in o.data.polygons: p.use_smooth=True
    return {'root':root,'base':base,'handset':hs,'dial':dial,'H':H}
