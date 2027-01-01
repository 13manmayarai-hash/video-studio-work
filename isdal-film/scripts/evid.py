# Close work on objects for acts 2 to 7. SHOT is the shot number.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stage import *
out,W_,H_,SPP,FR,SHOT=args(); begin(); S=int(SHOT) if SHOT.isdigit() else SHOT
def cards(n=9,seed=2,xy=(0,0),spread=.12):
    """1970 hotel forms from the evidence board, lying in a loose heap"""
    import board; r=random.Random(seed); L=[]
    for k in range(n): o=board.put(f'card_{k%7}',xy[0]+r.uniform(-1,1)*spread,xy[1]+r.uniform(-1,1)*spread*.55,.20,r.uniform(-24,24),0,seed=k+seed*9); o.location.z=.0006+k*.0011; o.rotation_euler=(0,0,math.radians(r.uniform(-24,24))); L.append(o)
    return L
def clothes_in_case(z=.012):
    """her own things, folded the way people pack: a jumper with its neck up, the coat front over it, a blouse and a scarf in the gaps"""
    pl=pbr('fabric_pattern_07',4.2,(.50,.44,.34),rough=.9,bump=.8,sat=.6,key='plaidA'); bl=flat('blouse',(.34,.30,.24),.85,bump=.4,nscale=300); sk=pbr('quatrefoil_jacquard_fabric',3.6,(.12,.19,.26),rough=.75,sat=.5,key='scarfA'); base=flat('under',(.10,.09,.085),.95,bump=.5,nscale=400)
    G.folded((0,0,z),0,base,.58,.38,3,.020,9); G.folded((-.205,.085,z+.045),5,pl,.17,.20,4,.013,3); G.folded((-.205,-.105,z+.045),-4,G.wool('cwA',(.045,.048,.060)),.18,.17,3,.017,6); G.folded((.225,.10,z+.045),-4,bl,.14,.17,4,.011,5); G.folded((.225,-.09,z+.045),6,sk,.14,.20,4,.009,8)
    j=G.jumper((0,0,0),0); j=j if hasattr(j,'location') else bpy.data.objects[-1]; return j
def fit(root,loc,rz,w):
    """scale a laid garment so that it is w metres wide and put its middle at loc"""
    bpy.context.view_layer.update(); P=[o.matrix_world@Vector(c) for o in root.children_recursive+[root] if o.type in('MESH','CURVE') for c in o.bound_box]; lo=Vector([min(p[i] for p in P) for i in range(3)]); hi=Vector([max(p[i] for p in P) for i in range(3)]); k=w/(hi.x-lo.x); c=(lo+hi)/2; r=math.radians(rz); root.scale=(k,k,k); root.rotation_euler=(0,0,r); d=Vector((c.x-root.location.x,c.y-root.location.y))*k; root.location=(loc[0]-(d.x*math.cos(r)-d.y*math.sin(r)),loc[1]-(d.x*math.sin(r)+d.y*math.cos(r)),loc[2]); print('FIT',root.name,[round(x,3) for x in (hi-lo)],k)
if S in(40,41):        # left-luggage ticket on the steel shelf of a locker, its key beside it
    table('green_metal_rust',1.2,(.30,.36,.35),.6); import station
    t=page('ticket_two',.135,.078,(0,0,.0004),-7,corner=.10,curl=.02,seed=3,n=60); br=flat('brassK',(.58,.41,.16),.27,1,noise=.12); red=flat('fobK',(.33,.025,.018),.35,coat=.4); k=station.key(br,red); k.rotation_euler=(math.radians(90),math.radians(84),math.radians(48)); k.location=(.074,.052,.0032); mb=MB(); mb.box((-.30,.105,0),(.30,.115,.30),pbr('green_metal_rust',1.2,(.24,.30,.29),rough=.6,key='lkw')); mb.obj('Locker back'); money.loose(2,(-.110,.055,.0004),24,5)
    warmcool((-.34,.05,.26),(0,0,0),9.,46,1.0,floc=(.4,-.1,.3)); dustfog(.2)
    if S==40: shoot([(1,(-.022,-.170,.130),(-.002,.012,0)),(26,(-.010,-.145,.110),(.000,.012,0))],52,3.6,[(1,(0,.012,.001)),(26,(0,.012,.001))])
    else: shoot([(1,(.030,-.130,.066),(-.004,-.006,0)),(40,(-.004,-.122,.062),(-.012,-.006,0))],58,3.0,[(1,(.0,.022,.001)),(16,(.0,-.014,.001)),(40,(-.004,-.014,.001))])
