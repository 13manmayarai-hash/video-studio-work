from kit import *
import navy
def build(S,R_,L):
    globals().update({k:v for k,v in vars(R_).items() if not k.startswith('__')}); globals().update(L)
    build_more(S) if S in(76,77,122,123) else {57:walk,79:dusk,84:front,90:leaves,91:taxi,93:fogstreet}[S]()
def walk():
    """along the quay: wooden houses falling back into the haze on one side, boats and water on the other, wet stones"""
    street.random.seed(9); M=street.mats(); M['_sill']=[]; M['nightroom']=flat('nr',(.02,.024,.03),.5); M['lace_lit']=flat('lacelit',(.6,.5,.36),.95,emit=2.2,ecol=(1,.55,.22)); r=random.Random(5); y=24.; k=0
    while y>-5:
        w=r.choice([4.6,5.2,5.8]); du=r.choice([.9,w-.95]); us=[.95,2.45,3.95]; wins=[(u,1.35) for u in us if abs(u-du)>1.02]+[(u,3.45) for u in us]; street.house(-1,3.2+r.uniform(-.15,.15),y,w,M,['ochre','white','red','green','white'][k%5],r.uniform(5.2,6.2),(du,),wins,[q for q in range(len(wins)) if r.random()<.4],r.choice(['door','door2'])); y-=w+.02; k+=1
    street.ground(3.25,24,-5.2,.024,water=-.030); wl=pbr('old_stone_wall',.6,(.40,.40,.41),rough=.55,key='qs'); b=MB(); [b.box((3.10,yy,-1.6),(3.72,yy+1.18,.13),wl,0) for yy in [-6+1.2*q for q in range(26)]]; b.obj('Coping',.03); sea(3.6,70,-8,80,-1.3,.30); 
    for yy in (1.4,6.2,11.4,17): q=set(sc().objects); bollard(3.4,yy); [setattr(o,'location',o.location+Vector((0,0,.13))) for o in set(sc().objects)-q if o.parent is None]
    boat(5.6,5.5,-1.25,94,1.); boat(6.0,15,-1.25,86,1.15); boat(10.5,22,-1.25,100,1.2); gables(44,-6,9,2,-1.,.45); asset('wine_barrel_01',(-2.35,1.9,0),20); asset('wine_barrel_01',(-2.45,2.7,0),70,.95); asset('wooden_crate_01',(2.5,4.0,0),14)
    for yy in (5.,13.): asset('street_lamp_01',(2.75,yy,0),90); point((2.75,yy,3.55),200,(1,.66,.32),.08)
    her.place(root,-.15,-.2,8); area((3.5,20,12),(0,0,0),EV('BACK',5200.),7,(.80,.89,1)); area((4.6,-1.8,3.2),(0,-.6,1.2),EV('KEY',150.),1.1,(.86,.92,1)); area((-2.6,-2.6,1.9),(0,-.6,1.1),EV('WARM',26.),.7,(1,.70,.42)); world((.50,.60,.74),EV('SKY',.42)); fog((EV('FX',-2.9),EV('FY',-3.0),EV('FZ',-1.28)),(40,43,14),EV('FD',.016),(.81,.875,.95),.45)
    shoot([(1,(.75,-4.3,1.12),(.18,2,1.22)),(60,(.95,-4.6,1.10),(.16,2,1.22))],44,2.4,[(1,(0,-.6,1.3)),(60,(0,-1.3,1.3))])
def dusk():
    quay(lit=.42); boat(-4.0,3.4,-1.3,6); boat(4.6,4.6,-1.3,176,1.05); [bollard(x,.25) for x in (-1.6,2.6)]; asset('wine_barrel_01',(-3.0,-1.7,0),20); asset('wine_barrel_01',(-3.75,-1.55,0),70,.95); asset('wooden_crate_01',(-3.35,-2.5,0),14); asset('wooden_crate_02',(3.7,-1.5,0),-10); asset('lifebuoy',(3.7,-1.5,.62),0,.8) if 0 else None
    asset('street_lamp_01',(2.2,-2.2,0),0); point((2.2,-2.2,3.55),EV('LAMP',260.),(1,.62,.28),.08); point((-6.,-2.6,3.4),200,(1,.62,.28),.08); world((.14,.24,.44),EV('SKY',.5)); area((-3,30,14),(0,2,0),EV('BACK',5200.),14,(.40,.58,1)); fog((-40,1.5,-1.5),(40,36,18),.020,(.75,.85,1),.45); fog((-9,-8.9,0),(9,1.45,7),.015,(.80,.88,1),.45)
    shoot([(1,(-.5,-6.6,.55),(.1,2.0,1.4)),(86,(-.2,-7.4,3.4),(.2,4.,.9))],28,4.0,[(1,(-1.6,0,.4)),(86,(0,3,.4))])
