# A thin white cotton glove on a pinching hand: straight finger bones, cloth a little loose, folds on the inside of each joint, a sewn seam down both sides of every finger,
# three stitched ridges on the back. Built as one smooth cloth surface round a hand skeleton, so the joints never swell.
from kit import *
import numpy as np, math, mathutils
from head import smin, nets
from stage import curve
def cap(P,a,b,ra,rb):
    d=b-a; L=np.linalg.norm(d); d=d/L; v=P-a; t=np.clip((v@d)/L,0,1); r=ra+(rb-ra)*t; q=v-np.multiply.outer(t*L,d); return np.sqrt((q*q).sum(-1))-r
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
FING=dict(index=((.0300,.0960,.0040),(.041,.025,.020),(.0098,.0089,.0083,.0077),3),middle=((.0100,.1010,.0060),(.046,.029,.021),(.0102,.0092,.0086,.0080),0),ring=((-.0100,.0965,.0040),(.042,.027,.021),(.0097,.0087,.0081,.0075),-2),little=((-.0285,.0870,-.0005),(.033,.020,.018),(.0088,.0079,.0074,.0070),-7))
POSE=dict(index=(50,46,20),middle=(60,50,26),ring=(68,56,30),little=(72,54,30))
def skeleton(pose=POSE,gap=.0004):
    """joints in hand space: x to the thumb, y along the hand, z out of its back; the wrist is the origin"""
    C={}
    for k,(m,L,R,sp) in FING.items():
        p=np.array(m); J=[p]; D=[]; a=0
        for l,f in zip(L,pose[k]): a+=math.radians(f); sx=math.sin(math.radians(sp))*max(0,math.cos(a)); d=np.array([sx,math.cos(a),-math.sin(a)]); d/=np.linalg.norm(d); p=p+d*l; J.append(p); D.append((d,np.array([0,-math.sin(a),-math.cos(a)])))
        C[k]=dict(J=np.array(J),D=D,R=R)
    i=C['index']; d,n=i['D'][-1]; tip=i['J'][-1]-d*.002; T=tip+n*(i['R'][-1]+.0088+gap)+np.array([.0015,0,0]); A=np.array([.0235,.0200,-.0085]); ch=T-A; dist=np.linalg.norm(ch); c=ch/dist; L=(.044,.030,.0225); B=np.array([.75,.35,-.55]); B=B-c*(B@c); B/=np.linalg.norm(B)     # the thumb: three bones in an even arc that ends on the finger's pad
    def chain(be,ph):
        p=A; J=[A]
        for q,l in enumerate(L): an=ph-be*q; p=p+(c*math.cos(an)+B*math.sin(an))*l; J.append(p)
        return np.array(J)
    lo,hi=0.,1.4
    for _ in range(50):
        m=(lo+hi)/2; J=chain(m,0); lo,hi=(m,hi) if np.linalg.norm(J[-1]-A)>dist else (lo,m)
    lo=max(lo,.21); J=chain(lo,0); e=J[-1]-A; ph=-math.atan2(e@B,e@c); J=chain(lo,ph); print('THUMB bend',round(math.degrees(lo)),'gap mm',round(1000*np.linalg.norm(J[-1]-T),2)); D=[]
    for q in range(3): d_=(J[q+1]-J[q])/L[q]; n_=(tip-J[q])*1.; n_=-B-d_*(-B@d_) if q<2 else (tip-J[-1])-d_*((tip-J[-1])@d_); D.append((d_,n_/np.linalg.norm(n_)))
    C['thumb']=dict(J=J,D=D,R=(.0125,.0112,.0098,.0088)); C['thumb']['pin']=(tip+J[-1])/2; return C,(tip+J[-1])/2
