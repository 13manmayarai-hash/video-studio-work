# A tailored jacket in place of the soft one. Body: clean cut cloth over canvas (straight padded shoulder, waist, hem), built from measures of his grey blazer and camel coat photos.
# Sleeves: two slim tubes set into the armholes; wool simulated over the bent arm, so the elbow folds are real folds. Replaces scans and smoothing that made it puffy.
from kit import *
import numpy as np, mathutils, hashlib, sys
from stage import lathe
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
# heights are for a man whose shoulder line meets the neck at 1.510 m; everything moves with him
Z=[.78,.86,.95,1.03,1.10,1.18,1.26,1.34,1.42,1.48,1.53]
HW=[.204,.200,.188,.172,.162,.166,.180,.205,.221,.226,.226]
FR=[-.088,-.090,-.087,-.076,-.072,-.078,-.084,-.079,-.056,-.024,.000]
BK=[.186,.184,.176,.163,.155,.160,.170,.177,.174,.156,.125]
XE=.226; SLOPE=.30
def tab(z,T):
    from scipy.interpolate import PchipInterpolator; return PchipInterpolator(Z,T,extrapolate=True)(np.clip(z,.70,1.56))
_tb={}
def T_(z,n):
    if n not in _tb: g=np.linspace(.70,1.56,900); _tb[n]=(g,tab(g,dict(HW=HW,FR=FR,BK=BK)[n]))
    return np.interp(z,*_tb[n])
def body(P,dz=0.):
    """signed distance to the jacket's body"""
    x,y,z=np.abs(P[...,0]),P[...,1],P[...,2]-dz; w=T_(z,'HW'); f=T_(z,'FR'); b=T_(z,'BK'); c=(f+b)/2; d=(b-f)/2; n=2.35; e=((x/w)**n+(np.abs(y-c)/d)**n)**(1/n); s=(e-1)*np.minimum(w,d)
    roof=1.512-SLOPE*(np.maximum(x,.055)-.055)+.006*ss(.195,.226,x)-.55*np.maximum(np.abs(y-.068)-.045,0)**1.25*2.2; return smax(s,(z-roof)*.96,.022)
def _ray(o,d,dz,n=48):
    """from inside out to the cloth"""
    t=np.zeros(len(o)); 
    for _ in range(n): t=t-np.clip(body(o+d*t[:,None],dz),-.06,.02)*.85
    return o+d*t[:,None]
def torso(dz,zb,nu=264,nv=170):
    """rows from the hem up to the neckline and the V of the front; one smooth sheet with its edge exactly on the neckline"""
    th=np.linspace(0,2*np.pi,nu,endpoint=False)+np.pi/nu; hem0=.826+dz; out=[]; top=1.512+dz
    for a in th:                                                     # 0 is the front middle
        s=math.sin(a); c=-math.cos(a); X=[]; v=np.linspace(0,1,420); hem=hem0
        if c<0:                                                      # below the last button the two fronts swing open in a round line
            zq=np.linspace(hem0,1.052+dz,160); xq=np.abs(_ray(np.stack([0*zq,np.full_like(zq,.060),zq],1),np.repeat([[s,c,0.]],160,0),dz)[:,0]); u_=(1.052+dz-zq)/(1.052+dz-hem0); xc=.034*(1-np.sqrt(np.clip(1-(u_*.99)**9,0,1)))+.010*u_; ok=xq>=xc; hem=float(zq[int(np.argmax(ok))]) if ok.any() else float(zq[-1])
        z=hem+(1.40+dz-hem)*np.minimum(v/.66,1); el=np.radians(88)*ss(.60,1.,v)**1.05; o=np.stack([0*v,np.full_like(v,.060),z],1); d=np.stack([s*np.cos(el),c*np.cos(el),np.sin(el)],1); P=_ray(o,d,dz)
        x,y,zz=np.abs(P[:,0]),P[:,1],P[:,2]                          # the opening: a V in front, round the neck behind
        vz=np.clip((zz-zb)/(1.470+dz-zb),0,1.3); op=np.where(y<.045,x-.066*vz**.85,np.hypot(x/.066,(y-.070)/.057)*.066-.066); ins=(op<0)&(zz>zb); k=int(np.argmax(ins)) if ins.any() else len(v)-1; P=P[:max(k,2)+1]; r=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; t=np.linspace(0,1,nv)*r[-1]; out.append(np.stack([np.interp(t,r,P[:,i]) for i in range(3)],1))
    G=np.array(out); x=G[:,:,0]; G[:,:,1]-=.0030*ss(-.0205,-.0160,x)*(1-ss(.02,.075,x))*(G[:,:,1]<.03)*(1-ss(zb-.03,zb,G[:,:,2])); return G        # the left front lies over the right
def armhole(dz,n=72):
    """the seam where the sleeve is set in: a slanting cut through the shoulder's end; 0 is the top, going to the front"""
    c=np.array([0,.066,1.372+dz]); a=np.linspace(0,2*np.pi,n,endpoint=False); d=np.stack([0*a,-np.sin(a),np.cos(a)],1); P=np.repeat(c[None],n,0)
    for _ in range(60):
        P[:,0]=.1900+.165*np.clip(P[:,2]-(1.372+dz),-.14,.1); f=body(P,dz); P=P-d*(np.clip(f,-.02,.02)*.7)[:,None]
    return P
def mesh(name,V,F,UV,mats):
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in V],[],F); u=me.uv_layers.new(name='UVMap')
    for p,uv in zip(me.polygons,UV):
        for l,q in zip(p.loop_indices,uv): u.data[l].uv=q
    me.polygons.foreach_set('use_smooth',[True]*len(F)); [me.materials.append(m) for m in mats]; return me
def refit(a):
    """swaps the jacket's body; collar, lapels, tie and shirt are then cut to it as before"""
    import tailor; J=tailor.main_of(a); keep=a.data.pose_position; a.data.pose_position='REST'; bpy.context.view_layer.update(); V=tailor.co(a,J); L=tailor.loops(J.data,V); l=max((l for l in L if V[l][:,0].min()<-.03 and V[l][:,0].max()>.03),key=lambda l:V[l][:,2].max()); top=V[l][:,2].max(); zb=V[l][:,2].min(); dz=top-1.506; y0=(V[l][:,1].max())-.1245
    old=(V,[tuple(p.vertices) for p in J.data.polygons]); G=torso(dz,zb); G[:,:,1]+=y0; m,n=G.shape[:2]; W=G.reshape(-1,3); pl=.1900+.165*np.clip(W[:,2]-(1.372+dz),-.14,.1)+.002; up=ss(1.225+dz,1.262+dz,W[:,2]); W[:,0]=np.sign(W[:,0])*np.where(np.abs(W[:,0])>pl,np.abs(W[:,0])*(1-up)+pl*up,np.abs(W[:,0])); F=[]; UV=[]; su=np.linspace(0,1.12,m+1); hv=np.concatenate([np.zeros((m,1)),np.cumsum(np.linalg.norm(np.diff(G,axis=1),axis=2),1)],1)
    for i in range(m):
        k=(i+1)%m
        for j in range(n-1): F.append((i*n+j,k*n+j,k*n+j+1,i*n+j+1)); UV.append(((su[i],hv[i,j]),(su[i+1],hv[k,j]),(su[i+1],hv[k,j+1]),(su[i],hv[i,j+1])))
    col=next((m_ for m_ in J.data.materials if m_),None); me=mesh('Blazer body',W@np.array((J.matrix_world.inverted()@a.matrix_world).to_3x3()).T+np.array((J.matrix_world.inverted()@a.matrix_world).translation),F,UV,[wool(a,col)]); [J.vertex_groups.remove(g) for g in list(J.vertex_groups)]; J.data=me
    R=tailor.ribs_only(a,W[:,2]); 
    for b,w in R.items(): g=J.vertex_groups.new(name=b); [g.add([int(i)],float(w[i]),'REPLACE') for i in np.where(w>.002)[0]]
    for q in J.modifiers:
        if q.type=='SUBSURF': q.levels=0; q.render_levels=1
        if q.type=='SOLIDIFY': q.thickness=.0026; q.offset=-1
    riders(a,old,dz); A=armhole(dz); A[:,1]+=y0; a['bl_dz']=dz; a['bl_zb']=float(zb); a['bl_y']=y0; a['blazer']=1; a['bl_ring']=[float(v) for v in A.ravel()]; print('BLAZER body',a.name,'dz',round(float(dz),3),'button',round(float(zb),3),'shoulders',round(2*float(W[:,0].max()),3)); a.data.pose_position=keep; bpy.context.view_layer.update()
