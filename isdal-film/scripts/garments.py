# Clothes laid flat on a table as a police photographer would: real pattern pieces with thickness, seams, ribs, collar, buttons.
from desk import *
import numpy as np, mathutils
import mathutils
def spline(P,k=10):
    """closed smooth outline; a point written (x,y,1) stays a sharp corner"""
    P=[(p[0],p[1],len(p)>2) for p in P]; n=len(P); out=[]
    for i in range(n):
        p0,p1,p2,p3=[np.array(P[(i+q)%n][:2]) for q in(-1,0,1,2)]; m1=np.zeros(2) if P[i][2] else (p2-p0)/2; m2=np.zeros(2) if P[(i+1)%n][2] else (p3-p1)/2
        if P[i][2]: m1=(p2-p1)*.6
        if P[(i+1)%n][2]: m2=(p2-p1)*.6
        for t in np.arange(k)/k: out.append((2*t**3-3*t*t+1)*p1+(t**3-2*t*t+t)*m1+(-2*t**3+3*t*t)*p2+(t**3-t*t)*m2)
    return np.array(out)
def sdf(P,X,Y):
    """signed distance (inside positive), nearest border point"""
    A=P; B=np.roll(P,-1,0); best=np.full(X.shape,1e9); nx=np.zeros_like(X); ny=np.zeros_like(Y); ins=np.zeros(X.shape,bool)
    for a,b in zip(A,B):
        d=b-a; L=max(1e-12,d@d); t=np.clip(((X-a[0])*d[0]+(Y-a[1])*d[1])/L,0,1); px,py=a[0]+t*d[0],a[1]+t*d[1]; q=(X-px)**2+(Y-py)**2; k=q<best; best[k]=q[k]; nx[k]=px[k]; ny[k]=py[k]
        c=((a[1]>Y)!=(b[1]>Y)); 
        if abs(d[1])>1e-12: ins^=c&(X<(b[0]-a[0])*(Y-a[1])/d[1]+a[0])
    return np.where(ins,1,-1)*np.sqrt(best),nx,ny
def noise2(X,Y,s,k):
    f=np.vectorize(lambda x,y: mathutils.noise.noise(Vector((x*s,y*s,k)))); return f(X,Y)
