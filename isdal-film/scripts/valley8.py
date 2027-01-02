# Isdalen (Ice Valley): steep, wet, stony trail in morning fog. SHOT env picks the shot.
# usage: python valley8.py -- OUT W H SPP frame,frame
import sys; sys.path.insert(0,'/home/user/isdal/scripts')
from cast import *
import numpy as np
import cast,hands,kit
from mathutils import Matrix
O=sys.argv[sys.argv.index('--')+1:]; out,W_,H_,SPP=O[0],int(O[1]),int(O[2]),int(O[3]); FR=[int(x) for x in O[4].split(',')]
SHOT=os.environ.get('SHOT','push'); EV=lambda k,d: type(d)(os.environ.get(k,d))
if SHOT in('title','titleW','ribbon','low','climb','herfront','herhand','herup','herboots','darkboots'):
    import her; HER=her.open_coat(); her.lift(her.COAT,2.0)
    if SHOT not in('title','titleW') and not os.environ.get('NOPUSH'):        # the same care as in her indoor shots: legs stay inside the cloth, pressed lapels, real strands, sloped shoulders
        import legs,cast as cast_; legs.push(HER[1],'coat',['Coat','Skirt'],['Boots','Legs and feet'],also=['Topstitching'])
        for o in sc().objects:
            if o.type=='MESH' and o.name.startswith('Lapel'): m=o.modifiers.new('Press','SMOOTH'); m.factor=.5; m.iterations=40; bpy.context.view_layer.objects.active=o; o.modifiers.move(len(o.modifiers)-1,0)
        if SHOT in('ribbon','low'): os.environ.setdefault('HAIRR','2.2')           # close on her hair: strands the lens can see
        cast_.satin(HER[0]); her.finehair(HER[0]); her.square(HER[0],HER[1])
    for o in HER[3]:
        if 'ribbon' in o.name:
            for m in o.data.materials:
                b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); i=b.inputs['Base Color']
                for l in list(i.links): m.node_tree.links.remove(l)
                i.default_value=(.030,.062,.150,1); b.inputs['Roughness'].default_value=.36; b.inputs['Sheen Weight'].default_value=.5; b.inputs['Sheen Tint'].default_value=(.45,.6,1,1); b.inputs['Anisotropic'].default_value=.6
                N_=m.node_tree.nodes; L_=m.node_tree.links; tc=N_.new('ShaderNodeTexCoord'); w1=N_.new('ShaderNodeTexWave'); w1.inputs['Scale'].default_value=420; w1.bands_direction='Z'; n1=N_.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=55; n1.inputs['Detail'].default_value=5; L_.new(tc.outputs['Object'],w1.inputs['Vector']); L_.new(tc.outputs['Object'],n1.inputs['Vector']); mm=N_.new('ShaderNodeMath'); mm.operation='MULTIPLY_ADD'; mm.inputs[1].default_value=5.; L_.new(n1.outputs[0],mm.inputs[0]); L_.new(w1.outputs[1],mm.inputs[2]); bp=N_.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.5; bp.inputs['Distance'].default_value=.0012; L_.new(mm.outputs[0],bp.inputs['Height']); L_.new(bp.outputs[0],b.inputs['Normal'])
else: bpy.ops.wm.read_factory_settings(use_empty=True)
random.seed(11)
rng=np.random.default_rng(7)
WIDE=7.5 if SHOT in('title','titleW') else (1.1 if SHOT in('ribbon','low','climb','herfront','herhand','herup','herboots','darkboots') else .75)
FLAT=SHOT in('title','titleW','ribbon','low','climb','herfront','herhand','herup','herboots','darkboots')
def tx(y):
    if FLAT: return 0*np.asarray(y,float)
    return .9*np.sin(np.asarray(y)*.23)+.35*np.sin(np.asarray(y)*.61+1)
_g=[rng.uniform(-1,1,(64,64)) for _ in range(4)]
def vn(x,y,s,k=0):
    x=np.asarray(x)/s+31.7; y=np.asarray(y)/s+17.3; xi=np.floor(x).astype(int); yi=np.floor(y).astype(int); u=x-xi; v=y-yi; u=u*u*(3-2*u); v=v*v*(3-2*v); G=_g[k]; g=lambda a,b:G[a%64,b%64]
    return (g(xi,yi)*(1-u)+g(xi+1,yi)*u)*(1-v)+(g(xi,yi+1)*(1-u)+g(xi+1,yi+1)*u)*v
def hz(x,y):
    x=np.asarray(x,float); y=np.asarray(y,float); d=np.abs(x-tx(y)); side=np.clip((d-WIDE)/6,0,None)
    z=5.2*side**1.35+(0 if FLAT else .07*y)                                  # valley sides rise steeply, trail climbs away
    e=np.clip((d-(1.0 if FLAT else .5))/1.2,0,1)
    z+=np.clip(side-.35,0,None)*(2.6*vn(x,y,5.2,3)+1.1*vn(x,y,2.1,0))
    if FLAT: z+=.02*vn(x,y,.8,1)*(1-e)
    z+=e*(.32*vn(x,y,2.3,0)+.16*vn(x,y,.9,1))+((.10 if FLAT else .45)+(.9 if FLAT else .55)*e)*(.05*vn(x,y,.33,2)+.026*vn(x,y,.13,3)); return z
def h(x,y): return float(hz(x,y))
def terrain(xr=(-22,22),yr=(-7,30),res=.07):
    nx=int((xr[1]-xr[0])/res); ny=int((yr[1]-yr[0])/res); xs=np.linspace(*xr,nx+1); ys=np.linspace(*yr,ny+1); X,Y=np.meshgrid(xs,ys); Z=hz(X,Y)
    v=np.stack([X,Y,Z],-1).reshape(-1,3).astype(np.float32); n=nx+1; i=np.arange(nx)[None,:]+np.arange(ny)[:,None]*n; q=np.stack([i,i+1,i+n+1,i+n],-1).reshape(-1,4)
    me=bpy.data.meshes.new('Ground'); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel()); me.loops.add(q.size); me.loops.foreach_set('vertex_index',q.ravel().astype(np.int32)); me.polygons.add(len(q)); me.polygons.foreach_set('loop_start',np.arange(0,q.size,4,dtype=np.int32)); me.update(calc_edges=True)
    u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',v[q.ravel()][:,:2].astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth',np.ones(len(q),bool))
    a=me.attributes.new('trail','FLOAT','POINT'); d=np.abs(X-tx(Y)); a.data.foreach_set('value',np.clip(1-(d-.35)/.6+.35*vn(X,Y,.5,2),0,1).astype(np.float32).ravel())
    b=me.attributes.new('burn','FLOAT','POINT'); bx,by=BURN; r=np.sqrt(((X-bx)/1.15)**2+((Y-by)/.8)**2)+.28*vn(X,Y,.4,1); b.data.foreach_set('value',(np.clip((1.05-r)/.35,0,1)*EV('BURNT',0.)).astype(np.float32).ravel())
    m=bpy.data.materials.new('Ground'); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; bs=N['Principled BSDF']; tc=N.new('ShaderNodeTexCoord')
    def layer(name,sc_,val,tint):
        t=__import__('kit')._tex(name); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(sc_,)*3; L.new(tc.outputs['UV'],mp.inputs[0]); o={}
        for k,cs in (('diff','sRGB'),('rough','Non-Color'),('nor','Non-Color')):
            i=N.new('ShaderNodeTexImage'); i.image=img(t[k],cs); L.new(mp.outputs[0],i.inputs[0]); o[k]=i.outputs[0]
        hs=N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=EV('GSAT',.42); L.new(o['diff'],hs.inputs['Color']); x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; x.inputs[7].default_value=(*[c*val for c in tint],1); L.new(hs.outputs[0],x.inputs[6]); o['diff']=x.outputs[2]; return o
    A1=layer('brown_mud_leaves_01',.5,EV('GV',.40),(.80,.80,.74)); B1=layer('mossy_cobblestone' if 0 else 'rock_ground_02',.38,EV('GV',.40)*1.45,(.80,.80,.80)); C1=layer('burned_ground_01',.6,.13,(.8,.78,.76))
    def mix(f,a,b): 
        o={}
        for k in a:
            x=N.new('ShaderNodeMix'); x.data_type='RGBA'; L.new(f,x.inputs[0]); L.new(a[k],x.inputs[6]); L.new(b[k],x.inputs[7]); o[k]=x.outputs[2]
        return o
    at=N.new('ShaderNodeAttribute'); at.attribute_name='trail'; ab=N.new('ShaderNodeAttribute'); ab.attribute_name='burn'; M=mix(ab.outputs['Fac'],mix(at.outputs['Fac'],A1,B1),C1)
    L.new(M['diff'],bs.inputs['Base Color']); nm=N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value=1.3; L.new(M['nor'],nm.inputs['Color']); L.new(nm.outputs[0],bs.inputs['Normal'])
    w=N.new('ShaderNodeMapRange'); w.inputs[3].default_value=.12; w.inputs[4].default_value=.75; w.inputs[1].default_value=.25; w.inputs[2].default_value=.95; L.new(M['rough'],w.inputs[0]); rb=N.new('ShaderNodeMix'); rb.data_type='FLOAT'; rb.inputs[3].default_value=.92; L.new(ab.outputs['Fac'],rb.inputs[0]); L.new(w.outputs[0],rb.inputs[2]); L.new(rb.outputs[0],bs.inputs['Roughness'])
    sl=N.new('ShaderNodeMix'); sl.data_type='FLOAT'; sl.inputs[2].default_value=.5; sl.inputs[3].default_value=.12; L.new(ab.outputs['Fac'],sl.inputs[0]); L.new(sl.outputs[0],bs.inputs['Specular IOR Level'])
    me.materials.append(m); return link(bpy.data.objects.new('Ground',me))
_wet=set()
def wet(e,val=.55,moss=.6,rough=.55):
    """darken and wet a scanned rock, grow moss and lichen where it faces up"""
    for o in e.children:
        for m in o.data.materials:
            if not m or m.name in _wet: continue
            _wet.add(m.name); N=m.node_tree.nodes; L=m.node_tree.links; b=next((x for x in N if x.type=='BSDF_PRINCIPLED'),None)
            if not b: continue
            i=b.inputs['Base Color']; f=i.links[0].from_socket if i.is_linked else None
            if f:
                hs=N.new('ShaderNodeHueSaturation'); hs.inputs['Value'].default_value=val; hs.inputs['Saturation'].default_value=.55; L.new(f,hs.inputs['Color']); c=hs.outputs[0]
                if moss:
                    ge=N.new('ShaderNodeNewGeometry'); sp=N.new('ShaderNodeSeparateXYZ'); L.new(ge.outputs['Normal'],sp.inputs[0]); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=3.2; n.inputs['Detail'].default_value=9; n.inputs['Roughness'].default_value=.7; L.new(ge.outputs['Position'],n.inputs['Vector'])
                    ad=N.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=.55; L.new(sp.outputs[2],ad.inputs[0]); L.new(n.outputs[0],ad.inputs[2]); mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value=1.12-moss*.35; mr.inputs[2].default_value=1.3-moss*.35; L.new(ad.outputs[0],mr.inputs[0])
                    n2=N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=60; n2.inputs['Detail'].default_value=4; L.new(ge.outputs['Position'],n2.inputs['Vector']); cr=N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color=(.012,.02,.006,1); cr.color_ramp.elements[1].color=(.085,.10,.03,1); cr.color_ramp.elements[0].position=.3; cr.color_ramp.elements[1].position=.75; L.new(n2.outputs[0],cr.inputs[0])
                    x=N.new('ShaderNodeMix'); x.data_type='RGBA'; L.new(mr.outputs[0],x.inputs[0]); L.new(c,x.inputs[6]); L.new(cr.outputs[0],x.inputs[7]); c=x.outputs[2]
                    r=b.inputs['Roughness']; mm=N.new('ShaderNodeMix'); mm.data_type='FLOAT'; mm.inputs[3].default_value=.95; L.new(mr.outputs[0],mm.inputs[0])
                    if r.is_linked: ro=N.new('ShaderNodeMath'); ro.operation='MULTIPLY'; ro.inputs[1].default_value=rough; L.new(r.links[0].from_socket,ro.inputs[0]); L.new(ro.outputs[0],mm.inputs[2])
                    else: mm.inputs[2].default_value=.35
                    L.new(mm.outputs[0],r)
                L.new(c,i)
    return e