def field(P,C):
    f=None
    for k in ('index','middle','ring','little'):                    # the palm: four long bones in one cloth
        m=C[k]['J'][0]; g=cap(P,np.array([m[0]*.62,-.010,-.002]),m+np.array([0,-.002,-.0015]),.0150,C[k]['R'][0]+.0022); f=g if f is None else smin(f,g,.012)
    t=C['thumb']['J']; f=smin(f,cap(P,np.array([.012,.004,-.006]),t[1]+(t[0]-t[1])*.25,.0160,.0138),.016); f=smin(f,cap(P,np.array([-.022,.008,-.008]),np.array([-.024,.070,-.008]),.0125,.0115),.014); f=smin(f,cap(P,np.array([.0,-.050,-.002]),np.array([0,-.005,-.002]),.0285,.0265),.018)
    w0=t[1]+(t[2]-t[1])*.10; i0=C['index']['J'][0]; f=smin(f,cap(P,w0,np.array([i0[0]*.80,i0[1]*.66,-.006]),.0085,.0115),.016); f=smin(f,cap(P,(t[0]+t[1])/2,np.array([i0[0]*.45,i0[1]*.42,-.010]),.0120,.0130),.016)      # the web of skin and the ball of the thumb: only the last two bones stand free
    b0=np.array([.004,.000,-.006]); b1=np.array([i0[0]*.80,i0[1]*.60,-.006])                                                    # one sheet of skin from the thumb's long bone to the index finger's, no bar with a hole behind it
    for u_ in (.30,.48,.64,.80): f=smin(f,cap(P,t[0]+(t[1]-t[0])*u_*1.02,b0+(b1-b0)*u_,.0100,.0105),.013)
    fs=[]
    for k,c in C.items():
        g=None; J,R=c['J'],c['R']
        for q in range(3): h=cap(P,J[q],J[q+1],R[q],R[q+1]); g=h if g is None else smin(g,h,.0045)
        fs.append((k,g))
    fing=None
    for k,g in fs[:4]: fing=g if fing is None else smin(fing,g,.0016)
    f=smin(f,fing,.0085); kt=.0006+.0079*ss(.030,.058,np.linalg.norm(P-C['thumb']['pin'],axis=-1)); return smin(f,fs[4][1],kt)          # thumb and finger meet, they never grow together
