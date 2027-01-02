# A child's worn leather ankle boot, after Museum Wales F05.24.1 (length 180 mm, five pairs of eyelets, toe cap, tongue stitched to the front, leather sole with a low stacked heel).
# Upper, tongue, sole and laces are separate pieces; the leather creases where a foot bends it: across the front behind the toe cap and round the ankle. Toe points to -y.
from kit import *
from stage import curve
import numpy as np, math, mathutils
from stage import lathe
from head import smin,smax,nets
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def ell(P,c,r): q=(P-np.array(c))/np.array(r); k=np.sqrt((q*q).sum(-1)); return (k-1)*min(r)
def cap(P,a,b,ra,rb):
    a,b=np.array(a),np.array(b); d=b-a; L2=d@d; t=np.clip(((P-a)@d)/L2,0,1); q=P-a-t[...,None]*d; return np.sqrt((q*q).sum(-1))-(ra+(rb-ra)*t)
lift=lambda y:.0115+.0100*ss(.000,.045,y)+.0050*ss(-.055,-.100,y)          # the sole under the foot: toe a little up, heel on its block
def foot(P):
    """the outside of the upper, standing on the sole"""
    x,y,z=P[...,0],P[...,1],P[...,2]; Q=np.stack([x-.0045*np.sin((y+.02)*22),y,z-lift(y)],-1); q=Q.copy(); z0=q[...,2].copy(); q[...,2]=np.maximum(z0,.0115); f=ell(q,(0,-.055,.014),(.0335,.046,.0265)); f=smin(f,ell(q,(0,-.072,.013),(.0300,.030,.0235)),.010); f=smin(f,cap(q,(0,-.045,.018),(0,.040,.022),.0285,.0255),.014); f=smin(f,ell(q,(0,.050,.026),(.0255,.030,.034)),.012)
    f=smin(f,cap(q,(0,-.022,.026),(0,.018,.064),.0200,.0235),.016); S=q*np.array([1.,.84,1.]); f=smin(f,cap(S,(0,.030,.045),(0,.0285,.125),.0250,.0285),.014); return smax(f,-z0,.0015)
def outline(P,g=.0042):
    Q=P.copy(); Q[...,2]=lift(P[...,1])+.010; return foot(Q)-g
def rim(y): return .1215+.10*(y-.03)*.35
def mesh_(fn,lo,hi,h,mat,name,parent,disp=None,smooth=2):
    lo,hi=np.array(lo),np.array(hi); n=np.ceil((hi-lo)/h).astype(int)+1; G=np.stack(np.meshgrid(*[(lo[i]+h*np.arange(n[i])).astype(np.float32) for i in range(3)],indexing='ij'),-1); V,Q=nets(fn(G).astype(np.float32),lo,h); gr=lambda V:np.stack([fn(V+d)-fn(V-d) for d in np.eye(3)*.0005],1); g=gr(V); N=g/(np.linalg.norm(g,axis=1)[:,None]+1e-9); V=V-np.clip(fn(V),-h,h)[:,None]*N*.9
    if disp is not None: V=V+N*disp(V,N)[:,None]
    E=np.vstack([Q[:,[0,1]],Q[:,[1,2]],Q[:,[2,3]],Q[:,[3,0]]]); dg=np.bincount(E.ravel(),minlength=len(V))[:,None]
    for lam in (.45,-.47)*smooth: A=np.zeros_like(V); np.add.at(A,E[:,0],V[E[:,1]]); np.add.at(A,E[:,1],V[E[:,0]]); V=V+lam*(A/np.maximum(dg,1)-V)
    me=bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in V],[],[tuple(int(i) for i in q) for q in Q]); me.polygons.foreach_set('use_smooth',[True]*len(Q)); me.materials.append(mat); o=link(bpy.data.objects.new(name,me)); o.parent=parent; return o