def front():
    facade(); pavement(-2.6,.3); g=street.ground(8.8,-2.7,-9,.03); g.location.z=-.10; [setattr(o,'location',Vector((0,0,-.10))) for o in sc().objects if o.name.startswith('Water')]
    point((0,-.55,2.72),EV('CAN',70.),(1,.72,.42),.10); point((-5.2,-3.4,3.7),260,(1,.62,.28),.08); area((5,-9,8),(0,0,4),EV('SKYL',900.),5,(.42,.60,1)); rain((-5,-7.8,-.1),(5,-.6,6.5),2600,length=.14,r=.0016); splashes(-4,4,-6,-.4,900,z=lambda x,y:.0 if y>-2.7 else -.10); fog((-9,-9,-.1),(9,-.02,13),.022,(.78,.87,1),.45); world((.12,.19,.32),.35)
    shoot([(1,(-2.6,-8.3,.75),(.15,0,2.95)),(86,(-2.0,-7.3,.80),(.1,0,2.95))],30,4.0,[(1,(0,0,2.5)),(86,(0,0,2.5))])
def leaves():
    facade(); pavement(-2.6,.3); g=street.ground(8.8,-2.7,-9,.02); g.location.z=-.10; [setattr(o,'location',Vector((0,0,-.10))) for o in sc().objects if o.name.startswith('Water')]
    her.place(root,.05,-.75,12); her.mirror_arm(sk,out=EV('OUT',12.)); her.carry(sk,'R',rz=102,scale=.70,which='_01_'); her.carry(sk,'L',rz=99,scale=.70,which='_02_'); point((0,-.55,2.72),EV('CAN',90.),(1,.72,.42),.10); point((-4.2,-3.2,3.5),300,(1,.62,.28),.08); area((3.2,-6.4,3.6),(0,-1.4,1.1),EV('KEY',190.),1.,(.48,.66,1)); area((-2.2,-4.8,1.6),(0,-1.4,1.2),EV('FILL',40.),.8,(1,.72,.46)); rain((-2.6,-2.5,-.1),(2.6,-.35,3.2),3400,length=.085,r=.00052); splashes(-3,3,-4.6,-.3,700,z=lambda x,y:.0 if y>-2.7 else -.10); fog((-9,-9,-.1),(9,-.02,8),.025,(.78,.87,1),.45)
    shoot([(1,(.62,-4.9,.92),(.03,-.8,1.16)),(84,(.75,-4.5,.90),(.10,-1.4,1.12))],46,2.2,[(1,(.0,-.9,1.3)),(84,(.1,-1.7,1.3))])
