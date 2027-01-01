# Police office, station and hotel for acts 2 to 5. SHOT is the shot number.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import her,numpy as np
from stage import *
import stage,cast
from cast import actor,bone,part,reach,breathe
import hands
def curtain(x0,x1,y,z0,z1,m,fold=.045,n=70,seed=1):
    b=MB(); r=random.Random(seed); ph=r.random()*6; P=[(x0+(x1-x0)*i/n,y+fold*.5*math.sin(i*.95+ph)+fold*.25*math.sin(i*.41+ph*2)) for i in range(n+1)]
    for (a,c),(d,e) in zip(P,P[1:]): b.quad([(a,c,z0),(d,e,z0),(d,e*.6+y*.4,z1),(a,c*.6+y*.4,z1)],m,[(a*3,z0),(d*3,z0),(d*3,z1),(a*3,z1)])
    return b.obj('Curtain',smooth=True)
def rainglass(name='Rain glass',dens=1.):
    """window glass with drops and running streaks"""
    m=glass(name,.02,(.86,.92,.95)); N=m.node_tree.nodes; L=m.node_tree.links; g=next(n for n in N if n.type=='BSDF_GLOSSY' or 'Anisotropic' in n.bl_idname); f=next(n for n in N if n.type=='FRESNEL'); tc=N.new('ShaderNodeTexCoord'); x=next(n for n in N if n.type=='MIX_SHADER')
    acc=None
    for sc_,th in (((38,38,38),.20),((85,85,85),.24),((46,46,2.2),.10)):
        mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=sc_; v=N.new('ShaderNodeTexVoronoi'); r=N.new('ShaderNodeMapRange'); r.inputs[1].default_value=th*dens; r.inputs[2].default_value=0; r.inputs[3].default_value=0; r.inputs[4].default_value=1; L.new(tc.outputs['Object'],mp.inputs[0]); L.new(mp.outputs[0],v.inputs['Vector']); L.new(v.outputs[0],r.inputs[0])
        if acc is None: acc=r.outputs[0]
        else: a=N.new('ShaderNodeMath'); a.operation='MAXIMUM'; L.new(acc,a.inputs[0]); L.new(r.outputs[0],a.inputs[1]); acc=a.outputs[0]
    b=N.new('ShaderNodeBump'); b.inputs['Strength'].default_value=1; b.inputs['Distance'].default_value=.004; L.new(acc,b.inputs['Height']); rf=N.new('ShaderNodeBsdfRefraction'); rf.inputs['IOR'].default_value=1.25; rf.inputs['Roughness'].default_value=.03; L.new(b.outputs[0],rf.inputs['Normal']); L.new(b.outputs[0],g.inputs['Normal']); L.new(b.outputs[0],f.inputs['Normal']); mx=N.new('ShaderNodeMixShader'); s=N.new('ShaderNodeMath'); s.operation='GREATER_THAN'; s.inputs[1].default_value=.03; L.new(acc,s.inputs[0]); t=next(n for n in N if n.type=='BSDF_TRANSPARENT'); L.new(s.outputs[0],mx.inputs[0]); L.new(t.outputs[0],mx.inputs[1]); L.new(rf.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],x.inputs[1]); return m
def rain(lo,hi,n=900,seed=2,length=.16,r=.0011,fall=5.0,nf=90,slant=.05):
    """slow motion rain: thin streaks that fall through the whole shot"""
    m=bpy.data.materials.get('Rain') or flat('Rain',(.75,.82,.9),.15,trans=.6,spec=.8,emit=.10,ecol=(.6,.75,1)); rr=random.Random(seed); b=MB(); H=hi[2]-lo[2]
    for _ in range(n):
        x,y,z=rr.uniform(lo[0],hi[0]),rr.uniform(lo[1],hi[1]),rr.uniform(lo[2],hi[2]+H); L_=length*rr.uniform(.6,1.4); b.cyl((x,y,z),(x+slant*L_,y,z+L_),r*rr.uniform(.6,1.3),m,3)
    o=b.obj('Rain'); o.visible_shadow=False; o.keyframe_insert('location',frame=1); o.location.z=-fall*nf/24*.35; o.keyframe_insert('location',frame=nf); linear(o); return o
