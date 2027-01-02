# Natural hands: the scanned hand is one rigid mesh with spread fingers. Here each finger is found and bent at its own three joints.
import numpy as np, math
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
_c={}
def _parts(V,E,key):
    if key in _c: return _c[key]
    lo,hi=V.min(0),V.max(0); H=hi[2]-lo[2]
    def comp(mask):
        k=mask[E[:,0]]&mask[E[:,1]]; e=E[k]; n=len(V); g=coo_matrix((np.ones(len(e)),(e[:,0],e[:,1])),(n,n)); _,l=connected_components(g,False); l=np.where(mask,l,-1); u,c=np.unique(l[l>=0],return_counts=True); return l,u[c>25]
    ty=int(np.argmin(V[:,1])); th=None
    for z in np.linspace(hi[2]-.30*H,lo[2]+.35*H,40):                                          # the thumb: first level where it is on its own
        l,u=comp(V[:,2]<z); m=l==l[ty] if l[ty]>=0 else None
        if m is not None and 40<m.sum()<len(V)*.28: th=(m,z); break
    F=None
    for z in np.linspace(hi[2]-.40*H,lo[2]+.20*H,50):
        l,u=comp((V[:,2]<z)&(~th[0] if th else True))
        if len(u)>=4: F=[(l==a,z) for a in u]; break
    F=sorted(F,key=lambda f:V[f[0],1].mean()); _c[key]=(th,F); return _c[key]
def _rot(V,w,J,ax,ang):
    """turn points about the axis ax through J by ang*w each"""
    a=np.radians(ang)*w; d=V-J; c,s=np.cos(a)[:,None],np.sin(a)[:,None]; k=ax/np.linalg.norm(ax); return J+d*c+np.cross(k,d)*s+(d@k)[:,None]*k*(1-c)
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def bend(o,curl=38,close=.7,thumb=16,uneven=.18,fan=None,each=None,opp=None,last=0.,flat=None):
    """curl: total degrees at the tips towards the palm (0 as scanned, 30 to 60 relaxed, 120 holding, 200 fist). close: 0 keeps the spread, 1 brings the fingers together. thumb: degrees it folds in"""
    me=o.data
    if me.users>1: me=o.data=me.copy()
    n=len(me.vertices)
    if 'rest0' in o: V=np.array(o['rest0']).reshape(-1,3)
    else: V=np.empty(n*3); me.vertices.foreach_get('co',V); o['rest0']=V.tolist(); V=V.reshape(-1,3)
    E=np.empty(len(me.edges)*2,int); me.edges.foreach_get('vertices',E); E=E.reshape(-1,2); lo,hi=V.min(0),V.max(0); H=hi[2]-lo[2]; q=H/.205; side=1 if (lo[0]+hi[0])<0 else -1
    th,F=_parts(V,E,o.name+str(n)); V0=V.copy(); V=V.copy(); mid=np.mean([V0[m,1].mean() for m,_ in F])
    for i,(m,zs) in enumerate(F):
        P=V0[m]; zt=P[:,2].min(); cen=lambda z: P[np.abs(P[:,2]-z)<.004*q].mean(0); L=zs-zt; J1=cen(zs-.004*q)+np.array([0,0,.012*q]); J2=cen(zs-L*.38); J3=cen(zs-L*.70); tip=cen(zt+.006*q); J3=J3 if (J2-J3)[2]>.004 else J2-np.array([0,0,.012*q])
        U=m|((V0[:,2]<zs+.022*q)&(V0[:,2]>=zs)&(np.abs(V0[:,1]-J1[1])<.012*q)&~(th[0] if th else m)); idx=np.where(U)[0]; W=V0[idx].copy(); inner=m[idx]; ax=np.array([0,1.,0]); k=1+uneven*math.sin(i*2.1+.6); A=curl*k if each is None else each[min(i,len(each)-1)]
        # first the finger closes up to its neighbours, then it bends about its own axis (across the finger, in the plane of the palm), so the tip goes to the palm and never sideways
        c=-(V0[m,1].mean()-mid)*close; ang=math.degrees(math.atan2(c*.95,L+.01)); X=np.array([1.,0,0]); s=(V0[idx]-J1)@((J2-J1)/np.linalg.norm(J2-J1)); W=_rot(W,sm(-.010*q,.012*q,s),J1,X,ang); O=W.copy(); J2_,J3_,tp=[_rot(p[None],np.ones(1),J1,X,ang)[0] for p in (J2,J3,tip)]; d0=tp-J1; d0[0]=0; d0/=np.linalg.norm(d0); ax=np.array([0,-d0[2],d0[1]])
        if abs(A)>35:                                                               # a closing finger also leans in: its tip ends just inside its own knuckle, not outside the hand
            aim=J1[1]+(mid-J1[1])*.22; best=(9,0.)
            for be in np.linspace(-.6,.6,49):
                b_=ax+be*d0; b_/=np.linalg.norm(b_); p=tp[None]
                for J,part in ((J3_,.27),(J2_,.40),(J1,.33)): p=_rot(p,np.ones(1),J,b_,-side*A*part)
                e=abs(p[0,1]-aim)+.004*q*abs(be)
                if e<best[0]: best=(e,be)
            ax=ax+best[1]*min(1.,(abs(A)-35)/40)*d0; ax/=np.linalg.norm(ax)
        PT=(.27,.40,.33)
        if flat is not None:                                                        # a hand lying on a table: how far each finger bone slopes down from the line of the hand, whatever the scan's own curl
            sl=[math.degrees(math.atan2(side*(b-a_)[0],-(b-a_)[2])) for a_,b in ((J1,J2_),(J2_,J3_),(J3_,tp))]; t_=[x+(2.5*math.sin(i*2.1+.6) if j else 0) for j,x in enumerate(flat)]; d_=[t_[0]-sl[0],(t_[1]-t_[0])-(sl[1]-sl[0]),(t_[2]-t_[1])-(sl[2]-sl[1])]; A=1.; PT=(d_[2],d_[1],d_[0])
        for (J,nxt,_p,r),part in zip(((J3_,tp,0,.006),(J2_,J3_,0,.007),(J1,J2_,0,.012)),PT):
            d=(nxt-J); d/=np.linalg.norm(d); s=(O-J)@d; w=sm(-r*q,r*q,s)*(inner|(J is J1)); W=_rot(W,w,J,ax,-side*A*part)
        V[idx]=W
    if th:
        m,zs=th; P=V0[m]; tip=P[np.argmin(P[:,1])]; root=P[P[:,2]>zs-.006*q].mean(0); d=tip-root; d/=np.linalg.norm(d); J=root-d*.012*q; s=(V0-J)@d; near=np.linalg.norm(np.cross(V0-J,d),axis=1); w=sm(-.008*q,.022*q,s)*np.where(m,1,sm(.034*q,.016*q,near)); W=_rot(V,w,J,np.array([1.,0,0]),thumb); W=_rot(W,w,J,np.array([0,0,1.]),side*(thumb*.9 if opp is None else opp)); V=W
        if last:                                                                     # the thumb's end joint bends towards the fingers
            Pm=V[m]; tp=Pm[np.argsort((P-J)@d)[-20:]].mean(0); r_=Pm[np.argsort((P-J)@d)[:20]].mean(0); dd=tp-r_; dd/=np.linalg.norm(dd); J_=r_+(tp-r_)*.52; ax_=np.cross(dd,np.array([side*1.,0,0])); ax_/=np.linalg.norm(ax_); s_=(V-J_)@dd; V=_rot(V,sm(-.006*q,.006*q,s_)*m,J_,ax_,last)
    me.vertices.foreach_set('co',V.ravel()); me.update()
