# The featureless head for the men: proportions of an adult male head (7.7 heads tall, widest above the ears, ear between brow and nose base), a clear jaw
# with its corner under the ear, a chin, a neck narrower than the jaw that leans forward and carries the two long muscles. The face is one smooth convex plane
# that turns along a soft line down the middle, so light from one side leaves the other half in a faint shadow. No eyes, nose, mouth or hollows.
from kit import *
import numpy as np
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
H=.195
_t={}
def curve_(u,pts):
    """smooth curve through the measures, without steps in its bend"""
    k=id(pts)
    if k not in _t:
        from scipy.interpolate import PchipInterpolator; from scipy.ndimage import gaussian_filter1d; p=np.array(pts,float); U=np.linspace(p[0,0],p[-1,0],1400); c=PchipInterpolator(p[:,0],p[:,1])(U); g=gaussian_filter1d(c,34,mode='nearest'); e=ss(.86,.97,U); _t[k]=(U,g*(1-e)+c*e)
    return np.interp(u,*_t[k])
FRONT=[(-.25,.066),(-.04,.0735),(.03,.0805),(.09,.0832),(.17,.0838),(.27,.0872),(.40,.0915),(.52,.0935),(.64,.0928),(.74,.0876),(.82,.0785),(.89,.0640),(.95,.0430),(.985,.0230),(1.,.004)]
BACK=[(-.25,.050),(.10,.058),(.22,.070),(.34,.0850),(.46,.0960),(.57,.1030),(.66,.1025),(.76,.0950),(.86,.0780),(.93,.0565),(.98,.0320),(1.,.004)]
WIDE=[(-.25,.050),(-.02,.0520),(.06,.0565),(.14,.0615),(.24,.0662),(.34,.0684),(.45,.0708),(.56,.0742),(.65,.0764),(.74,.0742),(.82,.0668),(.89,.0540),(.95,.0365),(.985,.0195),(1.,.004)]
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def smax(a,b,k): return -smin(-a,-b,k)
def capsule(P,a,b,ra,rb):
    a,b=np.array(a),np.array(b); d=b-a; t=np.clip(((P-a)@d)/(d@d),0,1); return np.linalg.norm(P-a-t[...,None]*d,axis=-1)-(ra+(rb-ra)*t)
# The shape is measured off his own photos of white shop mannequins (five heads agree within 1%): everything in head heights, chin 0, crown 1.
# WIDTH half width; FACE how far the face stands in front of the middle; NAPE the back: low down it is the under side of the jaw, rising from chin to corner.
WIDTH=[(0,.0),(.008,.078),(.03,.134),(.05,.166),(.10,.220),(.15,.254),(.20,.279),(.25,.293),(.30,.311),(.40,.338),(.50,.3535),(.58,.3585),(.70,.350),(.80,.320),(.85,.292),(.90,.252),(.95,.189),(.98,.124),(1.,.0)]
FACE=[(0,.290),(.008,.326),(.03,.356),(.06,.372),(.10,.384),(.20,.404),(.30,.418),(.40,.4255),(.50,.4260),(.60,.4170),(.70,.390),(.80,.338),(.88,.272),(.94,.196),(.98,.112),(1.,-.030)]
NAPE=[(0,-.285),(.008,-.245),(.03,-.190),(.06,-.120),(.10,-.030),(.15,.090),(.20,.212),(.25,.305),(.30,.362),(.35,.398),(.40,.425),(.50,.463),(.60,.480),(.70,.466),(.80,.415),(.88,.338),(.94,.250),(.98,.155),(1.,.030)]
_s={}
def along(u,T,sg=14):
    """the measured curve, smooth, round at both ends"""
    k=id(T)
    if k not in _s:
        from scipy.interpolate import PchipInterpolator; from scipy.ndimage import gaussian_filter1d
        p=np.array(T); th=np.arccos(1-2*p[:,0]); q=np.linspace(0,math.pi,721); _s[k]=(q,gaussian_filter1d(PchipInterpolator(th,p[:,1])(q),sg,mode='nearest'))
    q,c=_s[k]; return np.interp(np.arccos(1-2*np.clip(u,0,1)),q,c)
CA=[(0,.60),(.10,.60),(.25,.64),(.42,.70),(.56,.76),(.75,.80),(1,.80)]                 # which way the cheek plane looks: forward at the jaw, sideways at the temple
CD=[(0,1.10),(.06,1.06),(.14,1.012),(.24,.985),(.36,.966),(.50,.964),(.62,.985),(.76,1.03),(.90,1.10),(1,1.14)]
FC=[(0,1.06),(.06,1.03),(.12,1.004),(.24,.992),(.36,.990),(.47,.981),(.55,.988),(.66,1.005),(.80,1.05),(1,1.16)]
def soft(u,T):
    k=id(T)
    if k not in _s:
        from scipy.interpolate import PchipInterpolator; from scipy.ndimage import gaussian_filter1d
        p=np.array(T); q=np.linspace(0,1,801); _s[k]=(q,gaussian_filter1d(PchipInterpolator(p[:,0],p[:,1])(q),30,mode='nearest'))
    return np.interp(u,*_s[k])
