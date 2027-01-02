# Shared kit for the Isdal Woman film: materials, mesh building, assets, light, fog, camera, render.
import bpy, os, math, random, glob
from mathutils import Vector, Matrix, Euler
ROOT=os.environ.get('ISDAL_ROOT','/home/user/isdal'); A=f'{ROOT}/assets'
def sc(): return bpy.context.scene
def link(o,col=None): (col or sc().collection).objects.link(o); return o
def img(p,cs='sRGB'):
    i=bpy.data.images.load(p,check_existing=True)
    if cs!='sRGB': i.colorspace_settings.name=cs
    return i
_m={}
def _tex(name):
    d=f'{A}/tex/{name}/textures'; fs=sorted(os.listdir(d))
    def f(*ks):
        for k in ks:
            for x in fs:
                if k in x.lower(): return f'{d}/{x}'
    return dict(diff=f('diff','_col','albedo'),rough=f('rough','_arm'),nor=f('nor_gl','nor_'),disp=f('disp','height'))
def pbr(name,scale=1.0,tint=None,rough=1.0,bump=1.0,sat=1.0,val=1.0,coat=0.0,key=None,rot=0,blend='MULTIPLY',tintf=1.0,spec=0.5):
    """scale = texture repeats per metre of UV"""
    k=(name,scale,tint,rough,bump,sat,val,coat,key,rot,blend,tintf)
    if k in _m:
        try: _m[k].name; return _m[k]
        except ReferenceError: pass
    t=_tex(name); m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=N['Principled BSDF']
    tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=(scale,)*3; mp.inputs['Rotation'].default_value[2]=math.radians(rot); L.new(tc.outputs['UV'],mp.inputs['Vector'])
    def T(p,cs):
        n=N.new('ShaderNodeTexImage'); n.image=img(p,cs); L.new(mp.outputs[0],n.inputs[0]); return n
    d=T(t['diff'],'sRGB'); out=d.outputs[0]
    if sat!=1 or val!=1:
        h=N.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value=sat; h.inputs['Value'].default_value=val; L.new(out,h.inputs['Color']); out=h.outputs[0]
    if tint:
        x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type=blend; x.inputs[0].default_value=tintf; x.inputs[7].default_value=(*tint,1); L.new(out,x.inputs[6]); out=x.outputs[2]
    L.new(out,b.inputs['Base Color']); b.inputs['Specular IOR Level'].default_value=spec
    if t['rough']:
        r=T(t['rough'],'Non-Color'); ro=r.outputs[0]
        if '_arm' in t['rough'].lower(): s=N.new('ShaderNodeSeparateColor'); L.new(ro,s.inputs[0]); ro=s.outputs[1]
        mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; mu.inputs[1].default_value=rough; mu.use_clamp=True; L.new(ro,mu.inputs[0]); L.new(mu.outputs[0],b.inputs['Roughness'])
    if t['nor']:
        n=T(t['nor'],'Non-Color'); nm=N.new('ShaderNodeNormalMap'); nm.inputs['Strength'].default_value=bump; L.new(n.outputs[0],nm.inputs['Color']); L.new(nm.outputs[0],b.inputs['Normal'])
    b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=0.12
    _m[k]=m; return m