def dry(e,tint,val=1.0):
    for o in e.children:
        for m in o.data.materials:
            if not m or m.name in _wet: continue
            _wet.add(m.name); N=m.node_tree.nodes; L=m.node_tree.links; b=next((x for x in N if x.type=='BSDF_PRINCIPLED'),None)
            for t in [x for x in N if x.type=='TEX_IMAGE' and x.image and any(k in x.image.name.lower() for k in('diff','_col','albedo'))]:
                to=[l.to_socket for l in t.outputs['Color'].links]
                bw=N.new('ShaderNodeHueSaturation'); bw.inputs['Saturation'].default_value=.12; bw.inputs['Value'].default_value=val; x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; x.inputs[7].default_value=(*tint,1); L.new(bw.outputs[0],x.inputs[6])
                for s_ in to: L.new(x.outputs[2],s_)
                L.new(t.outputs['Color'],bw.inputs['Color'])
    return e
ROCKS=['namaqualand_boulder_02','namaqualand_boulder_04','namaqualand_boulder_05','namaqualand_boulder_06','boulder_01','rock_07','rock_09']
def slim(a,d=.016):
    """trousers under a jumper: the part above the jumper's hem goes in a little, so none shows through the wool"""
    q=[o for o in a.children_recursive if o.type=='MESH']; T=next(o for o in q if o.name.startswith('Trousers')); J=next(o for o in q if o.name.startswith('Anorak'))
    lo=min((J.matrix_world@v.co).z for v in J.data.vertices); T.data=T.data.copy(); n=0
    for v in T.data.vertices:
        k=min(1.,max(0.,((T.matrix_world@v.co).z-lo-.012)/.03))
        if k: v.co-=v.normal*d*k; n+=1
    print('SLIM',n,'of',len(T.data.vertices),'hem',round(lo,3))
def ponytail(A,n=5200,K=26,L=EV('TAIL',.205)):
    """her hair gathered through the ribbon: strands run in from the back of the head, pass the knot and hang down as a soft tail"""
    import hair; from mathutils import Vector as V_; r=np.random.default_rng(5); w=next(o for o in kit.family(HER[0]) if o.name.startswith('Wig fine')); A=np.array(A[:]); t=np.linspace(0,1,K)
    pts=np.array([(0,.050,.020),(0,.020,.008),(0,.006,0),(0,-.004,-.022),(0,.004,-.060),(0,.006,-.105),(0,.008,-L)]); rad=np.array([.030,.018,.0085,.0190,.0260,.0220,.0140]); s_=np.array([0,.10,.18,.30,.52,.78,1.])
    from scipy.interpolate import PchipInterpolator as I_
    c=np.stack([I_(s_,pts[:,i])(t) for i in range(3)],1); R_=I_(s_,rad)(t); th=r.uniform(0,2*np.pi,n); q=np.sqrt(r.random(n)); ci=r.integers(0,46,n); cl=r.normal(size=(46,3)); ln=np.clip(.86+.07*cl[ci,2]+r.normal(size=n)*.045,.6,1.)
    T=t[None]*ln[:,None]; cx=np.stack([np.interp(T,t,c[:,i]) for i in range(3)],2); rr=np.interp(T,t,R_)*q[:,None]; tw=th[:,None]+.5*T
    lock=hair.vnoise(np.stack([np.cos(th)*q,np.sin(th)*q,0*q],1),3.,9)[:,None]; out=np.clip((T-.2)/.8,0,1)
    P=A+cx; P[...,0]+=np.cos(tw)*rr*1.15*(1-.45*out)+(.0075*cl[ci,0][:,None]+.004*np.sin(T*9+cl[ci,1][:,None]*3))*out**1.1+r.normal(size=(n,1))*.0016*out; P[...,1]+=np.sin(tw)*rr*.75*(1-.45*out)+.0055*cl[ci,1][:,None]*out; P[...,2]+=.002*lock*out
    Rr=np.full((n,K),.000095*2.2)*r.uniform(.75,1.3,(n,1)); Rr*=np.clip((1-t)*6,.15,1)[None]
    o=hair.curves(P,Rr,w.data.materials[0],'Ponytail'); bpy.context.view_layer.update(); o.parent=HER[1]; o.parent_type='BONE'; o.parent_bone='head'; bpy.context.view_layer.update(); o.matrix_world=Matrix(); print('TAIL',n)
    for e_ in HER[3]:
        if 'ends' in e_.name: bpy.context.view_layer.update(); e_.matrix_world=Matrix.Translation((A[0],A[1]-EV('ENDY',.026),A[2]))@Matrix.Diagonal((EV('ENDX',.62),1,EV('ENDZ',.62),1))@Matrix.Translation(-V_(A))@e_.matrix_world          # the ribbon's ends lie over the tail
def tie_hair(clip,n):
    """the blue ribbon round her gathered hair: bow cloth, knot and a hanging tail (30, 31, 143)"""
    bow=next(o for o in HER[3] if 'bow' in o.name)
    def at(f):
        c=clip(f); sc().frame_set(int(c)); dg=bpy.context.evaluated_depsgraph_get(); ev=bow.evaluated_get(dg); return sum((ev.matrix_world@Vector(q) for q in ev.bound_box),Vector())/8
    A,B=at(1),at(n); print('BOW',A[:],B[:]); V3=lambda v,x,y,z:(v.x+x,v.y+y,v.z+z)
    os.environ.setdefault('BLUR','.08')
    bm_=bow.data.materials[0]; N=bm_.node_tree.nodes; L=bm_.node_tree.links; P_=next(q for q in N if q.type=='BSDF_PRINCIPLED'); print('BOWMAT',bm_.name,len(bow.data.vertices),[(q.type,getattr(q,'thickness',None)) for q in bow.modifiers],bow.dimensions[:])   # grosgrain: fine cross ribs, faded blue, soft sheen
    for q in list(P_.inputs['Base Color'].links)+list(P_.inputs['Normal'].links): L.remove(q)
    tc_=N.new('ShaderNodeTexCoord'); wv=N.new('ShaderNodeTexWave'); wv.bands_direction='X'; wv.inputs['Scale'].default_value=EV('RIB',260.); wv.inputs['Distortion'].default_value=.6; L.new(tc_.outputs['Object'],wv.inputs['Vector']); nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=45; L.new(tc_.outputs['Object'],nz.inputs['Vector']); cr=N.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.3; cr.color_ramp.elements[0].color=(.010,.028,.085,1); cr.color_ramp.elements[1].position=.75; cr.color_ramp.elements[1].color=(.030,.075,.19,1); L.new(nz.outputs[0],cr.inputs[0]); L.new(cr.outputs[0],P_.inputs['Base Color']); bp_=N.new('ShaderNodeBump'); bp_.inputs['Strength'].default_value=.55; bp_.inputs['Distance'].default_value=.0006; L.new(wv.outputs[1],bp_.inputs['Height']); L.new(bp_.outputs[0],P_.inputs['Normal']); P_.inputs['Roughness'].default_value=.38; P_.inputs['Sheen Weight'].default_value=.25
    for q in bow.modifiers:
        if q.type=='SOLIDIFY': q.thickness=min(q.thickness,.0008)
    sc().frame_set(int(clip(1))); ponytail(A)
    sc().frame_set(int(clip(1))); bpy.ops.mesh.primitive_uv_sphere_add(radius=1,segments=32,ring_count=20); kn=bpy.context.object; kn.data.materials.append(bow.data.materials[0]); bpy.ops.object.shade_smooth()
    for v in kn.data.vertices: a_=math.atan2(v.co.x,v.co.z); v.co*=1+.05*math.sin(a_*7+v.co.y*2)
    bpy.context.view_layer.update(); kn.parent=HER[1]; kn.parent_type='BONE'; kn.parent_bone='head'; bpy.context.view_layer.update(); kn.matrix_world=Matrix.Translation(V3(A,0,-.012,0))@Matrix.Diagonal((.011,.012,.017,1))
    return A,B
if SHOT in('edge','fogpush'): ROCKS=[r for r in ROCKS if r!='namaqualand_boulder_05']
def rock(x,y,size,name=None,rz=None,sink=.22,tilt=12):
    e=asset(name or random.choice(ROCKS),(0,0,0),0); s=size/max(e['dim']); e.scale=(s,s,s*random.uniform(.8,1.15)); q=.25+size*.3; n_=Vector((-(h(x+q,y)-h(x-q,y))/(2*q),-(h(x,y+q)-h(x,y-q))/(2*q),1)).normalized()      # the scan's cut base lies along the slope
    e.location=Vector((x,y,min(h(x,y),(h(x+q,y)+h(x-q,y)+h(x,y+q)+h(x,y-q))/4)))-n_*sink*size*.6; e.rotation_mode='QUATERNION'; e.rotation_quaternion=Vector((0,0,1)).rotation_difference(n_)@Euler((math.radians(random.uniform(-tilt,tilt)*.6),math.radians(random.uniform(-tilt,tilt)*.6),math.radians(rz if rz is not None else random.uniform(0,360)))).to_quaternion(); return wet(e)
HOT=[]                                                       # places kept clear: (x,y,r)
def clear(x,y,m=0): return all((x-a)**2+(y-b)**2>(r+m)**2 for a,b,r in HOT)
def dress(n_rock=70,n_grass=900,n_fern=150,yr=(-6,26)):
    for _ in range(n_rock):
        y=random.uniform(*yr); s=random.choice([1,-1]); d=random.uniform(1.0,8)**1.0; sz=random.uniform(.35,1.1)*(1+.28*d*random.random()); x=float(tx(y))+s*(d+sz*.55)
        if clear(x,y,sz*.6): rock(x,y,sz)
    for _ in range(420):
        y=random.uniform(*yr); x=float(tx(y))+random.choice([1,-1])*random.uniform(.0,2.4)
        if clear(x,y,.05): rock(x,y,random.uniform(.05,.12) if abs(x-float(tx(y)))<.5 else random.uniform(.06,.3),sink=.35)
    for _ in range(n_grass):
        y=random.uniform(*yr); x=float(tx(y))+random.choice([1,-1])*(.75+abs(random.gauss(0,1.9)))
        if clear(x,y,.1):
            e=asset('grass_medium_01',(x,y,h(x,y)-.02),random.random()*360,random.uniform(.6,1.25),pick=random.randrange(3)); e.rotation_euler[0]=random.uniform(-.25,.25); dry(e,(.50,.38,.22),.9)
    for _ in range(n_fern):
        y=random.uniform(*yr); x=float(tx(y))+random.choice([1,-1])*(1.0+abs(random.gauss(0,2.0)))
        if clear(x,y,.3):
            e=asset('fern_02',(x,y,h(x,y)-.03),random.random()*360,random.uniform(.5,1.0),pick=random.randrange(3)); dry(e,(.42,.24,.12),.85)
    for _ in range(EV('TREES',16)):
        y=random.uniform(5,yr[1]); x=float(tx(y))+random.choice([1,-1])*random.uniform(2.6,7)
        if clear(x,y,.5) and not(SHOT in('edge','fogpush') and y<9): e=asset('tree_small_02',(x,y,h(x,y)-.1),random.random()*360,random.uniform(.55,1.1)); strip(e)
def strip(e):
    for o in list(e.children):
        if any(k in o.name.lower() for k in('leaves','leaf')): bpy.data.objects.remove(o,do_unlink=True); continue
        me=o.data
        if 'bare' in me: continue
        me['bare']=1; k=[i for i,m in enumerate(me.materials) if m and 'leaves' in m.name]
        if k:
            import bmesh
            bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index in k],context='FACES'); bm.to_mesh(me); bm.free()
    return dry(e,(.5,.47,.44),.6)