nz=lambda V,s,o=0.: np.array([mathutils.noise.noise(Vector((float(a),float(b),float(c)+o))) for a,b,c in V*s])
def creases(V,N=None):
    """folds walked into the leather"""
    x,y,z=V.T; zz=z-lift(y); w=nz(V,45.); d=np.zeros(len(V)); up=ss(.008,.022,zz)
    s=(y+.030)+.35*(zz-.03)-.10*np.abs(x)+.0028*w; k=np.exp(-((y+.030)/.017)**2)*up; d-=k*.0021*(1-np.abs(np.sin(math.pi*s/.0088)))**2.2; d+=k*.0007
    s=zz-.071+.42*(y-.02)+.0035*w+.0014*np.sin(x*160); k=np.exp(-((zz-.071)/.019)**2); d-=k*.0024*(1-np.abs(np.sin(math.pi*s/.0125)))**2.0; d+=k*.0009
    d+=.0011*nz(V,28.,3.)*ss(.03,.08,zz)+.0005*nz(V,75.,7.); cp=y+.0735+.10*x*x/.03; d+=.0009*ss(.0006,-.0006,cp)*ss(.002,.006,zz)          # the cap is a second layer of leather
    return d
def leather():
    m=bpy.data.materials.new('BootLeather'); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=N['Principled BSDF']; tc=N.new('ShaderNodeTexCoord')
    def noise(s,d=6,r=.6,v=None): n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=s; n.inputs['Detail'].default_value=d; n.inputs['Roughness'].default_value=r; L.new(v or tc.outputs['Object'],n.inputs['Vector']); return n.outputs[0]
    def ramp(a,p0,c0,p1,c1): r=N.new('ShaderNodeValToRGB'); e=r.color_ramp.elements; e[0].position,e[1].position=p0,p1; e[0].color,e[1].color=(*c0,1),(*c1,1); L.new(a,r.inputs[0]); return r.outputs[0]
    def mix(f,a,c): x=N.new('ShaderNodeMix'); x.data_type='RGBA'; L.new(f,x.inputs[0]); L.new(a,x.inputs[6]); L.new(c,x.inputs[7]) if not isinstance(c,tuple) else setattr(x.inputs[7],'default_value',(*c,1)); return x.outputs[2]
    def M(op,a,c=None,e=None):
        q=N.new('ShaderNodeMath'); q.operation=op; q.use_clamp=True
        for i,v in enumerate((a,c,e)):
            if v is None: continue
            if isinstance(v,(int,float)): q.inputs[i].default_value=v
            else: L.new(v,q.inputs[i])
        return q.outputs[0]
    base=ramp(noise(26,8),.34,(.050,.022,.012),.68,(.135,.062,.032)); geo=N.new('ShaderNodeNewGeometry'); edge=ramp(geo.outputs['Pointiness'],.50,(0,0,0),.56,(1,1,1)); wear=M('MULTIPLY',edge,ramp(noise(60,8,.7),.40,(0,0,0),.62,(1,1,1))); hol=ramp(geo.outputs['Pointiness'],.44,(1,1,1),.495,(0,0,0))
    sp=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Object'],sp.inputs[0]); mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value=-.070; mr.inputs[2].default_value=-.104; L.new(sp.outputs['Y'],mr.inputs[0]); scuff=M('MULTIPLY',mr.outputs[0],ramp(noise(85,10,.75),.46,(0,0,0),.60,(1,1,1))); c=mix(M('MULTIPLY',hol,.75),base,(.018,.009,.006)); c=mix(M('MULTIPLY',wear,.55),c,(.25,.145,.085)); c=mix(M('MULTIPLY',scuff,.8),c,(.30,.20,.13)); dust=M('MULTIPLY',ramp(noise(14,5),.45,(0,0,0),.75,(1,1,1)),.30); c=mix(dust,c,(.24,.20,.155)); L.new(c,b.inputs['Base Color'])
    ro=M('ADD',M('MULTIPLY',noise(40,6),.35),.34); ro=M('ADD',ro,M('MULTIPLY',scuff,.3)); L.new(ro,b.inputs['Roughness']); b.inputs['Specular IOR Level'].default_value=.42
    vo=N.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=720; L.new(tc.outputs['Object'],vo.inputs['Vector']); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(1,.12,1); mp.inputs['Rotation'].default_value=(.3,.2,.6); L.new(tc.outputs['Object'],mp.inputs[0]); scr=noise(900,2,.5,mp.outputs[0]); b1=N.new('ShaderNodeBump'); b1.inputs['Strength'].default_value=.55; b1.inputs['Distance'].default_value=.00022; L.new(vo.outputs[0],b1.inputs['Height']); b2=N.new('ShaderNodeBump'); b2.inputs['Strength'].default_value=.45; b2.inputs['Distance'].default_value=.0003; L.new(M('ADD',scr,M('MULTIPLY',scuff,.8)),b2.inputs['Height']); L.new(b1.outputs[0],b2.inputs['Normal']); L.new(b2.outputs[0],b.inputs['Normal']); return m
