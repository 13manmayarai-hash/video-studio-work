# Neckties as real ones are made: a four-in-hand knot (small, flat, a little lopsided, wrapped in layers, pulled up between the collar leaves),
# a thin lined blade that comes out from under it with one dimple and lies on the shirt, matte ribbed silk or wool with the stripe cut on the bias.
# Look taken from written guides on the four-in-hand (relaxed, not symmetrical, one dimple off centre where blade meets knot).
import tailor; from tailor import *
LOOK={'tie_gold':((.215,.150,.066),(.055,.030,.018),.0145,.13,.0),'tie_stripe':((.020,.030,.058),(.16,.145,.115),.0190,.09,.0),'tie_rust':((.135,.050,.030),(.055,.018,.012),.0110,.16,.1),'tie_black':((.0105,.0105,.012),(.0165,.0165,.0185),.0060,.5,.2)}
def cloth(nm):
    k=nm.split('.')[0]; base,line,per,share,wool=LOOK.get(k,LOOK['tie_rust']); key='T_'+k
    if key in bpy.data.materials: return bpy.data.materials[key]
    m=bpy.data.materials.new(key); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; B=N['Principled BSDF']; uv=N.new('ShaderNodeUVMap'); uv.uv_map='UVMap'; sp=N.new('ShaderNodeSeparateXYZ'); L.new(uv.outputs[0],sp.inputs[0])
    def M(op,a,b=None,c=None):
        n=N.new('ShaderNodeMath'); n.operation=op
        for i,q in enumerate((a,b,c)):
            if q is None: continue
            if isinstance(q,(int,float)): n.inputs[i].default_value=q
            else: L.new(q,n.inputs[i])
        return n.outputs[0]
    nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=420; nz.inputs['Detail'].default_value=3; L.new(uv.outputs[0],nz.inputs['Vector']); big=N.new('ShaderNodeTexNoise'); big.inputs['Scale'].default_value=38; L.new(uv.outputs[0],big.inputs['Vector'])
    d=M('MULTIPLY',M('ADD',sp.outputs[0],sp.outputs[1]),.7071); d=M('ADD',d,M('MULTIPLY',M('SUBTRACT',nz.outputs[0],.5),.00035)); e=M('MULTIPLY',M('SUBTRACT',sp.outputs[0],sp.outputs[1]),.7071)
    f=M('FRACT',M('DIVIDE',M('ADD',d,10.),per)); st=M('SMOOTH_MIN',M('MULTIPLY',f,40.),M('MULTIPLY',M('SUBTRACT',share,f),40.),.2); st=M('MINIMUM',M('MAXIMUM',st,0.),1.)
    rib=M('ADD',M('MULTIPLY',M('SINE',M('MULTIPLY',e,2*math.pi/.0014)),.5),.5); fine=M('ADD',M('MULTIPLY',M('SINE',M('MULTIPLY',d,2*math.pi/.0008)),.5),.5)      # ribs across the stripe, threads along it
    mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; L.new(st,mx.inputs['Factor']); mx.inputs['A'].default_value=(*base,1); mx.inputs['B'].default_value=(*line,1)
    hv=N.new('ShaderNodeHueSaturation'); L.new(mx.outputs['Result'],hv.inputs['Color']); val=M('ADD',M('MULTIPLY',rib,.24),M('ADD',M('MULTIPLY',nz.outputs[0],.34+wool),M('ADD',.48-wool*.5,M('MULTIPLY',big.outputs[0],.25)))); L.new(val,hv.inputs['Value']); L.new(hv.outputs[0],B.inputs['Base Color'])
    B.inputs['Roughness'].default_value=.74+wool; B.inputs['Specular IOR Level'].default_value=.22-wool*.5; B.inputs['Sheen Weight'].default_value=.25; B.inputs['Sheen Roughness'].default_value=.45
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.00035; L.new(M('ADD',rib,M('ADD',M('MULTIPLY',fine,.35),M('MULTIPLY',nz.outputs[0],.5))),bp.inputs['Height']); L.new(bp.outputs[0],B.inputs['Normal']); return m
def _grid(G,UV,name,mat,a,flip=False):
    m,n=G.shape[:2]; F=[]
    for i in range(m-1):
        for j in range(n-1): q=(i*n+j,i*n+j+1,(i+1)*n+j+1,(i+1)*n+j); F.append(q[::-1] if flip else q)
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in G.reshape(-1,3)],[],F); me.polygons.foreach_set('use_smooth',[True]*len(F)); uv=me.uv_layers.new(name='UVMap'); U=UV.reshape(-1,2)
    for lp in me.loops: uv.data[lp.index].uv=tuple(U[lp.vertex_index])
    me.materials.append(mat); o=link(bpy.data.objects.new(name,me)); o.parent=a; o.matrix_basis=Matrix.Identity(4); return o