def wool(a,old):
    """worsted wool: a fine twill of two near tones, a soft dry nap, no shine"""
    if a.name.startswith('taxi') or a.get('ownmat'):                   # his leather stays leather
        if old: a['ownmat']=old.name
        if a.get('ownmat') in bpy.data.materials: return bpy.data.materials[a['ownmat']]
    c=(.045,.110,.075)
    if old and old.node_tree:
        for n in old.node_tree.nodes:
            if n.type=='BSDF_PRINCIPLED' and not n.inputs['Base Color'].is_linked: c=tuple(n.inputs['Base Color'].default_value)[:3]
    if sum(c)>.12 and a.name.startswith('recep'): c=(.017,.043,.031)
    c=tuple(a.get('wool',c)); nm='Wool '+a.name
    if nm in bpy.data.materials: return bpy.data.materials[nm]
    m=bpy.data.materials.new(nm); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=N['Principled BSDF']; uv=N.new('ShaderNodeUVMap')
    def tex(kind,sc,rot=0.,st=(1,1,1),**k): mp=N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value[2]=rot; mp.inputs['Scale'].default_value=st; L.new(uv.outputs[0],mp.inputs[0]); t=N.new(kind); t.inputs['Scale'].default_value=sc; L.new(mp.outputs[0],t.inputs['Vector']); [setattr(t.inputs[q],'default_value',v) for q,v in k.items() if q in t.inputs]; return t
    tw=tex('ShaderNodeTexWave',300,math.radians(50),Distortion=.9); fb=tex('ShaderNodeTexNoise',900,0,(1,.25,1),Detail=3.); fc=tex('ShaderNodeTexNoise',900,0,(.25,1,1),Detail=3.); bl=tex('ShaderNodeTexNoise',7,Detail=4.); ml=tex('ShaderNodeTexNoise',210,math.radians(50),(1,.40,1),Detail=6.,Roughness=.85)
    def M(op,x,y=None,z=None):
        q=N.new('ShaderNodeMath'); q.operation=op
        for i,v in enumerate((x,y,z)):
            if v is None: continue
            if isinstance(v,(int,float)): q.inputs[i].default_value=v
            else: L.new(v,q.inputs[i])
        return q.outputs[0]
    h=M('ADD',M('MULTIPLY',tw.outputs[1],.35),M('ADD',M('MULTIPLY',M('ADD',fb.outputs[0],fc.outputs[0]),.25),M('MULTIPLY',ml.outputs[0],.55))); r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position=.30; e[0].color=(*[v*.34 for v in c],1); e[1].position=.86; e[1].color=(*[min(1,v*1.95+.018) for v in c],1); L.new(h,r.inputs[0]); mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.blend_type='MULTIPLY'; mx.inputs[0].default_value=.35; L.new(r.outputs[0],mx.inputs[6]); L.new(bl.outputs[0],mx.inputs[7]); L.new(mx.outputs[2],b.inputs['Base Color'])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.00035; L.new(h,bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); b.inputs['Roughness'].default_value=.88; b.inputs['Specular IOR Level'].default_value=.18; b.inputs['Sheen Weight'].default_value=.22; b.inputs['Sheen Roughness'].default_value=.45; b.inputs['Sheen Tint'].default_value=(*[min(1,v*3+.05) for v in c],1); return m
def riders(a,old,dz):
    """buttons, pockets and the front strip move from the old cloth to the new"""
    import tailor; from mathutils.bvhtree import BVHTree
    V0,T0=old; J=tailor.main_of(a); V1=tailor.co(a,J); b0=BVHTree.FromPolygons([tuple(v) for v in V0],T0); b1=BVHTree.FromPolygons([tuple(v) for v in V1],[tuple(p.vertices) for p in J.data.polygons])
    for o in a.children:
        if o.type=='MESH' and o.name.startswith('Front band'): o.hide_render=o.hide_viewport=True
        if o.type=='MESH' and o.name.startswith('Trousers'):             # what the jacket covers is not drawn
            o.data=o.data.copy(); g=o.vertex_groups.new(name='under'); W=tailor.co(a,o); fr=(np.abs(W[:,0])<.045)&(W[:,1]<.03)&(W[:,2]<1.034+dz); Mt=np.array((o.matrix_world.inverted()@a.matrix_world).to_3x3()); kk=ss(.80,.88,W[:,2]-dz)*(W[:,1]<.05); ks=ss(.77,.815,W[:,2]-dz); [setattr(v,'co',v.co+Vector(tuple(Mt@np.array([-x_*.07*k_,-(y_-.06)*.07*k_,0])))) for v,k_,x_,y_ in zip(o.data.vertices,ks,W[:,0],W[:,1]) if k_>.01]; g.add([int(i) for i in np.where((W[:,2]>.834+dz)&~fr)[0]],1,'REPLACE'); [setattr(v,'co',v.co+Vector(tuple(Mt@np.array([-x_*.05*k_,.022*k_,0])))) for v,k_,x_ in zip(o.data.vertices,kk,W[:,0]) if k_>.01]; q=o.modifiers.new('under','MASK'); q.vertex_group='under'; q.invert_vertex_group=True; o.modifiers.move(len(o.modifiers)-1,0)
    for o in a.children:
        if o.type!='MESH' or not o.name.startswith(('Front band','Button','Breast pocket','Pocket','Patch pocket','Shoulder board','Board button')): continue
        if 'oard' in o.name:                                         # shoulder boards lie on the new shoulder
            o.data=o.data.copy(); W=tailor.co(a,o); M=np.array((o.matrix_world.inverted()@a.matrix_world).to_3x3()); up=lambda b,p:b.ray_cast(Vector((p[0],p[1],2.2)),Vector((0,0,-1)))[0]
            d=[]
            for p in W: h0,h1=up(b0,p),up(b1,p); d.append(h1.z-h0.z if h0 and h1 else np.nan)
            d=np.array(d); d=np.where(np.isnan(d),np.nanmedian(d),d); d=np.full(len(d),np.median(d)) if 'utton' in o.name else d
            for v,q_ in zip(o.data.vertices,d): v.co=v.co+Vector(tuple(M@np.array([0,0,q_+.001])))
            continue
        o.data=o.data.copy(); W=tailor.co(a,o); D=np.zeros(len(W))
        for i,p in enumerate(W):
            h0=b0.ray_cast(Vector((p[0],-.6,p[2])),Vector((0,1,0)))[0]; h1=b1.ray_cast(Vector((p[0],-.6,p[2])),Vector((0,1,0)))[0]; D[i]=(h1.y-h0.y) if h0 is not None and h1 is not None else np.nan
        D=np.where(np.isnan(D),np.nanmedian(D) if np.isfinite(D).any() else 0,D); D=np.full(len(D),np.median(D)) if 'utton' in o.name else D
        M=np.array((o.matrix_world.inverted()@a.matrix_world).to_3x3())
        sh=np.array([.034,0,.030]) if o.name.startswith('Breast') else np.zeros(3)
        if o.name.startswith('Breast'):                              # the welt lies on the chest wherever it has moved to
            for i,p in enumerate(W):
                h0=b0.ray_cast(Vector((p[0],-.6,p[2])),Vector((0,1,0)))[0]; h1=b1.ray_cast(Vector((p[0]+sh[0],-.6,p[2]+sh[2])),Vector((0,1,0)))[0]; D[i]=h1.y+max(-.0022,min(.001,p[1]-h0.y))-p[1] if h0 and h1 else D[i]
        if o.name.startswith(('Pocket flap','Patch')):                              # flaps are one layer of cloth, not a slab
            for i,p in enumerate(W):
                h0=b0.ray_cast(Vector((p[0],-.6,p[2])),Vector((0,1,0)))[0]; h1=b1.ray_cast(Vector((p[0],-.6,p[2])),Vector((0,1,0)))[0]; D[i]=h1.y+(p[1]-h0.y)*.5-p[1] if h0 and h1 else D[i]
        for v,d in zip(o.data.vertices,D): v.co=v.co+Vector(tuple(M@(np.array([0,d-(.0030 if a.get('tunic') and o.name.startswith(('Patch','Pocket flap')) else .0006)+(.0022 if 'utton' in o.name else 0),0])+sh)))
        if 'utton' not in o.name: o.data.materials.clear(); o.data.materials.append(wool(a,None))