def _noise(p,s): return np.array([mathutils.noise.noise(Vector((float(a),float(b),float(c)))) for a,b,c in p*s])
def build(C,h=.00105,thin=False):
    lo=np.array([-.062,-.052,-.125]); hi=np.array([.085,.205,.046]); n=np.ceil((hi-lo)/h).astype(int)+1; ax=[(lo[i]+h*np.arange(n[i])).astype(np.float32) for i in range(3)]; G=np.stack(np.meshgrid(*ax,indexing='ij'),-1); f=field(G,C).astype(np.float32); V,Q=nets(f,lo,h); gr=lambda V:np.stack([field(V+d,C)-field(V-d,C) for d in np.eye(3)*.0006],1)
    for _ in range(2): g=gr(V)/.0012; V=V-np.clip(field(V,C),-h,h)[:,None]*g/np.maximum((g*g).sum(1),.25)[:,None]*.9
    # which bone each point belongs to, for the cloth's run and its folds
    best=np.full(len(V),9.); uv=np.stack([V[:,0],V[:,1]],1); disp=np.zeros(len(V)); nz=_noise(V,90.); nf=_noise(V*np.array([1,.45,1]),260.); off=0
    for k,c in C.items():
        J,D,R=c['J'],c['D'],c['R']; s0=0; off+=.11
        for q in range(3):
            a,b=J[q],J[q+1]; d,nr=D[q]; L=np.linalg.norm(b-a); v=V-a; t=v@d; g=cap(V,a,b,R[q],R[q+1]); e=np.cross(d,nr); r=v-t[:,None]*d; an=np.arctan2(r@e,r@nr); m=(g<best)&(t>(-.002 if q==0 else -.02)); best=np.where(m,g,best); uv[m]=np.stack([off+an[m]*.0092,s0+t[m]],1); s0+=L
        near=np.minimum.reduce([cap(V,J[q],J[q+1],R[q],R[q+1]) for q in range(3)])<.0022
        for q in range(0,3):                                         # folds: cloth gathers inside a bent joint and is pulled smooth over its back
            d1,n1=D[q]; d0=D[q-1][0] if q else np.array([0,1.,0]) if k!='thumb' else d1; n0=D[q-1][1] if q else np.array([0,0,-1.]); d=d0+d1; d/=np.linalg.norm(d); pn=n0+n1; pn=pn-d*(pn@d); pn/=np.linalg.norm(pn); bend=math.degrees(math.acos(np.clip(d0@d1,-1,1))); e=np.cross(d,pn); v=V-J[q]; s=v@d; rr=v-s[:,None]*d; rl=np.linalg.norm(rr,axis=1)+1e-9; cp=(rr@pn)/rl; side=1-np.abs(cp); w=np.exp(-(s/.0105)**2)*near*min(1,bend/40)
            ph=(s*(1+.35*side)+.0016*nz+.0010*np.sin((rr@e)*520))/.0046; fold=(1-np.abs(np.sin(math.pi*ph)))**1.6; disp+=w*ss(-.35,.55,cp)*(.00125*fold-.00045); disp+=w*ss(.1,-.7,cp)*.00022*np.sin(2*math.pi*s/.0060+nz*3)
        disp+=near*.00062*np.maximum(0,_noise(np.stack([uv[:,0]*330,uv[:,1]*85,np.full(len(V),off*9)],1),1.))**1.0      # long slack creases down the finger
    tj=C['thumb']['J']; web=(C['index']['J'][0]+tj[1])/2; dw=V-web; rw=np.linalg.norm(dw,axis=1); an=np.arctan2(dw[:,1]-dw[:,0],-dw[:,2]+.001); disp+=np.exp(-(rw/.022)**2)*.00080*(1-np.abs(np.sin(an*5.5+nz*1.6)))**2          # pull folds fan out of the web of the thumb
    if thin:                                                         # nitrile: a skin of a tenth of a millimetre; it follows the hand and only creases finely
        n2=_noise(V*np.array([1,1,1]),140.); n3=_noise(V*np.array([.5,1.6,.5]),420.); disp=disp*.34+.00010*np.maximum(0,1-np.abs(n2)*7)*np.exp(-np.minimum(1,(np.abs(V[:,1]-.075)/.05)**2))
    back=(V[:,1]>.02)&(V[:,1]<.10)&(best>.0); disp+=back*(.00050*nz+.00035*nf)*(.05 if thin else 1); N=gr(V); N/=np.linalg.norm(N,axis=1)[:,None]+1e-9; V=V+N*(disp+.0003)[:,None]
    E=np.vstack([Q[:,[0,1]],Q[:,[1,2]],Q[:,[2,3]],Q[:,[3,0]]]); dg=np.bincount(E.ravel(),minlength=len(V))[:,None]
    for lam in (.45,-.47): A=np.zeros_like(V); np.add.at(A,E[:,0],V[E[:,1]]); np.add.at(A,E[:,1],V[E[:,0]]); V=V+lam*(A/np.maximum(dg,1)-V)
    Q=Q[V[Q][:,:,1].min(1)>-.020]; return V,Q,uv                       # the glove ends just inside the sleeve