def piece(P,mat,thick=.010,base=0.,round_=.014,wr=1.,seed=1,res=.0035,creases=(),name='Piece',uvrot=0,floor=None,edge=.0,parent=None,under=.0,seam=()):
    """one cloth piece from its outline. creases: (x0,y0,x1,y1,height,width) soft folds. floor(x,y): height it lies on. seam: polylines pressed into the cloth"""
    P=np.asarray(P,float); lo,hi=P.min(0)-res,P.max(0)+res; xs=np.arange(lo[0],hi[0]+res,res); ys=np.arange(lo[1],hi[1]+res,res); X,Y=np.meshgrid(xs,ys); D,NX,NY=sdf(P,X,Y); IN=D>0; X0,Y0=X.copy(),Y.copy(); snap=~IN; X=np.where(snap,NX,X); Y=np.where(snap,NY,Y); D=np.maximum(D,0)
    q=np.clip(D/round_,0,1); Z=thick*np.sqrt(np.maximum(0,1-(1-q)**2)); body=np.clip(D/.03,0,1)
    st=max(1,int(.010/res)); xc,yc=xs[::st],ys[::st]; XC,YC=np.meshgrid(xc,yc); lown=lambda s,k: _up(noise2(XC,YC,s,k+seed*3.1),xc,yc,xs,ys)
    r1=lown(7,1); r2=lown(15,2); r3=lown(31,3); ridge=np.maximum(0,1-np.abs(r1)*5)**2*.0030+np.maximum(0,1-np.abs(r2)*5)**2*.0012+r3*.0010+.0035*r1
    Z=Z+wr*body*ridge
    for c in creases:
        a,b=np.array(c[:2]),np.array(c[2:4]); d=b-a; L=d@d; t=np.clip(((X-a[0])*d[0]+(Y-a[1])*d[1])/L,0,1); e=np.hypot(X-a[0]-t*d[0],Y-a[1]-t*d[1]); Z=Z+c[4]*np.exp(-(e/c[5])**2)*np.sin(np.pi*np.clip(t*.94+.03,0,1))**.6*body
    for s_ in seam:
        for (x0,y0),(x1,y1) in zip(s_,s_[1:]):
            a=np.array((x0,y0)); d=np.array((x1-x0,y1-y0)); L=d@d; t=np.clip(((X-a[0])*d[0]+(Y-a[1])*d[1])/L,0,1); e=np.hypot(X-a[0]-t*d[0],Y-a[1]-t*d[1]); Z=Z-.0028*np.exp(-(e/.0022)**2)+.0012*np.exp(-((e-.006)/.004)**2)
    F=np.zeros_like(X) if floor is None else floor(X,Y); Z=Z+F+base; ny,nx=X.shape; use=np.zeros(X.shape,bool); fs=[]; idx=lambda j,i:j*nx+i
    for j in range(ny-1):
        for i in np.where(IN[j,:-1]|IN[j,1:]|IN[j+1,:-1]|IN[j+1,1:])[0]: fs.append((idx(j,i),idx(j,i+1),idx(j+1,i+1),idx(j+1,i)))
    U=sorted({v for f in fs for v in f}); mp={v:k for k,v in enumerate(U)}; x,y,z=X.ravel()[U],Y.ravel()[U],Z.ravel()[U]; me=bpy.data.meshes.new(name); me.from_pydata(np.stack([x,y,z],1).tolist(),[],[[mp[v] for v in f] for f in fs]); uv=me.uv_layers.new(name='UVMap'); c,s=math.cos(math.radians(uvrot)),math.sin(math.radians(uvrot)); x0,y0=X0.ravel()[U],Y0.ravel()[U]
    li=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',li); uv.data.foreach_set('uv',np.stack([(c*x+s*y)[li],(-s*x+c*y)[li]],1).ravel()); me.materials.append(mat); me.polygons.foreach_set('use_smooth',[True]*len(fs)); import bmesh; bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=res*.08); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); up=sum(f.normal.z for f in bm.faces); [f.normal_flip() for f in bm.faces] if up<0 else None; bm.to_mesh(me); bm.free()
    o=link(bpy.data.objects.new(name,me)); o.parent=parent
    G=lambda px,py: float(_bil(Z,xs,ys,px,py)); o['z']=0; return o,G
def _up(A,xc,yc,xs,ys):
    from scipy.ndimage import map_coordinates
    I=(xs-xc[0])/(xc[1]-xc[0]); J=(ys-yc[0])/(yc[1]-yc[0]); return map_coordinates(A,np.meshgrid(J,I,indexing='ij'),order=3,mode='nearest')
def _bil(Z,xs,ys,x,y):
    i=np.clip(np.searchsorted(xs,x)-1,0,len(xs)-2); j=np.clip(np.searchsorted(ys,y)-1,0,len(ys)-2); u=(x-xs[i])/(xs[i+1]-xs[i]); v=(y-ys[j])/(ys[j+1]-ys[j]); return (Z[j,i]*(1-u)+Z[j,i+1]*u)*(1-v)+(Z[j+1,i]*(1-u)+Z[j+1,i+1]*u)*v