def skin(a,b): return np.array(a.pose.bones[b].matrix@a.data.bones[b].matrix_local.inverted())
SEC=((.0,.050,.060),(.10,.0500,.060),(.17,.0480,.0575),(.25,.0455,.053),(.34,.0425,.0495),(.42,.0395,.046),(.52,.0365,.0430))
def loft(R0,nr,S,E,W_,out,n=112,cuff=.006,ext=1.):
    """the sleeve as a clean tube: from the armhole ring over the shoulder's edge and down the arm. R0: ring; nr: outward from the body; out: the outer side of the arm"""
    m=len(R0); lu=np.linalg.norm(E-S); lf=np.linalg.norm(W_-E); u=(E-S)/lu; f=(W_-E)/lf; s1=.150; L=lu+lf-cuff; S_=np.linspace(s1,L,n-22); ph=np.linspace(0,2*np.pi,m,endpoint=False); rows=[]
    ax=[]
    for s in S_:                                                    # the arm's middle line, with a round elbow
        k=float(ss(-.045,.045,s-lu)); d=u*(1-k)+f*k; d/=np.linalg.norm(d); q=S+u*min(s,lu)+f*max(s-lu,0); rr=.030*math.exp(-((s-lu)/.045)**2); q=q-(u-f)*rr*.25; o=out-d*(out@d); o/=np.linalg.norm(o); fw=np.cross(d,o) if np.cross(d,o)@np.array([0,-1,0.1])>0 or True else None; ax.append((q,d,o))
    fr=np.array([0,-1,0.]); rows=[]
    for (q,d,o),s in zip(ax,S_):
        g=np.cross(o,d); g=g if g@HAND[0]>0 else -g; a_=np.interp(s/L*.52,[c[0] for c in SEC],[c[1] for c in SEC]); b_=np.interp(s/L*.52,[c[0] for c in SEC],[c[2] for c in SEC]); q=q-o*(.024*float(np.clip((u@nr)/.34,.0,1))-.006*float(np.clip(1-(u@nr)/.20,0,1)))*(1-float(ss(.14,.36,s))); rows.append(q+o*(a_*np.cos(ph))[:,None]+g*(b_*np.sin(ph))[:,None])
    Q=rows[0]; T1=rows[1]-rows[0]; T1=np.repeat(u[None],m,0); c=np.cos(ph); al=.006+.017*np.clip(c,0,1)**1.5+.007*np.abs(np.sin(ph)); al=np.where(c<-.5,.002,al); D=np.linalg.norm(Q-R0,axis=1); down=u; T0=nr*al[:,None]*3+down*(D*.35)[:,None]; T1=T1*(D*1.15)[:,None]; head=[]
    for t in np.linspace(0,1,23)[:-1]: t=t**1.25; h0=2*t**3-3*t**2+1; h1=t**3-2*t**2+t; h2=-2*t**3+3*t**2; h3=t**3-t**2; head.append(R0*h0+T0*h1+Q*h2+T1*h3)
    return np.array(head+rows)
HAND=[np.array([0,-1,0])]
def sleeve(a,sd,cached=True):
    """one sleeve for the pose the body has now"""
    from tailor import ribs_only
    sg=1 if sd=='L' else -1; B=a.data.bones; R=np.array(a['bl_ring']).reshape(-1,3)*[sg,1,1]; w=ribs_only(a,R[:,2]); Rp=sum(w[b][:,None]*(R@skin(a,b)[:3,:3].T+skin(a,b)[:3,3]) for b in w); Mc=skin(a,'chest2')[:3,:3]; nr0=np.array([sg*.98,0,.10]); nr=Mc@nr0
    j=lambda pose: [np.array(B['uarm.'+sd].head_local),np.array(B['farm.'+sd].head_local),np.array(B['hand.'+sd].head_local)] if not pose else [np.array(a.pose.bones[n+'.'+sd].head) for n in ('uarm','farm','hand')]
    S,E,W_=j(0); HAND[0]=np.array([0,-1,0.]); rest=loft(R,nr0,S,E,W_,np.array([sg*1.,0,0]))
    Sp,Ep,Wp=j(1); Mu=skin(a,'uarm.'+sd)[:3,:3]; o=Mu@np.array([sg*1.,0,0]); HAND[0]=Mu@np.array([0,-1,0.]); ini=loft(Rp,nr,Sp,Ep,Wp,o)
    P=simulate(rest,ini,(Sp,Ep,Wp),key=f'{a.name}_{sd}') if os.environ.get('NOSIM')!='1' and not a.name.startswith('taxi') else ini
    P=creases(P,(Sp,Ep,Wp),sd); rest=np.repeat(np.repeat(rest,2,0)[:-1],2,1)
    n,m=P.shape[:2]; X=P.reshape(-1,3); lu=np.linalg.norm(Ep-Sp); u=(Ep-Sp)/lu; f=(Wp-Ep)/np.linalg.norm(Wp-Ep); bis=(u+f)/np.linalg.norm(u+f); kf=ss(-.05,.05,(X-Ep)@bis); kc=np.repeat(1-ss(0,52,np.arange(n)),m); Wt={f'farm.{sd}':(1-kc)*kf,f'uarm.{sd}':(1-kc)*(1-kf)}; r=ribs_only(a,np.tile(np.repeat(R[:,2],2),n)); [Wt.__setitem__(b,kc*r[b]) for b in r]
    MM=sum(Wt[b][:,None,None]*skin(a,b)[None] for b in Wt); H=np.concatenate([X,np.ones((len(X),1))],1); Xr=np.linalg.solve(MM,H[...,None])[:,:3,0]
    d=np.linalg.norm(np.diff(rest,axis=0),axis=2).mean(1); v=np.r_[0,np.cumsum(d)]; F=[];UV=[]
    for i in range(n-1):
        for k in range(m): q=(k+1)%m; F.append((i*m+k,i*m+q,(i+1)*m+q,(i+1)*m+k)[::sg]); UV.append([(x/m*.36+.3,y) for x,y in ((k,v[i]),(k+1,v[i]),(k+1,v[i+1]),(k,v[i+1]))][::sg])
    me=mesh('Sleeve '+sd,Xr,F,UV,[wool(a,None)]); ob=link(bpy.data.objects.new('Sleeve '+sd,me)); ob.parent=a; ob.matrix_basis=Matrix.Identity(4)
    for b,q in Wt.items(): g=ob.vertex_groups.new(name=b); [g.add([int(i)],float(q[i]),'REPLACE') for i in np.where(q>.002)[0]]
    md=ob.modifiers.new('Skeleton','ARMATURE'); md.object=a; md.use_deform_preserve_volume=False; md=ob.modifiers.new('t','SOLIDIFY'); md.thickness=.0022; md.offset=-1; md=ob.modifiers.new('s','SUBSURF'); md.levels=0; md.render_levels=1
    extras(a,sd,P,ob); return ob
def creases(P,J,sd,inn=None):
    """worsted wool on a bent arm: gathered folds fan out of the inside of the elbow, drag lines run from them round the forearm and up the sleeve"""
    from scipy.interpolate import CubicSpline
    S,E,W=[np.asarray(q,float) for q in J]; n,m=P.shape[:2]; q=CubicSpline(np.arange(n),P,axis=0)(np.linspace(0,n-1,n*2-1)); k2=np.arange(m*2)/2; Q=np.concatenate([q,q[:,:1]],1); c2=CubicSpline(np.arange(m+1),Q,axis=1,bc_type='periodic'); P=c2(k2); n,m=P.shape[:2]
    u=(E-S)/np.linalg.norm(E-S); f=(W-E)/np.linalg.norm(W-E); bend=math.degrees(math.acos(np.clip(u@f,-1,1))); I=f-u; I=I/(np.linalg.norm(I)+1e-6) if bend>8 else np.array([0,-1.,0]); b=(u+f)/np.linalg.norm(u+f); g=min(1,bend/55)
    C=P.mean(1,keepdims=True); R=P-C; rl=np.linalg.norm(R,axis=2); N=R/rl[...,None]; cen=C[:,0]; L=np.r_[0,np.cumsum(np.linalg.norm(np.diff(cen,axis=0),axis=1))]; ie=int(np.argmin(np.linalg.norm(cen-E,axis=1))); se=(L-L[ie])[:,None]; sE=np.einsum('ijk,k->ij',P-E,b); cp=np.einsum('ijk,k->ij',N,I); side=np.einsum('ijk,k->ij',N,np.cross(b,I)); an=np.arctan2(side,cp)
    sh={'L':3.1,'R':11.7}[sd]; nz=lambda k,o: np.array([mathutils.noise.noise(Vector((float(p[0])*k+o,float(p[1])*k+sh,float(p[2])*k))) for p in P.reshape(-1,3)]).reshape(n,m); n1=nz(14,0); n2=nz(34,5); rid=lambda t,p: (1-np.abs(np.sin(np.pi*t)))**p
    w=np.exp(-(sE/(.040+.022*np.abs(an)))**2)*ss(-.75,.55,cp); d=w*g*(.0078*rid(sE/(.0165+.0085*np.abs(an))+.30*n1+.06*an,1.7)-.0026)                     # the fan inside the elbow
    hp=w*g*.0022*n2
    f1=ss(.03,.09,se)*(1-ss(L[-1]-L[ie]-.055,L[-1]-L[ie]-.020,se)); d+=f1*(.0040*ss(.0,.40,n1+.10)*rid((se*.62+an*.034)/.058+.9*n1+.25*n2,2.4)-.0007)              # round the forearm
    f2=ss(.05,.12,-se)*(1-ss(.13,.20,-se)); d+=f2*(.0030*ss(-.05,.35,n1)*rid((se*.72-an*.030)/.052+.5*n1,2.2)-.0006)                                       # up towards the shoulder
    cu=np.exp(-((se-(L[-1]-L[ie]-.045))/.020)**2); d+=cu*(.0028*ss(-.2,.3,n1)*rid(se/.021+.7*n1+.16*an,1.8)-.0008)                                                     # the cloth settles on the cuff
    return P+N*(d+hp)[...,None]
