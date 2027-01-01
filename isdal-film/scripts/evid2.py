# Evidence close shots for acts 3 to 7. SHOT is the shot number.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from rooms import *
import rooms2; rooms2.R=sys.modules['__main__'] if hasattr(sys.modules['__main__'],'stage') else stage
rooms2.__dict__.update({k:v for k,v in globals().items() if not k.startswith('__') and k not in('rooms2',)})
import stage
fobkey=rooms2.fobkey; AP=lambda n: f'{A2}/{n}.jpg'
def fit(root,loc,rz,w):
    """scale a laid garment so that it is w metres wide and put its middle at loc"""
    bpy.context.view_layer.update(); P=[o.matrix_world@Vector(c) for o in root.children_recursive+[root] if o.type in('MESH','CURVE') for c in o.bound_box]; lo=Vector([min(p[i] for p in P) for i in range(3)]); hi=Vector([max(p[i] for p in P) for i in range(3)]); k=w/(hi.x-lo.x); c=(lo+hi)/2; r=math.radians(rz); root.scale=(k,k,k); root.rotation_euler=(0,0,r); d=Vector((c.x-root.location.x,c.y-root.location.y))*k; root.location=(loc[0]-(d.x*math.cos(r)-d.y*math.sin(r)),loc[1]-(d.x*math.sin(r)+d.y*math.cos(r)),loc[2]); print('FIT',root.name,[round(x,3) for x in (hi-lo)],k)
def dark(): table('dark_wood',.9,(.40,.36,.34),.55)
def worn(): table('wood_table_worn',1.0,(.36,.31,.28),.7)
def paperclip(at,rz,k=1.):
    """a steel wire clip over the top edge of a stack; half of it shows"""
    st=flat('ClipSteel',(.52,.53,.55),.25,1.,noise=.1); from stage import curve; w=.0042*k; P=[(-w,-.021,0),(-w,-.002,0),(-w*.7,.0022,0),(0,.0038,0),(w*.7,.0022,0),(w,-.002,0),(w,-.0235,0),(w*.72,-.0268,0),(0,-.0280,0),(-w*.45,-.0262,0),(-w*.62,-.0235,0),(-w*.62,-.0055,0),(-w*.4,-.0030,0),(0,-.0020,0),(w*.45,-.0030,0),(w*.62,-.0055,0),(w*.62,-.0195,0)]; o=curve(P,.00045,st,'Paper clip'); o.location=at; o.rotation_euler=(0,0,math.radians(rz)); return o
def report_page(pic_,mmx,mmy,rz=0,z=.0006,**k):
    """an A4 sheet of the autopsy report, lying so that the given spot of the form (in mm from its top left corner) is at the world's origin"""
    a=math.radians(rz); lx,ly=(mmx-105)/1000,(148.5-mmy)/1000; c=(-(lx*math.cos(a)-ly*math.sin(a)),-(lx*math.sin(a)+ly*math.cos(a))); return page(pic_,.21,.297,(c[0],c[1],z),rz,**k),c
def tablets(n,seed=2,rx=.16,ry=.10,cx=0,cy=0,keep=()):
    """white pressed tablets: flat round, bevelled rim, one score line, a little powder"""
    m=flat('Tablet',(.74,.72,.67),.92,noise=.10,nscale=600,bump=.35,spec=.2); r=random.Random(seed); P=list(keep); R0=.0041; base=None
    while len(P)<n:
        a,q=r.random()*6.283,abs(r.gauss(0,.55)); p=(cx+rx*q*math.cos(a),cy+ry*q*math.sin(a))
        if all((p[0]-x)**2+(p[1]-y)**2>(2.12*R0)**2 for x,y in P): P.append(p)
    for k,(x,y) in enumerate(P):
        if base is None:
            o=lathe([(0,.0),(R0*.84,.0),(R0*.95,.0002),(R0,.0006),(R0,.0022),(R0*.96,.0026),(R0*.86,.0029),(R0*.5,.0032),(0,.0033)],m,48,'Tablet'); cu=MB(); cu.box((-.01,-.00022,.0024),(.01,.00022,.005),m,0); c=cu.obj('score'); c.hide_render=True; c.hide_viewport=True; bpy.context.view_layer.objects.active=o; md=o.modifiers.new('b','BOOLEAN'); md.operation='DIFFERENCE'; md.object=c; md.solver='EXACT'; dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.set_sharp_from_angle(angle=math.radians(32)); o.data=me; base=o
        else: o=link(bpy.data.objects.new('Tablet',base.data))
        o.location=(x,y,0.); o.rotation_euler=(0,0,r.random()*6.283)
        if r.random()<.12 and k: o.rotation_euler=(math.radians(r.uniform(18,28)),0,r.random()*6.283); o.location.z=.0013
    return P