def taxi():
    """inside a 1970 taxi, from the back seat: driver, mirror, wipers, rain on the windscreen"""
    lt=flat('vinyl',(.030,.024,.020),.38,bump=.25,nscale=300,spec=.4); dk=flat('dash',(.018,.018,.019),.5,bump=.3,nscale=500); cr=flat('chrome2',(.55,.54,.52),.12,1); hd=flat('headl',(.30,.28,.24),.95,bump=.3,nscale=700); b=MB()
    n=22
    def shell(fx,ms):                                              # roof and pillars, ribs along x
        pass
    b.box((-.80,-1.30,.78),(.80,-1.02,.92),dk,0); b.box((-.78,-1.12,.55),(.78,-1.00,.80),dk,0); b.box((-.82,-.95,1.38),(.82,1.2,1.44),hd,1)
    for s in(-1,1):
        b.cyl((s*.80,-1.18,.90),(s*.66,-.80,1.40),.035,hd,14); b.box((s*.80-.03,-1.0,.3),(s*.80+.03,.9,.90),lt,1); b.cyl((s*.76,-.02,.90),(s*.67,.05,1.40),.045,hd,14); b.cyl((s*.79,-1.1,.905),(s*.79,.9,.905),.022,cr,12)
    b.cyl((-.66,-.80,1.40),(.66,-.80,1.40),.032,hd,14); b.obj('Cab',.02); g=MB(); g.quad([(-.80,-1.18,.90),(.80,-1.18,.90),(.66,-.80,1.40),(-.66,-.80,1.40)],rainglass('Windscreen',1.2)); o=g.obj('Windscreen'); [setattr(n.inputs['IOR'],'default_value',1.08) for m_ in o.data.materials for n in m_.node_tree.nodes if n.type=='FRESNEL']; g=MB(); [g.quad([(s*.795,-1.1,.92),(s*.76,-.02,.92),(s*.67,.05,1.38),(s*.67,-.78,1.38)],rainglass('Side',1.0)) for s in(-1,1)]; g.obj('Sides')
    for s in (-1,1):                                                # front seats
        m=MB(); x=s*.36; m.box((x-.30,-.30,.30),(x+.30,-.12,.98),lt,2); o=m.obj('Seat back',.055); o.modifiers['b'].segments=5; m=MB(); m.box((x-.30,-.80,.28),(x+.30,-.28,.46),lt,1); m.obj('Seat',.05)
    w=link(bpy.data.objects.new('Wheel',None)); bpy.ops.mesh.primitive_torus_add(major_radius=.20,minor_radius=.0125,major_segments=72,minor_segments=14); q=bpy.context.object; bpy.ops.object.shade_smooth(); q.data.materials.append(flat('whl',(.02,.018,.016),.25,coat=.5)); q.parent=w; m=MB(); m.cyl((0,0,-.02),(0,0,.02),.04,dk,24); m.box((-.19,-.012,-.006),(.19,.012,.006),cr,0); m.obj('Spokes').parent=w; w.location=(-.36,-.90,.86); w.rotation_euler=(math.radians(62),0,0)
    import people; a=actor('taxi_driver',(0,0,0),0); A=people.put(a,'91'); sc().frame_set(20)
    mm=flat('mirror',(.85,.85,.86),.01,1); e=link(bpy.data.objects.new('Mirror',None)); m=MB(); m.box((-.125,-.012,-.032),(.125,.0,.032),dk,0); q=m.obj('Mirror back',.010); q.parent=e; m=MB(); m.quad([(-.116,.0015,-.025),(.116,.0015,-.025),(.116,.0015,.025),(-.116,.0015,.025)],mm); q=m.obj('Glass'); q.parent=e; e.location=(-.02,-.80,1.30); cam0=Vector((.22,.62,1.17)); bpy.context.view_layer.update(); pb=a.pose.bones['head']; fa=a.matrix_world@pb.head.lerp(pb.tail,.30)+Vector((0,-.07,0)); print('FACE',fa,(a.matrix_world.to_3x3()@pb.matrix.to_3x3()@Vector((0,0,1)))[:],a.matrix_world@pb.head,a.matrix_world@pb.tail); v=((cam0-e.location).normalized()+(fa-e.location).normalized()).normalized(); e.rotation_euler=v.to_track_quat('Y','Z').to_euler(); m=MB(); m.cyl((-.02,-.80,1.33),(-.02,-.79,1.39),.006,cr,10); m.obj('Stem')
    for k,x in enumerate((-.62,.02)):                              # wipers sweep once
        p=link(bpy.data.objects.new('Wiper',None)); m=MB(); m.box((0,-.004,-.004),(.44,.004,.004),dk,0); m.box((.16,-.010,-.014),(.50,.002,-.004),dk,0); q=m.obj('Blade'); q.parent=p; p.location=(x,-1.19,.915); R0=Matrix.Rotation(math.atan2(.5,.38),4,'X'); f=lambda ang:(R0@Matrix.Rotation(math.radians(ang),4,'Z')).to_euler()
        for fr,an in ((1,98),(22,18),(44,98)): p.rotation_euler=(R0@Matrix.Rotation(math.radians(an),4,'Z')).to_euler('XYZ',p.rotation_euler); p.keyframe_insert('rotation_euler',frame=fr)
    lm=[flat('st1',(1,.7,.4),emit=60,ecol=(1,.60,.26)),flat('st2',(1,.2,.1),emit=40,ecol=(1,.10,.05)),flat('st3',(.8,.9,1),emit=50,ecol=(.75,.88,1))]; rr=random.Random(4)
    for k in range(26):
        x,y,z=rr.uniform(-7,7),rr.uniform(-22,-7),rr.uniform(.6,4.5); bpy.ops.mesh.primitive_uv_sphere_add(radius=.07,location=(x,y,z)); o=bpy.context.object; o.data.materials.append(lm[0 if k%3 else (2 if k%2 else 1)]); o.visible_diffuse=False
    b=MB(); b.quad([(-14,-26,-1),(14,-26,-1),(14,-26,9),(-14,-26,9)],flat('tnight',(.02,.03,.05),1,emit=.25,ecol=(.25,.42,.8))); b.quad([(-14,-26,0),(14,-26,0),(14,-2,0),(-14,-2,0)],flat('twet',(.02,.022,.025),.10,noise=.3,nscale=6,bump=.4)); b.obj('Night street')
    only([area((-.6,-2.6,1.9),(-.36,-.4,1.15),EV('KEY',44.),.8,(1,.66,.36))],[o for o in family(a)]+[o for o in family(w)],'driver'); area((-.6,-2.6,1.9),(-.36,-.4,1.15),2.5,.8,(1,.66,.36)); area((1.6,-1.6,1.7),(-.3,-.4,1.15),EV('RIM',14.),.5,(.45,.65,1)); only([area((-.02,-.86,1.05),(-.36,-.45,1.22),EV('FACE',2.6),.15,(1,.70,.42)),area((-.66,-.92,1.20),(-.36,-.45,1.24),1.4,.2,(.6,.75,1))],family(a)); area((.5,1.0,1.3),(-.2,-.4,1.0),1.2,.5,(.45,.65,1))
    shoot([(1,(.20,.66,1.16),(-.10,-.80,1.16)),(48,(.24,.58,1.18),(-.06,-.80,1.19))],30,2.4,[(1,(-.36,-.42,1.2)),(18,(-.30,-.6,1.2)),(48,(-.2,-1.6,1.3))])