def extras(a,sd,P,ob):
    """the shirt's cuff showing a finger's width, and three buttons at the back of the sleeve"""
    from tailor import co
    ck=.84 if a.get('tunic') else 1.                                   # a uniform cuff sits closer to the wrist
    n,m=P.shape[:2]; c=P[-1].mean(0); d=P[-1].mean(0)-P[-7].mean(0); d/=np.linalg.norm(d); rows=[(P[-13]-P[-13].mean(0))*.68+P[-13].mean(0),(P[-7]-P[-7].mean(0))*.78+P[-7].mean(0),(P[-1]-c)*.84*ck+c-d*.002,(P[-1]-c)*.83*ck+c+d*.0125,(P[-1]-c)*.82*ck+c+d*.0133,(P[-1]-c)*.805*ck+c+d*.0133,(P[-1]-c)*.795*ck+c+d*.0122,(P[-1]-c)*.78*ck+c-d*.010]; M=skin(a,'farm.'+sd); Mi=np.linalg.inv(M); V=np.array(rows).reshape(-1,3); V=V@Mi[:3,:3].T+Mi[:3,3]; me=bpy.data.meshes.new('Cuff'); me.from_pydata([tuple(p) for p in V],[],[(i*m+k,i*m+(k+1)%m,(i+1)*m+(k+1)%m,(i+1)*m+k) for i in range(len(rows)-1) for k in range(m)]); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.materials.append(flat('shirtcotton',a.get('shirt',(.66,.66,.63)),.85,noise=.05,nscale=500,bump=.15)); o=link(bpy.data.objects.new('Shirt cuff '+sd,me)); o.parent=a; o.matrix_basis=Matrix.Identity(4); g=o.vertex_groups.new(name='farm.'+sd); g.add(list(range(len(V))),1,'REPLACE'); md=o.modifiers.new('k','ARMATURE'); md.object=a
    bt=next((q for q in a.children if q.type=='MESH' and q.name.startswith('Button')),None); mat=bt.data.materials[0] if bt and bt.data.materials else flat('jbtn',(.05,.03,.02),.35); k=int(m*.70)
    for q in range(3):
        i=n-1-max(1,int((.022+.0125*q)/np.linalg.norm(P[-1]-P[-2],axis=1).mean())); p=P[i,k]; nr=p-P[i].mean(0); nr/=np.linalg.norm(nr); b=lathe([(0,.0026),(.0048,.0024),(.0062,.0030),(.0068,.0018),(.0066,0),(0,0)],mat,28,'Sleeve button'); T=Matrix.Translation(Vector(tuple(p+nr*.0012)))@Vector(tuple(nr)).to_track_quat('Z','Y').to_matrix().to_4x4(); b.parent=a; b.data.transform(Matrix(Mi.tolist())@T); b.matrix_basis=Matrix.Identity(4); g=b.vertex_groups.new(name='farm.'+sd); g.add(list(range(len(b.data.vertices))),1,'REPLACE'); md=b.modifiers.new('k','ARMATURE'); md.object=a
def simulate(rest,ini,J,key=''):
    """wool on the arm: cut for a hanging arm, put on the bent one; what is too long on the inside of the elbow folds"""
    h=hashlib.md5(np.round(np.concatenate([rest.ravel(),ini.ravel()]),3).tobytes()+b'w5').hexdigest()[:10]; f=f'{ROOT}/cloth/bl_{key}_{h}.npy'; n,m=rest.shape[:2]
    if os.path.exists(f): return np.load(f)
    K=6.; sc=bpy.context.scene; f0=(sc.frame_start,sc.frame_end,sc.frame_current,tuple(sc.gravity),sc.use_gravity); rk=random.Random(5); N0=ini.copy(); ce=ini.mean(1,keepdims=True); q=ini-ce; q/=np.linalg.norm(q,axis=2)[...,None]; nz=np.array([mathutils.noise.noise(Vector(tuple(p*22))) for p in ini.reshape(-1,3)]).reshape(n,m); fade=ss(8,30,np.arange(n))*(1-ss(n-8,n-3,np.arange(n))); N0=ini+q*(nz*.004*fade[:,None])[...,None]
    me=bpy.data.meshes.new('ss'); me.from_pydata([tuple(p*K) for p in N0.reshape(-1,3)],[],[(i*m+k,i*m+(k+1)%m,(i+1)*m+(k+1)%m,(i+1)*m+k) for i in range(n-1) for k in range(m)]); o=link(bpy.data.objects.new('ss',me)); o.shape_key_add(name='Basis'); rs=o.shape_key_add(name='rest'); rs.value=0; rr=rest.copy(); z0=rest[22:22+1].mean((0,1)); 
    d0=np.cumsum(np.r_[0,np.linalg.norm(np.diff(rest.mean(1),axis=0),axis=1)]); ax_=np.gradient(rest.mean(1),axis=0); ax_/=np.linalg.norm(ax_,axis=1)[:,None]; gr=ss(.13,.30,d0)*1.0; ex=np.cumsum(np.r_[0,np.diff(d0)*.085*gr[1:]]); cen=rest.mean(1,keepdims=True); rr=cen+(rest-cen)*(1+.045*gr)[:,None,None]+(ax_*ex[:,None])[:,None]     # cut a little long and wide: the spare cloth gathers in the bend and above the cuff
    for i,p in enumerate(rr.reshape(-1,3)): rs.data[i].co=tuple(p*K)
    vg=o.vertex_groups.new(name='pin'); vg.add([i*m+k for i in (*range(0,7),*range(n-4,n)) for k in range(m)],1,'REPLACE'); [vg.add([i*m+k for k in range(m)],float(.6*(1-(i-7)/9)),'REPLACE') for i in range(7,16)]
    S,E,W=J; cols=[]
    for a_,b_,ra,rb in ((S+(E-S)*.25,E,.040,.037),(E,W,.037,.028)):
        d=b_-a_; L=np.linalg.norm(d); cu=lathe([(0,-ra*.95*K)]+[(ra*math.sin(t)*K,-ra*math.cos(t)*K) for t in np.linspace(.3,1.57,6)]+[(rb*K,L*K),(0,(L+rb*.6)*K)],flat('x',(1,1,1)),24,'col'); cu.location=tuple(a_*K); cu.rotation_euler=Vector(tuple(d)).to_track_quat('Z','Y').to_euler(); cu.modifiers.new('c','COLLISION'); cu.collision.thickness_outer=.012; cu.collision.cloth_friction=8; cols.append(cu)
    md=o.modifiers.new('cl','CLOTH'); s=md.settings; s.quality=5; s.mass=.9; s.tension_stiffness=s.compression_stiffness=45; s.shear_stiffness=18; s.bending_stiffness=.9; s.tension_damping=s.compression_damping=12; s.bending_damping=1.; s.air_damping=3; s.vertex_group_mass='pin'; s.pin_stiffness=3; s.rest_shape_key=rs; c=md.collision_settings; c.distance_min=.010; c.collision_quality=2; c.use_self_collision=True; c.self_distance_min=.010; md.point_cache.frame_start=1; md.point_cache.frame_end=44
    sc.use_gravity=True; sc.gravity=(0,0,-9.81); sc.frame_start,sc.frame_end=1,44
    for t in range(1,45): sc.frame_set(t)
    ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); P=np.array([v.co for v in ev.to_mesh().vertices]).reshape(n,m,3)/K; ev.to_mesh_clear(); [bpy.data.objects.remove(x,do_unlink=True) for x in (o,*cols)]; sc.frame_start,sc.frame_end=f0[0],f0[1]; sc.gravity=f0[3]; sc.use_gravity=f0[4]; sc.frame_set(f0[2])
    for _ in range(2): P[1:-1]=.5*P[1:-1]+.125*(P[:-2]+P[2:]+np.roll(P,1,1)[1:-1]+np.roll(P,-1,1)[1:-1])
    np.save(f,P); print('SLEEVE',key,'done'); return P