def stamp(loc,down=0.):
    """wooden handled rubber stamp"""
    wd=pbr('rosewood_veneer1',2.4,(.62,.42,.30),rough=.35,coat=.4,key='stw'); rb=flat('rubber',(.16,.02,.02),.7,bump=.2); e=link(bpy.data.objects.new('Stamp',None)); b=MB(); b.box((-.036,-.012,.004),(.036,.012,.016),wd,0); b.box((-.034,-.0105,0),(.034,.0105,.004),rb,0); b.obj('Block',.0016).parent=e
    h_=lathe([(.0,.016),(.0095,.016),(.0075,.022),(.0065,.034),(.0095,.050),(.0135,.062),(.0130,.074),(.007,.081),(0,.082)],wd,40,'Stamp handle',e); e.location=loc; return e
def torchbeam(loc,tgt,e,ang=20): s=spot(loc,tgt,e,ang,.35,(1,.90,.72),.012,'Torch'); return s
def box_(art,loc,rz=0,w=.38,h=.255,d=.40,lid=True,seed=1,open_=False):
    """grey-brown archive box; the front carries the printed art"""
    cb=pbr('paper' if 0 else 'grey_plaster',1.1,(.62,.46,.30),rough=.95,bump=.3,sat=.35,key='archbox'); m=picmat(art,.9,.25,.15); N_=m.node_tree.nodes; bs=next(q for q in N_ if q.type=='BSDF_PRINCIPLED'); ti=next(q for q in N_ if q.type=='TEX_IMAGE'); hu=N_.new('ShaderNodeHueSaturation'); hu.inputs['Saturation'].default_value=.52; hu.inputs['Value'].default_value=.86; m.node_tree.links.new(ti.outputs[0],hu.inputs['Color']); m.node_tree.links.new(hu.outputs[0],bs.inputs['Base Color']); e=link(bpy.data.objects.new('Box',None)); b=MB(); t=.004
    for lo,hi in (((-w/2,-d/2+.0005,0),(w/2,-d/2+t,h)),((-w/2,d/2-t,0),(w/2,d/2,h)),((-w/2,-d/2,0),(-w/2+t,d/2,h)),((w/2-t,-d/2,0),(w/2,d/2,h)),((-w/2,-d/2,0),(w/2,d/2,t))): b.box(lo,hi,cb,0)
    b.quad([(-w/2,-d/2-.0002,0),(w/2,-d/2-.0002,0),(w/2,-d/2-.0002,h),(-w/2,-d/2-.0002,h)],m,[(0,0),(1,0),(1,1),(0,1)]); b.obj('Archive box').parent=e
    if lid:
        q=MB(); g=.0025; z=h-.045
        for lo,hi in (((-w/2-g-t,-d/2-g-t,z),(w/2+g+t,-d/2-g,h+t)),((-w/2-g-t,d/2+g,z),(w/2+g+t,d/2+g+t,h+t)),((-w/2-g-t,-d/2-g,z),(-w/2-g,d/2+g,h+t)),((w/2+g,-d/2-g,z),(w/2+g+t,d/2+g,h+t)),((-w/2-g-t,-d/2-g-t,h),(w/2+g+t,d/2+g+t,h+t))): q.box(lo,hi,cb,0)
        l=q.obj('Lid',.0015); l.parent=e
    e.location=loc; e.rotation_euler=(0,0,math.radians(rz)); return e
def motes(lo,hi,n=260,seed=1):
    m=flat('mote',(.8,.78,.7),.9); r=random.Random(seed); b=MB()
    for _ in range(n): x,y,z=[r.uniform(a,c) for a,c in zip(lo,hi)]; s=r.uniform(.00025,.0007); b.box((x-s,y-s*.6,z-s*.5),(x+s,y+s*.6,z+s*.5),m)
    o=b.obj('Motes'); o.visible_shadow=False; o.keyframe_insert('location',frame=1); o.location=(.03,.01,-.025); o.keyframe_insert('location',frame=90); linear(o); return o