def fogstreet():
    X=2.15; street.lane(X,ytop=6,ybot=-26.,seed=11,res=.02); street.wall_lamp(-1,X,-7.2,2.55,260.); street.wall_lamp(1,X,-14.5,2.55,300.); street.wall_lamp(-1,X,-21.5,2.55,300.); her.place(root,.10,-4.2,0); area((.3,-25,4.6),(0,-4,1.2),EV('BACK',420.),3.0,(.55,.72,1.0)); area((1.4,-9.5,4.6),(0,-4.5,1.1),EV('RIM',260.),1.0,(.62,.78,1.0)); area((-1.2,1.0,3.6),(0,-5,.6),EV('FILL',22.),2.0,(.5,.65,1.0)); fog((-2.65,-30,-.1),(2.65,2.5,9),EV('DEN',.085),(.75,.84,1.0),.55)
    shoot([(1,(-.55,.6,.92),(.06,-6,1.20)),(86,(-.42,-.3,.92),(.06,-7,1.22))],45,2.2,[(1,(.1,-4.2,1.1)),(86,(.1,-5.8,1.1))],.2)
def build_more(S): {76:coast,77:coast,122:cemetery,123:cemetery}[S](S)
def patrol(x,y,z,rz=0,s=1.):
    """1960s Norwegian fast patrol boat, about 36 m: long low hull, small bridge, mast with radar, guns fore and aft"""
    gy=flat('navy',(.17,.19,.20),.6,noise=.15,nscale=2); dk=flat('navyd',(.05,.055,.06),.6); b=MB(); n=30; L=36.5; st=[]
    for i in range(n+1):
        t=i/n; half=3.1*min(1,(1-t)*3.0+.0)**.62 if t>.55 else 3.1*(.80+.20*min(1,t/.25)); sh=1.9+1.35*max(0,t-.45)**1.5*2.2; X=(t-.5)*L+(1.2 if t==1 else 0); st.append([(X,0,-1.0),(X,half*.82,-.6),(X+.2*t,half,.4),(X+.8*t**4,half*1.02,sh)])
    for a,c in zip(st,st[1:]):
        for k in range(3):
            for g in(1,-1): b.quad([(a[k][0],g*a[k][1],a[k][2]),(c[k][0],g*c[k][1],c[k][2]),(c[k+1][0],g*c[k+1][1],c[k+1][2]),(a[k+1][0],g*a[k+1][1],a[k+1][2])],gy)
        b.quad([(a[3][0],-a[3][1],a[3][2]),(c[3][0],-c[3][1],c[3][2]),(c[3][0],c[3][1],c[3][2]),(a[3][0],a[3][1],a[3][2])],dk)
    b.box((-7,-2.0,1.8),(5.5,2.0,4.0),gy,0); b.box((.4,-1.75,4.0),(4.6,1.75,6.0),gy,0); b.box((4.55,-1.6,4.9),(4.66,1.6,5.5),dk,0); b.cyl((-1.2,0,4.0),(-1.6,0,12.4),.16,gy,10,.07); b.cyl((-1.4,0,8.4),(.6,0,8.4),.07,gy,8); b.box((-1.9,-1.1,9.5),(-1.1,1.1,9.8),gy,1); b.cyl((-1.2,0,4.0),(-3.2,0,8.6),.07,gy,8); b.cyl((10.6,0,3.0),(10.6,0,4.2),1.1,gy,20); b.cyl((10.8,0,3.9),(14.8,0,4.7),.10,dk,10); b.cyl((-11.2,0,1.9),(-11.2,0,3.2),1.0,gy,18); b.cyl((-11.4,0,2.9),(-14.2,0,3.5),.09,dk,10)
    for s_ in(-1,1):
        for k in range(16): X=-15+k*1.9; b.cyl((X,s_*2.75,1.9),(X,s_*2.75,2.85),.03,gy,6)
    o=b.obj('Patrol boat'); o.location=(x,y,z); o.rotation_euler=(math.radians(2.),0,math.radians(rz)); o.scale=(s,)*3; return o