def flat(name,col,rough=0.5,metal=0.0,emit=0.0,ecol=None,trans=0.0,coat=0.0,spec=0.5,noise=0.0,nscale=60,bump=0.0):
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=N['Principled BSDF']
    b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal; b.inputs['Transmission Weight'].default_value=trans; b.inputs['Coat Weight'].default_value=coat; b.inputs['Specular IOR Level'].default_value=spec
    if emit: b.inputs['Emission Color'].default_value=(*(ecol or col),1); b.inputs['Emission Strength'].default_value=emit
    if noise or bump:
        tc=N.new('ShaderNodeTexCoord'); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=nscale; n.inputs['Detail'].default_value=8; L.new(tc.outputs['Object'],n.inputs['Vector'])
        if noise:
            r=N.new('ShaderNodeMapRange'); r.inputs[3].default_value=max(0,rough-noise); r.inputs[4].default_value=min(1,rough+noise); r.inputs[1].default_value=.3; r.inputs[2].default_value=.7; L.new(n.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs['Roughness'])
        if bump:
            bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.002; L.new(n.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    return m
def picture(name,path,rough=0.8,bump=0.0,emit=0.0,spec=0.3):
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=N['Principled BSDF']; t=N.new('ShaderNodeTexImage'); t.image=img(path); t.extension='EXTEND'
    L.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=spec
    if emit: L.new(t.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=emit
    if bump:
        n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=180; n.inputs['Detail'].default_value=6; bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.001; L.new(n.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],b.inputs['Normal'])
    return m
def glass(name='Glass',rough=0.02,tint=(.9,.95,.95)):
    """thin window glass: see-through with a fresnel reflection, no refraction noise"""
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; N.remove(N['Principled BSDF'])
    f=N.new('ShaderNodeFresnel'); f.inputs[0].default_value=1.5; g=N.new('ShaderNodeBsdfAnisotropic'); g.inputs['Roughness'].default_value=rough; t=N.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(*tint,1); x=N.new('ShaderNodeMixShader')
    L.new(f.outputs[0],x.inputs[0]); L.new(t.outputs[0],x.inputs[1]); L.new(g.outputs[0],x.inputs[2]); L.new(x.outputs[0],N['Material Output'].inputs['Surface']); return m

class MB:
    """mesh builder: boxes and quads in a local frame, UVs in metres along the grain"""
    def __init__(s,f=None): s.v=[];s.f=[];s.uv=[];s.mi=[];s.mats=[];s.fr=f or (lambda p:p)
    def m(s,mat):
        if mat not in s.mats: s.mats.append(mat)
        return s.mats.index(mat)
    def quad(s,pts,mat,uv=None):
        i=len(s.v); s.v+= [s.fr(p) for p in pts]; s.f.append(tuple(range(i,i+len(pts)))); s.mi.append(s.m(mat)); s.uv.append(uv or ([(0,0),(1,0),(1,1),(0,1)][:len(pts)] if len(pts)<5 else [(p[0]+p[1],p[2]) for p in pts]))
    def box(s,lo,hi,mat,grain=0,taper=None):
        """grain axis: which axis the texture runs along. taper: extra outwards push (axis1) at the bottom, for lapped boards"""
        x0,y0,z0=lo;x1,y1,z1=hi; t=taper or 0
        P=[(x0,y0,z0),(x1,y0,z0),(x1,y1+t,z0),(x0,y1+t,z0),(x0,y0,z1),(x1,y0,z1),(x1,y1,z1),(x0,y1,z1)]
        ou,ov=random.random()*7,random.random()*7
        for q,(a,b) in (((0,3,2,1),(0,1)),((4,5,6,7),(0,1)),((0,1,5,4),(0,2)),((3,7,6,2),(0,2)),((0,4,7,3),(1,2)),((1,2,6,5),(1,2))):
            if grain in (a,b): g=grain; o=b if g==a else a
            else: g,o=a,b
            s.quad([P[i] for i in q],mat,[(P[i][g]+ou,P[i][o]+ov) for i in q])
    def cyl(s,a,b,r,mat,n=12,r2=None):
        a,b=Vector(a),Vector(b); d=(b-a); L=d.length; q=d.to_track_quat('Z','Y'); r2=r if r2 is None else r2
        ring=lambda c,rr:[c+q@Vector((math.cos(2*math.pi*i/n)*rr,math.sin(2*math.pi*i/n)*rr,0)) for i in range(n)]
        A_,B_=ring(a,r),ring(b,r2)
        for i in range(n):
            j=(i+1)%n; s.quad([tuple(A_[i]),tuple(A_[j]),tuple(B_[j]),tuple(B_[i])],mat,[(0,i/n*6.28*r),(0,(i+1)/n*6.28*r),(L,(i+1)/n*6.28*r),(L,i/n*6.28*r)])
        s.quad([tuple(p) for p in reversed(A_)],mat,[(0,0)]*n); s.quad([tuple(p) for p in B_],mat,[(0,0)]*n)
    def obj(s,name,bevel=0,smooth=False,col=None):
        me=bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in s.v],[],s.f); u=me.uv_layers.new(name='UVMap')
        fl=[c for q in s.uv for p in q for c in p]; u.data.foreach_set('uv',fl); me.polygons.foreach_set('material_index',s.mi)
        for m in s.mats: me.materials.append(m)
        import bmesh
        bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces) if not getattr(s,'keepn',0) else None; bm.to_mesh(me); bm.free()
        o=link(bpy.data.objects.new(name,me),col)
        if bevel: b=o.modifiers.new('b','BEVEL'); b.width=bevel; b.segments=2; b.limit_method='ANGLE'
        if smooth: me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
        return o