def dental(loc=(0,0,0),gold=(3,4,10,11,12),missing=()):
    """plaster cast of an upper row of teeth on a trimmed base; some crowns are gold"""
    pl=flat('Dental plaster',(.60,.545,.44),.80,noise=.10,nscale=220,bump=.25,spec=.3); gd=flat('Gold crown',(.72,.43,.11),.18,1,noise=.10,nscale=300,bump=.08); e=link(bpy.data.objects.new('Cast',None)); A_,B_=.0265,.036
    def arch(q,k=1.): return Vector((A_*k*math.sin(q),-B_*k*math.cos(q)+.012,0))
    n=80; P=[]
    for i in range(n+1): q=-1.75+3.5*i/n; P.append(arch(q,1.42))
    out_=P+[Vector((.036,.030,0)),Vector((-.036,.030,0))]; b=MB(); H=.014
    U_=[(0,0)]*len(out_); b.quad([(p.x,p.y,H) for p in out_],pl,U_); b.quad([(p.x,p.y,0) for p in reversed(out_)],pl,U_)
    for a,c in zip(out_,out_[1:]+out_[:1]): b.quad([(a.x,a.y,0),(c.x,c.y,0),(c.x,c.y,H),(a.x,a.y,H)],pl)
    o=b.obj('Plaster base',.0015); o.parent=e; import numpy as np
    # gum ridge as a swept rounded section
    nn=90; rr=16; vs=[]; fs=[]
    for i in range(nn+1):
        q=-1.62+3.24*i/nn; c=arch(q); d=(arch(q+.01)-arch(q-.01)).normalized(); nrm=Vector((-d.y,d.x,0)); w=.0088+.0010*math.sin(i*1.15); end=min(1,(min(i,nn-i)+.3)/4)
        for j in range(rr): a=math.pi*j/(rr-1); p=c+nrm*(w*end*math.cos(a)); vs.append((p.x,p.y,H-.001+.0085*end*math.sin(a)*(1+.05*math.sin(i*2.3+j)))) 
    for i in range(nn):
        for j in range(rr-1): fs.append((i*rr+j,(i+1)*rr+j,(i+1)*rr+j+1,i*rr+j+1))
    me=bpy.data.meshes.new('Gum'); me.from_pydata(vs,[],fs); me.materials.append(pl); me.polygons.foreach_set('use_smooth',[True]*len(fs)); g=link(bpy.data.objects.new('Gum',me)); g.parent=e
    W=[.0098,.0102,.0068,.0070,.0076,.0066,.0085]; W=W[::-1]+W; tot=sum(W); s=0; qlen=3.02
    for k,w in enumerate(W):                                         # 14 teeth: molars, premolars, canine, incisors
        q=-qlen/2+qlen*(s+w/2)/tot; s+=w; kind=min(k,13-k); c=arch(q); d=(arch(q+.01)-arch(q-.01)).normalized(); ang=math.atan2(d.y,d.x)
        dep=[.0105,.0108,.0088,.0088,.0076,.0060,.0064][kind]; ht=[.0062,.0066,.0072,.0076,.0098,.0086,.0092][kind]; N=30; M_=16; vs=[]; fs=[]
        for j in range(M_+1):
            t=j/M_
            for i in range(N):
                a=6.2832*i/N; pw=3.0 if kind<4 else 2.5; ux=abs(math.cos(a))**(2/pw)*math.copysign(1,math.cos(a)); uy=abs(math.sin(a))**(2/pw)*math.copysign(1,math.sin(a)); bul=1-.16*(1-math.sin(math.pi*min(1,t*1.1)))-(.22 if kind<4 else 0)*max(0,t-.82)/.18
                thin=1 if kind<4 else 1-.62*t**1.6; x=ux*w*.485*bul; y=uy*dep*.5*bul*thin+(0 if kind<4 else -.0008*t); z=ht*t
                if kind<4 and t>.8: z+= .0010*math.cos(a*(4 if kind<2 else 2))*(t-.8)/.2-.0004
                if kind==4: z-=.0022*(t**3)*abs(ux)
                vs.append((x,y,z))
        for j in range(M_):
            for i in range(N): fs.append((j*N+i,j*N+(i+1)%N,(j+1)*N+(i+1)%N,(j+1)*N+i))
        r0=len(vs)-N
        for ring in range(1,4):                                       # chewing face with a groove
            f=1-ring/3.6
            for i in range(N): x,y,z=vs[r0+i]; vs.append((x*f,y*f,z-(.0011 if kind<4 else -.0002)*(1-f)*1.3+.0004*math.sin(i*1.7)*(kind<4)))
            b0=len(vs)-N
            for i in range(N): fs.append((b0-N+i,b0-N+(i+1)%N,b0+(i+1)%N,b0+i))
        fs.append(tuple(range(len(vs)-N,len(vs)))); me=bpy.data.meshes.new('Tooth'); me.from_pydata(vs,[],fs); me.materials.append(gd if k in gold else pl); me.polygons.foreach_set('use_smooth',[True]*len(fs)); o=link(bpy.data.objects.new('Tooth',me)); o.parent=e; o.location=(c.x,c.y,H+.0050); o.rotation_euler=(math.radians(0),0,ang); o.scale=(1.04,1,1)
    e.location=loc; return e
