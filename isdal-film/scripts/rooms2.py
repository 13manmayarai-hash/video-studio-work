# the shots themselves for rooms.py
from kit import *
R=None
def satin(a):                                       # the December white, satin instead of gloss: shape untouched, no hot streaks that draw a brow or mouth
    for o in family(a):
        if o.type=='MESH':
            for m in o.data.materials:
                if m and m.name.startswith('shirt_white'):                   # a white shirt, a touch cooler than the plaster skin, so the collar reads as cloth
                    for n in m.node_tree.nodes:
                        if n.type=='BSDF_PRINCIPLED' and not n.inputs['Base Color'].is_linked: n.inputs['Base Color'].default_value=(.66,.74,.84,1)
                        elif n.type=='BSDF_PRINCIPLED' and not m.get('cool'): k=n.inputs['Base Color'].links[0]; x=m.node_tree.nodes.new('ShaderNodeMix'); x.data_type='RGBA'; x.blend_type='MULTIPLY'; x.inputs[0].default_value=1; x.inputs[7].default_value=(.90,1.02,1.18,1); m.node_tree.links.new(k.from_socket,x.inputs[6]); m.node_tree.links.new(x.outputs[2],n.inputs['Base Color']); m['cool']=1; break
                if m and m.name.startswith('Mannequin gloss'):
                    for n in m.node_tree.nodes:
                        if n.type=='BSDF_PRINCIPLED': n.inputs['Roughness'].default_value=EV('SR',.56); n.inputs['Coat Weight'].default_value=EV('SC',.10); n.inputs['Coat Roughness'].default_value=.45; n.inputs['Specular IOR Level'].default_value=.35

def build(S,R_,L):
    global R; R=R_
    globals().update({k:v for k,v in vars(R_).items() if not k.startswith('__')}); globals().update(L)
    if S in(42,43): police_call(S)
    elif S in(44,45,92,108,109): lockers(S)
    elif S in(56,58,59,61,62,63,64,85,89): hotel(S)
    elif S in(60,87,88): corridor(S)
    elif S in(71,73,83,106,107): police2(S)
    elif S==86: room407()
def clutter(z=.79):
    page('rep_0',.21,.297,(-.10,-.20,z+.0005),8,seed=1); page('rep_1',.21,.297,(-.16,-.17,z+.0012),-5,seed=2); folder((.40,-.12,z),-14); cup((-.62,-.18,z)); ashtray((.62,.16,z)); pencil((.06,-.33,z),24); asset('book_encyclopedia_set_01',(.78,.25,z),90) if 0 else None
def police_call(S):
    office(); z=.79
    if S in(42,43):
        import people; a=indoor(actor('detective_younger',(.0,.70,0),0)); A=people.put(a,str(S)); g=A.g; asset('painted_wooden_chair_01',(.0,.98,0),0); p,h_=phone((g[0]+.0066,g[1]-.0231,z),16)
    if S==42:
        handcord(p,h_,[1]); cord([(-.38,.26,z+.01),(-.52,.34,z+.004),(-.75,.38,z+.004),(-.9,.52,z-.02)]); clutter(z); desklamp((.44,.24,z),(-.35,-.25,0),42.)
        only([area((1.15,.10,1.35),(.05,.70,1.25),EV('FACE',11.),.3,(1,.74,.48)),area((-1.6,.9,1.9),(0,.7,1.3),16.,.4,(.45,.65,1))],family(a)); area((1.7,1.0,2.4),(.1,.75,1.1),18,.5,(.45,.65,1)); dustfog(.10,(-2.3,-3.3,0),(2.9,1.8,2.9))
        shoot([(1,(-.84,-1.14,1.27),(-.07,.50,1.00)),(53,(-.72,-.92,1.24),(-.07,.50,1.00))],38,2.4,[(1,(-.05,.45,1.1)),(53,(-.05,.45,1.1))])
    else:
        h0=h_.matrix_basis.copy(); bpy.context.view_layer.update(); hw0=h_.matrix_world.copy(); mats=[]
        for f in range(1,51):
            sc().frame_set(f); pb=a.pose.bones['hand.R']; mats.append(a.matrix_world@pb.matrix)
        Hw=Matrix.Translation(Vector(g)-hw0.translation-(hw0.to_3x3()@Vector((0,0,0)))) if 0 else hw0; rel=mats[0].inverted()@hw0; pi=p.matrix_world.inverted(); h_.rotation_mode='QUATERNION'
        for f in range(1,51):                                           # the receiver goes with the hand from frame 6
            h_.matrix_basis=pi@(mats[f-1]@rel); h_.keyframe_insert('location',frame=f); h_.keyframe_insert('rotation_quaternion',frame=f)
        sc().frame_set(1); handcord(p,h_,range(1,51))
        cord([(-.18,.10,z+.03),(-.30,.17,z+.004),(-.52,.20,z+.004),(-.80,.34,z+.004),(-1.05,.42,z-.02)]); page('rep_1',.21,.297,(-.36,-.12,z+.0005),12); pencil((.12,-.17,z),30); desklamp((.62,.22,z),(-.5,-.2,0),30.); only([area((1.05,.35,1.30),(.05,.70,1.25),EV('FACE',13.),.25,(1,.74,.48)),area((-1.6,.9,1.9),(0,.7,1.3),16.,.4,(.45,.65,1))],family(a)); area((-1.1,1.5,1.9),(-.1,.0,z),26,.5,(.42,.62,1)); area((-.75,-.75,1.35),(-.1,.0,z+.1),EV('FR',2.6),.35,(1,.80,.60)); dustfog(.10,(-2.3,-3.3,0),(2.9,1.8,2.9))
        shoot([(1,(0.17,-0.831,z+.33),(-.16,.20,z+.20)),(48,(0.251,-0.747,z+.36),(-.12,.26,z+.300))],36,2.8,[(1,(-.29,.14,z+.14)),(48,(-.24,.22,z+.28))])
