"""fire71: burning village huts for the 1971 refugee shots (procedural Cycles volumes, no simulation, no downloads).

    import fire71
    cbs = fire71.burning_hut('h1', (x,y,0), rz=30, scale=1.0, intensity=1.0, seed=1)
    cbs += fire71.smoke_plume('p1', (x,y,3.5), height=28, drift=8)      # optional extra smoke
    for frame: t = frame/fps; [f(t) for f in cbs]; bpy.ops.render.render(write_still=True)

Every builder returns a list of callbacks f(t_seconds) that move the noise (rising flames, billowing smoke,
drifting sparks) and flicker the lights. Call them all before each render. Call fire71.render_settings(scene)
once (sets volume step rate, biased volumes, volume_bounces=0).

Technique: each flame is a box domain whose Principled Volume emission is built from stretched 4D noise that
scrolls upward, minus a threshold that rises with height (so flames break into tongues and tear off at the top),
times a taper that narrows the flame upward and fades to zero at every face of the box (no visible edges).
Colour comes from a dark red -> orange -> yellow ramp of the same field, so tongue edges are red and the cores
yellow. Smoke is a separate tall domain: a bending, widening column of billow noise, dark grey, lit from below.
"""
import bpy, bmesh, math, random, sys
from mathutils import Vector, Matrix
sys.path.insert(0, '/home/user/call/scenes')
import ph

# ------------------------------------------------------------------ small node-graph helper
class G:
    def __init__(s, nt): s.nt=nt; s.N=nt.nodes; s.L=nt.links
    def _in(s, sock, v):
        if isinstance(v,(int,float)): sock.default_value=v
        elif isinstance(v,tuple): sock.default_value=v
        else: s.L.new(v,sock)
    def m(s, op, a, b=0.0, clamp=False):
        n=s.N.new('ShaderNodeMath'); n.operation=op; n.use_clamp=clamp
        s._in(n.inputs[0],a); s._in(n.inputs[1],b); return n.outputs[0]
    def add(s,a,b): return s.m('ADD',a,b)
    def sub(s,a,b): return s.m('SUBTRACT',a,b)
    def mul(s,a,b,clamp=False): return s.m('MULTIPLY',a,b,clamp)
    def div(s,a,b): return s.m('DIVIDE',a,b)
    def pw(s,a,b): return s.m('POWER',a,b)
    def mx(s,a,b): return s.m('MAXIMUM',a,b)
    def ss(s, v, a, b):
        """smoothstep of v from a (->0) to b (->1); a>b gives a falling edge"""
        n=s.N.new('ShaderNodeMapRange'); n.interpolation_type='SMOOTHSTEP'; n.clamp=True
        s._in(n.inputs['Value'],v); s._in(n.inputs['From Min'],a); s._in(n.inputs['From Max'],b)
        n.inputs['To Min'].default_value=0.0; n.inputs['To Max'].default_value=1.0; return n.outputs[0]
    def lin(s, v, a, b, c=0.0, d=1.0):
        n=s.N.new('ShaderNodeMapRange'); n.clamp=True
        s._in(n.inputs['Value'],v); s._in(n.inputs['From Min'],a); s._in(n.inputs['From Max'],b)
        s._in(n.inputs['To Min'],c); s._in(n.inputs['To Max'],d); return n.outputs[0]
    def val(s, v=0.0, name=None):
        n=s.N.new('ShaderNodeValue'); n.outputs[0].default_value=v
        if name: n.name=name; n.label=name
        return n
    def xyz(s, coord='Object'):
        tc=s.N.new('ShaderNodeTexCoord'); sp=s.N.new('ShaderNodeSeparateXYZ'); s.L.new(tc.outputs[coord],sp.inputs[0])
        return tc.outputs[coord], sp.outputs[0], sp.outputs[1], sp.outputs[2]
    def comb(s, x, y, z):
        n=s.N.new('ShaderNodeCombineXYZ'); s._in(n.inputs[0],x); s._in(n.inputs[1],y); s._in(n.inputs[2],z); return n.outputs[0]
    def mapping(s, vec, scale=(1,1,1), loc=None):
        n=s.N.new('ShaderNodeMapping'); s.L.new(vec,n.inputs['Vector']); n.inputs['Scale'].default_value=scale
        if loc is not None: s._in(n.inputs['Location'],loc)
        return n.outputs[0]
    def noise(s, vec, w, scale=1.0, detail=6.0, rough=0.55, lac=2.0, dist=0.0, dim='4D'):
        n=s.N.new('ShaderNodeTexNoise'); n.noise_dimensions=dim
        s.L.new(vec,n.inputs['Vector'])
        if dim=='4D': s._in(n.inputs['W'],w)
        n.inputs['Scale'].default_value=scale; n.inputs['Detail'].default_value=detail
        n.inputs['Roughness'].default_value=rough; n.inputs['Lacunarity'].default_value=lac; n.inputs['Distortion'].default_value=dist
        return n.outputs['Fac']
    def ramp(s, v, stops):
        n=s.N.new('ShaderNodeValToRGB'); e=n.color_ramp.elements
        e[0].position=stops[0][0]; e[0].color=(*stops[0][1],1)
        e[1].position=stops[-1][0]; e[1].color=(*stops[-1][1],1)
        for p,c in stops[1:-1]: x=e.new(p); x.color=(*c,1)
        s.L.new(v,n.inputs[0]); return n.outputs[0]

