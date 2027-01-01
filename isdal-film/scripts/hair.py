# A wig of real strands (Cycles hair curves) on a head form: side parting, layered bob, clumps, a few stray hairs that move in the draught.
from kit import *
import numpy as np
def hairmat(mel=.30,red=.45,rough=.30,var=.75):
    m=bpy.data.materials.new('WigHair'); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; N.remove(N['Principled BSDF']); h=N.new('ShaderNodeBsdfHairPrincipled'); h.parametrization='MELANIN'
    for k,v in (('Melanin',mel),('Melanin Redness',red),('Roughness',rough),('Radial Roughness',.48),('Coat',0.),('Random Color',var),('Random Roughness',.3)):
        if k in h.inputs: h.inputs[k].default_value=v
    L.new(h.outputs[0],N['Material Output'].inputs['Surface']); return m
def curves(P,R,mat,name='Strands'):
    n,k,_=P.shape; c=bpy.data.hair_curves.new(name); c.add_curves([k]*n); c.position_data.foreach_set('vector',P.reshape(-1).astype(np.float32)) if hasattr(c,'position_data') else c.attributes['position'].data.foreach_set('vector',P.reshape(-1).astype(np.float32))
    a=c.attributes.get('radius') or c.attributes.new('radius','FLOAT','POINT'); a.data.foreach_set('value',R.reshape(-1).astype(np.float32)); c.materials.append(mat); return link(bpy.data.objects.new(name,c))
def vnoise(X,s,seed):
    """smooth value noise on points, -1..1"""
    r=np.random.default_rng(seed); G=r.random((18,18,18))*2-1; q=X*s+100.3; i=np.floor(q).astype(int); f=q-i; f=f*f*(3-2*f); o=0
    for a in (0,1):
        for b in (0,1):
            for c in (0,1): o=o+G[(i[...,0]+a)%18,(i[...,1]+b)%18,(i[...,2]+c)%18]*np.where(a,f[...,0],1-f[...,0])*np.where(b,f[...,1],1-f[...,1])*np.where(c,f[...,2],1-f[...,2])
    return o