def boot(seed=3):
    from mathutils.bvhtree import BVHTree
    r=link(bpy.data.objects.new('Boot',None)); lt=leather(); so=flat('BootSole',(.085,.050,.030),.78,noise=.5,nscale=60,bump=.7,spec=.3); th=flat('BootThread',(.36,.29,.19),.9,bump=.5,nscale=2000); la=flat('BootLace',(.065,.045,.032),.92,bump=.9,nscale=1500); br=flat('BootEyelet',(.30,.21,.10),.42,1.,noise=.4,nscale=300)
    fr=lambda P:(P[...,1]<.012+.28*(P[...,2]-.06))&(P[...,2]-lift(P[...,1])>.042)
    def slit(P):                                                       # the opening down the front, a little wider at the top
        zz=P[...,2]-lift(P[...,1]); w=.0045+.055*np.clip(zz-.045,0,1)*.9; return np.maximum(np.abs(P[...,0])-w,np.maximum(P[...,1]-(.018+.20*(zz-.06)),.046-zz))
    def upper(P): f=foot(P); f=np.maximum(f,-(f+.0024)); zz=P[...,2]-lift(P[...,1]); f=smax(f,zz-rim(P[...,1]),.0012); return np.maximum(f,-slit(P))
    U=mesh_(upper,(-.045,-.110,.006),(.045,.090,.150),.00125,lt,'Boot upper',r,creases)
    def tongue(P): f=foot(P)+.0034; f=np.maximum(f,-(f+.0022)); zz=P[...,2]-lift(P[...,1]); return np.maximum(np.maximum(f,np.abs(P[...,0])-(.013+.05*np.clip(zz-.05,0,1))),np.maximum(P[...,1]-(.020+.20*(zz-.06)),np.maximum(.036-zz,zz-.131)))
    mesh_(tongue,(-.03,-.06,.03),(.03,.06,.155),.00125,lt,'Boot tongue',r,lambda V,N:creases(V)*.8+.0012*np.sin(V[:,2]*190))
    def sole(P): o=outline(P); y,z=P[...,1],P[...,2]; t=lift(y); return smax(o,np.maximum(z-t-.0012,t-.0062-z),.0012)
    def heel(P): o=outline(P,.0028); y,z=P[...,1],P[...,2]; return smax(np.maximum(o,.026+.06*np.abs(P[...,0])-y),np.maximum(z-lift(y)+.005,-z),.0010)
    ly=lambda V,N:.00035*np.sin(V[:,2]/.0040*math.pi*2)*(np.abs(N[:,2])<.5)+.0006*nz(V,60.); mesh_(sole,(-.05,-.118,0),(.05,.095,.040),.0014,so,'Boot sole',r,ly); mesh_(heel,(-.045,.015,-.002),(.045,.095,.028),.0013,so,'Boot heel',r,ly)
    bv=BVHTree.FromPolygons([v.co for v in U.data.vertices],[tuple(p.vertices) for p in U.data.polygons]); rr=random.Random(seed)
    def on(x,y,z,d):                                                   # the leather's surface seen along d
        h_,n_,_,_=bv.ray_cast(Vector((x,y,z))-Vector(d)*.08,Vector(d)); return (h_,n_) if h_ is not None else (None,None)
    def stitches(P_,ln=.0022,r_=.00032,off=.0002):
        P_=[p for p in P_ if p[0] is not None]; L_=[0.]
        for a,b_ in zip(P_,P_[1:]): L_.append(L_[-1]+(b_[0]-a[0]).length)
        s=0.
        while s<L_[-1]-ln:
            q=[]
            for t in (s,s+ln*.35,s+ln*.7): i=max(0,min(len(P_)-2,int(np.searchsorted(L_,t))-1)); u=(t-L_[i])/max(L_[i+1]-L_[i],1e-6); p=P_[i][0].lerp(P_[i+1][0],u)+P_[i][1]*off; q.append(tuple(p))
            curve(q,r_,th,'Stitch',poly=True,parent=r); s+=ln
    for dy in (.0016,.0042): stitches([on(x,-.0735-.10*x*x/.03+dy*-1,.05,(0,0,-1)) for x in np.linspace(-.031,.031,70)])      # the toe cap's two rows
    for sg in (-1,1):                                                  # the facing beside the eyelets
        stitches([on(sg*(.0155+.050*(z-.055)),-.1,z+lift(0.),(0,1,0)) for z in np.linspace(.046,.116,60)]); stitches([on(sg*.1,y,.030+lift(y)+.62*(y+.02) if y<.03 else .061+lift(y),(-sg,0,0)) for y in np.linspace(-.022,.062,70)])
    for a in np.linspace(-155,155,150):                                # stitches in the welt round the front
        d=Vector((math.sin(math.radians(a)),-math.cos(math.radians(a)),0)); c=Vector((0,-.028,0)); lo,hi=0.,.12
        for _ in range(22):
            m_=(lo+hi)/2; p=c+d*m_; lo,hi=(m_,hi) if float(outline(np.array([[p.x,p.y,.02]]),.0030)[0])<0 else (lo,m_)
        p=c+d*lo; t=Vector((-d.y,d.x,0)); z=float(lift(np.array(p.y)))+.0014; curve([tuple(p+t*k*.0009+Vector((0,0,z))) for k in (-1,0,1)],.00040,th,'Welt stitch',poly=True,parent=r)
    R=[]
    for k in range(5):                                                 # five pairs of eyelets, the laces crossing between them
        z=.053+.0150*k; row=[]
        for sg in (-1,1):
            x=sg*(.0098+.050*(z-.050)); h_,n_=on(x,-.1,z+lift(0.),(0,1,0))
            if h_ is None: continue
            e=lathe([(.0013,.0006),(.0026,.0007),(.0028,.0001),(.0014,-.0004)],br,20,'Eyelet',r); e.location=h_; e.rotation_euler=n_.to_track_quat('Z','Y').to_euler(); row.append((h_,n_))
        R.append(row)
    for k in range(4):
        if len(R[k])<2 or len(R[k+1])<2: continue
        for s in (0,1): a,na=R[k][s]; b_,nb=R[k+1][1-s]; m_=(a+b_)/2+(na+nb)/2*(.0030 if s else .0018); curve([tuple(a+na*.0002),tuple(a.lerp(m_,.55)+na*.0010),tuple(m_),tuple(m_.lerp(b_,.45)+nb*.0010),tuple(b_+nb*.0002)],.0011,la,'Lace',parent=r)
    a,na=R[0][0]; b_,nb=R[0][1]; curve([tuple(a+na*.0002),tuple((a+b_)/2+na*.0016),tuple(b_+nb*.0002)],.0011,la,'Lace',parent=r); a,na=R[4][0]; b_,nb=R[4][1]
    for p,n_,s in ((a,na,-1),(b_,nb,1)):                               # the ends hang down the sides, lying on the leather
        L_=[tuple(p+n_*.0002),tuple(p+n_*.0034+Vector((s*.0030,0,-.002)))]
        for k in range(1,11): t=k/10; y_=p.y+.010*t-.012*t*t*(1+.5*s)+.0030*math.sin(t*7+s); z_=p.z-.004-.066*t; h_,nn=on(s*.1,y_,z_,(-s,0,0)); L_+= [tuple(h_+nn*(.0011+.0012*math.sin(t*9)**2))] if h_ is not None else []
        curve(L_,.0011,la,'Lace end',parent=r)
    return r
if __name__=='__main__':
    import clay; bpy.ops.wm.read_factory_settings(use_empty=True); r=boot(); clay.views([o for o in r.children],(0,-.01,.065),f'{ROOT}/look/z.jpg',angs=(0,50,90,-140),r=.55,z=.10,W=480,H=440,lens=70,name='boot',spp=16)
