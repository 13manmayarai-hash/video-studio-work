# A leg never comes through her coat or skirt: wherever boot or knee stands further out than the cloth at that height, the cloth goes out with it, softly. Worked out once per outfit and kept in cloth/push_NAME.npz.
from kit import *
import numpy as np
from mathutils.bvhtree import BVHTree
DIR='/home/user/isdal/cloth'
def _bare(o,dg):
    ev=o.evaluated_get(dg); me=ev.to_mesh(); n=len(me.vertices); c=np.empty(n*3,np.float32); me.vertices.foreach_get('co',c); M=np.array(ev.matrix_world); ev.to_mesh_clear(); return c.reshape(-1,3)@M[:3,:3].T+M[:3,3]
def push(sk,name,cloth,legs,clear=.011,top=.80,also=(),arms=False):
    O=[bpy.data.objects.get(n) for n in cloth]; O=[o for o in O if o and o.data.shape_keys]; L=[bpy.data.objects.get(n) for n in legs]; L=[o for o in L if o]; p_=f'{DIR}/push_{name}.npz'
    if not O or not L: print('PUSH nothing to do',name); return
    if not os.path.exists(p_) or os.environ.get('REPUSH'):
        keep=sc().frame_current; off=[]
        for o in O+L:
            for m in o.modifiers:
                if m.type!='ARMATURE': off.append((m,m.show_viewport)); m.show_viewport=False
        hid=[(o,o.hide_viewport) for o in sc().objects if o.type in('MESH','CURVES') and o not in O+L]; [setattr(o,'hide_viewport',True) for o,_ in hid]; lh=[(o,o.hide_viewport) for o in O+L]; [setattr(o,'hide_viewport',False) for o in O+L]
        nk=len(O[0].data.shape_keys.key_blocks); F={}
        for f in range(1,nk+1):
            sc().frame_set(f); bpy.context.view_layer.update(); k=int(round(O[0].data.shape_keys.eval_time/10)); F.setdefault(min(k,nk-1),f)
        E={o.name:np.array([e.vertices[:] for e in o.data.edges]) for o in O}; R={o.name:np.zeros((nk,len(o.data.vertices)),np.float32) for o in O}; W={o.name:np.zeros((nk,len(o.data.vertices),3),np.float32) for o in O}; Mi={}
        for k,f in sorted(F.items()):
            sc().frame_set(f); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); T=[]
            for o in L:
                V=_bare(o,dg); P=[p.vertices[:] for p in o.data.polygons]; T.append(BVHTree.FromPolygons([tuple(v) for v in V],P))
            h=sk.matrix_world@sk.pose.bones['hips'].head
            if arms:                                                    # sleeves: away from the line of each forearm instead of away from the hips
                for o in O:
                    V=_bare(o,dg); Mw=sk.matrix_world
                    for sd in 'RL':
                        b=sk.pose.bones[f'farm.{sd}']; p0=np.array(Mw@b.head); p1=np.array(Mw@b.tail); ax=(p1-p0)/np.linalg.norm(p1-p0); ln=np.linalg.norm(p1-p0); q0=V-p0; t_=q0@ax; rd=q0-t_[:,None]*ax; r=np.linalg.norm(rd,axis=1); i=np.where((t_>-.07)&(t_<ln+.03)&(r<.085)&(r>1e-4))[0]
                        for j in i:
                            d=rd[j]/r[j]; v=V[j]; bb=0.
                            for t in T:
                                q=t.ray_cast(Vector(v+d*.10),Vector(-d),.10+clear)
                                if q[0] is not None and q[3]>1e-5: bb=max(bb,.10-q[3]+clear)
                            if bb>R[o.name][k,j]: R[o.name][k,j]=bb; W[o.name][k,j]=d
                continue
            for o in O:
                V=_bare(o,dg)
                if len(V)!=len(o.data.vertices): continue
                fl=min(0,V[:,2].min()); c=np.array((h.x,h.y)); i=np.where(V[:,2]<fl+top+.0 if False else V[:,2]<h.z-.18)[0]; D=V[i,:2]-c; r=np.linalg.norm(D,axis=1); D/=np.maximum(r,1e-6)[:,None]
                for j,d,v in zip(i,D,V[i]):
                    b=0.
                    for t in T:
                        q=t.ray_cast(Vector((v[0]+d[0]*.22,v[1]+d[1]*.22,v[2])),Vector((-d[0],-d[1],0)),.22+clear)
                        if q[0] is not None: b=max(b,.22-q[3]+clear)
                    R[o.name][k,j]=max(0,b); W[o.name][k,j,:2]=d
        out={}
        for o in O:
            a=R[o.name]; e=E[o.name]; n=a.shape[1]; deg=np.bincount(e.ravel(),minlength=n).astype(np.float32)
            a=np.minimum(a,.16); raw=a.copy()
            for _ in range(3): a=np.maximum(raw,.25*np.roll(a,1,0)+.5*a+.25*np.roll(a,-1,0)*1.)                    # soft in time
            for _ in range(26):                                                                                     # and soft along the cloth
                s=np.stack([np.bincount(e[:,0],a[k][e[:,1]],n)+np.bincount(e[:,1],a[k][e[:,0]],n) for k in range(len(a))])/np.maximum(deg,1); a=np.maximum(raw,s*.985)
            if arms:
                w=W[o.name]*raw[:,:,None]
                for _ in range(27):
                    s_=np.stack([np.stack([np.bincount(e[:,0],w[k][e[:,1],c_],n)+np.bincount(e[:,1],w[k][e[:,0],c_],n) for c_ in range(3)],1) for k in range(len(w))]); w=w+.5*s_/np.maximum(deg,1)[None,:,None]
                W[o.name]=(w/np.maximum(np.linalg.norm(w,axis=2),1e-9)[:,:,None]).astype(np.float32)
            w=W[o.name]; i=np.where((a>4e-4).any(0))[0]; d=w[:,i]; z=np.linalg.norm(d,axis=2)<.5; out[o.name+'|i']=i; out[o.name+'|a']=(a[:,i,None]*d).astype(np.float32); print('PUSH',name,o.name,'points',len(i),'most mm',round(float(raw.max()*1000)),'frames',len(F))
        np.savez_compressed(p_,**out); [setattr(m,'show_viewport',v) for m,v in off]; [setattr(o,'hide_viewport',v) for o,v in hid+lh]; sc().frame_set(keep); bpy.context.view_layer.update()
    Z=np.load(p_); main=None
    for o in O:
        if o.name+'|i' not in Z: continue
        i,a=Z[o.name+'|i'],Z[o.name+'|a']; Mi=np.array(o.matrix_world.inverted().to_3x3()); n=len(o.data.vertices); KB=o.data.shape_keys.key_blocks; base=np.empty(n*3,np.float32); KB[min(1,len(KB)-1)].data.foreach_get('co',base)
        for k,kb in enumerate(KB):
            if k>=len(a): break
            c=np.empty(n*3,np.float32); kb.data.foreach_get('co',c); c=c.reshape(-1,3); c[i]+=((a[k] if a.shape[2]==3 else np.c_[a[k],np.zeros(len(i))])@Mi.T).astype(np.float32); kb.data.foreach_set('co',c.ravel())
        if main is None: main=(o,base.reshape(-1,3),i,a)
    for nm in also:                                                 # stitching and buttons go along with the cloth they sit on
        o=bpy.data.objects.get(nm)
        if not o or not o.data.shape_keys or main is None: continue
        from scipy.spatial import cKDTree; mo_,mb,i,a=main; n=len(o.data.vertices); KB=o.data.shape_keys.key_blocks; b=np.empty(n*3,np.float32); KB[1].data.foreach_get('co',b); Mw=np.array((mo_.matrix_world.inverted()@o.matrix_world)); q=b.reshape(-1,3)@Mw[:3,:3].T+Mw[:3,3]; full=np.zeros((a.shape[0],len(mb),2),np.float32); full[:,i]=a; _,nn=cKDTree(mb).query(q); Mi=np.array(o.matrix_world.inverted().to_3x3())
        for k,kb in enumerate(KB):
            if k>=len(full): break
            c=np.empty(n*3,np.float32); kb.data.foreach_get('co',c); kb.data.foreach_set('co',(c.reshape(-1,3)+np.c_[full[k][nn],np.zeros(n)].astype(np.float32)@Mi.T.astype(np.float32)).ravel())