def lockers(S):
    import station as ST; M={}; 
    if S==44:
        ST.hall(); d=ST.locker_bank(-2.8,14,4,start=0,open_={(6,1):118,(8,1):112},M=M); 
        for c,rz,w in ((6,3,'_01_'),(8,-3,'_02_')): asset('vintage_suitcase',(-2.8+c*.40+.18,.285,.14+.46+.013),90+rz,.68,pick=w)
        ST.far_window(5.4,M); X=-2.8+7.4*.40; spot((X-1.6,-2.4,2.6),(X+.05,.1,.80),EV('KEY',700.),30,.35,(.80,.90,1.0),.10,'Shaft'); area((X+.3,-1.6,1.5),(X,.2,.8),EV('FR',7.),.5,(.8,.9,1)); area((X+1.6,-1.8,2.6),(X,0,.8),EV('WARM',90.),.4,(1,.60,.28)); fog((-6,-4.1,0),(5.3,.5,3.5),.045,(.85,.92,1),.5)
        shoot([(1,(X+.30,-1.95,1.16),(X+.02,.10,.86)),(62,(X+.12,-1.60,1.10),(X+.0,.12,.84))],36,2.4,[(1,(X,.0,.83)),(62,(X,.10,.83))])
    elif S==45:
        import people; ST.hall(); d=ST.locker_bank(-2.8,14,4,start=0,open_={(8,2):108},M=M); X=-2.8+8*.40+.2; ST.far_window(5.4,M); a=actor('detective_older',(0,0,0),0); A=people.put(a,'45')
        c=asset('vintage_suitcase',(0,0,0),0,.60,pick='_01_'); e=link(bpy.data.objects.new('Lift',None)); c.parent=e; c.location=(0,0,-c['dim'][2]-.028); c.scale.x*=1.055; lh=flat('grip',(.045,.026,.013),.6,coat=.05,noise=.2); curve([(-.066,0,-.034),(-.062,0,-.006),(-.040,0,.004),(0,0,.007),(.040,0,.004),(.062,0,-.006),(.066,0,-.034)],.0085,lh,'Case handle').parent=e; e.parent=a; e.rotation_euler=(math.radians(-3),0,0)
        for f in (1,65): e.location=Vector(A.handle(f))+Vector((0,0,-.010)); e.keyframe_insert('location',frame=f)
        sc().frame_set(1); spot((X-1.2,-2.9,2.7),(X-.35,-.55,1.25),EV('KEY',300.),34,.35,(.80,.90,1.0),.10,'Shaft'); area((X+1.5,-1.0,2.0),(X-.3,-.5,1.2),34,.8,(1,.60,.28)); only([area((X+.75,-2.0,1.5),(X-.36,-.56,1.3),5.,.7,(1,.82,.62))],family(a),'fill45'); fog((-6,-4.1,0),(5.3,.5,3.5),.045,(.85,.92,1),.5)
        shoot([(1,(X+1.02,-1.86,.74),(X-.36,-.56,1.18)),(65,(X+.88,-1.76,.70),(X-.36,-.56,1.14))],36,2.8,[(1,(X-.35,-.6,1.1)),(65,(X-.35,-.6,1.0))])
    elif S==92:
        ST.hall(); d=ST.locker_bank(-2.8,14,4,start=0,open_={(8,2):62},M=M); D=next(o for o in d if abs(o.rotation_euler.z)>.01); X=D.location.x; Z=D.location.z; D.keyframe_insert('rotation_euler',frame=1); D.rotation_euler=(0,0,0); D.keyframe_insert('rotation_euler',frame=26); asset('vintage_suitcase',(X+.18,.285,Z-.005),92,.60,pick='_01_'); ST.far_window(5.4,M)
        ang=math.radians(-62*.18); hand('R',(X+.50,-.40,Z+.30),(-.35,.90,-.05),(-.90,-.35,.0),46,.8,20,mat=glove(),sleeve='dark',elbow=(X+.72,-.95,Z+.02)) if S==0 else None
        spot((X-1.0,-1.6,2.2),(X+.18,0,Z+.2),EV('KEY',420.),22,.35,(.80,.90,1.0),.08,'Shaft'); area((X+1.4,-1.0,1.8),(X,0,Z+.2),36,.3,(1,.60,.28)); fog((-6,-4.1,0),(5.3,.5,3.5),.04,(.85,.92,1),.5); shoot([(1,(X+.46,-.86,Z+.30),(X+.20,.02,Z+.21)),(48,(X+.36,-.56,Z+.30),(X+.22,.0,Z+.235))],45,2.4,[(1,(X+.18,-.02,Z+.25)),(48,(X+.2,-.02,Z+.25))])
    else:
        ST.hall(); d=ST.locker_bank(-3.6,18,4,start=0,M=M); ST.far_window(6.2,M); D=d[4*9+1]; X,Z=D.location.x,D.location.z
        if S==108:
            spot((X-1.6,-2.6,2.6),(X+.18,0,Z+.2),EV('KEY',620.),14,.5,(1,.86,.62),.05,'Beam'); area((X+3,-1.8,2.8),(X+1,0,1),60,.6,(.5,.7,1)); area((X-3,-2,2.6),(X-1.,0,1),60,1,(.5,.7,1)); fog((-6,-4.1,0),(6.1,.5,3.5),.06,(.85,.92,1),.5); shoot([(1,(X-1.05,-1.25,Z+.36),(X+.05,.0,Z+.22)),(68,(X-.35,-1.20,Z+.36),(X+.16,.0,Z+.22))],45,1.8,[(1,(X+.18,-.02,Z+.25)),(68,(X+.18,-.02,Z+.25))])
        else:
            spot((X-.7,-1.2,Z+.9),(X+.24,0,Z+.2),EV('KEY',150.),24,.5,(1,.86,.62),.04,'Beam'); area((X+1.2,-.8,Z+.6),(X+.2,0,Z+.2),14,.3,(.5,.7,1)); fog((-6,-4.1,0),(6.1,.5,3.5),.04,(.85,.92,1),.5); lx,lz=X+.40-.036-.062,Z+(.46-.036)*.40; shoot([(1,(lx-.20,-.40,lz+.085),(lx-.070,-.03,lz+.045)),(50,(lx-.17,-.38,lz+.105),(lx-.090,-.03,lz+.062))],50,4.,[(1,(lx,-.05,lz)),(22,(lx,-.05,lz)),(50,(lx-.12,-.02,lz+.09))])
def lobby(day=False):
    """small Bergen hotel, 1970: dark panelling, key rack with brass fobs, counter with a stone top, revolving door to the rain"""
    pn=pbr('dark_paneled_wood',.45,(.62,.46,.36),rough=.6,key='pan'); fl=pbr('floor_tiles_06',.6,(.52,.49,.44),rough=.45,key='lfl') ; wp=pbr('quatrefoil_jacquard_fabric',1.7,(.20,.26,.17),rough=.95,bump=.25,sat=.55,key='wp'); wd=pbr('rosewood_veneer1',.9,(.62,.46,.38),rough=.5,coat=.12,key='cw'); st=pbr('marble_01',.8,(.32,.36,.32),rough=.35,key='ctop'); br=flat('hbrass',(.55,.38,.14),.28,1,noise=.15); ce=flat('ceil',(.42,.38,.30),.95)
    b=MB(); X0,X1,Y0,Y1,H=-3.6,3.4,-4.6,2.2,2.9
    b.box((X0,Y0,-.05),(X1,Y1,0),fl,0); b.box((X0,Y0,H),(X1,Y1,H+.1),ce,0); b.box((X0,Y1,0),(X1,Y1+.12,1.15),pn,0); b.box((X0,Y1,1.15),(X1,Y1+.12,H),wp,0); b.box((X0,Y1-.03,1.13),(X1,Y1,1.19),wd,0); b.box((X0,Y1-.05,H-.12),(X1,Y1,H),wd,0)
    b.box((X1,Y0,0),(X1+.12,Y1,1.15),pn,1); b.box((X1,Y0,1.15),(X1+.12,Y1,H),wp,1); b.box((X1-.03,Y0,1.13),(X1,Y1,1.19),wd,1)
    b.box((X0-.12,Y0,0),(X0,-3.2,H),pn,1); b.box((X0-.12,-1.0,0),(X0,Y1,1.15),pn,1); b.box((X0-.12,-1.0,1.15),(X0,Y1,H),wp,1); b.box((X0-.12,-3.2,2.35),(X0,-1.0,H),pn,1)
    b.box((-1.55,.62,0),(1.75,1.20,1.02),wd,0); b.box((-1.62,.54,1.02),(1.82,1.26,1.065),st,0); b.box((-1.57,.60,.0),(1.77,.62,.12),br,0)
    for k in range(6): b.box((-1.45+k*.54,.60,.20),(-1.01+k*.54,.622,.92),pn,2)
    b.obj('Lobby',.004); k_=MB(); 
    for r in range(4):                                                      # key rack
        for c in range(10):
            x,z=-.95+c*.17,1.42+r*.24; k_.box((x-.075,Y1-.16,z-.10),(x+.075,Y1-.02,z-.092),wd,0); k_.box((x-.083,Y1-.16,z-.10),(x-.075,Y1-.02,z+.14),wd,2); k_.box((x-.03,Y1-.162,z-.118),(x+.03,Y1-.158,z-.100),br,0)
            if (c*7+r*3)%5: k_.cyl((x,Y1-.13,z+.09),(x,Y1-.17,z+.09),.004,br,8); k_.cyl((x,Y1-.165,z+.082),(x,Y1-.165,z+.02),.0035,br,6); k_.cyl((x,Y1-.172,z-.01),(x,Y1-.158,z-.01),.027,br,24)
            elif c%2: k_.box((x-.052,Y1-.100,z-.095),(x+.040,Y1-.098,z-.030),flat('lett',(.24,.195,.125),.95,noise=.25,nscale=14),0)
    k_.box((.758,Y1-.17,1.30),(.77,Y1-.0,2.40),wd,2); k_.box((-1.05,Y1-.17,2.36),(.77,Y1,2.39),wd,0); k_.box((-1.05,Y1-.17,1.30),(.77,Y1,1.32),wd,0); k_.obj('Key rack',.0015); asset('mantel_clock_01',(1.45,Y1-.02,1.6),0,.6) if 0 else None