def field(P,zb=-.115,ears=False):
    """signed distance, near enough, in metres: x across, y back (face to -y), z up from the chin"""
    x,y,z=P[...,0],P[...,1],P[...,2]; ax=np.abs(x); u=z/H; W=np.maximum(along(u,WIDTH),.012)*H*1.055; F=along(u,FACE)*H; B=along(u,NAPE)*H
    y0=np.minimum((B-F)/2+.004,.006); D=np.maximum(np.where(y<y0,F+y0,B-y0),.006); e=((ax/W)**2.12+(np.abs(y-y0)/D)**2.12)**(1/2.12); f=(e-1)*np.minimum(W,D)*.95
    # the planes of a head under the smooth skin: a flatter front, a cheek plane that turns into the side at the temple, a jaw with a corner
    uu=np.clip(u,0,1); ca=soft(uu,CA); sa=np.sqrt(1-ca*ca); sup=np.sqrt((W*ca)**2+((F+y0)*sa)**2); cd=ax*ca+(y0-y)*sa-sup*soft(uu,CD); fc=(y0-y)-(F+y0)*soft(uu,FC)+ax*ax*2.2
    f=smax(f,np.where(y<y0,cd,-9.),.012); f=smax(f,np.where(y<y0,fc,-9.),.016)
    out=np.maximum(np.maximum(-z,z-H),0); f=np.where(out>0,np.maximum(f,0)+out,f)
    # neck: a clean column, 72 hundredths of the head's width, leaning forward; the chin stands clear in front of it
    a=np.array([0,.0400,-.10]); b=np.array([0,.0130,.075]); t=np.clip((z-a[2])/(b[2]-a[2]),-.6,1.1); cy=a[1]+(b[1]-a[1])*t; rx=.0530-.0010*t+.010*np.clip(-t,0,1)**1.5; ry=.0555-.0005*t; q=np.sqrt((x/rx)**2+((y-cy)/ry)**2); n=(q-1)*np.minimum(rx,ry); n=smax(n,z-.085,.02); n=smax(n,zb-z,.002)
    for s in(-1,1): n=smin(n,capsule(P,(s*.0360,.012,-.022),(s*.0120,-.0120,-.098),.0075,.0060),.036)                # the long muscle from behind the ear to the collar bone, just enough to catch light
    kb=.0045+.042*ss(-.030,.075,y); return smin(f,n,kb)
def nets(f,o,h):
    """surface nets: one point in every cell the surface crosses"""
    s=f<0; n=np.array(f.shape); c=np.zeros(n-1,np.int8)
    for d in np.ndindex(2,2,2): c+=s[d[0]:n[0]-1+d[0],d[1]:n[1]-1+d[1],d[2]:n[2]-1+d[2]]
    act=(c>0)&(c<8); ids=-np.ones(act.shape,int); I=np.argwhere(act); ids[act]=np.arange(len(I)); S=np.zeros((len(I),3)); N=np.zeros(len(I))
    for a in range(3):
        for p in np.ndindex(2,2):
            q0=np.zeros(3,int); k=[i for i in range(3) if i!=a]; q0[k[0]],q0[k[1]]=p; q1=q0.copy(); q1[a]=1; A=I+q0; B=I+q1; fa=f[tuple(A.T)]; fb=f[tuple(B.T)]; m=(fa<0)!=(fb<0); t=np.where(m,fa/(fa-fb+1e-12),0); S+=(A+(B-A)*t[:,None])*m[:,None]; N+=m
    V=o+h*S/N[:,None]; Q=[]
    for a in range(3):
        b,c_=(a+1)%3,(a+2)%3; A=s; sl0=[slice(None)]*3; sl1=[slice(None)]*3; sl0[a]=slice(0,-1); sl1[a]=slice(1,None); x=A[tuple(sl0)]!=A[tuple(sl1)]; E=np.argwhere(x); E=E[(E[:,b]>0)&(E[:,c_]>0)&(E[:,b]<n[b]-1)&(E[:,c_]<n[c_]-1)]; ins=s[tuple(E.T)]; eb=np.eye(3,dtype=int)[b]; ec=np.eye(3,dtype=int)[c_]; q=np.stack([ids[tuple((E-eb-ec).T)],ids[tuple((E-ec).T)],ids[tuple(E.T)],ids[tuple((E-eb).T)]],1); q[~ins]=q[~ins][:,::-1]; Q.append(q)
    Q=np.vstack(Q); return V,Q[(Q>=0).all(1)]