def wool(name,col,scale=150.,bump=.0010,herring=0.):
    """woven coat wool: twill lines, stray fibres, felted nap"""
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=N['Principled BSDF']; tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Rotation'].default_value[2]=math.radians(38); L.new(tc.outputs['UV'],mp.inputs[0]); w=N.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value=scale; w.inputs['Distortion'].default_value=1.4; w.inputs['Detail'].default_value=2; w.inputs['Detail Scale'].default_value=3; L.new(mp.outputs[0],w.inputs['Vector']); f=N.new('ShaderNodeTexNoise'); f.inputs['Scale'].default_value=900; f.inputs['Detail'].default_value=3; L.new(tc.outputs['UV'],f.inputs['Vector']); g=N.new('ShaderNodeTexNoise'); g.inputs['Scale'].default_value=9; g.inputs['Detail'].default_value=5; L.new(tc.outputs['UV'],g.inputs['Vector'])
    a=N.new('ShaderNodeMath'); a.operation='MULTIPLY_ADD'; a.inputs[1].default_value=.55; L.new(w.outputs[1],a.inputs[0]); L.new(f.outputs[0],a.inputs[2]); r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.35; r.color_ramp.elements[0].color=(*[c*.45 for c in col],1); r.color_ramp.elements[1].position=1.05; r.color_ramp.elements[1].color=(*[c*1.35 for c in col],1); L.new(a.outputs[0],r.inputs[0]); x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=.5; L.new(r.outputs[0],x.inputs[6]); L.new(g.outputs[0],x.inputs[7]); L.new(x.outputs[2],b.inputs['Base Color'])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.9; bp.inputs['Distance'].default_value=bump; L.new(a.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); b.inputs['Roughness'].default_value=.95; b.inputs['Sheen Weight'].default_value=.3; b.inputs['Sheen Roughness'].default_value=.5; b.inputs['Specular IOR Level'].default_value=.12; return m
def knitted(name,col,stitch=.0052,rib=False):
    """stocking stitch: columns of little v's; rib: raised and sunken columns"""
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=N['Principled BSDF']; tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); k=1/(stitch*8); mp.inputs['Scale'].default_value=(k,k,1); L.new(tc.outputs['UV'],mp.inputs[0]); t=N.new('ShaderNodeTexImage'); t.image=img(f'{ROOT}/art/knit_h.png','Non-Color'); L.new(mp.outputs[0],t.inputs[0]); f=N.new('ShaderNodeTexNoise'); f.inputs['Scale'].default_value=1300; f.inputs['Detail'].default_value=3; L.new(tc.outputs['UV'],f.inputs['Vector']); a=N.new('ShaderNodeMath'); a.operation='MULTIPLY_ADD'; a.inputs[1].default_value=.25; L.new(f.outputs[0],a.inputs[0]); L.new(t.outputs[0],a.inputs[2]); r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(*[c*.12 for c in col],1); r.color_ramp.elements[1].position=.85; r.color_ramp.elements[1].color=(*col,1); L.new(a.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs['Base Color'])
    bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=1; bp.inputs['Distance'].default_value=.0020; L.new(a.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); b.inputs['Roughness'].default_value=.95; b.inputs['Sheen Weight'].default_value=.4; b.inputs['Specular IOR Level'].default_value=.12; return m
def ribs(P,mat,along,thick=.011,pitch=.0075,parent=None,floor=None,base=.0,name='Rib',seed=1):
    """a ribbed band (hem, cuff) whose ridges run along the direction 'along'"""
    o,G=piece(P,mat,thick,base,.010,.25,seed,.0014,name=name,floor=floor,parent=parent); d=Vector(along).normalized(); s=Vector((-d.y,d.x))
    for v in o.data.vertices: u=(v.co.x*s.x+v.co.y*s.y)/pitch*6.28318; v.co.z+=.0017*math.tanh(2.*math.sin(u))-.0008
    return o,G
def tuftline(pts,mat,n,rr,L0=.006,r=.00016,parent=None):
    for _ in range(n):
        i=rr.randrange(len(pts)); p=Vector(pts[i]); d=Vector((rr.uniform(-1,1),rr.uniform(-1,1),rr.uniform(.2,1))).normalized(); l=rr.uniform(.3,1)*L0; cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=r; sp=cu.splines.new('BEZIER'); sp.bezier_points.add(2)
        for bp,q in zip(sp.bezier_points,(p,p+d*l*.6+Vector((0,0,l*.2)),p+d*l+Vector((rr.uniform(-1,1),rr.uniform(-1,1),-.4))*l*.4)): bp.co=q; bp.handle_left_type=bp.handle_right_type='AUTO'
        cu.materials.append(mat); o=link(bpy.data.objects.new('thr',cu)); o.parent=parent