def counterlamp(loc,e=16.): return desklamp(loc,(0,-.3,0),e)
def bell(loc):
    br=flat('hbrass2',(.60,.42,.16),.18,1,noise=.1); q=lathe([(0,0),(.045,0),(.046,.006),(.040,.012),(.0,.012)],flat('bb',(.02,.018,.016),.3),40,'Bell base'); q.location=loc; q=lathe([(.043,.014),(.042,.022),(.034,.040),(.018,.050),(.004,.053),(.004,.060),(0,.060)],br,48,'Bell'); q.location=loc
def revolving(x,y,ang=20,spin=0,nf=60):
    """revolving door: curved glass sides, four wings with brass push bars; stands across the wall x"""
    wd=bpy.data.materials.get('cw') or pbr('rosewood_veneer1',.9,(.62,.46,.38),rough=.5,coat=.12,key='cw'); br=flat('dbrass',(.55,.38,.14),.25,1,noise=.15); g=rainglass('Door rain',.8); r=.98; H=2.28; c=MB()
    for a0 in (58,238):
        n=16
        for i in range(n): a,b_=[math.radians(a0+64*t/n) for t in (i,i+1)]; c.quad([(r*math.cos(a),r*math.sin(a),.25),(r*math.cos(b_),r*math.sin(b_),.25),(r*math.cos(b_),r*math.sin(b_),H),(r*math.cos(a),r*math.sin(a),H)],g); 
        for i in range(n): a,b_=[math.radians(a0+64*t/n) for t in (i,i+1)]; p=lambda q,z,k: (k*math.cos(q),k*math.sin(q),z); c.quad([p(a,0,r+.02),p(b_,0,r+.02),p(b_,.25,r+.02),p(a,.25,r+.02)],wd); c.quad([p(a,0,r-.02),p(b_,0,r-.02),p(b_,.25,r-.02),p(a,.25,r-.02)],wd); c.quad([p(a,.25,r-.02),p(b_,.25,r-.02),p(b_,.25,r+.02),p(a,.25,r+.02)],wd)
        for a in (a0,a0+64): a=math.radians(a); c.box((r*math.cos(a)-.035,r*math.sin(a)-.035,0),(r*math.cos(a)+.035,r*math.sin(a)+.035,H),wd,2)
    c.cyl((0,0,H),(0,0,H+.16),r+.05,wd,64); e=c.obj('Drum'); e.location=(x,y,0); w=MB()
    for k in range(4):
        a=math.pi/2*k; f=lambda u,z,t=0:(u*math.cos(a)-t*math.sin(a),u*math.sin(a)+t*math.cos(a),z)
        def bx(u0,z0,u1,z1,m,t=.022):
            P=[f(u0,z0,-t),f(u1,z0,-t),f(u1,z0,t),f(u0,z0,t),f(u0,z1,-t),f(u1,z1,-t),f(u1,z1,t),f(u0,z1,t)]
            for q in ((0,3,2,1),(4,5,6,7),(0,1,5,4),(3,7,6,2),(0,4,7,3),(1,2,6,5)): w.quad([P[i] for i in q],m,[(P[i][2],P[i][0]+P[i][1]) for i in q])
        bx(.02,.02,.10,H-.03,wd); bx(.84,.02,.93,H-.03,wd); bx(.02,.02,.93,.28,wd); bx(.02,H-.13,.93,H-.03,wd); w.quad([f(.10,.28),f(.84,.28),f(.84,H-.13),f(.10,H-.13)],g); w.cyl(f(.12,1.02,-.06),f(.82,1.02,-.06),.012,br,12)
    q=w.obj('Wings',.002); q.location=(x,y,0); q.rotation_euler=(0,0,math.radians(ang)); q.keyframe_insert('rotation_euler',frame=1); q.rotation_euler=(0,0,math.radians(ang+spin)); q.keyframe_insert('rotation_euler',frame=nf); linear(q); return q
def wallspot(x,y,z,e=10.):
    br=flat('sbrass',(.55,.38,.14),.28,1); q=lathe([(0,-.02),(.012,-.02),(.012,.08),(.02,.085)],br,20,'Sconce'); q.location=(x,y,z); s=lathe([(.075,.0),(.045,.13)],flat('silk',(.75,.62,.42),.9,emit=2.4,ecol=(1,.62,.30)),32,'Silk shade'); s.location=(x,y,z+.07); s.visible_shadow=False; point((x,y,z+.13),e,(1,.66,.36),.05)
def street_out(x=-7.):
    b=MB(); b.quad([(x-2,-9,-1),(x-2,6,-1),(x-2,6,6),(x-2,-9,6)],flat('outnight',(.02,.03,.05),1,emit=.35,ecol=(.32,.50,.85))); b.quad([(x-2,-9,-.04),(-3.6,-9,-.04),(-3.6,6,-.04),(x-2,6,-.04)],flat('outwet',(.03,.035,.04),.12,noise=.3,nscale=8,bump=.4)); b.obj('Outside'); lm=flat('outl',(1,.7,.4),emit=30,ecol=(1,.62,.28)); hs=MB(); dk=flat('outhouse',(.02,.024,.03),.9,emit=.05,ecol=(.32,.5,.85)); wn=flat('outwin',(1,.6,.3),emit=5,ecol=(1,.55,.22)); rr=random.Random(8); y=-9.
    while y<5:
        w=rr.uniform(2.0,3.0); h=rr.uniform(2.9,4.2); hs.box((x-1.6,y,-.1),(x-.9,y+w-.05,h),dk,2)
        for k in range(int(w/.9)):
            for z in (.95,2.2):
                if rr.random()<.45: hs.box((x-.9,y+.3+k*.85,z),(x-.89,y+.75+k*.85,z+.8),wn,2)
        y+=w
    hs.obj('Houses')
    fog((x-1,-9,-.1),(-4.7,6,5),.10,(.7,.82,1),.4,name='Street haze')
    for y,z in ((-4.2,2.8),(-1.6,2.2),(-3.0,1.5),(-.4,2.9)): bpy.ops.mesh.primitive_uv_sphere_add(radius=.07,location=(x-.5,y,z)); bpy.context.object.data.materials.append(lm)