def knit():
    m=flat('GloveKnit',(.56,.545,.50),.96,bump=0,spec=.10); N=m.node_tree.nodes; L=m.node_tree.links; b=N['Principled BSDF']; u=N.new('ShaderNodeUVMap'); u.uv_map='UVMap'; s=N.new('ShaderNodeSeparateXYZ'); L.new(u.outputs[0],s.inputs[0])
    def M(op,a,b_=None,c=None):
        q=N.new('ShaderNodeMath'); q.operation=op
        for i,x in enumerate((a,b_,c)):
            if x is None: continue
            if isinstance(x,(int,float)): q.inputs[i].default_value=x
            else: L.new(x,q.inputs[i])
        return q.outputs[0]
    w=M('ABSOLUTE',M('SINE',M('MULTIPLY',s.outputs[0],math.pi/.00062))); r=M('ABSOLUTE',M('SINE',M('MULTIPLY_ADD',s.outputs[1],math.pi/.00050,M('MULTIPLY',w,.9)))); hgt=M('MULTIPLY_ADD',r,.45,w); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.8; bp.inputs['Distance'].default_value=.00014; at=N.new('ShaderNodeVertexColor'); at.layer_name='knit'; L.new(M('MULTIPLY',hgt,at.outputs[0]),bp.inputs['Height'])
    t=N.new('ShaderNodeTexCoord'); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=2600; n.inputs['Detail'].default_value=3; L.new(t.outputs['Object'],n.inputs['Vector']); b2=N.new('ShaderNodeBump'); b2.inputs['Strength'].default_value=.5; b2.inputs['Distance'].default_value=.00014; L.new(n.outputs[0],b2.inputs['Height']); L.new(bp.outputs[0],b2.inputs['Normal']); L.new(b2.outputs[0],b.inputs['Normal'])
    g=N.new('ShaderNodeTexNoise'); g.inputs['Scale'].default_value=45; g.inputs['Detail'].default_value=5; L.new(t.outputs['Object'],g.inputs['Vector']); c=N.new('ShaderNodeValToRGB'); c.color_ramp.elements[0].position=.30; c.color_ramp.elements[0].color=(.42,.40,.35,1); c.color_ramp.elements[1].position=.62; c.color_ramp.elements[1].color=(.58,.565,.52,1); L.new(g.outputs[0],c.inputs[0]); L.new(c.outputs[0],b.inputs['Base Color']); b.inputs['Sheen Weight'].default_value=.25; b.inputs['Sheen Roughness'].default_value=.5; return m
