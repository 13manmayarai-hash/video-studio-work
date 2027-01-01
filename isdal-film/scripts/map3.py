# Shot 52, one flight that takes the time of 52 to 55 (and later the other maps): a raised relief map of Norway, her route drawn town by town, each name set down at its town.
import sys,os,json; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from stage import *
import numpy as np, cv2
out,W_,H_,SPP,FR,SHOT=args(); begin(); S=int(SHOT); A3=f'{ROOT}/art/map3'; MAP={52:'route4',74:'norway',78:'norway',72:'europe4',141:'europe4',80:'cold4',130:'border4'}[S]; J=json.load(open(f'{A3}/{MAP}.json')); SZ=json.load(open(f'{A3}/sizes.json')); W=58/13. if MAP=='route4' else 1.0; HM=.0042
merc=lambda lon,lat:(math.radians(lon),math.log(math.tan(math.pi/4+math.radians(lat)/2)))
_k=W/(merc(J['lon1'],0)[0]-merc(J['lon0'],0)[0]); _yc=merc(0,J['latc'])[1]
hgt=cv2.imread(f'{A3}/{MAP}_h.png',-1).astype(np.float32)/65535
def pos(lon,lat,dz=0.):
    x,y=merc(lon,lat); X=(x-merc(J['lon0'],0)[0])*_k-W/2; Y=(y-_yc)*_k; r=int(np.clip((.5-Y/W)*J['h'],3,J['h']-4)); c=int(np.clip((X/W+.5)*J['w'],3,J['w']-4)); return Vector((X,Y,float(hgt[r-3:r+4,c-3:c+4].max())*HM+dz))
def terrain(n=1300):
    h=cv2.resize(hgt,(n,n),interpolation=cv2.INTER_AREA); u=np.linspace(-.5,.5,n)*W; X,Y=np.meshgrid(u,-u); V=np.stack([X,Y,h*HM],-1).reshape(-1,3).astype(np.float32); i=np.arange(n-1)[None]+np.arange(n-1)[:,None]*n; q=np.stack([i+n,i+n+1,i+1,i],-1).reshape(-1,4).astype(np.int32); q=q[h.ravel()[q].max(1)>.004]
    me=bpy.data.meshes.new('Map'); me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(q.size); me.loops.foreach_set('vertex_index',q.ravel()); me.polygons.add(len(q)); me.polygons.foreach_set('loop_start',np.arange(0,q.size,4,dtype=np.int32)); me.update(calc_edges=True); uv=me.uv_layers.new(name='UVMap'); p=V[q.ravel()][:,:2]/W+.5; uv.data.foreach_set('uv',p.astype(np.float32).ravel()); me.polygons.foreach_set('use_smooth',np.ones(len(q),bool))
    m=picture('MapInk',f'{A3}/{MAP}_col.png',.62,.0); b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); b.inputs['Specular IOR Level'].default_value=.22; me.materials.append(m); return link(bpy.data.objects.new('Relief map',me))
def text(name,x,y,z,w,rz=0,f0=None,alpha=1.,fade=6):
    """a printed word lying on the map: clear letters, no card"""
    a,b=SZ[name]; h=w*b/a; m=bpy.data.materials.new('T_'+name); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; p=N['Principled BSDF']; t=N.new('ShaderNodeTexImage'); t.image=img(f'{A3}/{name}.png'); L.new(t.outputs[0],p.inputs['Base Color']); p.inputs['Roughness'].default_value=.8; p.inputs['Emission Strength'].default_value=.55; L.new(t.outputs[0],p.inputs['Emission Color']); k=N.new('ShaderNodeMath'); k.operation='MULTIPLY'; k.inputs[1].default_value=alpha; L.new(t.outputs[1],k.inputs[0]); L.new(k.outputs[0],p.inputs['Alpha'])
    if f0 is not None: k.inputs[1].default_value=0; k.inputs[1].keyframe_insert('default_value',frame=f0); k.inputs[1].default_value=alpha; k.inputs[1].keyframe_insert('default_value',frame=f0+fade)
    q=MB(); q.quad([(0,-h/2,0),(w,-h/2,0),(w,h/2,0),(0,h/2,0)],m,[(0,0),(1,0),(1,1),(0,1)]); o=q.obj('Word '+name); o.location=(x,y,z); o.rotation_euler=(0,0,math.radians(rz)); o.visible_shadow=False; return o
