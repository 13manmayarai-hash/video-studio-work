# Shared parts for shots 40 to 146: open suitcase, free hands with sleeves, spoon, small things, lamps.
from desk import *
import desk,hands,money,garments as G,mathutils,bmesh
A2=f'{ROOT}/art/a2'
def begin(w=(.25,.4,.6),st=.03):
    bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(5); world(w,st)
def args():
    O=sys.argv[sys.argv.index('--')+1:]; return O[0],int(O[1]),int(O[2]),int(O[3]),[int(x) for x in O[4].split(',')],os.environ.get('SHOT','')
EV=lambda k,d: type(d)(os.environ.get(k,d))
def shoot(cam,lens,fs,focus,expo=0.,shake=.0012,**kw):
    if os.environ.get('ORBIT'):                                             # a second angle on the same moment, for checking limbs
        a,nr,up=[float(x) for x in os.environ['ORBIT'].split(',')]; q=[]
        for f,p,t in cam: v=Vector(p)-Vector(t); v=Matrix.Rotation(math.radians(a),3,'Z')@v*nr; v.z+=up; q.append((f,tuple(Vector(t)+v),t))
        cam=q; fs=11; area(tuple(Vector(q[0][1])+Vector((0,0,.5))),q[0][2],EV('CHECK',14.),.8,(1,1,1))
    out,W_,H_,SPP,FR,_=args(); camera(cam,lens,fs,focus,shake); setup(W_,H_,SPP,expo=EV('EXPO',float(expo)),**kw); print('objects',len(sc().objects)); render(out,FR)
def sm(t): t=max(0,min(1,t)); return t*t*(3-2*t)
def key(o,path,vals):
    """vals: [(frame,value)] eased"""
    for f,v in vals: setattr(o,path,v); o.keyframe_insert(path,frame=f)
def lathe(prof,m,n=64,name='Lathe',parent=None,uvk=1.):
    """prof: (radius,z)"""
    vs=[(r*math.cos(6.28318*j/n),r*math.sin(6.28318*j/n),z) for r,z in prof for j in range(n)]; fs=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(prof)-1) for j in range(n)]; me=bpy.data.meshes.new(name); me.from_pydata(vs,[],fs); u=me.uv_layers.new(name='UVMap')
    for p in me.polygons:
        i,j=divmod(p.index,n)
        for l,(a,b) in zip(p.loop_indices,((j,i),(j+1,i),(j+1,i+1),(j,i+1))): u.data[l].uv=(a/n*6.283*max(r for r,_ in prof)*uvk,prof[b][1]*uvk)
    me.materials.append(m); me.polygons.foreach_set('use_smooth',[True]*len(fs)); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); o=link(bpy.data.objects.new(name,me)); o.parent=parent; return o
def curve(pts,r,m,name='Curve',poly=False,res=4,parent=None):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=res; sp=c.splines.new('POLY' if poly else 'BEZIER'); q=sp.points if poly else sp.bezier_points; q.add(len(pts)-1)
    for a,p in zip(q,pts):
        if poly: a.co=(*p,1)
        else: a.co=p; a.handle_left_type=a.handle_right_type='AUTO'
    c.materials.append(m); o=link(bpy.data.objects.new(name,c)); o.parent=parent; return o
