"""Wrap the right hand's fingers round a cylinder (the receiver handle), in the shared rest mesh, before rigging."""
import numpy as np, math
import mannequin as MQ
def _rot(P,c,axis,ang): return MQ._rot(P,c,axis,ang)
def handle_rest(along_f=0.72, n_off=0.36, tilt=18):
    """returns (C, axis, n) in MH rest units (decimetres): handle centre on the palm side, axis across the palm"""
    J=MQ._J; s='r'
    jt=lambda f,j: J[f'{s}-finger-{f}-{j}']
    hand=J[f'{s}-hand']
    across=jt(2,1)-jt(5,1); along=jt(3,1)-hand
    n=np.cross(across,along); n/=np.linalg.norm(n)
    if np.dot(jt(1,4)-hand,n)<0: n=-n
    a=along/np.linalg.norm(along); c=across-a*np.dot(across,a); c/=np.linalg.norm(c)
    t=math.radians(tilt); axis=c*math.cos(t)+a*math.sin(t)
    C=hand+along*along_f+n*n_off
    return C,axis,n
def _dist_axis(P,C,axis):
    v=P-C; return np.linalg.norm(v-np.outer(v@axis,axis),axis=1)
def wrap(C,axis,r=0.17,thick=0.085,step=2.0,maxang=(85,100,80)):
    s='r'; J=MQ._J; V=MQ._V
    jt=lambda f,j: J[f'{s}-finger-{f}-{j}'].copy()
    hand=J[f'{s}-hand']; elbow=J[f'{s}-elbow']
    across=J['r-finger-2-1']-J['r-finger-5-1']; along=J['r-finger-3-1']-hand
    n=np.cross(across,along); n/=np.linalg.norm(n)
    if np.dot(J['r-finger-1-4']-hand,n)<0: n=-n
    near=np.where(np.linalg.norm(V-hand,axis=1)<2.6)[0]; P=V[near].copy()
    segs=[('arm',0,elbow,hand)]+[('palm',f,hand,J[f'{s}-finger-{f}-1']) for f in range(1,6)]
    segs+=[(f,j,J[f'{s}-finger-{f}-{j}'],J[f'{s}-finger-{f}-{j+1}']) for f in range(1,6) for j in (1,2,3)]
    D=[]
    for _,_,a,b in segs:
        ab=b-a; t=np.clip(((P-a)@ab)/(ab@ab),0,1); D.append(np.linalg.norm(P-(a+t[:,None]*ab),axis=1))
    best=np.array(D).argmin(0)
    report={}
    for f in range(2,6):
        pts=[jt(f,j) for j in (1,2,3,4)]
        fd=pts[3]-pts[0]; ax=np.cross(fd,n); ax/=np.linalg.norm(ax)
        tip=_rot(pts[3][None],pts[0],ax,0.3)[0]
        if np.dot(tip-pts[3],n)<0: ax=-ax
        ids=[k for k,sg in enumerate(segs) if sg[0]==f]; sel=np.isin(best,ids)
        Q=P[sel]; segj=np.array([segs[b][1] for b in best[sel]])
        angs=[]
        for j in (1,2,3):
            piv=pts[j-1].copy(); tot=0.0
            while tot<maxang[j-1]:
                # test the midpoint and end of the next segment(s)
                test=np.array([ (pts[j-1]+pts[j])/2, pts[j] ] + ([pts[j+1]] if j<3 else []))
                if (_dist_axis(test,C,axis)<=r+thick*0.5).any(): break
                ang=math.radians(step); tot+=step
                for k in range(j,4): pts[k]=_rot(pts[k][None],piv,ax,ang)[0]
                m=segj>=j
                if m.any(): Q[m]=_rot(Q[m],piv,ax,ang)
            angs.append(tot)
        P[sel]=Q; report[f]=angs
    # thumb: wrap over the top of the handle
    ids=[k for k,sg in enumerate(segs) if sg[0]==1]; sel=np.isin(best,ids); Q=P[sel]; segj=np.array([segs[b][1] for b in best[sel]])
    pts=[jt(1,j) for j in (1,2,3,4)]
    tgt=C+axis*0.0
    for j,lim in ((1,35),(2,35),(3,30)):
        piv=pts[j-1].copy(); axj=np.cross(pts[3]-piv,tgt-piv)
        if np.linalg.norm(axj)<1e-6: continue
        axj/=np.linalg.norm(axj); tot=0
        while tot<lim:
            if (_dist_axis(np.array([pts[j],pts[3]]),C,axis)<=r+thick*0.55).any(): break
            ang=math.radians(2); tot+=2
            for k in range(j,4): pts[k]=_rot(pts[k][None],piv,axj,ang)[0]
            m=segj>=j
            if m.any(): Q[m]=_rot(Q[m],piv,axj,ang)
    P[sel]=Q
    V[near]=P
    return report