def hotel(S):
    CZ=1.065
    if S in(59,85,89): return counter(S)
    if S==64: return shoes()
    lobby(); street_out(); fog((-3.5,-4.5,0),(3.3,2.1,2.8),.035,(1,.92,.8),.4)
    if S==56:
        her.place(root,1.30,-.20,-56); [wallspot(x,2.05,1.75,9.) for x in (-2.6,2.5)]; revolving(-3.6,-2.1,28); counterlamp((1.2,.95,CZ),20.); bell((.25,.80,CZ)); 
        area((-2.9,-2.0,2.2),(.6,-.3,1.2),EV('KEY',64.),1.1,(.80,.88,1)); area((2.4,.9,2.4),(.8,-.3,1.3),EV('RIM',60.),.5,(1,.68,.38)); area((.2,-3.6,1.7),(.7,-.3,1.0),EV('FILL',7.),1.2,(.6,.75,1))
        shoot([(1,(-.25,-3.05,1.16),(.75,-.45,1.12)),(58,(.02,-2.75,1.18),(.45,-.65,1.14))],45,2.2,[(1,(1.1,-.45,1.3)),(58,(.55,-.8,1.3))])
    elif S==58:
        her.place(root,-.15,-.55,0); root.rotation_euler=(0,0,math.radians(180)); her.place(root,.1,-.95,180); her.carry(sk,'R',rz=90,scale=.62); [wallspot(x,2.05,1.75,8.) for x in (-2.2,2.5)]; counterlamp((-1.15,.90,CZ),20.); bell((.45,.76,CZ)); book(('guest_0','guest_1'),(-.30,.86,CZ),6) if 0 else page('guest_0',.30,.22,(-.35,.84,CZ+.001),6)
        area((-2.7,-1.4,2.3),(.0,-.4,1.1),EV('KEY',70.),.8,(.50,.68,1)); area((2.2,1.6,2.3),(.1,-.2,1.2),EV('RIM',70.),.5,(1,.68,.38)); area((1.9,-2.3,1.0),(.35,-.9,.75),EV('HF',9.),.5,(.75,.84,1)); shoot([(1,(1.75,-2.10,1.42),(.08,-.1,1.16)),(60,(1.55,-1.80,1.40),(.05,.1,1.16))],40,2.2,[(1,(.1,-.7,1.2)),(60,(.1,-.2,1.2))])
    elif S==61:
        import people; a=actor('receptionist',(0,0,0),0); A=people.put(a,'61') if not os.environ.get('RAWCAST') else None; (setattr(a,'location',(0,1.48,a['base'])),setattr(a,'rotation_euler',(0,0,math.radians(-2)))) if A is None else None; page('guest_0',.30,.22,(.05,.82,CZ+.001),4,seed=2); page('guest_1',.30,.22,(.352,.80,CZ+.001),4,seed=3); pencil((.10,.72,CZ),18); bell((-.52,.78,CZ)); counterlamp((-1.0,.98,CZ),24.)
        satin(a); bpy.context.view_layer.update(); hm=a.pose.bones['head'].matrix.to_3x3()@a.data.bones['head'].matrix_local.to_3x3().inverted()@Vector((0,-1,0)); hc=a.matrix_world@a.pose.bones['head'].head; kd=Matrix.Rotation(math.radians(EV('KA',-82)),3,'Z')@(a.matrix_world.to_3x3()@hm); print('FACES',hm[:],'head',hc[:])
        only([area((hc.x+kd.x*1.25,hc.y+kd.y*1.25,hc.z+EV('KH',.31)),hc,EV('KEY',18.),EV('KS',.9),(1,.76,.50)),area((1.5,2.3,2.1),(0,1.55,1.45),EV('RIM',24.),.60,(.50,.68,1))],family(a)); only([area((-.2,-.5,1.9),(0,1.5,1.3),EV('FR',5.),.9,(1,.86,.70))],[o for o in family(a) if not o.name.startswith('Head and neck')],'cloth'); only([area((-.2,-.5,1.9),(0,1.5,1.3),EV('FH',2.0),.9,(1,.86,.70))],[o for o in family(a) if o.name.startswith('Head and neck')],'head'); area((.5,1.2,2.6),(.4,2.15,1.6),34,.7,(1,.7,.42)); shoot([(1,(-0.78,-0.14,1.46),(.06,1.40,1.38)),(69,(-0.72,0.07,1.44),(.05,1.40,1.39))],38,2.2,[(1,(0,1.48,1.5)),(69,(0,1.48,1.5))])
    elif S in(62,63):
        her.place(root,-1.75 if S==62 else -3.15,-2.1,-90); her.carry(sk,'R',rz=0,scale=.72); revolving(-3.6,-2.1,46,-30 if S==62 else -24); rain((-7.5,-5,0),(-4.7,1,3.4),700)
        area((-6.2,-2.6,3.0),(-2.8,-2.1,.9),EV('KEY',420.),1.4,(.45,.65,1)); area((.6,-3.9,2.4),(-2.4,-2.1,1.0),EV('WARM',36.),.7,(1,.68,.38)); wallspot(-1.9,2.05,1.75,8.)
        if S==62: shoot([(1,(.75,-1.35,1.50),(-2.9,-2.12,1.12)),(66,(.35,-1.45,1.50),(-3.0,-2.12,1.12))],46,2.4,[(1,(-1.9,-2.1,1.2)),(66,(-2.4,-2.1,1.2))])
        else: shoot([(1,(-1.75,-1.35,1.42),(-3.6,-2.2,1.25)),(47,(-1.92,-1.42,1.42),(-3.6,-2.2,1.25))],55,2.8,[(1,(-2.95,-1.9,1.3)),(47,(-2.95,-1.9,1.3))])
def counter(S):
    lobby(); CZ=1.065; Y=.90; [wallspot(x,2.05,1.75,8.) for x in (-1.6,1.4)]; sk_=flat('skinp',(.50,.475,.445),.58,noise=.12,nscale=70,bump=.35,spec=.4)
    if S in(59,89):
        n=5 if S==59 else 4
        for k in range(n): money.loose(1 if k%2 else 0,(-.02+.017*k,Y-.10+.006*k,CZ+.0007+.0012*k),78+k*5,5+k,cup=.004,vee=.004)
        hand('R',(.20,Y-.36,CZ+.145),(-.46,.86,-.40),(-.25,.15,-.95),50,.75,30,mat=glove(),src='constable',sleeve='dark',elbow=(.46,Y-.86,CZ+.34),pinch=(.045,Y-.19,CZ+.045)); m=money.loose(0,(.03,Y-.13,CZ+.043),58,17,cup=.010,vee=.010,tilt=(-10,6)); S==59 and hand('L',(-.27,Y-.33,CZ+.036),(.42,.90,.10),(.05,.05,-1),-16,.5,10,mat=glove(),src='constable',sleeve='dark',elbow=(-.52,Y-.90,CZ+.11))
        bell((.36,Y+.10,CZ)); counterlamp((-.52,Y+.18,CZ),20.)
        if S==89:
            page('bill',.148,.21,(-.15,Y+.005,CZ+.0006),6,seed=4); area((.55,Y+.25,CZ+.55),(.10,Y-.20,CZ+.06),EV('HL',5.),.25,(.80,.88,1)); shoot_=[(1,(-.07,Y-.64,CZ+.46),(-.02,Y-.04,CZ)),(82,(-.12,Y-.46,CZ+.38),(-.12,Y-.01,CZ))]
        else: page('guest_0',.30,.22,(-.40,Y+.02,CZ+.0006),10,seed=4); shoot_=[(1,(-.22,Y-.80,CZ+.34),(.0,Y-.09,CZ+.03)),(70,(-.14,Y-.62,CZ+.30),(.01,Y-.09,CZ+.03))]
        area((.9,Y+.3,1.9),(0,Y-.1,CZ),14,.35,(.50,.68,1)); area((-.4,Y-1.,2.2),(0,Y-.1,CZ),EV('FILL',7.),.6,(1,.8,.6)); shoot(shoot_,48,3.0,[(1,(.02,Y-.13,CZ+.03)),(82,(.0,Y-.12,CZ+.03))])
    elif S==85:
        fobkey((.03,Y-.13,CZ),20,'fob_407'); hand('R',(.25,Y-.33,CZ+.14),(-.66,.48,-.58),(-.45,-.05,-.88),46,.85,34,mat=glove(),src='constable',sleeve='dark',elbow=(.64,Y-.62,CZ+.43),pinch=(.055,Y-.124,CZ+.008)); hand('L',(-.36,Y+.26,CZ+.040),(.72,-.66,-.08),(.05,.05,-1),16,.8,18,mat=sk_,src='receptionist',sleeve='green',elbow=(-.66,Y+.62,CZ+.10))
        bell((-.40,Y-.12,CZ)); counterlamp((.42,Y+.24,CZ),18.); area((-.9,Y-.5,1.9),(0,Y-.1,CZ),26,.35,(.50,.68,1)); area((.1,Y+.5,1.8),(0,Y-.1,CZ),14,.35,(1,.78,.52)); shoot([(1,(-.12,Y-.54,CZ+.36),(.01,Y-.11,CZ+.01)),(83,(-.06,Y-.42,CZ+.33),(.02,Y-.12,CZ+.01))],52,2.8,[(1,(.02,Y-.13,CZ+.01)),(83,(.03,Y-.13,CZ+.01))])
