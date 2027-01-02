# Recorded human movement (CMU motion capture, free for any use) for the cast. Pose rule: every arm starts from a recording of the same
# action; only the last few centimetres are then adjusted, with collarbone, shoulder, elbow, forearm twist and wrist all inside human limits.
import numpy as np, math, os
D='/home/user/mocap/cmu/' if os.path.isdir('/home/user/mocap/cmu') else os.path.dirname(os.path.abspath(__file__))+'/../mocap/'
C=np.array([[1,0,0],[0,0,-1],[0,1,0.]])
SRC=dict(hips='Hips',spine='LowerBack',chest='Spine',chest2='Spine1',neck='Neck1',head='Head')
for s,X in (('Left','L'),('Right','R')): SRC.update({'clav.'+X:s+'Shoulder','uarm.'+X:s+'Arm','farm.'+X:s+'ForeArm','hand.'+X:s+'Hand','thigh.'+X:s+'UpLeg','shin.'+X:s+'Leg','foot.'+X:s+'Foot','toe.'+X:s+'ToeBase'})
def axrot(ax,a):
    c,s=np.cos(a),np.sin(a); R=np.zeros((len(a),3,3)); i='XYZ'.index(ax); j,k=(i+1)%3,(i+2)%3; R[:,i,i]=1; R[:,j,j]=R[:,k,k]=c; R[:,j,k]=-s; R[:,k,j]=s; return R
def arc(a,b):
    a=np.asarray(a,float); b=np.asarray(b,float); a=a/np.linalg.norm(a); b=b/np.linalg.norm(b); v=np.cross(a,b); c=a@b; K=np.array([[0,-v[2],v[1]],[v[2],0,-v[0]],[-v[1],v[0],0]]); return np.eye(3)+K+K@K/(1+c)
_b={}
def bvh(name):
    if name in _b: return _b[name]
    tok=open(D+name+'.bvh').read().split(); n=[];par=[];off=[];ch=[];i=0;st=[];cur=None
    while tok[i]!='MOTION':
        t=tok[i]
        if t in('ROOT','JOINT'): n.append(tok[i+1]);par.append(st[-1] if st else -1);cur=len(n)-1;off.append(None);ch.append([]);i+=2
        elif t=='End': i+=8
        elif t=='{': st.append(cur);i+=1
        elif t=='}': st.pop();cur=st[-1] if st else None;i+=1
        elif t=='OFFSET': off[cur]=np.array([float(x) for x in tok[i+1:i+4]]);i+=4
        elif t=='CHANNELS': k=int(tok[i+1]);ch[cur]=tok[i+2:i+2+k];i+=2+k
        else: i+=1
    nf=int(tok[i+2]); dt=float(tok[i+5]); A=np.array(tok[i+6:],float).reshape(nf,-1); R=[];P=[];p=0
    for j in range(len(n)):
        r=np.tile(np.eye(3),(nf,1,1)); t=np.zeros((nf,3))
        for c in ch[j]:
            v=A[:,p]; p+=1
            if c.endswith('position'): t[:,'XYZ'.index(c[0])]=v
            else: r=r@axrot(c[0],np.radians(v))
        if par[j]<0: R.append(r);P.append(off[j]+t)
        else: R.append(R[par[j]]@r);P.append(P[par[j]]+(R[par[j]]@off[j]))
    _b[name]=(n,par,np.array(off)@C.T,C@np.array(R)@C.T,np.array(P)@C.T*.056444,dt); return _b[name]
def _pr(R): u,_,v=np.linalg.svd(R); return u@v
def rodr(v):
    a=np.linalg.norm(v)
    if a<1e-9: return np.eye(3)
    k=v/a; K=np.array([[0,-k[2],k[1]],[k[2],0,-k[0]],[-k[1],k[0],0]]); return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
def logr(R):
    c=max(-1,min(1,(np.trace(R)-1)/2)); a=math.acos(c)
    if a<1e-7: return np.zeros(3)
    return a/(2*math.sin(a))*np.array([R[2,1]-R[1,2],R[0,2]-R[2,0],R[1,0]-R[0,1]])