def sleeves(a):
    bpy.context.view_layer.update(); return [sleeve(a,s) for s in 'LR']

def shirtfill(a):
    """the shirt's front comes up to the lapels at the sides, so no dark gap shows between them"""
    import tailor; o=next((o for o in a.children if o.type=='MESH' and o.name.startswith('Shirt front')),None); J=tailor.main_of(a)
    if o is None: return
    from mathutils.bvhtree import BVHTree
    o.data=o.data.copy()
    import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=3,use_grid_fill=True,smooth=.0); bm.to_mesh(o.data); bm.free()
    bm=bmesh.new(); bm.from_mesh(o.data); Mq=a.matrix_world.inverted()@o.matrix_world; bmesh.ops.delete(bm,geom=[v for v in bm.verts if (Mq@v.co).z<a['bl_zb']-.05],context='VERTS'); bm.to_mesh(o.data); bm.free()       # nothing of the shirt hangs out below the button
    V=tailor.co(a,o); dz=a['bl_dz']; y0=a['bl_y']; f=T_(np.clip(V[:,2]-dz,.8,1.5),'FR')+y0+.10*np.abs(V[:,0])**1.0*.35; k=ss(.020,.046,np.abs(V[:,0]))*(V[:,1]<.03)*ss(1.321,1.351,V[:,2]-dz)*(1-ss(0,.030,V[:,2]-dz-1.408-.064*ss(.044,.058,np.abs(V[:,0])))); t=f+.009; D=np.where(t<V[:,1],(t-V[:,1])*k,0); Mi=np.array((o.matrix_world.inverted()@a.matrix_world).to_3x3())
    for i in np.where(D<-1e-5)[0]: o.data.vertices[i].co=o.data.vertices[i].co+Vector(tuple(Mi@np.array([0,D[i],0])))
    t=next((o for o in a.children if o.type=='MESH' and o.name.startswith('Tie blade')),None)
    if t:                                                            # the tie goes in behind the first button, never through the lapel
        t.data=t.data.copy(); V=tailor.co(a,t); k=1-ss(1.300,1.370,V[:,2]-dz); Mi=np.array((t.matrix_world.inverted()@a.matrix_world).to_3x3())
        for i in np.where(k>.01)[0]: t.data.vertices[i].co=t.data.vertices[i].co+Vector(tuple(Mi@np.array([-V[i,0]*.55*k[i],.021*k[i],0])))
    for t in [o for o in a.children if o.type=='MESH' and o.name.startswith('Tie knot')]:      # the top of the knot goes up under the collar's two leaves
        t.data=t.data.copy(); V=tailor.co(a,t); z1=V[:,2].max(); k=ss(z1-.024,z1-.004,V[:,2]); Mi=np.array((t.matrix_world.inverted()@a.matrix_world).to_3x3())
        for i in np.where(k>.01)[0]: t.data.vertices[i].co=t.data.vertices[i].co+Vector(tuple(Mi@np.array([-V[i,0]*.34*k[i],.0125*k[i],(.0042*max(0,1-(V[i,0]/.0165)**2)*(V[i,1]<.004))*k[i]-.25*max(0,V[i,2]-(z1-.006))])))
    kn=[o for o in a.children if o.type=='MESH' and o.name.startswith('Tie knot')]
    if kn:                                                           # the band of the tie goes on round the neck: the knot is closed on top
        V=np.concatenate([tailor.co(a,o) for o in kn]); z1=V[:,2].max(); T=V[V[:,2]>z1-.011]; c=(T.min(0)+T.max(0))/2; r=(T.max(0)-T.min(0))/2; n=28; P=[]; F=[]
        for i in range(9):
            e=math.pi/2*i/8
            for k in range(n): t=2*math.pi*k/n; P.append((c[0]+(r[0]-.0006)*math.sin(e)*math.copysign(abs(math.cos(t))**.7,math.cos(t)),c[1]+.0042+(r[1]-.0010)*math.sin(e)*math.copysign(abs(math.sin(t))**.7,math.sin(t)),z1-.0060+.0052*math.cos(e)+.0012*math.cos(t*3+1)*math.sin(e)))
        F=[(i*n+k,i*n+(k+1)%n,(i+1)*n+(k+1)%n,(i+1)*n+k) for i in range(8) for k in range(n)]; Mi=np.array(kn[0].matrix_world.inverted()@a.matrix_world); V=np.array(P)@Mi[:3,:3].T+Mi[:3,3]; me=bpy.data.meshes.new('Tie top'); me.from_pydata([tuple(p) for p in V],[],F); u=me.uv_layers.new(name='UVMap')
        for l in me.loops: q=P[l.vertex_index]; u.data[l.index].uv=(q[0]*4,q[1]*4)
        me.polygons.foreach_set('use_smooth',[True]*len(F)); [me.materials.append(m) for m in kn[0].data.materials]; o=link(bpy.data.objects.new('Tie top',me)); o.parent=a; o.matrix_parent_inverse=kn[0].matrix_parent_inverse.copy(); o.matrix_basis=kn[0].matrix_basis.copy()
        for g in kn[0].vertex_groups: o.vertex_groups.new(name=g.name)
        v0=kn[0].data.vertices[int(np.argmax(tailor.co(a,kn[0])[:,2]))]
        for g in v0.groups: o.vertex_groups[kn[0].vertex_groups[g.group].name].add(list(range(len(P))),g.weight,'REPLACE')
        for m in kn[0].modifiers:
            if m.type=='ARMATURE': q=o.modifiers.new('k','ARMATURE'); q.object=m.object

def neckfit(a):
    """the cast file's head and neck stay as they are in view; only the part inside the shirt collar is drawn in, so that it never comes through the cloth"""
    import tailor; h=next((o for o in a.children if o.type=='MESH' and 'Head and neck' in o.name),None); c=next((o for o in a.children if o.type=='MESH' and o.name.startswith('Shirt collar')),None)
    if not h or not c: return
    h.data=h.data.copy(); V=tailor.co(a,h); C=tailor.co(a,c); ct=np.array([0,C[:,1].mean()]); R=V[:,:2]-ct; an=np.degrees(np.arctan2(np.abs(R[:,0]),-R[:,1])); Ca=np.degrees(np.arctan2(np.abs(C[:,0]),-(C[:,1]-ct[1]))); top=np.array([np.percentile(C[np.abs(Ca-q)<10][:,2],97) for q in range(0,181,6)]); inn=np.array([np.percentile(np.linalg.norm(C[np.abs(Ca-q)<10][:,:2]-ct,axis=1),6) for q in range(0,181,6)]); t=np.interp(an,range(0,181,6),top); ri=np.interp(an,range(0,181,6),inn); r=np.linalg.norm(R,axis=1)+1e-6
    k=1-ss(-.010,.004,V[:,2]-t); rn=np.minimum(r,ri-.0035); D=(R/r[:,None])*((rn-r)*k)[:,None]; Mi=np.array((h.matrix_world.inverted()@a.matrix_world).to_3x3()); print('NECKFIT most mm',round(float(np.linalg.norm(D,axis=1).max()*1000),1),'collar tops',top.round(3)[::6])
    for i in np.where(np.abs(D).sum(1)>1e-6)[0]: h.data.vertices[i].co=h.data.vertices[i].co+Vector(tuple(Mi@np.array([D[i,0],D[i,1],0])))

