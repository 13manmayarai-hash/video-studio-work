# Plastic bottles after a photo study of bottles heated in a wildfire test (Losiak and others, 2025): the neck and cap keep their shape, the body shrinks and
# sags flat, turns from clear to milky, and opens in holes with thick rolled white lips.
from kit import *
import mathutils,bmesh
def plastic(name,milk=.5,soot=.6):
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=N['Principled BSDF']; at=N.new('ShaderNodeAttribute'); at.attribute_name='heat'; tc=N.new('ShaderNodeTexCoord'); ns=N.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=34; ns.inputs['Detail'].default_value=7; L.new(tc.outputs['Object'],ns.inputs['Vector'])
    sm_=N.new('ShaderNodeMath'); sm_.operation='MULTIPLY_ADD'; sm_.inputs[1].default_value=.9; L.new(ns.outputs[0],sm_.inputs[0]); L.new(at.outputs['Fac'],sm_.inputs[2]); r=N.new('ShaderNodeValToRGB'); e=r.color_ramp; e.elements[0].position=.44; e.elements[0].color=(.40,.42,.40,1); e.elements[1].position=1.0; e.elements[1].color=(.030,.020,.013,1); k=e.elements.new(.62); k.color=(.33,.31,.25,1); k=e.elements.new(.80); k.color=(.10,.060,.030,1); L.new(sm_.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs['Base Color'])
    tr=N.new('ShaderNodeMapRange'); tr.inputs['From Min'].default_value=.35; tr.inputs['From Max'].default_value=.85; tr.inputs['To Min'].default_value=.60; tr.inputs['To Max'].default_value=.0; L.new(sm_.outputs[0],tr.inputs['Value']); L.new(tr.outputs[0],b.inputs['Transmission Weight']); b.inputs['IOR'].default_value=1.22; b.inputs['Roughness'].default_value=.42; b.inputs['Subsurface Weight'].default_value=.35; b.inputs['Subsurface Radius'].default_value=(.006,.006,.005); b.inputs['Specular IOR Level'].default_value=.45
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.35; bp.inputs['Distance'].default_value=.0012; L.new(ns.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); b.inputs['Transmission Weight'].default_value=0; L.remove(b.inputs['Transmission Weight'].links[0]); b.inputs['Subsurface Weight'].default_value=0
    tl=N.new('ShaderNodeBsdfTranslucent'); L.new(r.outputs[0],tl.inputs[0]); tp=N.new('ShaderNodeBsdfTransparent'); tp.inputs[0].default_value=(.90,.92,.88,1); x1=N.new('ShaderNodeMixShader'); x1.inputs[0].default_value=.45; L.new(b.outputs[0],x1.inputs[1]); L.new(tl.outputs[0],x1.inputs[2]); x2=N.new('ShaderNodeMixShader'); L.new(tr.outputs[0],x2.inputs[0]); L.new(x1.outputs[0],x2.inputs[1]); L.new(tp.outputs[0],x2.inputs[2]); L.new(x2.outputs[0],N['Material Output'].inputs['Surface']); return m
PROF=[(0,.026),(.004,.034),(.012,.0375),(.060,.0385),(.150,.0385),(.178,.034),(.196,.024),(.206,.0165),(.214,.0145)]
def rad(z):
    for (a,p),(b,q) in zip(PROF,PROF[1:]):
        if a<=z<=b: return p+(q-p)*(z-a)/(b-a)
    return PROF[-1][1]
