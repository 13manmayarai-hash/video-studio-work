# The cast file's own head, with only the face's surface evened out (Rajiv, Jan 1: "Face has some uneven areas").
# Skull, ears, jaw line, chin, neck stay. Inside the face: the surface that bends least (bi-Laplacian), held at its rim.
import numpy as np, math, os
def sm(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def solve(V,F,hold=.15,rounds=2,mid=3e-4,rim=1e-3):
    """V in metres with z up and the face towards -y; F triangles"""
    n=len(V); top=V[:,2].max(); hd=V[:,2]>top-.20; cx=0.; cy=(V[hd,1].min()+V[hd,1].max())/2; d=top-V[:,2]; x=np.abs(V[:,0]-cx)
    # chin height: lowest front point
    fr=np.abs(V[:,0])<.006; front=V[:,1].min(); ch=d[fr&(V[:,1]<front+.012)&(d<.26)].max()
    N=np.zeros_like(V); fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); [np.add.at(N,F[:,k],fn) for k in range(3)]; N/=np.linalg.norm(N,axis=1)[:,None]+1e-12
    side=sm(.022,.050,cy-V[:,1])                              # 0 at the ears, 1 on the front of the cheeks
    w=side*sm(.030,.070,d)*sm(ch-.002,ch-.022,d)              # 1 inside the face, 0 on skull, jaw rim and chin
    w*=sm(.52,.30,N[:,2]*-1)                                 # never the underside of the jaw
    T=V.copy(); mb=np.abs(V[:,0])<.0035; q=np.where(mb&(d<ch)&(V[:,1]<cy))[0]; q=q[d[q].argsort()]; P=[]                        # his own profile, forehead to chin; only the shallow hollow of brow and mouth is bridged
    for i in q:
        while len(P)>1 and (d[P[-1]]-d[P[-2]])*(V[i,1]-V[P[-2],1])-(V[P[-1],1]-V[P[-2],1])*(d[i]-d[P[-2]])<=0: P.pop()
        P.append(i)
    g=np.linspace(0,ch,400); hy=np.interp(g,d[P],V[P,1]); k_=np.exp(-.5*((g[:,None]-g[None])/.014)**2); u=(g[:,None]-g[None]); S0,S1,S2=(k_*u**0).sum(1),(k_*u).sum(1),(k_*u*u).sum(1); hs=((k_*(S2[:,None]-S1[:,None]*u))@hy)/(S0*S2-S1*S1)         # the bridged profile, run through a soft spline so that it has no corner
    f_=sm(.045,.075,g)*sm(ch-.004,ch-.030,g); hy=hy+(hs-hy)*f_; off=np.interp(d,g,hy)-np.interp(d,d[q],V[q,1]); T[:,1]+=off*np.exp(-(x/.030)**2)*(w>0)
    pin=np.exp(-(x/.007)**2)*mid+sm(.80,.97,np.abs(N[:,0]))*rim
    A=V.copy(); 
    for _ in range(rounds):
        W=np.zeros((n,n)); M=np.zeros(n)
        for a,b,c in ((0,1,2),(1,2,0),(2,0,1)):
            i,j,k=F[:,a],F[:,b],F[:,c]; u,v=A[i]-A[k],A[j]-A[k]; cr=np.linalg.norm(np.cross(u,v),axis=1)+1e-12; cot=np.clip((u*v).sum(1)/cr,.05,6.)/2; np.add.at(W,(i,j),cot); np.add.at(W,(j,i),cot); np.add.at(M,i,cr/6); np.add.at(M,j,cr/6); np.add.at(M,k,cr/6)
        L=np.diag(W.sum(1))-W; L=L/np.maximum(M,1e-9)[:,None]; K=L.T@(M[:,None]*L)
        s=np.median(np.diag(K)); D=np.where(w<.003,1e5,(1-w)**8*2.+hold*2e-5/np.maximum(w,.05)+pin*(w>.003))*s
        R=D[:,None]*T; A=np.linalg.solve(K+np.diag(D),R)
    return shape(A,ch,cy),w