_lib={}
def asset(name,loc=(0,0,0),rot=0,scale=1.0,pick=None,ground=False,origin='base'):
    """place a Poly Haven model; returns the parent empty. pick = substring of the object to use when a file holds a set"""
    key=(name,pick)
    if key not in _lib:
        p=f'{A}/models/{name}/{name}.blend'
        with bpy.data.libraries.load(p,link=False) as (a,b): b.objects=list(a.objects); b.collections=[]
        obs=[o for o in b.objects if o and o.type=='MESH' and not any(k in o.name for k in('LOD1','LOD2','LOD3')) and not any(m.type=='NODES' for m in o.modifiers)]
        if pick is not None: obs=[o for o in obs if pick in o.name] if isinstance(pick,str) else [sorted(obs,key=lambda o:o.name)[pick]]
        _lib[key]=obs
        # paths in the file are relative to the asset folder
        for i in bpy.data.images:
            if i.filepath.startswith('//') and not os.path.exists(bpy.path.abspath(i.filepath)):
                q=f'{A}/models/{name}/{i.filepath[2:]}'.replace('\\','/')
                if os.path.exists(q): i.filepath=q
                else:
                    c=glob.glob(f'{A}/models/{name}/**/{os.path.basename(q)}',recursive=True)
                    if c: i.filepath=c[0]
    obs=_lib[key]; e=link(bpy.data.objects.new(name,None)); mm=[1e9]*3; mx=[-1e9]*3
    for o in obs:
        for c in o.bound_box:
            w=o.matrix_basis@Vector(c)
            for i in range(3): mm[i]=min(mm[i],w[i]); mx[i]=max(mx[i],w[i])
    off=Vector((-(mm[0]+mx[0])/2,-(mm[1]+mx[1])/2,-mm[2])) if origin=='base' else Vector((0,0,0))
    for o in obs:
        n=o.copy(); link(n); n.parent=e; n.matrix_parent_inverse=Matrix(); n.matrix_basis=Matrix.Translation(off)@o.matrix_basis; n.hide_render=False
    e.location=loc; e.rotation_euler=(0,0,math.radians(rot)) if not isinstance(rot,(tuple,list)) else [math.radians(a) for a in rot]; e.scale=(scale,)*3
    e['dim']=[(mx[i]-mm[i])*scale for i in range(3)]; return e

def aim(o,t): o.rotation_euler=(Vector(t)-o.location).to_track_quat('-Z','Y').to_euler(); return o
def area(loc,tgt,e,size,col=(1,1,1),sy=None,name='Area',vis=False,spread=180):
    l=bpy.data.lights.new(name,'AREA'); l.energy=e; l.size=size; l.color=col; l.spread=math.radians(spread)
    if sy: l.shape='RECTANGLE'; l.size_y=sy
    o=link(bpy.data.objects.new(name,l)); o.location=loc; aim(o,tgt); o.visible_camera=vis; return o