def wetrock(e,val=.45):
    for o in e.children_recursive:
        for i,sl in enumerate(o.material_slots):
            m=sl.material.copy(); b=next((q for q in m.node_tree.nodes if q.type=='BSDF_PRINCIPLED'),None); sl.link='OBJECT'; sl.material=m
            if not b: continue
            N,L=m.node_tree.nodes,m.node_tree.links; q=b.inputs['Base Color']
            if q.is_linked: h=N.new('ShaderNodeHueSaturation'); h.inputs['Value'].default_value=val; h.inputs['Saturation'].default_value=.6; L.new(q.links[0].from_socket,h.inputs['Color']); L.new(h.outputs[0],q)
            for l in list(b.inputs['Roughness'].links): L.remove(l)
            b.inputs['Roughness'].default_value=.24
def coast(S):
    world((.55,.64,.74),EV('SKY',.42),'overcast_soil_puresky',40); sea(-160,160,-6,320,0.,EV('CHOP',.45),(.030,.045,.052)); 
    if S==76:                                                      # from a wet headland: rocks close, open water, then the boat
        for n_,x,y,z,r,s in (('namaqualand_boulder_04',-2.3,.9,.55,70,1.5),('namaqualand_boulder_04',-.85,2.2,.10,200,1.25),('namaqualand_boulder_04',1.95,1.3,.25,310,1.15),('namaqualand_boulder_04',.55,3.9,-.25,20,1.1),('namaqualand_boulder_04',-2.6,4.6,-.1,140,1.6),('namaqualand_boulder_04',3.3,4.4,-.2,95,1.5),('namaqualand_boulder_04',-.9,7.2,-.45,260,1.3),('namaqualand_boulder_04',5.6,8.5,-.3,10,1.9),('namaqualand_boulder_04',-5.6,9.,-.2,170,2.2),('coast_rocks_02',.6,1.2,-.35,40,.8)): wetrock(asset(n_,(x,y,z),r,s),.5)
        navy.storm(11,88,0.,202); area((36,150,40),(0,40,0),EV('BACK',90000.),40,(.80,.88,1)); area((3.0,7.5,4.2),(-.3,2.6,.5),EV('RIM',420.),1.4,(.80,.90,1)); area((-3.6,-2.6,3.6),(0,2.,.5),40,1.2,(1,.86,.70)); fog((-150,9,-1),(150,300,60),EV('DEN',.0060),(.80,.87,.95),.3); rain((-3.4,-2.0,-.1),(3.4,4.5,4.4),1700,length=.10,r=.0009)
        shoot([(1,(.05,-3.0,2.95),(1.3,14,1.25)),(62,(.20,-2.3,2.80),(1.9,14,1.35))],38,5.0,[(1,(-.8,2.2,.9)),(24,(-.8,2.2,.9)),(62,(11,88,2))])
    else:
        e=asset('coast_rocks_05',(.0,.0,-.42),35,1.15); wetrock(e); wetrock(asset('coast_rocks_05',(-1.9,1.3,-.5),160,1.3)); navy.storm(-9,96,0.,8); bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); r=random.Random(5); m=flat('Splash',(.75,.82,.9),.08,trans=.8,spec=.9); b=MB(); c=0; top=(0,0,.3)
        for _ in range(900):
            x,y=r.uniform(-1.2,1.2),r.uniform(-1.1,.9); hit,p,nr,_i,o_,_m=sc().ray_cast(dg,Vector((x,y,4)),Vector((0,0,-1)))
            if hit and p.z>.02 and nr.z>.3:
                if p.z>top[2]: top=tuple(p)
                k=r.randint(4,8); q=r.uniform(.010,.030)
                for i in range(k): a=6.28*i/k+r.random(); d=Vector((math.cos(a),math.sin(a),r.uniform(.8,1.8))).normalized(); b.cyl(p+d*q*.3,p+d*q,.0013,m,4,.0004)
                if r.random()<.5: s0=p+Vector((math.cos(a)*q*1.4,math.sin(a)*q*1.4,q*1.6)); b.cyl(s0,s0+Vector((0,0,.004)),.0022,m,6,.0010)
                c+=1
        b.obj('Splashes'); print('SPLASH',c,top); area((30,140,40),(0,20,0),EV('BACK',70000.),40,(.80,.88,1)); area((1.8,1.6,1.8),(0,0,.2),EV('RIM',60.),.7,(.80,.90,1)); area((-1.6,-1.4,1.4),(0,0,.2),6,.6,(1,.86,.70)); fog((-150,2.6,-1),(150,300,60),.0085,(.80,.87,.95),.3); rain((-1.2,-1.1,-.1),(1.2,1.4,1.4),1500,length=.07,r=.0007)
        shoot([(1,(.55,-2.55,.80),(-.30,1.0,.42)),(77,(.38,-2.25,.72),(-.34,1.0,.42))],44,2.8,[(1,(0,-.15,.30)),(77,(0,-.15,.30))])