_hm={}
def hand(side,wrist,finger,palm,curl=40,close=.8,thumb=18,src='constable',sleeve='dark',length=.5,elbow=None,mat=None,uneven=.18,pinch=None,hem=True,knitted=False,gap=.0004,pose=None,wr=None):
    """a single hand with its sleeve. wrist: where the wrist is; finger: direction the hand points; palm: direction the palm faces; elbow: point the forearm comes from"""
    n='Hand '+side
    with bpy.data.libraries.load(f'{ROOT}/chars/{src}.blend',link=False) as (a,b): b.objects=[n]
    o=b.objects[0]; link(o); o.parent=None
    for m in list(o.modifiers):
        if m.type!='SUBSURF': o.modifiers.remove(m)
    if o.animation_data: o.animation_data_clear()
    kn=o.name+str(len(o.data.vertices)); hands.bend(o,curl=curl,close=close,thumb=thumb,uneven=uneven); _kn[o.data.name]=kn; o.name='Hand '+side; pm=hands.pinch(o,gap=.0125) if pinch else None; V=[v.co.copy() for v in o.data.vertices]; zt=max(v.z for v in V); top=[v for v in V if v.z>zt-.012]; C=sum(top,Vector())/len(top); s=1 if side=='R' else -1
    F=Vector(finger).normalized(); Pn=Vector(palm); Pn=(Pn-F*Pn.dot(F)).normalized(); X=Pn*s; Z=-F; Y=Z.cross(X); M=Matrix((X,Y,Z)).transposed().to_4x4(); o.matrix_basis=Matrix.Translation(Vector(wrist))@M@Matrix.Translation(-C)
    o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons)); o.data.materials.clear(); o.data.materials.append(mat or cotton()); o.name='FreeHand '+side
    el=Vector(elbow) if elbow else Vector(wrist)-F*.27; d=(el-Vector(wrist)); L=length; d.normalize(); q=d.to_track_quat('Z','Y'); sl={'dark':lambda:G.wool('SleeveDark',(.030,.032,.040),150),'suit':lambda:G.wool('SleeveSuit',(.045,.055,.085),150),'white':lambda:flat('SleeveWhite',(.62,.64,.65),.85,bump=.5,nscale=500),'green':lambda:G.wool('SleeveGreen',(.020,.095,.055),150),'coat':lambda:G.wool('SleeveCoat',(.040,.042,.050),150)}[sleeve]()
    N=56; R=64; vs=[]; rr=random.Random(3)
    for i in range(N+1):
        t=i/N; z=-.012+t*L; r=(.0345 if knitted else .0385)+.022*sm(t*1.7); 
        for j in range(R): a=6.28318*j/R; w=1+.05*math.sin(z*70+1.3*math.sin(a*2))*sm(t*5)*(.5+.5*math.sin(a+1))+.035*mathutils.noise.noise(Vector((math.cos(a)*1.5,math.sin(a)*1.5,z*14)))+.075*sm(t*4)*max(0,mathutils.noise.noise(Vector((math.cos(a)*.9+z*9,math.sin(a)*.9,z*30)))); vs.append(Vector(wrist)+q@Vector((r*w*math.cos(a)*1.02,r*w*math.sin(a)*.94,z)))
    fs=[(i*R+j,i*R+(j+1)%R,(i+1)*R+(j+1)%R,(i+1)*R+j) for i in range(N) for j in range(R)]; me=bpy.data.meshes.new('Sleeve'); me.from_pydata(vs,[],fs); u=me.uv_layers.new(name='UVMap')
    for l in me.loops: i,j=divmod(l.vertex_index,R); u.data[l.index].uv=(j/R*.3,i/N*L)
    me.materials.append(sl); me.polygons.foreach_set('use_smooth',[True]*len(fs)); so=link(bpy.data.objects.new('Sleeve',me)); k=so.modifiers.new('s','SOLIDIFY'); k.thickness=.004; k.offset=1; e=link(bpy.data.objects.new('HandRoot',None)); bpy.context.view_layer.update()
    cu=[o,so]
    if sleeve=='white': import labsleeve; bpy.data.objects.remove(so,do_unlink=True); cu=[o]+labsleeve.sleeve(Vector(wrist),q,L,wr or (.030 if knitted else .033))
    if sleeve!='white':                                            # shirt cuff closing the sleeve round the wrist
        top_=[Vector(wrist)+(o.matrix_basis@v.co-Vector(wrist)) for v in o.data.vertices if v.co.z>zt-.03]; loc=[q.inverted()@(p-Vector(wrist)) for p in top_]; cx,cy=[(max(p[k] for p in loc)+min(p[k] for p in loc))/2 for k in (0,1)]; pr=[(.10,.0),(-.020,.0),(-.0235,.0006),(-.0245,-.0006),(-.0235,-.002),(.01,-.003)]; rad=[]
        for j in range(48): a=6.28318*j/48; rad.append(max((p[0]-cx)*math.cos(a)+(p[1]-cy)*math.sin(a) for p in loc)+.0045)
        vs=[Vector(wrist)+q@Vector((cx+(rad[j]+dr)*math.cos(6.28318*j/48),cy+(rad[j]+dr)*math.sin(6.28318*j/48),z)) for z,dr in pr for j in range(48)]; fs=[(i*48+j,i*48+(j+1)%48,(i+1)*48+(j+1)%48,(i+1)*48+j) for i in range(5) for j in range(48)]; me=bpy.data.meshes.new('Shirt cuff'); me.from_pydata(vs,[],fs); me.materials.append(flat('shirtcuff',(.60,.60,.57),.85,noise=.05,nscale=500,bump=.15)); me.polygons.foreach_set('use_smooth',[True]*len(fs)); cu.append(link(bpy.data.objects.new('Shirt cuff',me)))
    if sleeve!='white' and hem:                                     # the glove is a garment: its hem runs over the cuff, a little loose, with a turned edge
        pr=[(-.060,-.010),(-.046,-.0030),(-.030,.0006),(-.018,.0026),(-.006,.0040),(.0035,.0054),(.0050,.0064),(.0062,.0056),(.0050,.0040),(-.004,.0026)]; lo=lambda j:.0011*math.sin(j*.39+1)+.0009*math.sin(j*.92)
        vs=[Vector(wrist)+q@Vector((cx+(rad[j]-.0035+dr+lo(j)*max(0,min(1,(z+.04)/.035)))*math.cos(6.28318*j/48),cy+(rad[j]-.0035+dr+lo(j)*max(0,min(1,(z+.04)/.035)))*math.sin(6.28318*j/48),z+.0012*math.sin(j*.26))) for z,dr in pr for j in range(48)]; fs=[(i*48+j,i*48+(j+1)%48,(i+1)*48+(j+1)%48,(i+1)*48+j) for i in range(len(pr)-1) for j in range(48)]; me=bpy.data.meshes.new('Glove hem'); me.from_pydata(vs,[],fs); me.materials.append(mat or cotton()); me.polygons.foreach_set('use_smooth',[True]*len(fs)); g_=link(bpy.data.objects.new('Glove hem',me)); g_.modifiers.new('s','SUBSURF').render_levels=2; cu.append(g_)
    if mat is None:                                                # three stitched ridges on the back of a cotton glove, one down to each gap between the fingers
        from mathutils.bvhtree import BVHTree
        bv=BVHTree.FromPolygons([v.co for v in o.data.vertices],[tuple(p.vertices) for p in o.data.polygons]); zk=zt-.083; row=[v for v in V if abs(v.z-zk)<.006]; y0,y1=min(v.y for v in row),max(v.y for v in row); xb=-s*.3+sum(v.x for v in row)/len(row); mz=flat('GloveSeam',(.44,.425,.385),.95,bump=.3,nscale=900)
        for k in (.30,.52,.73):
            P_=[]
            for i in range(26):
                t=i/25; z=zt-.024-.060*t; f=.5+(k-.5)*(.62+.38*t); hit,nr,_i,_d=bv.ray_cast(Vector((xb,y0+(y1-y0)*f,z)),Vector((s,0,0)))
                if hit: P_.append(hit+nr*(.0003 if nr.x*s<0 else -.0003))
            if len(P_)>8:
                for d_ in (-.0011,0,.0011): sm_=curve([tuple(p+Vector((0,d_,0))) for p in P_],.00062 if d_==0 else .0004,mz,'Glove seam',poly=True); sm_.matrix_basis=o.matrix_basis.copy(); cu.append(sm_)
    if knitted:                                                    # a true sewn cotton glove in place of the scanned hand
        import glovehand; at=glovehand.put(side,wrist,finger,palm,e,mat=mat,gap=gap,arm=tuple(q@Vector((0,0,1))),**({'pose':pose} if pose else {})); cu=cu[1:]; bad=[x for x in cu if x.name.split('.')[0] in('Glove seam','Shirt cuff')]; cu=[x for x in cu if x not in bad]; [bpy.data.objects.remove(x,do_unlink=True) for x in bad+[o]]
        for x in cu: x.parent=e
        if pinch: e.location=Vector(pinch)-at
        return e
    for x in cu: x.parent=e
    if pinch:                                                      # move the whole hand so that thumb and first finger meet at this point
        e.location=Vector(pinch)-o.matrix_world@Vector(pm)
    return e