def cutlabel(x,y,z,parent,w=.052,h_=.022,rz=0,seed=1,bit=True):
    """where the maker's label was: a paler patch, needle holes and cut threads"""
    m=bpy.data.materials.get('patch2') or picture('patch2',f'{ROOT}/art/label_cut.png',.9); nt=m.node_tree; b=nt.nodes['Principled BSDF']; t=next(q for q in nt.nodes if q.type=='TEX_IMAGE'); nt.links.new(t.outputs['Alpha'],b.inputs['Alpha']); rr=random.Random(seed); mb=MB(); n=16; g=lambda u,v:((u-.5)*w*1.1,(v-.5)*h_*1.15)
    zf=z if callable(z) else (lambda a,b_:z); c,s=math.cos(math.radians(rz)),math.sin(math.radians(rz)); T=lambda a,b_,up=0:(x+c*a-s*b_,y+s*a+c*b_,zf(x+c*a-s*b_,y+s*a+c*b_)+up)
    for i in range(n):
        for j in range(8): q=[(i/n,j/8),((i+1)/n,j/8),((i+1)/n,(j+1)/8),(i/n,(j+1)/8)]; mb.quad([T(*g(*a),.0011) for a in q],m,q)
    mb.obj('Patch').parent=parent; th=bpy.data.materials.get('cutthr2') or flat('cutthr2',(.74,.68,.55),.8); L=[T((i/24-.5)*w,k*h_/2,.0014) for i in range(25) for k in(-1,1)]+[T(k*w/2,(i/8-.5)*h_,.0014) for i in range(9) for k in(-1,1)]; tuftline(L,th,46,rr,.0065,.00017,parent)
def jumper(loc,rz=0,col=(.27,.040,.034),scale=1.,seed=2,collar='roll'):
    """wool jumper laid on its back: sleeves folded down beside the body, ribbed neck, cuffs and hem"""
    e=link(bpy.data.objects.new('Jumper',None)); kn=knitted('kn%d'%seed,col); rb=flat('rb%d'%seed,[c*.42 for c in col],.95,spec=.12,bump=.5,nscale=1400); rb.node_tree.nodes['Principled BSDF'].inputs['Sheen Weight'].default_value=.4; tk=.020
    # sleeves lie first, tucked under the shoulder
    for s in (-1,1):
        S=[(s*.150,.262),(s*.205,.250),(s*.262,.190),(s*.306,.060),(s*.330,-.080),(s*.338,-.175,1),(s*.272,-.186,1),(s*.262,-.090),(s*.236,.030),(s*.200,.120),(s*.150,.150)]
        o,G=piece(spline(S),kn,.017,0,.016,1.0,seed+s+3,.003,[(s*.205,.09,s*.285,.13,.010,.011),(s*.215,.055,s*.292,.085,.007,.009),(s*.25,-.05,s*.325,-.02,.006,.010)],name='Sleeve',uvrot=s*13,parent=e)
        ribs(spline([(s*.340,-.170,1),(s*.268,-.182,1),(s*.272,-.240,1),(s*.332,-.232,1)],4),rb,(s*.03,-1),.0165,.0062,e,base=.0008,seed=seed+s)
    lift=lambda X,Y: .0065*np.clip((np.abs(X)-.15)/.05,0,1)*np.clip((Y-.10)/.06,0,1)
    B=[(-.076,.292,1),(-.120,.276),(-.196,.246),(-.215,.200),(-.206,.130),(-.204,.0),(-.208,-.180),(-.206,-.262,1),(.206,-.262,1),(.208,-.180),(.204,.0),(.206,.130),(.215,.200),(.196,.246),(.120,.276),(.076,.292,1),(.060,.252),(0,.232),(-.060,.252)]
    arm=lambda s:[(s*.128,.274),(s*.158,.225),(s*.172,.165),(s*.204,.128)]
    o,G=piece(spline(B),kn,tk,.002,.018,1.15,seed,.003,[(-.19,.125,-.06,.07,.009,.012),(.19,.125,.07,.085,.009,.012),(-.15,-.08,.05,-.10,.005,.014),(-.02,.02,.16,-.03,.005,.016),(-.17,-.20,-.05,-.15,.005,.012)],name='Body',floor=lift,parent=e,seam=[arm(1),arm(-1)])
    ribs(spline([(-.206,-.255,1),(.206,-.255,1),(.196,-.318,1),(-.196,-.318,1)],8),rb,(0,1),.0185,.0066,e,base=.002,seed=seed+8)
    # crew neck as it falls open on a table: ribbed band in front, the inside of the back above it, and there the label was
    C=(0,.270); arc=lambda a0,a1,ro,ri,k=18:[(C[0]+ro[0]*math.cos(a0+(a1-a0)*i/k),C[1]+ro[1]*math.sin(a0+(a1-a0)*i/k)) for i in range(k+1)]+[(C[0]+ri[0]*math.cos(a1+(a0-a1)*i/k),C[1]+ri[1]*math.sin(a1+(a0-a1)*i/k)) for i in range(k+1)]
    o,G2=piece(spline([(.076*math.cos(6.283*i/16),C[1]+.008+.046*math.sin(6.283*i/16)) for i in range(16)],4),knitted('knin%d'%seed,[c*.55 for c in col]),.004,.0045,.01,.15,seed+20,.002,name='Neck inside',parent=e)
    for (a0,a1,ro,ri,bz,nm) in ((-.10,math.pi+.10,(.092,.066),(.070,.040),.007,'Neck back'),(math.pi-.12,2*math.pi+.12,(.096,.056),(.070,.030),.0125,'Neck front')):
        P=np.array(arc(a0,a1,ro,ri)); o,_=piece(P,rb,.011,bz,.009,.1,seed+31,.0014,name=nm,parent=e)
        for v in o.data.vertices: t=math.atan2((v.co.y-C[1])/ro[1],(v.co.x-C[0])/ro[0]); v.co.z+=.0015*math.tanh(2*math.sin(t*46))-.0006
    cutlabel(0,.290,lambda x,y:G2(x,y)+.0010,e,.050,.019,0,seed)
    e.location=loc; e.rotation_euler=(0,0,math.radians(rz)); e.scale=(scale,)*3; return e