def hems(cloth):
    """her wide sleeves were cut with an arch at the inner side of the hem, so the forearm stood outside them: every hem is one even ring now, in every cloth frame, with its pale edge all the way round"""
    o=bpy.data.objects.get(cloth)
    if not o or not o.data.shape_keys: return
    KB=o.data.shape_keys.key_blocks; n=len(o.data.vertices); cnt={}
    def co(kb): c=np.empty(n*3,np.float32); kb.data.foreach_get('co',c); return c.reshape(-1,3).astype(float)
    for p in o.data.polygons:
        for e in p.edge_keys: cnt[e]=cnt.get(e,0)+1
    E=np.array([e.vertices[:] for e in o.data.edges]); lab=np.arange(n); adj={}
    while 1:
        m=lab.copy(); np.minimum.at(m,E[:,0],lab[E[:,1]]); np.minimum.at(m,E[:,1],lab[E[:,0]])
        if (m==lab).all(): break
        lab=m[m]
    V=co(KB[0]); bd=np.array([e for e,c in cnt.items() if c==1]); bv=np.unique(bd); BA=o.data.attributes.get('band'); ba=np.zeros(n,np.float32); BA and BA.data.foreach_get('value',ba); S=[]
    for q in np.unique(lab):
        I=np.where(lab==q)[0]
        if len(I)>n*.3: continue
        H=np.array([v for v in bv if lab[v]==q and V[v,2]<V[I,2].mean()]); top=I[V[I,2]>V[I,2].max()-.06]; G=H.copy()
        for _ in range(12):                                         # the plane through the part of the hem that was never cut
            A=np.c_[V[G,:2],np.ones(len(G))]; c=np.linalg.lstsq(A,V[G,2],rcond=None)[0]; r=V[H,2]-np.c_[V[H,:2],np.ones(len(H))]@c; G2=H[r<max(.0035,np.quantile(r,.45))]
            if len(G2)<16 or set(G2)==set(G): break
            G=G2
        d2=((V[I][:,None]-V[H][None])**2).sum(2); hn=d2.argmin(1); ds=np.sqrt(d2.min(1)); 
        loc=-np.ones(n,int); loc[I]=np.arange(len(I)); eb=bd[np.isin(bd[:,0],H)]; ei=E[(lab[E[:,0]]==q)]; isH=np.isin(I,H); ei=ei[~(np.isin(ei[:,0],H)|np.isin(ei[:,1],H))|False]; em=E[lab[E[:,0]]==q]
        src=np.r_[em[:,0],em[:,1]]; dst=np.r_[em[:,1],em[:,0]]; kp=~np.isin(src,H); src,dst=np.r_[src[kp],eb[:,0],eb[:,1]],np.r_[dst[kp],eb[:,1],eb[:,0]]; src,dst=loc[src],loc[dst]; dg_=np.bincount(src,minlength=len(I)).clip(1)[:,None]      # hem points only follow the hem, the others all their neighbours
        mv_=H[~np.isin(H,G)]; dm=np.sqrt(((V[I][:,None]-V[mv_][None])**2).sum(2).min(1)) if len(mv_) else np.ones(len(I)); kw=np.clip(1-dm/.045,0,1)[:,None]**.5; TP=(src,dst,dg_,kw,isH)
        S.append((I,H,G,top,hn,ds,TP)); print('HEM',cloth,len(I),'hem',len(H),'kept',len(G),'arch mm',round(float(r.max()*1000)))
    for k,kb in enumerate(KB):
        P=co(kb)
        for a,(I,H,G,top,hn,ds,TP) in enumerate(S):
            g=P[G]; c0=g.mean(0); _,_,vt=np.linalg.svd(g-c0); nn=vt[2]; ax=c0-P[top].mean(0); ax/=np.linalg.norm(ax); nn=nn if nn@ax>0 else -nn; w=-((P[H]-c0)@nn)/(nn@ax); w=np.maximum(w,0)+.0; w[np.isin(H,G)]=0
            idx=np.argsort(np.arctan2(*( (P[H]-P[H].mean(0))@np.linalg.svd(np.eye(3)-np.outer(ax,ax))[0][:,:2]).T)); u=w[idx]
            for _ in range(3): u=np.maximum(u,0)*.5+.25*np.roll(u,1)+.25*np.roll(u,-1)
            w[idx]=u; f=np.clip(1-ds/.17,0,1); f=f*f*(3-2*f); P[I]+=(w[hn]*f)[:,None]*ax
            src,dst,dg_,kw,isH=TP; X=P[I]
            for _ in range(40):
                A_=np.stack([np.bincount(src,X[dst][:,c_],len(I)) for c_ in range(3)],1)/dg_; X=X+.6*kw*(A_-X); hx=(X[isH]-c0)@nn; X[isH]-=(hx*(kw[isH,0]>0))[:,None]*nn
            P[I]=X
            if k==1 and BA:
                h=-((P[I]-c0)@nn)/(nn@ax); good=np.isin(hn,np.where(np.isin(H,G))[0]); ii=np.argsort(h[good]); hb=h[good][ii]; bb=ba[I][good][ii]; kk=np.arange(0,.10,.004); mv=np.array([np.median(bb[abs(hb-x)<.004]) if (abs(hb-x)<.004).any() else np.nan for x in kk]); ok=~np.isnan(mv); ba[I]=np.where(good&(TP[3][:,0]<=0),ba[I],np.interp(h,kk[ok],mv[ok]))
        kb.data.foreach_set('co',P.astype(np.float32).ravel())
    BA and BA.data.foreach_set('value',ba); o.data.update()