def hug(a,f=None,gap=.0016):
    """buttoned up: in the pose, the shirt collar closes on the neck all round, and the knot goes up into the collar's meeting point"""
    from mathutils.bvhtree import BVHTree
    if f: sc().frame_set(f)
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); h=next((o for o in a.children if o.type=='MESH' and 'Head and neck' in o.name),None); c=next((o for o in a.children if o.type=='MESH' and o.name.startswith('Shirt collar')),None)
    if not h or not c: return
    b=BVHTree.FromObject(h,dg); Hi=h.matrix_world.inverted(); Ai=a.matrix_world.inverted(); pb=a.pose.bones['chest2']; S=a.matrix_world@pb.matrix@pb.bone.matrix_local.inverted()@Ai; Si=S.inverted().to_3x3(); c.data=c.data.copy(); MW=c.matrix_world.copy(); P=[S@(MW@v.co) for v in c.data.vertices]          # the collar moves with the chest alone
    n0=a.matrix_world@a.pose.bones['neck'].head; n1=a.matrix_world@a.pose.bones['neck'].tail; ax=(n1-n0).normalized(); fw=(a.matrix_world.to_3x3()@Vector((0,-1,0))); fw=(fw-ax*fw.dot(ax)).normalized(); sd=ax.cross(fw); hN=np.array([v.co[:] for v in h.evaluated_get(dg).data.vertices]); hW=np.array([(h.matrix_world@Vector(v))[:] for v in hN]); t_=(hW-np.array(n0))@np.array(ax); m_=(t_>-.01)&(t_<.03); cen=hW[m_].mean(0); cen=Vector(cen)-ax*((Vector(cen)-n0).dot(ax))
    Q=np.array([[ (p-cen).dot(sd),(p-cen).dot(fw),(p-cen).dot(ax)] for p in P]); an=np.degrees(np.arctan2(Q[:,0],Q[:,1])); up=np.array([(Ai@p).z for p in P]); K=np.arange(-180,180,8); dl=[]; tp=[]
    for k in K:
        w=np.abs((an-k+180)%360-180)<7
        if not w.any(): dl.append(np.nan); tp.append(np.nan); continue
        zt=up[w].max(); I=[i for i in np.where(w)[0] if up[i]>zt-.006]; ds=[b.find_nearest(Hi@P[i])[3] for i in I]; dl.append(np.percentile(ds,40)-gap); tp.append(zt)
    dl,tp=[np.interp(K,K[~np.isnan(u)],np.array(u)[~np.isnan(u)],period=360) for u in (dl,tp)]; raw=dl.copy(); dl=np.clip(dl,0,.016); kk=np.array([1,2,3,2,1])/9; dl=np.convolve(np.r_[dl[-2:],dl,dl[:2]],kk,'valid'); dl=np.minimum(dl,np.clip(raw,0,1)+.0012)
    D=np.interp(an,K,dl,period=360); T=np.interp(an,K,tp,period=360); w=ss(-.040,-.004,up-T)
    for i,v in enumerate(c.data.vertices):
        r=sd*Q[i,0]+fw*Q[i,1]; d=-r.normalized()*float(D[i]*w[i]); v.co=v.co+MW.inverted().to_3x3()@(Si@d)
    c.data.update(); print('HUG closed by mm',(dl*1000).round(1).tolist())
    f0_=float(np.interp(0,K,dl,period=360))                            # the tie goes back with the collar it is knotted in
    if not a.get('blazer') and f0_>.001:
        for o in a.children:
            if o.type!='MESH' or not o.name.startswith('Tie'): continue
            o.data=o.data.copy(); M=o.matrix_world.copy(); Z=np.array([(Ai@(M@v.co)).z for v in o.data.vertices]); zt=Z.max(); k_=ss(zt-.055,zt-.005,Z) if 'blade' in o.name.lower() or o.name.split('.')[0]=='Tie' else np.ones(len(Z))
            for v,q_ in zip(o.data.vertices,k_): v.co=v.co+M.inverted().to_3x3()@(Si@(-fw*f0_*float(q_)))
    # where the neck still stands outside the collar it is drawn in, below the collar's edge only
    P2=np.array([(S@(MW@v.co))[:] for v in c.data.vertices]); e3=np.array([sd[:],fw[:],ax[:]]); Q=(P2-np.array(cen))@e3.T; an=np.degrees(np.arctan2(Q[:,0],Q[:,1])); rr=np.hypot(Q[:,0],Q[:,1]); ri=[];tz=[]
    for k in K:
        w=np.abs((an-k+180)%360-180)<8
        if w.sum()<4: ri.append(np.nan); tz.append(np.nan); continue
        zt=Q[w][:,2].max(); ri.append(np.percentile(rr[w&(Q[:,2]>zt-.016)],6)); tz.append(zt)
    ri,tz=[np.interp(K,K[~np.isnan(u)],np.array(u)[~np.isnan(u)],period=360) for u in (ri,tz)]
    h.data=h.data.copy(); MH=np.array(Ai@h.matrix_world); V=np.array([v.co[:] for v in h.data.vertices])@MH[:3,:3].T+MH[:3,3]; W=np.zeros(len(V)); X=np.zeros_like(V); RR=np.zeros((len(V),3,3)); nm={g.index:g.name for g in h.vertex_groups}; Sk={b:skin(a,b) for b in a.pose.bones.keys()}
    for v in h.data.vertices:
        for g in v.groups:
            n_=nm.get(g.group)
            if n_ in Sk: M_=Sk[n_]; W[v.index]+=g.weight; X[v.index]+=g.weight*(M_[:3,:3]@V[v.index]+M_[:3,3]); RR[v.index]+=g.weight*M_[:3,:3]
    W=np.maximum(W,1e-6); X/=W[:,None]; RR/=W[:,None,None]; AW=np.array(a.matrix_world); Y=(X@AW[:3,:3].T+AW[:3,3]-np.array(cen))@e3.T; qa=np.degrees(np.arctan2(Y[:,0],Y[:,1])); r=np.hypot(Y[:,0],Y[:,1])+1e-9; lim=np.interp(qa,K,ri,period=360)-.0022; top=np.interp(qa,K,tz,period=360); k=(1-ss(-.004,.006,Y[:,2]-top)); mv=np.where((r>lim)&(W>.5),(lim-r)*k,0); n_=0
    for i in np.where((mv<-1e-5)&(Y[:,2]>-.09))[0]:
        d=(e3[0]*Y[i,0]+e3[1]*Y[i,1])/r[i]*mv[i]; d=np.linalg.solve(MH[:3,:3],np.linalg.solve(RR[i],np.linalg.solve(AW[:3,:3],d))); h.data.vertices[int(i)].co=h.data.vertices[int(i)].co+Vector(tuple(d)); n_+=1
    h.data.update(); print('NECK drawn in',n_,'points, most mm',round(float(-mv.min()*1000),1)); return dl

def yoke(a,drop=.030,out=.046):
    """the shirt goes on under the jacket from the collar's foot over the shoulders, so no dark hole opens beside the collar"""
    import tailor; c=next((o for o in a.children if o.type=='MESH' and o.name.startswith('Shirt collar')),None)
    if not c: return
    C=tailor.co(a,c); cy=C[:,1].mean(); an=np.degrees(np.arctan2(C[:,0],-(C[:,1]-cy))); r=np.hypot(C[:,0],C[:,1]-cy); K=np.arange(-180,180,5); rb=[];zb=[]
    for k in K:
        w=np.abs((an-k+180)%360-180)<7
        if w.sum()<4: rb.append(np.nan); zb.append(np.nan); continue
        z0=C[w][:,2].min(); rb.append(np.percentile(r[w&(C[:,2]<z0+.012)],30)); zb.append(z0+.010)
    rb,zb=[np.interp(K,K[~np.isnan(u)],np.array(u)[~np.isnan(u)],period=360) for u in (rb,zb)]
    sm=lambda u:np.convolve(np.r_[u[-3:],u,u[:3]],np.ones(7)/7,'valid'); rb,zb=sm(np.array(rb)),sm(np.array(zb)); V=[];n=len(K)
    for t in (0,.12,.3,.55,.8,1.):
        for k,x,z in zip(K,rb,zb): q=math.radians(k); R=x-.001+out*t*(.30+.70*float(ss(34,78,abs(k)))); V.append((R*math.sin(q),cy-R*math.cos(q),z-drop*(t*.55+.45*t*t)))
    F=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(5) for j in range(n) if abs(K[j])>=28 and abs(K[(j+1)%n])>=28]; me=bpy.data.meshes.new('Shirt yoke'); me.from_pydata(V,[],F); me.polygons.foreach_set('use_smooth',[True]*len(F)); me.materials.append(c.data.materials[0]); o=link(bpy.data.objects.new('Shirt yoke',me)); o.parent=a; o.matrix_basis=Matrix.Identity(4); o.vertex_groups.new(name='chest2').add(list(range(len(V))),1,'REPLACE'); m=o.modifiers.new('k','ARMATURE'); m.object=a
    f=next((o for o in a.children if o.type=='MESH' and o.name.startswith('Shirt front')),None)
    if f:                                                            # and the shirt's front tucks in under it
        f.data=f.data.copy(); X=tailor.co(a,f); q=np.degrees(np.arctan2(X[:,0],-(X[:,1]-cy))); R=np.hypot(X[:,0],X[:,1]-cy); t=(R-np.interp(q,K,rb,period=360))/out; y=np.interp(q,K,zb,period=360)-drop*(t*.55+.45*t*t); Mi=np.array((f.matrix_world.inverted()@a.matrix_world).to_3x3()); I=np.where((np.abs(q)>24)&(t>-.3)&(t<1.1)&(X[:,2]>y-.001))[0]
        for i in I: f.data.vertices[i].co=f.data.vertices[i].co+Vector(tuple(Mi@np.array([0,0,y[i]-.0015-X[i,2]])))
        print('YOKE tucked',len(I))