def bob(center=(0,0,.262),semi=(.077,.098,.088),n=42000,length=.150,part=.020,mel=.30,red=.45,seed=3,fringe=True,flip=.012,strays=700,draught=0.):
    """center/semi: the head under it, in metres, nose towards -y. length: how far the ends hang below the centre"""
    r=np.random.default_rng(seed); S=np.array(semi); C=np.array(center); K=34
    n_c=1500; u=r.normal(size=(n_c*4,3)); u/=np.linalg.norm(u,axis=1)[:,None]; u=u[(u[:,2]>.10)|((u[:,1]>-.35)&(u[:,2]>-.35))][:n_c]        # clump centres
    face=(u[:,1]<-.55)&(u[:,2]<.62); u=u[~face]; ci=r.integers(0,len(u),n+strays); root=u[ci]+r.normal(size=(n+strays,3))*.020; root/=np.linalg.norm(root,axis=1)[:,None]; pw=root[:,0]-part/S[0]; near=np.abs(pw)<.022; root[near,0]+=np.where(pw[near]>=0,.020,-.020); root/=np.linalg.norm(root,axis=1)[:,None]
    side=np.where(root[:,0]>part/S[0],1.,-1.); T=len(root); st=np.arange(T)>=n; lay=r.random(T)**1.3; lift=.0040+.0085*lay+.0012*vnoise(root,4,seed)+.006*np.clip(1-np.abs(root[:,0]-part/S[0])*5,0,1)*0; pos=root*S; P=np.empty((T,K,3)); P[:,0]=pos; front=(root[:,1]<-.30)&fringe
    end=-length*(1+.05*vnoise(root,3,seed+1))+r.normal(size=T)*.004; end=np.where(front&(np.abs(root[:,0])<.62),-.004+r.normal(size=T)*.004+.010*np.abs(root[:,0]),end); arcl=np.maximum(.03,(pos[:,2]-end)*1.12+np.sqrt(np.clip(1-root[:,2]**2,0,1))*0+ (np.abs(side*1.)*0)); reachx=np.clip(root[:,2],0,1)*.075; step=(arcl+reachx)/(K-1); d=np.zeros((T,3)); d[:,0]=side; bend=vnoise(root,5,seed+2)[:,None]*np.array([.035,.05,0])
    for k in range(1,K):
        t=k/(K-1); x=P[:,k-1]; un=x/S; un/=np.linalg.norm(un,axis=1)[:,None]; nr=un/S; nr/=np.linalg.norm(nr,axis=1)[:,None]; w=np.exp(-t*7)[None] if np.ndim(t) else math.exp(-t*7)
        g=np.zeros((T,3)); g[:,2]=-1.; hi=np.clip((x[:,2]-.0)/.04,0,1); g[:,0]+=side*w*1.5*hi; g[:,1]+=np.where(front,-1.4*w,.50*w)*hi; g+=bend*(1-t); on=x[:,2]>-.012; h_=x*np.array([1,1,0]); h_/=np.linalg.norm(h_,axis=1)[:,None]+1e-9; g-=h_*(np.clip((-.012-x[:,2])/.05,0,1)*.13)[:,None]
        tan=g-nr*(g*nr).sum(1)[:,None]; tan/=np.linalg.norm(tan,axis=1)[:,None]+1e-9; dd=np.where(on[:,None],tan,g/np.linalg.norm(g,axis=1)[:,None]); d=np.where(on[:,None],.55*d+.45*dd,.25*d+.75*dd); d/=np.linalg.norm(d,axis=1)[:,None]; y=x+d*step[:,None]
        q=y/(S+lift[:,None]*min(1,.35+t*3)); L_=np.linalg.norm(q,axis=1); up=y[:,2]>-.012; y=np.where((up)[:,None],q/L_[:,None]*(S+lift[:,None]*min(1,.35+t*3)),y)
        low=~up; rad=np.linalg.norm(y[:,:2]/(S[:2]+lift[:,None]),axis=1); y[:,:2]=np.where((low&(rad<.86))[:,None],y[:,:2]/rad[:,None]*.86,y[:,:2]); P[:,k]=y
    tt=np.linspace(0,1,K)[None,:,None]; fl=np.clip((tt-.72)/.28,0,1)**2; out=P[:,-1]*np.array([1,1,0]); out/=np.linalg.norm(out,axis=1)[:,None]+1e-9; P-=out[:,None]*fl*flip*.8*np.where(front,.3,1.)[:,None,None]
    cl=P[np.searchsorted(np.sort(ci[:n]),0):1]; idx=np.argsort(ci); m_=np.zeros((len(u),K,3)); cnt=np.bincount(ci,minlength=len(u)).clip(1); np.add.at(m_,ci,P); m_/=cnt[:,None,None]; P=P+(m_[ci]-P)*(.72*np.clip((tt-.05)/.95,0,1)**.7)*np.where(st,0,1)[:,None,None]                                          # ends gather in locks
    wob=np.stack([vnoise(np.concatenate([np.repeat(r.random((T,1,1))*9,K,1),np.repeat(tt,T,0)*2.6,np.zeros((T,K,1))+j*3.],2),1.,seed+7+j) for j in range(3)],2); amp=np.where(st,.0075,.0014)[:,None,None]; P=P+wob*amp*tt**.8; 
    if st.any(): o=P[st]; o+= (o/np.linalg.norm(o,axis=2)[:,:,None])*tt*r.uniform(.001,.009,(st.sum(),1,1)); P[st]=o
    P+=C; R=np.full((T,K),.000062)*r.uniform(.8,1.25,(T,1)); R*=np.where(np.linspace(0,1,K)>.9,1-(np.linspace(0,1,K)-.9)*6,1.)[None]; o=curves(P,R,hairmat(mel,red)); print('HAIR',T,K)
    if draught: sway(o,draught,C)
    return o
def sway(o,a,C):
    """a slow draught: the ends move, the roots stay"""
    g=bpy.data.node_groups.new('Draught','GeometryNodeTree'); g.interface.new_socket('Geometry',in_out='INPUT',socket_type='NodeSocketGeometry'); g.interface.new_socket('Geometry',in_out='OUTPUT',socket_type='NodeSocketGeometry'); N,L=g.nodes,g.links; i=N.new('NodeGroupInput'); u=N.new('NodeGroupOutput'); s=N.new('GeometryNodeSetPosition'); p=N.new('GeometryNodeSplineParameter'); q=N.new('GeometryNodeInputPosition'); n=N.new('ShaderNodeTexNoise'); n.noise_dimensions='4D'; n.inputs['Scale'].default_value=9; n.inputs['Detail'].default_value=1; w=n.inputs['W']; w.default_value=0; w.keyframe_insert('default_value',frame=1); w.default_value=1.6; w.keyframe_insert('default_value',frame=97); linear(g)
    c=N.new('ShaderNodeVectorMath'); c.operation='SUBTRACT'; c.inputs[1].default_value=(.5,.5,.5); pw=N.new('ShaderNodeMath'); pw.operation='POWER'; pw.inputs[1].default_value=3; m=N.new('ShaderNodeVectorMath'); m.operation='SCALE'; k=N.new('ShaderNodeMath'); k.operation='MULTIPLY'; k.inputs[1].default_value=a
    L.new(q.outputs[0],n.inputs['Vector']); L.new(n.outputs[1] if n.outputs[1].name=='Color' else n.outputs[0],c.inputs[0]); L.new(p.outputs['Factor'],pw.inputs[0]); L.new(pw.outputs[0],k.inputs[0]); L.new(c.outputs[0],m.inputs[0]); L.new(k.outputs[0],m.inputs['Scale']); L.new(m.outputs[0],s.inputs['Offset']); L.new(i.outputs[0],s.inputs['Geometry']); L.new(s.outputs[0],u.inputs[0]); o.modifiers.new('Draught','NODES').node_group=g