def coat(loc,rz=0,col=(.040,.042,.050),lining=(.16,.085,.06),scale=1.,seed=5,buttons=4,length=1.02,cbtn=(.030,.022,.018)):
    """her long plain wool coat laid on its back: collar and lapels open on the lining, one row of buttons, sleeves at its sides"""
    e=link(bpy.data.objects.new('Coat',None)); wl=wool('cw%d'%seed,col); li=pbr('quatrefoil_jacquard_fabric',5.0,lining,rough=.5,bump=.5,sat=.25,key='clin%d'%seed); L=length; yb=.30-L
    for s in (-1,1):
        S=[(s*.165,.262),(s*.222,.246),(s*.268,.180),(s*.300,.020),(s*.322,-.150),(s*.330,-.292,1),(s*.232,-.300,1),(s*.226,-.150),(s*.214,.0),(s*.186,.120)]
        piece(spline(S),wl,.018,0,.013,1.05,seed+s+2,.0035,[(s*.195,.09,s*.275,.13,.011,.012),(s*.20,.05,s*.285,.08,.008,.010),(s*.225,-.09,s*.305,-.06,.006,.012)],name='Coat sleeve',uvrot=s*9,parent=e,seam=[[(s*.246,-.250),(s*.327,-.244)]]); 
        for k in range(2): bt(e,(s*.316,-.262-.022*k,.0195),.0068,cbtn)
    back=[(-.075,.292),(-.030,.305),(.030,.305),(.075,.292),(.110,.20),(.075,-.05),(.0,-.16),(-.075,-.05),(-.110,.20)]; o,GL=piece(spline(back),li,.004,.002,.01,.0,seed+30,.003,name='Coat lining',parent=e); cutlabel(0,.240,lambda x,y:GL(x,y)+.0010,e,.062,.026,0,seed)
    lift=lambda X,Y: .006*np.clip((np.abs(X)-.16)/.05,0,1)*np.clip((Y-.05)/.10,0,1)
    R=[(.078,.296,1),(.130,.280),(.202,.252),(.226,.205),(.214,.120),(.216,-.05),(.236,-.35),(.268,yb+.02),(.262,yb,1),(-.030,yb,1),(-.030,-.10,1),(-.012,-.06),(.052,.180)]; G=[None,None]
    o,G[0]=piece(spline(R),wl,.017,.004,.012,1.1,seed+11,.0035,[(.19,.10,.08,.04,.008,.013),(.05,-.30,.16,-.36,.006,.018)],name='Coat front R',floor=lift,parent=e)
    Lf=[(-x,y,1) if len(q)>2 else (-x,y) for q in R for x,y in [q[:2]]]; o,G[1]=piece(spline(Lf[::-1]),wl,.016,.0135,.011,1.1,seed+12,.0035,[(-.19,.10,-.08,.03,.008,.013),(-.20,-.42,-.06,-.46,.006,.020)],name='Coat front L',floor=lambda X,Y: lift(X,Y)-.0095*np.clip((-X-.10)/.08,0,1),parent=e,seam=[[(.020,-.10),(.020,yb)]])
    # lapels and collar turned back, with a notch between them
    for s in (-1,1):
        top=G[0] if s>0 else G[1]; fl=lambda X,Y,g=top: np.vectorize(lambda a,b: g(a,b))(X,Y)
        lp=[(s*.012,-.075,1),(s*.050,.075),(s*.072,.190,1),(s*.150,.196,1),(s*.140,.110),(s*.085,.0)]; piece(spline(lp if s>0 else lp[::-1]),wl,.0075,-.0005,.006,.25,seed+s+40,.0028,name='Lapel',floor=fl,parent=e,uvrot=s*24)
        cl=[(s*.066,.176,1),(s*.138,.205,1),(s*.150,.262),(s*.092,.312),(s*.030,.334),(-s*.002,.338,1),(-s*.002,.292,1),(s*.040,.286),(s*.064,.250)]; piece(spline(cl if s>0 else cl[::-1]),wl,.0100,.0125,.007,.25,seed+s+50,.0028,name='Coat collar',floor=lambda X,Y: .006*np.clip((np.abs(X)-.05)/.05,0,1),parent=e,uvrot=s*-30)
        fx=s*.135; g=G[0] if s>0 else G[1]; piece(spline([(fx-.066,-.205,1),(fx+.066,-.205+s*.0,1),(fx+.064,-.262,1),(fx-.064,-.262,1)],6),wl,.0062,-.001,.004,.1,seed+s+60,.0025,name='Pocket flap',floor=lambda X,Y,g=g: np.vectorize(lambda a,b: g(a,b))(X,Y),parent=e,seam=[[(fx-.060,-.254),(fx+.060,-.254)]])
    for k in range(buttons): y=-.115-k*.125; bt(e,(.0,y,G[1](.0,y)+.0025),.0128,cbtn)
    e.location=loc; e.rotation_euler=(0,0,math.radians(rz)); e.scale=(scale,)*3; return e