def bottle(loc,rz=0,heat=1.,seed=1,cap=(.05,.10,.22),lie=True,level=0.,scale=1.):
    """heat 0: whole bottle. 1: collapsed and holed. lie: on its side along +x, the neck at +x"""
    e=link(bpy.data.objects.new('Bottle',None)); rr=random.Random(seed); nz=lambda *p: mathutils.noise.noise(Vector(p)+Vector((seed*3.7,seed*1.3,0))); n=96; rows=120; Ztop=.214; vs=[]; ht=[]
    m=bpy.data.materials.get(f'pl{heat}') or plastic(f'pl{heat}')
    holes=[(rr.uniform(.050,.080),rr.uniform(-.5,.5),.026,.75),(rr.uniform(.115,.145),rr.uniform(-.9,.9),.019,.60)]
    for i in range(rows+1):
        z=Ztop*i/rows; r=rad(z); melt=heat*min(1,max(0,(.196-z)/.05)); melt=melt*melt*(3-2*melt); twist=.5*melt*math.sin(z*17+seed)
        for j in range(n):
            a=6.28318*j/n; x,y=math.cos(a),math.sin(a)                                   # y=+1 is up when it lies
            pinch=1-melt*(.34+.20*nz(z*18,1,0)); up=max(0,y); q=Vector((r*x*pinch*(1+melt*.10*nz(z*20,2,0)),r*y*(1-melt*.30),z*(1-.17*heat)))
            if y>0: q.y*=1-melt*(.70+.22*nz(z*22,3,x*1.4))                                # the top side sags towards the bottom side
            f=melt*.011; q+=Vector((f*nz(z*46,a*1.2,1),f*1.1*nz(z*40,x*2.6,2)*(.35+.65*up),f*.5*nz(z*30,a,3)))
            q.x+=melt*.012*math.sin(z*24+seed); q.y=max(q.y,-.0385+.003); 
            if heat==0: q+=Vector((x,y,0))*(-.0012*(abs(math.sin(z*165))>.96)*(.03<z<.16)+.0003*nz(z*9,a,5))
            vs.append(q); d=min(math.hypot((z-hz)/hw,((a-1.5708-ha+3.1416)%6.28318-3.1416)/hr) for hz,ha,hw,hr in holes); ht.append((max(0,min(1,1.85-d))*.66*melt+melt*.26+.10*nz(z*30,a*2,7)*heat, d+.30*nz(z*50,a*2.2,9)+.12*nz(z*140,a*6,4)))
    fs=[]
    for i in range(rows):
        for j in range(n):
            k=(j+1)%n; f=(i*n+j,i*n+k,(i+1)*n+k,(i+1)*n+j)
            if heat>.5 and sum(ht[v][1] for v in f)/4<1.0: continue
            fs.append(f)
    me=bpy.data.meshes.new('Bottle'); c=len(vs); vs.append(Vector((0,0,.003*(1-heat)))); ht.append((.2*heat,9)); fs+=[(c,(j+1)%n,j) for j in range(n)]
    me.from_pydata(vs,[],fs); at=me.attributes.new('heat','FLOAT','POINT'); at.data.foreach_set('value',[a for a,_ in ht]); me.materials.append(m); me.polygons.foreach_set('use_smooth',[True]*len(fs)); o=link(bpy.data.objects.new('Bottle body',me)); o.parent=e; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm,geom=[v for v in bm.verts if not v.link_faces],context='VERTS'); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me)
    loops=[]; bed={x for x in bm.edges if x.is_boundary and all(v.co.z<.205*(1-.17*heat) for v in x.verts)}
    while bed:
        s=next(iter(bed)); bed.discard(s); ring=[s.verts[0],s.verts[1]]
        while 1:
            nx=next((x for x in ring[-1].link_edges if x in bed),None)
            if not nx: break
            bed.discard(nx); ring.append(nx.other_vert(ring[-1]))
        loops.append([v.co.copy() for v in ring])
    bm.free(); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.0009; s.offset=0; sb=o.modifiers.new('sb','SUBSURF'); sb.levels=sb.render_levels=1
    lip=flat('MeltLip',(.20,.19,.165),.42,noise=.12,nscale=300,bump=.4); lb=lip.node_tree.nodes['Principled BSDF']; lb.inputs['Subsurface Weight'].default_value=.6; lb.inputs['Subsurface Radius'].default_value=(.005,.004,.003); lk=flat('MeltLipB',(.05,.035,.022),.5,noise=.2,nscale=300,bump=.6)
    for ring in loops:                                                                            # the rolled lip round each hole
        if len(ring)<12: continue
        R=ring[:-1] if (ring[0]-ring[-1]).length<1e-6 else ring; k=len(R); 
        for _ in range(4): R=[(R[i-1]+R[i]*2+R[(i+1)%k])/4 for i in range(k)]
        cu=bpy.data.curves.new('Lip','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.00095; cu.bevel_resolution=4; sp=cu.splines.new('POLY'); sp.points.add(k-1); sp.use_cyclic_u=True
        for i,(p,q) in enumerate(zip(sp.points,R)): p.co=(*q,1); p.radius=.75+.65*max(0,nz(q.x*90,q.y*90,q.z*90)*2+.5)
        cu.materials.append(lip); l=link(bpy.data.objects.new('Lip',cu)); l.parent=e
    zt=.214*(1-.17*heat); cp=flat('BottleCap',cap,.42,noise=.15,nscale=90,bump=.15); mb=MB(); mb.cyl((0,0,zt-.004),(0,0,zt+.002),.0165,m,40); mb.obj('Neck ring',bevel=.0008,smooth=False).parent=e
    if cap:
        mb=MB(); mb.cyl((0,0,zt+.003),(0,0,zt+.019),.0158,cp,60); 
        for j in range(60): a=6.28318*j/60; mb.box((.0155*math.cos(a)-.0004,.0155*math.sin(a)-.0004,zt+.004),(.0155*math.cos(a)+.0004,.0155*math.sin(a)+.0004,zt+.0175),cp)
        mb.obj('Cap',bevel=.0004).parent=e
    if level: 
        w=flat('Petrol',(.50,.36,.12),.0,trans=1.); w.node_tree.nodes['Principled BSDF'].inputs['IOR'].default_value=1.4; mb=MB(); mb.cyl((0,0,.004),(0,0,level),.0335,w,64); mb.obj('Petrol',smooth=False).parent=e
    e.scale=(scale,)*3; e.location=loc; e.rotation_euler=(math.radians(90),0,math.radians(90+rz)) if lie else (0,0,math.radians(rz)); return e
