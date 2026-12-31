# woven clothing label with lifted corner and cut threads
from kit import *
import random,mathutils
def label(loc,rz,w=.092,d=.058,ground=None):
    m=bpy.data.materials.new('Woven'); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=N['Principled BSDF']; tc=N.new('ShaderNodeTexCoord')
    i=N.new('ShaderNodeTexImage'); i.image=img(f'{ROOT}/art/woven_one.jpg','sRGB'); i.extension='EXTEND'; L.new(tc.outputs['UV'],i.inputs[0]); dk=N.new('ShaderNodeMix'); dk.data_type='RGBA'; dk.blend_type='MULTIPLY'; dk.inputs[0].default_value=1; dk.inputs[7].default_value=(.62,.58,.50,1); L.new(i.outputs[0],dk.inputs[6]); L.new(dk.outputs[2],b.inputs['Base Color'])
    hh=N.new('ShaderNodeTexImage'); hh.image=img(f'{ROOT}/art/woven_one_h.png','Non-Color'); hh.extension='EXTEND'; L.new(tc.outputs['UV'],hh.inputs[0]); bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.9; bu.inputs['Distance'].default_value=.0006; L.new(hh.outputs[0],bu.inputs['Height']); L.new(bu.outputs[0],b.inputs['Normal']); b.inputs['Roughness'].default_value=.62; b.inputs['Sheen Weight'].default_value=.35
    n=70; mb=[]; rnd=random.Random(3)
    def z(u,v): return .0022*math.sin(u*3.1+.4)*math.cos(v*2.3)+.009*max(0,(u-.72)/.28)**2*(.4+.6*v)+.007*max(0,(.25-u)/.25)**2*(1-v)+.0012*mathutils.noise.noise(Vector((u*6,v*6,2)))
    vs=[((u:=i/n-.5)*w,(v:=j/n-.5)*d,z(i/n,j/n)) for j in range(n+1) for i in range(n+1)]; fs=[(j*(n+1)+i,j*(n+1)+i+1,(j+1)*(n+1)+i+1,(j+1)*(n+1)+i) for j in range(n) for i in range(n)]
    me=bpy.data.meshes.new('Label'); me.from_pydata(vs,[],fs); uv=me.uv_layers.new()
    for l in me.loops: k=l.vertex_index; uv.data[l.index].uv=((k%(n+1))/n,(k//(n+1))/n)
    me.materials.append(m); me.polygons.foreach_set('use_smooth',[True]*len(fs)); o=link(bpy.data.objects.new('Label',me)); o.location=loc; o.rotation_euler=(math.radians(4),math.radians(-3),math.radians(rz)); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.0007
    th=flat('cutthread',(.60,.55,.44),.8)
    for side in (0,1):
        for k in range(26):
            u=rnd.random(); x=(u-.5)*w; y=(-.5 if side==0 else .5)*d; c=bpy.data.curves.new('t','CURVE'); c.dimensions='3D'; c.bevel_depth=.00016; sp=c.splines.new('BEZIER'); sp.bezier_points.add(2); q=Vector((x,y,z(u,side))); s_=-1 if side==0 else 1; ln=rnd.uniform(.003,.013)
            for bp,p in zip(sp.bezier_points,(q,q+Vector((rnd.uniform(-.3,.3)*ln,s_*ln*.6,ln*.35)),q+Vector((rnd.uniform(-.9,.9)*ln,s_*ln,rnd.uniform(-.1,.7)*ln)))): bp.co=p; bp.handle_left_type=bp.handle_right_type='AUTO'
            c.materials.append(th); t=link(bpy.data.objects.new('t',c)); t.parent=o
    return o

def lathe(prof,m,n=64,name='Lathe'):
    vs=[(r*math.cos(6.28318*j/n),r*math.sin(6.28318*j/n),z) for z,r in prof for j in range(n)]; fs=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(prof)-1) for j in range(n)]
    me=bpy.data.meshes.new(name); me.from_pydata(vs,[],fs); me.materials.append(m); me.polygons.foreach_set('use_smooth',[True]*len(fs)); return link(bpy.data.objects.new(name,me))
