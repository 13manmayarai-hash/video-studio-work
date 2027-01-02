# Tailoring for the men's jackets and coats. Real ones have canvas inside: collar, lapels and chest keep their cut whatever the body does; only
# sleeves, elbows and waist fold. So (1) a new collar and lapels are cut from the jacket's own neckline: the collar stands up against the shirt,
# turns over just below its top (about 1 cm of shirt shows) and lies flat; the lapel rolls from the button and meets the collar in a notch;
# (2) that stiff part follows the rib cage only, never the shoulders. Measures follow a 1970s two button wool blazer (SFO Museum, Pan Am) and fitting guides.
import sys,os,collections; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
import numpy as np
from mathutils.bvhtree import BVHTree
ss=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((np.asarray(x,float)-a)/(b-a),0,1))
def _mat(a,o): return np.array(o.matrix_basis if o.parent is a and o.parent_type=='OBJECT' else a.matrix_world.inverted()@o.matrix_world)@(np.array(o.matrix_parent_inverse) if 0 else np.eye(4))
def co(a,o): M=np.array(a.matrix_world.inverted()@o.matrix_world); n=len(o.data.vertices); V=np.empty(n*3); o.data.vertices.foreach_get('co',V); return V.reshape(-1,3)@M[:3,:3].T+M[:3,3]
def loops(me,V):
    C=collections.Counter(e for p in me.polygons for e in p.edge_keys); adj=collections.defaultdict(list); [(adj[x].append(y),adj[y].append(x)) for (x,y),c in C.items() if c==1]; seen=set(); L=[]
    for s in list(adj):
        if s in seen: continue
        l=[s]; seen.add(s); c=s
        while 1:
            nx=[q for q in adj[c] if q not in seen]
            if not nx: break
            c=nx[0]; seen.add(c); l.append(c)
        L.append(l)
    return [l for l in L if len(l)>20]
def smooth(P,it): 
    P=P.copy()
    for _ in range(it): P[1:-1]=.5*P[1:-1]+.25*(P[:-2]+P[2:])
    return P
def res(P,n):
    u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(P,axis=0),axis=1))]; t=np.linspace(0,u[-1],n); return np.stack([np.interp(t,u,P[:,i]) for i in range(3)],1)
def cat(P,n):
    """smooth curve through points, evenly spaced"""
    P=np.asarray(P,float); Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); out=[]
    for i in range(1,len(Q)-2):
        for t in np.linspace(0,1,24,endpoint=i==len(Q)-3): a,b,c,d=Q[i-1:i+3]; out.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    return res(np.array(out),n)
BONES=('hips','spine','chest','chest2')
def ribs_only(a,z):
    """share of each spine bone at height z"""
    h=[a.data.bones[b].head_local.z for b in BONES]; w=[]; r=np.ones_like(z)
    for k in range(3,0,-1): s=ss(h[k]-.035,h[k]+.045,z); w.append(r*s); r=r*(1-s)
    w.append(r); return dict(zip(BONES[::-1],w))
def stiff(a,V,zb):
    """1 where canvas holds the cloth: chest, lapels, neck; 0 on sleeves and waist"""
    nk=a.data.bones['neck'].head_local.z; sh=abs(a.data.bones['uarm.L'].head_local.x); x=np.abs(V[:,0]); z=V[:,2]; back=ss(.05,.10,V[:,1]); side=1-ss(sh*.74,sh*1.06,x); low=ss(zb-.20,zb-.06,z)*(1-back)+ss(nk-.24,nk-.10,z)*back; return side*low
def reweight(a,o,V,w):
    """inside the stiff part only the spine moves the cloth"""
    R=ribs_only(a,V[:,2]); G={g.index:g.name for g in o.vertex_groups}; n=len(V); W={nm:np.zeros(n) for nm in set(G.values())|set(BONES)}
    for v in o.data.vertices:
        for g in v.groups: W[G[g.group]][v.index]=g.weight
    bn=[k for k in W if k in a.data.bones]; tot=sum(W[k] for k in bn); tot[tot<1e-6]=1
    for k in bn:
        q=W[k]/tot*(1-w)+w*(R[k] if k in R else 0); g=o.vertex_groups.get(k) or o.vertex_groups.new(name=k); idx=np.where((w>1e-3))[0]
        for i in idx: g.add([int(i)],float(q[i]),'REPLACE')