def fobkey(loc,rz=0,art='fob_407',tilt=0):
    """hotel key on a heavy brass fob; the fob is cut and stamped by a height map"""
    e=link(bpy.data.objects.new('Fob key',None)); br=flat('fobbrass',(.52,.36,.13),.30,1,noise=.18,nscale=40); N=br.node_tree.nodes; Lk=br.node_tree.links; b=N['Principled BSDF']; t=N.new('ShaderNodeTexImage'); t.image=img(f'{R.stage.A2}/{art}.jpg','Non-Color'); u=N.new('ShaderNodeUVMap'); Lk.new(u.outputs[0],t.inputs[0]); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=1; bp.inputs['Distance'].default_value=.0016; Lk.new(t.outputs[0],bp.inputs['Height']); Lk.new(bp.outputs[0],b.inputs['Normal']); mx=N.new('ShaderNodeMix'); mx.data_type='RGBA'; mx.inputs[6].default_value=(.40,.265,.095,1); mx.inputs[7].default_value=(.035,.022,.010,1); sm_=N.new('ShaderNodeMath'); sm_.operation='MULTIPLY'; sm_.inputs[1].default_value=.92; Lk.new(t.outputs[0],sm_.inputs[0]); Lk.new(sm_.outputs[0],mx.inputs[0]); Lk.new(mx.outputs[2],b.inputs['Base Color']); nn_=N.new('ShaderNodeTexNoise'); nn_.inputs['Scale'].default_value=14; nn_.inputs['Detail'].default_value=9; rr_=N.new('ShaderNodeMapRange'); rr_.inputs[1].default_value=.35; rr_.inputs[2].default_value=.7; rr_.inputs[3].default_value=.24; rr_.inputs[4].default_value=.52; tc_=N.new('ShaderNodeTexCoord'); Lk.new(tc_.outputs['UV'],nn_.inputs['Vector']); Lk.new(nn_.outputs[0],rr_.inputs[0]); Lk.new(rr_.outputs[0],b.inputs['Roughness']); pl=flat('plainbrass',(.40,.265,.095),.34,1,noise=.18,nscale=40)
    w,h_=img(f'{R.stage.A2}/{art}.jpg').size; a=w/h_; H=.042; W=H*a if a>1 else H; H=H if a>1 else W/a; n=72; P=[]
    for i in range(n): q=6.283*i/n; p=5 if abs(a-1)>.1 else 2.05; P.append((W/2*abs(math.cos(q))**(2/p)*math.copysign(1,math.cos(q)),H/2*abs(math.sin(q))**(2/p)*math.copysign(1,math.sin(q))))
    m=MB(); T=.0055; ins=[(x*.965,y*.955) for x,y in P]; m.quad([(x,y,T) for x,y in ins],br,[(x/W+.5,y/H+.5) for x,y in ins])
    for i in range(n): j=(i+1)%n; m.quad([(*P[i],0),(*P[j],0),(*P[j],T-.0012),(*P[i],T-.0012)],pl); m.quad([(*P[i],T-.0012),(*P[j],T-.0012),(*ins[j],T),(*ins[i],T)],pl)
    m.obj('Fob').parent=e; bpy.ops.mesh.primitive_torus_add(major_radius=.013,minor_radius=.0011,major_segments=48,minor_segments=10,location=(-W/2-.0095,0,.0030),rotation=(math.radians(8),0,0)); q=bpy.context.object; q.data.materials.append(pl); q.parent=e; bpy.ops.object.shade_smooth()
    st=flat('keysteel',(.45,.42,.36),.30,1,noise=.2); k=link(bpy.data.objects.new('Key',None)); k.parent=e; k.location=(-W/2-.022,.004,.003); k.rotation_euler=(0,0,math.radians(162)); bpy.ops.mesh.primitive_torus_add(major_radius=.0125,minor_radius=.0024,major_segments=48,minor_segments=12,location=(.010,0,0)); q=bpy.context.object; q.scale=(.85,1.1,.8); q.data.materials.append(st); q.parent=k; bpy.ops.object.shade_smooth()
    b=MB(); b.cyl((.0205,0,0),(.072,0,0),.0027,st,20); b.cyl((.021,0,0),(.0245,0,0),.0042,st,20); b.box((.057,-.0135,-.0011),(.061,0,.0011),st,0); b.box((.0625,-.0155,-.0011),(.069,0,.0011),st,0); b.box((.0605,-.0085,-.0011),(.063,0,.0011),st,0); b.obj('Blade',.0004).parent=k
    e.location=loc; e.rotation_euler=(math.radians(tilt),0,math.radians(rz)); return e
def shoes():
    """64: rubber boots step out onto wet cobbles, seen from the ground"""
    import street; street.ground(3.2,3,-9,.012); her.place(root,.05,.9,0,-.024); [setattr(next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs['Base Color'],'default_value',(.012,.022,.045,1)) for o in family(root) if o.name.startswith(('Rubber boots','Boot soles')) for m in o.data.materials if not next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs['Base Color'].is_linked]
    b=MB(); wl=pbr('old_stone_wall',.45,(.42,.42,.42),rough=.7,key='s'); b.box((-3.2,1.9,0),(3.2,2.1,3),wl,0); b.obj('Wall'); point((1.5,-5.6,2.6),EV('LAMP',220.),(1,.60,.27),.08); point((-1.2,1.3,2.4),EV('DOOR',50.),(1,.66,.34),.10); area((-1.8,-6.5,3.2),(0,0,.3),EV('BACK',260.),1.4,(.48,.68,1)); area((2.2,2.0,2.2),(0,.3,.3),60,.6,(.5,.7,1)); rain((-1.6,-3,0),(1.6,1.6,1.6),900,length=.09,r=.0008); splashes(-1.6,1.6,-2.6,1.2,420,z=lambda x,y:-.008); fog((-3,-9,0),(3,1.9,3),.05,(.8,.88,1),.5)
    shoot([(1,(-.42,-1.85,.13),(.03,.55,.20)),(62,(-.36,-1.65,.12),(.03,.35,.19))],50,2.2,[(1,(.05,.55,.12)),(62,(.05,.1,.12))])