if __name__=='__main__':
    out,W_,H_,SPP,FR,SHOT=args(); begin(); S=int(SHOT)
    if S in(65,66,69,70,142):
        dark(); n=book((AP('code_0'),AP('code_1') if S in(65,66) else AP('code_0')),(0,0,0),-4,.112,.157)
        if S in(65,66): lamplight((-.30,.26,.24),(.04,.02,.0),EV('KEY',9.),60,(1,.78,.52)); area((.35,-.25,.35),(.05,0,0),1.4,.25,(.40,.62,1)); pencil((.155,-.02,0),96,.15); dustfog(.16)
        if S==65: shoot([(1,(.055,-.150,.135),(.052,.040,.008)),(26,(.053,-.095,.105),(.052,.046,.008))],50,3.2,[(1,(.05,.06,.009)),(26,(.05,.06,.009))])
        elif S==66: shoot([(1,(.045,-.090,.100),(.050,.040,.008)),(34,(.062,-.095,.090),(.056,.026,.008))],50,3.2,[(1,(.05,.045,.009)),(34,(.055,.03,.009))])
        elif S==69: lamplight((-.30,.20,.20),(.02,.0,.0),EV('KEY',7.),60,(1,.78,.52)); area((.35,-.25,.35),(.05,0,0),1.2,.25,(.40,.62,1)); dustfog(.12); shoot([(1,(-.030,-.085,.075),(-.004,.020,.008)),(70,(.080,-.080,.072),(.080,.022,.008))],50,3.2,[(1,(.01,.02,.009)),(70,(.08,.02,.009))])
        elif S==70: lamplight((-.20,.15,.075),(.05,.0,.008),EV('KEY',5.),54,(1,.78,.52)); area((.35,.30,.12),(.05,0,0),.7,.12,(.45,.66,1)); shoot([(1,(.050,-.125,.044),(.056,.010,.008)),(65,(.062,-.112,.040),(.060,.020,.008))],60,4.5,[(1,(.055,-.025,.010)),(65,(.058,-.005,.010))],shake=.0005)
        else:                                                        # 142: the cover closes over the pages
            cv=bpy.data.materials['nbcover']; p=link(bpy.data.objects.new('Turn',None)); p.location=(0,0,.004); p.rotation_euler=(0,0,math.radians(-4)); q=MB(); q.box((-.116,-.0815,0),(0,.0815,.0022),cv,1); o=q.obj('Cover up',.0008); o.parent=p; pg=picture('undercover',AP('code_0'),.8,.1); q=MB(); q.quad([(0,-.0785,.0026),(-.112,-.0785,.0026),(-.112,.0785,.0026),(0,.0785,.0026)],pg,[(1,0),(0,0),(0,1),(1,1)]); q.obj('Leaf').parent=p
            for f,a in ((1,40),(40,118),(62,167),(70,167.8)): p.rotation_euler=(0,math.radians(a),math.radians(-4)); p.keyframe_insert('rotation_euler',frame=f)
            [bpy.data.objects.remove(o_) for o_ in list(n.children) if o_.name.startswith('page') and o_.bound_box[0][0]<-.05]; lamplight((-.30,.26,.24),(.04,.02,.0),EV('KEY',9.),60,(1,.78,.52)); area((.35,-.25,.35),(.05,0,0),1.4,.25,(.40,.62,1)); pencil((.165,-.02,0),96,.15); asset('round_spectacles',(-.10,.205,0),20); dustfog(.14); shoot([(1,(.09,-.300,.190),(.045,.01,.02)),(70,(.06,-.275,.180),(.050,.01,.01))],50,3.2,[(1,(.05,-.02,.02)),(70,(.05,-.03,.01))])
    elif S in(67,68):                                               # the lining comes away; a small notebook lies under it
        dark(); e,p=leather_case(ang=100); lin=bpy.data.materials['caseLi'] if 'caseLi' in bpy.data.materials else pbr('quatrefoil_jacquard_fabric',3.4,(.27,.21,.15),rough=.9,bump=.5,sat=.4,key='caseLi'); bd=pbr('brown_leather',5,(.50,.40,.28),rough=.95,bump=.4,sat=.2,key='board2')
        b=MB(); b.box((-.295,-.198,.0085),(.295,.198,.0100),bd,0); b.obj('Fibreboard'); nx,ny=90,64; x0,x1,y0,y1=-.297,.300,-.200,.200; vs=[]; fs=[]; cr=Vector((.10,-.02)); dr=Vector((.62,-.78)).normalized()
        for j in range(ny+1):
            for i in range(nx+1):
                x,y=x0+(x1-x0)*i/nx,y0+(y1-y0)*j/ny; s=(Vector((x,y))-cr).dot(dr); r=.052; z=.0115+.0006*math.sin(x*60+y*25)
                if s>0: a=min(s/r,2.35); rest=max(0,s-r*2.35); ds=r*math.sin(a)+rest*math.cos(a); dz=r*(1-math.cos(a))+rest*math.sin(a); z+=dz+.0020*math.sin(y*46+x*30)*min(1,s*20); x+=dr.x*(ds-s); y+=dr.y*(ds-s)
                vs.append((x,y,z))
        for j in range(ny):
            for i in range(nx): a=j*(nx+1)+i; fs.append((a,a+1,a+nx+2,a+nx+1))
        me=bpy.data.meshes.new('Flap'); me.from_pydata(vs,[],fs); u=me.uv_layers.new(name='UVMap'); 
        for l in me.loops: j,i=divmod(l.vertex_index,nx+1); u.data[l.index].uv=((x1-x0)*i/nx,(y1-y0)*j/ny)
        me.materials.append(lin); me.polygons.foreach_set('use_smooth',[True]*len(fs)); fl=link(bpy.data.objects.new('Lining flap',me)); sd=fl.modifiers.new('s','SOLIDIFY'); sd.thickness=.0010
        cv=flat('nbcover2',(.018,.020,.030),.62,bump=.25,nscale=1400,coat=.0,spec=.3); q=MB(); q.box((-.052,-.074,0),(.052,.074,.0022),cv,1); q.box((-.052,-.074,.0092),(.052,.074,.0114),cv,1); q.box((-.0535,-.074,0),(-.051,.074,.0114),cv,1); q.obj('Notebook closed',.0010); nb=bpy.data.objects['Notebook closed']; pg=flat('nbedge',(.62,.56,.44),.9,noise=.3,nscale=900); q=MB(); q.box((-.051,-.0715,.0022),(.0495,.0715,.0092),pg,1); o=q.obj('Leaves'); o.parent=nb; nb.location=(.172,-.108,.0105); nb.rotation_euler=(0,0,math.radians(20))
        tipc=Vector(vs[nx//1])
        print('TIP',tuple(round(v,3) for v in tipc))
        if S==67: hand('R',(.40,.20,.34),(-.80,-.20,-.40),(-.35,.25,-.85),58,.9,34,sleeve='white',elbow=(.78,.36,.44),pinch=tuple(tipc+Vector((.004,-.002,.0)))); lamplight((.46,-.46,.62),(.10,-.06,.06),EV('KEY',46.),62,(1,.78,.52)); area((-.7,-.1,.6),(.1,-.1,.05),4.,.4,(.40,.62,1)); dustfog(.18); shoot([(1,(.25,-.50,.74),(.120,-.035,.085)),(68,(.21,-.42,.66),(.135,-.045,.075))],36,3.6,[(1,(.16,-.11,.03)),(68,(.16,-.11,.03))])
        else: nb.matrix_basis=Matrix.Translation(Vector((0.0893, -0.0694, 0.0105)))@Matrix.Rotation(0.1658,4,Vector((-0.423, -0.906, 0.0)))@Matrix.Translation(-Vector((0.0893, -0.0694, 0.0105)))@Matrix.Translation(Vector((.172,-.108,.0105)))@Matrix.Rotation(math.radians(20),4,'Z'); hand('R',(0.2313, -0.1272, 0.1744),(0.5691, -0.0378, -0.8235),(-0.823, -0.082, -0.5651),30,.6,20,sleeve='white',elbow=(.50,-.30,.36),pinch=(0.2346, -0.1372, 0.0431),knitted=True,gap=.0098); lamplight((.02,.06,.60),(.21,-.13,.02),EV('KEY',30.),54,(1,.78,.52)); area((.02,-.42,.34),(.24,-.13,.08),1.5,.30,(1,.86,.68)); area((.5,.3,.4),(.2,-.1,.03),2.2,.3,(.40,.62,1)); dustfog(.12); shoot([(1,(-.050,-.188,.235),(.232,-.126,.062)),(83,(-.015,-.188,.210),(.240,-.134,.058))],40,4.5,[(1,(.19,-.13,.02)),(40,(.235,-.152,.026)),(83,(.238,-.154,.026))])
    elif S in(81,82):
        dark(); k=fobkey((0,0,0),-6 if S==81 else 8,'fob_four' if S==81 else 'fob_last'); lamplight((-.20,.16,.13),(0,0,0),EV('KEY',4.),46,(1,.80,.56)); a=area((.15,.24,.16),(0,0,0),.34,.10,(.62,.80,1)); a.keyframe_insert('location',frame=1); a.location.x=-.02; a.keyframe_insert('location',frame=45); area((0,-.12,.40),(0,0,0),.35,.25,(1,.9,.8))
        if S==82:
            for f,an in ((1,34),(16,6),(24,-1),(30,0)): k.rotation_euler=(math.radians(an*.3),math.radians(an),math.radians(8)); k.location.z=.024*abs(math.sin(math.radians(an))); k.keyframe_insert('rotation_euler',frame=f); k.keyframe_insert('location',frame=f)
        shoot([(1,(.0,-.110,.110),(-.004,.0,.003)),(45,(.004,-.092,.094),(-.002,.001,.003))],58,4.0,[(1,(0,0,.005)),(45,(0,0,.005))],shake=.0005)
    elif S in(95,96):
        worn(); fo=flat('fold',(.40,.265,.115),.92,noise=.16,nscale=240,bump=.35); b=MB(); b.box((-.165,-.12,0),(.165,.12,.0012),fo,0); b.obj('Folder',.0004); page('rep_0',.21,.297,(0,-.02,.0014),90) if 0 else None
        if S==95: b=MB(); b.box((-.05,.12,.0),(.05,.158,.0011),fo,0); b.obj('Tab',.0005); page('tab_five',.092,.0351,(0,.1385,.0011),0,n=40,thick=.00010); page('rep_1',.21,.15,(.0,.03,-.0004),0) if 0 else None; lamplight((-.26,.30,.12),(0,.13,0),EV('KEY',6.),44,(1,.78,.52)); area((.25,-.05,.3),(0,.13,0),.7,.3,(.74,.82,1)); shoot([(1,(.012,.020,.090),(.002,.135,0)),(26,(.004,.038,.078),(.0,.137,0))],50,3.4,[(1,(0,.138,.001)),(26,(0,.138,.001))])
        else: page('lab_five',.20,.075,(0,.02,.0012),0,n=60,thick=.00010); stp=stamp((.030,-.005,.085)); stp.keyframe_insert('location',frame=1); stp.location.z=.030; stp.keyframe_insert('location',frame=55); stp.rotation_euler=(math.radians(10),math.radians(-6),math.radians(12)); hh=hand('R',(.12,.10,.20),(-.62,-.45,-.62),(-.35,-.30,-.85),88,.95,44,sleeve='suit',mat=flat('skinp',(.50,.475,.445),.58,noise=.12,nscale=70,bump=.35,spec=.4),src='detective_younger',elbow=(.36,.30,.34),pinch=(.032,-.003,.138)); hh.parent=stp; stp.location=(.030,-.005,.085); q_=stp.rotation_euler.copy(); stp.rotation_euler=(0,0,0); hh.matrix_parent_inverse=Matrix.Translation((-.030,.005,-.085)); stp.rotation_euler=q_; lamplight((-.34,.26,.26),(0,.01,0),EV('KEY',12.),50,(1,.78,.52)); area((.35,-.2,.35),(0,0,0),1.1,.35,(.74,.82,1)); dustfog(.12); shoot([(1,(-.065,-.235,.150),(.002,.010,.034)),(55,(-.050,-.200,.130),(.0,.012,.026))],42,3.6,[(1,(-.03,.02,.002)),(55,(-.03,.02,.002))])
    elif S in(97,98):
        dark(); 
        for k,(n_,rz,x,y) in enumerate((('med_3',24,.10,.03),('med_2',10,.05,.02),('med_1',-3,-.01,.0))): page(n_,.21,.297,(x,y,.0001+k*.0004),rz,seed=k+2,corner=.05 if k==2 else 0)
        paperclip((-.070,.145,.0042),-3) if S==97 else None
        folder((-.30,.05,0),12); pencil((.20,-.17,0),32); lamplight((-.42,.34,.40),(.02,.02,0),EV('KEY',24.),58,(1,.78,.52)); area((.5,-.3,.5),(0,0,0),1.7,.45,(.74,.82,1)); dustfog(.14)
        if S==97: shoot([(1,(.04,-.44,.30),(.02,.03,0)),(60,(.02,-.34,.25),(.0,.05,0))],42,3.6,[(1,(0,.03,.003)),(60,(0,.06,.003))])
        else: 
            pg=page('med_1',.21,.297,(-.01,0,.0010),-3,seed=9,corner=.05,n=70); lamplight((-.10,.30,.10),(.03,.08,.01),EV('RAK',3.),40,(1,.80,.56)); shoot([(1,(-.045,-.062,.118),(-.034,.046,.006)),(55,(-.030,-.040,.104),(-.026,.060,.008))],44,6.3,[(1,(-.04,.040,.005)),(55,(-.03,.060,.007))])
    elif S in(99,100):
        dark(); K=[(.012,-.030)]; tablets(70,3,.17,.12,.0,.05,K) if S==99 else tablets(70,3,.09,.12,.0,.07,K); import desk_label as DL; DL.pills((-.135,.105,.019),24) if S==99 else None; lamplight((-.30,.34,.16),(0,.03,0),EV('KEY',9.),50,(1,.80,.56)); area((.4,-.05,.25),(0,.02,0),1.2,.2,(.40,.62,1)); area((0,.45,.2),(0,.05,0),.45,.3,(.55,.75,1)); dustfog(.10)
        if S==99: shoot([(1,(.045,-.205,.120),(.0,.030,.002)),(64,(.015,-.175,.105),(-.005,.034,.002))],48,3.0,[(1,(.012,-.03,.002)),(22,(.012,-.03,.002)),(64,(-.02,.06,.002))])
        else: shoot([(1,(.020,-.095,.014),(.008,.05,.006)),(48,(.006,-.088,.013),(.004,.05,.006))],50,2.4,[(1,(.012,-.030,.002)),(48,(.012,-.030,.002))],shake=.0004)
    elif S in(101,102):
        worn(); report_page('med_2',46,55,-5,n=90,seed=4,corner=.0 if S==101 else .03); report_page('med_3',60,62,-11,z=.0002,seed=6); lamplight((-.26,.22,.12) if S==101 else (.10,.34,.13),(0,0,0),EV('KEY',6. if S==101 else 6.),50,(1,.78,.52)); area((.3,-.2,.3),(0,0,0),1.,.2,(.40,.62,1)); dustfog(.10)
        if S==101: shoot([(1,(-.030,-.082,.072),(.004,.002,0)),(50,(-.018,-.080,.066),(.006,.002,0))],50,5.0,[(1,(0,.000,.001)),(50,(0,.000,.001))])
        else: shoot([(1,(-.078,-.066,.034),(.006,.002,.0)),(62,(-.058,-.070,.036),(.010,.002,.0))],58,13.,[(1,(-.006,.0,.001)),(62,(.006,.001,.001))],shake=.0006)
    elif S==103:
        worn(); pg=[page(a_,.24,.34,(0,.03,.0008),-4,seed=3,n=60,back=(.5,.36,.17)) for a_ in('cover','cover_selvmord')]   # the word is there only once the stamp has come down
        for o_,ks in zip(pg,(((1,False),(24,True)),((1,True),(24,False)))):
            for f,v_ in ks: o_.hide_render=v_; o_.keyframe_insert('hide_render',frame=f)
        stp=stamp((.012,-.018,.004)); bl=next(c for c in stp.children if c.name.startswith('Block')); bl.scale=(1.98,1.32,1)   # as wide as its print
        f_=((1,.10),(20,.004),(26,.001),(38,.03),(80,.115))
        for f,z in f_: stp.location=(.0116,-.005,z); stp.keyframe_insert('location',frame=f)
        stp.rotation_euler=(0,0,math.radians(-11)); stp.location=(.020,-.020,0); hh=hand('R',(.12,.08,.12),(-.62,-.45,-.62),(-.35,-.30,-.85),88,.95,44,sleeve='suit',mat=flat('skinp',(.50,.475,.445),.58,noise=.12,nscale=70,bump=.35,spec=.4),src='detective_younger',elbow=(.36,.28,.26),pinch=(.022,-.018,.056)); hh.parent=stp; bpy.context.view_layer.update(); hh.matrix_parent_inverse=stp.matrix_world.inverted(); folder((-.32,.1,0),14); ashtray((.24,.17,0)); lamplight((-.40,.32,.34),(0,0,0),EV('KEY',20.),54,(1,.78,.52)); area((.45,-.25,.4),(0,0,0),2.,.3,(.40,.62,1)); dustfog(.14)
        shoot([(1,(-.115,-.260,.150),(.004,-.005,.020)),(81,(-.085,-.225,.150),(.0,.0,.012))],44,3.4,[(1,(.01,-.02,.01)),(81,(.01,-.01,.001))])
    elif S in(112,113):
        worn(); (report_page('med_3',105,104,3,seed=4,n=60,corner=.05,z=.0009),report_page('med_2',62,92,-7,seed=3,z=.0005),report_page('med_1',138,100,9,seed=5,z=.0001),paperclip((-.060,.098,.0018),3)) if S==112 else (report_page('med_3',52,122,3,seed=4,n=60,z=.0005),report_page('med_2',30,110,-6,seed=3,z=.0001)); pencil((-.135,-.06,.003),74) if S==112 else None; pencil((-.128,.03,.003),58,.09) if S==112 else pencil((.055,.030,.0035),-62); lamplight((-.36,.32,.30),(0,0,0),EV('KEY',15.),52,(1,.80,.56)); area((.4,-.25,.4),(0,0,0),1.3,.4,(.74,.82,1)); dustfog(.12)
        if S==112: shoot([(1,(.030,-.300,.275),(.006,.012,0)),(50,(.008,-.245,.225),(-.002,.010,0))],42,5.0,[(1,(-.03,-.01,.003)),(50,(-.03,-.01,.003))])
        else: shoot([(1,(.030,-.105,.100),(.006,.006,0)),(65,(-.006,-.098,.086),(.0,.004,0))],50,6.3,[(1,(0,.0,.002)),(65,(0,.0,.002))])
    elif S in(118,119,120,121): __import__('evid3').archive(S,globals())
    elif S in(114,115): __import__('evid3').bottle_(S,globals())
    elif S in(124,125,126,127,138,139,140): __import__('evid3').lab(S,globals())
    elif S in(131,133,134,135): __import__('evid3').home(S,globals())
    elif S in(128,129,132):
        table('metal_plate',1.4,(.30,.31,.32),.45) if S==132 else table('white_plaster_02',1.0,(.10,.11,.12),.30); c=dental(); g=MB(); g.box((-.08,-.07,-.006),(.08,.07,-.0002),flat('greenmat',(.05,.10,.10),.8,bump=.3,nscale=900),0); g.obj('Mat',.002); c.rotation_euler=(0,0,math.radians(20 if S!=129 else -35))
        if S==128: c.keyframe_insert('rotation_euler',frame=1); c.rotation_euler=(0,0,math.radians(-14)); c.keyframe_insert('rotation_euler',frame=54); area((-.22,-.05,.28),(0,0,.01),1.7,.10,(1,.96,.90)); area((.28,.20,.18),(0,0,.01),1.5,.12,(.50,.72,1)); shoot([(1,(.03,-.150,.090),(.0,-.006,.014)),(54,(.01,-.138,.080),(.0,-.006,.015))],62,4.5,[(1,(0,-.022,.02)),(54,(0,-.022,.02))],shake=.0005)
        elif S==129: a=area((-.17,-.05,.20),(0,0,.02),1.1,.09,(1,.93,.82)); a.keyframe_insert('location',frame=1); a.location=(.05,-.10,.20); a.keyframe_insert('location',frame=70); area((.25,.20,.12),(0,0,.01),1.2,.10,(.50,.72,1)); shoot([(1,(.045,-.100,.026),(.004,-.004,.020)),(70,(.030,-.102,.028),(.0,-.004,.020))],66,3.6,[(1,(.012,-.02,.02)),(70,(.008,-.02,.02))],shake=.0004)
        else: lamplight((-.20,.12,.16),(0,0,.01),EV('KEY',3.4),50,(1,.84,.62)); area((.2,-.2,.2),(0,0,.01),1.,.12,(.50,.72,1)); shoot([(1,(-.050,-.095,.075),(-.004,.0,.018)),(77,(-.034,-.085,.066),(-.006,.0,.018))],62,8.,[(1,(-.012,-.01,.02)),(77,(-.012,-.01,.02))],shake=.0004)