def atmosphere(den=.055,sky=.55,back=700,near=.8,sunE=2.0):
    world((.80,.90,1.0),sky,'overcast_soil_puresky',EV('SKYROT',90.))
    y0=EV('FOGY',1.5); fx=EV('FX',25.); fz=EV('FZ',48. if SHOT in('boulder','shoulder') else 16.)
    # one thin fog everywhere and a thicker one inside it: faces that almost touch made the far fog vanish
    fog((-fx,-9,-3),(fx,34,fz),den*.25,(.86,.92,1),.5,name='FogNear'); fog((-fx+.5,max(y0,-8.5),-2.5),(fx-.5,33.5,fz-.5),den*.75,(.86,.92,1),.55,name='FogFar')
    s=bpy.data.lights.new('Sun','SUN'); s.energy=sunE; s.angle=math.radians(9); s.color=tuple(float(c) for c in os.environ.get('SUNC','1,.95,.88').split(',')); o=link(bpy.data.objects.new('Sun',s)); o.location=(-6,24,16); aim(o,(0,2,0))
    area((EV('BX',-1.),27,9),(0,0,1),back,9,(.93,.97,1),name='FogGlow')
BURN=(1.75,4.1)
def letters(txt,x0,y0,size,mat,ext=.16,align='LEFT',sp=1.04):
    fnt=bpy.data.fonts.load(f'{ROOT}/fonts/Montserrat-ExtraBold.ttf',check_existing=True); cu=bpy.data.curves.new(txt,'FONT'); cu.body=txt; cu.font=fnt; cu.size=size; cu.extrude=ext; cu.bevel_depth=.012; cu.bevel_resolution=2; cu.align_x=align; cu.space_character=sp
    o=link(bpy.data.objects.new(txt,cu)); o.location=(x0,y0,h(x0,y0)-.06); o.rotation_euler=(math.radians(90),0,0); cu.materials.append(mat); return o
def stone(dk=.62):
    m=bpy.data.materials.new('stone'); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=N['Principled BSDF']; t=__import__('kit')._tex('concrete_wall_006'); tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(.7,)*3; L.new(tc.outputs['Object'],mp.inputs[0]); o={}
    for k,cs in (('diff','sRGB'),('rough','Non-Color'),('nor','Non-Color')): i=N.new('ShaderNodeTexImage'); i.image=img(t[k],cs); i.projection='BOX'; i.projection_blend=.2; L.new(mp.outputs[0],i.inputs[0]); o[k]=i.outputs[0]
    g=N.new('ShaderNodeNewGeometry'); s_=N.new('ShaderNodeSeparateXYZ'); L.new(g.outputs['Position'],s_.inputs[0]); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=5; n.inputs['Detail'].default_value=8; L.new(g.outputs['Position'],n.inputs['Vector'])
    ad=N.new('ShaderNodeMath'); ad.operation='MULTIPLY_ADD'; ad.inputs[1].default_value=-.9; L.new(s_.outputs[2],ad.inputs[0]); L.new(n.outputs[0],ad.inputs[2]); mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value=.12; mr.inputs[2].default_value=.42; L.new(ad.outputs[0],mr.inputs[0])
    x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; x.inputs[7].default_value=(dk,dk,dk,1); L.new(o['diff'],x.inputs[6]); y=N.new('ShaderNodeMix'); y.data_type='RGBA'; y.inputs[7].default_value=(.035,.045,.016,1); L.new(mr.outputs[0],y.inputs[0]); L.new(x.outputs[2],y.inputs[6]); L.new(y.outputs[2],b.inputs['Base Color'])
    ro=N.new('ShaderNodeMath'); ro.operation='MULTIPLY'; ro.inputs[1].default_value=.7; L.new(o['rough'],ro.inputs[0]); L.new(ro.outputs[0],b.inputs['Roughness']); nm=N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value=1.1; L.new(o['nor'],nm.inputs['Color']); L.new(nm.outputs[0],b.inputs['Normal']); return m
def her_walks(y0,speed,clip0):
    """she walks up the trail (+y) from y0 at film frame 1; clip runs slowed by speed"""
    r=HER[0]; r.rotation_euler=(0,0,math.pi); r.location=(0,y0-.21+0-(clip0/134)*6.33+.42,h(0,y0)+.03); return lambda f: clip0+(f-1)*speed
def go_her(cam_keys,lens,fs,focus,nf,clip,den=.055,sky=.55,back=700,sunE=2.0,expo=0.0,shake=.006):
    atmosphere(EV('DEN',den),EV('SKY',sky),EV('BACK',back),sunE=EV('SUNE',sunE)); cam=camera(cam_keys,lens,fs,focus,shake); setup(W_,H_,SPP,expo=EV('EXPO',expo+.45))
    s=sc(); sv={}
    for f in FR: g=warp(f); s.frame_set(int(g),subframe=g-int(g)); sv[f]=(cam.location.copy(),cam.rotation_euler.copy(),cam.data.dof.focus_distance)
    cam.animation_data_clear(); cam.data.animation_data_clear()
    for f in FR:
        cam.location,cam.rotation_euler,cam.data.dof.focus_distance=sv[f]; c=clip(warp(f)); s.frame_set(int(c),subframe=c-int(c)); s.render.filepath=out if len(FR)==1 else f'{out}{f:04d}.png'; bpy.ops.render.render(write_still=True); print('RENDERED',s.render.filepath,flush=True)
def hold_torch(nf):
    for a,t in TORCH:
        t.rotation_mode='QUATERNION'
        for f in range(1,nf+1,2):
            sc().frame_set(f); pb=a.pose.bones['hand.L']; M=a.matrix_world@pb.matrix; y=(M.to_3x3()@Vector((0,1,0))).normalized(); t.location=M.translation+y*.085; fw=a.matrix_world.to_3x3()@Vector((0,-1,0)); d=(fw*.75+Vector((0,0,-.66))).normalized(); t.rotation_quaternion=d.to_track_quat('X','Z'); t.keyframe_insert('location',frame=f); t.keyframe_insert('rotation_quaternion',frame=f)
        print('torch',t.get('dim') and tuple(t['dim']))
def go(cam_keys,lens,fs,focus,nf,den=.055,sky=.55,back=700,sunE=2.0,expo=0.0,shake=.006,look='AgX - Medium High Contrast',blur=.5):
    atmosphere(EV('DEN',den),EV('SKY',sky),EV('BACK',back),sunE=EV('SUNE',sunE)); camera(cam_keys,lens,fs,focus,shake); sc().frame_start=1; sc().frame_end=nf; hold_torch(nf); setup(W_,H_,SPP,expo=EV('EXPO',expo+.45),look=look,blur=blur)
    if os.environ.get('WHO'):                                      # what is at these picture positions
        s=sc(); s.frame_set(FR[0]); dg=bpy.context.evaluated_depsgraph_get(); cam=s.camera; fr=cam.data.view_frame(scene=s)
        for q in os.environ['WHO'].split(';'):
            u,v=[float(a) for a in q.split(',')]; tl=fr[3]; tr=fr[0]; bl=fr[2]; d=tl.lerp(tr,u)+(bl-tl)*v; org=cam.matrix_world.translation; d=(cam.matrix_world.to_3x3()@d).normalized(); o0=org
            for _ in range(9):
                ok,p_,n_,i_,o_,_=s.ray_cast(dg,o0,d)
                if not ok: print('WHO',q,None); break
                print('WHO',q,o_.name,o_.parent and tuple(round(x,2) for x in o_.parent.location),[round(x,2) for x in p_],round((p_-org).length,2)); 
                if 'Fog' in o_.name or 'Wisp' in o_.name or 'Smoke' in o_.name: o0=p_+d*.01
                else: break
        sys.exit()
    print('objects',len(sc().objects)); render(out,FR)
P=lambda x,y,z: (float(x),float(y),h(x,y)+z)
TORCH=[]
def dark_metal(o,i):
    m=o.material_slots[i].material
    if not m or not m.node_tree: return
    k=m.copy(); N=k.node_tree.nodes; L=k.node_tree.links; b=next((x for x in N if x.type=='BSDF_PRINCIPLED'),None)
    if b:
        q=b.inputs['Base Color']
        if q.is_linked: src=q.links[0].from_socket; g=N.new('ShaderNodeHueSaturation'); g.inputs['Saturation'].default_value=.05; g.inputs['Value'].default_value=.55; L.new(src,g.inputs['Color']); L.new(g.outputs[0],q)
        o.material_slots[i].link='OBJECT'; o.material_slots[i].material=k
def mist(y,den=.25,scale=.55,lo=.48,hi=.75,vy=.5):
    if EV("NOMIST",0): return
    """drifting wisps: soft sheets of haze facing the lens. Quick to render and they never show an edge"""
    for k,(dy,a_) in enumerate(((0,.62),(.8,.8))):
        m=bpy.data.materials.new('Wisp'); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; N.remove(N['Principled BSDF']); tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,1,1.7); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=scale*1.5; n.inputs['Detail'].default_value=5; n.inputs['Roughness'].default_value=.55; n.inputs['Distortion'].default_value=.6
        L.new(tc.outputs['Object'],mp.inputs[0]); L.new(mp.outputs[0],n.inputs['Vector']); r=N.new('ShaderNodeMapRange'); r.interpolation_type='SMOOTHSTEP'; r.inputs[1].default_value=lo-.04; r.inputs[2].default_value=hi; r.inputs[4].default_value=min(.45,den*1.5*a_); L.new(n.outputs[0],r.inputs[0])
        sp=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'],sp.inputs[0]); acc=r.outputs[0]
        for ax in (0,2):
            pp=N.new('ShaderNodeMath'); pp.operation='PINGPONG'; pp.inputs[1].default_value=.5; L.new(sp.outputs[ax],pp.inputs[0]); ss=N.new('ShaderNodeMapRange'); ss.interpolation_type='SMOOTHSTEP'; ss.inputs[2].default_value=.42; L.new(pp.outputs[0],ss.inputs[0]); mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; L.new(acc,mu.inputs[0]); L.new(ss.outputs[0],mu.inputs[1]); acc=mu.outputs[0]
        t=N.new('ShaderNodeBsdfTransparent'); e=N.new('ShaderNodeEmission'); e.inputs[0].default_value=(.80,.86,.92,1); e.inputs[1].default_value=EV('WISPE',.34); x=N.new('ShaderNodeMixShader'); L.new(acc,x.inputs[0]); L.new(t.outputs[0],x.inputs[1]); L.new(e.outputs[0],x.inputs[2]); L.new(x.outputs[0],N['Material Output'].inputs['Surface'])
        for f,v in ((1,0),(101,vy)): mp.inputs['Location'].default_value=(v+k*3,k*5,-v*.25); mp.inputs['Location'].keyframe_insert('default_value',frame=f)
        linear(m.node_tree); q=MB(); g=float(hz(0,y+dy)); q.quad([(-5,y+dy,g-.6),(5,y+dy,g-.6),(5,y+dy,g+3.4),(-5,y+dy,g+3.4)],m); o=q.obj('Wisp'); o.visible_shadow=False; o.visible_diffuse=False; o.visible_glossy=False

def heading(y,d=.6): return math.atan2(d,float(tx(y+d)-tx(y)))
def family(yf,nf,girls=True,off=0.0,T=2.6,gy=(1.0,1.45),gx=(-.42,.34),hd=None,ph=0.0):
    """father at y=yf walking up the trail, the girls a little ahead"""
    hd=heading(yf) if hd is None else hd
    A_=[actor('father')]; gait.setup_walk(A_[0],(float(tx(yf))+off,yf),hd,h,1,nf+2,T=T,step=.45,phase0=ph)
    if girls:
        for n,dy,dx,t,st,p in (('daughter_older',gy[0],gx[1],2.3,.36,.4),('daughter_younger',gy[1],gx[0],2.4,.30,.75)):
            a=actor(n); y=yf+dy; gait.setup_walk(a,(float(tx(y))+dx,y),heading(y),h,1,nf+2,T=t,step=st,phase0=p); A_.append(a)
    return A_
def stand(name,x,y,rz,sink=0.0): return actor(name,(x,y,h(x,y)-sink),rz)
def burnt_props(n=26):
    bx,by=BURN; ch=flat('char',(.012,.011,.011),.95,bump=.8,nscale=40)
    for _ in range(n):
        a=random.random()*6.28; r=random.random()**.5*1.0; x,y=bx+1.05*r*math.cos(a),by+.75*r*math.sin(a); e=asset('dry_branches_medium_01',(x,y,h(x,y)-.01),random.random()*360,random.uniform(.12,.4),pick=random.randrange(3))
        for o in e.children: 
            for i in range(len(o.material_slots)): o.material_slots[i].link='OBJECT'; o.material_slots[i].material=ch