def splashes(x0,x1,y0,y1,n=260,seed=3,z=lambda x,y:.0):
    m=flat('Splash',(.75,.82,.9),.1,trans=.7,spec=.8); b=MB(); rr=random.Random(seed)
    for _ in range(n):
        x,y=rr.uniform(x0,x1),rr.uniform(y0,y1); q=rr.uniform(.008,.022); k=rr.randint(4,7)
        for i in range(k): a=6.28*i/k+rr.random(); b.cyl((x+q*.4*math.cos(a),y+q*.4*math.sin(a),z(x,y)),(x+q*math.cos(a),y+q*math.sin(a),z(x,y)+q*rr.uniform(.5,1.3)),.0011,m,4,.0004)
    return b.obj('Splashes')
def phone(loc,rz=0,off=False):
    """Norwegian bakelite desk telephone, 22.5 x 17.5 x 13.7 cm like the museum piece. returns root, handset"""
    e=link(bpy.data.objects.new('Phone',None)); bk=flat('Bakelite',(.012,.011,.010),.16,spec=.55,coat=.5,noise=.12,nscale=14); n=72
    def ring(w,d,z,y=0,p=3.6): return [(w/2*abs(math.cos(a))**(2/p)*math.copysign(1,math.cos(a)),y+d/2*abs(math.sin(a))**(2/p)*math.copysign(1,math.sin(a)),z) for a in (2*math.pi*i/n for i in range(n))]
    P=[(.196,.158,0,0),(.206,.168,.003,0),(.208,.170,.010,0),(.203,.165,.014,0),(.190,.152,.022,.002),(.176,.138,.036,.006),(.163,.120,.052,.012),(.152,.102,.068,.018),(.146,.088,.080,.022),(.140,.078,.087,.024),(.126,.064,.090,.024)]; b=MB(); R=[ring(w,d,z,y) for w,d,z,y in P]
    for a,c in zip(R,R[1:]):
        for i in range(n): j=(i+1)%n; b.quad([a[i],a[j],c[j],c[i]],bk)
    b.quad(R[-1],bk,[(0,0)]*n); o=b.obj('Base',smooth=True); o.parent=e; o.modifiers.new('w','WELD').merge_threshold=1e-5
    for s in (-1,1):                                                          # the two forks of the cradle
        b=MB(); X=s*.060
        for y,h_ in ((-.008,.0),(.056,.0)): b.box((X-.0075,y-.009,.082),(X+.0075,y+.009,.113),bk,2)
        b.box((X-.0075,-.014,.082),(X+.0075,.062,.097),bk,1); q=b.obj('Cradle',.004); q.parent=e
    b=MB(); b.box((-.012,.010,.088),(.012,.038,.097),flat('chr',(.5,.5,.48),.2,1),0); b.obj('Hook',.002).parent=e
    d=link(bpy.data.objects.new('Dial',None)); d.parent=e; d.location=(0,-.0585,.050); d.rotation_euler=(math.radians(52),0,0)
    st=flat('chrome',(.55,.54,.51),.16,1,noise=.08); wh=flat('enamel',(.62,.59,.50),.35,coat=.3); q=lathe([(.040,0),(.0415,.003),(.040,.006),(.038,.006)],st,48,'Dial rim',d); q=lathe([(0,.0045),(.039,.0045)],wh,48,'Number plate',d)
    b=MB(); m_=48; zt,zb_=.0105,.0085
    H=[(.0275*math.cos(math.radians(-50-28.5*k)),.0275*math.sin(math.radians(-50-28.5*k))) for k in range(10)]
    bpy.ops.mesh.primitive_cylinder_add(vertices=64,radius=.0365,depth=.0022,location=(0,0,0)); fp=bpy.context.object; fp.data.materials.append(st); cu=MB()
    for x,y in H: cu.cyl((x,y,-.01),(x,y,.01),.0062,st,20)
    c=cu.obj('cut'); c.hide_render=True; c.hide_viewport=True; md=fp.modifiers.new('b','BOOLEAN'); md.object=c; md.solver='EXACT'; fp.parent=d; fp.location=(0,0,.0095); c.parent=fp; dk=flat('ink',(.02,.02,.02),.6)
    for k,(x,y) in enumerate(H):
        cu_=bpy.data.curves.new('n','FONT'); cu_.body=str((k+1)%10); cu_.size=.0085; cu_.align_x='CENTER'; cu_.align_y='CENTER'; cu_.materials.append(dk); t=link(bpy.data.objects.new('n',cu_)); t.parent=d; t.location=(x,y,.0048)
    lathe([(.0,.0125),(.009,.0122),(.0105,.0108)],wh,32,'Hub',d); b=MB(); b.box((.026,-.030,.0112),(.038,-.0265,.0135),st,0); b.obj('Stop',.0006).parent=d
    h_=link(bpy.data.objects.new('Handset',None)); h_.parent=e; pts=[]; k=28
    bm=MB(); RR=[]
    for i in range(k+1):
        t=-1+2*i/k; x=t*.088; z=.026*(1-t*t)**.9+.004; r=.0105+.0028*t*t; RR.append([(x+.0,r*1.18*math.cos(a),z+r*math.sin(a)) for a in (6.283*j/20 for j in range(20))])
    for a,c in zip(RR,RR[1:]):
        for i in range(20): j=(i+1)%20; bm.quad([a[i],a[j],c[j],c[i]],bk)
    q=bm.obj('Grip',smooth=True); q.parent=h_
    for s in (-1,1):
        q=lathe([(0,.012),(.012,.0115),(.021,.006),(.0275,-.006),(.029,-.016),(.028,-.021),(.024,-.0225),(.0,-.0215)],bk,40,'Cap',h_); q.location=(s*.090,0,.002); q.rotation_euler=(0,math.radians(s*20),0)
        for i in range(7):
            b=MB(); a=i*1.047; p=(.009*math.cos(a),.009*math.sin(a)) if i<6 else (0,0); b.cyl((p[0],p[1],-.0222),(p[0],p[1],-.0231),.0018,dk,10); z=b.obj('hole'); z.parent=q
    h_.location=(0,.024,.108); e.location=loc; e.rotation_euler=(0,0,math.radians(rz)); return e,h_