def coat_of(a):
    N=('jacket','coat','tunic','anorak','cassock'); return max((o for o in a.children if o.type=='MESH' and any(k in o.name.lower() for k in N) and not o.hide_render),key=lambda o:len(o.data.vertices),default=None)
def tuck(a,gap=.0042):
    """the points of the shirt collar, and its back, lie under the coat, never over its lapels"""
    import tailor; from mathutils.bvhtree import BVHTree
    J=coat_of(a); c=next((o for o in a.children if o.type=='MESH' and o.name.startswith('Shirt collar')),None); L=[o for o in a.children if o.type=='MESH' and o.name.startswith('Collar and lapels') and not o.hide_render]
    if not J or not c: return
    V=[];T=[]
    for o in [J]+L: n=len(V); V+=[tuple(v) for v in tailor.co(a,o)]; T+=[tuple(n+i for i in p.vertices) for p in o.data.polygons]
    b=BVHTree.FromPolygons(V,T); c.data=c.data.copy(); X=tailor.co(a,c); cy=X[:,1].mean(); D=np.zeros(len(X)); R=np.stack([X[:,0],X[:,1]-cy,0*X[:,0]],1); r=np.linalg.norm(R,axis=1)+1e-9; U=R/r[:,None]; cen=np.array([0,cy,0])
    an=np.degrees(np.arctan2(np.abs(X[:,0]),-R[:,1])); K=np.arange(0,181,6); top=np.interp(an,K,[X[np.abs(an-k)<8][:,2].max() if (np.abs(an-k)<8).any() else X[:,2].max() for k in K])
    for i,(p,u) in enumerate(zip(X,U)):
        if top[i]-p[2]<.012 and an[i]<150: continue
        o=p+u*.06; h=b.ray_cast(Vector(tuple(o)),Vector(tuple(-u)),.10)[0]
        if h is None: continue
        rh=(np.array(h)-cen)[:2]@u[:2]
        if r[i]>rh-gap and r[i]<rh+.05: D[i]=rh-gap-r[i]
    E=np.empty(len(c.data.edges)*2,int); c.data.edges.foreach_get('vertices',E); E=E.reshape(-1,2); deg=np.bincount(E.ravel(),minlength=len(X)).clip(1); W=D.copy()
    for _ in range(6): q=np.zeros(len(X)); np.add.at(q,E[:,0],W[E[:,1]]); np.add.at(q,E[:,1],W[E[:,0]]); W=np.minimum(D,.5*W+.5*q/deg)
    Mi=np.array((c.matrix_world.inverted()@a.matrix_world).to_3x3())
    for i in np.where(W<-1e-5)[0]: c.data.vertices[i].co=c.data.vertices[i].co+Vector(tuple(Mi@(U[i]*W[i])))
    c.data.update(); print('TUCK',a.name,J.name,int((D<0).sum()),'points, most mm',round(float(-D.min()*1000),1))
def behind(a,gap=.0045):
    """shirt front and collar points that come through the chest of the coat go back under it (straight from the front)"""
    import tailor; from mathutils.bvhtree import BVHTree
    J=coat_of(a)
    if not J: return
    V=[];T=[]
    for o in [J]+[o for o in a.children if o.type=='MESH' and o.name.startswith('Collar and lapels') and not o.hide_render]: n=len(V); V+=[tuple(v) for v in tailor.co(a,o)]; T+=[tuple(n+i for i in p.vertices) for p in o.data.polygons]
    b=BVHTree.FromPolygons(V,T)
    for c in [o for o in a.children if o.type=='MESH' and o.name.startswith(('Shirt front','Shirt collar','Shirt yoke'))]:
        c.data=c.data.copy(); X=tailor.co(a,c); cy=X[:,1].mean(); D=np.zeros(len(X)); zc=X[:,2].max()
        for i,p in enumerate(X):
            if p[1]>.03 or (c.name.startswith('Shirt collar') and (p[1]>cy or p[2]>zc-.035)): continue
            hs=[b.ray_cast(Vector((p[0]+dx,p[1]-.08,p[2]+dz)),Vector((0,1,0)),.10)[0] for dx,dz in ((0,0),(.006,0),(-.006,0),(0,.006))]; hs=[h.y for h in hs if h is not None]; g_=gap if c.name.startswith('Shirt front') else .0095
            if hs and (hs_:=max(hs))+g_>p[1] and len(hs)>=(2 if g_==gap else 1): D[i]=min(.03,hs_+g_-p[1])
        if c.name.startswith(('Shirt front','Shirt yoke')):            # and behind the two leaves of its own collar
            lf=next(o for o in a.children if o.type=='MESH' and o.name.startswith('Shirt collar')); bl=BVHTree.FromPolygons([tuple(v) for v in tailor.co(a,lf)],[tuple(q.vertices) for q in lf.data.polygons])
            for i,p in enumerate(X):
                if p[1]>.03: continue
                hs=[bl.ray_cast(Vector((p[0]+dx,p[1]-.05,p[2]+dz)),Vector((0,1,0)),.075)[0] for dx,dz in ((0,0),(.005,0),(-.005,0),(0,.005),(0,-.005))]; hs=[h.y for h in hs if h is not None]
                if hs: D[i]=max(D[i],min(.03,max(hs)+.0045-p[1]))
        E=np.empty(len(c.data.edges)*2,int); c.data.edges.foreach_get('vertices',E); E=E.reshape(-1,2); deg=np.bincount(E.ravel(),minlength=len(X)).clip(1); W=D.copy()
        for _ in range(5): q=np.zeros(len(X)); np.add.at(q,E[:,0],W[E[:,1]]); np.add.at(q,E[:,1],W[E[:,0]]); W=np.maximum(D,.5*W+.5*q/deg)
        Mi=np.array((c.matrix_world.inverted()@a.matrix_world).to_3x3())
        for i in np.where(W>1e-5)[0]: c.data.vertices[i].co=c.data.vertices[i].co+Vector(tuple(Mi@np.array([0,W[i],0])))
        c.data.update(); print('BEHIND',a.name,c.name,int((D>0).sum()),'points, most mm',round(float(D.max()*1000),1))