elif S==46:            # the lid opens towards the lens; darkness, then layers of clothes
    table('dark_wood',.9,(.40,.36,.34),.55); e,p=leather_case(); import pack; pack.place()
    for f,a in ((1,14),(30,48),(74,88),(88,92)): p.rotation_euler=(math.radians(-a),0,0); p.keyframe_insert('rotation_euler',frame=f)
    lamplight((-.62,-.12,.78),(0,-.02,.05),EV('KEY',70.),52,(1,.76,.48)); area((.8,-.2,.55),(0,0,.08),2.6,.4,(.40,.62,1)); dustfog(.22); shoot([(1,(.09,-.64,.52),(0,.0,.105)),(88,(.03,-.50,.62),(0,.025,.090))],36,4.0,[(1,(0,-.10,.13)),(88,(0,-.04,.11))])
elif S in(47,48):      # what the bags held, in a row under the lamp
    table('dark_wood',.9,(.40,.36,.34),.55); money.stand((-.245,.120,0)); p=wig((-.245,.120,.062),float(EV('WRZ',158))); [setattr(o,'hide_render',True) for o in p.children_recursive if o.name.startswith('Wig') and o.type=='MESH']; import hair; hf=next(o for o in p.children_recursive if o.name.startswith('Head form')); bpy.context.view_layer.update(); hv=[hf.matrix_world@v.co for v in hf.data.vertices]; hz=max(v.z for v in hv); hw=hair.bob((0,0,0),(.0745,.0905,.090),n=int(EV('HAIRN',60000 if S==48 else 26000)),length=.150,mel=.34,red=.42,draught=.010); hw.location=(-.245,.120,hz-.0885); hw.rotation_euler=(0,0,math.radians(float(EV('WRZ',158)))); print('HEAD',hz,min(v.x for v in hv),max(v.x for v in hv)); 
    asset('round_spectacles',(-.040,-.105,.0),18); compact((.085,-.065,0),16); lipstick((.165,-.120,0),24); s=spoon(); s.location=(.205,.015,.0036); s.rotation_euler=(0,0,math.radians(62)); [money.loose(0,(.32+.012*k,-.035+.026*k,.0008+.0012*k),-14+k*7,3+k,dog=2 if k==1 else 0,cup=.004,vee=.004) for k in range(5)]
    G.folded((.055,.150,0),-4,pbr('quatrefoil_jacquard_fabric',3.6,(.12,.19,.26),rough=.6,sat=.5,key='scarfA'),.20,.13,3,.008,5); lamplight((.62,.52,.66),(.03,.0,.03),EV('KEY',60.),70,(1,.76,.48)); area((-.75,-.45,.55),(-.05,0,.05),4.5,.4,(.45,.66,1)); dustfog(.13)
    if S==47: shoot([(1,(.020,-.390,.360),(.010,-.020,.02)),(58,(.190,-.380,.340),(.170,-.020,.01))],36,5.0,[(1,(.03,-.05,.01)),(58,(.17,-.04,.01))])
    else: area((-.62,.35,.42),(-.245,.12,.19),4.5,.25,(.65,.80,1)); shoot([(1,(.075,-.600,.400),(-.232,.120,.215)),(40,(.030,-.570,.390),(-.240,.120,.213))],50,5.0,[(1,(-.225,.045,.255)),(40,(-.225,.045,.255))])
elif S in(49,50):      # the spoon: a gloved hand turns it to the lamp; then the file marks from the side
    table('dark_wood',.9,(.40,.36,.34),.55); s=spoon()
    if S==49:
        nk0=Vector((.004,0,EV('NZ',.140))); ln=math.radians(EV('LEAN',19.)); sx=Vector((math.sin(ln),0,math.cos(ln))); sz=Vector((0,-1,0)); sy=sz.cross(sx); S0=Matrix((sx,sy,sz)).transposed(); pe=None
        for f_ in range(1,44,6):                                   # the spoon stands in the fingertips, its filed end up, and turns slowly towards the lamp
            Rs=Matrix.Rotation(math.radians(-24+f_/43*34),3,sx)@S0; e_=Rs.to_euler('XYZ',pe) if pe else Rs.to_euler('XYZ'); pe=e_; s.rotation_euler=e_; s.location=nk0-Rs@Vector((EV('NKX',-.020),0,.002)); s.keyframe_insert('rotation_euler',frame=f_); s.keyframe_insert('location',frame=f_)
        import glovehand as GH; sc().frame_set(22); bpy.context.view_layer.update(); nk=nk0; ps=dict(index=(46,54,30),middle=(50,58,32),ring=(74,72,34),little=(80,76,38)); y_=Vector((EV('YX',.72),EV('YY',.15),EV('YZ',.68))).normalized(); x_=Vector((EV('XX',-.35),EV('XY',-.85),EV('XZ',-.15))); x_=(x_-y_*x_.dot(y_)).normalized(); z_=x_.cross(y_); C_,pin_=GH.skeleton(ps,.0006); M_=Matrix((x_,y_,z_)).transposed(); w_,f_,p_=tuple(nk+Vector((EV('DX',.001),EV('DY',-.005),EV('DZ',.0)))-M_@Vector(pin_)),tuple(y_),tuple(-z_); print('NECK',nk[:],'WR',w_,f_,p_); hand(os.environ.get('SD','L'),w_,f_,p_,70,.95,46,sleeve='dark',knitted=True,elbow=tuple(Vector(w_)+Vector((-.27,.10,-.03))),pinch=tuple(nk+Vector((EV('DX',.001),EV('DY',-.007),0))),gap=.0006,pose=ps); lamplight((-.10,.42,.50),(0,0,.15),EV('KEY',20.),40,(1,.78,.52)); area((.25,-.30,.42),(.03,0,.15),1.6,.16,(1,.95,.88)); area((.6,.2,.3),(0,0,.15),2.6,.3,(.40,.62,1)); lamplight((.35,.95,.75),(.12,.62,0),26.,50,(1,.62,.30)); [asset('book_encyclopedia_set_01',(.42,.80,0),-20) if 0 else None]; dustfog(.12); shoot([(1,(.064,-.436,.202),(.008,.01,.160)),(43,(.050,-.400,.194),(.014,.01,.163))],60,4.5,[(1,(.02,-.004,.168)),(43,(.022,-.004,.170))])
    else:
        s.rotation_euler=(0,0,math.radians(20)); lamplight((.24,.20,.10),(.05,.02,.004),EV('KEY',3.),46,(1,.78,.52)); area((.0,.25,.22),(.04,.015,0),.32,.06,(1,.95,.88)); area((-.2,-.25,.3),(.04,.015,0),.7,.2,(.40,.62,1)); G.piece(G.spline([(-.12,-.10),(.13,-.11),(.15,.10),(-.13,.12)]),flat('blotter',(.13,.15,.12),.95,bump=.4,nscale=900),.0012,0,.002,.0,name='Blotter'); s.location=(0,0,.0046); shoot([(1,(.085,-.060,.052),(.050,.018,.004)),(55,(.066,-.064,.054),(.044,.016,.004))],78,5.0,[(1,(.052,.019,.004)),(55,(.047,.017,.004))],shake=.0004)