def pills(loc,rz):
    """small brown glass pill bottle on its side, empty, cap off beside it"""
    e=link(bpy.data.objects.new('Pills',None)); g=glass('AmberGlass',.05,(.55,.20,.035)); R=.0165
    o=lathe([(0,.0005),(0,R-.002),(.002,R),(.048,R),(.053,R-.003),(.056,.0105),(.064,.0105),(.064,.0085),(.055,.0085),(.051,R-.0045),(.047,R-.0016),(.003,R-.0016),(.0025,.0005)],g,name='PillBottle'); o.parent=e
    pa=pbr('paper' if 0 else 'cotton_jersey',30,(.62,.56,.44),rough=.95,key='pilllabel') if 0 else flat('PillLabel',(.50,.44,.33),.85,noise=.35,nscale=260,bump=.2); l=lathe([(.012,R+.0002),(.040,R+.0002)],pa,name='PillLabel'); l.parent=e
    ink=flat('PillInk',(.04,.03,.03),.8)
    for z,a0,a1 in ((.034,.5,2.3),(.030,.7,2.1),(.0235,.5,1.7),(.018,.5,2.4)):
        n=40; vs=[((R+.0005)*math.cos(a0+(a1-a0)*i/n),(R+.0005)*math.sin(a0+(a1-a0)*i/n),z+k*.0011) for i in range(n+1) for k in (0,1)]; fs=[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n) if (i*7+int(z*9000))%11>2]
        me=bpy.data.meshes.new('ink'); me.from_pydata(vs,[],fs); me.materials.append(ink); q=link(bpy.data.objects.new('ink',me)); q.parent=e
    e.location=loc; e.rotation_euler=(math.radians(88),0,math.radians(rz)); e.scale=(1.15,)*3
    cp=flat('PillCap',(.55,.53,.48),.45,noise=.2); c=lathe([(0,.0005),(0,.0115),(.0095,.0125),(.0105,.0115),(.0105,.0095),(.002,.0095),(.002,.0005)],cp,name='PillCap'); c.location=(loc[0]-.035,loc[1]-.03,loc[2]-.010); c.rotation_euler=(.35,.2,0); return e
def lunch(loc,rz,w=.115,d=.085,hh=.034):
    """sandwich packet folded in greaseproof paper, tied with string"""
    n=60; vs=[]; fs=[]; m=bpy.data.materials.new('Greaseproof'); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=N['Principled BSDF']; tc=N.new('ShaderNodeTexCoord'); a=N.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value=9; a.inputs['Detail'].default_value=8; L.new(tc.outputs['Object'],a.inputs['Vector']); r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.35; r.color_ramp.elements[0].color=(.17,.115,.06,1); r.color_ramp.elements[1].position=.62; r.color_ramp.elements[1].color=(.46,.39,.27,1); L.new(a.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.5
    v=N.new('ShaderNodeTexVoronoi'); v.feature='DISTANCE_TO_EDGE'; v.inputs['Scale'].default_value=42; dn=N.new('ShaderNodeMix'); dn.data_type='VECTOR'; dn.inputs[0].default_value=.06; L.new(tc.outputs['Object'],dn.inputs[4]); L.new(a.outputs[1],dn.inputs[5]); L.new(dn.outputs[1],v.inputs['Vector']); bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.55; bu.inputs['Distance'].default_value=.002; L.new(v.outputs[0],bu.inputs['Height']); L.new(bu.outputs[0],b.inputs['Normal'])
    e=link(bpy.data.objects.new('Lunch',None)); nz=lambda x,y,z,s,k: mathutils.noise.noise(Vector((x*s+k,y*s,z*s)))
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object; o.name='Packet'; o.scale=(w,d,hh); bpy.ops.object.transform_apply(scale=True); bv=o.modifiers.new('b','BEVEL'); bv.width=.008; bv.segments=4; sb=o.modifiers.new('s','SUBSURF'); sb.subdivision_type='SIMPLE'; sb.levels=sb.render_levels=5; dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me
    for q in me.vertices:
        c=q.co; k=.0035*nz(c.x,c.y,c.z,38,1)+.0016*abs(nz(c.x,c.y,c.z,95,4)); c+=c.normalized()*k; c.z-=.010*max(0,1-abs(c.x)/.004)*(c.z>0)*.25
    me.materials.clear(); me.materials.append(m); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); o.parent=e
    for s_ in (1,-1):                                         # folded triangular ends and the long flap
        vs=[(s_*w*.505,-d*.40,-hh*.35),(s_*w*.505,d*.40,-hh*.35),(s_*(w*.505+.004),0,hh*.42)]; k=bpy.data.meshes.new('f'); k.from_pydata(vs,[],[(0,1,2)]); k.materials.append(m); q=link(bpy.data.objects.new('Fold',k)); so=q.modifiers.new('s','SOLIDIFY'); so.thickness=.0007; q.parent=e
    n=30; vs=[(-w*.49+w*.98*i/n,-d*.10+.0035*nz(i*.02,j,0,30,2)*(j==1)+j*d*.34,hh*.5+.0022+.0016*nz(i*.03,j*.1,0,40,3)+(.0045 if j==1 else 0)) for i in range(n+1) for j in (0,1)]; k=bpy.data.meshes.new('flap'); k.from_pydata(vs,[],[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n)]); k.materials.append(m); q=link(bpy.data.objects.new('Flap',k)); so=q.modifiers.new('s','SOLIDIFY'); so.thickness=.0006; q.parent=e
    st=flat('String',(.36,.27,.16),.9,noise=.4,nscale=900,bump=.4)
    for ax in (0,1):
        c=bpy.data.curves.new('string','CURVE'); c.dimensions='3D'; c.bevel_depth=.0009; sp=c.splines.new('POLY'); A=(d if ax==0 else w)*.5+.0035; H_=hh*.5+.0040; pts=[]
        for t in range(49):
            a_=6.28318*t/48; ca,sa=math.cos(a_),math.sin(a_); q_=(abs(ca)**10+abs(sa)**10)**-.1; pts.append((.006+.001*math.sin(t),A*ca*q_,H_*sa*q_) if ax==0 else (A*ca*q_,.004,H_*sa*q_))
        sp.points.add(48)
        for a_,p in zip(sp.points,pts): a_.co=(*p,1)
        c.materials.append(st); q=link(bpy.data.objects.new('string',c)); q.parent=e
    e.location=(loc[0],loc[1],loc[2]+hh*.4); e.rotation_euler=(math.radians(5),math.radians(-4),math.radians(rz)); return e