def _link(o): bpy.context.scene.collection.objects.link(o); return o
def _boxmesh(name, x0,x1,y0,y1,z0,z1):
    bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1.0)
    for v in bm.verts:
        v.co.x = x0 if v.co.x<0 else x1; v.co.y = y0 if v.co.y<0 else y1; v.co.z = z0 if v.co.z<0 else z1
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); return me
def _vol_mat(name):
    m=bpy.data.materials.new(name); nt=m.node_tree; N=nt.nodes
    for n in list(N):
        if n.type!='OUTPUT_MATERIAL': N.remove(n)
    return m, G(nt), [n for n in N if n.type=='OUTPUT_MATERIAL'][0]

def render_settings(scene=None, step=1.0):
    """volume quality: lower step = finer and slower"""
    s=scene or bpy.context.scene
    s.cycles.volume_step_rate=step; s.cycles.volume_max_steps=256; s.cycles.volume_bounces=0
    if hasattr(s.cycles,'volume_biased'): s.cycles.volume_biased=True

# ------------------------------------------------------------------ flames
FIRE_RAMP=[(0.00,(0.25,0.012,0.0)),(0.18,(0.75,0.07,0.005)),(0.45,(1.0,0.24,0.02)),(0.75,(1.0,0.48,0.09)),(1.0,(1.0,0.72,0.32))]

def flame(name, loc, rx, ry, height, rz=0.0, E=1.0, seed=0, hot=(0.0,0.0), hot_r=1.0, taper=0.75,
          speed=2.2, freq=1.6, parent=None, step=0.25):
    """one flame body. Domain spans x in [-rx,rx], y in [-ry,ry], z in [0,height] around loc (bottom centre).
    hot = (x,y) local point where the fire roars hardest (tall tongues); elsewhere flames lick lower.
    E scales brightness. Returns callbacks."""
    me=_boxmesh(name,-rx,rx,-ry,ry,0,height); o=_link(bpy.data.objects.new(name,me))
    o.location=loc; o.rotation_euler=(0,0,rz)
    if parent: o.parent=parent
    o.visible_shadow=False
    m,g,out=_vol_mat(name); m.cycles.volume_step_rate=step
    rng=random.Random(seed)
    T=g.val(0.0,'t').outputs[0]
    vec,x,y,z=g.xyz('Object')
    h=g.m('DIVIDE',z,height,clamp=True)
    # elliptical radius (1 at the domain side) and the hot-spot distance
    ex=g.div(x,rx); ey=g.div(y,ry); rr=g.m('SQRT',g.add(g.mul(ex,ex),g.mul(ey,ey)))
    dx=g.sub(x,hot[0]); dy=g.sub(y,hot[1]); dh=g.div(g.m('SQRT',g.add(g.mul(dx,dx),g.mul(dy,dy))),hot_r)
    src=g.ss(dh,1.0,0.0)                                     # 1 at the hot spot, 0 a hot_r away
    # domain-edge taper: allowed radius shrinks with height; zero at all faces
    R=g.sub(0.92,g.mul(h,taper))
    m_r=g.ss(rr,R,g.mul(R,0.55))
    m_v=g.mul(g.ss(h,0.0,0.04),g.ss(h,1.0,0.8))
    # rising, stretched noise (tongues): scale z less than xy, scroll upward with t
    off=g.comb(rng.uniform(0,50),rng.uniform(0,50),g.mul(T,-speed*freq*0.42))
    p=g.mapping(vec,(freq,freq,freq*0.42),off)
    n1=g.noise(p,g.add(g.mul(T,0.9),rng.uniform(0,10)),1.0,detail=5.0,rough=0.58,lac=2.1,dist=0.35)
    # a second, faster small-scale layer for flicker at the tongue tips
    p2=g.mapping(vec,(freq*2.6,freq*2.6,freq*1.1),g.comb(rng.uniform(0,50),rng.uniform(0,50),g.mul(T,-speed*freq*1.1)))
    n2=g.noise(p2,g.add(g.mul(T,1.7),rng.uniform(0,10)),1.0,detail=3.0,rough=0.5)
    n=g.add(g.mul(n1,0.78),g.mul(n2,0.22))
    # threshold rises with height, falls near the hot spot
    thr=g.add(g.add(0.37,g.mul(g.pw(h,0.7),0.40)),g.mul(src,-0.15))
    thr=g.add(thr,g.mul(g.mul(rr,rr),0.08))
    F=g.sub(n,thr)
    I=g.mul(g.mul(g.ss(F,0.0,0.16),m_r),m_v)
    # brighter, yellower at the base and in the hot spot; dimmer, redder as it climbs
    heat=g.mul(I,g.add(g.sub(1.0,g.mul(h,0.55)),g.mul(src,0.25)))
    col=g.ramp(heat,FIRE_RAMP)
    vol=g.N.new('ShaderNodeVolumePrincipled')
    g.L.new(col,vol.inputs['Emission Color'])
    g.L.new(g.mul(g.pw(heat,1.6),26.0*E),vol.inputs['Emission Strength'])
    g.L.new(g.mul(I,0.6),vol.inputs['Density'])            # a touch of soot so flames occlude each other
    vol.inputs['Color'].default_value=(0.02,0.015,0.01,1)
    g.L.new(vol.outputs[0],out.inputs['Volume'])
    me.materials.append(m)
    tn=m.node_tree.nodes['t']
    def cb(t, tn=tn): tn.outputs[0].default_value=t
    return [cb]