def sides(a):
    """coats: the shirt front comes up against the inside of the coat at both sides, and the tie lies on the shirt, never in it"""
    import tailor,bmesh; from mathutils.bvhtree import BVHTree
    J=coat_of(a); o=next((o for o in a.children if o.type=='MESH' and o.name.startswith('Shirt front')),None)
    if J is None or o is None: return
    V=[];T=[]
    for q in [J]+[q for q in a.children if q.type=='MESH' and q.name.startswith('Collar and lapels') and not q.hide_render]: n=len(V); V+=[tuple(v) for v in tailor.co(a,q)]; T+=[tuple(n+i for i in p.vertices) for p in q.data.polygons]
    b=BVHTree.FromPolygons(V,T); o.data=o.data.copy(); bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=3,use_grid_fill=True,smooth=.0); bm.to_mesh(o.data); bm.free(); X=tailor.co(a,o); D=np.zeros(len(X)); fix=np.zeros(len(X),bool); zt=X[:,2].max()
    for i,p in enumerate(X):
        if p[1]>.05 or p[2]>zt-.05: fix[i]=True; continue
        h=b.ray_cast(Vector((p[0],p[1]-.12,p[2])),Vector((0,1,0)),.16)[0]
        if h is not None and h.y+.007<p[1]: D[i]=max(-.045,h.y+.007-p[1]); fix[i]=True
    E=np.array([e.vertices[:] for e in o.data.edges]); cnt=np.bincount(E.ravel(),minlength=len(X)); D0=D.copy()
    for _ in range(40): S=np.zeros(len(X)); np.add.at(S,E[:,0],D[E[:,1]]); np.add.at(S,E[:,1],D[E[:,0]]); D=np.where(fix,D0,S/np.maximum(cnt,1))
    mid=ss(.020,.044,np.abs(X[:,0])); D*=mid; Mi=np.array((o.matrix_world.inverted()@a.matrix_world).to_3x3())
    for v,d in zip(o.data.vertices,D): v.co=v.co+Vector(tuple(Mi@np.array([0,d,0])))
    bs=BVHTree.FromPolygons([tuple(v) for v in tailor.co(a,o)],[tuple(p.vertices) for p in o.data.polygons]); m=0
    for t in [t for t in a.children if t.type=='MESH' and t.name.startswith('Tie blade')]:
        t.data=t.data.copy(); Y=tailor.co(a,t); d=np.zeros(len(Y)); ymin=Y[:,1]
        zz=np.round(Y[:,2]/.006).astype(int)
        for k in np.unique(zz):                                      # each level moves as one, so the silk keeps its own folds
            I=np.where(zz==k)[0]; r=[]
            for i in I[::max(1,len(I)//14)]:
                h=bs.ray_cast(Vector((Y[i,0],Y[i,1]-.10,Y[i,2])),Vector((0,1,0)),.20)[0]
                if h is not None: r.append(Y[i,1]-(h.y-.0028))
            d[I]=max(0,np.percentile(r,97)) if r else 0
        ks=np.unique(zz); dv=np.array([d[zz==k][0] for k in ks]); dv=np.max([np.r_[dv[q:],dv[-1:].repeat(q)] if q>=0 else np.r_[dv[:1].repeat(-q),dv[:q]] for q in range(-3,4)],0); dv=np.convolve(np.r_[dv[:1].repeat(3),dv,dv[-1:].repeat(3)],np.ones(7)/7,'valid'); d=np.interp(Y[:,2],ks*.006,dv); m=d.max(); Mi=np.array((t.matrix_world.inverted()@a.matrix_world).to_3x3())
        for v,q in zip(t.data.vertices,d): v.co=v.co+Vector(tuple(Mi@np.array([0,-q,0])))
    print('SIDES shirt forward mm',round(float(-D.min()*1000),1),'tie forward mm',round(float(m*1000),1))
def finish(a): hug(a); tuck(a); sides(a); behind(a); a.name.startswith('receptionist') or leaves(a)
def finish_pose(a): hug(a); yoke(a); behind(a); a.name.startswith('receptionist') or leaves(a)
def late(frames):
    """any man in a tailored jacket whom a scene posed by hand gets his sleeves and closed collar here, just before the picture"""
    for a in [o for o in bpy.data.objects if o.type=='ARMATURE' and o.get('blazer') and not o.get('sleeved')]:
        if any(o.name.startswith('Sleeve ') for o in a.children): continue
        sc().frame_set(int(frames[len(frames)//2])); a['shirt']=a.get('shirt') or [.62,.60,.54]; a['sleeved']=1; J=coat_of(a); C=[c for c in bpy.data.collections if J.name in c.objects and c!=sc().collection]; old=set(bpy.data.objects); sleeves(a); a.get('longneck') and finish_pose(a); [c.objects.link(o) for c in C for o in set(bpy.data.objects)-old if o.name not in c.objects]; print('LATE sleeves',a.name)

def slope(a,name='Dress'):
    """a plain set-in sleeve: the shoulder falls straight from the neck to the joint and then turns down, no puffed half circle"""
    import tailor; o=next(o for o in a.children if o.type=='MESH' and o.name.startswith(name)); o.data=o.data.copy(); X=tailor.co(a,o); ax=np.abs(X[:,0]); G=np.arange(.08,.30,.01); top=np.array([X[np.abs(ax-g)<.007][:,2].max() for g in G]); want=np.interp(G,[.08,.12,.16,.19,.22,.25,.28,.30],[1.404,1.386,1.364,1.343,1.308,1.250,1.172,1.124]); d=np.convolve(np.r_[0,np.maximum(0,top-want),0],[.25,.5,.25],'valid'); D=np.interp(ax,G,d,left=0,right=0)*ss(1.10,1.34,X[:,2]+np.clip(ax-.16,0,1)*1.1); Mi=np.array((o.matrix_world.inverted()@a.matrix_world).to_3x3())
    for i in np.where(D>1e-5)[0]: o.data.vertices[i].co=o.data.vertices[i].co+Vector(tuple(Mi@np.array([0,0,-D[i]])))
    h=next((q for q in a.children if q.type=='MESH' and 'Head and neck' in q.name),None)
    if h:                                                            # the body under the dress goes down with it, or it shows through as white specks
        h.data=h.data.copy(); Y=tailor.co(a,h); ay=np.abs(Y[:,0]); E=(np.interp(ay,G,d,left=0,right=d[-1])+.012)*ss(.060,.085,ay)*(1-ss(1.40,1.43,Y[:,2])); Mi=np.array((h.matrix_world.inverted()@a.matrix_world).to_3x3()); [setattr(h.data.vertices[i],'co',h.data.vertices[i].co+Vector(tuple(Mi@np.array([-math.copysign(.010,Y[i,0])*min(1,E[i]/.012),0,-E[i]])))) for i in np.where(E>1e-5)[0]]
    o.data.update(); print('SLOPE most mm',round(float(d.max()*1000),1))

def coatslope(a,J,z0,x1=.225,drop=.030,tight=.55):
    """overcoats: the shoulder runs in one straight slope from the collar to the joint and then turns down tightly, not a square block. every part that sits on the coat moves with it"""
    import tailor; zj=float(a.data.bones['uarm.L'].head_local.z); xj=abs(float(a.data.bones['uarm.L'].head_local.x)); X=tailor.co(a,J); ax=np.abs(X[:,0]); top=lambda g: X[np.abs(ax-g)<.008][:,2].max(); edge=ax[np.abs(X[:,2]-zj-.03)<.012].max(); k=min(1,(x1-xj)/(edge-xj)); z8=top(.09); z2=top(.20); dr=max(0,drop-(z8-z2))
    def warp(P):
        s=np.sign(P[:,0]); q=np.abs(P[:,0]); w=ss(zj-.26,zj-.03,P[:,2]); d=np.maximum(0,q-xj*.86); q2=np.where(d>0,xj*.86+d*(1-(1-(x1-xj*.86)/(edge-xj*.86))*w),q); h=ss(zj-.22,zj+.02,P[:,2]); z=P[:,2]-h*(dr+.020)*np.clip((q-.085)/(.20-.085),0,1.15); return np.stack([s*q2,P[:,1],z],1)
    n=0
    for o in a.children:
        if o.type!='MESH' or o.name.startswith(('Head','Hand','Shoe','Trous','Sole','Hat','Cap','Peak')) or o.parent_type=='BONE': continue
        Y=tailor.co(a,o); Z=warp(Y); m=np.abs(Z-Y).sum(1)>1e-5
        if not m.any(): continue
        if o.data.users>1: o.data=o.data.copy()
        if o.data.shape_keys: continue
        Mi=np.array((o.matrix_world.inverted()@a.matrix_world).to_3x3())
        for i in np.where(m)[0]: o.data.vertices[i].co=o.data.vertices[i].co+Vector(tuple(Mi@(Z[i]-Y[i])))
        o.data.update(); n+=1
    print('COATSLOPE',a.name,'parts',n,'edge',round(float(edge),3),'->',x1,'extra drop',round(dr+.020,3))

def leaves(a,gap=.0022):
    """the two points of the shirt collar lie down on the shirt, so no dark patch shows beneath them"""
    import tailor; from mathutils.bvhtree import BVHTree
    c=next((o for o in a.children if o.type=='MESH' and o.name.startswith('Shirt collar')),None); f=next((o for o in a.children if o.type=='MESH' and o.name.startswith('Shirt front')),None)
    if not c or not f: return
    X=tailor.co(a,c); b=BVHTree.FromPolygons([tuple(v) for v in tailor.co(a,f)],[tuple(p.vertices) for p in f.data.polygons]); zt=X[:,2].max(); D=np.zeros(len(X)); G=[]
    for i,p in enumerate(X):
        if p[1]>X[:,1].mean(): continue
        h=b.ray_cast(Vector(tuple(p)),Vector((0,1,0)),.06)[0]
        if h is not None: G.append(h.y-p[1]); D[i]=max(0,h.y-p[1]-gap)*float(ss(.018,.042,zt-p[2]))
    D=np.clip(D,0,.022); E=np.empty(len(c.data.edges)*2,int); c.data.edges.foreach_get('vertices',E); E=E.reshape(-1,2); deg=np.bincount(E.ravel(),minlength=len(X)).clip(1)
    for _ in range(6): q=np.zeros(len(X)); np.add.at(q,E[:,0],D[E[:,1]]); np.add.at(q,E[:,1],D[E[:,0]]); D=.5*D+.5*q/deg
    c.data=c.data.copy(); Mi=np.array((c.matrix_world.inverted()@a.matrix_world).to_3x3())
    for i in np.where(D>1e-5)[0]: c.data.vertices[i].co=c.data.vertices[i].co+Vector(tuple(Mi@np.array([0,D[i],0])))
    c.data.update(); print('LEAVES',a.name,'gap mm',np.percentile(G,[10,50,90]).round(4)*1000 if G else None,'most moved',round(float(D.max()*1000),1))