def rim(loc,tgt,e,size=1.6,col=(.92,.96,1.0),objs=None,skip=None):
    l=area(loc,tgt,e,size,col,name='Rim'); l.visible_volume_scatter=False
    if objs: only([l],[c for a in objs for c in [*a.children,*[bpy.data.objects[n_] for n_ in a.get('loose',[])]] if not (skip and c.name.startswith(skip))],'rim')
    return l
def flag(loc,tgt,w=1.5,h_=1.6):
    """negative fill: a black card out of the lens's sight that keeps the fog light off one side of a face"""
    m=bpy.data.materials.get('flag') or flat('flag',(.004,.004,.004),1,spec=0); q=MB(); q.quad([(-w/2,-h_/2,0),(w/2,-h_/2,0),(w/2,h_/2,0),(-w/2,h_/2,0)],m); o=q.obj('Flag'); o.location=loc; aim(o,tgt); o.visible_camera=False; o.visible_volume_scatter=False; o.visible_glossy=False; return o
def melted_bottle(loc,rz,seed=1,cap=(.05,.10,.22)):
    """a plastic bottle slumped by heat: neck and cap still whole"""
    import bottle; d=(math.cos(math.radians(rz))*.17,math.sin(math.radians(rz))*.17); e=bottle.bottle(loc,0,1.,seed,cap); z0,z1=h(loc[0],loc[1]),h(loc[0]+d[0],loc[1]+d[1]); M=Matrix.Rotation(math.radians(rz),4,'Z')@Matrix.Rotation(-math.atan2(z1-z0,.17),4,'Y')@e.rotation_euler.to_matrix().to_4x4(); e.rotation_euler=M.to_euler(); return e
def charred_cloth(x,y,w=.34,d=.24,rz=.5,mat=None):
    """wool rag lying in folds, edge burnt away"""
    import mathutils; n=90; mb=MB(); m=mat or pbr('denim_fabric',7,(.20,.19,.22),rough=1.0,bump=1.4,key='rag'); P_={}
    for i in range(n+1):
        for j in range(n+1):
            u,v=i/n-.5,j/n-.5; e=mathutils.noise.noise(Vector((u*5,v*5,1)))*.10+mathutils.noise.noise(Vector((u*22,v*22,5)))*.045
            if max(abs(u),abs(v))+e>.44: continue
            X,Y=u*w,v*d; wx=x+X*math.cos(rz)-Y*math.sin(rz); wy=y+X*math.sin(rz)+Y*math.cos(rz); z=h(wx,wy)+.012+.016*abs(math.sin(u*9+3*mathutils.noise.noise(Vector((u*3,v*3,9)))))+.006*mathutils.noise.noise(Vector((u*14,v*14,2))); P_[i,j]=(wx,wy,z)
    for i in range(n):
        for j in range(n):
            k=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]
            if all(q in P_ for q in k): mb.quad([P_[q] for q in k],m,[(q[0]/n*w,q[1]/n*d) for q in k])
    mb.keepn=1; o=mb.obj('Rag',smooth=True); import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); sb=o.modifiers.new('sb','SUBSURF'); sb.render_levels=2; s_=o.modifiers.new('s','SOLIDIFY'); s_.thickness=.0025; return o
def wool_scrap():
    """charcoal wool, woven, singed brown toward the burnt edge"""
    m=bpy.data.materials.new('Wool scrap'); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=N['Principled BSDF']; tc=N.new('ShaderNodeTexCoord'); w=[]
    for d_ in('X','Z'): q=N.new('ShaderNodeTexWave'); q.bands_direction=d_; q.inputs['Scale'].default_value=260; q.inputs['Distortion'].default_value=2; L.new(tc.outputs['Object'],q.inputs['Vector']); w.append(q)
    a=N.new('ShaderNodeMath'); a.operation='ADD'; L.new(w[0].outputs[1],a.inputs[0]); L.new(w[1].outputs[1],a.inputs[1]); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=30; n.inputs['Detail'].default_value=6; L.new(tc.outputs['Object'],n.inputs['Vector']); r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.35; r.color_ramp.elements[0].color=(.012,.010,.009,1); r.color_ramp.elements[1].position=.62; r.color_ramp.elements[1].color=(.085,.080,.082,1); e_=r.color_ramp.elements.new(.46); e_.color=(.050,.032,.020,1); L.new(n.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs['Base Color'])
    u=N.new('ShaderNodeBump'); u.inputs['Strength'].default_value=.8; u.inputs['Distance'].default_value=.0008; L.new(a.outputs[0],u.inputs['Height']); L.new(u.outputs[0],b.inputs['Normal']); b.inputs['Roughness'].default_value=.95; b.inputs['Sheen Weight'].default_value=.4; return m
TY=EV('TY',0.0)
# the shots of acts 4 to 7
def hangtag(png,x,y,z,yaw=-12,s=1.,swing=0,nf=90):
    """paper tag on a string from a dead branch, as in the opening. x,y,z: the middle of the tag. returns that point"""
    import tagprop; H=.201*s; hof=H/2-.0187*s; top=Vector((x+.004,y+.004,z+hof+.115*s)); piv=tagprop.rig(png,s); piv.location=(x,y,z+hof); piv.rotation_euler=(0,0,math.radians(yaw))
    from stage import curve
    e=asset('dry_branches_medium_01',(top.x+.12*s,top.y+.01,top.z-.004),18,.9*s,pick=1); e.rotation_euler=(math.radians(4),math.radians(-6),math.radians(12)); bk=pbr('bark_brown' if 0 else 'rock_ground_02',2.,(.16,.14,.12),rough=.9,key='tagbark'); p0,p1=top+Vector((-.42,.02,.05)),top+Vector((.55,-.02,-.035)); M_=MB(); prev=None
    for i in range(41):
        k=i/40; c=p0.lerp(p1,k)+Vector((0,.010*math.sin(k*7),.012*math.sin(k*5+.6)-.012*math.sin(.6+5*(top-p0).length/(p1-p0).length))); r=(.0105-.006*k)*s*(1+.12*math.sin(i*1.9)); ring=[c+Vector((0,r*math.cos(a),r*math.sin(a))) for a in (6.283*j/14 for j in range(14))]
        if prev: [M_.quad([prev[j],prev[(j+1)%14],ring[(j+1)%14],ring[j]],bk,[(k*1.2,j/14*.07),(k*1.2,(j+1)/14*.07),(k*1.2+.03,(j+1)/14*.07),(k*1.2+.03,j/14*.07)]) for j in range(14)]
        prev=ring
    M_.obj('Branch',smooth=True); bpy.data.objects.remove(e)
    for tw,(k,ln,an) in enumerate(((.18,.16,60),(.70,.13,40 if SHOT=='tagfamily' else -40),(.86,.10,50))): c=p0.lerp(p1,k); curve([tuple(c),tuple(c+Vector((ln*.5,.02,ln*.4*(1 if an>0 else -1)))),tuple(c+Vector((ln,.05,ln*.75*(1 if an>0 else -1))))],.0022*s,bk,'Twig')
    if swing:
        for fr in range(1,nf+2,6): a=fr/24; piv.rotation_euler=(math.radians(swing*.5*math.sin(a*1.5)),math.radians(swing*.35*math.sin(a*1.1+1)),math.radians(yaw+swing*math.sin(a*.9))); piv.keyframe_insert('rotation_euler',frame=fr)
    return Vector((x,y,z))
def dusk(k=1.): os.environ.setdefault('SKY',str(.24*k)); os.environ.setdefault('BACK',str(int(230*k))); os.environ.setdefault('SUNE',str(.35*k))
if SHOT=='tagfamily':  # 94: the date tag hangs in front, the family comes up the trail behind it
    HOT+=[(float(tx(y_)),y_,1.1) for y_ in np.arange(-3,3,.7)]; terrain(); rock(tx(1)+1.6,1.4,1.8,'namaqualand_boulder_04',30); rock(tx(2)-1.9,2.2,2.2,'namaqualand_boulder_06',200); dress(); mist(4.6,.2)
    F=[]
    for n_,y_,dx,t_,st,p_ in (('father',2.7,.05,2.6,.44,.1),('daughter_older',2.0,.42,2.3,.36,.4),('daughter_younger',1.7,-.40,2.4,.30,.75)): a=actor(n_); gait.setup_walk(a,(float(tx(y_))+dx,y_),-math.pi/2,h,1,90,T=t_,step=st,phase0=p_); F.append(a)
    c=hangtag('hang_date',float(tx(-1.6))-.20,-1.6,h(tx(-1.6),-1.6)+1.02,8,1.,3.); rim((c.x-1.2,c.y-.4,c.z+.7),c,EV('TK',9.),.5); rim((2.6,4.4,3.0),(tx(2),2,1),260,1.4,objs=F)
    go([(1,(c.x+.22,c.y-.72,c.z-.02),(c.x+.14,c.y,c.z+.03)),(84,(c.x+.16,c.y-.62,c.z-.02),(c.x+.12,c.y,c.z+.03))],40,2.4,[(1,c),(40,c),(70,(c.x+.1,2.0,c.z)),(84,(c.x+.1,1.9,c.z))],84,shake=.003)
elif SHOT in('tagseven','tagseven2','tagdusk'):    # 136, 137: SEVEN; 145: the opening tag again, at dusk
    dusk(); HOT+=[(float(tx(y_)),y_,1.1) for y_ in np.arange(-3,3,.7)]; terrain(); rock(tx(1)+1.6,1.4,1.8,'namaqualand_boulder_04',30); rock(tx(2)-1.9,2.2,2.2,'namaqualand_boulder_06',200); dress(); mist(-.4,.24,vy=.9); mist(4.6,.2); c=hangtag('hang_date' if SHOT=='tagdusk' else 'hang_seven',float(tx(-1.6))-.20,-1.6,h(tx(-1.6),-1.6)+1.02,8,1.,3.,100); rim((c.x-1.2,c.y-.34,c.z+.45),c,EV('TK',15.),.4,(1,.90,.76)); rim((c.x+1.0,c.y+.8,c.z+.5),c,5.,.5,(.6,.76,1))
    if SHOT=='tagseven': go([(1,(c.x+.10,c.y-.50,c.z+.02),(c.x+.035,c.y,c.z+.030)),(30,(c.x+.06,c.y-.40,c.z+.02),(c.x+.02,c.y,c.z+.020))],50,2.8,[(1,c)],30,shake=.002)
    elif SHOT=='tagseven2': go([(1,(c.x-.09,c.y-.34,c.z-.05),(c.x+.0,c.y,c.z-.004)),(50,(c.x-.03,c.y-.31,c.z-.03),(c.x+.005,c.y,c.z-.008))],52,3.0,[(1,(c.x,c.y,c.z-.01))],50,shake=.0015)
    else: go([(1,(c.x-.24,c.y-.56,c.z-.10),(c.x+.10,c.y+.1,c.z+.03)),(90,(c.x-.16,c.y-.44,c.z-.06),(c.x+.08,c.y+.1,c.z+.02))],46,2.6,[(1,c)],90,shake=.002)