def twig(loc):
    """a bare birch twig across the frame with water drops along its underside"""
    rnd=random.Random(5); m=flat('Twig',(.055,.038,.030),.45,noise=.5,nscale=300,bump=.6,coat=.4); wt=glass('Drop',.0,(1,1,1)); bs=next(x for x in wt.node_tree.nodes if 'IOR' in [i.name for i in x.inputs]); bs.inputs['IOR'].default_value=1.33
    def br(p,d,ln,r,dep):
        c=bpy.data.curves.new('twig','CURVE'); c.dimensions='3D'; c.bevel_depth=1; c.bevel_resolution=4; sp=c.splines.new('POLY'); n=16; sp.points.add(n); q=Vector(p); dr=Vector(d).normalized(); P=[]
        for i in range(n+1):
            sp.points[i].co=(*q,1); sp.points[i].radius=r*(1-.65*i/n)*(1.35 if i%5==0 and i else 1); P.append((q.copy(),r*(1-.65*i/n))); dr=(dr+Vector((rnd.uniform(-1,1),rnd.uniform(-1,1),rnd.uniform(-1,1)))*.09).normalized(); q=q+dr*ln/n
        c.materials.append(m); link(bpy.data.objects.new('Twig',c))
        for i in range(1,n+1):
            if rnd.random()<.34:
                R=rnd.uniform(.0011,.0027); o=lathe([(R*(1.25-2.5*k/18)*(1 if k>8 else 1.35), R*math.sin(math.pi*k/18)**(1.0 if k>6 else 1.5)+1e-6) for k in range(19)][::-1],wt,n=32,name='Drop'); o.location=P[i][0]+Vector((0,0,-P[i][1]-R*.9))
        if dep:
            for i in (4,7,10,13): s_=1 if i%2 else -1; br(P[i][0],dr*.6+Vector((0,rnd.uniform(-.5,.5),s_*rnd.uniform(.4,.9))),ln*rnd.uniform(.25,.42),r*.55,dep-1)
    br((loc[0]-.13,loc[1],loc[2]+.012),(1,.05,-.06),.27,.0019,2)