def gauntlet(bm,W,F,arm):
    """a rubber glove runs on over the wrist and up under the sleeve, turning with the forearm"""
    ed=[e for e in bm.edges if len(e.link_faces)==1 and all((v.co-W).dot(F)<-.012 for v in e.verts)]; uvl=bm.loops.layers.uv.active
    for k in range(7):
        r=__import__('bmesh').ops.extrude_edge_only(bm,edges=ed); vs=[g for g in r['geom'] if g.__class__.__name__=='BMVert']; ed=[g for g in r['geom'] if g.__class__.__name__=='BMEdge' and len(g.link_faces)==1]; c=sum((v.co for v in vs),Vector())/len(vs); t=min(1,(k+1)/4); d=(-F).lerp(arm,t).normalized(); L_=sorted((v.co-c).length for v in vs)[len(vs)//2]
        for v in vs:
            x=v.co-c; x=x-d*x.dot(d); ax=W+arm*max(0,(c+d*.012-W).dot(arm)); v.co=(c+d*.012).lerp(ax,.45)+x.normalized()*(x.length*.6+.4*min(.025,L_))
    for f in bm.faces: f.smooth=True
def put(side,wrist,finger,palm,root,pose=POSE,mat=None,gap=.0004,arm=None):
    """the glove as a mesh under `root` (an empty at the world's origin); returns where thumb and finger meet, in world space"""
    from mathutils.bvhtree import BVHTree
    C,pin=skeleton(pose,gap); V,Q,uv=build(C,thin=mat is not None); F=Vector(finger).normalized(); Pn=Vector(palm); Pn=(Pn-F*Pn.dot(F)).normalized(); T=F.cross(Pn)*(1 if side=='R' else -1); M=np.array([T,F,-Pn]).T; W=np.array(wrist); w=lambda X:np.asarray(X)@M.T+W
    Qs=Q if side=='R' else Q[:,::-1]; me=bpy.data.meshes.new('Cotton glove'); X=w(V); me.from_pydata([tuple(p) for p in X],[],[tuple(int(i) for i in q) for q in Qs]); me.polygons.foreach_set('use_smooth',[True]*len(Qs)); li=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',li); u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',uv[li].ravel())
    E=np.vstack([Q[:,[0,1]],Q[:,[1,2]],Q[:,[2,3]],Q[:,[3,0]]]); ju=np.linalg.norm(uv[E[:,0]]-uv[E[:,1]],axis=1)>.0032; kn=np.ones(len(V)); kn[E[ju].ravel()]=0
    for _ in range(3): q_=kn.copy(); np.minimum.at(q_,E[:,0],kn[E[:,1]]+.33); np.minimum.at(q_,E[:,1],kn[E[:,0]]+.33); kn=q_
    ca=me.color_attributes.new('knit','FLOAT_COLOR','POINT'); ca.data.foreach_set('color',np.repeat(kn[:,None],4,1).ravel().astype(np.float32)); mt=mat or knit(); me.materials.append(mt); import bmesh; bm=bmesh.new(); bm.from_mesh(me); (mat is not None and arm is not None) and gauntlet(bm,Vector(W),Vector(F),Vector(arm).normalized()); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); o=link(bpy.data.objects.new('Cotton glove',me)); o.parent=root
    bv=BVHTree.FromPolygons([tuple(p) for p in V],[tuple(int(i) for i in q) for q in Q]); ms=flat('GloveSeamK',(.58,.565,.52),.96,bump=.5,nscale=1500,spec=.08)
    if mat: return Vector(w(pin))                                  # a thin rubber glove has the folds but no seams
    def line(P_,r):
        P_=np.array(P_); gp=np.where(np.linalg.norm(np.diff(P_,axis=0),axis=1)>.0055)[0]
        if len(gp):                                                # never bridge a gap: the seam goes on where the cloth does
            for q in np.split(P_,gp+1):
                if len(q)>4: line(q,r)
            return
        for _ in range(2): P_[1:-1]=(P_[:-2]+2*P_[1:-1]+P_[2:])/4
        q=curve([tuple(p) for p in w(P_)],r,ms,'Glove seam',poly=True); q.parent=root
    for k,c in C.items():                                            # one seam down each side of every finger, meeting over the tip
        J,D,R=c['J'],c['D'],c['R']; path=[]
        for q in range(3):
            for t in np.linspace(0,1,14)[(5 if q==0 else 1):]: path.append((J[q]+(J[q+1]-J[q])*t,q))
        def sidepts(sg):
            out=[]
            for p,q in path:
                e=np.cross(D[q][0],D[q][1])*sg; e=e-D[q][1]*.22; hit,nr,_,_=bv.ray_cast(Vector(p+e/np.linalg.norm(e)*.030),Vector(-e/np.linalg.norm(e)),.03)
                if hit is not None and (Vector(p)-hit).length<.0175: out.append(np.array(hit)+np.array(nr)*(-.00008 if nr.dot(Vector(e))>0 else .00008))
            return out
        a=sidepts(1); b=sidepts(-1); d,nr=D[2]; tip=[]; e=np.cross(d,nr)
        for an in np.linspace(75,-75,13):
            v=d*math.cos(math.radians(an))+e*math.sin(math.radians(an))-nr*.16; v/=np.linalg.norm(v); hit,_,_,_=bv.ray_cast(Vector(J[3]+v*.03),Vector(-v),.03)
            if hit is not None: tip.append(np.array(hit)-v*.00008)
        line(a+tip+b[::-1],.00046)
    for x0,x1 in ((.0215,.0125),(.0005,.0002),(-.0190,-.0115)):        # the three raised points on the back
        P_=[]
        for t in np.linspace(0,1,24):
            hit,nr,_,_=bv.ray_cast(Vector((x0+(x1-x0)*t,.088-.060*t,.05)),Vector((0,0,-1)))
            if hit is not None: P_.append(np.array(hit)+np.array([0,0,.0002]))
        line(P_,.00055)
    return Vector(w(pin))
def hold(at,along,across,pose,gap):
    """where the hand must be so that the index finger's tip runs along one direction and presses across another: wrist, finger and palm directions"""
    C,pin=skeleton(pose,gap); d,n=C['index']['D'][-1]; n=C['thumb']['J'][-1]-C['index']['J'][-1]; n=n-d*(n@d); n/=np.linalg.norm(n); a=np.array(Vector(along).normalized()); b=np.array(across,float); b=b-a*(b@a); b/=np.linalg.norm(b); M=np.array([a,b,np.cross(a,b)]).T@np.array([d,n,np.cross(d,n)]); return tuple(np.array(at)-M@pin),tuple(M[:,1]),tuple(-M[:,2])