_c={}
def mesh(h=.0026,ears=True):
    if (h,ears) in _c: return _c[h,ears]
    o=np.array([-.100,-.118,-.120]); n=np.ceil((np.array([.100,.118,H+.010])-o)/h).astype(int)+1; G=np.stack(np.meshgrid(*[o[i]+h*np.arange(n[i]) for i in range(3)],indexing='ij'),-1); f=field(G,ears=ears); V,Q=nets(f,o,h)
    for _ in range(3):                                             # settle the points on the true surface
        f0=field(V,ears=ears); g=np.stack([(field(V+d,ears=ears)-field(V-d,ears=ears))/.0012 for d in np.eye(3)*.0006],1); V=V-np.clip(f0,-h,h)[:,None]*g/np.maximum((g*g).sum(1),.25)[:,None]*.9
    E=np.vstack([Q[:,[0,1]],Q[:,[1,2]],Q[:,[2,3]],Q[:,[3,0]]]); dg=np.bincount(E.ravel(),minlength=len(V))[:,None]
    for lam in (.5,-.52)*5: A=np.zeros_like(V); np.add.at(A,E[:,0],V[E[:,1]]); np.add.at(A,E[:,1],V[E[:,0]]); V=V+lam*(A/dg-V)
    _c[h,ears]=(V,Q); return V,Q
def satin():
    """painted fibreglass, as on shop mannequins: satin white, a thin clear coat, a fine spray texture and a little handling dust"""
    m=bpy.data.materials.get('MannequinSatin')
    if m: return m
    m=flat('MannequinSatin',(.60,.585,.56),.44,noise=.035,nscale=9,bump=.10,spec=.42); N=m.node_tree.nodes; L=m.node_tree.links; b=next(n for n in N if n.type=='BSDF_PRINCIPLED'); b.inputs['Coat Weight'].default_value=.16; b.inputs['Coat Roughness'].default_value=.32; b.inputs['Subsurface Weight'].default_value=.04; b.inputs['Subsurface Radius'].default_value=(.006,.005,.004)
    tc=N.new('ShaderNodeTexCoord'); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=1100; n.inputs['Detail'].default_value=2; L.new(tc.outputs['Object'],n.inputs['Vector']); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.10; bp.inputs['Distance'].default_value=.00015; L.new(n.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); return m
def swap(a,o,chin=None,y0=None):
    """puts the new head on a cast member in place of the old one, same place, same bones"""
    import tailor; keep=a.data.pose_position; a.data.pose_position='REST'; bpy.context.view_layer.update(); W=tailor.co(a,o); top=W[:,2].max(); crown=top-.004; V,Q=mesh(); z0=crown-H; hd=W[W[:,2]>top-.13]; y_=(hd[:,1].min()+hd[:,1].max())/2-.0035; X=V+np.array([0,y_,z0])
    G={g.index:g.name for g in o.vertex_groups}; bn=a.data.bones; me=bpy.data.meshes.new('Shaped head'); Mi=np.array(o.matrix_world.inverted()@a.matrix_world); me.from_pydata([tuple(p) for p in X@Mi[:3,:3].T+Mi[:3,3]],[],[tuple(int(i) for i in q) for q in Q]); me.polygons.foreach_set('use_smooth',[True]*len(Q)); me.materials.append(satin())
    o.data=me; [o.vertex_groups.remove(g) for g in list(o.vertex_groups)]; z=X[:,2]; zn=bn['neck'].head_local.z; wh=ss(z0-.045,z0+.030,z); wc=1-ss(zn-.045,zn+.015,z)
    for nm,w in (('head',wh),('chest2',wc*(1-wh)),('neck',(1-wh)*(1-wc))):
        g=o.vertex_groups.new(name=nm); [g.add([int(i)],float(w[i]),'REPLACE') for i in np.where(w>.002)[0]]
    for m in o.modifiers:
        if m.type=='SUBSURF': m.levels=0; m.render_levels=1
    a.data.pose_position=keep; bpy.context.view_layer.update(); a['head2']=1; print('HEAD',a.name,'crown',round(crown,3),'chin',round(z0,3),'middle',round(float(y_),3),len(X)); return o
if __name__=='__main__':
    import clay; bpy.ops.wm.read_factory_settings(use_empty=True); V,Q=mesh(); me=bpy.data.meshes.new('h'); me.from_pydata([tuple(p) for p in V],[],[tuple(int(i) for i in q) for q in Q]); me.polygons.foreach_set('use_smooth',[True]*len(Q)); o=link(bpy.data.objects.new('Head',me)); me.materials.append(flat('pl',(.50,.475,.445),.58)); print('V',len(V),V.min(0),V.max(0))
    clay.views([o],(0,0,.055),f'{ROOT}/look/z.jpg',angs=(0,35,90,180),r=.95,z=.03,W=460,H=560,lens=78,name='head',spp=12)