def mix(A,B,w): return A@rodr(logr(A.T@B)*w)
class Body:
    """rest skeleton of one cast member, and a pose as one world rotation for each bone (in the person's own space: facing -y)"""
    def __init__(s,arm):
        s.arm=arm; B=arm.data.bones; s.n=[b.name for b in B if b.name in SRC]; s.par={b:(B[b].parent.name if B[b].parent else None) for b in s.n}; s.H={b:np.array(B[b].head_local) for b in s.n}; s.T={b:np.array(B[b].tail_local) for b in s.n}; s.M={b:np.array(B[b].matrix_local)[:3,:3] for b in s.n}; s.G={b:np.eye(3) for b in s.n}; s.root=s.H['hips'].copy()
    def d(s,b): return s.H[b]-s.H[s.par[b]] if b[:4]=='hand' else s.T[b]-s.H[b]
    def clip(s,name,t,mirror=False,bones=None,w=1.,face=0.,win=.04):
        """bones of this pose from second t of a recording, turned so the hips look along -y (plus face degrees)"""
        n,par,off,R,P,dt=bvh(name); ix={k:i for i,k in enumerate(n)}; f=int(t/dt); k=max(1,int(win/dt)); r=[_pr(R[j,max(0,f-k):f+k+1].mean(0)) for j in range(len(n))]
        fw=r[ix['Hips']]@np.array([0,-1,0]); a=math.atan2(fw[0],-fw[1]); Y=rodr(np.array([0,0,-a+math.radians(face)])); Q={}
        for b in s.n:
            j=ix[SRC[b]]; A=np.eye(3)
            if b[:4] in('uarm','farm','hand','thig','shin','foot','toe.','clav'):
                kid=next((q for q in range(len(n)) if par[q]==j and np.linalg.norm(off[q])>1e-3),None); src=off[j] if b[:4]=='hand' else np.array([0,-1,0.]) if b[:4]=='toe.' else off[kid] if kid is not None else None
                if src is not None and b[:4] not in('clav',): A=arc(s.d(b),src)
            Q[b]=Y@r[j]@A
        if mirror:
            X=np.diag([-1,1,1.]); sw=lambda b:b[:-1]+('R' if b[-1]=='L' else 'L') if b[-2:] in('.L','.R') else b; Q={b:X@Q[sw(b)]@X for b in Q}
        for b in s.n:
            if bones is None or any(b==q or b[:4]==q for q in bones): s.G[b]=mix(s.G[b],Q[b],w) if w<1 else Q[b]
        return s
    def trunk(s,yaw=0,lean=0,side=0,keep=1.):
        """adds a turn, forward lean and side bend, shared out over the spine; carries the arms along"""
        o=['hips','spine','chest','chest2','neck','head']; W=dict(hips=0,spine=.35,chest=.7,chest2=1.,neck=1.,head=1.); 
        for b in s.n:
            w=W.get(b,1. if b[:4] in('clav','uarm','farm','hand') else 0.)
            if w: s.G[b]=rodr(np.radians([lean*w,0,0]))@rodr(np.radians([0,side*w,0]))@rodr(np.radians([0,0,yaw*w]))@s.G[b]
        return s
    def ease(s,bones,w):
        """takes a share of the recorded movement away: 0 keeps the recording, 1 is the standing pose"""
        for b in bones: s.G[b]=mix(s.G[b],np.eye(3),w)
        return s
    def head(s,yaw=0,nod=0,tilt=0):
        R=rodr(np.radians([0,0,yaw]))@rodr(np.radians([nod,0,0]))@rodr(np.radians([0,tilt,0])); s.G['head']=R; s.G['neck']=mix(s.G['chest2'],rodr(np.radians([nod*.35,0,yaw*.45])),.85); return s     # the neck rises straight out of the collar whatever the back does (Rajiv: never like a turtle)
    def fk(s,G=None):
        G=G or s.G; p={}
        for b in s.n: a=s.par[b]; p[b]=s.root if a is None or a not in s.H else p[a]+G[a]@(s.H[b]-s.H[a])
        return p
    drop=.13; flare=.15
    def reach(s,side,wrist,finger=None,palm=None,wf=1.,rep=True,keepup=False):
        """the last centimetres. wrist: where the wrist joint should be (own space). Starts from the recorded arm and changes it as little as it can:
        collarbone up to 14 deg, shoulder free, elbow only bends as a hinge, forearm takes 60% of the hand's twist, wrist at most about 35 deg"""
        from scipy.optimize import least_squares
        c,u,f,h=[b+'.'+side for b in('clav','uarm','farm','hand')]; G0={b:s.G[b].copy() for b in(c,u,f,h)}; P=s.fk(); C0=P[c]; lu=np.linalg.norm(s.H[f]-s.H[u]); W=np.asarray(wrist,float)
        du=s.H[f]-s.H[u]; df=s.H[h]-s.H[f]; a0=G0[u]@du/lu; b0=G0[f]@df/np.linalg.norm(df); hinge=np.cross(a0,b0); el0=math.degrees(math.acos(np.clip(a0@b0,-1,1))); hinge=hinge/np.linalg.norm(hinge) if el0>8 else None
        if finger is not None:
            F=np.asarray(finger,float); F/=np.linalg.norm(F); Pm=np.asarray(palm,float); Pm=Pm-F*(Pm@F); Pm/=np.linalg.norm(Pm); s_=1 if side=='R' else -1; X=Pm*s_; Z=-F; Y=np.cross(Z,X); HG=np.stack([X,Y,Z],1)          # rest: fingers down, palm to the thigh
        else: HG=None
        def build(x):
            Rc=rodr(x[:3])@G0[c]; Ru=rodr(x[3:6])@rodr(x[:3]*.5)@G0[u]; ax=G0[u].T@(hinge if hinge is not None else np.array([-1.,0,0])); rel=G0[u].T@G0[f]; Rf=Ru@rodr(ax*x[6])@rel; fd=Rf@df/np.linalg.norm(df); Rf=rodr(fd*x[7])@Rf; sh=C0+Rc@(s.H[u]-s.H[c]); el=sh+Ru@du; wr=el+Rf@df; return Rc,Ru,Rf,sh,el,wr,fd
        ez0=min(C0[2],(C0+G0[c]@(s.H[u]-s.H[c])+G0[u]@du)[2]) if keepup else -9
        def cost(x):
            Rc,Ru,Rf,sh,el,wr,fd=build(x); r=list((wr-W)*400); r+=list(x[:3]*4.); r+=list(x[3:6]*1.6); lift=el[2]-max(sh[2]-s.drop,ez0); r+=[max(0,lift)*60]; out_=abs(el[0]-sh[0]); r+=[max(0,out_-s.flare)*30]; r+=[x[6]*.7,x[7]*.5]; a=Ru@du/lu; e=math.degrees(math.acos(np.clip(a@fd,-1,1))); r+=[max(0,e-140)*.5,max(0,4-e)*.5]
            if HG is not None:
                rel=Rf.T@HG; v=np.degrees(logr(rel)); axis=df/np.linalg.norm(df); tw=v@axis; bend=v-axis*tw; r+=[tw*.022*wf]; b_=np.linalg.norm(bend); r+=[b_*.018*wf,max(0,b_-32)*.25*wf,max(0,abs(tw)-45)*.2*wf]
            return r
        best=None
        for q in (np.zeros(8),np.r_[0,0,0,.4,0,0,.3,0],np.r_[0,0,0,-.4,0,0,-.3,0]):
            o=least_squares(cost,q,method='trf',bounds=(np.r_[[-.24]*3,[-3.]*5],np.r_[[.24]*3,[3.]*5]),x_scale=np.r_[.2,.2,.2,1,1,1,1,1],max_nfev=300)
            if best is None or o.cost<best.cost: best=o
        x=best.x; Rc,Ru,Rf,sh,el,wr,fd=build(x); s.G[c],s.G[u],s.G[f]=Rc,Ru,Rf; s.G[h]=HG if HG is not None else Rf@G0[f].T@G0[h]
        if rep:
            e=math.degrees(math.acos(np.clip((Ru@du/lu)@fd,-1,1))); v=np.degrees(logr(Rf.T@s.G[h])); axis=df/np.linalg.norm(df); print('ARM',s.arm.name,side,'miss mm',round(1000*np.linalg.norm(wr-W),1),'collarbone',round(float(np.degrees(np.linalg.norm(x[:3]))),1),'moved from recording',np.round(np.degrees(np.abs(x[3:7])),0),'elbow',round(e),'wrist bend',round(float(np.linalg.norm(v-axis*(v@axis)))),'twist',round(float(v@axis)))
        return s
    def apply(s,frame=None):
        import bpy; from mathutils import Matrix
        P=s.fk(); Mw={}
        for b in s.n:
            pb=s.arm.pose.bones[b]; M=np.eye(4); M[:3,:3]=s.G[b]@s.M[b]; M[:3,3]=P[b]; Mw[b]=Matrix(M.tolist()); a=s.arm.data.bones[b].parent
            R=s.arm.data.bones[b].matrix_local; pb.matrix_basis=(R.inverted()@Mw[b]) if a is None else ((Mw[a.name]@a.matrix_local.inverted()@R).inverted()@Mw[b])
            if frame is not None: pb.keyframe_insert('location',frame=frame); pb.keyframe_insert('rotation_quaternion' if pb.rotation_mode=='QUATERNION' else 'rotation_euler',frame=frame)
        bpy.context.view_layer.update(); return s