def card(i,x,y,w,rz,f0,z=.0):
    """a typed name on stiff card, set down on the map at frame f0"""
    a,b=SZ[f'n{i}']; h=w*b/a; m=picture(f'Card{i}',f'{A3}/n{i}.png',.75,.0); ed=flat('cardedge',(.55,.52,.44),.9); q=MB(); t=.0011; q.quad([(0,-h/2,t),(w,-h/2,t),(w,h/2,t),(0,h/2,t)],m,[(0,0),(1,0),(1,1),(0,1)]); q.box((0,-h/2,0),(w,h/2,t-.00004),ed,0); o=q.obj(f'Name {i}'); o.visible_shadow=False; o.rotation_euler=(0,0,math.radians(rz)); Z=.0008+z
    if f0 is None: o.location=(x,y,Z); return o
    for f,dz,tl,hide in ((f0-1,.016,5,True),(f0,.012,4,False),(f0+3,.0,0,False)): o.location=(x,y,Z+dz); o.rotation_euler=(math.radians(tl),0,math.radians(rz)); o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_euler',frame=f); o.hide_render=hide; o.keyframe_insert('hide_render',frame=f)
    return o
RED=(1.,.085,.030)
def stop(p,f0,r=.0042):
    """the town: a small brass ringed dot that lights when the route gets there"""
    m=flat(f'dot{len(bpy.data.materials)}',(.75,.10,.04),.35,emit=0.,ecol=RED); b=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); e=b.inputs['Emission Strength']; q=MB(); q.cyl((p.x,p.y,p.z-.001),(p.x,p.y,p.z+.0016),r,m,40); q.cyl((p.x,p.y,p.z-.001),(p.x,p.y,p.z+.0011),r*1.65,flat('ringw',(.80,.79,.75),.4),40); o=q.obj('Stop',.0002)
    if f0 is not None:
        for f,h in ((f0-2,True),(f0-1,False)): o.hide_render=h; o.keyframe_insert('hide_render',frame=f)                     # nothing shows before the line gets there
        for f,v in ((f0-1,0.),(f0+2,5.),(f0+8,2.0)): e.default_value=v; e.keyframe_insert('default_value',frame=f)
        bpy.ops.mesh.primitive_torus_add(major_radius=r*1.7,minor_radius=.00035,major_segments=64,minor_segments=8,location=(p.x,p.y,p.z+.002)); t=bpy.context.object; t.data.materials.append(flat('pulse',RED,.4,emit=3.,ecol=RED)); t.visible_shadow=False
        for f,s,h in ((f0-1,.3,True),(f0,.6,False),(f0+9,3.6,False),(f0+10,3.6,True)): t.scale=(s,s,1); t.keyframe_insert('scale',frame=f); t.hide_render=h; t.keyframe_insert('hide_render',frame=f)
    else: e.default_value=2.
    return o