def handcord(p,h_,frames,z=.79,L=.74,end=-1,lay=(-.27,-.03),n=64):
    """the braided cloth cord from the receiver to the back of the telephone: a real hanging rope, lying on the desk and round the foot of the phone.
    end: which cup of the receiver holds the microphone (-1 left, 1 right). lay: where the slack lies, seen from the phone"""
    import numpy as np
    r=.0026; seg=L/(n-1); frames=list(frames); E_=[]; s_=sc(); keep=s_.frame_current
    for f in frames: s_.frame_set(f); M=h_.matrix_world.copy(); E_.append((np.array(M@Vector((end*.112,0,-.004))),np.array((M.to_3x3()@Vector((end*.9,0,-.45))).normalized())))
    s_.frame_set(keep); Mp=p.matrix_world.copy(); B=np.array(Mp@Vector((-.060,.090,.012))); Bd=np.array((Mp.to_3x3()@Vector((-.35,1,0))).normalized()); Mi=np.array(Mp.inverted()); Mn=np.array(Mp); t=np.linspace(0,1,n)[:,None]; mid=np.array(Mp@Vector((lay[0],lay[1],.01)))
    X=(1-t)**2*E_[0][0]+2*t*(1-t)*(mid*2-.5*(E_[0][0]+B))+t*t*B; X[:,2]=np.maximum(X[:,2],z+r); u=np.r_[0,np.cumsum(np.linalg.norm(np.diff(X,axis=0),axis=1))]; X=np.stack([np.interp(np.linspace(0,u[-1],n),u,X[:,i]) for i in range(3)],1); O=X.copy()
    def foot(X):
        q=X@Mi[:3,:3].T+Mi[:3,3]; h=np.clip(q[:,2]/.11,0,1); a=.104-.034*h+r; b=.085-.040*h+r; k=((np.abs(q[:,0])/a)**3.6+(np.abs(q[:,1]-.02*h)/b)**3.6)**(1/3.6); m=(k<1)&(q[:,2]<.112)&(np.arange(len(q))<n-4)&(np.arange(len(q))>3); k=np.maximum(k,.05); q[m,0]/=k[m]; q[m,1]=(q[m,1]-.02*h[m])/k[m]+.02*h[m]; return q@Mn[:3,:3].T+Mn[:3,3]
    def step(X,O,e,d,it=40,damp=.965):
        N=X+(X-O)*damp; N[:,2]-=9.81*(1/96)**2; O=X.copy(); N[1:-1,2]=np.maximum(N[1:-1,2],z+r)
        for _ in range(it):
            N[0]=e; N[1]=e+d*seg; N[2]=e+d*seg*1.9; N[-1]=B; N[-2]=B+Bd*seg; D=N[1:]-N[:-1]; l=np.linalg.norm(D,axis=1)[:,None]+1e-9; c=D*(l-seg)/l*.5
            for w in (0,1): i=np.arange(w,n-1,2); N[i]+=c[i]; N[i+1]-=c[i]; D=N[1:]-N[:-1]; l=np.linalg.norm(D,axis=1)[:,None]+1e-9; c=D*(l-seg)/l*.5
            for g_,mn in ((3,.975),(7,.90)): D=N[g_:]-N[:-g_]; l=np.linalg.norm(D,axis=1)[:,None]+1e-9; c=D*np.minimum(0,l-g_*seg*mn)/l*.25; N[:-g_]+=c; N[g_:]-=c            # braided cord does not bend tighter than this
            S=.5*(N[:-2]+N[2:])-N[1:-1]; N[1:-1]+=S*.10; N[:,2]=np.maximum(N[:,2],z+r)
        N=foot(N); g=N[:,2]<z+r*1.5; O[g]=O[g]+(N[g]-O[g])*.75; return N,O
    for _ in range(420): X,O=step(X,O,*E_[0])
    K=[]
    for e,d in E_:
        for _ in range(4): X,O=step(X,O,e,d)
        K.append(X.copy())
    c=curve([tuple(v) for v in K[0]],r,flat('Cord',(.045,.026,.016),.9,bump=.5,nscale=900),'Cord',poly=True); c.name='Receiver cord'; sp=c.data.splines[0]; P_=sp.bezier_points if sp.type=='BEZIER' else sp.points
    for f,Y in zip(frames,K):
        for q,v in zip(P_,Y):
            q.co=Vector(v) if sp.type=='BEZIER' else (*v,1)
            if sp.type=='BEZIER': q.handle_left_type=q.handle_right_type='AUTO'
            if len(frames)>1: q.keyframe_insert('co',frame=f)
    np.save(f'{ROOT}/out/cord.npy',np.array(K)); print('CORD',sp.type,len(P_),'lowest',round(min(K[-1][:,2])-z,4),'length',round(float(np.linalg.norm(np.diff(K[-1],axis=0),axis=1).sum()),3)); return c