def headstone(x,y,rz=0,w=.52,h=.75,k=0):
    st=[pbr('concrete_wall_006',1.3,(.30,.30,.31),rough=.7,key='hs0'),pbr('marble_01',1.6,(.10,.10,.11),rough=.35,key='hs1'),pbr('grey_plaster',1.2,(.30,.27,.24),rough=.8,key='hs2')][k%3]; b=MB(); n=14; d=.13; P=[(-w/2,0),(w/2,0)]+[(w/2*math.cos(math.pi*i/n),h-.16+.16*math.sin(math.pi*i/n)) for i in range(n+1)]
    b.quad([(a,-d/2,c) for a,c in P],st,[(a,c) for a,c in P]); b.quad([(a,d/2,c) for a,c in reversed(P)],st,[(a,c) for a,c in reversed(P)])
    for p,q in zip(P,P[1:]+P[:1]): b.quad([(p[0],-d/2,p[1]),(q[0],-d/2,q[1]),(q[0],d/2,q[1]),(p[0],d/2,p[1])],st,[(0,0),(.1,0),(.1,.1),(0,.1)])
    b.box((-w/2-.08,-d/2-.07,-.05),(w/2+.08,d/2+.07,.10),st,0); o=b.obj('Headstone',.008); o.location=(x,y,0); o.rotation_euler=(math.radians(random.uniform(-2,2)),math.radians(random.uniform(-2,2)),math.radians(rz)); return o
def umbrella(loc,tilt=(8,0),r=.56):
    m=flat('umb',(.012,.012,.014),.55,bump=.4,nscale=900,spec=.4); st=flat('umbs',(.42,.41,.39),.25,1); e=link(bpy.data.objects.new('Umbrella',None)); b=MB(); n=8; k=9
    def P(i,j,s=8): a=2*math.pi*i/n; t=j/k; rr=r*math.sin(t*1.25)/math.sin(1.25); return Vector((rr*math.cos(a),rr*math.sin(a),-.26*(1-math.cos(t*1.25))/(1-math.cos(1.25))))
    for i in range(n):
        for j in range(k):
            for u in range(5):
                f=lambda q,jj: (lambda A,B,w: A.lerp(B,w)*(1-.05*math.sin(math.pi*w)*(jj/k)) )(P(i,jj),P(i+1,jj),q); b.quad([f(u/5,j),f((u+1)/5,j),f((u+1)/5,j+1),f(u/5,j+1)],m)
        A=[P(i,j)+Vector((0,0,-.004)) for j in range(k+1)]
        for a,c in zip(A,A[1:]): b.cyl(a,c,.0016,st,5)
        b.cyl(P(i,5)+Vector((0,0,-.006)),(0,0,-.34),.0014,st,5)
    b.keepn=0; b.cyl((0,0,.045),(0,0,-.95),.005,st,12); b.cyl((0,0,-.90),(0,0,-1.03),.012,flat('umbh',(.10,.05,.025),.3,coat=.5),14); q=b.obj('Canopy',smooth=False); q.parent=e; e.location=loc; e.rotation_euler=(math.radians(tilt[0]),math.radians(tilt[1]),0.3); return e