elif SHOT=='slope':    # 104: the empty slope where it happened, the low sun breaking through the mist behind the trees
    os.environ.setdefault('SKY','.50'); os.environ.setdefault('BACK','760'); os.environ.setdefault('SUNE','3.4'); os.environ.setdefault('SUNC','.66,.80,1'); os.environ.setdefault('EXPO','.15'); rim((BURN[0]-3.4,BURN[1]+3.6,3.2),(BURN[0],BURN[1],.3),EV('RIM',900.),.35,(1,.66,.34)); rim((BURN[0]+3.,BURN[1]-3.,2.6),(BURN[0],BURN[1],.3),EV('COOL',190.),1.0,(.42,.62,1)); HOT+=[(BURN[0],BURN[1],1.25)]; os.environ['BURNT']='1'; terrain(); rock(BURN[0]-1.75,BURN[1]+1.0,1.8,'namaqualand_boulder_04',20); rock(BURN[0]+1.6,BURN[1]+.7,2.2,'namaqualand_boulder_05',150,sink=.45); rock(BURN[0]+.1,BURN[1]+2.1,2.4,'namaqualand_boulder_06',90,sink=.5); dress(); burnt_props(40); mist(7.0,.26)
    go([(1,P(BURN[0]-.55,BURN[1]-2.5,.62),P(BURN[0]+.05,BURN[1]+.3,.34)),(70,P(BURN[0]-.35,BURN[1]-2.1,.60),P(BURN[0]+.05,BURN[1]+.4,.32))],30,3.2,[(1,P(BURN[0],BURN[1]-.3,.1))],70,den=.055)
elif SHOT=='stalks':   # 105: charred heather stalks in the wind
    os.environ['BURNT']='1'; bx,by=BURN; HOT+=[(bx,by,1.2)]; terrain(xr=(-4,7),yr=(0,9),res=.02); rock(bx+1.0,by+1.5,1.6,'namaqualand_boulder_04',20); dress(n_rock=20,n_grass=260,n_fern=40,yr=(1,9)); burnt_props(46); ch=flat('char',(.016,.014,.013),.92,bump=.8,nscale=40); ash=flat('ash',(.16,.15,.145),.95,bump=.6,nscale=90)
    from stage import curve; rr=random.Random(6); ST=[]
    for k in range(120):
        x_,y_=bx+rr.gauss(0,.24),by+rr.gauss(.02,.16); g=h(x_,y_); ln=rr.uniform(.05,.17); a_=rr.random()*6.28; ln_=rr.uniform(.1,.5); P_=[(0,0,-.01),(math.cos(a_)*ln*ln_*.4,math.sin(a_)*ln*ln_*.4,ln*.5),(math.cos(a_)*ln*ln_,math.sin(a_)*ln*ln_,ln)]; o=curve(P_,rr.uniform(.0009,.0022),ch,'Stalk'); o.location=(x_,y_,g); o.data.splines[0].bezier_points[-1].radius=.35 if o.data.splines[0].type=='BEZIER' else 1
        for t_ in range(rr.randint(1,4)):
            z_=rr.uniform(.35,.95); q=Vector(P_[1]).lerp(Vector(P_[2]),(z_-.35)/.65); b_=rr.random()*6.28; l2=rr.uniform(.012,.035); o2=curve([tuple(q),tuple(q+Vector((math.cos(b_)*l2,math.sin(b_)*l2,l2*.8)))],.0007,ch if rr.random()<.8 else ash,'Twiglet'); o2.parent=o
        for f_ in range(1,74,9): o.rotation_euler=(math.radians(3.5*math.sin(f_*.09+x_*7)),math.radians(4.5*math.sin(f_*.07+y_*9)),0); o.keyframe_insert('rotation_euler',frame=f_)
    area((bx+.8,by+1.0,h(bx,by)+.7),(bx,by,h(bx,by)+.05),34,.5,(.95,.97,1),name='Rake'); area((bx-1.0,by-.1,h(bx,by)+.5),(bx,by,h(bx,by)+.05),6,.4,(1,.78,.55),name='Kick'); mist(by+.7,.3)
    go([(1,(bx-.10,by-.62,h(bx,by)+.13),(bx+.02,by,h(bx,by)+.085)),(66,(bx+.05,by-.56,h(bx,by)+.12),(bx+.03,by,h(bx,by)+.085))],52,2.8,[(1,(bx,by-.06,h(bx,by)+.08))],66,den=.05,shake=.002)
elif SHOT=='darktrail':   # 111: high above the dark trail
    dusk(.75); os.environ.setdefault('FOGY','-8.9'); os.environ.setdefault('DEN','.05'); terrain(); rock(tx(1)+1.4,1.4,1.8,'namaqualand_boulder_04',30); rock(tx(3)-1.6,3.2,2.0,'namaqualand_boulder_06',200); rock(tx(-1)-1.3,-.7,1.2,'boulder_01',20); dress(); mist(3.0,.2)
    rim((2.6,6.5,6.0),(0,3,0),EV('MOON',1100.),1.2,(.55,.72,1)); go([(1,P(-.5,-3.2,3.4),P(tx(2),2.2,.1)),(77,P(-.2,-2.4,3.2),P(tx(2.6),2.8,.1))],30,3.2,[(1,P(tx(1),1,.1))],77)