def corridor(S):
    """hotel corridor: numbered doors, runner, wall lamps"""
    pn=pbr('dark_paneled_wood',.45,(.62,.46,.36),rough=.6,key='pan'); wp=pbr('quatrefoil_jacquard_fabric',1.7,(.30,.25,.16),rough=.95,bump=.25,sat=.6,key='wp'); fl=pbr('dark_wood',.7,(.40,.32,.26),rough=.45,key='cfl'); cp=pbr('dirty_carpet',.9,(.36,.055,.04),rough=1,key='run'); cp2=flat('runedge',(.35,.24,.09),.95,bump=.4,nscale=400); wd=pbr('rosewood_veneer1',.9,(.70,.50,.40),rough=.5,coat=.12,key='cw'); ce=flat('ceil',(.42,.38,.30),.95); br=flat('hbrass',(.55,.38,.14),.28,1,noise=.15); w=.95; b=MB(); Y0,Y1,H=-9.5,4.0,2.6
    b.box((-w,Y0,-.05),(w,Y1,0),fl,1); b.box((-w,Y0,H),(w,Y1,H+.1),ce,1); b.box((-w,Y0-.1,0),(w,Y0,H),wp,0); b.box((-w,Y1,0),(w,Y1+.1,H),wp,0); b.box((-.52,Y0,0),(.52,Y1,.007),cp,1)
    for x in (-.47,.47): b.box((x-.018,Y0,.007),(x+.018,Y1,.0085),cp2,1)
    D=[(s,y) for s in(-1,1) for y in (3.0,.9,-1.2,-3.3,-5.4,-7.5)]
    for s in (-1,1):
        ys=sorted(y for q,y in D if q==s); e=[Y0]+[v for y in ys for v in (y-.45,y+.45)]+[Y1]; f=lambda a,c:(min(s*a,s*c),max(s*a,s*c))
        for a,c in zip(e[::2],e[1::2]): 
            for z0,z1,m in ((0,.95,pn),(.95,H,wp)): x0,x1=f(w,w+.12); b.box((x0,a,z0),(x1,c,z1),m,1)
            x0,x1=f(w-.025,w); b.box((x0,a,.93),(x1,c,.985),wd,1); b.box((x0,a,0),(x1,c,.13),wd,1)
        for y in ys:
            x0,x1=f(w,w+.12); b.box((x0,y-.45,2.08),(x1,y+.45,H),wp,1); x0,x1=f(w-.03,w+.02)
            for a,c in ((y-.52,y-.45),(y+.45,y+.52)): b.box((x0,a,0),(x1,c,2.15),wd,2)
            b.box((x0,y-.52,2.08),(x1,y+.52,2.15),wd,1); x0,x1=f(w+.03,w+.075); d=MB(); d.box((x0,y-.45,0.01),(x1,y+.45,2.08),wd,2); x0,x1=f(w+.012,w+.04)
            for z0,z1 in ((.15,.85),(1.0,1.95)):
                for a,c in ((y-.36,y-.04),(y+.04,y+.36)): d.box((x0,a,z0),(x1,c,z1),wd,2)
            d.cyl((s*(w+.03),y-.38,1.02),(s*(w-.03),y-.38,1.02),.010,br,12); d.cyl((s*(w-.03),y-.38,1.02),(s*(w-.03),y-.27,1.02),.009,br,12); d.obj('Door',.003); cu=bpy.data.curves.new('no','FONT'); cu.body=str(401+(ys.index(y))*2+(0 if s<0 else 1)); cu.size=.075; cu.extrude=.002; cu.align_x='CENTER'; cu.materials.append(br); t=link(bpy.data.objects.new('no',cu)); t.location=(s*(w+.009),y,1.60); t.rotation_euler=(math.radians(90),0,math.radians(-90*s)); 
    b.obj('Corridor',.003)
    for s,y in ((-1,2.0),(1,-.2),(-1,-2.3),(1,-4.4),(-1,-6.5)): wallspot(s*(w-.09),y,1.62,EV('SC',13.))
    if S==88:
        import people; a=actor('chambermaid',(0,0,0),0); A=people.put(a,'88'); tc_=asset('tool_cart',(-.34,-2.405,0),90,.95); bpy.context.view_layer.update(); print('CART',tc_.get('dim') and list(tc_['dim']),[round(v,3) for c in [q for q in tc_.children_recursive if q.type=='MESH'][:1] for v in (min((c.matrix_world@Vector(w)).y for w in c.bound_box),max((c.matrix_world@Vector(w)).y for w in c.bound_box),max((c.matrix_world@Vector(w)).z for w in c.bound_box),min((c.matrix_world@Vector(w)).x for w in c.bound_box),max((c.matrix_world@Vector(w)).x for w in c.bound_box))])
        ch=flat('carthandle',(.50,.49,.46),.25,1,noise=.1); b_=MB(); b_.cyl((-.66,-1.765,.985),(-.02,-1.765,.985),.0125,ch,20); [b_.cyl((x_,-1.765,.985),(x_,-1.83,.86),.010,ch,14) for x_ in (-.655,-.025)]; b_.obj('Cart handle')                     # the bar she pushes it by
        lin=flat('linen',(.62,.61,.57),.95,bump=.4,nscale=500); [G.towel((-.34+.012*((k*7)%3-1),-2.62+.34*(k%2),.905+.047*(k//2)),(k*37%5-2)*1.6,lin,.31,.225,seed=k+1,stack=k//2) for k in range(6)]
        area((.2,1.2,2.3),(-.2,-1.6,1.3),EV('KEY',34.),.7,(.55,.72,1)); area((.6,-3.6,1.9),(-.35,-1.6,1.4),EV('FILL',9.),.5,(1,.76,.5)); fog((-.94,-9.4,0),(.94,3.9,2.5),.04,(1,.9,.76),.4); shoot([(1,(.62,-3.95,1.34),(-.20,-1.75,1.20)),(74,(.54,-3.55,1.36),(-.22,-1.65,1.24))],38,2.2,[(1,(-.36,-1.65,1.4)),(74,(-.36,-1.65,1.4))])
    if S in(60,87):
        her.place(root,.05,-3.6 if S==60 else -.4,180 if S==60 else 0); her.carry(sk,'R',rz=90,scale=.66); fog((-.94,-9.4,0),(.94,3.9,2.5),.05,(1,.9,.76),.4)
        if S==60: area((0,2.6,2.3),(0,-3,1.0),EV('KEY',46.),.8,(.55,.72,1)); area((-.3,-6.8,2.2),(0,-3,1.0),18,.8,(1,.72,.45)); shoot([(1,(-.42,-6.9,.42),(.06,-3.2,1.05)),(70,(-.40,-6.4,.42),(.06,-2.6,1.05))],38,2.2,[(1,(.05,-3.7,1.0)),(70,(.05,-2.6,1.0))])
        else: area((.4,3.0,2.3),(0,-.6,1.2),EV('KEY',30.),.6,(.55,.72,1)); area((.75,-2.9,1.9),(0,-.8,1.35),EV('FR',16.),.7,(1,.80,.58)); shoot([(1,(.38,-3.5,.72),(-.04,-.3,1.30)),(74,(.30,-3.35,.72),(-.04,-.9,1.36))],42,2.2,[(1,(0,-.5,1.4)),(74,(0,-1.4,1.4))])

def police2(S):
    z=.79
    if S==71:                                       # decoding under the lamp
        office(); import people; a=indoor(actor('detective_younger',(.0,.70,0),0)); A=people.put(a,'71'); asset('painted_wooden_chair_01',(.0,.98,0),0); sc().frame_set(30); bpy.context.view_layer.update()
        for n_,x,y,r,w,h in (('rep_1',.32,-.10,-12,.21,.297),('code_0',-.03,.19,4,.15,.21),('rep_2',-.36,.02,14,.21,.297),('code_1',.30,.18,-20,.12,.168)): page(n_,w,h,(x,y,z+.0006+abs(x)*.001),r,seed=int(abs(x)*50)+2)
        p_=pencil((0,0,0),0,.15); g_=cast.pinch(a,'R'); d_=Vector((-.30,.42,.80)).normalized(); tip=g_-d_*((g_.z-z-.0015)/d_.z); q_=(-d_).to_track_quat('X','Z'); p_.rotation_mode='QUATERNION'; p_.rotation_quaternion=q_; p_.location=tip+d_*.171; pb=a.pose.bones['hand.R']; bpy.context.view_layer.update(); rel=(a.matrix_world@pb.matrix).inverted()@p_.matrix_world
        for f in range(1,87): sc().frame_set(f); p_.matrix_world=a.matrix_world@pb.matrix@rel; p_.keyframe_insert('location',frame=f); p_.keyframe_insert('rotation_quaternion',frame=f)
        sc().frame_set(1)
        desklamp((-.44,.20,z),(.35,-.10,0),46.); ashtray((.52,.02,z)); cup((-.66,-.10,z)); book((f'{R.stage.A2}/code_0.jpg',f'{R.stage.A2}/code_0.jpg'),(-.20,-.20,z),10); only([area((-.7,-.7,1.35),(.02,.55,1.2),EV('FACE',7.),.4,(1,.74,.48))],family(a)); area((1.5,1.2,2.3),(.1,.7,1.1),20,.5,(.45,.65,1)); dustfog(.10,(-2.3,-3.3,0),(2.9,1.8,2.9))
        shoot([(1,(-.70,-.92,1.40),(-.01,.30,1.03)),(84,(-.30,-1.02,1.38),(.0,.30,1.03))],36,2.4,[(1,(-.05,.20,.95)),(84,(-.05,.20,.95))])
    elif S==73:                                     # his face, lamp light from below
        office(); import people; a=indoor(actor('detective_younger',(.0,.70,0),0)); A=people.put(a,'73'); asset('painted_wooden_chair_01',(.0,.98,0),0); sc().frame_set(50); bpy.context.view_layer.update(); H_=(a.matrix_world@a.pose.bones['head'].head)+Vector((0,-.02,.09)); sc().frame_set(1); desklamp((-.44,.20,z),(.35,-.10,0),30.); page('code_0',.15,.21,(-.02,.03,z+.001),4); 
        area((H_.x-.62,H_.y-.30,H_.z+.02),H_+Vector((0,0,.02)),EV('KEY',6.),.22,(1,.70,.42)); area((H_.x+.55,H_.y+.12,H_.z+.85),H_,EV('RIM',5.),.20,(.45,.65,1)); dustfog(.10,(-2.3,-3.3,0),(2.9,1.8,2.9)); shoot([(1,(H_.x+.26,H_.y-1.10,H_.z-.05),(H_.x-.03,H_.y,H_.z-.05)),(89,(H_.x+.18,H_.y-.82,H_.z-.04),(H_.x-.02,H_.y,H_.z-.02))],58,2.2,[(1,(H_.x,H_.y-.09,H_.z)),(89,(H_.x,H_.y-.09,H_.z))])
    elif S==83:                                     # calendar and notes with red string, on the same board
        import board; bpy.ops.wm.read_factory_settings(use_empty=True); world((.25,.4,.6),.03); random.seed(5); board.frame_and_felt(); c=page('calendar',.34,.3555,(.02,.06,.0004),-1.2,seed=3,n=60); 
        for x,y in ((-.12,.215),(.17,.210)): board.pin(x,y,.001,'steel',(5,8))
        W_c=lambda col,row:(.02-.17+.34*(col+.5)/7.0,.06+.1777-.3555*(.305+row*.128)); A={}
        P=[('note_a',-.30,.14,.125,5),('note_b',-.31,-.05,.125,-6),('ticket',.30,.17,.125,7),('note_c',.31,.02,.13,-5),('pl_1',.33,-.15,.20,4),('pl_0',-.33,-.20,.20,-4),('typed',.02,-.21,.20,2),('pl_2',-.52,.06,.20,3),('pl_4',.54,.10,.20,-4),('typed',-.54,-.15,.19,-5),('typed',.55,-.10,.18,5),('pl_3',-.10,-.29,.18,-6),('pl_2',.20,-.31,.18,5)]
        for k,(n_,x,y,w,r) in enumerate(P): board.put(n_,x,y,w,r,.0012 if k<4 else -.003,seed=k+3); A[k]=board.pin(x,y+.045,.004,'red' if k<4 else 'steel')
        days=[board.pin(*W_c(*q),.002,'red') for q in ((3,3),(0,4),(6,4))]; board.thread([A[0],days[0],days[1],days[2],A[2]],.010,seed=2); board.thread([A[1],days[1]],.008,seed=4); board.thread([days[2],A[3]],.008,seed=6)
        area((-.42,.42,.80),(.02,.02,0),EV('KEY',6.2),.6,(1,.84,.64),spread=80); area((.7,-.5,.8),(0,0,0),1.0,.7,(.42,.60,1)); fog((-1.2,-1.2,-.06),(1.2,1.2,1.0),.10,(1,.95,.88),.6)
        shoot([(1,(-.16,-.33,.37),(-.09,.045,.0)),(86,(.13,-.32,.35),(.08,.02,.0))],36,5.0,[(1,(-.05,.03,.004)),(86,(.08,.0,.004))])
    elif S==106:                                    # the chief at the press table
        office(); import people; a=actor('police_chief',(.02,.70,0),0); A=people.put(a,'106'); asset('painted_wooden_chair_01',(.02,.98,0),0); bpy.context.view_layer.update()
        ch=flat('micch',(.50,.49,.47),.22,1,noise=.1); dk=flat('micdk',(.015,.015,.016),.45); gm=flat('micmesh',(.22,.22,.22),.45,1,bump=1,nscale=900)
        for x,y,rz,k in ((-.30,-.08,18,0),(-.10,-.14,6,1),(.12,-.13,-8,2),(.31,-.05,-22,0)):
            e=link(bpy.data.objects.new('Mic',None)); b=lathe([(0,0),(.055,0),(.056,.008),(.050,.014),(.012,.020),(0,.020)],dk,40,'Mic foot',e); hh=.17+.02*k; q=MB(); q.cyl((0,0,.015),(0,.0,hh),.0042,ch,14); q.obj('Mic stem').parent=e; m=lathe([(0,-.062),(.009,-.062),(.0105,-.05),(.0115,0),(.0125,.004),(.0135,.012),(.0135,.030),(.0110,.040),(0,.043)],ch if k==1 else dk,32,'Mic body',e); m.location=(0,.006,hh+.02); m.rotation_euler=(math.radians(-58),0,0); g_=lathe([(.0142,.008),(.0145,.030),(.0116,.0415),(0,.0445)],gm,32,'Mic grille',e); g_.location=m.location; g_.rotation_euler=m.rotation_euler; e.location=(x,y,z); e.rotation_euler=(0,0,math.radians(rz)); cord([(x,y-.05,z+.004),(x+.03,y-.16,z+.004),(x-.02,y-.30,z+.004),(x+.01,-.48,z-.02)],.0025)
        page('rep_0',.21,.297,(.02,.09,z+.0006),2); asset('tea_set_01',(.66,.10,z),0,.7) if 0 else None; cup((.60,.05,z)); area((-1.5,-1.9,2.1),(0,.7,1.3),EV('KEY',95.),.5,(1,.90,.76)); area((1.3,1.4,2.4),(0,.75,1.3),EV('RIM',40.),.5,(.45,.65,1)); area((1.4,-1.6,1.6),(0,.7,1.2),EV('FILL',7.),.7,(.6,.75,1)); dustfog(.08,(-2.3,-3.3,0),(2.9,1.8,2.9)); area((1.55,1.0,2.4),(1.0,1.9,1.8),12,.5,(1,.75,.5))
        shoot([(1,(.42,-1.50,1.36),(.02,.55,1.05)),(74,(.32,-1.20,1.33),(.02,.55,1.08))],42,2.2,[(1,(.02,.66,1.3)),(74,(.02,.66,1.3))])
    else:                                           # 107: morning papers in tied bundles
        table('wood_table_worn',1.0,(.30,.26,.24),.7); st=flat('twine',(.36,.28,.16),.95,bump=1,nscale=1800); pe=flat('newsedge',(.50,.48,.42),.97,noise=.35,nscale=260,bump=.25,spec=.1)
        def bundle(n_,x,y,rz,cnt=16,sd=1):                 # every paper is a stack of thin sheets folded round a soft edge, pressed down where the twine runs, loose and uneven everywhere else
            import mathutils; nz=lambda a,b_,c: mathutils.noise.noise(Vector((a,b_,c))); e=link(bpy.data.objects.new('Papers',None)); r=random.Random(sd); w,h=.29,.40; t=.0042; near=y<.2; m_=6 if near else 4; nx=30 if near else 16; hh=cnt*t; cx,cy=.01,.02
            def dz(X,Y,k): f=(k+1)/cnt; tie=max(math.exp(-((X-cx)/.030)**2),math.exp(-((Y-cy)/.030)**2)); ed=max(abs(X)/(w/2),abs(Y)/(h/2)); return f*(-.0042*tie*hh/.07+.0040*nz(X*7,Y*6,sd*3.1+k*.11)+.0016*nz(X*22,Y*17,k*.5+sd)*ed-.0050*sm((ed-.55)/.5)*(.6+.8*nz(X*4,Y*4,sd+9)))
            vs=[]; fs=[]; uv=[]; top=[]
            for k in range(cnt):
                dx,dy,ro=r.uniform(-.006,.006),r.uniform(-.005,.005),r.uniform(-.012,.012); z0=k*t+t/2
                for j_ in range(m_):
                    R=(j_+.6)/m_*t*.47; jx,jy=r.uniform(-.0012,.0012),r.uniform(-.0015,.0015); pr=[]; ny=14 if near else 8
                    for a in range(ny+1): pr.append((h/2+jy-(h-t/2)*a/ny,-R))                                     # under side, back to front
                    for a in range(1,8): q=math.pi*a/8; pr.append((-h/2+t/2-R*1.25*math.sin(q),-R*math.cos(q)))     # round the fold at the front
                    for a in range(ny+1): pr.append((-h/2+t/2+jy*.7+(h-t/2)*a/ny,R))
                    b0=len(vs); M=len(pr)
                    for a,(Y,Z) in enumerate(pr):
                        for c in range(nx+1):
                            X=-w/2+w*c/nx+jx+(.0007*nz(Y*30,j_,k) if c in(0,nx) else 0); zz=z0+Z+dz(X,Y,k)+(j_/m_-.5)*.0009*nz(X*16,Y*13,k*3+j_)*(1 if Z>0 else -1); XX=X*math.cos(ro)-Y*math.sin(ro)+dx; YY=X*math.sin(ro)+Y*math.cos(ro)+dy; vs.append((XX,YY,max(.0002,zz)))
                            uv.append((min(1,max(0,X/w+.5)),min(1,max(0,Y/h+.5))))
                    for a in range(M-1):
                        for c in range(nx): q=b0+a*(nx+1)+c; fs.append((q,q+1,q+nx+2,q+nx+1)); top.append(1 if k==cnt-1 and j_==m_-1 and a>=ny+3 else 0)
            me=bpy.data.meshes.new('Papers'); me.from_pydata(vs,[],fs); o=link(bpy.data.objects.new('Folded papers',me)); o.parent=e; p=page(n_,w,h,(0,0,hh),0,seed=sd,n=8); mt=[x for x in p.data.materials][0]; bpy.data.objects.remove(p,do_unlink=True); me.materials.append(pe); me.materials.append(mt); me.polygons.foreach_set('material_index',top); me.polygons.foreach_set('use_smooth',[True]*len(fs)); u=me.uv_layers.new(name='UVMap'); u.data.foreach_set('uv',[v for l in me.loops for v in uv[l.vertex_index]]); me.update()
            tz=lambda X,Y: hh+dz(X,Y,cnt-1)+.0012
            for ax in (0,1):
                L_=(w if ax==0 else h)/2; P=[]
                for q in range(-10,11): s_=q/10*(L_+.001); P.append((s_,cy,tz(s_,cy)) if ax==0 else (cx,s_,tz(cx,s_)))
                lo=[(P[0][0]-(.0035 if ax==0 else 0),P[0][1]-(0 if ax==0 else .0045),z_) for z_ in (.001,hh*.5,hh*.9)]; up=[(P[-1][0]+(.0035 if ax==0 else 0),P[-1][1]+(0 if ax==0 else .0035),z_) for z_ in (hh*.9,hh*.5,.001)]; curve(lo+P+up,.0010,st,'Twine',True,4,e)
            g_=tz(cx,cy); curve([(cx,cy,g_+.0015),(cx+.022,cy+.020,g_+.006),(cx+.036,cy+.004,tz(cx+.036,cy+.004)+.001),(cx+.012,cy-.002,g_+.002),(cx-.024,cy+.022,g_+.006),(cx-.038,cy+.002,tz(cx-.038,cy+.002)+.001),(cx,cy,g_+.002),(cx+.02,cy-.03,tz(cx+.02,cy-.03)+.0006),(cx+.034,cy-.052,tz(cx+.034,cy-.052)+.0004)],.0010,st,'Bow',parent=e); e.location=(x,y,0); e.rotation_euler=(0,0,math.radians(rz)); return hh
        bundle('news_0',-.10,0,8,18,2); bundle('news_1',.27,.06,-9,13,4); bundle('news_0',-.42,.32,-14,26,5); bundle('news_1',.02,.50,5,34,7); bundle('news_0',.45,.52,12,24,8)
        lamplight((-.62,.62,.80),(.0,.0,.08),EV('KEY',72.),60,(1,.80,.54)); area((.9,-.3,.8),(0,0,.05),6.,.5,(.40,.62,1)); dustfog(.18); shoot([(1,(-.16,-.62,.46),(-.04,.0,.08)),(76,(.10,-.56,.42),(.08,.03,.07))],36,3.6,[(1,(-.06,-.02,.08)),(76,(.12,.0,.07))])
def room407():
    """hotel room: half drawn curtains, rain, her outline by the window"""
    wp=pbr('quatrefoil_jacquard_fabric',1.7,(.24,.26,.20),rough=.95,bump=.25,sat=.5,key='wp'); fl=pbr('dark_wood',.7,(.40,.32,.26),rough=.45,key='cfl'); wt=pbr('white_planks_clean',1.2,(.50,.48,.42),rough=.6,bump=.4,key='owt'); ce=flat('ceil',(.42,.38,.30),.95); cu=pbr('fabric_pattern_07',2.2,(.34,.26,.16),rough=.95,bump=.6,sat=.4,key='curt'); lace=flat('net',(.55,.54,.50),.9); b=MB(); X0,X1,Y0,Y1,H=-2.2,2.3,-3.4,1.6,2.65; wx0,wx1,wz0,wz1=-.75,.75,.80,2.25
    b.box((X0,Y0,-.05),(X1,Y1,0),fl,0); b.box((X0,Y0,H),(X1,Y1,H+.1),ce,0)
    for lo,hi in (((X0,Y1,0),(wx0,Y1+.2,H)),((wx1,Y1,0),(X1,Y1+.2,H)),((wx0,Y1,0),(wx1,Y1+.2,wz0)),((wx0,Y1,wz1),(wx1,Y1+.2,H)),((X0-.1,Y0,0),(X0,Y1,H)),((X1,Y0,0),(X1+.1,Y1,H)),((X0,Y0-.1,0),(X1,Y0,H))): b.box(lo,hi,wp,2)
    f=.055; y=Y1+.05
    for lo,hi in (((wx0,y,wz0),(wx0+f,y+.05,wz1)),((wx1-f,y,wz0),(wx1,y+.05,wz1)),((-.03,y,wz0),(.03,y+.05,wz1)),((wx0,y,wz0),(wx1,y+.05,wz0+f)),((wx0,y,wz1-f),(wx1,y+.05,wz1)),((wx0,y,1.80),(wx1,y+.05,1.85)),((wx0-.12,Y1-.05,wz0-.05),(wx1+.12,Y1+.05,wz0))): b.box(lo,hi,wt,2)
    b.box((X0,Y1-.02,0),(X1,Y1,.14),wt,0); b.obj('Room 407',.003); g=MB(); g.quad([(wx0,y+.02,wz0),(wx1,y+.02,wz0),(wx1,y+.02,wz1),(wx0,y+.02,wz1)],rainglass()); g.obj('Pane'); br=flat('hbrass',(.55,.38,.14),.28,1); r_=MB(); r_.cyl((-1.25,Y1-.10,2.38),(1.25,Y1-.10,2.38),.012,br,14); r_.obj('Rod')
    curtain(-1.18,-.40,Y1-.11,.02,2.37,cu,.075,60,2); curtain(.34,1.18,Y1-.11,.02,2.37,cu,.075,60,5); bk=MB(); bk.quad([(-7,Y1+5,-1),(7,Y1+5,-1),(7,Y1+5,6),(-7,Y1+5,6)],flat('outn',(.05,.08,.12),1,emit=.75,ecol=(.38,.58,.95))); bk.obj('Sky'); lm=flat('ol',(1,.7,.4),emit=24,ecol=(1,.62,.28))
    for x,z_ in ((-.35,1.25),(.15,1.62),(.42,1.12)): bpy.ops.mesh.primitive_uv_sphere_add(radius=.05,location=(x,Y1+4.2,z_)); bpy.context.object.data.materials.append(lm)
    asset('old_bed_frame',(1.35,-.75,0),0,1.0); mt=flat('bedding',(.40,.38,.33),.95,bump=.4,nscale=300); q=MB(); q.box((.93,-1.68,.34),(1.77,.20,.58),mt,1); o=q.obj('Mattress',.06); o.modifiers['b'].segments=6; bl=G.wool('blanket',(.13,.055,.045),120); G.folded((1.35,-1.05,.585),0,bl,.86,1.15,2,.022,4); G.folded((1.35,-.02,.585),0,mt,.62,.40,2,.055,5); asset('ClassicNightstand_01',(.55,-.05,0),0,.85); desklamp((.55,-.05,.60),(.2,-.2,0),EV('LAMP',5.)); asset('vintage_suitcase',(-1.45,-.35,0),24,.80,pick='_01_')
    her.place(root,-.22,.72,152); sp=area((0,Y1+.6,2.2),(-.2,.2,.9),EV('WIN',105.),1.3,(.45,.65,1)); area((-1.6,-1.8,2.2),(-.2,.7,1.1),EV('FILL',3.),.8,(.5,.68,1)); fog((X0+.05,Y0+.05,0),(X1-.05,Y1-.02,H),.06,(.85,.92,1),.5)
    shoot([(1,(-1.25,-2.35,1.25),(-.10,.95,1.22)),(60,(-.75,-2.40,1.25),(-.10,.95,1.22))],34,2.6,[(1,(-.2,.7,1.2)),(60,(-.2,.75,1.2))])