elif S==51:            # hotel forms fall on the desk in slow motion
    table('wood_table_worn',1.0,(.36,.31,.28),.7); L=cards(8,2,(.0,.0),.10); r=random.Random(8)
    for k,o in enumerate(L):
        end=o.location.copy(); rz=o.rotation_euler.z; f1=2+k*4.2+8; f0=f1-20; o.location=end+Vector((r.uniform(-.05,.05),.05,.30)); o.rotation_euler=(r.uniform(-.8,.8),r.uniform(-.7,.7),rz+r.uniform(-1,1)); o.keyframe_insert('location',frame=f0); o.keyframe_insert('rotation_euler',frame=f0); o.location=end; o.rotation_euler=(0,0,rz); o.keyframe_insert('location',frame=f1); o.keyframe_insert('rotation_euler',frame=f1)
        for fc in fcurves(o): 
            for kp in fc.keyframe_points: kp.interpolation='LINEAR'
    warmcool((-.55,.42,.60),(0,0,.05),46.,60,3.0); dustfog(.18); pencil((.13,-.155,0),20); shoot([(1,(.02,-.44,.24),(0,.02,.060)),(41,(.0,-.40,.22),(0,.02,.045))],40,3.2,[(1,(0,-.05,.02)),(41,(0,-.05,.012))])
elif S==54:            # slow pan over the forms: other names, one hand
    table('wood_table_worn',1.0,(.36,.31,.28),.7); import board; X=[(-.235,.02,5),(-.10,-.045,-9),(.045,.03,7),(.185,-.03,-6),(-.02,.115,-4),(.30,.05,9)]
    for k,(x,y,rz) in enumerate(X): o=board.put(f'card_{(2,1,4,0,3,5)[k]}',x,y,.20,0,0,seed=k); o.location.z=.0005+.0010*k; o.rotation_euler=(0,0,math.radians(rz))
    warmcool((-.45,.45,.55),(0,0,0),34.,60,2.6); dustfog(.14); asset('magnifying_glass_01',(.115,-.135,.002),64); shoot([(1,(-.13,-.225,.215),(-.10,-.005,0)),(60,(.12,-.215,.205),(.11,.0,0))],42,3.6,[(1,(-.10,-.02,.003)),(60,(.12,-.01,.003))])
elif S==55:            # two signatures side by side, the same slant
    table('dark_wood',.9,(.40,.36,.34),.55); page('signatures',.150,.0844,(0,0,.0005),-3,seed=4,n=60,curl=.02); pencil((.045,-.062,0),8,.12); lamplight((-.24,.10,.085),(0,0,0),EV('KEY',4.2),48,(1,.78,.52)); area((.3,-.1,.3),(0,0,0),1.2,.2,(.40,.62,1)); shoot([(1,(-.045,-.110,.105),(-.018,.002,0)),(48,(.006,-.112,.100),(.002,-.002,0))],50,4.5,[(1,(-.03,.018,0)),(22,(-.01,.016,0)),(48,(.0,-.016,0))],shake=.0005)