elif SHOT in('darkboots','herboots'):   # 110: her smooth boots on wet rock in the dark; 144: the same trail, grey light
    for m_ in {m for n_ in her.COAT+['Skirt'] for o_ in [bpy.data.objects.get(n_)] if o_ for m in o_.data.materials if m}:       # matte wool: no shiny ridges when the moon comes from behind
        b_=next((x for x in m_.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None)
        if not b_: continue
        for k_,v_ in (('Roughness',1.),('Specular IOR Level',.06),('Coat Weight',0.),('Sheen Weight',.10),('Sheen Roughness',.9)):
            for l_ in list(b_.inputs[k_].links): m_.node_tree.links.remove(l_)
            b_.inputs[k_].default_value=v_
    for m_ in {m for o_ in kit.family(HER[0]) if o_.name.startswith('Boots') for m in o_.data.materials if m}:      # worn leather, not wet plastic
        b_=next((x for x in m_.node_tree.nodes if x.type=='BSDF_PRINCIPLED'),None)
        for k_,v_ in (('Roughness',.62),('Specular IOR Level',.35),('Coat Weight',0.)) if b_ else ():
            for l_ in list(b_.inputs[k_].links): m_.node_tree.links.remove(l_)
            b_.inputs[k_].default_value=v_
    dark_=SHOT=='darkboots'; dusk(.75) if dark_ else None; os.environ.setdefault('FOGY','.8'); HOT+=[(0,y_,1.0) for y_ in np.arange(-6,10,1.)]; terrain(); rock(-1.5,1.6,1.4,'namaqualand_boulder_06',40); rock(1.4,2.2,1.6,'namaqualand_boulder_04',10); rock(.75,-.55,.5,'rock_07',30); rock(-.85,.2,.6,'boulder_01',30); dress(); clip=her_walks(0.,.42,34.); g_=h(0,0)
    rim((1.9,2.6,2.2),(0,0,.3),EV('MOON',80. if dark_ else 120.),1.9 if dark_ else .8,(.55,.72,1) if dark_ else (.92,.96,1)); rim((-1.6,-.5,.8),(0,0,.2),18. if dark_ else 26.,.5,(.6,.76,1) if dark_ else (1,.93,.84))
    if dark_: go_her([(1,(.36,-1.55,g_+.17),(.02,.10,g_+.26)),(78,(.28,-1.05,g_+.19),(.02,.6,h(0,.6)+.28))],42,2.4,[(1,(0,-.05,g_+.12)),(78,(0,.5,h(0,.5)+.12))],78,clip,shake=.003)
    else: go_her([(1,(-.85,-.55,g_+.10),(.02,.15,g_+.17)),(48,(-.80,-.25,g_+.10),(.02,.45,h(0,.45)+.17))],45,2.4,[(1,(0,.0,g_+.12)),(48,(0,.35,h(0,.35)+.12))],48,clip,shake=.003)
elif SHOT in('herfront','herhand','herup'):   # 116: she comes out of the fog, face blank; 117: her gloved hand; 143: up the trail from behind
    HOT+=[(0,y_,1.2) for y_ in np.arange(-8,14,1.)]; terrain(); rock(-2.2,2.6,2.2,'namaqualand_boulder_06',40); rock(2.3,3.6,2.4,'namaqualand_boulder_04',10); dress()
    if SHOT=='herup':
        mist(4.4,.22); clip=her_walks(1.2,.40,30.); tie_hair(clip,52); rim((2.4,4.2,3.2),(0,1.2,1.2),300,1.2); rim((-2.2,.2,1.8),(0,1.2,1.1),40,1.0); go_her([(1,(-.42,-1.9,h(-.42,-1.9)+1.02),(.02,1.6,h(0,1.6)+1.10)),(53,(-.34,-1.3,h(-.34,-1.3)+1.02),(.02,2.0,h(0,2.0)+1.10))],38,2.2,[(1,(0,1.2,h(0,1.2)+1.1)),(53,(0,1.6,h(0,1.6)+1.1))],53,clip,den=.075)
    else:
        os.environ.setdefault('FOGY','.9'); r=HER[0]; spd,c0=(.30 if SHOT=='herfront' else .05),34.; r.rotation_euler=(0,0,math.radians(-20)); r.location=(0,0,0); bpy.context.view_layer.update(); sc().frame_set(int(c0)); bpy.context.view_layer.update(); q=HER[1].matrix_world@HER[1].pose.bones['hips'].head; r.location=(-q.x,-q.y,h(0,0)+.03); clip=lambda f:c0+(f-1)*spd; bpy.context.view_layer.update(); hb_=lambda b:HER[1].matrix_world@HER[1].pose.bones[b].head
        rim((2.0,1.8,2.8),(0,0,1.3),EV('RK',150.),1.0); rim((-1.9,-1.1,2.0),(0,0,1.35),EV('K1',34.),.8)
        if SHOT=='herfront': go_her([(1,(-.55,-2.5,h(0,-2.5)+1.18),(.0,0,h(0,0)+1.40)),(67,(-.42,-2.05,h(0,-2.05)+1.26),(-.03,-.3,h(0,0)+1.44))],55,5.6,[(1,(0,-.13,h(0,0)+1.5)),(67,(-.05,-.50,h(0,0)+1.5))],67,clip,den=.09)
        else:
            hb=hb_('hand.R')
            def hand_(s_):                                      # where the glove itself is, not its bone
                dg=bpy.context.evaluated_depsgraph_get(); b0=hb_('hand.R'); best=None
                for o in kit.family(HER[0]):
                    if o.type!='MESH' or not ('glove' in o.name.lower() or o.name.lower().startswith('hand')) or o.hide_render: continue
                    ev=o.evaluated_get(dg); me=ev.to_mesh(); V=[ev.matrix_world@v.co for v in me.vertices][::7]; ev.to_mesh_clear(); V=[v for v in V if (v-b0).length<.26]
                    if len(V)>20: c=sum(V,Vector())/len(V); best=c if best is None else best; print('GLOVE',o.name,len(V),tuple(round(x,3) for x in c),'bone',tuple(round(x,3) for x in b0))
                return best or b0
            K_=[]
            for f_ in (1,14,27,40,53): sc().frame_set(int(clip(f_))); bpy.context.view_layer.update(); K_.append((f_,hand_(sc())))
            k=K_[0][1]; area((k.x-.55,k.y-.55,k.z+.45),k,EV('GL',9.),.30,(.92,.95,1),name='Glove light'); area((k.x-.75,k.y+.40,k.z+.22),k,EV('GR',16.),.18,(.86,.93,1),name='Glove edge'); print('HAND',K_[0],K_[-1])
            go_her([(f_,(p_.x-.42+.06*(f_/53),p_.y-.50+.05*(f_/53),p_.z+.08),(p_.x+.015,p_.y,p_.z+.01)) for f_,p_ in K_],58,14.,K_,53,clip,den=.09,shake=.002)
elif SHOT=='final':    # 146: into the fog until it turns white, the title letters dissolving
    HOT+=[(0,y_,1.35) for y_ in np.arange(-8,14,1.)]; terrain(); dress(); mist(2.4,.10); mist(10.5,.3); m2=stone(.12); LX,LY,LZ=EV('LX',.62),EV('LY',7.4),h(0,7.4)+EV('LZ',1.15)
    for t_,z_ in (('ISDAL',1.02),('WOMAN',0.)): L2=letters(t_,LX,LY,EV('LS',1.25),m2,.12,'CENTER',1.06); L2.location.z=LZ+z_*1.0; os.environ.setdefault('FOGY','2.2')
    go([(1,P(0,-3.2,1.25),(0,6,h(0,6)+1.6)),(68,P(0,-1.6,1.30),(0,6,h(0,6)+1.75))],32,3.2,[(1,(0,4,h(0,4)+1))],68,den=.085)
elif SHOT=='push':       # 2: low push over wet boulders toward the fog
    HOT+=[(float(tx(-3)),-3,1.0)]
    terrain(); rock(tx(-.8)-1.35,-.6,1.7,'namaqualand_boulder_04',40); rock(tx(1.2)+1.75,1.4,2.1,'namaqualand_boulder_06',110); rock(tx(-2)+.95,-1.7,.8,'boulder_01',10); dress(); mist(1.0)
    go([(1,P(tx(-4),-4.0,.62),P(tx(3)-.2,3,1.2)),(58,P(tx(-3.4)+.1,-3.2,.6),P(tx(3)-.2,4,1.25))],28,2.8,[(1,P(tx(-.8)-1.35,-.6,.6)),(58,P(tx(1.2)+1.2,1.4,.6))],58)
elif SHOT=='boulder':  # 3: slide along a mossy boulder
    os.environ.setdefault('FOGY','-8.9'); os.environ.setdefault('DEN','.04')
    terrain(); HOT+=[(-.5,-1.2,1.3)]; rock(-1.25,.55,1.55,'namaqualand_boulder_04',70,sink=.05); rock(.35,1.2,1.3,'namaqualand_boulder_02',200); dress()
    go([(1,P(.05,-1.75,.62),P(-1.15,.5,.86)),(58,P(-.40,-1.85,.60),P(-1.15,.5,.84))],45,2.0,[(1,P(-1.0,-.05,.75))],58)

elif SHOT=='boots':    # 4: low behind the father's boots, the girls ahead in soft focus
    HOT+=[(float(tx(-1.2)),-1.2,1.0)]; terrain(); rock(tx(-.7)-.95,-.75,.8,'rock_07'); rock(tx(1)+1.4,1.2,1.5,'namaqualand_boulder_04',30); dress(); F=family(-.55,46,gy=(1.35,1.9),ph=.05); mist(3.2,.2)
    y0=-1.85; x0=float(tx(y0)); rim((x0+2.2,3.0,2.6),P(tx(0),0,.5),260,objs=F); rim((x0-2.4,.4,1.6),P(tx(-.5),-.5,.3),70,objs=F)
    go([(1,P(x0+.10,y0,.24),P(float(tx(.6))+.02,.6,.62)),(38,P(x0+.08,y0+.22,.22),P(float(tx(.8)),.8,.60))],32,2.0,[(1,P(tx(-.5),-.5,.2)),(38,P(tx(-.25),-.25,.2))],38)
elif SHOT=='turn':     # 5: the father turns off the path, seen close from behind
    HOT+=[(0.4,.3,1.2),(float(tx(-1)),-1.4,.8)]; terrain(); rock(1.9,1.9,1.7,'namaqualand_boulder_04',80); rock(-1.5,2.0,1.5,'boulder_01'); dress(); mist(2.6,.25)
    a=actor('father'); hd=math.radians(62); gait.setup_walk(a,(.05,-.1),hd,h,1,40,T=2.8,step=.38,phase0=.3)
    for f,z in ((1,0),(36,-26)): bone(a,'head',4,0,z*.7,f); bone(a,'neck',3,0,z*.3,f)
    b=actor('daughter_older'); gait.setup_walk(b,(-.62,1.05),math.radians(82),h,1,40,T=2.6,step=.3,phase0=.1); slim(b); c=actor('daughter_younger'); gait.setup_walk(c,(-1.05,.75),math.radians(85),h,1,40,T=2.6,step=.26,phase0=.6)
    rim((2.6,2.6,3.2),(0.1,.1,1.4),300,objs=[a,b,c]); rim((-2.6,-.2,2.2),(0,0,1.3),60,objs=[a,b,c])
    go([(1,P(-.75,-1.75,1.45),P(.12,.3,1.38)),(36,P(-.62,-1.5,1.45),P(.22,.5,1.40))],50,2.0,[(1,(.05,-.12,h(0,0)+1.5)),(36,(.2,.12,h(0,0)+1.5))],36)
elif SHOT=='stop':     # 6: his boots stop dead on wet stone
    HOT+=[(.0,.0,.75),(-.6,-.75,.5)]; terrain(); rock(.8,.7,.6,'boulder_01'); rock(-1.0,.9,1.0,'namaqualand_boulder_06'); dress(); 
    a=actor('father'); gw=gait.setup_walk(a,(.0,-.32),math.radians(80),h,1,24,T=2.9,step=.40,phase0=EV('PH',.715)); ah=a.data.bones['foot.L'].head_local.z
    for sd,(sg,ik,po,fr) in gw['legs'].items():                  # he stops: the front foot rolls flat and the heel behind comes down, both stand still
        q0=ik.location.copy(); q1=Vector((q0.x,q0.y,h(q0.x,q0.y)+max(0.,a['base']-.004)+ah-(.008 if sd=='L' else .002))); rf=(Matrix.Rotation(math.radians(80)+math.pi/2,3,'Z')@a.data.bones[f'foot.{sd}'].matrix_local.to_3x3()).to_quaternion()
        ik.location=q1; ik.keyframe_insert('location',frame=29); fr.rotation_quaternion=rf; fr.keyframe_insert('rotation_quaternion',frame=29)
    for q_ in a.children_recursive:
        if q_.name.startswith('Laces'): q_.hide_render=True
    rim((1.8,1.9,1.4),(0,0,.2),120,.8,objs=[a]); rim((-1.6,.3,.9),(0,0,.2),35,.6,objs=[a])
    go([(1,P(-.80,-.92,.17),P(.06,.02,.15)),(36,P(-.70,-.84,.15),P(.07,.02,.14))],50,2.4,[(1,P(.0,.0,.1))],36)
elif SHOT=='face':     # 7: the father's face, three-quarter; his arm comes out to hold the older girl back
    HOT+=[(0,0,1.1),(.5,-1.2,.9)]; terrain(); rock(-1.9,1.2,2.6,'namaqualand_boulder_04',200); rock(.9,2.6,2.6,'namaqualand_boulder_05',70); dress(); mist(1.3,.2)
    a=stand('father',0,0,0); b=stand('daughter_older',-.52,.12,-8); 
    bone(a,'head',2,0,10,1); bone(a,'head',9,0,-2,43); bone(a,'uarm.R',10,-12,0,1); bone(a,'uarm.R',-32,-42,0,34); bone(a,'farm.R',-12,0,0,1); bone(a,'farm.R',-30,0,0,34); bone(a,'chest',4,0,0); bone(b,'head',6,0,-10)
    rim((-2.1,1.2,2.5),(0,0,1.6),240,1.0,objs=[a,b]); rim((1.9,-.9,2.0),(0,0,1.6),26,1.4,objs=[a,b])
    go([(1,P(.62,-1.02,1.50),P(-.05,0,1.60)),(43,P(.52,-.86,1.52),P(-.06,0,1.61))],62,1.8,[(1,P(.02,-.1,1.62))],43)
elif SHOT=='shoulder': # 8: over his shoulder, fog thins over the burnt place between the boulders
    os.environ['BURNT']='1'; HOT+=[(BURN[0],BURN[1],1.25),(.75,1.2,.9),(1.1,2.6,.8)]; terrain(); rock(BURN[0]-1.75,BURN[1]+1.0,1.8,'namaqualand_boulder_04',20); rock(BURN[0]+1.6,BURN[1]+.7,2.2,'namaqualand_boulder_05',150,sink=.45); rock(BURN[0]+.1,BURN[1]+2.1,2.4,'namaqualand_boulder_06',90,sink=.5); rock(BURN[0]+1.3,BURN[1]-1.3,.9,'boulder_01'); dress(); burnt_props()
    a=stand('father',.80,1.24,180-24); bone(a,'head',10,0,0); breathe(a,50); rim((3.6,3.0,3.4),(1.0,1.1,1.5),200,1.2,objs=[a])
    area((BURN[0]-.9,BURN[1]-.6,h(*BURN)+4.2),(*BURN,h(*BURN)),EV('HOLE',42.),.9,(.95,.97,1),name='Hole',spread=50)
    go([(1,P(.18,.62,1.72),P(BURN[0]+.30,BURN[1]-.1,.25)),(46,P(.22,.78,1.70),P(BURN[0]+.22,BURN[1]-.1,.25))],42,2.2,[(1,P(.75,1.15,1.55)),(10,P(.75,1.15,1.55)),(28,P(BURN[0],BURN[1]-.2,.2))],46)
elif SHOT=='macro':    # 9: slide over scorched ground: melted bottle, charred cloth
    os.environ['BURNT']='1'; HOT+=[(BURN[0],BURN[1],1.2)]; terrain(xr=(-4,7),yr=(0,9),res=.02); rock(BURN[0]+1.0,BURN[1]+1.1,1.6,'namaqualand_boulder_04',20); dress(n_rock=20,n_grass=260,n_fern=40,yr=(1,9)); burnt_props(60)
    bx,by=BURN; bot=melted_bottle((bx-.05,by-.08,h(bx-.05,by-.08)+.035),25); charred_cloth(bx+.28,by+.12)
    for _ in range(40): rock(bx+random.uniform(-.9,.9),by+random.uniform(-.6,.6),random.uniform(.03,.09),'rock_09')
    s1=area((bx+1.0,by+1.2,h(bx,by)+.9),(bx,by,h(bx,by)),45,.5,(.95,.97,1),name='Rake'); area((bx-1.2,by+.4,h(bx,by)+.5),(bx,by,h(bx,by)),8,.4,(1,.75,.5),name='Kick')
    go([(1,(bx-.42,by-.62,h(bx,by)+.24),(bx-.1,by-.05,h(bx,by)+.03)),(77,(bx-.12,by-.60,h(bx,by)+.20),(bx+.14,by+.02,h(bx,by)+.03))],60,3.2,[(1,(bx-.05,by-.10,h(bx,by)+.05)),(77,(bx+.2,by+.06,h(bx,by)+.04))],77,den=.03,shake=.002)

elif SHOT=='pboots':   # 20: two officers' boots come up the trail between boulders
    HOT+=[(float(tx(y_)),y_,1.0) for y_ in (-1.5,-.5,.6,1.8)]; terrain(); rock(tx(-1)+1.55,-.7,1.5,'namaqualand_boulder_04',200); rock(tx(1.6)-1.7,1.5,1.9,'namaqualand_boulder_06',60); dress(); mist(3.4,.2)
    a=actor('constable'); gait.setup_walk(a,(float(tx(.9))-.26,.95),-math.pi/2,h,1,44,T=2.7,step=.42,phase0=.35); b=actor('detective_older'); gait.setup_walk(b,(float(tx(2.1))+.34,2.0),-math.pi/2,h,1,44,T=2.9,step=.42,phase0=.8)
    bpy.context.view_layer.update(); import legs; [legs.coatwalk(q_,44) for q_ in (a,b)]
    rim((-2.4,3.2,2.6),(tx(.8),.8,.7),260,objs=[a,b]); rim((2.6,.2,1.6),(tx(.8),.8,.5),45,objs=[a,b])
    go([(1,P(tx(-1)+.30,-1.05,.13),P(tx(.9)-.1,.9,.30)),(44,P(tx(-1)+.20,-.95,.12),P(tx(.9)-.1,.7,.28))],40,2.2,[(1,P(tx(.7)-.2,.75,.25)),(44,P(tx(.2)-.2,.30,.25))],44)
elif SHOT=='torch':    # 21: beside them at knee height, wet heather sliding past the lens
    HOT+=[(float(tx(y_)),y_,.75) for y_ in np.arange(-3,3,.6)]; os.environ.setdefault('FOGY','-8.9'); os.environ.setdefault('DEN','.045'); terrain(); rock(1.9,1.3,1.8,'namaqualand_boulder_05',120); dress()
    a=actor('detective_older'); gait.setup_walk(a,(float(tx(-.9)),-1.0),math.pi/2,h,1,56,T=4.35,step=.44,phase0=.1); b=actor('constable'); gait.setup_walk(b,(float(tx(.3))+.45,.25),math.pi/2,h,1,56,T=4.1,step=.42,phase0=.25)
    import legs; [legs.coatwalk(q_,56) for q_ in (a,b)]; a['held']=1
    bpy.context.view_layer.update()
    rim((1.6,2.4,2.4),(0,0,.7),520,objs=[a,b]); rim((-2.6,-.2,1.9),(0,0,.5),110,objs=[a,b])
    go([(1,P(tx(-1)-1.55,-1.20,.50),P(tx(-.6)+.1,-.75,.62)),(56,P(tx(-.55)-1.50,-.72,.48),P(tx(-.2)+.1,-.25,.60))],35,2.0,[(1,P(tx(-.8),-.8,.5)),(56,P(tx(-.3),-.35,.5))],56)
elif SHOT=='detface':  # 22: the older detective, three-quarter, fog behind
    HOT+=[(0,0,1.1),(.5,-1.2,.9)]; terrain(); rock(-2.2,1.6,2.6,'namaqualand_boulder_06',20); rock(1.7,2.4,2.4,'namaqualand_boulder_04',150); dress(); mist(1.6,.2)
    a=stand('detective_older',0,0,14); b=stand('constable',1.35,1.45,-30); breathe(a,77); bone(a,'head',7,4,-6,1); bone(a,'head',-2,2,8,77)
    rim((-2.0,1.4,2.5),(0,0,1.6),150,1.0,objs=[a,b]); rim((1.55,-1.15,1.75),(0,0,1.60),EV('K1',33.),1.5,objs=[a,b]); rim((-.9,-1.7,.75),(0,0,1.5),EV('K2',2.),1.2,objs=[a,b])      # soft light all round the face, no hard half shadow
    go([(1,P(-.66,-1.12,1.56),P(.06,0,1.60)),(77,P(-.52,-.90,1.57),P(.05,0,1.61))],62,1.8,[(1,P(0,-.1,1.62))],77)
elif SHOT=='label':    # 18, 19: ONE / THE ERASURE woven into a label on the scorched ground
    os.environ['BURNT']='1'; bx,by=BURN; HOT+=[(bx,by,1.2)]; terrain(xr=(-4,7),yr=(0,9),res=.02); rock(bx+1.0,by+1.1,1.6,'namaqualand_boulder_04',20); dress(n_rock=20,n_grass=260,n_fern=40,yr=(1,9)); burnt_props(60)
    for _ in range(60): rock(bx+random.uniform(-.9,.9),by+random.uniform(-.6,.6),random.uniform(.02,.07),'rock_09')
    import desk_label as DL; DL.label((bx,by,h(bx,by)+.045),-9,ground=h); s1=area((bx+.7,by+.8,h(bx,by)+.5),(bx,by,h(bx,by)),16,.35,(.95,.97,1),name='Rake'); area((bx-.9,by+.3,h(bx,by)+.4),(bx,by,h(bx,by)),4,.3,(1,.75,.5),name='Kick')
    go([(1,(bx-.030,by-.200,h(bx,by)+.185),(bx-.012,by+.006,h(bx,by)+.034)),(62,(bx+.010,by-.170,h(bx,by)+.160),(bx+.006,by-.004,h(bx,by)+.034))],70,5.6,[(1,(bx-.02,by+.012,h(bx,by)+.038)),(24,(bx-.01,by+.012,h(bx,by)+.038)),(36,(bx+.0,by-.016,h(bx,by)+.034)),(62,(bx+.0,by-.016,h(bx,by)+.034))],62,den=.03,shake=.0015)
elif SHOT in('ribbon','low'):   # 30, 31: her from behind, dark hair tied with the blue ribbon; then from low at her side
    HOT+=[(0,y_,1.3) for y_ in np.arange(-8,14,1.)]; terrain(); rock(-2.4,2.6,2.2,'namaqualand_boulder_06',40); rock(2.6,3.6,2.4,'namaqualand_boulder_04',10); dress(); mist(3.2,.2)
    os.environ.setdefault('DEN','.050'); clip=her_walks(0.,.30,30.)
    n=54 if SHOT=='ribbon' else 70; A,B=tie_hair(clip,n); V3=lambda v,x,y,z:(v.x+x,v.y+y,v.z+z)
    if SHOT=='ribbon':
        rim(V3(A,1.7,1.9,.9),V3(A,0,.1,0),120,.9); rim(V3(A,-1.3,-1.2,.6),V3(A,0,.1,0),20,.8)
        go_her([(1,V3(A,-.34,-.74,.07),V3(A,.05,.1,.0)),(n,V3(B,-.20,-.56,.05),V3(B,.035,.1,.0))],65,2.8,[(1,V3(A,0,-.01,0)),(n,V3(B,0,-.01,0))],n,clip,shake=.003)
    else:
        rim(V3(A,-1.7,1.5,.9),V3(A,0,.1,0),130,.9); rim(V3(A,1.6,-.9,.1),V3(A,0,.1,0),26,.8)
        go_her([(1,V3(A,.62,-.42,-.40),V3(A,.0,.12,.0)),(n,V3(B,.66,-.22,-.36),V3(B,.0,.12,.0))],50,2.8,[(1,V3(A,.02,.02,0)),(n,V3(B,.02,.02,0))],n,clip,shake=.003)
elif SHOT in('props','packet'):   # 32: what lay beside her, seen from above; 33: down at the lunch packet, the pill bottle soft behind
    os.environ['BURNT']='1'; bx,by=BURN; HOT+=[(bx,by,1.2)]; terrain(xr=(-4,7),yr=(0,9),res=.02); rock(bx+1.0,by+1.1,1.6,'namaqualand_boulder_04',20); dress(n_rock=20,n_grass=260,n_fern=40,yr=(1,9)); burnt_props(60)
    for _ in range(60): rock(bx+random.uniform(-.9,.9),by+random.uniform(-.6,.6),random.uniform(.02,.07),'rock_09')
    import desk_label as DL; at=lambda x,y,z=0:(bx+x,by+y,h(bx+x,by+y)+z)
    DL.lunch(at(-.045,-.055,.008),-8); DL.pills(at(.060,.055,.026),-62); melted_bottle(at(-.028,.120,.032),192,1); melted_bottle(at(.150,-.075,.040),74,2,(.30,.28,.24))
    area(at(.7,.8,.5),at(0,0),18,.35,(.95,.97,1),name='Rake'); area(at(-.9,.3,.45),at(0,0),5,.3,(1,.75,.5),name='Kick')
    if SHOT=='props': go([(1,at(.05,-.30,.46),at(.03,.002,.02)),(60,at(.0,-.25,.40),at(.015,-.004,.02))],37,5.0,[(1,at(-.02,-.05,.04)),(60,at(-.03,-.05,.04))],60,den=.03,shake=.0015)
    else: go([(1,at(-.16,-.30,.135),at(.0,-.020,.022)),(60,at(-.10,-.28,.120),at(.012,-.020,.024))],46,5.6,[(1,at(-.05,-.09,.03)),(60,at(-.045,-.09,.03))],60,den=.03,shake=.0015)
elif SHOT=='twig':     # 27: a bare twig heavy with fog water; the valley is only colour behind it
    HOT+=[(0,0,1.4)]; terrain(); rock(-1.6,3.0,2.2,'namaqualand_boulder_04',60); rock(2.2,3.8,2.6,'namaqualand_boulder_06',140); dress(); import desk_label as DL; z_=h(0,0)+.85; DL.twig((0,0,z_)); area((.5,.7,z_+.5),(0,0,z_),16,.5,(.94,.97,1)); area((-.5,-.2,z_+.3),(0,0,z_),1.6,.3,(1,.88,.74)); mist(2.0,.2)
    go([(1,(-.035,-.30,z_+.004),(-.018,0,z_-.012)),(60,(.020,-.28,z_-.004),(.012,0,z_-.014))],80,3.2,[(1,(-.03,-.002,z_)),(60,(.01,-.002,z_))],60,shake=.0012,back=1000)
elif SHOT=='fogpush':  # 26: slow push up the empty trail between two boulders into rolling fog
    HOT+=[(float(tx(y_)),y_,.7) for y_ in np.arange(-3,6,.8)]; terrain(); rock(tx(1.6)-1.85,1.6,1.9,'namaqualand_boulder_04',140); rock(tx(2.6)+1.75,2.6,1.7,'namaqualand_boulder_04',20,sink=.42); dress(); mist(2.6,.26,vy=.9); mist(5.0,.35,vy=.9)
    go([(1,P(tx(-2.2),-2.2,.62),P(tx(3.)+.1,3.,.95)),(80,P(tx(-1.3),-1.3,.55),P(tx(3.)+.1,3.,1.0))],30,2.8,[(1,P(tx(.6)-.9,.4,.6)),(80,P(tx(1.)-.9,.6,.6))],80,back=1000)
elif SHOT=='edge':     # 39: ground level, fog rolls over a boulder's edge toward the lens
    HOT+=[(float(tx(y_)),y_,.6) for y_ in np.arange(-3,3,.6)]; terrain(); rock(tx(.2)-.55,.15,1.5,'namaqualand_boulder_04',140); rock(tx(1.9)+1.6,2.0,1.8,'namaqualand_boulder_04',20,sink=.42); dress(); mist(-.55,.30,vy=1.1); mist(1.5,.35,vy=1.1); mist(2.2,.75,vy=1.1,lo=.30,hi=.62)
    go([(1,P(tx(-1.9)+.20,-1.9,.16),P(tx(.4)-.05,.3,.55)),(86,P(tx(-1.7)+.02,-1.65,.20),P(tx(.4)-.05,.3,.62))],32,2.6,[(1,P(tx(.2)-.4,-.35,.5)),(86,P(tx(.2)-.4,-.35,.5))],86,back=1000)
elif SHOT=='crane':    # 38: high over the trail, dropping slowly between the slopes as fog rolls below
    HOT+=[(float(tx(y_)),y_,.8) for y_ in np.arange(-5,9,1.)]; os.environ.setdefault('FOGY','-1.0'); terrain(); rock(tx(.2)-1.7,.2,2.2,'namaqualand_boulder_05',10); rock(tx(1.7)+1.8,1.7,2.4,'namaqualand_boulder_04',160); rock(tx(3.6)-1.5,3.6,1.8,'namaqualand_boulder_06',60); dress(); mist(1.6,.35,vy=.9); mist(4.2,.4,vy=.9); os.environ.setdefault('EXPO','.75')
    go([(1,P(tx(-4.4)+.5,-4.6,3.5),P(tx(2.2),2.2,.3)),(67,P(tx(-4.0)+.3,-4.1,2.5),P(tx(2.4),2.4,.35))],30,4.0,[(1,P(tx(.6),.6,.3)),(67,P(tx(.6),.6,.3))],67,back=1100)
elif SHOT in('crouch','tweez'):   # 24: officers bent over the roped-off place; 23: gloved hands lift a burnt scrap with tweezers
    os.environ['BURNT']='1'; bx,by=BURN; HOT+=[(bx,by,1.5),(.75,1.2,.9),(1.1,2.6,.8),(bx,by-1.7,1.2)]; terrain(); rock(bx-2.85,by+1.75,1.9,'namaqualand_boulder_04',20); rock(bx+2.0,by+1.5,2.3,'namaqualand_boulder_05',150,sink=.45); dress(); burnt_props(50)
    wd=pbr('wood_table_worn',2,(.45,.38,.30),key='stake'); rp=flat('Rope',(.42,.35,.24),.9,noise=.4,nscale=500,bump=.6); Q=[(bx-1.35,by-1.05),(bx+1.35,by-1.0),(bx+1.45,by+.95),(bx-1.3,by+1.0)]; tp=[]
    for x_,y_ in Q: g=h(x_,y_); mb=MB(); mb.cyl((x_,y_,g-.1),(x_+.02,y_,g+.62),.017,wd,10); mb.obj('Stake'); tp.append(Vector((x_+.018,y_,g+.55)))
    for k in range(4):
        a_,b_=tp[k],tp[(k+1)%4]; c=bpy.data.curves.new('Rope','CURVE'); c.dimensions='3D'; c.bevel_depth=.0055; q=c.splines.new('POLY'); q.points.add(24)
        for i in range(25): t=i/24; v=a_.lerp(b_,t); v.z-=(.34 if k==2 else .16)*4*t*(1-t); q.points[i].co=(*v,1)
        c.materials.append(rp); link(bpy.data.objects.new('Rope',c))
    def crouch(name,x,y,rz,dz,back,hd,spread=.10,fwd=(.10,-.16)):
        """hips sink, feet stay planted: legs solved to the feet, knees forward"""
        a=stand(name,x,y,rz); bpy.context.view_layer.update(); M=a.matrix_world.copy(); R=M.to_3x3()
        for k,sd in enumerate('LR'):
            sg=1 if sd=='L' else -1; fb=a.data.bones[f'foot.{sd}']; p=M@fb.head_local+R@Vector((sg*spread*.5,-fwd[k],0)); p.z=h(p.x,p.y)+.09
            t=link(bpy.data.objects.new(f'{a.name}f{sd}',None)); t.location=p; pl=link(bpy.data.objects.new(f'{a.name}k{sd}',None)); pl.location=M@Vector((sg*(.12+spread*2.2),-1.6,.75))
            c=a.pose.bones[f'shin.{sd}'].constraints.new('IK'); c.target=t; c.chain_count=2; c.pole_target=pl; c.pole_angle=math.radians(-90)
            r=link(bpy.data.objects.new(f'{a.name}r{sd}',None)); r.rotation_mode='QUATERNION'; r.rotation_quaternion=(M@fb.matrix_local).to_quaternion(); q=a.pose.bones[f'foot.{sd}'].constraints.new('COPY_ROTATION'); q.target=r
        a.location.z-=dz; bone(a,'hips',back*.35,0,0); bone(a,'spine',back*.3,0,0); bone(a,'chest',back*.35,0,0); bone(a,'neck',hd*.4,0,0); bone(a,'head',hd*.6,0,0); bpy.context.view_layer.update(); return a
    if SHOT=='tweez':
        C0=Vector((bx-.02,by-.06,h(bx-.02,by-.06))); b=crouch('constable',bx+.02,by+.52,0,.56,40,-6,.16); tip=C0+Vector((.0,-.005,.135)); TR=cast.reach(b,'R',tuple(tip+Vector((-.050,.070,.078))),hand_rot=(EV('RX',-35.),EV('RY',0.),EV('RZ',20.))); cast.reach(b,'L',tuple(C0+Vector((.17,.09,.15))),hand_rot=(EV('LX',-60.),EV('LY',0.),EV('LZ',-40.))); bpy.context.view_layer.update()
        dg=bpy.context.evaluated_depsgraph_get(); hp=[o for o in b.children if o.name.startswith('Hand R')][0].evaluated_get(dg); pts=[hp.matrix_world@v.co for v in hp.data.vertices]; low=sorted(pts,key=lambda q:(q-tip).length)[:40]; g_=sum(low,Vector())/len(low); print('HANDR',g_[:],tip[:],[round(min(q[i] for q in pts),3) for i in range(3)],[round(max(q[i] for q in pts),3) for i in range(3)])
        stl=flat('TwSteel',(.50,.50,.49),.25,1,noise=.0); d=(g_-tip); L_=d.length+.05; d.normalize(); sd=d.cross(Vector((0,0,1))).normalized(); 
        for s_ in (1,-1):                                          # tweezers: two steel legs that meet at the scrap
            cu=bpy.data.curves.new('tw','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.0011; cu.extrude=.0016; q=cu.splines.new('BEZIER'); q.bezier_points.add(3)
            for bp,(t_,o_) in zip(q.bezier_points,((0,.0004),(.35,.0045),(.75,.0055),(1,.0008))): bp.co=tip+d*L_*t_+sd*o_*s_; bp.handle_left_type=bp.handle_right_type='AUTO'
            cu.materials.append(stl); link(bpy.data.objects.new('Tweezers',cu))
        o=charred_cloth(bx,by,.085,.070,.3,wool_scrap()); me=o.data; top=max(v.co.y for v in me.vertices); yc=[v.co.y for v in me.vertices]; xm=sum(v.co.x for v in me.vertices)/len(me.vertices); zm=min(v.co.z for v in me.vertices)
        for v in me.vertices: a_=(v.co.x-xm); b_=(top-v.co.y); v.co=Vector((a_*(1.5-.95*math.exp(-b_*22))+.004*math.sin(b_*60),(v.co.z-zm)*.10+.009*math.sin(a_*46)*min(1,b_*18)+.005*math.sin(b_*40),-b_))   # hangs from the tip in folds
        o.location=tuple(tip+Vector((0,0,.004))); o.rotation_euler=(.06,.10,.5); o.name='Scrap'
        env=MB(); pm=flat('Envelope',(.44,.39,.31),.85,noise=.25,nscale=40,bump=.3); E=C0+Vector((.10,.05,.085)); R_=Matrix.Rotation(.5,3,'Z')@Matrix.Rotation(-.9,3,'X'); f=lambda x,y,z: tuple(E+R_@Vector((x,y,z)))
        for s_,z_ in ((-.0012,0),(.0065,1)): env.quad([f(-.075,-.05,0),f(.075,-.05,0),f(.075,.05-.012*z_,s_*(1+2.4*z_)),f(-.075,.05-.012*z_,s_*(1+2.4*z_))],pm)
        o=env.obj('Envelope'); so=o.modifiers.new('s','SOLIDIFY'); so.thickness=.0005
        rim((bx+.9,by+1.3,C0.z+.9),tuple(tip),75,.6); rim((bx-1.0,by-.5,C0.z+.7),tuple(tip),26,.5,(1,.90,.76)); mist(by+1.2,.2)
        go([(1,tuple(tip+Vector((-.20,-.50,.12))),tuple(tip+Vector((.004,.02,.022)))),(77,tuple(tip+Vector((-.10,-.45,.09))),tuple(tip+Vector((.004,.02,.018))))],50,2.8,[(1,tuple(tip)),(77,tuple(tip))],77,shake=.003)
    SG=EV('SG',1.)
    if SHOT=='crouch':
        fa=lambda x,y: math.degrees(math.atan2(bx-x,-(by-y)))
        import people; a=cast.actor('detective_younger',(0,0,0),0); people.put(a,'24'); x_,y_=bx-.62,by+.34; dg=bpy.context.evaluated_depsgraph_get(); sh=[o for o in a.children if o.type=='MESH' and ('shoe' in o.name.lower() or 'sole' in o.name.lower() or 'boot' in o.name.lower())]; lowz=min((o.matrix_world@v.co).z for o in sh for v in o.evaluated_get(dg).data.vertices); print('SHOES',[o.name for o in sh],lowz); a.location=(x_,y_,h(x_,y_)+a.location.z-lowz-.012+EV('AZ',0.)); a.rotation_euler=(0,0,math.radians(fa(x_,y_)+EV('ARZ',-22.))); up=Vector((0,0,1)); kn=lambda ac,sd: ac.matrix_world@ac.pose.bones['shin.'+sd].head; bpy.context.view_layer.update()
        b=crouch('constable',bx+.62,by+.62,fa(bx+.62,by+.62),.10,46*SG,-18*SG,.12); fb=(Vector((bx,by,0))-Vector((bx+.62,by+.62,0))).normalized(); lb=up.cross(fb); bpy.context.view_layer.update(); KL,KR=kn(b,'L'),kn(b,'R')
        for sd,K,sg in (('L',KL,1),('R',KR,-1)): cast.reach(b,sd,tuple(K+up*.16+fb*.02+lb*sg*.02),pole=tuple(K-fb*.8+lb*sg*.8+up*.5))
        hands.hands(b,dict(curl=46,close=.8),dict(curl=46,close=.8))
        rim((bx+.4,by+3.2,h(bx,by)+3.0),(bx,by,h(bx,by)+.6),360,1.2,objs=[a],skip='Trousers'); rim((bx+.4,by+3.2,h(bx,by)+3.0),(bx,by,h(bx,by)+.6),360,1.2,objs=[b]); rim((bx-2.6,by-1.4,h(bx,by)+1.6),(bx,by,h(bx,by)+.6),50,1.0,objs=[a,b]); mist(by+1.6,.2)
        go([(1,(bx-1.05,by-2.45,h(bx-1.05,by-2.45)+.70),(bx-.08,by+.25,h(bx,by)+.55)),(77,(bx-.70,by-2.30,h(bx-.7,by-2.30)+.64),(bx-.08,by+.25,h(bx,by)+.57))],35,2.4,[(1,(bx-.5,by+.2,h(bx,by)+.6)),(77,(bx-.5,by+.2,h(bx,by)+.6))],77)
elif SHOT in('title','titleW'):   # 16, 17: ISDAL | WOMAN stand in the fog as mossy stone; she walks through the gap
    HOT+=[(0,y_,1.35) for y_ in np.arange(-8,14,1.)]+[(x_,4.2,.8) for x_ in np.arange(-6.5,6.6,1.)]+[(x_,y_,1.1) for x_ in np.arange(-6.5,-.9,1.) for y_ in (.6,2.,3.2)]
    terrain(); dress(n_rock=60,n_grass=300); m=stone()
    for _ in range(46):
        x_=random.choice([1,-1])*random.uniform(1.1,6.5); y_=random.uniform(-4.5,3.2); (x_<-.9 and y_>-1.9) or rock(x_,min(y_,.6),random.uniform(.25,1.0)*(.55+abs(x_)*.12)*(1 if y_<-1.6 else .42),sink=.3)
    for _ in range(700):
        x_=random.choice([1,-1])*random.uniform(.9,7); y_=random.uniform(-6,3.9); e=asset('grass_medium_01',(x_,y_,h(x_,y_)-.02),random.random()*360,random.uniform(.5,1.1),pick=random.randrange(3)); dry(e,(.50,.38,.22),.9)
    for _ in range(60):
        x_=random.choice([1,-1])*random.uniform(1.4,6.5); y_=random.uniform(-5,3.9); e=asset('fern_02',(x_,y_,h(x_,y_)-.02),random.random()*360,random.uniform(.4,.8),pick=random.randrange(3)); dry(e,(.42,.24,.12),.85)
    m2=stone(.27); L1=letters('ISDAL',-.78,4.2,2.05,m2,align='RIGHT',sp=1.28); L2=letters('WOMAN',.78,4.2,2.05,m,sp=.98); L3=letters('THE',-.86-3.0,4.2,.78,m2,.09)
    bpy.context.view_layer.update(); d1,d2=L1.dimensions.x,L2.dimensions.x; print('widths',d1,d2); L3.location=(-.78-d1+.02,4.2,1.535); mist(5.6,.3)
    for o in (L1,L2):                                                  # letters bed into the slope they stand on
        o.location.z=.10
    os.environ.setdefault('FOGY','4.7'); os.environ.setdefault('DEN','.065'); clip=her_walks(EV('HY',1.9 if SHOT=='title' else 3.5),.45,30.)
    rim((3.8,7.5,4.2),(1.5,4.2,.8),500,2.0,objs=None); rim((-3.6,1.2,2.8),(0,3,1.2),120,1.2); only([rim((-5.6,2.2,3.4),(-2.5,4.2,.8),EV('KL',3.),.8,(1,.93,.82))],[L1,L3],'keyL'); only([rim((-1.6,1.8,3.2),(3.0,4.2,.8),130,.8,(1,.93,.82))],[L2],'keyR')
    L3.location.x=-.78-L1.dimensions.x+.04; L3.location.z=1.10; print('w',L1.dimensions.x,L2.dimensions.x)
    if SHOT=='titleW': rim((-1.2,1.6,2.6),(1.6,4.0,.8),90,.9); rim((-2.6,6.2,2.4),(0,4.6,1.2),110,1.0)
    if SHOT=='title': go_her([(1,(.15,-6.0,.80),(.15,4.2,1.25)),(94,(.15,-5.0,.76),(.15,4.2,1.20))],EV('LENS',25.),2.8,[(1,(0,2.6,1.1)),(94,(0,3.6,1.1))],94,clip)
    else: go_her([(1,(2.3,1.9,.72),(.75,4.4,1.02)),(70,(1.55,1.75,.70),(.25,4.6,1.05))],42,2.0,[(1,(1.3,4.0,.9)),(70,(.95,4.0,.9))],70,clip)
