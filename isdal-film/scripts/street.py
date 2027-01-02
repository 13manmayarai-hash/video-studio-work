# Bergen lane at dusk, after rain. Modelled weatherboard houses, wet cobbles with standing water, lamps, haze.
from kit import *
def mats():
    M={}
    M['white']=pbr('white_planks_clean',.9,(.92,.9,.84),rough=.85,bump=.8,key='w')
    M['ochre']=pbr('white_planks_clean',.9,(.62,.36,.12),rough=.85,bump=.8,key='o')
    M['red']=pbr('white_planks_clean',.9,(.33,.07,.04),rough=.85,bump=.8,key='r')
    M['green']=pbr('white_planks_clean',.9,(.13,.2,.15),rough=.85,bump=.8,key='g')
    M['trim']=pbr('white_planks_clean',1.3,(.9,.89,.84),rough=.7,bump=.7,key='t')
    M['dark']=pbr('wood_plank_wall',.8,(.28,.27,.27),rough=.8,key='d')
    M['door']=pbr('white_planks_clean',1.2,(.05,.13,.13),rough=.45,bump=.7,key='dr')
    M['door2']=pbr('white_planks_clean',1.2,(.22,.05,.03),rough=.45,bump=.7,key='dr2')
    M['stone']=pbr('old_stone_wall',.45,(.55,.55,.56),rough=.75,key='s')
    M['step']=pbr('castle_brick_07',.35,(.5,.5,.52),rough=.55,bump=1.2,key='st')
    M['slate']=pbr('roof_slates_02',.5,(.5,.52,.56),rough=.55,key='sl')
    M['iron']=flat('iron',(.02,.022,.025),.4,.6,noise=.15)
    M['zinc']=flat('zinc',(.16,.17,.18),.42,.8,noise=.15)
    M['brass']=flat('brass',(.55,.38,.13),.3,1.0,noise=.1)
    M['glass']=glass()
    M['lace']=flat('lace',(.75,.72,.66),.95)
    return M
