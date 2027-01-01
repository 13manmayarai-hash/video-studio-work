# The packed suitcase of shot 46: every garment is a folded sheet of cloth that is dropped into the case and settles on the ones below it, then the pile
# is pressed once, as a closed lid does. After a museum photograph of a packed case: clothes fill it to the edges, soft and a little rumpled.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
import numpy as np
OUTF=os.environ.get('CLOTHDIR',f'{ROOT}/cloth')+'/46_pack.npz'; IW,ID,Z0,IH=.602,.402,.0085,.135
def sheet(w,d,layers,gap=.007,res=.0075,seed=1,jit=.006):
    """cloth folded back and forth. returns points, faces, uv in metres"""
    r=np.random.default_rng(seed); R=gap/2; arc=math.pi*R; seg=w+arc; L=layers*w+(layers-1)*arc; nx=int(L/res); ny=int(d/res); s=np.linspace(0,L,nx+1); X=np.zeros(nx+1); Z=np.zeros(nx+1); of=r.uniform(-jit,jit,layers+1)
    for i,q in enumerate(s):
        k=min(int(q//seg),layers-1); t=q-k*seg; sg=1 if k%2==0 else -1
        if t<=w: x=t if sg>0 else w-t; z=k*gap
        else: a=(t-w)/R; x=(w if sg>0 else 0)+sg*R*math.sin(a); z=k*gap+R*(1-math.cos(a))
        X[i]=x; Z[i]=z
    y=np.linspace(-d/2,d/2,ny+1); P=np.zeros((nx+1,ny+1,3)); P[:,:,0]=(X-w/2)[:,None]; P[:,:,1]=y[None]+ (of[np.minimum((s//seg).astype(int),layers)])[:,None]; P[:,:,2]=Z[:,None]+r.normal(size=(nx+1,ny+1))*.0003; i=np.arange(nx)[:,None]*(ny+1)+np.arange(ny)[None]; F=np.stack([i,i+ny+1,i+ny+2,i+1],-1).reshape(-1,4); U=np.stack(np.broadcast_arrays(s[:,None],y[None]),-1).reshape(-1,2); return P.reshape(-1,3),F,U
def mesh(name,P,F):
    me=bpy.data.meshes.new(name); me.from_pydata(P.tolist(),[],F.tolist()); me.update(); return link(bpy.data.objects.new(name,me))
def rot(P,rz,tilt=(0,0)): return P@np.array((Matrix.Rotation(math.radians(rz),3,'Z')@Matrix.Rotation(math.radians(tilt[0]),3,'X')@Matrix.Rotation(math.radians(tilt[1]),3,'Y'))).T
#      name       w    d   layers gap   x     y    rz  tilt   mass stiff bend  thickness
G=[('trousers',.50,.355,3,.008,-.020,.005,1,(3,-2),.30,18,2.5,.0020),('dress',.285,.360,4,.0075,-.150,.004,-3,(-4,3),.20,12,.9,.0014),('blouse',.265,.350,5,.0060,.150,-.006,4,(4,-3),.12,9,.35,.0010),('cardigan',.270,.180,3,.0105,.150,-.095,-5,(5,2),.34,14,3.,.0032),('jumper',.330,.300,3,.0115,-.035,-.030,7,(-5,-4),.36,14,3.2,.0036),('scarf',.330,.330,1,.0060,.190,.105,34,(14,18),.08,6,.08,.0007)]
def run():
    bpy.ops.wm.read_factory_settings(use_empty=True); s=sc(); t=.02; b=MB(); m=flat('x',(.5,.5,.5)); fr=[]
    a,c,z,h=IW/2,ID/2,Z0,.42; tray=mesh('Tray',np.array([[-a,-c,z],[a,-c,z],[a,c,z],[-a,c,z],[-a,-c,h],[a,-c,h],[a,c,h],[-a,c,h]],float),np.array([[0,1,2,3],[0,4,5,1],[1,5,6,2],[2,6,7,3],[3,7,4,0]]))
    def coll(o,th=.0012): o.modifiers.new('c','COLLISION'); o.collision.thickness_outer=th; o.collision.thickness_inner=.008; o.collision.cloth_friction=12
    coll(tray); done={}
    pl=mesh('Lid',np.array([[-.29,-.19,0],[.29,-.19,0],[.29,.19,0],[-.29,.19,0]],float),np.array([[3,2,1,0]]))
    import time
    for k,(n,w,d,la,gap,x,y,rz,tl,ms,st,bd,th) in enumerate(G):
        t0=time.time(); P,F,U=sheet(w,d,la,gap,.0075 if n!='scarf' else .006,k+3); 
        if n=='scarf': q=P.copy(); P[:,2]+=.030*np.sin(q[:,0]*26+1)*np.cos(q[:,1]*21)+.02*np.sin(q[:,1]*33); P[:,0]*=.62; P[:,1]*=.62
        P=rot(P,rz,tl); top=max((v[2] for a in done.values() for v in a[0][np.abs(a[0][:,0]-x)<w/2]),default=Z0) if done else Z0; P+=np.array([x,y,0]); P[:,0]=np.clip(P[:,0],-IW/2+.004,IW/2-.004); P[:,1]=np.clip(P[:,1],-ID/2+.004,ID/2-.004); P[:,2]+=top+.012-P[:,2].min(); o=mesh(n,P,F); o.data.polygons.foreach_set('use_smooth',[True]*len(F)); c=o.modifiers.new('Cloth','CLOTH'); S=c.settings; S.quality=9; S.mass=ms*.9; S.air_damping=1.5; S.tension_stiffness=S.compression_stiffness=st; S.shear_stiffness=st*.35; S.bending_stiffness=bd; S.tension_damping=S.compression_damping=6; S.bending_damping=.6; K=c.collision_settings; K.collision_quality=4; K.distance_min=max(.0012,th*.55); K.use_self_collision=True; K.self_distance_min=max(.0012,th*.6); K.self_friction=8
        N=46; pr=n in('jumper',); s.frame_start=1; s.frame_end=N+ (26 if pr else 0); c.point_cache.frame_start=1; c.point_cache.frame_end=s.frame_end
        if pr and 'COLLISION' not in [q.type for q in pl.modifiers]: coll(pl,.002)
        pl.location=(0,0,.6); pl.animation_data_clear()
        if pr:
            for f,z in ((1,.6),(40,.30),(58,Z0+.082),(64,Z0+.082),(72,.30)): pl.location=(0,0,z); pl.keyframe_insert('location',frame=f)
        for f in range(1,s.frame_end+1): s.frame_set(f)
        ev=o.evaluated_get(bpy.context.evaluated_depsgraph_get()); me=ev.to_mesh(); V=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',V); ev.to_mesh_clear(); V=V.reshape(-1,3).copy(); o.modifiers.clear(); o.data.vertices.foreach_set('co',V.ravel()); o.data.update(); coll(o,max(.0012,th*.5)); done[n]=(V,F,U,th); print('PACKED',n,len(V),'top',round(float(V[:,2].max())*1000),'mm',round(time.time()-t0),'s',flush=True)
        os.makedirs(os.path.dirname(OUTF),exist_ok=True); np.savez(OUTF,**{f'{a}_{b}':v for a,q in done.items() for b,v in zip('VFUt',q)})
if __name__=='__main__': run()
def jumper_neck(o,mat,cx=0.,cy=.10,w=.085):
    """ribbed neckband lying on the folded jumper"""
    pass
CR=dict(cardigan=(.050,.016),scarf=(.035,.006),dress=(.045,.007),blouse=(.040,.008))
def settle(z,names,up=.046):
    """lifts each garment clear of the pile below it (height map of the pile), so no cloth shows through another; the pile sits on a full lower layer"""
    from scipy import ndimage as nd
    C=.006; X0,Y0=-IW/2-.03,-ID/2-.03; nx,ny=int((IW+.06)/C)+1,int((ID+.06)/C)+1; H=np.full((nx,ny),-1.); H[:]=Z0; out={}
    for n in names:
        V=z[n+'_V'].astype(float).copy(); t=float(z[n+'_t']); F=z[n+'_F']; D=np.vstack([V,V[F].mean(1),*[(V[F[:,k]]+V[F[:,(k+1)%4]])/2 for k in range(4)]]); ij=lambda Q:(np.clip(((Q[:,0]-X0)/C).round().astype(int),0,nx-1),np.clip(((Q[:,1]-Y0)/C).round().astype(int),0,ny-1))
        for it in range(3):
            D=np.vstack([V,V[F].mean(1),*[(V[F[:,k]]+V[F[:,(k+1)%4]])/2 for k in range(4)]]); i,j=ij(D); L=np.full((nx,ny),9.); np.minimum.at(L,(i,j),D[:,2]); d=np.where(L<8,H+t*1.6+.0016-L,0.); d=np.maximum(d,0); d=nd.maximum_filter(d,5); d=np.maximum(nd.gaussian_filter(d,2.4),nd.gaussian_filter(d,1.)); V[:,2]+=nd.map_coordinates(d,[(V[:,0]-X0)/C,(V[:,1]-Y0)/C],order=1,mode='nearest')
        i,j=ij(np.vstack([V,V[F].mean(1)])); T=np.full((nx,ny),-1.); np.maximum.at(T,(i,j),np.vstack([V,V[F].mean(1)])[:,2]); T=nd.maximum_filter(T,3); H=np.maximum(H,T+t*.8); V[:,2]+=up; out[n]=V
    return out
def under(mat,up=.046):
    """the full layer below: a thick folded coat that fills the tray to its edges"""
    nx,ny=150,100; x=np.linspace(-IW/2+.004,IW/2-.004,nx); y=np.linspace(-ID/2+.004,ID/2-.004,ny); X,Y=np.meshgrid(x,y,indexing='ij'); r=np.random.default_rng(4); from scipy import ndimage as nd
    e=np.minimum(IW/2-np.abs(X),ID/2-np.abs(Y)); Z=Z0+up-.004-.030*np.exp(-np.maximum(e-.003,0)/.012)+nd.gaussian_filter(r.normal(size=X.shape),6)*.045+.007*np.exp(-((X*.35+Y+.03+.02*np.sin(X*9))/.012)**2)+.006*np.exp(-((X-.9*Y-.14)/.010)**2); P=np.stack([X,Y,Z],-1).reshape(-1,3); i=np.arange(nx-1)[:,None]*ny+np.arange(ny-1)[None]; F=np.stack([i,i+ny,i+ny+1,i+1],-1).reshape(-1,4); o=mesh('Pack coat',P,F); u=o.data.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',P[F.ravel()][:,:2].astype(np.float32).ravel()); o.data.polygons.foreach_set('use_smooth',[True]*len(F)); o.data.materials.append(mat); return o
def place(parent=None):
    """the settled pile as finished garments, for the shot"""
    import garments as Gm, bmesh
    z=np.load(OUTF); M=dict(trousers=Gm.wool('pkA',(.040,.043,.055)),dress=None,blouse=flat('pkBl',(.60,.56,.47),.80,noise=.10,nscale=40,bump=.35,spec=.25),cardigan=Gm.knitted('pkCa',(.26,.20,.115),.0030),jumper=Gm.knitted('pkJ',(.30,.040,.032),.0042),scarf=pbr('quatrefoil_jacquard_fabric',9.0,(.10,.22,.33),rough=.82,sat=.7,bump=.2,key='pkS')); out=[]
    pl=bpy.data.materials.new('pkPlaid'); pl.use_nodes=True; N=pl.node_tree.nodes; L=pl.node_tree.links; b=N['Principled BSDF']; b.inputs['Roughness'].default_value=.92; b.inputs['Sheen Weight'].default_value=.25; uv=N.new('ShaderNodeUVMap'); sp=N.new('ShaderNodeSeparateXYZ'); L.new(uv.outputs[0],sp.inputs[0])
    def band(sock,per,lo,hi,off=0.):
        a=N.new('ShaderNodeMath'); a.operation='MULTIPLY_ADD'; a.inputs[1].default_value=1/per; a.inputs[2].default_value=off+100; L.new(sock,a.inputs[0]); f=N.new('ShaderNodeMath'); f.operation='FRACT'; L.new(a.outputs[0],f.inputs[0]); g=N.new('ShaderNodeMath'); g.operation='COMPARE'; g.inputs[1].default_value=(lo+hi)/2; g.inputs[2].default_value=(hi-lo)/2; L.new(f.outputs[0],g.inputs[0]); return g.outputs[0]
    col=None; base=(.36,.29,.17,1)
    for sock,per,lo,hi,c,fac in ((sp.outputs[0],.056,.0,.42,(.10,.13,.075,1),.62),(sp.outputs[1],.056,.0,.42,(.10,.13,.075,1),.62),(sp.outputs[0],.056,.66,.72,(.40,.055,.030,1),.75),(sp.outputs[1],.056,.66,.72,(.40,.055,.030,1),.75)):
        mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; k=N.new('ShaderNodeMath'); k.operation='MULTIPLY'; k.inputs[1].default_value=fac; L.new(band(sock,per,lo,hi),k.inputs[0]); L.new(k.outputs[0],mx.inputs[0]); mx.inputs[7].default_value=c
        if col: L.new(col,mx.inputs[6])
        else: mx.inputs[6].default_value=base
        col=mx.outputs[2]
    L.new(col,b.inputs['Base Color']); nw=N.new('ShaderNodeTexNoise'); nw.inputs['Scale'].default_value=900; bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.35; bp.inputs['Distance'].default_value=.0006; tc=N.new('ShaderNodeTexCoord'); L.new(tc.outputs['Object'],nw.inputs['Vector']); L.new(nw.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal']); M['dress']=pl
    names=[g[0] for g in G if g[0]+'_V' in z]; S_=settle(z,names); q=under(M['trousers']); q.parent=parent; out.append(q)
    for n in names:
        V,F,U,t=S_[n],z[n+'_F'],z[n+'_U'],float(z[n+'_t']); o=mesh('Pack '+n,V,F); u=o.data.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',U[F.ravel()].astype(np.float32).ravel()); o.data.polygons.foreach_set('use_smooth',[True]*len(F)); o.data.materials.append(M[n]); s=o.modifiers.new('sm','SMOOTH'); s.factor=.5; s.iterations=3; s=o.modifiers.new('t','SOLIDIFY'); s.thickness=t; s.offset=0; s=o.modifiers.new('s','SUBSURF'); s.levels=1; s.render_levels=2; o.parent=parent; out.append(o)
        if n in CR:
            tx=bpy.data.textures.new('cr'+n,'CLOUDS'); tx.noise_scale=CR[n][0]; tx.noise_depth=2; dm=o.modifiers.new('cr','DISPLACE'); dm.texture=tx; dm.strength=CR[n][1]; dm.mid_level=.5; dm.texture_coords='GLOBAL'; bpy.context.view_layer.objects.active=o; o.modifiers.move(len(o.modifiers)-1,0)
    return out