def leg(a,b,f0,f1,bend=.05,lift=.012,dash=False,r=.00105):
    """one leg of the journey, drawing itself; it rises a little over the map like a taut cord"""
    d=b-a; nr=Vector((-d.y,d.x,0)).normalized(); n=60; P=[a.lerp(b,t/n)+nr*bend*d.length*math.sin(math.pi*t/n)*4*.25+Vector((0,0,.0022+lift*math.sin(math.pi*t/n))) for t in range(n+1)]; m=bpy.data.materials.get('route') or flat('route',(.62,.035,.015),.45,emit=.9,ecol=RED)
    c=bpy.data.curves.new('Leg','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=4; s=c.splines.new('POLY'); s.points.add(n); [setattr(p,'co',(*q,1)) for p,q in zip(s.points,P)]; c.materials.append(m); o=link(bpy.data.objects.new('Leg',c))
    if f0 is not None:
        for f,v in ((f0,0.),(f1,1.)): c.bevel_factor_end=v; c.keyframe_insert('bevel_factor_end',frame=f)
        for f,h in ((f0-1,True),(f0,False)): o.hide_render=h; o.keyframe_insert('hide_render',frame=f)
    return P
def flight(keys,n,s=5.):
    """camera path that follows the line: eased between the stops, drifting during the holds, never jerking"""
    K=[]
    for f in range(-19,n+21):
        k=max(1,min(n,f))
        for (a,*p),(b,*q) in zip(keys,keys[1:]):
            if k<=b: t=(k-a)/(b-a); t=t*t*(3-2*t) if b-a<60 and np.linalg.norm(np.array(p[0])-np.array(q[0]))>.15 else t; K.append([np.array(u)+(np.array(v)-np.array(u))*t for u,v in zip(p,q)]); break
    K=np.array(K); g=np.exp(-.5*(np.arange(-16,17)/s)**2); g/=g.sum(); S_=np.stack([[np.convolve(K[:,i,j],g,'valid') for j in range(3)] for i in range(2)]); off=20-16
    return [(f,tuple(S_[0,:,f-1+off]+S_[1,:,f-1+off]),tuple(S_[0,:,f-1+off])) for f in range(1,n+1)]
terrain(int(EV('GRID',1300)))
if MAP=='norway':
    w_=picture('Sea',f'{A3}/board.png',.72,.0); next(x for x in w_.node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs['Specular IOR Level'].default_value=.16; b=MB(); b.quad([(-1.5,-1.5,-.0006),(1.5,-1.5,-.0006),(1.5,1.5,-.0006),(-1.5,1.5,-.0006)],w_,[(0,0),(1,0),(1,1),(0,1)]); b.obj('Sea board')
def look(stops,n,lens=36,fs=5.6,key=44.,c=(-.05,0),far=1.):
    """light and camera for a flight over the map"""
    area((c[0]-1.10*far,c[1]+.95*far,1.05*far),(c[0],c[1],0),EV('KEY',key),.35,(1,.88,.72)); area((c[0]+1.2*far,c[1]-.3*far,1.3*far),(c[0],c[1],0),EV('FILL',9.)*key/44.,1.0,(.55,.72,1)); fog((-2.,-2.,-.04),(2.,2.,1.9),.035,(.92,.95,1),.6)
    C=flight(stops,n); shoot(C,lens,fs,[(f,t) for f,_,t in C],shake=.0006)
def label(n,p,f,w,dx=.015,dy=.004,a=1.): text(n,p.x+dx,p.y+dy,HM+.0042,w,0,f,alpha=a,fade=8)
if MAP=='norway':
    OS,BE,ST,TR=pos(10.75,59.91),pos(5.32,60.39),pos(5.73,58.97),pos(10.40,63.43); SO=Vector((ST.x+.02,-W/2-.12,.002))
    text('NORWAY',-.02,.055,.0062,.20,62,alpha=.0); text('NORTH SEA',-.56,.150,.0006,.22,0,alpha=.42); text('SWEDEN',.372,.04,.0052,.13,90,alpha=.45)
if S==52:
    # Timed to the voice (2:14.7 to 2:23.7, 216 frames). Every line starts and ends at a named town inside the picture.
    # "Cross-referencing hotel registration forms across Norway" = Oslo and her name there, then the line over Stavanger to Bergen and the second name, both read at rest.
    # "and Europe, police discovered that this single woman" = the camera rises first, then the line of April 1, 1970 runs on to Hamburg and Basel and stops there
    # (by way of Stavanger, Kristiansand and Hirtshals, as the published police reconstruction has it).
    # "had traveled under at least nine different aliases in just a few months" = the other five names, one every half second, under the first two; then a hold.
    OS,ST,BE,KR,HI,HH,BS=[pos(a,b) for a,b in ((10.75,59.91),(5.73,58.97),(5.32,60.39),(8.0,58.15),(9.96,57.59),(9.99,53.55),(7.59,47.56))]; G0,G1,BIG=90,114,3.3; hub={}
    def at(p,*obs):
        """whatever belongs to a town grows while the camera rises, so it reads the same size"""
        k=tuple(round(v,4) for v in p)
        if k not in hub: e=link(bpy.data.objects.new('Hub',None)); e.location=p; hub[k]=e; [(setattr(e,'scale',(v,v,1)),e.keyframe_insert('scale',frame=f)) for f,v in ((G0,1.),(G1,BIG))]
        bpy.context.view_layer.update()
        for o in obs: o.parent=hub[k]; o.matrix_parent_inverse=Matrix.Translation(Vector(p)).inverted()
    def town(n,p,f,w,dx,dy,r=.0046): 
        a_=set(bpy.data.objects); stop(p,f,r); text(n,p.x+dx,p.y+dy,p.z+.0030,w,0,f+2,fade=8); at(p,*[o for o in set(bpy.data.objects)-a_])
    def thick(f,a,b):
        for c in bpy.data.curves:
            if c.name.startswith('Leg'): [(setattr(c,'bevel_depth',v),c.keyframe_insert('bevel_depth',frame=q)) for q,v in ((G0,.00125),(G1,.0046))]
    town('OSLO',OS,4,.110,.018,.002); town('STAVANGER',ST,42,.190,-.212,-.010); town('BERGEN',BE,56,.145,-.165,.004); town('HAMBURG',HH,128,.150,.018,.004); town('BASEL',BS,141,.105,.018,.0)
    leg(OS,ST,28,42,bend=-.10,lift=.012); leg(ST,BE,45,56,bend=.10,lift=.008)
    for p,q,f0,f1,bd,lf in ((BE,ST,109,113,.16,.006),(ST,KR,113,117,-.12,.006),(KR,HI,117,120,.05,.01),(HI,HH,120,128,.06,.02),(HH,BS,131,141,-.10,.04)): leg(p,q,f0,f1,bend=bd,lift=lf)
    thick(0,0,0); cw=lambda i:SZ[f'n{i}'][0]*.00034; U=HM+.0015; cx=HH.x+.72-1.92; cy=(BE.y+.16+BS.y-.20)/2; LX=cx-1.68; LY=cy+.95; K_=.00094/.00034
    for k,(x,y,f) in enumerate(((OS.x-.150-cw(0)*.5,OS.y+.075,12),(BE.x-.02-cw(1)*.5,BE.y+.075,61))):           # the first two names travel to the head of the list as the camera rises
        o=card(k,x,y,cw(k),(-1.2,1)[k],f,U); z=o.location.z; d_=9*(1-k)
        for q,loc,sc_ in ((G0-2+d_,(x,y,z),1.),(G0+8+d_,(x-.34-.10*k,y+.20-.02*k,z+.03),1.5),(G1+4+d_,(LX,LY-k*.292,z+.01),K_)): o.location=loc; o.scale=(sc_,)*3; o.keyframe_insert('location',frame=q); o.keyframe_insert('scale',frame=q)
    for k,(i,p) in enumerate(((2,ST),(3,BE),(4,None),(5,ST),(6,BE))): card(i,LX,LY-(k+2)*.292,SZ[f'n{i}'][0]*.00094,(-.8,.6,-.4,.9,-.6)[k],146+k*10,U)
    mx=(OS.x+BE.x)/2
    STOPS=[(1,(mx+.020,OS.y+.030,0),(.07,-.58,.66)),(26,(mx-.025,OS.y+.018,0),(.03,-.57,.65)),(88,(mx-.050,OS.y+.018,0),(-.03,-.55,.64)),(118,(cx,cy-.05,0),(.0,-1.30,3.62)),(216,(cx,cy-.05,0),(.04,-1.20,3.50))]
    area((-1.15+mx,.95+OS.y,1.05),(mx,OS.y,0),EV('KEY',44.),.35,(1,.88,.72)); area((-3.6,3.0,3.4),(-.3,0,0),EV('KEY2',420.),1.0,(1,.88,.72)); area((3.2,-1.2,3.4),(0,0,0),EV('FILL',70.),2.5,(.55,.72,1)); None
    C_=flight(STOPS,216); shoot(C_,36,5.6,[(f,t) for f,_,t in C_],shake=.0006)
elif S==72:    # "the notebook turned out to be a precise travel log tracking her movements across Europe" (3:04.0 to 3:08.6, 110 frames): one line, five towns, one after the other
    GE,PA,LO,ST,BE=[pos(a,b) for a,b in ((6.14,46.2),(2.35,48.86),(-.13,51.5),(5.73,58.97),(5.32,60.39))]
    for n,p,f,w,dx,dy in (('GENEVA',GE,2,.085,.013,.0),('PARIS',PA,22,.066,-.080,-.004),('LONDON',LO,40,.088,-.101,.004),('STAVANGER',ST,72,.118,.013,-.014),('BERGEN',BE,86,.088,-.101,.004)): stop(p,f,.0030); label(n,p,f+1,w,dx,dy)
    for a,b,f0,f1,bd in ((GE,PA,6,21,.10),(PA,LO,25,39,.10),(LO,ST,43,71,-.10),(ST,BE,75,85,-.10)): leg(a,b,f0,f1,bend=bd,lift=.010,r=.0010)
    look([(1,(GE.x-.045,GE.y+.045,0),(.06,-.40,.40)),(24,(PA.x-.01,PA.y+.045,0),(.03,-.42,.42)),(44,(LO.x+.02,LO.y+.06,0),(.0,-.46,.48)),(74,(ST.x-.05,(ST.y+LO.y)/2+.02,0),(-.02,-.52,.66)),(92,((ST.x+GE.x)/2-.01,(BE.y+GE.y)/2-.005,0),(-.02,-.56,1.02)),(110,((ST.x+GE.x)/2-.01,(BE.y+GE.y)/2-.005,0),(.01,-.54,.97))],110,c=(-.10,0.))
elif S==74:    # "In March and April of nineteen seventy, her stops in western Norway coincided with top-secret test firings" (3:12.3 to 3:18.1, 139 frames): two towns, then the sea beside them
    stop(BE,8); label('BERGEN',BE,10,.138,.017,.004); stop(ST,44); label('STAVANGER',ST,46,.160,.016,-.012); leg(BE,ST,26,43,bend=-.14)
    lit=flat('lit',(.9,.20,.05),.4,emit=3.2,ecol=(1,.34,.09))
    for k,(a,b) in enumerate((((1.35,60.35),(4.05,60.75)),((1.55,59.35),(4.25,59.72)))):
        A,B=pos(*a),pos(*b); P=[A.lerp(B,t/50)+Vector((0,.012*math.sin(math.pi*t/50),.002+.055*math.sin(math.pi*t/50))) for t in range(51)]; f0,f1=86+k*14,116+k*14
        for pts,r,m in ((P,.0013,lit),([Vector((p.x,p.y,.0006)) for p in P],.0007,flat('shade',(.012,.020,.026),.9))):
            o=curve([tuple(p) for p in pts],r,m,'Arc',poly=True); o.visible_shadow=False
            for f,v in ((f0,0.),(f1,1.)): o.data.bevel_factor_end=v; o.data.keyframe_insert('bevel_factor_end',frame=f)
            for f,h in ((f0-1,True),(f0,False)): o.hide_render=h; o.keyframe_insert('hide_render',frame=f)
        mm=lathe([(0,0),(.0016,.001),(.0019,.006),(.0012,.011),(0,.014)],flat('mis',(.75,.74,.70),.35),20,'Missile')
        for f in range(f0-1,f1+1): t=max(0,min(1,(f-f0)/(f1-f0))); t=t*t*(3-2*t); i=t*50; a_=int(min(49,i)); p=P[a_].lerp(P[a_+1],i-a_); mm.location=p; mm.rotation_euler=(P[a_+1]-P[a_]).to_track_quat('Z','Y').to_euler(); mm.keyframe_insert('location',frame=f); mm.keyframe_insert('rotation_euler',frame=f); mm.hide_render=f<f0; mm.keyframe_insert('hide_render',frame=f)
        stop(A,f0,.0030)
    look([(1,(-.145,BE.y-.010,0),(.07,-.50,.50)),(40,(-.150,-.250,0),(.0,-.52,.54)),(68,(-.160,-.262,0),(-.01,-.50,.52)),(98,(-.272,-.225,0),(-.03,-.60,.54)),(139,(-.272,-.228,0),(-.08,-.60,.54))],139,c=(-.25,-.1))
elif S==78:    # "But when she came back that autumn, there were no tests at all" (3:23.9 to 3:27.4, 84 frames): the same towns light again, the sea stays empty
    stop(BE,6); label('BERGEN',BE,8,.138,.017,.004); stop(ST,20); label('STAVANGER',ST,22,.160,.016,-.012); m_=flat('graph',(.115,.165,.185),.9)
    for a,b in (((1.35,60.35),(4.05,60.75)),((1.55,59.35),(4.25,59.72))):
        A,B=pos(*a),pos(*b)
        for i in range(0,40,2): curve([tuple(A.lerp(B,(i+t)/40)+Vector((0,.012*math.sin(math.pi*(i+t)/40),.0004))) for t in (0,.5,1)],.00055,m_,'Gone',poly=True)
    look([(1,(-.150,-.235,0),(.02,-.50,.52)),(32,(-.165,-.245,0),(.0,-.51,.54)),(60,(-.300,-.225,0),(-.02,-.62,.54)),(84,(-.285,-.228,0),(-.05,-.64,.55))],84,c=(-.25,-.1),key=36.)
elif S==80:    # "It was the northern frontline of the Cold War" (3:31.0 to 3:34.6, 88 frames): from Bergen the camera rises until both sides are seen
    BE=pos(5.32,60.39); stop(BE,2,.0034); label('BERGEN',BE,1,.085,.013,.002); q=pos(12.5,55.0); u=pos(36.0,57.5); text('NATO',BE.x-.205,BE.y+.085,HM+.004,.120,0,46,fade=12); text('SOVIET UNION',u.x-.215,u.y-.01,HM+.006,.215,0,58,fade=12)
    look([(1,(BE.x+.02,BE.y+.0,0),(.0,-.26,.26)),(18,(BE.x+.03,BE.y+.0,0),(.0,-.28,.28)),(66,(-.020,-.030,0),(.0,-.50,.84)),(88,(-.018,-.030,0),(.02,-.47,.79))],88,c=(.0,0),far=.9)
elif S==130:   # "She had grown up in Nuremberg ... before moving near the French-German border as a teenager"
    N_=pos(11.08,49.45); E_=pos(7.75,48.75); nn=int(EV('N',82)); stop(N_,8,.0036); label('NUREMBERG',N_,10,.150,.016,.004); text('WEST GERMANY',pos(8.9,50.9).x-.05,pos(8.9,50.9).y,HM+.003,.24,0,None,alpha=.55); text('FRANCE',pos(6.0,48.75).x+.062,pos(6.0,47.95).y,HM+.003,.075,0,None,alpha=.55); leg(N_,E_,int(nn*.50),int(nn*.76),bend=.10); stop(E_,int(nn*.76),.0036)
    mx=(N_.x+E_.x)/2+.030; look([(1,(N_.x-.035,N_.y+.01,0),(.05,-.42,.42)),(int(nn*.40),(N_.x-.035,N_.y+.01,0),(.0,-.42,.42)),(int(nn*.72),(mx,E_.y+.02,0),(-.03,-.50,.52)),(nn,(mx-.004,E_.y+.02,0),(-.02,-.47,.49))],nn,c=(N_.x-.1,N_.y),far=.8,key=30.)
elif S==141:   # "a trail that crossed half a continent": every leg lights at once, then dims
    R_=[pos(a,b) for a,b in ((6.14,46.2),(2.35,48.86),(-.13,51.5),(5.73,58.97),(5.32,60.39),(10.4,63.43),(10.75,59.91),(9.99,53.55),(7.59,47.56),(4.35,50.85))]
    for p in R_: stop(p,None,.0030)
    for k,(a,b) in enumerate(zip(R_,R_[1:]+R_[:1])): leg(a,b,1+k*2,20+k*3,bend=.09 if k%2 else -.07,lift=.010,r=.0011)
    for n,i,w,dx,dy in (('GENEVA',0,.085,.013,-.006),('PARIS',1,.066,-.080,-.004),('LONDON',2,.088,-.101,.004),('BERGEN',4,.088,-.101,.004),('TRONDHEIM',5,.118,.013,.004),('OSLO',6,.060,.013,.002)): label(n,R_[i],None,w,dx,dy)
    look([(1,(-.075,-.040,0),(-.10,-.56,.68)),(70,(-.070,-.035,0),(.03,-.62,.88))],70,c=(-.05,0))