def spread(o,w,it):
    """lets a weight reach its neighbours"""
    E=np.empty(len(o.data.edges)*2,int); o.data.edges.foreach_get('vertices',E); E=E.reshape(-1,2)
    for _ in range(it): q=w.copy(); np.maximum.at(q,E[:,0],w[E[:,1]]*.90); np.maximum.at(q,E[:,1],w[E[:,0]]*.90); w=q
    return w
def main_of(a): return next((o for o in a.children if o.type=='MESH' and (o.name.split('.')[0].endswith(' jacket') or o.name.startswith('Overcoat') or (o.name.startswith('Tunic') and a.get('tunic')))),None)
def raise_(a,o,up=.010):
    """the shirt collar stands a little higher, so that it shows all round above the jacket"""
    o.data=o.data.copy(); W=co(a,o); an=np.degrees(np.arctan2(np.abs(W[:,0]),-(W[:,1]-W[:,1].mean()))); d=np.zeros(len(W))
    for i in range(len(W)): m=np.abs(an-an[i])<10; lo,hi=W[m][:,2].min(),W[m][:,2].max(); d[i]=up*ss(.25,.95,(W[i,2]-lo)/max(hi-lo,1e-4))*(.35+.65*ss(25,70,an[i]))
    M=np.array(o.matrix_world.inverted()@a.matrix_world)[:3,:3]
    for v,k in zip(o.data.vertices,d): v.co=v.co+Vector(tuple(M@np.array([0,0,k])))
