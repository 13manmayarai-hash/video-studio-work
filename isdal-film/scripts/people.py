# How the people of a shot stand, sit, hold and rest. Each pose starts from a recording of the same action (mo.py); then hands are brought into
# contact, the clothes are simulated (drape.py) and everything is stored in cloth/. Usage: people.py 61 42 ...   In a shot: people.put(arm,'61')
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
import numpy as np, mo, cast, hands, drape
EV=lambda k,d: type(d)(os.environ.get(k,d))
sm=lambda t:(lambda t:t*t*(3-2*t))(max(0.,min(1.,t)))
LEG=[b+'.'+s for b in('thigh','shin','foot','toe') for s in 'LR']; TR=['hips','spine','chest','chest2']
V3=lambda *a:np.array(a,float)
def own(p,loc,rz,base): r=mo.rodr(np.radians([0,0,-rz])); return r@(V3(*p)-V3(loc[0],loc[1],base+(loc[2] if len(loc)>2 else 0)))
def contact(arm,side,kind,goal,into=.58):
    """how far the hand has to move: 'rest' until its lowest skin touches height goal, 'grip' until the hollow of the fist is at point goal"""
    o,V=cast._handmesh(arm,side)
    if kind=='rest': z=np.sort([v.z for v in V]); return V3(0,0,goal-float(z[max(3,len(z)//160)]))
    R=np.array(o['rest0']).reshape(-1,3); E=np.empty(len(o.data.edges)*2,int); o.data.edges.foreach_get('vertices',E); key=next((k for k in hands._c if k.startswith(o.name)),o.name+str(len(R))); th,F=hands._parts(R,E.reshape(-1,2),key); tips=[]; roots=[]
    for m,zs in F: i=np.where(m)[0]; i=i[np.argsort(R[i,2])]; tips+=[V[k] for k in i[:12]]; roots+=[V[k] for k in i[-12:]]
    c=(sum(tips,Vector())/len(tips)).lerp(sum(roots,Vector())/len(roots),into); return V3(*goal)-V3(*c)
def pitch0(arm,side):
    """the earlier measure, kept for the approved hands of 61"""
    o,_=cast._handmesh(arm,side); V=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',V); V=V.reshape(-1,3); k=1 if V[:,0].mean()<0 else -1; p=V[:,0]*k; z=V[:,2]; lo,H=z.min(),np.ptp(z); y=V[:,1]; h=(z>lo+.50*H)&(z<lo+.80*H); i=np.argmax(np.where(h,p,-9)); t=z<lo+.14*H; j=np.argmax(np.where(t,p,-9)); return float(np.sin(np.arctan2(p[j]-p[i],z[i]-z[j])))
def pitch(arm,side):
    """how much the fingers point up when a flat hand lies on a table, so that both the heel of the hand and the finger pads touch (sine)"""
    from scipy.spatial import ConvexHull
    o,_=cast._handmesh(arm,side); V=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',V); V=V.reshape(-1,3); k=1 if V[:,0].mean()<0 else -1; p=-V[:,0]*k; z=-V[:,2]; z=z-z.min(); H=z.max(); u=z>.16*H; Q=np.stack([z[u],p[u]],1)
    for s in ConvexHull(Q).simplices:
        A,B=sorted((tuple(Q[s[0]]),tuple(Q[s[1]]))); m=np.array([B[0]-A[0],B[1]-A[1]]); m/=np.linalg.norm(m)
        if A[0]<=.5*H<=B[0] and ((Q-A)@np.array([-m[1],m[0]])).min()>-1e-6: return float(-m[1])
    return 0.
def cuffs(a,col,jacket,sides='LR',show=.012,top=.022,loose=.0030):
    """the shirt cuff that closes the sleeve round the wrist"""
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); J=next(o for o in a.children if o.name.startswith(jacket)); ev=J.evaluated_get(dg); me=ev.to_mesh(); N=np.empty(len(me.vertices)*3); me.vertices.foreach_get('co',N); M=np.array(a.matrix_world.inverted()@J.matrix_world); N=N.reshape(-1,3)@M[:3,:3].T+M[:3,3]; ev.to_mesh_clear(); m=flat('shirtcuff',col,.85,noise=.05,nscale=500,bump=.15)
    for sd in sides:
        o,V=cast._handmesh(a,sd); iv=a.matrix_world.inverted(); V=np.array([tuple(iv@v) for v in V]); w=np.array(a.pose.bones['hand.'+sd].head); e=np.array(a.pose.bones['farm.'+sd].head); d=w-e; d/=np.linalg.norm(d); u=np.cross(d,[0,0,1.]); u/=np.linalg.norm(u); v=np.cross(d,u); f=lambda Q:((Q-w)@d,(Q-w)@u,(Q-w)@v)
        s,x,y=f(V); s2,x2,y2=f(N); r2=np.hypot(x2-np.median(x[s<s.min()+.03]),y2-np.median(y[s<s.min()+.03])); k=(r2<.085)&(s2>-.16)&(s2<.05); e0=min((float(np.percentile(s2[k],98)) if k.any() else -.01)+show,top); q=(s>s.min()+.003)&(s<max(s.min()+.030,e0-.001)); A=np.stack([x[q],y[q]],1); c=(A.max(0)+A.min(0))/2; an=np.linspace(0,2*np.pi,49)[:-1]; D=np.stack([np.cos(an),np.sin(an)],1); R=np.array([((A-c)@k).max() for k in D]); R=(R+np.roll(R,1)+np.roll(R,-1))/3+(loose if sd=='R' else .0015); s2,x2,y2=f(N); r2=np.hypot(x2-c[0],y2-c[1]); k=(r2<.085)&(s2>-.16)&(s2<.05); end=float(np.percentile(s2[k],98)) if k.any() else -.01; end=min(end+show,top); print('CUFF',sd,'sleeve end',round(1000*(end-show)),'hand mesh from',round(1000*s.min()))
        prof=[(-.10,-.009),(end-show-.010,-.008),(end-show-.001,-.0035),(end-.006,-.0005),(end-.004,.0),(end-.0010,.0006),(end,-.0005),(end-.0008,-.0018),(end-.03,-.0025)]; P_=[w+d*t+u*(c[0]+D[i,0]*(R[i]+dr))+v*(c[1]+D[i,1]*(R[i]+dr)) for t,dr in prof for i in range(48)]; F=[(r*48+i,r*48+(i+1)%48,(r+1)*48+(i+1)%48,(r+1)*48+i) for r in range(len(prof)-1) for i in range(48)]
        q=bpy.data.meshes.new('Shirt cuff'); q.from_pydata([tuple(p) for p in P_],[],F); q.polygons.foreach_set('use_smooth',[True]*len(F)); q.materials.append(m); g=link(bpy.data.objects.new('Shirt cuff '+sd,q)); g.parent=a; g.parent_type='BONE'; g.parent_bone='farm.'+sd; bpy.context.view_layer.update(); g.matrix_world=a.matrix_world.copy()
def wrists(a,sides='LR',back=.10):
    """the forearm goes on inside a wide sleeve, so a hand never ends in the air"""
    bpy.context.view_layer.update()
    for sd in sides:
        o,V=cast._handmesh(a,sd); iv=a.matrix_world.inverted(); V=np.array([tuple(iv@v) for v in V]); w=np.array(a.pose.bones['hand.'+sd].head); h=np.array(a.pose.bones['hand.'+sd].tail)-w; h/=np.linalg.norm(h); e=np.array(a.pose.bones['farm.'+sd].head); d=w-e; d/=np.linalg.norm(d); s=(V-w)@h; q=(s<s.min()+.016)&(s>s.min()+.004); c=V[q].mean(0); u=np.cross(h,[0,0,1.]); u/=np.linalg.norm(u); v=np.cross(h,u); an=np.linspace(0,2*np.pi,33)[:-1]; R=[max(((V[q]-c)@(u*math.cos(t)+v*math.sin(t))).max(),.012) for t in an]; R=np.array(R); R=(R+np.roll(R,1)+np.roll(R,-1))/3-.0006; rows=[]
        for t in (.0,.012,.03,.06,back): k=min(1,t/.03); cc=c-(h*(1-k)+d*k)*t; rows+=[tuple(cc+(u*math.cos(x)+v*math.sin(x))*r*(1+t*1.2)) for x,r in zip(an,R)]
        F=[(r*32+i,r*32+(i+1)%32,(r+1)*32+(i+1)%32,(r+1)*32+i) for r in range(4) for i in range(32)]; q_=bpy.data.meshes.new('Wrist'); q_.from_pydata(rows,[],F); q_.polygons.foreach_set('use_smooth',[True]*len(F)); q_.materials.append(o.data.materials[0]); g=link(bpy.data.objects.new('Wrist '+sd,q_)); g.parent=a; g.parent_type='BONE'; g.parent_bone='farm.'+sd; bpy.context.view_layer.update(); g.matrix_world=a.matrix_world.copy(); print('WRIST',sd)
def taper(a,jacket,k=.94,L=.15):
    """narrows the sleeve ends round the forearm, as a tailor would"""
    for o in a.children:
        if o.type!='MESH' or not (o.name.startswith(jacket) or 'sleeve' in o.name.lower()): continue
        if o.data.users>1: o.data=o.data.copy()
        n=len(o.data.vertices); V=np.empty(n*3); o.data.vertices.foreach_get('co',V); V=V.reshape(-1,3); M=np.array(o.matrix_basis if o.parent is a else o.matrix_local); W=V@M[:3,:3].T+M[:3,3]
        for sd in 'LR':
            e=np.array(a.data.bones['farm.'+sd].head_local); w=np.array(a.data.bones['hand.'+sd].head_local); d=(w-e)/np.linalg.norm(w-e); t=(W-w)@d; ax=w+np.outer(t,d); r=W-ax; rn=np.linalg.norm(r,axis=1); m=(rn<.10)&(t>-L)&(t<.06); print('TAPER',o.name,sd,int(m.sum()),'cuff radius',round(1000*float(np.median(rn[m&(t>-.015)])) if (m&(t>-.015)).any() else 0)); c=r[m&(t>-.03)].mean(0) if (m&(t>-.03)).any() else 0*d; f=1-(1-k)*np.clip((t+L)/(L-.02),0,1)**1.5; W=np.where(m[:,None],ax+c*(1-f)[:,None]+r*f[:,None],W)
        Mi=np.linalg.inv(M); V=W@Mi[:3,:3].T+Mi[:3,3]; o.data.vertices.foreach_set('co',V.ravel()); o.data.update()
def hollow(arm,side,into=.58):
    """the middle of the closed fist, seen from the wrist with the hand hanging straight (rest)"""
    import mo as _m; keep=arm.matrix_world.copy(); arm.data.pose_position='REST'; bpy.context.view_layer.update(); d=contact(arm,side,'grip',(0,0,0),into); c=np.array(arm.matrix_world.inverted()@Vector(tuple(-d))); arm.data.pose_position='POSE'; bpy.context.view_layer.update(); return c-np.array(arm.data.bones['hand.'+side].head_local)
def frame_(side,finger,palm):
    F=V3(*finger); F/=np.linalg.norm(F); Pm=V3(*palm); Pm=Pm-F*(Pm@F); Pm/=np.linalg.norm(Pm); X=Pm*(1 if side=='R' else -1); Z=-F; return np.stack([X,np.cross(Z,X),Z],1)
def lay(B,a,side,w,rep=False,toe=.0,fix=None,old=False,inw=.35,it=3):
    """a forearm that rests on a table: the hand lies flat and goes straight on in the line of the forearm, so the wrist is never bent inwards"""
    s_=1 if side=='L' else -1; pz=(pitch0 if old else pitch)(a,side); F=np.array([-s_*inw,-math.sqrt(1-inw*inw)]); w=np.asarray(w,float)
    import contextlib,io
    for k in range(it):
        B.reach(side,w,(F[0],F[1],pz),(0,0,-1),rep=rep and k==it-1); K=B.fk(); d=(np.array(K['hand.'+side])-np.array(K['farm.'+side]))[:2]; F=d/np.linalg.norm(d); t=-s_*math.radians(toe); F=np.array([F[0]*math.cos(t)-F[1]*math.sin(t),F[0]*math.sin(t)+F[1]*math.cos(t)])
P={}
def shot(k): return lambda f:P.setdefault(k,f)
class Act: pass
@shot('61')
def s61(a,base):
    """receptionist, hands resting on the counter: recording 22_18, a person leaning with both hands on a high stool"""
    A=Act(); A.loc=(0,1.50,0); A.rz=14; A.n=69; A.shirt=(.62,.60,.54); A.L=dict(curl=10,close=.60,thumb=16,uneven=.30); A.R=dict(curl=6,close=.60,thumb=14,uneven=.30); CZ=1.065; A.contacts={'L':('rest',lambda f:CZ-base),'R':('rest',lambda f:CZ-base)}; A.main='Hotel jacket'; A.sim={}
    # he stands upright: the ears over the shoulders, the neck rising out of the collar, never pushed forward (Rajiv: "like a turtle")
    def pose(B,f,fix):
        pL,pR=pitch0(a,'L')*.95,pitch0(a,'R')*.95; t=2.0+.7*sm((f-1)/68); B.clip('22_18',t); B.ease(TR,1.-EV('LEANK',.22)); B.ease(LEG,1.); B.flare=EV('FLARE',.32); y_=-16+3*sm((f-20)/40); B.head(y_,EV('NOD',0.)); B.G['neck']=mo.mix(B.G['chest2'],mo.rodr(np.radians([EV('NECKF',-2.),0,y_*.45])),EV('NECKW',.9)); wl=own((.215,1.205,CZ+.035),A.loc,A.rz,base); wr=own((-.170,1.185,CZ+.035),A.loc,A.rz,base)
        B.reach('L',wl+fix['L'],(-.36,-.93,pL),(0,0,-1),rep=f==1); B.reach('R',wr+fix['R'],(.36,-.93,pR),(0,0,-1),rep=f==1)
    A.pose=pose; return A
def seated(B,base,t=1.,h=.585,lean=7):
    B.clip('22_19',t); B.root=V3(0,.05,h-base); B.ease(TR[1:],EV('SITUP',.45)); B.trunk(lean=lean*.8)
@shot('42')
def s42(a,base):
    """detective at the desk, right hand closing on the telephone: legs and back from 22_19 (sitting), right arm from 79_36 (answering the phone)"""
    A=Act(); A.loc=(.0,.70,0); A.rz=0; A.n=60; z=.79; g=(-.285,.235,z+.146); A.g=g; A.shirt=(.26,.36,.50); A.L=dict(curl=6,close=.62,thumb=10,uneven=.25); A.R=dict(curl=138,close=.95,thumb=30,opp=60,last=25); A.main='Suit jacket'; A.sim={}
    A.contacts={'L':('rest',lambda f:z-base),'R':('grip',lambda f:own(g,A.loc,A.rz,base))}
    def pose(B,f,fix):
        k=sm((f-1)/17); B.drop=.20; seated(B,base,1.+.4*(f/60)); B.clip('79_36',1.05+.33*k,bones=['clav.R','uarm.R','farm.R','hand.R']); B.head(24,14)
        lay(B,a,'L',own((.135,.340,z+.035),A.loc,A.rz,base)+fix['L'],rep=f==30,old=True)
        B.reach('R',own((g[0]+.03,g[1]+.095,g[2]+.020),A.loc,A.rz,base)+fix['R']+V3(.05,.11,.05)*(1-k),(-.34,-.93,.10),(-.05,-.05,-.99),rep=f==30)
    A.pose=pose; A.at=30; return A
@shot('43')
def s43(a,base):
    """the receiver comes up: 79_36 from 1.35 s on, the same arm"""
    A=s42(a,base); A.L=dict(flat=(20,20,12),close=.70,thumb=0,opp=-10); A.n=50; z=.79; g=V3(*A.g); up=lambda f:V3(.060,.095,.175)*sm((f-6)/40); A.up=up; A.contacts={'L':A.contacts['L']}; A.R=dict(curl=142,close=.95,thumb=EV('TH',10.),opp=EV('OP',100.),last=EV('LA',60.)); A.cuffmax=.020; A.cuffr=.0065; A.round=(('R',.11),('L',.13)); A.late=lambda: setattr(A,'hol',hollow(a,'R'))
    def pose(B,f,fix):
        k=sm((f-6)/40); B.drop=.15; B.flare=.21; seated(B,base,1.2); B.clip('79_36',1.38+.13*k,bones=['clav.R','uarm.R','farm.R','hand.R']); B.head(20-8*k,16-5*k)
        lay(B,a,'L',own((.135,.340,z+.035),A.loc,A.rz,base)+fix['L'],rep=f==30); w=g+V3(.03,.095,.020)+up(f)
        e_=EV('FX',-.15),EV('FY',-.75),EV('FZ',.65); q_=EV('PX',.95),EV('PY',.25),EV('PZ',-.10); fi=tuple(u+(v-u)*k for u,v in zip((-.34,-.93,.10),e_)); pa=tuple(u+(v-u)*k for u,v in zip((-.05,-.05,-.99),q_)); B.reach('R',own(g+up(f),A.loc,A.rz,base)-frame_('R',fi,pa)@A.hol,fi,pa,rep=f==30)
    A.pose=pose; A.at=30; return A
@shot('71')
def s71(a,base):
    """the younger detective writes at the desk: sitting from 22_19, right hand with the pencil low on the page, left hand flat beside it"""
    A=Act(); A.loc=(.0,.70,0); A.rz=0; A.n=86; z=.79; A.shirt=(.26,.36,.50); A.L=dict(curl=8,close=.60,thumb=22,uneven=.2); A.R=dict(pinch=.0115,rest=(66,86,100)); A.main='Suit jacket'; A.sim={}; A.contacts={'L':('rest',lambda f:z+.001-base),'R':('rest',lambda f:z+.001-base)}; A.at=30
    def pose(B,f,fix):
        B.drop=.18; B.flare=.19; seated(B,base,1.+.4*(f/86),lean=11); B.head(22,7+2*math.sin(f/26.)); w=.010*math.sin(f/7.)+.022*(f/86.)
        lay(B,a,'L',own((.170,.330,z+.035),A.loc,A.rz,base)+fix['L'],rep=f==30,old=True); B.reach('R',own((-.120+w,.330,z+.050),A.loc,A.rz,base)+fix['R'],(.34,-.90,-.26),(.78,.10,-.62),rep=f==30)
    A.pose=pose; return A
@shot('73')
def s73(a,base):
    """he looks up from the page, both hands on the desk"""
    A=s71(a,base); A.n=92; A.R=dict(curl=-4,close=.45,thumb=12); z=.79
    def pose(B,f,fix):
        k=sm((f-4)/40); B.drop=.18; B.flare=.19; seated(B,base,1.2+.3*(f/92),lean=7); B.head(13-15*k,-3+11*k)
        B.reach('L',own((.150,.370,z+.035),A.loc,A.rz,base)+fix['L'],(-.62,-.78,pitch(a,'L')),(0,0,-1),rep=f==30); B.reach('R',own((-.150,.350,z+.035),A.loc,A.rz,base)+fix['R'],(.55,-.83,pitch(a,'R')),(0,0,-1),rep=f==30)
    A.pose=pose; return A
@shot('45')
def s45(a,base):
    """detective lifting the case out of the locker: 69_73 (lifting an object and turning away with it), right hand on the handle, left on its side"""
    A=Act(); X=-2.8+8*.40+.2; A.X=X; A.loc=(X-.60,-.62,0); A.rz=112; A.n=65; A.shirt=(.62,.60,.54); A.L=dict(curl=10,close=.45,thumb=14); A.R=dict(curl=178,close=.95,thumb=40); A.main='Overcoat'; A.sim=dict(quality=9)
    hx=lambda f:V3(-.155,-.290,1.085-.13*sm((f-1)/60)-base); A.handle=hx; A.half=.21; A.contacts={'R':('grip',lambda f:hx(f)-V3(0,0,.010))}
    def pose(B,f,fix):
        k=sm((f-1)/60); B.clip('69_73',4.55+.8*k); B.ease(LEG,.55); B.ease(TR,.25); B.trunk(lean=7-3*k); B.head(-10,16); h=hx(f)
        B.reach('R',h+V3(0,.075,.055)+fix['R'],(.10,-.80,-.60),(.0,.60,-.80),rep=f==24); B.reach('L',h+V3(A.half+.030,.150,-.075)+fix['L'],(-.06,-.80,-.60),(-.99,.12,.05),rep=f==24)
    A.pose=pose; A.at=24; return A
@shot('24')
def s24(a,base):
    """the younger detective crouches and reaches to the ground: recording 144_22 at 22.7 s, right forearm on the knee"""
    A=Act(); A.loc=(0,0,0); A.rz=0; A.n=77; A.L=dict(curl=10,close=.5,thumb=12,uneven=.2); A.R=dict(curl=30,close=.7,thumb=16); A.shirt=(.26,.36,.50); A.main='Suit jacket'; A.sim={}; A.contacts={}; A.at=1; A.low=.22
    def pose(B,f,fix): B.clip('144_22',22.60+.10*sm((f-1)/76)); B.head(6,10); K=B.fk(); k=np.array(K['shin.R']); t=np.array(K['thigh.R']); d=(k-t)/np.linalg.norm(k-t); B.flare=.22; B.drop=.20; B.reach('R',k-d*.085+V3(0,.0,.088),(.12,-.90,-.42),(-.02,.30,-.95),rep=f==1); q=B.fk(); B.reach('L',np.array(q['hand.L'])+V3(0,0,-.018),rep=f==1)
    A.pose=pose; return A
@shot('106')
def s106(a,base):
    """the police chief at the press table: sitting upright from 22_19, forearms on the table, hands flat and relaxed in line with them"""
    A=Act(); A.loc=(.02,.70,0); A.rz=0; A.n=76; z=.79; A.shirt=(.62,.60,.54); A.L=dict(flat=(20,20,12),close=.70,thumb=0,opp=-10); A.R=dict(flat=(23,18,10),close=.62,thumb=0,opp=-6); A.main='Tunic'; A.sim={}; A.contacts={'L':('rest',lambda f:z+.001-base),'R':('rest',lambda f:z+.001-base)}; A.at=30
    def pose(B,f,fix):
        B.drop=.10; B.flare=EV('FL6',.45); seated(B,base,1.2+.3*(f/76),h=.598,lean=5); B.head(-4+3*sm((f-20)/40),2)
        lay(B,a,'L',own((EV('WX',.150),EV('WY',.400),z+.035),A.loc,A.rz,base)+fix['L'],rep=f==30,inw=.72,it=2); lay(B,a,'R',own((-EV('WX',.150),EV('WY',.400)-.028,z+.035),A.loc,A.rz,base)+fix['R'],rep=f==30,inw=.72,it=2)
    A.pose=pose; return A
UMB=(-.200,-.300,1.265)
@shot('123')
def s123(a,base):
    """the older detective holds the umbrella: upper arm down by his side, elbow bent, forearm forward and up, fist round the shaft in front of the shoulder; the other arm hangs"""
    A=Act(); A.loc=(0,0,0); A.rz=0; A.n=98; A.shirt=(.62,.60,.54); A.L=dict(curl=24,close=.72,thumb=16); A.R=dict(curl=168,close=.95,thumb=42); A.main='Overcoat'; A.sim=dict(quality=9); A.cuffr=.0095; A.cuffmax=.030; A.at=1; A.contacts={'R':('grip',lambda f:own(UMB,A.loc,A.rz,base))}
    mem={}
    def pose(B,f,fix):
        B.drop=.24; B.flare=.09; B.clip('22_18',2.2); B.ease(TR,1.); B.ease(LEG,1.); B.head(7,11+1.5*math.sin(f/22.)); k_=tuple(np.round(fix['R'],6)); arms=[b+'.'+q for b in('clav','uarm','farm','hand') for q in 'LR']
        if k_ in mem: [B.G.__setitem__(b,mem[k_][b].copy()) for b in arms]; return
        B.reach('R',own((UMB[0]-.005,UMB[1]+.080,UMB[2]-.020),A.loc,A.rz,base)+fix['R'],(-.02,-.95,.24),(.97,.02,.06),rep=f==1); B.reach('L',own((.245,.02,.950),A.loc,A.rz,base),(.02,-.16,-.98),(-.98,-.14,0),rep=f==1); mem[k_]={b:B.G[b].copy() for b in arms}
    A.pose=pose; return A
@shot('88')
def s88(a,base):
    """the chambermaid, both hands on her trolley's handle, turns her head after the guest: standing legs, arms from 22_18 (both hands on a bar at counter height)"""
    A=Act(); A.loc=(-.34,-1.50,0); A.rz=-2; A.n=76; A.shirt=(.62,.60,.54); A.L=dict(curl=120,close=.95,thumb=34); A.R=dict(curl=120,close=.95,thumb=34); A.main='Dress'; A.sim={}; A.at=30; hz=EV('HZ',.985); hy=EV('HY',-1.765); HL=(-.17,hy,hz); HR=(-.51,hy,hz); A.contacts={'L':('grip',lambda f:own(HL,A.loc,A.rz,base)),'R':('grip',lambda f:own(HR,A.loc,A.rz,base))}
    def pose(B,f,fix):
        t=2.0+.7*sm((f-1)/75); B.clip('22_18',t); B.ease(TR,.85); B.ease(LEG,1.); B.flare=.20; B.drop=.16; y_=16+10*sm((f-8)/50); B.head(y_,3)
        B.reach('L',own((HL[0],HL[1]+.060,HL[2]+.040),A.loc,A.rz,base)+fix['L'],(-.05,-.72,-.66),(0,.30,-.95),rep=f==30); B.reach('R',own((HR[0],HR[1]+.060,HR[2]+.040),A.loc,A.rz,base)+fix['R'],(.05,-.72,-.66),(0,.30,-.95),rep=f==30)
    A.pose=pose; return A
WHEEL=((-.36,-.90,.86),62.,.20)
@shot('91')
def s91(a,base):
    """the taxi driver, sitting upright from 22_19, both hands closed round the wheel at ten and two"""
    A=Act(); A.loc=(-.36,-.43,0); A.rz=0; A.n=60; A.shirt=(.26,.36,.50); A.L=dict(curl=150,close=.95,thumb=54); A.R=dict(curl=150,close=.95,thumb=54); A.main='Leather jacket'; A.sim={}; A.at=20; c,tl,r=WHEEL; ca,sa=math.cos(math.radians(tl)),math.sin(math.radians(tl)); on=lambda an:(c[0]+r*math.cos(math.radians(an)),c[1]+r*math.sin(math.radians(an))*ca,c[2]+r*math.sin(math.radians(an))*sa); GL,GR=on(28),on(152); A.contacts={'L':('grip',lambda f:own(GL,A.loc,A.rz,base)),'R':('grip',lambda f:own(GR,A.loc,A.rz,base))}
    def pose(B,f,fix):
        B.drop=.16; B.flare=.20; seated(B,base,1.2+.3*(f/60),h=.47,lean=2); B.head(EV('YAW',20.)*(1-sm((f-34)/14)),EV('NOD',-11.)*(1-sm((f-34)/14)))
        B.reach('L',own((GL[0]+.02,GL[1]+.085,GL[2]-.02),A.loc,A.rz,base)+fix['L'],(-.25,-.85,.45),(-.55,-.35,-.75),rep=f==20); B.reach('R',own((GR[0]-.02,GR[1]+.085,GR[2]-.02),A.loc,A.rz,base)+fix['R'],(.25,-.85,.45),(.55,-.35,-.75),rep=f==20)
    A.pose=pose; return A
NAMES={'123':'detective_older','91':'taxi_driver','106':'police_chief','88':'chambermaid','24':'detective_younger','61':'receptionist','42':'detective_younger','43':'detective_younger','45':'detective_older','71':'detective_younger','73':'detective_younger'}
def make(key,view=True,simulate=True):
    bpy.ops.wm.read_factory_settings(use_empty=True); a=cast.actor(NAMES[key]); base=a['base']; A=P[key](a,base); a.animation_data_clear(); a.location=(0,0,0); [setattr(p,'rotation_mode','QUATERNION') for p in a.pose.bones]; hands.hands(a,A.L,A.R); getattr(A,'late',lambda:0)(); fix={'L':V3(0,0,0),'R':V3(0,0,0)}; at=getattr(A,'at',30)
    taper(a,A.main)
    for it in range(4):
        B=mo.Body(a); A.pose(B,at,fix); B.apply(); e=[]
        for s_,(k,g) in A.contacts.items(): d=contact(a,s_,k,g(at)); fix[s_]=fix[s_]+d; e.append(round(1000*float(np.linalg.norm(d)),1))
        print('CONTACT',key,it,e)
    G=[];R=[]
    for f in range(1,A.n+1): B=mo.Body(a); A.pose(B,f,fix); G.append([B.G[b] for b in B.n]); R.append(B.root)
    os.makedirs(drape.DIR,exist_ok=True); np.savez(f'{drape.DIR}/{key}_pose.npz',G=np.array(G,np.float32),root=np.array(R,np.float32),n=np.array(B.n),fixL=fix['L'],fixR=fix['R'])
    def pose(f): B=mo.Body(a); i=max(0,min(A.n-1,f-1)); B.G={b:np.array(G[i][j],float) for j,b in enumerate(B.n)}; B.root=np.array(R[i],float); return B
    last=int(os.environ.get('LAST',0)) or A.n
    if simulate: drape.sim(key,a,pose,1,last,A.main,drape.JACKET,**A.sim)
    if view:
        import clay
        if simulate: a.animation_data_clear(); pose(at if last>=at else 1).apply(); drape.wear(key,a)
        else: pose(at).apply()
        cuffs(a,A.shirt,A.main,top=getattr(A,'cuffmax',.022),loose=getattr(A,'cuffr',.0030))
        sc().frame_set(min(at,last)); P_=pose(at).fk(); c=P_['chest']; clay.views([o for o in a.children],(c[0],c[1]-.12,c[2]+.10-getattr(A,'low',0.)),f'{ROOT}/look/pose_{key}.jpg',name=key,spp=14)
def put(a,key,frames=None):
    """in a shot: stands the person in place, plays the stored pose and cloth"""
    A=P[key](a,a['base']); a.location=(A.loc[0],A.loc[1],a['base']); a.rotation_euler=(0,0,math.radians(A.rz)); a.animation_data_clear(); [setattr(p,'rotation_mode','QUATERNION') for p in a.pose.bones]; hands.hands(a,A.L,A.R); z=np.load(f'{drape.DIR}/{key}_pose.npz')
    for f in range(1,A.n+1):
        B=mo.Body(a); B.G={str(b):z['G'][f-1][j].astype(float) for j,b in enumerate(z['n'])}; B.root=z['root'][f-1].astype(float); B.apply(frame=f)
    if a.get('blazer'):                                                         # the tailored jacket makes its own sleeves for the pose at its middle frame
        import blazer; sc().frame_set(getattr(A,'at',30)); a['shirt']=[float(v) for v in A.shirt]; blazer.sleeves(a); a.get('longneck') and blazer.finish_pose(a); sc().frame_set(1); A.world=lambda p:V3(*(a.matrix_world@Vector(p))); return A
    drape.wear(key,a)
    if hasattr(A,'round'):                                                       # takes a small peak out of the shoulder seam, folds elsewhere stay
        for sd,r in A.round:
            c=np.array(a.data.bones['uarm.'+sd].head_local)
            for o in a.children:
                if o.type!='MESH' or not o.name.startswith(A.main): continue
                n=len(o.data.vertices); V=np.empty(n*3); o.data.vertices.foreach_get('co',V); M=np.array(o.matrix_basis); W=V.reshape(-1,3)@M[:3,:3].T+M[:3,3]; d=np.linalg.norm(W-c,axis=1); g=o.vertex_groups.new(name='round'+sd); [g.add([int(i)],float(min(1,(r-d[i])/.04)),'REPLACE') for i in np.where(d<r)[0]]; m=o.modifiers.new('round'+sd,'SMOOTH'); m.factor=.5; m.iterations=22; m.vertex_group='round'+sd; k=[q.name for q in o.modifiers].index('round'+sd); j=max(i for i,q in enumerate(o.modifiers) if q.type=='MESH_CACHE')+1; o.modifiers.move(k,j); print('ROUND',o.name,int((d<r).sum()),[q.type for q in o.modifiers])
    sc().frame_set(getattr(A,'at',30)); cuffs(a,A.shirt,A.main,top=getattr(A,'cuffmax',.022),loose=getattr(A,'cuffr',.0030)); sc().frame_set(1); A.world=lambda p:V3(*(a.matrix_world@Vector(p))); return A
if __name__=='__main__':
    for k in sys.argv[1:]:
        if k!='dry': make(k,simulate='dry' not in sys.argv)