def hands(arm,L=None,R=None):
    """arm: actor; L,R: dict of bend() arguments"""
    for o in arm.children_recursive:
        if o.type!='MESH': continue
        n=o.name.lower()
        if 'hand' in n and 'and neck' not in n:
            l='left' in n or n.split('.')[0].endswith(' l'); k=L if l else R
            if k is not None: pinch(o,k['pinch'],rest=k.get('rest',(70,88,100))) if 'pinch' in k else bend(o,**k)

def pads(o):
    """the finger pads of thumb and first finger, in the mesh's own space"""
    n=len(o.data.vertices); V=np.empty(n*3); o.data.vertices.foreach_get('co',V); V=V.reshape(-1,3); R=np.array(o['rest0']).reshape(-1,3); E=np.empty(len(o.data.edges)*2,int); o.data.edges.foreach_get('vertices',E); key=next(k for k in _c if k.startswith(o.name)); th,F=_parts(R,E.reshape(-1,2),key); H=np.ptp(R[:,2]); q=H/.205; t=np.where(th[0])[0]; t=t[np.argsort(R[t,1])[:60]]; f=np.where(F[0][0])[0]; f=f[np.argsort(R[f,2])[:60]]; return V[t].mean(0),V[f].mean(0),q
def pinch(o,gap=.012,rest=(78,92,104),verbose=False):
    """thumb and first finger close on something thin; the other fingers fold behind it. gap: between the middles of the two finger ends"""
    from scipy.optimize import minimize
    def f(x):
        bend(o,each=(x[0]*60,)+rest,close=.75,thumb=x[1]*30,opp=x[2]*40,last=x[3]*20); a,b,q=pads(o); return ((np.linalg.norm(a-b)-gap*q)/q*1000)**2*.05+.6*(x[0]-1)**2+.5*(x[1]-.8)**2+.4*(x[2]-1)**2+.4*(x[3]-1)**2
    r=minimize(f,[1.1,.8,1.,1.],method='Nelder-Mead',options=dict(maxiter=70,xatol=.01,fatol=.02)); f(r.x); a,b,q=pads(o); print('PINCHPOSE',np.round(r.x*[60,30,40,20]),'gap mm',round(1000*np.linalg.norm(a-b)/q,1)); return (a+b)/2