def press(a):
    """pressed cloth: the weave stays, the crinkles that come with the scanned fabric go"""
    import cv2
    for o in a.children:
        if o.type!='MESH': continue
        for m in o.data.materials:
            if not m or not m.node_tree or m.get('pressed'): continue
            t=next((n for n in m.node_tree.nodes if n.type=='TEX_IMAGE' and n.image and '_disp' in n.image.name),None); b=m.node_tree.nodes.get('Bump')
            if not t or not b: continue
            nm=t.image.name.split('.')[0]+'_hp.png'; p=f'{ROOT}/tex_hp/{nm}'; m['pressed']=1
            if not os.path.exists(p):
                os.makedirs(os.path.dirname(p),exist_ok=True); w,h=t.image.size; px=np.empty(w*h*t.image.channels,np.float32); t.image.pixels.foreach_get(px); g=px.reshape(h,w,-1)[::-1,:,0].copy(); k=int(w*.006)|1; g=np.tile(g,(3,3))[h//2:h//2+2*h,w//2:w//2+2*w]; g=g-cv2.GaussianBlur(g,(0,0),k); g=g[h//2:h//2+h,w//2:w//2+w]; cv2.imwrite(p,np.clip(.5+g,0,1)*255)
            im=bpy.data.images.get(nm) or bpy.data.images.load(p); im.colorspace_settings.name=t.image.colorspace_settings.name; t.image=im; b.inputs['Distance'].default_value*=.55
def shoulders(a,J,slope=.31,show=False):
    """a padded shoulder: straight slope from the collar, a crisp turn at the sleeve seam, the sleeve flat below it. Returns how far each point moves (rest pose, jacket order)"""
    V=co(a,J); D=np.zeros_like(V); jz=a.data.bones['uarm.L'].head_local.z
    for s in(-1,1):
        x=V[:,0]*s; side=x>.03; out=lambda z:np.percentile(x[side&(np.abs(V[:,2]-z)<.010)],99); xe=out(jz-.045)-.030 if (side&(np.abs(V[:,2]-(jz-.045))<.010)).any() else .232
        xs=np.linspace(.05,xe+.045,60); top=np.array([V[side&(np.abs(x-q)<.007),2].max() if (side&(np.abs(x-q)<.007)).any() else np.nan for q in xs]); ok=~np.isnan(top); top=np.interp(xs,xs[ok],top[ok]); top=np.convolve(np.pad(top,3,mode='edge'),np.ones(7)/7,'valid')
        z0=np.interp(.075,xs,top)+.009; r=.020; line=z0-slope*(np.clip(xs,.075,None)-.075); q=np.clip((xs-(xe-r*.4))/(r*1.75),0,None); tar=line-np.where(q<1,(1-np.sqrt(np.maximum(1-q**2.2,0)))*r*1.5,r*1.5+(q-1)*.16); w0=ss(.060,.095,xs); dz=np.clip((tar-top)*w0,-.016,.024)
        t=np.interp(x,xs,top); dd=np.interp(x,xs,dz)*(x<xs[-1])*(1-ss(xe+.018,xe+.040,x)); dep=np.maximum(t-V[:,2],0); k=side*(1-ss(.006,.075,dep))*ss(.050,.070,x); D[:,2]+=dd*k
        # the sleeve head: no puff, the cloth goes straight down from the seam
        z=V[:,2]; lo=jz-.20; o1=out(lo); zs=np.linspace(lo,z0-slope*(xe-.075)-.012,24); cur=np.array([out(q_) if (side&(np.abs(z-q_)<.010)).any() else o1 for q_ in zs]); cur=np.convolve(np.pad(cur,2,mode='edge'),np.ones(5)/5,'valid'); want=xe+.012+(o1-xe-.012)*((zs[-1]-zs)/(zs[-1]-zs[0]))**.75; dx=np.clip(want-cur,-.016,.012); zz=np.clip(z,zs[0],zs[-1]); ox=np.interp(zz,zs,cur); D[:,0]+=s*side*np.interp(zz,zs,dx)*ss(lo,lo+.05,z)*(1-ss(zs[-1],zs[-1]+.02,z))*(1-ss(.0,.045,ox-x))
        if show: print('shoulder',s,'seam x',round(float(xe),3),'z',round(float(z0-slope*(xe-.075)),3),'joint',round(jz,3),'dz mm',np.round(dz[::8]*1000,1),'dx mm',np.round(dx[::4]*1000,1))
    E=edges(J); dg=np.bincount(E.ravel(),minlength=len(V))[:,None]
    for _ in range(3): A=np.zeros_like(D); np.add.at(A,E[:,0],D[E[:,1]]); np.add.at(A,E[:,1],D[E[:,0]]); D=.5*D+.5*A/np.maximum(dg,1)
    return D
def edges(o): E=np.empty(len(o.data.edges)*2,int); o.data.edges.foreach_get('vertices',E); return E.reshape(-1,2)
def move(a,o,D):
    M=np.array(o.matrix_world.inverted()@a.matrix_world)[:3,:3]; X=np.empty(len(o.data.vertices)*3); o.data.vertices.foreach_get('co',X); o.data.vertices.foreach_set('co',(X.reshape(-1,3)+D@M.T).ravel()); o.data.update()
def pad(a):
    """gives the jacket its shoulders and keeps the change with each point, so that stored cloth can take it too"""
    J=main_of(a)
    if J is None or 'uarm.L' not in a.data.bones: return
    keep=a.data.pose_position; a.data.pose_position='REST'; bpy.context.view_layer.update(); J.data=J.data.copy(); D=shoulders(a,J); move(a,J,D); at=J.data.attributes.new('shd','FLOAT_VECTOR','POINT'); at.data.foreach_set('vector',D.ravel()); a.data.pose_position=keep; bpy.context.view_layer.update(); print('SHOULDERS cut, most mm',round(1000*float(np.linalg.norm(D,axis=1).max()),1))
def refit(a,wide=1.,verbose=False):
    J=main_of(a); K={o.name.split('.')[0]:o for o in a.children if o.type=='MESH'}; old=K.get('Collar and lapels')
    if J is None or old is None or 'Shirt collar' not in K: return None
    keep=a.data.pose_position; a.data.pose_position='REST'; bpy.context.view_layer.update(); V=co(a,J); L=loops(J.data,V); l=max((l for l in L if V[l][:,0].min()<-.03 and V[l][:,0].max()>.03),key=lambda l:V[l][:,2].max()); P=V[l]; zb=P[:,2].min(); raise_(a,K['Shirt collar'],.012 if a.get('longneck') else .010); SC=co(a,K['Shirt collar']); c=np.array([0,SC[:,1].mean()])
    # the neckline, both sides averaged, from the button up and round to the middle of the back
    def half(s): Q=P[P[:,0]*s>=-.0005]*[s,1,1]; Q[:,0]=np.maximum(Q[:,0],0); an=np.degrees(np.arctan2(Q[:,0],-(Q[:,1]-c[1]))); k=np.where(Q[:,1]<c[1]-.03,Q[:,2]-zb,1+an/180.); return res(smooth(Q[np.argsort(k)],3),160)
    N=(half(1)+half(-1))/2; N=smooth(N,10); N[0,0]=max(N[0,0],.004); top=N[:,2].max()
    # no ridge beside the neck: from the neckline the shoulder only goes down
    J.data=J.data.copy(); ang=np.degrees(np.arctan2(np.abs(V[:,0]),-(V[:,1]-c[1]))); aN=np.degrees(np.arctan2(N[:,0],-(N[:,1]-c[1]))); o_=np.argsort(aN); Nr=np.interp(ang,aN[o_],np.linalg.norm(N[o_][:,:2]-c,axis=1)); Nz=np.interp(ang,aN[o_],N[o_][:,2]); d_=np.linalg.norm(V[:,:2]-c,axis=1)-Nr; lim=Nz+.0015-.02*np.maximum(d_,0); ov=V[:,2]-lim; m_=(V[:,2]>top-.07)&(ang>62)&(ang<178)&(d_>-.02)&(d_<.085); k_=np.where(m_,np.maximum(ov,0),0)*(1-ss(.030,.080,d_))*ss(62,80,ang); Mi=np.array(J.matrix_world.inverted()@a.matrix_world)[:3,:3]
    for i in np.where(k_>1e-5)[0]: J.data.vertices[i].co=J.data.vertices[i].co+Vector(tuple(Mi@np.array([0,0,-k_[i]])))
    V=V-np.stack([0*k_,0*k_,k_],1); print('ridge taken down mm',round(float(k_.max()*1000),1))
    T=[tuple(p.vertices) for p in J.data.polygons]; bv=BVHTree.FromPolygons([tuple(v) for v in V],T); axis=lambda p:np.array([p[0]*.35,p[1]-c[1]-.0,.0])
    th=next((m.thickness for m in J.modifiers if m.type=='SOLIDIFY'),.0)
    def near(p):
        q,n,i,d=bv.find_nearest(Vector(tuple(p))); q=np.array(q); n=np.array(n); o=q-np.array([0,c[1]+.01,min(q[2],top)-.10]); n=n if n@o>0 else -n; return q,n
    def lift(p,clr):
        q,n=near(p); d=(p-q)@n; return p+n*(clr-d) if d<clr else p
    def lay(p,off): q,n=near(p); return q+n*off
    R_=SC[:,:2]-c; sr=np.linalg.norm(R_,axis=1); sa=np.degrees(np.arctan2(np.abs(R_[:,0]),-R_[:,1]))
    def shirt(an): m=np.abs(sa-an)<9; return (np.percentile(sr[m],97),np.percentile(SC[m][:,2],98)) if m.any() else (sr.mean(),SC[:,2].max())
    an=np.degrees(np.arctan2(N[:,0],-(N[:,1]-c[1]))); Rl=N.copy()
    for i in range(len(N)):
        k=float(ss(48,84,an[i])); r,z=shirt(an[i]); d=np.array([np.sin(np.radians(an[i])),-np.cos(np.radians(an[i]))]); g=np.r_[c+d*(r+.0075),z-.0125+.0045*math.exp(-((an[i]-100)/30)**2)]; Rl[i]=N[i]*(1-k)+g*k
    Rl=smooth(Rl,14); Rl[-1,0]=0
    fr_=1-ss(top-.075,top-.045,Rl[:,2]); Rl[:,0]=np.maximum(Rl[:,0]-.0062*fr_,.0012); Rl[:,1]-=.0022*fr_; Rl[:,2]-=.009*np.clip(1-np.arange(len(Rl))/16.,0,1)          # the fold covers the jacket's own edge, down to the button
    zg=top-.040; ig=int(np.argmax(Rl[:,2]>zg)); G0=Rl[ig]; dr=lambda d:np.array([math.cos(math.radians(d)),0,math.sin(math.radians(d))])
    O=.0045+th*.5; GA=-14.; Nt=lay(G0+dr(GA)*.040*wide,O); L1=lay(G0+dr(GA-4)*.078*wide,O); C1=lay(Nt+dr(44)*.033,O)
    H=zg-zb; E=[Rl[0],*[lay(np.array([Rl[0][0]+(L1[0]-Rl[0][0])*t+.008*math.sin(math.pi*t),Rl[int(ig*t)][1],zb+(L1[2]-zb)*t]),O) for t in (.2,.45,.72)],L1]; E=cat(E,60)
    nv=11; nu=44; vs=np.linspace(0,1,nv)**1.15; top_=np.array([np.interp(vs*1.,[0,np.linalg.norm(Nt-G0)/(np.linalg.norm(Nt-G0)+np.linalg.norm(L1-Nt)),1],[a_,b_,c_]) for a_,b_,c_ in zip(G0,Nt,L1)]).T
    Ra=res(Rl[:ig+1],nu); Ea=res(E,nu); LP=np.zeros((nu,nv,3))
    for i in range(nu):
        t=i/(nu-1); row=Ra[i]+(Ea[i]-Ra[i])*vs[:,None]; row+=(top_-(G0+(L1-G0)*vs[:,None]))*ss(.72,1,t)
        for j in range(nv): w_=np.linalg.norm(Ea[i]-Ra[i]); off=O+.0035*math.exp(-(vs[j]*w_/.012)**2)*min(1,w_/.02); p=lay(row[j],off) if j else Ra[i]+np.array([0,-.0015,0]); LP[i,j]=p*(1)+0
    for _ in range(3): LP[1:-1,1:-1]=.5*LP[1:-1,1:-1]+.125*(LP[:-2,1:-1]+LP[2:,1:-1]+LP[1:-1,:-2]+LP[1:-1,2:])
    # collar: stands inside, turns over at Rl, lies on the jacket
    Rb=res(Rl[ig:],nu); out=[]; cb=Rl[-1]; BK=lay(np.array([0,cb[1]+.03,cb[2]-.041]),O)
    def over(an_,w):
        i=int(np.argmin(np.abs(an-an_)+(N[:,2]<zg)*99)); p=Rl[i].copy(); d=np.array([math.sin(math.radians(an_)),-math.cos(math.radians(an_)),-.25]); d/=np.linalg.norm(d); q=p.copy()
        for _ in range(12): q=lay(q+d*w/12,O)
        return q
    Ec=cat([C1,over(84,.040),over(112,.0375),over(146,.037),BK,over(146,.037)*np.array([-1,1,1])],nu*8); Ec=res(Ec[:int(np.argmin(Ec[:,0]>.0005)) or len(Ec)],nu); Ec[-1,0]=0; ln=np.linalg.norm(Nt-G0); k_=ln/(ln+np.linalg.norm(C1-Nt)); fr=np.array([np.interp(vs,[0,k_,1],[a_,b_,c_]) for a_,b_,c_ in zip(G0,Nt,C1)]).T; CP=np.zeros((nu,nv+4,3)); Nb=res(N[ig:],nu)
    for i in range(nu):
        t=i/(nu-1); row=Rb[i]+(Ec[i]-Rb[i])*vs[:,None]; row+=(fr-(G0+(C1-G0)*vs[:,None]))*(1-ss(0,.30,t)); wd=np.linalg.norm(Ec[i]-Rb[i]); o_=np.array([*(Rb[i][:2]-c),0]); o_/=np.linalg.norm(o_)+1e-9; h=ss(.10,.45,t)
        for j in range(nv):
            p=row[j]+o_*.0075*math.sin(math.pi*min(1,vs[j]*1.0))**.7*h+np.array([0,0,.002])*h*math.exp(-(vs[j]/.12)**2)*(j>0); k=float(ss(.25,.72,vs[j])); p=lift(p,O+.0012) if j>1 or t<.1 else p; CP[i,j+4]=p*(1-k)+lay(p,O+.0010)*k
        for j in range(4): s_=(j+0)/4; CP[i,j]=(Nb[i]-o_*.004-np.array([0,0,.012]))*(1-s_)+(Rb[i]-o_*.0015)*s_
    for _ in range(2): CP[1:-1,5:-1]=.5*CP[1:-1,5:-1]+.125*(CP[:-2,5:-1]+CP[2:,5:-1]+CP[1:-1,4:-2]+CP[1:-1,6:])
    CP[-1,:,0]=0
    if os.environ.get('CPLOG'):
        for i in range(0,nu,3): q,n=near(CP[i,-1]); print('EDGE',i,CP[i,-1].round(3),'off mm',round(float((CP[i,-1]-q)@n*1000),1),'mid',round(float((CP[i,8]-near(CP[i,8])[0])@near(CP[i,8])[1]*1000),1),'n',n.round(2),'Ec',Ec[i].round(3),'Rb',Rb[i].round(3))
    # the jacket's own front edge tucks under the lapel
    ed=P[(P[:,1]<c[1]-.02)]; from scipy.spatial import cKDTree; dd,_=cKDTree(ed).query(V); k=np.clip(1-dd/.024,0,1)**1.1*ss(zb-.004,zb+.022,V[:,2])*(1-ss(zg-.02,zg+.01,V[:,2]))*(V[:,1]<c[1]); J.data=J.data.copy(); Mi=np.array(J.matrix_world.inverted()@a.matrix_world)[:3,:3]
    for i in np.where(k>.02)[0]: J.data.vertices[i].co=J.data.vertices[i].co+Vector(tuple(Mi@np.array([math.copysign(.0095,V[i,0])*k[i],.0045*k[i],0])))
    vsx,F,UV=[],[],[]
    def grid(Q,flip):
        b=len(vsx); m,n=Q.shape[:2]; vsx.extend(tuple(q) for q in Q.reshape(-1,3)); au=np.concatenate([np.zeros((1,n)),np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=2),0)]).mean(1); av=np.concatenate([np.zeros((m,1)),np.cumsum(np.linalg.norm(np.diff(Q,axis=1),axis=2),1)],1); UV.extend((float(av[i,j]),float(au[i])) for i in range(m) for j in range(n)) 
        for i in range(m-1):
            for j in range(n-1): q=(b+i*n+j,b+i*n+j+1,b+(i+1)*n+j+1,b+(i+1)*n+j); F.append(q[::-1] if flip else q)
    mir=np.array([-1,1,1]); grid(LP,True); grid(LP*mir+np.array([0,.0012,0]),False); CA=np.vstack([CP,(CP*mir)[::-1][1:]]); grid(CA,True)
    me=bpy.data.meshes.new('Tailored collar'); me.from_pydata(vsx,[],F); me.polygons.foreach_set('use_smooth',[True]*len(F)); uv=me.uv_layers.new(name='UVMap')
    for lp in me.loops: uv.data[lp.index].uv=UV[lp.vertex_index]
    for m in (J.data.materials if len(J.data.materials) else old.data.materials): me.materials.append(m)
    o=link(bpy.data.objects.new('Collar and lapels T',me)); o.parent=a; o.matrix_basis=Matrix.Identity(4); W=np.array(vsx); reweight(a,o,W,np.ones(len(W))); m=o.modifiers.new('Armature','ARMATURE'); m.object=a; m.use_deform_preserve_volume=True
    nl=2*LP.size//3; g=o.vertex_groups.new(name='fall'); nc=nv+4; ncol=CA.shape[0]
    for i in range(ncol):                                          # however the back bends, the collar's outer half rests on the jacket
        t=min(i,ncol-1-i)/(nu-1)
        for j in range(4,nc): k=float(ss(.35,.95,vs[j-4])*ss(.28,.50,t)); k>.01 and g.add([nl+i*nc+j],k,'REPLACE')
    w_=o.modifiers.new('rest','SHRINKWRAP'); w_.target=J; w_.wrap_method='NEAREST_SURFACEPOINT'; w_.wrap_mode='ABOVE_SURFACE'; w_.offset=.0036; w_.vertex_group='fall'; w_=o.modifiers.new('even','SMOOTH'); w_.factor=.5; w_.iterations=6; w_.vertex_group='fall'
    s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.0034; s.offset=0; b_=o.modifiers.new('b','SUBSURF'); b_.levels=1; b_.render_levels=2
    old.hide_render=True; old.hide_viewport=True; old['cut']=1; a['tailored']=1
    w=stiff(a,V,zb); reweight(a,J,V,w); g=J.vertex_groups.new(name='sim'); [g.add([i],float(1-w[i]),'REPLACE') for i in range(len(V))]
    e=spread(J,np.clip(w*(1-w)*6,0,1),9); g=J.vertex_groups.new(name='ease'); [g.add([int(i)],float(e[i]),'REPLACE') for i in np.where(e>.02)[0]]
    for nm,q in K.items():
        if nm.startswith(('Front band','Button','Breast pocket','Pocket','Patch pocket','Shoulder board','Board button')): X=co(a,q); wq=stiff(a,X,zb); wq=np.full(len(X),wq.mean()) if 'utton' in nm else wq; reweight(a,q,X,wq); g=q.vertex_groups.new(name='sim'); [g.add([i],float(1-wq[i]),'REPLACE') for i in range(len(X))]
        elif nm.startswith(('Shirt collar','Shirt front','Tie')): X=co(a,q); reweight(a,q,X,np.ones(len(X)))
    a.data.pose_position=keep; bpy.context.view_layer.update(); print('TAILORED',a.name,J.name,'neckline top',round(float(top),3),'button',round(float(zb),3),'stiff',round(float(w.mean()),2)); return o