def cord(pts,r=.0028): return curve(pts,r,flat('Cord',(.045,.026,.016),.9,bump=.5,nscale=900),'Cord')
def indoor(a):
    for o in part(a,'hat')+part(a,'cap '): o.hide_render=True
    return a
def sit(a,h_=.50,lean=6,spread=6):
    """seat height h_: thighs level, feet down"""
    a.location.z=a['base']+h_-.86; bpy.context.view_layer.update()
    for s,k in (('L',1),('R',-1)): bone(a,'thigh.'+s,-86,0,k*spread); bone(a,'shin.'+s,84)
    bone(a,'spine',lean*.4); bone(a,'chest',lean*.6); return a
def office(rainy=True,blue=1.0,lampE=60.,night=True):
    """police office, Bergen 1970: painted walls with a darker lower half, tall window with rain, steel desk, file drawers"""
    fl=pbr('herringbone_parquet',.6,(.40,.33,.28),rough=.7,key='ofl'); wl=pbr('painted_plaster_wall',.5,(.42,.42,.35),rough=.85,key='owl'); dd=pbr('painted_plaster_wall',.5,(.10,.17,.15),rough=.55,key='odd'); tr=pbr('dark_wood',.8,(.45,.36,.30),rough=.6,key='otr'); wt=pbr('white_planks_clean',1.2,(.52,.50,.44),rough=.6,bump=.4,key='owt')
    b=MB(); X0,X1,Y0,Y1,H=-2.4,3.0,-3.4,1.9,3.0; wx0,wx1,wz0,wz1=-1.75,-.45,.95,2.55
    b.box((X0,Y0,-.05),(X1,Y1,0),fl,0); b.box((X0,Y0,H),(X1,Y1,H+.1),wl,0)
    for (a,c,m,y) in ((0,1.25,dd,0),(1.25,H,wl,0)):
        for lo,hi in (((X0,Y1,a),(wx0,Y1+.18,c)),((wx1,Y1,a),(X1,Y1+.18,c)),((wx0,Y1,a),(wx1,Y1+.18,min(c,wz0))),((wx0,Y1,max(a,wz1)),(wx1,Y1+.18,c))):
            if hi[2]>lo[2]+.001: b.box(lo,hi,m,0)
        b.box((X0-.1,Y0,a),(X0,Y1,c),m,1); b.box((X1,Y0,a),(X1+.1,Y1,c),m,1); b.box((X0,Y0-.1,a),(X1,Y0,c),m,0)
    b.box((X0,Y1-.02,1.24),(wx0,Y1,1.28),tr,0); b.box((wx1,Y1-.02,1.24),(X1,Y1,1.28),tr,0); b.box((X0,Y1-.02,0),(X1,Y1,.14),tr,0); b.box((X1-.02,Y0,0),(X1,Y1,.14),tr,1)
    f=.06; y=Y1+.03
    for lo,hi in (((wx0,y,wz0),(wx0+f,y+.06,wz1)),((wx1-f,y,wz0),(wx1,y+.06,wz1)),((wx0,y,wz0),(wx1,y+.06,wz0+f)),((wx0,y,wz1-f),(wx1,y+.06,wz1)),(((wx0+wx1)/2-.035,y,wz0),((wx0+wx1)/2+.035,y+.06,wz1)),((wx0,y+.01,2.05),(wx1,y+.05,2.09))): b.box(lo,hi,wt,2)
    b.box((wx0-.1,Y1-.03,wz0-.05),(wx1+.1,Y1+.18,wz0),wt,0)
    for lo,hi in (((wx0-.1,Y1-.025,wz0),(wx0,Y1,wz1+.1)),((wx1,Y1-.025,wz0),(wx1+.1,Y1,wz1+.1)),((wx0-.1,Y1-.025,wz1),(wx1+.1,Y1,wz1+.1))): b.box(lo,hi,wt,2)
    b.obj('Office',.003); g=MB(); g.quad([(wx0,y+.03,wz0),(wx1,y+.03,wz0),(wx1,y+.03,wz1),(wx0,y+.03,wz1)],rainglass()); g.obj('Pane')
    asset('drawer_cabinet',(1.55,1.62,0),0); asset('wall_clock',(.72,1.89,2.05),0,1.0); asset('metal_office_desk',(0,0,0),180)
    area(((wx0+wx1)/2,Y1+1.0,2.1),((wx0+wx1)/2+.5,.0,.9),EV('WIN',120.)*blue,1.5,(.42,.62,1.0),name='Window light'); bk=MB(); bm=flat('nightout',(.02,.03,.05),1,emit=.10,ecol=(.35,.55,1)); bk.quad([(-6,Y1+4,-1),(4,Y1+4,-1),(4,Y1+4,5),(-6,Y1+4,5)],bm); bk.obj('Night'); 
    r=random.Random(3); lm=flat('farlamp',(1,.7,.4),emit=26,ecol=(1,.62,.28))
    for x,z in ((-1.9,1.35),(-1.05,1.75),(-.75,1.15),(-1.45,1.05),(-2.5,1.9)): bpy.ops.mesh.primitive_uv_sphere_add(radius=.035,location=(x+r.uniform(-.1,.1),Y1+3.5,z)); bpy.context.object.data.materials.append(lm)