def spot(loc,tgt,e,ang=50,blend=.4,col=(1,1,1),r=.05,name='Spot'):
    l=bpy.data.lights.new(name,'SPOT'); l.energy=e; l.spot_size=math.radians(ang); l.spot_blend=blend; l.color=col; l.shadow_soft_size=r
    o=link(bpy.data.objects.new(name,l)); o.location=loc; aim(o,tgt); return o
def point(loc,e,col=(1,1,1),r=.05,name='Point'):
    l=bpy.data.lights.new(name,'POINT'); l.energy=e; l.color=col; l.shadow_soft_size=r; o=link(bpy.data.objects.new(name,l)); o.location=loc; return o
def world(col=(.05,.06,.08),st=1.0,hdri=None,rot=0):
    w=bpy.data.worlds.new('W'); sc().world=w; w.use_nodes=True; N=w.node_tree.nodes; L=w.node_tree.links; b=N['Background']; b.inputs[0].default_value=(*col,1); b.inputs[1].default_value=st
    if hdri:
        t=N.new('ShaderNodeTexEnvironment'); t.image=img(f'{A}/hdri/{hdri}.exr','Linear Rec.709'); mp=N.new('ShaderNodeMapping'); tc=N.new('ShaderNodeTexCoord'); mp.inputs['Rotation'].default_value[2]=math.radians(rot); L.new(tc.outputs['Generated'],mp.inputs[0]); L.new(mp.outputs[0],t.inputs[0])
        x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; x.inputs[7].default_value=(*col,1); L.new(t.outputs[0],x.inputs[6]); L.new(x.outputs[2],b.inputs[0])
def fog(lo,hi,dens,col=(.8,.85,.9),aniso=.5,noise=None,name='Fog',animate=0):
    """noise=(scale,low,high): patchy fog; without it the volume is even and renders much faster"""
    b=MB(); mt=bpy.data.materials.new(name); b.box(lo,hi,mt); o=b.obj(name); mt.use_nodes=True; N=mt.node_tree.nodes; L=mt.node_tree.links; N.remove(N['Principled BSDF'])
    v=N.new('ShaderNodeVolumeScatter'); v.inputs['Color'].default_value=(*col,1); v.inputs['Density'].default_value=dens; v.inputs['Anisotropy'].default_value=aniso; L.new(v.outputs[0],N['Material Output'].inputs['Volume'])
    if noise:
        tc=N.new('ShaderNodeTexCoord'); mp=N.new('ShaderNodeMapping'); n=N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value=noise[0]; n.inputs['Detail'].default_value=3; r=N.new('ShaderNodeMapRange'); r.inputs[1].default_value=noise[1]; r.inputs[2].default_value=noise[2]; r.inputs[4].default_value=dens
        L.new(tc.outputs['Object'],mp.inputs[0]); L.new(mp.outputs[0],n.inputs['Vector']); L.new(n.outputs[0],r.inputs[0])
        # fade to nothing at the walls of the box so its edges never show
        sp=N.new('ShaderNodeSeparateXYZ'); L.new(tc.outputs['Generated'],sp.inputs[0]); acc=r.outputs[0]
        for ax in range(3):
            pp=N.new('ShaderNodeMath'); pp.operation='PINGPONG'; pp.inputs[1].default_value=.5; L.new(sp.outputs[ax],pp.inputs[0]); ss=N.new('ShaderNodeMapRange'); ss.interpolation_type='SMOOTHSTEP'; ss.inputs[2].default_value=.30; L.new(pp.outputs[0],ss.inputs[0]); mu=N.new('ShaderNodeMath'); mu.operation='MULTIPLY'; L.new(acc,mu.inputs[0]); L.new(ss.outputs[0],mu.inputs[1]); acc=mu.outputs[0]
        L.new(acc,v.inputs['Density'])
        if animate:
            mp.inputs['Location'].default_value=(0,0,0); mp.inputs['Location'].keyframe_insert('default_value',frame=1); mp.inputs['Location'].default_value=(animate,animate*.3,-animate*.2); mp.inputs['Location'].keyframe_insert('default_value',frame=101); linear(mt.node_tree)
    return o