def shape(A,ch,cy,chin=.045,back=.0050,under=.0075):
    """as in the December pictures: cheeks run in to a small chin, and the jaw has an edge with the neck set back under it. Every step is one smooth curve, so nothing uneven comes in"""
    A=A.copy(); d=A[:,2].max()-A[:,2]; x,y=A[:,0].copy(),A[:,1].copy(); t=sm(.100,ch-.004,d)*sm(ch+.040,ch+.012,d)*sm(cy-.030,cy-.085,y)
    A[:,0]=x*(1-chin*t); A[:,1]=y+back*t*np.clip(np.abs(x)/.040,0,1.3)**2
    f=np.clip((cy-.008-y)/(cy-.008+.060),0,1); jaw=.172+(ch+.003-.172)*f**.85; s_=d-jaw; b=sm(.000,.013,s_)*sm(.085,.030,s_)*sm(cy+.012,cy-.012,y)*sm(-.064,-.040,y); r=np.hypot(A[:,0],A[:,1]-.055)+1e-9; q=np.minimum(r,np.maximum(r-under*b,.030))/r
    A[:,0]*=q; A[:,1]=.055+(A[:,1]-.055)*q; return A
def even(o,**k):
    me=o.data.copy(); o.data=me; me.calc_loop_triangles(); n=len(me.vertices); V=np.empty(n*3); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); F=np.empty(len(me.loop_triangles)*3,int); me.loop_triangles.foreach_get('vertices',F); F=F.reshape(-1,3)
    M=np.array(o.matrix_basis); W=V@M[:3,:3].T+M[:3,3]; A,w=solve(W,F,**k); mv=np.linalg.norm(A-W,axis=1); V=(A-M[:3,3])@np.linalg.inv(M[:3,:3]).T; me.vertices.foreach_set('co',V.ravel()); me.update(); print('EVEN',o.name,'moved most mm',round(mv.max()*1000,2),'outside the face',round(mv[w<.003].max()*1000,3)); return o
def rigid(o,d_front=.234,d_back=.160,blend=.035,ease=False):
    """the December weights mix neck into the face here and there, so a turned head came out longer and lumpy: everything above the jaw line follows the head bone alone"""
    me=o.data; n=len(me.vertices); V=np.empty(n*3); me.vertices.foreach_get('co',V); V=V.reshape(-1,3); M=np.array(o.matrix_basis); W=V@M[:3,:3].T+M[:3,3]; d=W[:,2].max()-W[:,2]; f=np.clip((W[:,1]+.06)/.15,0,1); k=sm(blend,0,d-(d_front+(d_back-d_front)*f)); h=o.vertex_groups['head']; G=o.vertex_groups; c=0
    for i in np.where(k>0)[0]:
        gs=[(g.group,g.weight) for g in me.vertices[i].groups]; t=sum(w for _,w in gs) or 1; old=dict(gs).get(h.index,0)/t; c=max(c,k[i]*(1-old))
        for g,w in gs:
            if g!=h.index: G[g].add([int(i)],float(w/t*(1-k[i])),'REPLACE')
        h.add([int(i)],float(k[i]+(1-k[i])*old),'REPLACE')
    if ease:                                                         # under the jaw the throat stays one soft hollow when the head nods, no dent
        dj=d-(d_front+(d_back-d_front)*f); w=sm(-.004,.012,dj)*(1-sm(.055,.080,dj)); g=G.new(name='throat'); [g.add([int(i)],float(w[i]),'REPLACE') for i in np.where(w>.01)[0]]; m=o.modifiers.new('throat','SMOOTH'); m.factor=.5; m.iterations=7; m.vertex_group='throat'; i=[q.type for q in o.modifiers].index('ARMATURE') if any(q.type=='ARMATURE' for q in o.modifiers) else -1; o.modifiers.move(len(o.modifiers)-1,i+1)
    print('RIGID',o.name,int((k>=1).sum()),'points, most neck taken out',round(float(c),2)); return o