def desklamp(loc,tgt,e=26.,rz=0):
    """low green shaded desk lamp with a real pool of light"""
    x,y,z=loc; br=flat('lampbrass',(.45,.31,.12),.32,1,noise=.15); gr=flat('shade',(.012,.07,.035),.18,coat=.6); inn=flat('shadein',(.75,.72,.62),.5,emit=1.3,ecol=(1,.72,.40)); q=lathe([(0,0),(.075,0),(.078,.006),(.070,.014),(.020,.020),(.010,.03),(.009,.33),(0,.33)],br,48,'Lamp foot'); q.location=loc
    s=lathe([(.012,.105),(.030,.100),(.060,.082),(.095,.045),(.118,.0),(.121,-.004)],gr,64,'Shade'); s.location=(x,y,z+.265); i=lathe([(.012,.102),(.029,.097),(.058,.079),(.092,.043),(.116,.0)],inn,64,'Shade in'); i.location=(x,y,z+.265); i.visible_shadow=False
    l=spot((x,y,z+.32),(x+tgt[0]*.35,y+tgt[1]*.35,z),e,128,.35,(1,.70,.40),.03,'Desk lamp'); return l
def glow(loc,e,col=(1,.70,.42),r=.05): return point(loc,e,col,r,'Glow')
if __name__=='__main__':
    out,W_,H_,SPP,FR,SHOT=args(); S=int(SHOT); HER={56:2,57:3,58:1,60:1,62:1,63:4,64:4,86:5,87:1,90:4}
    if S in HER: root,sk=her.outfit(HER[S],EV('SPD',.42),EV('CLIP',34.)); world((.25,.4,.6),.03); random.seed(5)
    else: begin()
    import rooms2; rooms2.build(S,sys.modules['__main__'],locals())