# ------------------------------------------------------------------ smoke
def smoke_plume(name, loc, height=26.0, r0=1.8, r1=9.0, drift=9.0, wind_deg=0.0, density=2.6,
                col=(0.13,0.12,0.11), seed=0, rise=1.6, step=0.18, glow=1.0, lit='fake',
                amb=(0.022,0.026,0.034), light_dir=(0.6,0.0,0.8)):
    """tall smoke column starting at loc (base centre), bending downwind (wind_deg = world angle the smoke drifts
    toward, 0 = +x) and spreading. Density fades to zero at every face. Returns callbacks.
    lit='fake' (default, ~4x faster): absorbing smoke whose shading is faked from a second density sample offset
      toward light_dir (domain space); amb is the radiance of the lit side (match it to the sky: ~0.02-0.04 at dusk,
      ~0.15-0.3 in daylight). Smoke ignores scene lights and casts no shadows.
    lit='scatter': physically lit Principled Volume (col = albedo), self-shadowed; much slower."""
    pad=1.0
    me=_boxmesh(name,-(r0+pad+1.5),drift+r1+pad,-(r1+pad),(r1+pad),0,height)
    o=_link(bpy.data.objects.new(name,me)); o.location=loc; o.rotation_euler=(0,0,math.radians(wind_deg))
    o.visible_shadow=(lit!='fake')
    m,g,out=_vol_mat(name); m.cycles.volume_step_rate=step
    rng=random.Random(seed+101)
    T=g.val(0.0,'t').outputs[0]
    vec,x,y,z=g.xyz('Object')
    h=g.m('DIVIDE',z,height,clamp=True)
    # low-frequency wobble of the column
    wob=g.noise(g.mapping(vec,(0.05,0.05,0.07),g.comb(rng.uniform(0,40),rng.uniform(0,40),g.mul(T,-0.06))),0.0,1.0,detail=1.0,dim='3D')
    cx=g.add(g.mul(g.pw(h,1.5),drift),g.mul(g.sub(wob,0.5),g.mul(h,r1*0.9)))
    cy=g.mul(g.sub(wob,0.5),g.mul(h,-r1*0.6))
    R=g.add(r0,g.mul(g.pw(h,0.75),r1-r0))
    ddx=g.sub(x,cx); ddy=g.sub(y,cy)
    d=g.div(g.m('SQRT',g.add(g.mul(ddx,ddx),g.mul(ddy,ddy))),R)
    # billows: noise rising with t
    off=g.comb(rng.uniform(0,40),rng.uniform(0,40),g.mul(T,-rise*0.24))
    p=g.mapping(vec,(0.3,0.3,0.24),off)
    n=g.noise(p,0.0,1.0,detail=5.0,rough=0.58,lac=2.0,dist=0.9,dim='3D')
    # finer churning near the source, fading out with height
    n3=g.noise(g.mapping(vec,(0.9,0.9,0.7),g.comb(rng.uniform(0,40),rng.uniform(0,40),g.mul(T,-rise*0.9))),0.0,1.0,detail=3.0,rough=0.55,dim='3D')
    n=g.add(n,g.mul(g.sub(n3,0.5),g.mul(g.ss(h,0.4,0.0),0.35)))
    thr=g.add(0.27,g.mul(g.mul(d,d),0.45))
    m_r=g.ss(d,1.0,0.55)
    m_v=g.mul(g.ss(h,0.0,0.07),g.ss(h,1.0,0.62))
    fade=g.mul(g.mul(m_r,m_v),g.sub(1.0,g.mul(h,0.55)))
    D=g.mul(g.ss(g.sub(n,thr),0.0,0.13),fade)
    dens=g.mul(D,density)
    gl=g.mul(g.ss(z,3.0,0.0),D)                              # underside lit by the fire
    if lit=='fake':
        lo=g.N.new('ShaderNodeVectorMath'); lo.operation='ADD'; g.L.new(p,lo.inputs[0]); lo.inputs[1].default_value=light_dir
        n2=g.noise(lo.outputs[0],0.0,1.0,detail=3.0,rough=0.58,lac=2.0,dist=0.9,dim='3D')
        D2=g.ss(g.sub(n2,thr),0.0,0.2)
        lt=g.sub(1.0,g.mul(D2,0.85))                       # 0.15 in the shadowed folds .. 1 on the lit side
        ab=g.N.new('ShaderNodeVolumeAbsorption'); ab.inputs['Color'].default_value=(0.0,0.0,0.0,1); g.L.new(dens,ab.inputs['Density'])
        e1=g.N.new('ShaderNodeEmission'); e1.inputs['Color'].default_value=(*amb,1); g.L.new(g.mul(dens,lt),e1.inputs['Strength'])
        e2=g.N.new('ShaderNodeEmission'); e2.inputs['Color'].default_value=(1.0,0.3,0.06,1); g.L.new(g.mul(gl,0.1*glow),e2.inputs['Strength'])
        a1=g.N.new('ShaderNodeAddShader'); g.L.new(ab.outputs[0],a1.inputs[0]); g.L.new(e1.outputs[0],a1.inputs[1])
        a2=g.N.new('ShaderNodeAddShader'); g.L.new(a1.outputs[0],a2.inputs[0]); g.L.new(e2.outputs[0],a2.inputs[1])
        g.L.new(a2.outputs[0],out.inputs['Volume'])
    else:
        vol=g.N.new('ShaderNodeVolumePrincipled')
        g.L.new(dens,vol.inputs['Density'])
        vol.inputs['Color'].default_value=(*col,1)
        vol.inputs['Anisotropy'].default_value=0.3
        if glow>0:
            vol.inputs['Emission Color'].default_value=(1.0,0.3,0.06,1)
            g.L.new(g.mul(gl,0.25*glow),vol.inputs['Emission Strength'])
        g.L.new(vol.outputs[0],out.inputs['Volume'])
    me.materials.append(m)
    tn=m.node_tree.nodes['t']
    def cb(t, tn=tn): tn.outputs[0].default_value=t
    return [cb]