_kn={}
def o_key(o): return _kn[o.data.name]
def _edges(o): E=np.empty(len(o.data.edges)*2,int); o.data.edges.foreach_get('vertices',E); return E.reshape(-1,2)
def cotton():
    """thin white cotton evidence glove: knit, seams, a little grey from use"""
    if 'cot' in _hm: return _hm['cot']
    m=flat('Cotton',(.50,.485,.44),.95,noise=.04,nscale=30,bump=.0,spec=.12); N=m.node_tree.nodes; L=m.node_tree.links; b=N['Principled BSDF']; tc=N.new('ShaderNodeTexCoord'); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=60; n.inputs['Detail'].default_value=8; n.inputs['Roughness'].default_value=.62; L.new(tc.outputs['Object'],n.inputs['Vector']); f=N.new('ShaderNodeTexNoise'); f.inputs['Scale'].default_value=1900; f.inputs['Detail'].default_value=2; L.new(tc.outputs['Object'],f.inputs['Vector']); c=N.new('ShaderNodeMath'); c.operation='MULTIPLY_ADD'; c.inputs[1].default_value=1.5; L.new(n.outputs[0],c.inputs[0]); L.new(f.outputs[0],c.inputs[2]); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.00022; L.new(c.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.3; r.color_ramp.elements[0].color=(.33,.31,.27,1); r.color_ramp.elements[1].position=.6; r.color_ramp.elements[1].color=(.55,.535,.49,1); L.new(n.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs['Base Color']); b.inputs['Sheen Weight'].default_value=.3; _hm['cot']=m; return m
def glove(col=(.030,.028,.027),kind='leather'):
    k=(col,kind)
    if k in _hm and _hm[k].name: return _hm[k]
    m=flat('Glove',col,.62 if kind=='leather' else .85,coat=.04 if kind=='leather' else 0,noise=.14,nscale=60,bump=.5 if kind=='leather' else .25); _hm[k]=m; return m
def latex(): return flat('Latex',(.36,.44,.50),.42,noise=.10,nscale=90,bump=.25,spec=.4)
def leather_case(loc=(0,0,0),rz=0,ang=70,w=.62,d=.42,h=.135,lining=(.27,.21,.15),col=(.40,.26,.17)):
    """her suitcase standing open: worn leather over fibreboard, brass corners and latches, cloth lining with a pocket. returns (root, lid pivot)"""
    e=link(bpy.data.objects.new('Case',None)); lea=pbr('brown_leather',3.2,col,rough=.75,bump=1.1,key='caseL'); lin=pbr('quatrefoil_jacquard_fabric',3.4,lining,rough=.9,bump=.5,sat=.4,key='caseLi'); br=flat('caseBrass',(.52,.36,.14),.34,1,noise=.22,nscale=70); st=flat('caseStitch',(.55,.44,.28),.9)
    def tray(z0,z1,up,parent):
        t=.006; mb=MB(); mb.box((-w/2,-d/2,z0),(w/2,d/2,z0+up*t) if up>0 else (w/2,d/2,z0),lea,0) if up>0 else mb.box((-w/2,-d/2,z0-t),(w/2,d/2,z0),lea,0)
        lo,hi=min(z0,z1),max(z0,z1)
        for a,b in (((-w/2,-d/2,lo),(w/2,-d/2+t,hi)),((-w/2,d/2-t,lo),(w/2,d/2,hi)),((-w/2,-d/2,lo),(-w/2+t,d/2,hi)),((w/2-t,-d/2,lo),(w/2,d/2,hi))): mb.box(a,b,lea,0 if a[1]!=-d/2 or b[1]<0 else 1)
        o=mb.obj('Case shell',bevel=.004); o.parent=parent; q=MB(); i=.0075; zz=z0+up*(t+.0012); q.box((-w/2+i,-d/2+i,min(zz,zz+up*.001)),(w/2-i,d/2-i,max(zz,zz+up*.001)),lin,3)
        for a,b in (((-w/2+i-.001,-d/2+i-.001,lo+.004),(w/2-i,-d/2+i+.0006,hi-.002)),((-w/2+i,d/2-i-.0006,lo+.004),(w/2-i,d/2-i+.001,hi-.002)),((-w/2+i-.001,-d/2+i,lo+.004),(-w/2+i+.0006,d/2-i,hi-.002)),((w/2-i-.0006,-d/2+i,lo+.004),(w/2-i+.001,d/2-i,hi-.002))): q.box(a,b,lin,3)
        q.obj('Case lining').parent=parent
        for sx in (-1,1):
            for sy in (-1,1): c=MB(); x,y=sx*w/2,sy*d/2; k=.034; c.box((min(x,x-sx*k)-.0012*(sx<0),min(y,y-sy*k)-.0012*(sy<0),lo-.0014 if up>0 else hi-k),(max(x,x-sx*k)+.0012*(sx>0),max(y,y-sy*k)+.0012*(sy>0),lo+k if up>0 else hi+.0014),br,0); c.obj('Corner',bevel=.007).parent=parent
        zs=hi-.010 if up>0 else lo+.010
        for s_ in (-1,1): [curve([(x,s_*(d/2+.0006),zs),(x+.005,s_*(d/2+.0009),zs)],.0005,st,'Stitch',True,2,parent) for x in np.arange(-w/2+.045,w/2-.045,.0085)]
    tray(0,h,1,e); p=link(bpy.data.objects.new('Lid',None)); p.parent=e; p.location=(0,d/2,h); ld=link(bpy.data.objects.new('LidIn',None)); ld.parent=p; ld.location=(0,-d/2,0); tray(.055,0,-1,ld); p.rotation_euler=(math.radians(-ang),0,0)
    q=MB(); pk=pbr('quatrefoil_jacquard_fabric',3.4,tuple(c*.86 for c in lining),rough=.9,bump=.5,sat=.4,key='caseLi2'); q.box((-w/2+.02,-d/2+.02,.0385),(w/2-.02,d/2-.12,.0415),pk,3); q.obj('Lid pocket',bevel=.001).parent=ld; curve([(-w/2+.02,d/2-.12,.038),(0,d/2-.128,.036),(w/2-.02,d/2-.12,.038)],.003,pk,'Elastic',parent=ld)
    for sx in (-1,1):
        l=MB(); x=sx*w*.30; l.box((x-.020,-d/2-.006,h-.040),(x+.020,-d/2,h-.004),br,2); l.box((x-.007,-d/2-.010,h-.034),(x+.007,-d/2-.005,h-.018),br,2); l.obj('Latch',bevel=.0015).parent=e; l=MB(); l.box((x-.012,-d/2-.004,.0),(x+.012,-d/2,.022),br,2); l.obj('Hasp',bevel=.0015).parent=ld
    curve([(-.075,-d/2-.002,h*.5),(-.070,-d/2-.030,h*.5),(0,-d/2-.038,h*.5),(.070,-d/2-.030,h*.5),(.075,-d/2-.002,h*.5)],.0085,lea,'Handle',parent=e); e.location=loc; e.rotation_euler=(0,0,math.radians(rz)); return e,p
def silver():
    m=flat('Silver',(.46,.44,.40),.26,1.,noise=.16,nscale=130); N=m.node_tree.nodes; L=m.node_tree.links; b=N['Principled BSDF']; tc=N.new('ShaderNodeTexCoord'); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=60; n.inputs['Detail'].default_value=8; L.new(tc.outputs['Object'],n.inputs['Vector']); r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.38; r.color_ramp.elements[0].color=(.10,.085,.065,1); r.color_ramp.elements[1].position=.58; r.color_ramp.elements[1].color=(.50,.48,.44,1); L.new(n.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs['Base Color']); return m
def spoon(parent=None,L=.128):
    """teaspoon lying along +x, bowl at -x; the end of the handle, where a hotel's name would be, is filed flat and bright"""
    e=link(bpy.data.objects.new('Spoon',None)); ag=silver(); nu,nv=150,18; vs=[]; W=lambda t: (.0165*math.sqrt(max(0,1-((t-.135)/.135)**2))*(1-.12*(t-.135)/.135) if t<.27 else 0); HW=lambda t: .0024+.0030*sm((t-.45)/.5)+.0010*math.exp(-((t-.30)/.05)**2)
    for i in range(nu+1):
        t=i/nu; x=(t-.5)*L; wb=W(t); w_=max(wb,HW(t)*sm((t-.18)/.10)); w_=w_*(1 if t<.985 else math.sqrt(max(.02,1-((t-.985)/.016)**2))); w_=max(w_,.0004); zc=.0030+.011*sm((t-.22)/.22)-.0138*sm((t-.45)/.55)
        for j in range(nv+1): v=j/nv*2-1; dp=.0062*max(0,1-v*v)*(1-((t-.135)/.135)**2)**.8 if t<.27 else 0; dp=dp.real if isinstance(dp,complex) else dp; ridge=.0009*(1-v*v)*(t>.3)*(1-sm((t-.80)/.03)); vs.append((x,v*w_,zc-dp+ridge))
    fs=[(i*(nv+1)+j,i*(nv+1)+j+1,(i+1)*(nv+1)+j+1,(i+1)*(nv+1)+j) for i in range(nu) for j in range(nv)]; me=bpy.data.meshes.new('Spoon'); me.from_pydata(vs,[],fs); me.materials.append(ag); fm=bpy.data.materials.new('Filed'); fm.use_nodes=True; N=fm.node_tree.nodes; K=fm.node_tree.links; b=N['Principled BSDF']; b.inputs['Metallic'].default_value=1; b.inputs['Base Color'].default_value=(.66,.65,.62,1); b.inputs['Roughness'].default_value=.34
    tc=N.new('ShaderNodeTexCoord'); hs=[]
    for a,sc_ in ((62,900),(104,1500)): mp=N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value[2]=math.radians(a); mp.inputs['Scale'].default_value=(1,.02,1); K.new(tc.outputs['Object'],mp.inputs[0]); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=sc_; n.inputs['Detail'].default_value=2; K.new(mp.outputs[0],n.inputs['Vector']); hs.append(n.outputs[0])
    ad=N.new('ShaderNodeMath'); ad.operation='ADD'; K.new(hs[0],ad.inputs[0]); K.new(hs[1],ad.inputs[1]); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=1; bp.inputs['Distance'].default_value=.00035; K.new(ad.outputs[0],bp.inputs['Height']); K.new(bp.outputs[0],b.inputs['Normal']); me.materials.append(fm)
    rr=random.Random(2)
    for p in me.polygons: i=p.index//nv; j=p.index%nv; p.material_index=1 if i/nu>.815+.012*math.sin(j*1.7) and i/nu<.985 else 0
    me.polygons.foreach_set('use_smooth',[True]*len(fs)); o=link(bpy.data.objects.new('Spoon',me)); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.0011; b_=o.modifiers.new('sb','SUBSURF'); b_.levels=b_.render_levels=1; o.parent=e; e.parent=parent; return e
def compact(loc,rz=0):
    """powder compact, open, with a mirror; and a lipstick"""
    e=link(bpy.data.objects.new('Compact',None)); br=flat('gilt',(.60,.44,.18),.24,1,noise=.12,nscale=90); pw=flat('powder',(.52,.34,.24),.95,bump=.4,nscale=300); mr=flat('mirror',(.75,.77,.78),.03,1); lathe([(0,0),(.034,0),(.036,.002),(.036,.007),(.034,.009),(.031,.009),(.0305,.006),(0,.006)],br,72,'Compact base',e); lathe([(0,.0063),(.026,.0066),(.0302,.0060)],pw,48,'Powder',e); l=link(bpy.data.objects.new('CL',None)); l.parent=e; l.location=(0,.036,.009); l.rotation_euler=(math.radians(-68),0,0); q=lathe([(0,.007),(.034,.007),(.036,.005),(.036,.0),(.0335,.0),(.0325,.002),(0,.002)],br,72,'Compact lid',l); q.location=(0,-.036,0); q=lathe([(0,.0016),(.032,.0016)],mr,60,'Mirror',l); q.location=(0,-.036,-.0005); e.location=loc; e.rotation_euler=(0,0,math.radians(rz)); return e
def lipstick(loc,rz=0):
    e=link(bpy.data.objects.new('Lipstick',None)); br=bpy.data.materials.get('gilt') or flat('gilt',(.60,.44,.18),.24,1); bk=flat('lipblack',(.02,.018,.02),.25,coat=.5); rd=flat('liprouge',(.36,.022,.030),.35,coat=.2); lathe([(0,0),(.0088,0),(.0092,.001),(.0092,.030),(.0086,.031),(0,.031)],bk,48,'Lip base',e); lathe([(.0078,.030),(.0078,.046),(.0070,.0465),(.0062,.045)],br,48,'Lip tube',e); o=lathe([(.0060,.040),(.0060,.056),(.0056,.060),(.0040,.0635),(.0015,.0655),(0,.0657)],rd,40,'Lip wax',e)
    for v in o.data.vertices: v.co.z-=max(0,v.co.x+.002)*.8*(v.co.z>.055)
    e.location=(loc[0],loc[1],loc[2]+.0092); e.rotation_euler=(0,math.radians(90),math.radians(rz)); q=lathe([(0,0),(.0092,0),(.0095,.002),(.0095,.038),(.0088,.040),(.0075,.040)],bk,48,'Lip cap'); q.location=(loc[0]+.045,loc[1]-.022,loc[2]+.0095); q.rotation_euler=(0,math.radians(90),math.radians(rz+35)); return e
def picmat(n,rough=.75,bump=.10,spec=.25): 
    f=f'{A2}/{n}.jpg'; f=f if os.path.exists(f) else f'{A2}/{n}.png'; return bpy.data.materials.get('pm_'+n) or picture('pm_'+n,f,rough,bump,spec=spec)
def page(pic,w,h,loc,rz=0,**k): return sheet(None,w,h,loc,rz,mat=picmat(pic),name=pic,**{'wave':.4,**k})
def bed(z=.0): return z
def warmcool(kloc,ktgt,ke,ang=56,fe=3.,ftgt=(0,0,0),floc=(.7,.35,.45),col=(1,.74,.46),fs=.35): lamplight(kloc,ktgt,EV('KEY',ke),ang,col); area(floc,ftgt,EV('FILL',fe),fs,(.40,.62,1))