def bt(e,p,r,col):
    """sewn button: dished, rim, four holes with thread"""
    m=bpy.data.materials.get('btn') or flat('btn',col,.28,coat=.4,noise=.1,nscale=120); th=bpy.data.materials.get('btnth') or flat('btnth',(.06,.055,.05),.9); prof=[(0,.0022),(.55,.0022),(.70,.0030),(.86,.0040),(1.,.0030),(1.,.0004),(0,.0002)]; n=36; vs=[(r*a*math.cos(6.28318*j/n),r*a*math.sin(6.28318*j/n),z) for a,z in prof for j in range(n)]; fs=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(prof)-1) for j in range(n)]; me=bpy.data.meshes.new('Btn'); me.from_pydata(vs,[],fs); me.materials.append(m); me.polygons.foreach_set('use_smooth',[True]*len(fs)); o=link(bpy.data.objects.new('Button',me)); o.location=p; o.parent=e; o.rotation_euler=(.05,.03,.4); d=r*.2
    for a,b in (((-d,-d),(d,d)),((-d,d),(d,-d))): q=MB(); q.cyl((*a,.0027),(*b,.0027),r*.075,th,8); w=q.obj('thr'); w.parent=o
def folded(loc,rz,mat,w=.30,d=.22,layers=4,thick=.016,seed=1,edge=None):
    """a garment folded into a square: rounded folded edges stacked on each other"""
    e=link(bpy.data.objects.new('Folded',None)); rr=random.Random(seed); z=0
    for k in range(layers):
        a=rr.uniform(-.008,.008); W=w/2-rr.uniform(0,.016); D=d/2-rr.uniform(0,.014); P=[(-W+a,-D,1),(-W+a,D),(W+a,D),(W+a,-D+.004,1)]; P=[(-W+a,-D+.012),(-W+a,D-.012),(-W+a+.012,D),(W+a-.012,D),(W+a,D-.012),(W+a,-D+.012),(W+a-.012,-D),(-W+a+.012,-D)]; o,G=piece(spline(P,6),mat,thick,z,thick*.75,1.5 if k==layers-1 else .7,seed*7+k,.004,name='Fold',parent=e); z+=thick*.82
    e.location=loc; e.rotation_euler=(0,0,math.radians(rz)); e['h']=z; return e