def coatwalk(a,nf,coats=('Overcoat','Winter coat'),follow=('Front band','Front edge','Button','Pocket flap','Back strap'),legs=('Trousers',),clear=.012,step=2,also=()):
    """a walking man's long coat: worked out for every second frame from the walk itself, so a thigh or knee lifts the coat front instead of coming through it"""
    obs=[o for o in a.children_recursive if o.type=='MESH' and not o.hide_render]; nm=lambda o,S: o.name.split('.')[0] in S or any(o.name.startswith(s) for s in S if s=='Button' or s=='Pocket flap')
    O=[o for o in obs if nm(o,coats)]; G=[o for o in obs if nm(o,follow)]; L=[o for o in obs if nm(o,legs)]
    if not O or not L: print('COATWALK nothing',a.name); return
    from scipy.spatial import cKDTree
    FR=list(range(1,nf+1,step))+([nf] if (nf-1)%step else []); keep=sc().frame_current; off=[]
    for o in O+G+L:
        for m in o.modifiers:
            if m.type!='ARMATURE': off.append((m,m.show_viewport)); m.show_viewport=False
    hid=[(o,o.hide_viewport) for o in sc().objects if o.type in('MESH','CURVES') and o not in O+G+L]; [setattr(o,'hide_viewport',True) for o,_ in hid]
    V={o.name:[] for o in O+G}; P={o.name:[] for o in O}; D={o.name:[] for o in O}
    for f in FR:
        sc().frame_set(f); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); T=[BVHTree.FromPolygons([tuple(v) for v in _bare(o,dg)],[p.vertices[:] for p in o.data.polygons]) for o in L]; h=a.matrix_world@a.pose.bones['hips'].head
        for o in O+G: V[o.name].append(_bare(o,dg))
        for o in O:
            v=V[o.name][-1]; n=len(v); r=np.zeros(n); w=np.zeros((n,2)); c=np.array((h.x,h.y)); i=np.where(v[:,2]<h.z-.02)[0]; d=v[i,:2]-c; d/=np.maximum(np.linalg.norm(d,axis=1),1e-6)[:,None]
            for j,dd in zip(i,d):
                q0=Vector((v[j,0]+dd[0]*.30,v[j,1]+dd[1]*.30,v[j,2])); dr=Vector((-dd[0],-dd[1],0))
                for t in T:
                    q=t.ray_cast(q0,dr,.30+clear)
                    if q[0] is not None: r[j]=max(r[j],.30-q[3]+clear)
                w[j]=dd
            P[o.name].append(r); D[o.name].append(w)
    disp={}
    for o in O:
        e=np.array([x.vertices[:] for x in o.data.edges]); A=np.minimum(np.array(P[o.name]),.24); raw=A.copy(); n=A.shape[1]; dgr=np.bincount(e.ravel(),minlength=n).clip(1)
        for _ in range(2): A=np.maximum(raw,.25*np.roll(A,1,0)+.5*A+.25*np.roll(A,-1,0))
        for _ in range(60): s=np.stack([np.bincount(e[:,0],A[k][e[:,1]],n)+np.bincount(e[:,1],A[k][e[:,0]],n) for k in range(len(A))])/dgr; A=np.maximum(raw,s*.99)
        for _ in range(6): s=np.stack([np.bincount(e[:,0],A[k][e[:,1]],n)+np.bincount(e[:,1],A[k][e[:,0]],n) for k in range(len(A))])/dgr; A=.5*A+.5*s
        disp[o.name]=np.concatenate([A[:,:,None]*np.array(D[o.name]),np.zeros((*A.shape,1))],2); print('COATWALK',o.name,'most mm',round(float(raw.max()*1000)),'frames',len(FR))
    main=O[0]; kd=[cKDTree(x) for x in V[main.name]]
    for o in O+G:
        mods=[m for m in o.modifiers if m.type=='ARMATURE']; X=[V[o.name][k]+(disp[o.name][k] if o in O else disp[main.name][k][kd[k].query(V[o.name][k])[1]]) for k in range(len(FR))]
        if o.data.shape_keys: o.shape_key_clear()
        o.data=o.data.copy(); [o.modifiers.remove(m) for m in mods]; o.parent=None; o.matrix_world=Matrix.Identity(4); o.data.vertices.foreach_set('co',X[0].astype(np.float32).ravel()); o.shape_key_add(name='Basis')
        for x in X[1:]: kb=o.shape_key_add(name='w'); kb.data.foreach_set('co',x.astype(np.float32).ravel())
        K=o.data.shape_keys; K.use_relative=False; K.eval_time=0; 
        for k,f in enumerate(FR): K.eval_time=k*10.; K.keyframe_insert('eval_time',frame=f)
        linear(K); o.data.update(); a['loose']=list(a.get('loose',[]))+[o.name]
    [setattr(m,'show_viewport',v) for m,v in off]; [setattr(o,'hide_viewport',v) for o,v in hid]; sc().frame_set(keep); bpy.context.view_layer.update()
