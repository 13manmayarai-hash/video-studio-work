"""Pose the Sketchfab 'Hand Rig' right hand (CreativeMachine, CC BY 4.0) round a receiver handle.
Uses the hand's own vertex groups and bone joints; writes a posed mesh in hand units + handle frame."""
import numpy as np, math, json, sys
D=np.load('/home/user/call/assets/handrig_R001.npz',allow_pickle=True)
V=D['V'].copy(); W=D['W']; names=list(D['names'])
G={n:i for i,n in enumerate(names)}
J=json.load(open('/home/user/call/assets/handrig_joints.json'))
P=lambda k: np.array(J[k])
def rot(Q,c,ax,ang):
    k=ax/np.linalg.norm(ax); p=Q-c; ca,sa=math.cos(ang),math.sin(ang)
    return c+p*ca+np.cross(k,p)*sa+np.outer(p@k,k)*(1-ca)
CH={'index':['Bone.012','Bone','Bone.001','Bone.002'],'middle':['Bone.013','Bone.003','Bone.004','Bone.005'],
    'ring':['Bone.014','Bone.006','Bone.007','Bone.008'],'pinky':['Bone.015','Bone.009','Bone.010','Bone.011'],'thumb':['Bone.021','Bone.017','Bone.018','Bone.019']}
wrist=P('Bone.016_h'); mMCP=P('Bone.003_h'); iMCP=P('Bone_h'); pMCP=P('Bone.009_h')
along=mMCP-wrist; L=np.linalg.norm(along); a=along/L
across=iMCP-pMCP; c=across-a*(across@a); c/=np.linalg.norm(c)
n=np.cross(c,a); n/=np.linalg.norm(n)
tip=P('Bone.005_t')
if (tip-mMCP)@n<0: n=-n
palm=V[W[:,G['Bone.016']]>0.5]
off=((palm-wrist)@n)
s_p=np.percentile(off,97)
def build(along_f=0.74, tilt=15, r=0.08, thick=0.062, step=2.0):
    Vp=V.copy()
    t=math.radians(tilt); axis=c*math.cos(t)+a*math.sin(t)
    C=wrist+along*along_f+n*(s_p+r*0.9)
    def dax(pts): v=pts-C; return np.linalg.norm(v-np.outer(v@axis,axis),axis=1)
    rep={}
    for f in ['index','middle','ring','pinky']:
        ch=CH[f]
        pts=[P(ch[1]+'_h'),P(ch[2]+'_h'),P(ch[3]+'_h'),P(ch[3]+'_t')]
        fd=pts[3]-pts[0]; ax=np.cross(fd,n); ax/=np.linalg.norm(ax)
        if (rot(pts[3][None],pts[0],ax,0.3)[0]-pts[3])@n<0: ax=-ax
        angs=[]
        for j in range(3):  # MCP, PIP, DIP
            piv=pts[j].copy(); w=sum(W[:,G[ch[k]]] for k in range(j+1,4)); w=np.clip(w,0,1)
            sel=w>0.001; tot=0
            lim=(90,100,75)[j]
            while tot<lim:
                test=np.array([(pts[j]+pts[j+1])/2,pts[j+1]]+([pts[j+2]] if j<2 else []))
                if (dax(test)<=r+thick*0.5).any(): break
                ang=math.radians(step); tot+=step
                for k in range(j+1,4): pts[k]=rot(pts[k][None],piv,ax,ang)[0]
                R=rot(Vp[sel],piv,ax,ang); Vp[sel]=Vp[sel]+(R-Vp[sel])*w[sel,None]
            angs.append(tot)
        rep[f]=angs
    # thumb over the handle
    ch=CH['thumb']; pts=[P(ch[1]+'_h'),P(ch[2]+'_h'),P(ch[3]+'_h'),P(ch[3]+'_t')]
    for j,lim in ((0,40),(1,35),(2,30)):
        piv=pts[j].copy(); axj=np.cross(pts[3]-piv,C-piv)
        if np.linalg.norm(axj)<1e-6: continue
        axj/=np.linalg.norm(axj); w=np.clip(sum(W[:,G[ch[k]]] for k in range(j+1,4)),0,1); sel=w>0.001; tot=0
        while tot<lim:
            if (dax(np.array([pts[j+1],pts[3]]))<=r+thick*0.55).any(): break
            ang=math.radians(2); tot+=2
            for k in range(j+1,4): pts[k]=rot(pts[k][None],piv,axj,ang)[0]
            R=rot(Vp[sel],piv,axj,ang); Vp[sel]=Vp[sel]+(R-Vp[sel])*w[sel,None]
        rep.setdefault('thumb',[]).append(tot)
    return Vp,C,axis,rep
if __name__=='__main__':
    Vp,C,axis,rep=build()
    print('rep',rep,'L',L,'s_p',s_p)
    np.savez_compressed('/home/user/call/assets/handrig_grip.npz',V=Vp,C=C,axis=axis,n=n,a=a,wrist=wrist,L=L,F=D['F'],W20=W[:,G['Bone.020']])