def room_mat(warm,st):
    """a lit wall seen through the window: warm, brighter near the lamp, with paper stripes"""
    m=bpy.data.materials.new('room'); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=N['Principled BSDF']; b.inputs['Base Color'].default_value=(.02,.015,.01,1); b.inputs['Roughness'].default_value=1
    tc=N.new('ShaderNodeTexCoord'); g=N.new('ShaderNodeVectorMath'); g.operation='DISTANCE'; g.inputs[1].default_value=(.45,.75,0); L.new(tc.outputs['UV'],g.inputs[0])
    r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(1,.62,.27,1); r.color_ramp.elements[0].position=.0; r.color_ramp.elements[1].position=1.1/1.2; r.color_ramp.elements[1].color=(.12,.045,.012,1); L.new(g.outputs['Value'],r.inputs[0])
    w=N.new('ShaderNodeTexWave'); w.inputs['Scale'].default_value=2.6; w.inputs['Distortion'].default_value=1.5; x=N.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=.35; L.new(tc.outputs['UV'],w.inputs[0]); L.new(r.outputs[0],x.inputs[6]); L.new(w.outputs[0],x.inputs[7]); L.new(x.outputs[2],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=st; return m
def house(side,x0,y0,w,M,body='white',h=5.6,doors=(),wins=(),lit=(),door='door',lean=0):
    """facade on side (+1/-1) at x=side*x0, running from y0 towards -y for w metres. u along the street, d out into it"""
    mb=MB(lambda p:(side*(x0-p[1]),y0-p[0],p[2])); B=M[body]; T=M['trim']
    base=.55; ops=[(u-.48,u+.48,z,z+1.38,'w') for u,z in wins]+[(u-.5,u+.5,base-.0,base+2.15,'d') for u in doors]
    mb.box((0,-.3,-.2),(w,.05,base),M['stone'],0)
    mb.box((-.02,-.02,base-.03),(w+.02,.075,base+.05),T,0)
    z=base+.05; bh=.135
    while z<h:
        us=[(0,w)]
        for a,b,c,d,k in ops:
            if c<z+bh*.6 and d>z+bh*.4:
                us=[s for u0,u1 in us for s in ((u0,min(u1,a)),(max(u0,b),u1)) if s[1]-s[0]>.01]
        for u0,u1 in us:
            # boards are joined now and then, with slightly different lie
            cuts=[u0]+[c for c in (random.uniform(1.5,3),random.uniform(3.5,5.5)) if u0+.4<c<u1-.4 and random.random()<.5]+[u1]
            for a,b in zip(cuts,cuts[1:]): mb.box((a+.001,-.02,z),(b-.001,.008+random.random()*.003,z+bh+.012),B,0,taper=.018+random.random()*.004)
        z+=bh
    for u in (0,w): mb.box((u-(.0 if u==0 else .13),-.02,base+.05),(u+(.13 if u==0 else 0),.05,h),T,2)
    for i,(a,b,c,d,k) in enumerate(ops):
        t=.1
        mb.box((a-t,-.02,c-.0),(a,.045,d),T,2); mb.box((b,-.02,c),(b+t,.045,d),T,2); mb.box((a-t-.03,-.02,d),(b+t+.03,.06,d+.13),T,0); mb.box((a-t-.05,-.02,d+.13),(b+t+.05,.1,d+.16),T,0)
        if k=='w':
            mb.box((a-t-.03,-.02,c-.06),(b+t+.03,.09,c),T,0)
            f=.05; y=-.05; m_=(a+b)/2
            for lo,hi in (((a,y,c),(a+f,.0,d)),((b-f,y,c),(b,.0,d)),((a,y,c),(b,.0,c+f)),((a,y,d-f),(b,.0,d)),((m_-.035,y,c),(m_+.035,.012,d))): mb.box(lo,hi,T,2)
            for q in (.34,.67): mb.box((a+f,y+.01,c+(d-c)*q-.012),(b-f,-.012,c+(d-c)*q+.012),T,0)
            mb.quad([(a,-.03,c),(b,-.03,c),(b,-.03,d),(a,-.03,d)],M['glass'])
            on=i in lit
            rm=room_mat(1,random.uniform(12,22)) if on else M['nightroom']
            mb.quad([(a-.5,-1.1,c-.5),(b+.5,-1.1,c-.5),(b+.5,-1.1,d+.4),(a-.5,-1.1,d+.4)],rm)
            for p,q in (((a-.5,-1.1),(a-.5,-.06)),((b+.5,-1.1),(b+.5,-.06))): mb.quad([(p[0],p[1],c-.5),(q[0],q[1],c-.5),(q[0],q[1],d+.4),(p[0],p[1],d+.4)],M['dark'])
            mb.quad([(a-.5,-1.1,c-.5),(b+.5,-1.1,c-.5),(b+.5,-.06,c-.5),(a-.5,-.06,c-.5)],M['dark'])
            # curtains: two gathered lace panels
            cw=(b-a)*random.uniform(.26,.36); n=26
            for s0,sg in ((a+.01,1),(b-.01,-1)):
                pr=None
                for j in range(n+1):
                    x=s0+sg*cw*j/n; y_=-.13+.022*math.sin(j*1.55+i)
                    if pr: mb.quad([(pr[0],pr[1],c+.02),(x,y_,c+.02),(x+sg*0,y_,d-.02),(pr[0],pr[1],d-.02)],M['lace_lit'] if on else M['lace'])
                    pr=(x,y_)
            # things on the sill
            if random.random()<.7: M['_sill'].append(((side*(x0+.1),y0-random.uniform(a+.2,b-.2),c+.02),on))
        else:
            D=M[door]; mb.box((a,-.12,c),(b,-.06,d-.32),D,2)
            for pu in (0,1):
                for pz0,pz1 in ((.12,.72),(.86,1.7)):
                    u0=a+.1+pu*.42; mb.box((u0,-.07,c+pz0),(u0+.36,-.045,c+pz1),D,2); mb.box((u0+.05,-.05,c+pz0+.05),(u0+.31,-.035,c+pz1-.05),D,2)
            mb.cyl((b-.09,-.06,c+1.0),(b-.09,.01,c+1.0),.012,M['brass']); mb.cyl((b-.09,.01,c+1.0),(b-.2,.01,c+1.0),.011,M['brass'])
            mb.box((a,-.1,d-.32),(b,-.04,d-.27),T,0); mb.quad([(a,-.07,d-.27),(b,-.07,d-.27),(b,-.07,d),(a,-.07,d)],M['glass']); mb.quad([(a,-.5,d-.4),(b,-.5,d-.4),(b,-.5,d+.1),(a,-.5,d+.1)],room_mat(1,4))
            for q in range(3): mb.box((a-.1,-.05,-.1),(b+.1,.66-.2*q,base*(q+1)/3-.01),M['step'],0)
    # eaves, gutter, downpipe, roof
    mb.box((-.05,-.1,h),(w+.05,.32,h+.05),T,0); mb.box((-.05,.3,h-.06),(w+.05,.34,h+.12),T,0)
    mb.quad([(-.1,.42,h+.05),(w+.1,.42,h+.05),(w+.1,-3.2,h+3.4),(-.1,-3.2,h+3.4)],M['slate'],[(0,0),(w,0),(w,4.9),(0,4.9)])
    for a in range(7):
        t0,t1=math.pi*(1+a/7),math.pi*(1+(a+1)/7); r=.065; mb.quad([(-.05,.41+r*math.cos(t0),h+.02+r*math.sin(t0)),(w+.05,.41+r*math.cos(t0),h+.02+r*math.sin(t0)),(w+.05,.41+r*math.cos(t1),h+.02+r*math.sin(t1)),(-.05,.41+r*math.cos(t1),h+.02+r*math.sin(t1))],M['zinc'])
    pu=w-.22; mb.cyl((pu,.41,h),(pu,.1,h-.35),.04,M['zinc']); mb.cyl((pu,.1,h-.33),(pu,.1,.25),.04,M['zinc']); mb.cyl((pu,.1,.27),(pu,.24,.1),.04,M['zinc'])
    for zz in (1.2,2.6,4.0): mb.cyl((pu,.1,zz),(pu,.1,zz+.03),.048,M['zinc'])
    return mb.obj('House')
def ground(x0,y0,y1,res=.02,tex='cobblestone_floor_08',water=-.012,wet=True,puddle=1.0,uvs=.42):
    import numpy as np
    nx=int(2*x0/res); ny=int((y0-y1)/res); xs=np.linspace(-x0,x0,nx+1); ys=np.linspace(y1,y0,ny+1); X,Y=np.meshgrid(xs,ys)
    im=img(_tx(tex,'disp'),'Non-Color'); w,h=im.size; a=np.empty(w*h*im.channels,dtype=np.float32); im.pixels.foreach_get(a); a=a.reshape(h,w,im.channels)[:,:,0]
    a=(a-a.mean())/(np.percentile(a,98)-np.percentile(a,2))
    ui=((X*uvs)%1*w).astype(int)%w; vi=((Y*uvs)%1*h).astype(int)%h
    Z=a[vi,ui]*.022
    # the lane sinks a little to the middle and wanders, so water gathers in some places
    Z+= .010*np.sin(X*1.7+.6)*np.cos(Y*.9)+.009*np.sin(Y*2.1+X*.8)+.006*np.sin(X*4.1-Y*1.3)+.028*(np.abs(X)/x0)**2
    v=np.stack([X,Y,Z],-1).reshape(-1,3).astype(np.float32); n=(nx+1)
    i=np.arange(nx)[None,:]+np.arange(ny)[:,None]*n; q=np.stack([i,i+1,i+n+1,i+n],-1).reshape(-1,4)
    me=bpy.data.meshes.new('Cobbles'); me.vertices.add(len(v)); me.vertices.foreach_set('co',v.ravel()); me.loops.add(q.size); me.loops.foreach_set('vertex_index',q.ravel().astype(np.int32)); me.polygons.add(len(q)); me.polygons.foreach_set('loop_start',np.arange(0,q.size,4,dtype=np.int32)); me.update(calc_edges=True)
    u=me.uv_layers.new(name='UVMap'); uv=v[q.ravel()][:,:2]*uvs; u.data.foreach_set('uv',uv.astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth',np.ones(len(q),bool))
    m=pbr(tex,1.0,(.42,.43,.46),rough=.42,bump=.7,key='wet'); me.materials.append(m); o=link(bpy.data.objects.new('Cobbles',me))
    # standing water
    wm=bpy.data.materials.new('Water'); wm.use_nodes=True; N=wm.node_tree.nodes; L=wm.node_tree.links; N.remove(N['Principled BSDF']); f=N.new('ShaderNodeFresnel'); f.inputs[0].default_value=1.45; g=N.new('ShaderNodeBsdfAnisotropic'); g.inputs['Roughness'].default_value=.015; t=N.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value=(.45,.46,.45,1); x=N.new('ShaderNodeMixShader')
    nn=N.new('ShaderNodeTexNoise'); nn.inputs['Scale'].default_value=9; bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.05; bp.inputs['Distance'].default_value=.01; tc=N.new('ShaderNodeTexCoord'); L.new(tc.outputs['Object'],nn.inputs['Vector']); L.new(nn.outputs[0],bp.inputs['Height']); L.new(bp.outputs[0],g.inputs['Normal'])
    L.new(f.outputs[0],x.inputs[0]); L.new(t.outputs[0],x.inputs[1]); L.new(g.outputs[0],x.inputs[2]); L.new(x.outputs[0],N['Material Output'].inputs['Surface'])
    if wet: b=MB(); b.quad([(-x0,y1,water),(x0,y1,water),(x0,y0,water),(-x0,y0,water)],wm); b.obj('Water')
    return o
def _tx(n,k):
    from kit import _tex; return _tex(n)[k]
DOORS=[]
def lane(x0=2.15,ytop=7,ybot=-26,seed=4,litp=.45,res=.02,amb=1.0,end=True):
    DOORS.clear(); random.seed(seed); M=mats(); M['_sill']=[]
    M['nightroom']=flat('nightroom',(.01,.012,.016),.9)
    lm=flat('lacelit',(.6,.5,.36),.95,emit=1.6,ecol=(1,.5,.18)); M['lace_lit']=lm
    ground(x0+.02,ytop,ybot,res)
    pal={1:['ochre','white','red','white','green'],-1:['white','green','white','ochre','white']}
    lamps=[]
    for s in (1,-1):
        y=ytop; k=0
        while y>ybot:
            w=random.choice([4.6,5.2,5.8]); h=random.uniform(4.9,5.9); off=random.uniform(-.12,.12)
            du=random.choice([.9,w-.95]); ws=[u for u in ([.95,2.35,3.75] if w<5 else [.95,2.5,4.1]) ]
            wins=[(u,1.35) for u in ws if abs(u-du)>1.02]+[(u,3.45) for u in ws]
            lit=[i for i in range(len(wins)) if random.random()<litp]
            house(s,x0+off,y,w,M,pal[s][k%5],h,(du,),wins,lit,random.choice(['door','door2']))
            DOORS.append((s,y-du)); y-=w; k+=1
    if end:                                                     # a gable closes the lane, windows glowing through the haze
        e=house(1,0,2.6,5.2,M,'white',5.2,(4.2,),[(.95,1.35),(2.6,1.35),(1.4,3.45),(3.1,3.45)],[0,1,2],'door2'); e.matrix_world=Matrix.Translation((0,ybot+.6,.0))@Matrix.Rotation(math.radians(-90),4,'Z')@Matrix.Scale(1,4)
    for loc,on in M['_sill'][:14]:
        asset('potted_plant_04',loc,random.random()*360,.9)
    return M
def wall_lamp(side,x0,y,z,e,col=(1,.62,.28)):
    # iron arm lamp; bracket on the wall, lamp reaching into the lane
    a=asset('street_lamp_02',(side*(x0-.42),y,z),0 ,1.0); a.rotation_euler[2]=math.radians(90 if side>0 else -90)
    p=point((side*(x0-.62),y,z+1.12),e,col,.06,'Lamp'); 
    bpy.ops.mesh.primitive_uv_sphere_add(radius=.045,location=(side*(x0-.62),y,z+1.12)); b=bpy.context.object; b.data.materials.append(flat('bulb',(1,.8,.5),emit=60,ecol=(1,.66,.32))); b.visible_shadow=False; return a

def free(side,y0,y1,need=.9):
    """a stretch of wall on this side with no door steps"""
    ys=[y0-i*.1 for i in range(int((y0-y1)/.1))]
    ok=[y for y in ys if all(abs(y-d)>need for q,d in DOORS if q==side)]
    return ok[0] if ok else y0