def bv_of(a,o): V=co(a,o); return BVHTree.FromPolygons([tuple(v) for v in V],[tuple(p.vertices) for p in o.data.polygons])
def tie(a,seed=None):
    K={o.name.split('.')[0]:o for o in a.children if o.type=='MESH'}
    if 'Tie' not in K or 'Tie knot' not in K or 'Shirt collar' not in K or 'Shirt front' not in K: return None
    keep=a.data.pose_position; a.data.pose_position='REST'; bpy.context.view_layer.update(); rnd=random.Random(seed if seed is not None else a.name.split('.')[0]); col=bv_of(a,K['Shirt collar']); frt=bv_of(a,K['Shirt front']); T0=co(a,K['Tie']); mat=cloth(K['Tie'].data.materials[0].name)
    def hit(b,x,z): q=b.ray_cast(Vector((x,-.3,z)),Vector((0,1,0)))[0]; return None if q is None or q.y>.06 else q.y
    KT=co(a,K['Tie knot']); zc=KT[:,2].max(); zs=[z for z in np.arange(zc+.03,zc-.02,-.001) if hit(col,.018,z) is not None]; zt=zs[0]-(.0050 if a.get('longneck') else .0015); yl=min(y for y in (hit(col,s*x,zt-h) for s in(1,-1) for x in(.026,.029) for h in(.010,.014)) if y is not None); yf=yl-.0042          # top of the collar gap; face of the collar leaves; front of the knot
    H=.0335; side=rnd.choice((1,-1)); dw=rnd.uniform(-.0008,.0008); g=lambda x,c,w:np.exp(-((x-c)/w)**2)
    # knot: sections from top to bottom
    yb=yf+.0165; nth=150; nv=86; th=np.linspace(-150,150,nth)*math.pi/180; r0=.0019
    def section(v): w=.0182-.0056*v-.0006*math.sin(math.pi*v)+dw; return w,.0165-.0030*v*v
    def knot(off,t0,name,bot=0.,flow=1.):
        G=np.zeros((nv,nth,3)); U=np.zeros((nv,nth,2))
        for i in range(nv):
            q=i/(nv-1)*1.34-.17; v=min(max(q,0),1); ph=0 if 0<=q<=1 else (min(1,(-q if q<0 else q-1)/.17))*math.radians(160); w,d=section(v); ins=r0*(1-math.cos(ph)); up=(r0*math.sin(ph))*(1 if q<0 else -1)
            t=th if t0 is None else np.linspace(math.radians(t0[0]+(t0[1]-t0[0])*v),th[-1],nth)*1.; s,c=np.sin(t*side),np.cos(t*side); n=3.1; k=(np.abs(s)**n+np.abs(c)**n)**(-1/n); X=(w+off-ins)*s*k; Y=-(d+off-ins)*c*k; u=X/w
            # creases: tension lines run from one upper corner down to the other side; small gathers where the blade is pulled through; the dimple starts inside
            us=u*side; cr=-.00070*flow*(g(us+v*1.25,.72,.10)*ss(.02,.3,v)*(1-ss(.75,1.,v))+.8*g(us+v*1.05,.28,.085)*ss(.18,.45,v)*(1-ss(.85,1.,v)*.3)+.55*g(us+v*.8,1.22,.06)*ss(.35,.6,v))
            cr+=.0005*flow*(g(us+v*1.25,.58,.09)+g(us+v*1.05,.14,.08))*ss(.1,.4,v); lo=ss(.62,1.,v); cr+=-.0019*lo*g(u,.06*side,.20)-.0008*lo*g(us,-.52,.09)-.0007*lo*g(us,.50,.10)+.0006*lo*(g(us,-.30,.14)+g(us,.30,.14)); front=np.clip(c,0,1)
            nx,ny=s*k,-c*k; ln=np.hypot(nx,ny); X=X+nx/ln*cr*front; Y=Y+ny/ln*cr*front
            tilt=.085*side; z=zt-.0005-H*v+up+X*tilt-(bot*v)-.0016*lo*g(u,0,.6); G[i]=np.stack([X+.0006*side*v,yb+Y+.0075*(1-v)**1.3*np.clip((np.abs(X)-.009)/.009,0,1)**1.5*front-.0012*v,z],1)
            arc=np.r_[0,np.cumsum(np.hypot(np.diff(X),np.diff(Y)))]; arc-=arc[nth//2]; A=math.radians(68*side); U[i]=np.stack([arc*math.cos(A)+(H*v)*math.sin(A),-arc*math.sin(A)+(H*v)*math.cos(A)],1)
        o=_grid(G,U,name,mat,a,flip=side>0); return o
    k1=knot(0.,None,'Tie knot core',-.0012,.6); k2=knot(.0013,(-78,-47),'Tie knot wrap',0.); sd=k2.modifiers.new('s','SOLIDIFY'); sd.thickness=.0010; sd.offset=-1
    # blade
    z0=zt-H+.010; z1=T0[:,2].min(); ns=150; nx=41; S=np.linspace(0,z0-z1,ns); sh=np.array([hit(frt,0,z0-s) if hit(frt,0,z0-s) is not None else np.nan for s in S]); ok=~np.isnan(sh); sh=np.interp(S,S[ok],sh[ok]); sh=np.convolve(np.r_[[sh[0]]*9,sh,[2*sh[-1]-sh[-2]]*9],np.ones(19)/19,'valid'); y0=yf+.0088
    Y0=np.minimum(sh-.0042,y0+(-.0005)*0+0*S); k=ss(.006,.062,S); Yc=(1-k)*np.minimum(y0-.10*S,sh-.0042)+k*(sh-.0040); G=np.zeros((ns,nx,3)); U=np.zeros((ns,nx,2)); E=np.linspace(-1,1,nx); ph=rnd.uniform(0,6)
    for i,s in enumerate(S):
        hw=.0086+.0082*(1-math.exp(-max(s-.008,0)/.019))+.092*s*(1-.0*s); x=E*hw; fa=math.exp(-(s/.046)**1.6); dm=.0058*fa*g(E,.07*side,.24); rd=-.0016*fa*(g(E,-.50,.24)+.8*g(E,.56,.22)); ed=(.0050*fa+.0018)*np.abs(E)**2.4; wv=.0007*np.sin(s*46+ph+E*1.3)*ss(.03,.10,s)
        G[i]=np.stack([x+.0012*side*math.sin(s*9),Yc[i]+dm+rd+ed+wv,np.full(nx,z0-s)+.0012*E*side*fa],1); U[i]=np.stack([x,np.full(nx,-s)],1)
    o=_grid(G,U,'Tie blade',mat,a); q=o.modifiers.new('s','SOLIDIFY'); q.thickness=.0021; q.offset=-1; b=o.modifiers.new('b','SUBSURF'); b.levels=0; b.render_levels=1
    for q in (k1,k2,o): W=co(a,q); tailor.reweight(a,q,W,np.ones(len(W))); m=q.modifiers.new('Armature','ARMATURE'); m.object=a; m.use_deform_preserve_volume=True; q.modifiers.move(len(q.modifiers)-1,0)
    for nm in ('Tie','Tie knot'): K[nm].hide_render=True; K[nm].hide_viewport=True; K[nm]['cut']=1
    a.data.pose_position=keep; bpy.context.view_layer.update(); print('TIE',a.name,'top',round(zt,3),'leaf',round(yl,4),'front',round(yf,4)); return o
if __name__=='__main__':
    import cast,clay,cv2
    I=[]
    for n in sys.argv[1:]:
        bpy.ops.wm.read_factory_settings(use_empty=True); a=cast.actor(n); a.animation_data_clear(); a.data.pose_position='REST'
        if not a.get('tie_done'): tie(a)
        keepm={o:list(o.data.materials) for o in a.children if o.type=='MESH'}; z=a.data.bones['neck'].head_local.z
        clay.views([o for o in a.children],(0,0,z-.075),'/tmp/r.jpg',angs=(0,35,150),r=.60,z=.08,W=620,H=620,lens=70,name=n,spp=24); I.append(cv2.imread('/tmp/r.jpg'))
    cv2.imwrite(f'{ROOT}/look/tie.jpg',np.vstack(I))