def cemetery(S):
    """Bergen, 5 February 1971: Mollendal, a plain grave with no stone, rain, a few people in black"""
    world((.42,.52,.66),EV('SKY',.34),'overcast_soil_puresky',120); gr=pbr('forest_ground_04',.5,(.20,.28,.13),rough=.42,key='gg'); so=pbr('rock_ground_02',.9,(.16,.12,.09),rough=.6,key='soil'); b=MB(); n=70; r=random.Random(9)
    hh=lambda x,y:.05*math.sin(x*.7+1)*math.cos(y*.5)+.02*math.sin(x*2.1)*math.sin(y*1.7)
    for i in range(n):
        for j in range(n): x0,x1=-14+28*i/n,-14+28*(i+1)/n; y0,y1=-6+34*j/n,-6+34*(j+1)/n; b.quad([(x,y,hh(x,y)) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))],gr,[(x,y) for x,y in ((x0,y0),(x1,y0),(x1,y1),(x0,y1))])
    b.keepn=1; b.obj('Lawn',smooth=True); m=MB(); nx,ny=44,70; Z=lambda u,v:.21*max(0,(1-(2*u-1)**4))**.6*max(0,(1-(2*v-1)**6))**.6
    import mathutils
    def pt(u,v): x,y=-.42+.84*u,-.95+1.9*v; nz=mathutils.noise.noise(Vector((x*9,y*9,2)))*.022+mathutils.noise.noise(Vector((x*28,y*28,5)))*.010; return (x+nz,y+nz,hh(x,y)-.02+Z(u,v)+nz*(Z(u,v)>.02))
    for i in range(nx):
        for j in range(ny): m.quad([pt(i/nx,j/ny),pt((i+1)/nx,j/ny),pt((i+1)/nx,(j+1)/ny),pt(i/nx,(j+1)/ny)],so,[(i/nx,j/ny*2),((i+1)/nx,j/ny*2),((i+1)/nx,(j+1)/ny*2),(i/nx,(j+1)/ny*2)])
    m.keepn=1; m.obj('Grave',smooth=True)
    for k in range(60): u,v=r.random(),r.random(); p=pt(u,v); asset('rock_09',(p[0],p[1],p[2]-.01),r.random()*360,.10+r.random()*.15)
    for _ in range(420):
        x,y=r.uniform(-4,4),r.uniform(-3.4,7)
        if abs(x)<.52 and abs(y)<1.05: continue
        asset('grass_medium_01',(x,y,hh(x,y)-.02),r.random()*360,r.uniform(.25,.55),pick=r.randrange(3))
    k=0
    for y in (1.9,4.3,6.8,9.6,12.5,16):
        for x in range(-6,7):
            if (abs(x)<1 and y<3) or r.random()<.18: continue
            headstone(x*1.5+r.uniform(-.1,.1),y+r.uniform(-.1,.1),r.uniform(-4,4),r.uniform(.42,.6),r.uniform(.55,.95),k); k+=1
    for x,y,s in ((-7,13,.42),(6,15,.5),(10,19,.6),(-11,20,.55),(1.5,24,.55)): asset('fir_tree_01',(x,y,-.1),r.random()*360,s*.6,pick=0)
    for x,y in ((-3.6,7.8),(4.4,9.5)): asset('tree_small_02',(x,y,-.05),r.random()*360,1.1)
    for me in {o.data for o in bpy.data.objects if o.type=='MESH' and len(o.data.polygons)>200000}:       # far trees in the fog: a third of the needles is plenty, and the scene fits in memory
        n=len(me.polygons); V=np.zeros(0) if 0 else None; import bmesh; bm=bmesh.new(); bm.from_mesh(me); seen=set(); kill=[]
        for f in bm.faces:
            if f.index in seen: continue
            st=[f]; seen.add(f.index); isl=[]
            while st:
                g=st.pop(); isl.append(g)
                for e_ in g.edges:
                    for q_ in e_.link_faces:
                        if q_.index not in seen: seen.add(q_.index); st.append(q_)
            if len(isl)<600 and r.random()<.64: kill+=isl
        bmesh.ops.delete(bm,geom=kill,context='FACES'); bm.to_mesh(me); bm.free(); print('THIN',me.name,n,len(me.polygons))
    asset('street_lamp_01',(1.75,11.2,hh(1.75,11.2)),0); point((1.75,11.2,3.5),EV('LAMP',900.),(1,.60,.26),.08); point((-5.2,15.,3.4),EV('LAMP2',620.),(1,.60,.26),.10); area((6,26,12),(0,0,.5),EV('BACK',3000.),9,(.52,.70,1)); area((-4,-3.5,4.5),(0,0,.4),EV('FILL',26.),2.,(.62,.78,1)); area((1.8,2.4,2.4),(0,0,.15),EV('WARM',34.),.3,(1,.64,.32))
    if S==122:
        fog((-13,-5,-.1),(13,26,12),.030,(.80,.87,.95),.4); rain((-2.2,.25,0),(2.2,2.2,3.),1300,length=.085,r=.00055); splashes(-1.6,1.6,-1.6,1.6,300,z=lambda x,y:hh(x,y)+.01); fl=flat('petal',(.50,.47,.42),.8); gn=flat('stem',(.05,.09,.04),.7)
        for q in range(5): a=q*.32-.6; P0=Vector((.02+.02*q,-.55,.205)); d=Vector((math.sin(a)*.10,.32,.01)); curve([tuple(P0),tuple(P0+d*.5+Vector((0,0,.012))),tuple(P0+d)],.0022,gn,'Stem'); [lathe([(0,0),(.012,.004),(.020,.016),(.018,.026),(.010,.022),(0,.018)],fl,18,'Bloom').__setattr__('location',P0+d+Vector((0,.0,.0)))]
        shoot([(1,(-1.05,-3.1,1.75),(.35,1.3,.45)),(96,(-.80,-2.7,.85),(.35,1.4,.50))],30,3.2,[(1,(0,-.3,.2)),(96,(0,-.4,.2))])
    else:
        W=((-.02,1.42,-4),(-1.10,1.02,38),(.95,1.12,-30),(1.62,.55,-62),(-1.62,1.78,30)); N=('priest','constable','detective_older','constable','detective_younger'); A=[actor(n_,(x_,y_,hh(x_,y_)),r_,'Man %d'%q) for q,(n_,(x_,y_,r_)) in enumerate(zip(N,W))]; import people; people.put(A[2],'123'); A[2].location=(W[2][0],W[2][1],hh(W[2][0],W[2][1])+A[2]['base']); A[2].rotation_euler=(0,0,math.radians(W[2][2])); bpy.context.view_layer.update()
        for a,(nod,yaw,tl) in zip([A[0],A[1],A[3],A[4]],((13,0,0),(19,-7,3),(21,8,2),(15,-10,-3))): bone(a,'head',nod,tl,yaw); bone(a,'chest',0,0,yaw*.25)
        for a,l_,r_ in ((A[1],20,26),(A[3],30,18),(A[4],16,28)): [bone(a,'uarm.L',-l_*.18,0,2),bone(a,'farm.L',-l_*.8),bone(a,'uarm.R',-r_*.15,0,-2),bone(a,'farm.R',-r_*.8)]      # nobody stands like his neighbour
        people.wrists(A[0]); [breathe(a,100,.5,i) for i,a in enumerate(A) if i!=2]
        ub=umbrella((0,0,0),(5,-8),.60); bpy.context.view_layer.update(); ub.location=A[2].matrix_world@Vector((people.UMB[0],people.UMB[1],people.UMB[2]-A[2]['base']))-ub.matrix_world.to_3x3()@Vector((0,0,-.965))
        fog((-13,-5,-.1),(13,26,12),.035,(.80,.87,.95),.4); rain((-2.6,.30,0),(2.8,3.4,2.9),2800,length=.095,r=.00080); only([area((-2.6,.2,2.6),(0,1.4,1.3),EV('KEY',70.),.9,(.9,.95,1))],[o for a in A for o in family(a)]); shoot([(1,(-1.75,-2.35,1.22),(.12,1.15,1.20)),(98,(-1.35,-2.15,1.24),(.12,1.15,1.22))],38,2.4,[(1,(-.02,1.35,1.3)),(98,(-.02,1.35,1.3))])