def towel(loc,rz,mat,w=.31,d=.225,layers=4,t=.0105,seed=1,stack=0):
    """a hotel towel folded over and over from one length of cloth: round folds at the front and back, edges that don't quite meet, a soft sag towards the corners"""
    rr=random.Random(seed*13+5); P=[]; z=t/2
    for k in range(layers):                                            # the path of the cloth from the bottom layer up
        y0,y1=-d/2+rr.uniform(0,.008),d/2-rr.uniform(0,.008); ys=np.linspace(y0+t/2,y1-t/2,26); ys=ys if k%2==0 else ys[::-1]; P+=[(y,z) for y in ys]
        if k<layers-1:
            s_=1 if k%2==0 else -1; yc=ys[-1]; P+=[(yc+s_*math.sin(a)*t*.62,z+t/2-math.cos(a)*t/2) for a in np.linspace(.25,math.pi-.25,7)]; z+=t
    P=np.array(P); n=len(P); xs=np.linspace(-1,1,44); m=len(xs); V=[]; nz=lambda a,b,c: mathutils.noise.noise(Vector((a,b,c+seed*7.3)))
    lay=np.minimum(layers-1,((P[:,1])/t).astype(int)); H=layers*t
    for i in range(n):
        y,zz=P[i]; k=int(lay[i]); W=w/2+.0035*math.sin(seed*3+k*2.1); up=zz/H
        for x in xs:
            X=x*W+.0022*nz(y*18,k*3.,1.); ed=abs(x)**5; q=abs(y/(d/2))**6; sag=.0055*ed*up+.0045*q*up*(.5+.5*ed); wv=.0042*nz(x*2.2,y*11,2.)*up+.0018*nz(x*6.5,y*26,5.)*(.35+.65*up); V.append((X,y+.003*nz(x*3,k*5.,8.),max(.0012,zz-sag+wv)))
    F=[(i*m+j,i*m+j+1,(i+1)*m+j+1,(i+1)*m+j) for i in range(n-1) for j in range(m-1)]; me=bpy.data.meshes.new('Towel'); me.from_pydata(V,[],F); u=me.uv_layers.new(name='UVMap'); L=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]
    for l in me.loops: i,j=divmod(l.vertex_index,m); u.data[l.index].uv=(xs[j]*w*2,L[i]*4)
    me.polygons.foreach_set('use_smooth',[True]*len(F)); me.materials.append(mat); o=link(bpy.data.objects.new('Towel',me)); s_=o.modifiers.new('t','SOLIDIFY'); s_.thickness=t*.72; s_.offset=0; s_.use_even_offset=False; b=o.modifiers.new('s','SUBSURF'); b.levels=0; b.render_levels=1; o.location=loc; o.rotation_euler=(0,0,math.radians(rz)); return o