def fcurves(idb):
    ad=idb.animation_data
    if not ad or not ad.action: return []
    a=ad.action
    try: return list(a.fcurves)
    except AttributeError: return [f for l in a.layers for s in l.strips for b in s.channelbags for f in b.fcurves]
def linear(idb,extrapolate=True):
    for f in fcurves(idb):
        for k in f.keyframe_points: k.interpolation='LINEAR'
        if extrapolate: f.extrapolation='LINEAR'
def camera(keys,lens=50,fstop=2.0,focus=None,shake=.004,seed=1):
    """keys: [(frame,loc,target)], focus: [(frame,point)] ; eased in and out never fully stopping, small handheld drift"""
    c=bpy.data.cameras.new('Cam'); c.lens=lens; c.sensor_width=36; o=link(bpy.data.objects.new('Cam',c)); sc().camera=o; c.clip_start=.01; c.clip_end=500
    f0,f1=keys[0][0],keys[-1][0]
    r=random.Random(seed); ph=[r.random()*6.28 for _ in range(12)]
    def lerp(ks,f):
        for (a,*p),(b,*q) in zip(ks,ks[1:]):
            if f<=b:
                t=max(0,(f-a)/max(1,b-a)); return [Vector(x).lerp(Vector(y),t) for x,y in zip(p,q)]
        return [Vector(x) for x in ks[-1][1:]]
    prev=None
    for f in range(int(f0)-1,int(f1)+2):
        l,t=lerp(keys,f) if len(keys)>1 else [Vector(x) for x in keys[0][1:]]
        s=f/24.; d=(t-l).length
        n=lambda i:math.sin(s*1.1+ph[i])*.6+math.sin(s*2.3+ph[i+3])*.3+math.sin(s*4.1+ph[i+6])*.1
        l=l+Vector((n(0),n(1),n(2)))*shake; t=t+Vector((n(3),n(4),n(5)))*shake*d*.6
        o.location=l; q=(t-l).to_track_quat('-Z','Y'); e=q.to_euler('XYZ',prev) if prev else q.to_euler(); prev=e; o.rotation_euler=e
        o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f)
        if focus:
            p=lerp(focus,f)[0] if len(focus)>1 else Vector(focus[0][1]); c.dof.focus_distance=max(.02,(p-l).dot(q@Vector((0,0,-1)))); c.dof.keyframe_insert('focus_distance',frame=f)
    c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.dof.aperture_blades=0; return o
def gpu():
    p=bpy.context.preferences.addons['cycles'].preferences
    for t in ('OPTIX','CUDA'):
        try: p.compute_device_type=t; p.refresh_devices()
        except Exception: continue
        ds=[d for d in p.devices if d.type==t]
        if ds:
            for d in p.devices: d.use=d.type==t
            sc().cycles.device='GPU'; print('GPU devices',[d.name for d in ds],flush=True); return True
    print('CPU render'); return False