# ------------------------------------------------------------------ flickering light, sparks
def fire_light(name, loc, power, radius=0.6, col=(1.0,0.42,0.12), seed=0, jitter=0.25, parent=None):
    L=bpy.data.lights.new(name,'POINT'); L.energy=power; L.color=col; L.shadow_soft_size=radius
    o=_link(bpy.data.objects.new(name,L)); o.location=loc; o.visible_camera=False; o.visible_glossy=False
    if parent: o.parent=parent
    base=Vector(loc); r=random.Random(seed+7); ph_=[r.uniform(0,6.28) for _ in range(6)]
    def cb(t):
        f=(0.78+0.12*math.sin(t*9.1+ph_[0])+0.07*math.sin(t*17.3+ph_[1])+0.05*math.sin(t*4.3+ph_[2])
           +0.04*math.sin(t*31.0+ph_[3]))
        L.energy=power*f
        o.location=base+Vector((jitter*math.sin(t*5.3+ph_[4]),jitter*math.sin(t*6.1+ph_[5]),jitter*0.6*math.sin(t*7.7+ph_[0])))
    return [cb]

def sparks(name, loc, rx, ry, height, n=70, size=0.05, wind=(1.0,0.0), seed=0, E=60.0, rise=2.2):
    """glowing embers rising and drifting from the fire; returns callbacks"""
    r=random.Random(seed+33)
    P=[(r.uniform(-rx,rx),r.uniform(-ry,ry),r.uniform(0,1),r.uniform(0.6,1.4),r.uniform(0,6.28),r.uniform(0.5,1.0)) for _ in range(n)]
    tet=[Vector(v) for v in ((1,1,1),(1,-1,-1),(-1,1,-1),(-1,-1,1))]
    me=bpy.data.meshes.new(name); verts=[]; faces=[]
    for i in range(n):
        k=len(verts); verts+= [tuple(v*size*0.6) for v in tet]; faces+= [(k,k+1,k+2),(k,k+3,k+1),(k,k+2,k+3),(k+1,k+3,k+2)]
    me.from_pydata(verts,[],faces); me.update()
    o=_link(bpy.data.objects.new(name,me)); o.location=loc; o.visible_shadow=False
    mt=bpy.data.materials.new(name); nt=mt.node_tree; N=nt.nodes
    for x in list(N):
        if x.type!='OUTPUT_MATERIAL': N.remove(x)
    em=N.new('ShaderNodeEmission'); em.inputs['Color'].default_value=(1.0,0.38,0.06,1); em.inputs['Strength'].default_value=E
    nt.links.new(em.outputs[0],[x for x in N if x.type=='OUTPUT_MATERIAL'][0].inputs['Surface']); me.materials.append(mt)
    W=Vector((wind[0],wind[1],0))
    co=[0.0]*(len(verts)*3)
    def cb(t):
        k=0
        for (x,y,ph0,sp,wph,sc) in P:
            life=((t*rise*sp/height)+ph0)%1.0
            z=life*height; c=Vector((x*(1-life*0.5),y*(1-life*0.5),z))+W*(life**1.4)*height*0.45
            c+=Vector((0.35*math.sin(t*3+wph)*life,0.35*math.cos(t*2.3+wph)*life,0))
            s=sc*(1.0-life)**0.7                         # shrink as they cool
            for v in tet:
                q=c+v*size*0.6*s; co[k]=q.x; co[k+1]=q.y; co[k+2]=q.z; k+=3
        me.vertices.foreach_set('co',co); me.update()
    cb(0.0)
    return [cb]

