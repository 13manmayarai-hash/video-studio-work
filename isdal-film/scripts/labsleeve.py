# The sleeve of a white cotton lab coat, folded by a cloth simulation: a tube a little longer than the arm is pushed down over it and settles under its own weight.
from kit import *
import numpy as np, hashlib, mathutils
def sim(g,L,wr):
    """points of the settled sleeve; the arm runs along +z from the wrist at 0, g is the direction of gravity seen from the arm"""
    key=hashlib.md5(repr(([round(a,1) for a in g],round(L,2),round(wr,3),'v9')).encode()).hexdigest()[:10]; f=f'{ROOT}/cloth/lab_{key}.npy'
    N,R=96,64
    if os.path.exists(f): return np.load(f),N,R
    sc=bpy.context.scene; f0=(sc.frame_start,sc.frame_end,sc.frame_current,tuple(sc.gravity),sc.use_gravity); g=Vector(g).normalized(); K=6.; slack=1.27                 # simulated at six times life size, which keeps the small folds stable
    n=Vector((g.x,g.y,0)); n=n.normalized() if n.length>.05 else Vector((1,0,0))
    def R0(t): return wr+.0125+.021*min(1,t*1.8)
    vs=[]; 
    for i in range(N+1):
        t=i/N; z=-.006+t*L*slack; r=R0(t); off=n*(r-(wr+.017*min(1,t*2)))*.6
        for j in range(R): a=6.28318*j/R; w=1+.05*mathutils.noise.noise(Vector((math.cos(a)*1.4,math.sin(a)*1.4,z*13))); vs.append(((r*w*math.cos(a)+off.x)*K,(r*w*math.sin(a)+off.y)*K,z*K))
    fs=[(i*R+j,i*R+(j+1)%R,(i+1)*R+(j+1)%R,(i+1)*R+j) for i in range(N) for j in range(R)]; me=bpy.data.meshes.new('simsleeve'); me.from_pydata(vs,[],fs); o=link(bpy.data.objects.new('simsleeve',me)); vg=o.vertex_groups.new(name='pin'); vg.add([i*R+j for i in range(N-3,N+1) for j in range(R)],1,'REPLACE'); wg=vg
    vg.add([i*R+j for i in range(0,2) for j in range(R)],1,'REPLACE')
    o.shape_key_add(name='Basis'); k=o.shape_key_add(name='rest'); k.value=0                                                                      # worn: the tube stands shorter than its cloth, so the slack folds along the whole arm
    for i in range(N+1):
        for j in range(R): k.data[i*R+j].co=Vector(vs[i*R+j]); p=Vector(vs[i*R+j]); z=(p.z/K+.006)/slack-.006; u=mathutils.noise.noise(Vector((p.x*.55,p.y*.55,z*26)))+.25*math.sin(z*61+2.6*math.sin(6.28318*j/R+z*17)); w=(.0055*u if 2<i<N-3 else 0); e=Vector((math.cos(6.28318*j/R),math.sin(6.28318*j/R),0)); o.data.shape_keys.key_blocks['Basis'].data[i*R+j].co=Vector((p.x,p.y,z*K))+e*w*K; o.data.vertices[i*R+j].co=Vector((p.x,p.y,z*K))+e*w*K
    av=[]; A=24
    for i in range(25):
        t=i/24; z=(-.05+t*(L*slack+.08)); tt=max(0,z/L); r=wr+.0165*min(1,tt*2)
        for j in range(A*2): a=3.14159*j/A; av.append((r*math.cos(a)*K,r*math.sin(a)*K,z*K))
    arm=link(bpy.data.objects.new('simarm',bpy.data.meshes.new('simarm'))); arm.data.from_pydata(av,[],[(i*48+j,i*48+(j+1)%48,(i+1)*48+(j+1)%48,(i+1)*48+j) for i in range(24) for j in range(48)]); c=arm.modifiers.new('c','COLLISION'); arm.collision.thickness_outer=.008; arm.collision.cloth_friction=14
    m=o.modifiers.new('cloth','CLOTH'); s=m.settings; s.quality=5; s.mass=.28; s.tension_stiffness=s.compression_stiffness=22; s.shear_stiffness=8; s.bending_stiffness=.16; s.tension_damping=s.compression_damping=8; s.bending_damping=.6; s.air_damping=2; s.vertex_group_mass='pin'; s.rest_shape_key=k; cs=m.collision_settings; cs.distance_min=.006; cs.collision_quality=2; cs.use_self_collision=True; cs.self_distance_min=.009; m.point_cache.frame_start=1; m.point_cache.frame_end=56
    sc.use_gravity=True; sc.gravity=tuple(g*9.81); sc.frame_start,sc.frame_end=1,56
    for q in range(1,57): sc.frame_set(q)
    dg=bpy.context.evaluated_depsgraph_get(); ev=o.evaluated_get(dg); P=np.array([v.co for v in ev.to_mesh().vertices])/K; ev.to_mesh_clear()
    for x in (o,arm): bpy.data.objects.remove(x,do_unlink=True)
    sc.frame_start,sc.frame_end=f0[0],f0[1]; sc.gravity=f0[3]; sc.use_gravity=f0[4]; sc.frame_set(f0[2]); np.save(f,P); return P,N,R