def setup(w,h,spp,expo=0.0,look='AgX - Medium High Contrast',blur=.5,noise=.02,bounces=6,vol=1.0):
    s=sc(); s.render.engine='CYCLES'; r=s.render; r.resolution_x=w; r.resolution_y=h; r.resolution_percentage=100; r.fps=24; c=s.cycles; c.samples=spp; c.use_adaptive_sampling=True; c.adaptive_threshold=float(os.environ.get('NOISE',noise)); c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.denoising_input_passes='RGB_ALBEDO_NORMAL'; c.denoising_prefilter='FAST'; c.denoising_use_gpu=True
    bounces=int(os.environ.get('BOUNCE',bounces)); blur=float(os.environ.get('BLUR',blur)); c.max_bounces=bounces; c.diffuse_bounces=3; c.glossy_bounces=4; c.transmission_bounces=4; c.volume_bounces=0; c.transparent_max_bounces=12; c.sample_clamp_indirect=4; c.sample_clamp_direct=0; c.caustics_reflective=False; c.caustics_refractive=False; c.use_light_tree=True; c.blur_glossy=.5
    try: c.volume_biased=True; c.volume_step_rate=vol
    except Exception: pass
    r.use_simplify=True; r.simplify_subdivision_render=2; c.texture_limit_render=os.environ.get('TEXLIM','2048'); c.texture_limit=os.environ.get('TEXLIM','2048')
    s.view_settings.view_transform='AgX'
    try: s.view_settings.look=look
    except TypeError as e: print(e)
    s.view_settings.exposure=expo; r.use_motion_blur=blur>0; r.motion_blur_shutter=blur; r.image_settings.file_format='PNG'; r.use_persistent_data=True; r.film_transparent=False; gpu(); prof()
def prof():
    if os.environ.get('PROF'):
        import time; st={'t':time.time(),'k':''}
        def h_(stats,*a):
            k=str(stats).split('|')[-1].strip()[:46]; k=''.join(ch for ch in k if not ch.isdigit())
            if k!=st['k']: print(f"PROF {time.time()-st['t']:.2f} {st['k']}",flush=True); st['t']=time.time(); st['k']=k
        bpy.app.handlers.render_stats.append(h_)
def warp(f):
    """longer shots for a new voice over: SPAN frames of movement spread evenly over NEW film frames, so nothing stands still at the end"""
    a,b=int(os.environ.get('SPAN',0)),int(os.environ.get('NEW',0))
    return f if a<2 or b<2 or a==b else 1+(f-1)*(a-1)/(b-1)
def render(out,frames):
    s=sc()
    if any(o.type=='ARMATURE' and o.get('blazer') for o in bpy.data.objects): import blazer; blazer.late([int(warp(f)) for f in frames])
    if os.environ.get('DBG'): exec(os.environ['DBG'],globals())
    if os.environ.get('BORDER'): a=[float(v) for v in os.environ['BORDER'].split(',')]; s.render.use_border=s.render.use_crop_to_border=True; s.render.border_min_x,s.render.border_max_x,s.render.border_min_y,s.render.border_max_y=a[0],a[2],1-a[3],1-a[1]
    for f in frames:
        g=warp(f); s.frame_set(int(g),subframe=g-int(g))
        if os.environ.get('RAY'):
            dg=bpy.context.evaluated_depsgraph_get(); cm=s.camera; fr=[cm.matrix_world@v for v in cm.data.view_frame(scene=s)]; o=cm.matrix_world.translation
            for p_ in os.environ['RAY'].split(';'):
                u,v_=[float(t) for t in p_.split(',')]; top=fr[3].lerp(fr[0],u); bot=fr[2].lerp(fr[1],u); d=(top.lerp(bot,v_)-o).normalized(); st=o.copy(); hs=[]
                for _ in range(5):
                    h=s.ray_cast(dg,st,d)
                    if not h[0]: break
                    hs.append((h[4].name,tuple(round(c,3) for c in h[1]))); st=h[1]+d*.002
                print('RAY',p_,hs,flush=True)
            return
        s.render.filepath=out if len(frames)==1 else f'{out}{int(f):04d}.png'
        bpy.ops.render.render(write_still=True); print('RENDERED',s.render.filepath,flush=True)

def only(lights,objs,name='lit'):
    """light linking: these lights touch only these objects"""
    c=bpy.data.collections.new(name)
    for o in objs:
        if o.type in('MESH','CURVES','CURVE') and o.name not in c.objects: c.objects.link(o)
    for l in lights: l.light_linking.receiver_collection=c; l.visible_volume_scatter=False
def family(root):
    r=[];st=[root]
    while st:
        o=st.pop(); r.append(o); st+=list(o.children)
    return r