# ------------------------------------------------------------------ hut materials
def thatch_mat(name, hole, hole_r, seed=0):
    """old grey-brown thatch, charred black toward the burnt hole, with glowing ember spots on the char edge.
    hole=(x,y) in the roof object's local space. node 't' animates the embers."""
    m=bpy.data.materials.new(name); nt=m.node_tree; g=G(nt); b=nt.nodes['Principled BSDF']
    rng=random.Random(seed+55)
    T=g.val(0.0,'t').outputs[0]
    vec,x,y,z=g.xyz('Object')
    # straw strands run down the slope: stretch noise along z
    st=g.noise(g.mapping(vec,(9,9,1.6)),rng.uniform(0,9),1.0,detail=5,rough=0.6)
    lay=g.noise(g.mapping(vec,(0.9,0.9,0.9)),rng.uniform(0,9),1.0,detail=3)
    straw=g.ramp(g.add(g.mul(st,0.7),g.mul(lay,0.3)),[(0.3,(0.03,0.022,0.014)),(0.55,(0.11,0.08,0.045)),(0.75,(0.19,0.14,0.08))])
    # char: near the hole + patchy
    dx=g.sub(x,hole[0]); dy=g.sub(y,hole[1]); dd=g.m('SQRT',g.add(g.mul(dx,dx),g.mul(dy,dy)))
    pn=g.noise(g.mapping(vec,(1.2,1.2,1.2)),rng.uniform(0,9),1.0,detail=4,rough=0.6)
    cf=g.add(g.add(g.ss(dd,hole_r*4.0,hole_r*0.9),g.mul(g.sub(pn,0.5),1.8)),0.08)
    char=g.ss(cf,0.35,0.65)
    mix=nt.nodes.new('ShaderNodeMix'); mix.data_type='RGBA'; g.L.new(char,mix.inputs[0]); g.L.new(straw,mix.inputs[6])
    mix.inputs[7].default_value=(0.018,0.015,0.012,1); g.L.new(mix.outputs[2],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=0.95
    bp=nt.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=0.8; bp.inputs['Distance'].default_value=0.08
    g.L.new(st,bp.inputs['Height']); g.L.new(bp.outputs[0],b.inputs['Normal'])
    # embers: on the burning front (char ~0.5) and scattered inside the char, flickering
    front=g.mul(g.ss(cf,0.25,0.5),g.ss(cf,0.85,0.55))
    en=g.noise(g.mapping(vec,(7,7,7)),g.mul(T,1.3),1.0,detail=3,rough=0.5)
    emb=g.mul(g.ss(en,0.6,0.78),g.add(front,g.mul(char,0.3)))
    b.inputs['Emission Color'].default_value=(1.0,0.2,0.02,1)
    g.L.new(g.mul(emb,4.0),b.inputs['Emission Strength'])
    b.inputs['Specular IOR Level'].default_value=0.15
    tn=nt.nodes['t']
    return m,[lambda t,tn=tn: setattr(tn.outputs[0],'default_value',t)]

def soot(m, zmax, hots=()):
    """darken a surface material toward its top and around burnt spots hots=[(x,y,z,radius,amount)] (object space)"""
    nt=m.node_tree; g=G(nt); b=nt.nodes['Principled BSDF']
    lk=[l for l in nt.links if l.to_socket==b.inputs['Base Color']]
    src=lk[0].from_socket if lk else None
    vec,x,y,z=g.xyz('Object')
    pn=g.noise(g.mapping(vec,(2.2,2.2,0.35)),3.0,1.0,detail=6,rough=0.62,dist=0.3,dim='3D')   # vertical streaks
    f=g.add(g.ss(z,zmax*0.2,zmax*0.95),g.mul(g.sub(pn,0.5),1.3))
    for (hx,hy,hz,hr,am) in hots:
        dv=g.N.new('ShaderNodeVectorMath'); dv.operation='DISTANCE'; g.L.new(vec,dv.inputs[0]); dv.inputs[1].default_value=(hx,hy,hz)
        f=g.add(f,g.mul(g.ss(dv.outputs['Value'],hr,0.0),am))
    sf=g.mul(g.ss(f,0.35,0.9),0.95)
    mix=nt.nodes.new('ShaderNodeMix'); mix.data_type='RGBA'; g.L.new(sf,mix.inputs[0])
    if src: g.L.new(src,mix.inputs[6])
    else: mix.inputs[6].default_value=b.inputs['Base Color'].default_value
    mix.inputs[7].default_value=(0.012,0.01,0.008,1); g.L.new(mix.outputs[2],b.inputs['Base Color'])
    return m

# ------------------------------------------------------------------ hut geometry
def _wall(bm, length, thick, heights, loc, rz):
    """add a wall slab to bm: along local x, centred at loc, rotated rz; heights = top heights along its length"""
    n=len(heights)-1; cols=[]; M=Matrix.Translation(loc)@Matrix.Rotation(rz,4,'Z')
    for i,hz in enumerate(heights):
        xx=-length/2+length*i/n
        cols.append([bm.verts.new(M@Vector(c)) for c in ((xx,-thick/2,0),(xx,thick/2,0),(xx,thick/2,hz),(xx,-thick/2,hz))])
    fs=[]
    for i in range(n):
        a,b=cols[i],cols[i+1]
        for k in range(4): fs.append(bm.faces.new((a[k],b[k],b[(k+1)%4],a[(k+1)%4])))
    fs.append(bm.faces.new(cols[0][::-1])); fs.append(bm.faces.new(cols[-1]))
    bmesh.ops.recalc_face_normals(bm,faces=fs)

def _roof(name, W, D, z0, rise, hole, hole_r, sag, m, rng, cuts=10):
    """pyramid thatch roof (local coords), with a burnt-through hole and the thatch sagging into it"""
    bm=bmesh.new()
    a=[bm.verts.new(v) for v in ((-W/2,-D/2,z0),(W/2,-D/2,z0),(W/2,D/2,z0),(-W/2,D/2,z0))]
    ap=bm.verts.new((0,0,z0+rise))
    for i in range(4): bm.faces.new((a[i],a[(i+1)%4],ap))
    bmesh.ops.subdivide_edges(bm,edges=bm.edges[:],cuts=cuts,use_grid_fill=True)
    bmesh.ops.triangulate(bm,faces=bm.faces[:])
    hv=Vector(hole)
    for v in bm.verts:
        d=(v.co.xy-hv).length
        f=max(0.0,1-d/(hole_r*2.2))
        v.co.z-= sag*f*f + rng.uniform(0,0.05)
        v.co.x+= rng.uniform(-0.03,0.03); v.co.y+= rng.uniform(-0.03,0.03)
    kill=[f for f in bm.faces if (f.calc_center_median().xy-hv).length < hole_r*(0.75+0.5*rng.random())]
    bmesh.ops.delete(bm,geom=kill,context='FACES')
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    o=_link(bpy.data.objects.new(name,me)); me.materials.append(m)
    sd=o.modifiers.new('sd','SOLIDIFY'); sd.thickness=0.22; sd.offset=-1.0
    tx=bpy.data.textures.new(name+'_rag','CLOUDS'); tx.noise_scale=0.25; tx.noise_depth=2
    dp=o.modifiers.new('d','DISPLACE'); dp.texture=tx; dp.strength=0.07; dp.texture_coords='OBJECT'
    for p in me.polygons: p.use_smooth=True
    return o

def burning_hut(name, loc, rz=0.0, scale=1.0, intensity=1.0, seed=0, wind_deg=20.0, smoke=True,
                smoke_height=26.0, smoke_drift=8.0, smoke_density=2.6, sparks_n=40, light=1.0, quality=1.0):
    """mud-walled thatched hut on fire (walls 3.2x2.6x1.8 m at scale 1, pyramid thatch roof). Returns a list of
    callbacks f(t_seconds); call every one before each render.
    loc = ground centre, rz = degrees. The burnt-through side (roof hole, slumped walls, fallen rafters, burning
    rubble) is the hut's local +x/+y corner: choose rz so it faces camera when you want to see it; the doorway
    (with flames inside) is on local -y.
    intensity: flame height/brightness (0.5 smouldering .. 1.5 roaring). light: scales the cast firelight.
    wind_deg: world direction the smoke drifts toward (0 = +x, 90 = +y); each hut adds +-12 deg of its own.
    smoke=False to skip the plume (e.g. a hut whose plume is off frame). quality: >1 finer/slower volumes
    (use ~2 for close-ups under ~6 m), <1 coarser/faster. Names of created objects all start with name+'_'."""
    s=scale; rng=random.Random(seed*7919+3); I=intensity
    root=_link(bpy.data.objects.new(name,None)); root.location=loc; root.rotation_euler=(0,0,math.radians(rz))
    W,D,H,th=3.2*s,2.6*s,1.8*s,0.24*s
    cbs=[]
    # --- materials
    wallm=ph.tex_mat(name+'_wall','clay_plaster',scale=1.5*s,tint=(0.72,0.55,0.38),value=0.45)
    # soot: over the door, and heavy around the back-right corner that burnt through and slumped
    soot(wallm,H,hots=[(0.35*s,-D/2,H-0.1*s,1.1*s,1.2),(W/2,D/2,H*0.6,2.0*s,1.2)])
    burnt=bpy.data.materials.new(name+'_burnt'); bb=burnt.node_tree.nodes['Principled BSDF']
    bb.inputs['Base Color'].default_value=(0.015,0.012,0.01,1); bb.inputs['Roughness'].default_value=1.0; bb.inputs['Specular IOR Level'].default_value=0.1
    # --- walls (local frame, hut centred). front wall y=-D/2 has a doorway
    def prof(n,top,broken=None):
        hs=[]
        for i in range(n+1):
            u=i/n; hz=top+rng.uniform(-0.04,0.03)*s
            if broken: hz=min(hz,broken(u))
            hs.append(max(0.15*s,hz))
        return hs
    dw=0.85*s; dx0=0.35*s                     # door width, door centre x
    lw=(dx0-dw/2)-(-W/2); rw=W/2-(dx0+dw/2)
    bm=bmesh.new()
    _wall(bm,lw,th,prof(6,H),(-W/2+lw/2,-D/2,0),0)
    _wall(bm,rw,th,prof(4,H),(W/2-rw/2,-D/2,0),0)
    _wall(bm,dw+0.1*s,th,[0.32*s]*3,(dx0,-D/2,H-0.32*s),0)            # lintel over the door
    _wall(bm,W,th,prof(14,H,lambda u: H-max(0,(u-0.62))/0.38*0.95*H*(0.75+0.25*rng.random())),(0,D/2,0),0)   # back, right end slumped
    _wall(bm,D-th,th,prof(8,H),(-W/2,0,0),math.pi/2)
    _wall(bm,D-th,th,prof(10,H,lambda u: H-max(0,(u-0.45))/0.55*0.8*H*(0.7+0.3*rng.random())),(W/2,0,0),math.pi/2)
    me=bpy.data.meshes.new(name+'_walls'); bm.to_mesh(me); bm.free()
    wo=_link(bpy.data.objects.new(name+'_walls',me)); wo.parent=root; me.materials.append(wallm)
    bv=wo.modifiers.new('b','BEVEL'); bv.width=0.05*s; bv.segments=2; bv.limit_method='ANGLE'
    ss_=wo.modifiers.new('s','SUBSURF'); ss_.subdivision_type='SIMPLE'; ss_.levels=ss_.render_levels=3
    tx=bpy.data.textures.new(name+'_lump','CLOUDS'); tx.noise_scale=0.28*s; tx.noise_depth=3
    dp=wo.modifiers.new('d','DISPLACE'); dp.texture=tx; dp.strength=0.09*s; dp.texture_coords='OBJECT'
    # --- roof with a burnt hole over the slumped corner
    hole=(W*0.18,D*0.16); hole_r=0.75*s
    thm,tcb=thatch_mat(name+'_thatch',hole,hole_r,seed); cbs+=tcb
    roof=_roof(name+'_roof',W+0.9*s,D+0.9*s,H-0.08*s,1.55*s,hole,hole_r,0.45*s,thm,rng); roof.parent=root
    roof.modifiers['sd'].thickness=0.2*s
    # charred rafters showing through the hole, a couple fallen
    def pole(nm,p0,p1,r=0.045*s):
        p0=Vector(p0); p1=Vector(p1); d=p1-p0
        bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=d.length,vertices=8,location=(p0+p1)/2)
        o=bpy.context.object; o.name=nm; o.rotation_mode='QUATERNION'; o.rotation_quaternion=d.to_track_quat('Z','Y')
        o.data.materials.append(burnt); o.parent=root; return o
    apex=Vector((0,0,H-0.08*s+1.55*s))
    for k,(cx,cy) in enumerate(((W/2+0.45*s,D/2+0.45*s),(W/2+0.45*s,0.2*s),(0.3*s,D/2+0.45*s))):
        e=Vector((cx,cy,H-0.1*s)); pole(f'{name}_raf{k}',e,e.lerp(apex,0.75+0.1*k))
    pole(name+'_fall0',(W/2-0.1*s,D/2+0.9*s,0.08*s),(W/2-1.2*s,0.6*s,0.9*s))
    pole(name+'_fall1',(W/2+0.6*s,D/2-0.3*s,0.06*s),(W/2-0.6*s,D/2-0.6*s,0.55*s),0.05*s)
    # debris heap at the slumped corner (glowing)
    hm,hcb=thatch_mat(name+'_heap',(W/2,D/2),1.2*s,seed+1); cbs+=hcb
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3,radius=1.0,location=(W/2-0.1*s,D/2+0.2*s,0.0))
    hp=bpy.context.object; hp.name=name+'_heap'; hp.scale=(1.1*s,0.8*s,0.35*s); hp.data.materials.append(hm); hp.parent=root
    dsp=hp.modifiers.new('d','DISPLACE'); tx=bpy.data.textures.new(name+'_heapt','CLOUDS'); tx.noise_scale=0.4; dsp.texture=tx; dsp.strength=0.35
    # --- flames (domains parented to the hut, local coords)
    st=0.33/max(0.3,quality)
    def wloc(lx,ly,lz): return root.matrix_world@Vector((lx,ly,lz))
    bpy.context.view_layer.update()
    fH=5.6*s*(0.55+0.45*I)
    fr=flame(name+'_fRoof',(0,0,H-0.25*s),W/2+0.35*s,D/2+0.35*s,fH,0,E=1.0*I,seed=seed,hot=hole,hot_r=1.6*s,
             taper=0.72,freq=1.5/s,parent=root,step=st)
    cbs+=fr
    # flames climbing out of the broken corner and up the wall face
    cbs+=flame(name+'_fCorner',(W/2+0.1*s,D/2+0.15*s,0.0),1.0*s,0.9*s,3.0*s*(0.6+0.4*I),0,E=0.9*I,seed=seed+3,
               hot=(-0.1*s,-0.1*s),hot_r=0.9*s,taper=0.6,freq=2.0/s,parent=root,step=st)
    # small fire inside the doorway
    cbs+=flame(name+'_fDoor',(dx0,-D/2+0.35*s,0.0),0.5*s,0.45*s,1.7*s,0,E=0.7*I,seed=seed+5,hot=(0,0.1*s),hot_r=0.5*s,
               taper=0.55,freq=2.6/s,parent=root,step=st)
    # --- light: above the roof, inside the hut, at the corner
    LP=light*I
    cbs+=fire_light(name+'_Ltop',(hole[0],hole[1],H+2.6*s),2500*LP*s*s,radius=1.2*s,seed=seed,jitter=0.3*s,parent=root)
    cbs+=fire_light(name+'_Lin',(0.2*s,0.1*s,0.9*s),1200*LP*s*s,radius=0.5*s,col=(1.0,0.38,0.1),seed=seed+1,jitter=0.1*s,parent=root)
    cbs+=fire_light(name+'_Lcor',(W/2+0.6*s,D/2+0.6*s,1.0*s),1800*LP*s*s,radius=0.6*s,seed=seed+2,jitter=0.2*s,parent=root)
    # --- smoke and sparks (world space so wind is the same for every hut)
    wr=math.radians(wind_deg); wv=(math.cos(wr),math.sin(wr))
    top=wloc(hole[0],hole[1],H+0.6*s*fH/4.6)
    if smoke:
        cbs+=smoke_plume(name+'_smoke',tuple(top),height=smoke_height*s*(0.6+0.4*I),r0=1.7*s,r1=8.5*s,drift=smoke_drift*s,
                         wind_deg=wind_deg+rng.uniform(-12,12),density=smoke_density,seed=seed,step=0.45/max(0.3,quality))
    if sparks_n:
        cbs+=sparks(name+'_sp',tuple(wloc(hole[0],hole[1],H+0.4*s)),0.9*s,0.8*s,9.0*s,n=sparks_n,size=0.035*s,wind=wv,seed=seed,E=35.0)
    return cbs