def cotton_white():
    m=bpy.data.materials.new('LabCotton'); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=N['Principled BSDF']; tc=N.new('ShaderNodeTexCoord')
    def wave(rot,sc): mp=N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value[2]=rot; L.new(tc.outputs['UV'],mp.inputs[0]); w=N.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value=sc; w.inputs['Distortion'].default_value=.6; w.inputs['Detail'].default_value=1; L.new(mp.outputs[0],w.inputs['Vector']); return w.outputs[1]
    a=N.new('ShaderNodeMath'); a.operation='ADD'; L.new(wave(0,420),a.inputs[0]); L.new(wave(math.pi/2,420),a.inputs[1]); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=16; n.inputs['Detail'].default_value=6; L.new(tc.outputs['UV'],n.inputs['Vector']); r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.3; r.color_ramp.elements[0].color=(.36,.365,.36,1); r.color_ramp.elements[1].position=.7; r.color_ramp.elements[1].color=(.46,.465,.46,1); L.new(n.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs['Base Color'])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.5; bp.inputs['Distance'].default_value=.0002; L.new(a.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); b.inputs['Roughness'].default_value=.9; b.inputs['Specular IOR Level'].default_value=.15; b.inputs['Sheen Weight'].default_value=.15; return m
def sleeve(wrist,q,L,wr=.030):
    """the sleeve object, hemmed with two rows of stitching and a seam down the underside"""
    g=q.inverted()@Vector((0,0,-1)); P,N,R=sim(g,L,wr); P=P.copy().reshape(N+1,R,3); c=P.mean(1,keepdims=True); d=P-c; d/=np.linalg.norm(d,axis=2)[...,None]+1e-9; s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=2).mean(1))])
    P+=d*((s<.019)*.0011)[:,None,None]; j0=int(round(math.atan2(g.y,g.x)/6.28318*R))%R
    for k,h in ((0,.0012),(1,.0004),(-1,.0004)): P[:,(j0+k)%R]+=d[:,(j0+k)%R]*h
    vs=[Vector(wrist)+q@Vector(p) for p in P.reshape(-1,3)]; fs=[(i*R+j,i*R+(j+1)%R,(i+1)*R+(j+1)%R,(i+1)*R+j) for i in range(N) for j in range(R)]; me=bpy.data.meshes.new('Sleeve'); me.from_pydata(vs,[],fs); u=me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        i,j=divmod(p.index,R)
        for l,(a,b) in zip(p.loop_indices,((i,j),(i,j+1),(i+1,j+1),(i+1,j))): u.data[l].uv=(b/R*.3,s[a])
    me.materials.append(cotton_white()); me.polygons.foreach_set('use_smooth',[True]*len(fs)); o=link(bpy.data.objects.new('Sleeve',me)); k=o.modifiers.new('s','SOLIDIFY'); k.thickness=.0011; k.offset=1; k=o.modifiers.new('b','SUBSURF'); k.levels=0; k.render_levels=1
    from stage import curve; th=flat('CoatThread',(.55,.555,.55),.9); out=[o]; Q=(Vector(wrist),)
    for row in (.0172,.0188):
        i=int(np.searchsorted(s,row)); t=(row-s[i-1])/(s[i]-s[i-1]); ring=(P[i-1]*(1-t)+P[i]*t)+d[i]*.0013; L_=0.; pts=[Vector(wrist)+q@Vector(p) for p in ring]+[Vector(wrist)+q@Vector(ring[0])]
        for a,b in zip(pts,pts[1:]): 
            e=b-a; n_=max(1,int(e.length/.0024))
            for w in range(n_): u0=(w+.1)/n_; u1=(w+.75)/n_; out.append(curve([tuple(a+e*u0),tuple(a+e*u1)],.00022,th,'Stitch',poly=True))
    return out
