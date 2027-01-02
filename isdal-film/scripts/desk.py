# Close work on objects: police desk, evidence table, wall map. SHOT: idcard (14), evidence (13), map (12), collar (10), later the act cards and details.
import sys,os; sys.path.insert(0,'/home/user/isdal/scripts')
os.environ.setdefault('BLUR','.10')
from cast import *
import numpy as np, mathutils
ART=f'{ROOT}/art'
def slab(o,t): s=o.modifiers.new('s','SOLIDIFY'); s.thickness=t; s.offset=-1; q=o.modifiers.new('e','EDGE_SPLIT'); q.split_angle=math.radians(40)
def thin_rim(o):
    """typing paper is a tenth of a millimetre: one single layer, so no side face and no soft bright edge; a little light comes through"""
    f=o.data.materials[0]; N=f.node_tree.nodes
    if f.get('thin'): return
    f['thin']=1; b=next((n for n in N if n.type=='BSDF_PRINCIPLED'),None); out=next((n for n in N if n.type=='OUTPUT_MATERIAL'),None)
    if not b or not out: return
    L=f.node_tree.links; t=N.new('ShaderNodeBsdfTranslucent'); x=N.new('ShaderNodeMixShader'); x.inputs[0].default_value=.14; lk=b.inputs['Base Color'].links
    if lk: L.new(lk[0].from_socket,t.inputs['Color'])
    else: t.inputs['Color'].default_value=b.inputs['Base Color'].default_value
    L.new(b.outputs[0],x.inputs[1]); L.new(t.outputs[0],x.inputs[2]); L.new(x.outputs[0],out.inputs['Surface'])
def sheet(path,w,h,loc,rz=0,curl=.0,corner=.0,seed=0,mat=None,n=48,thick=.0001,name='Sheet',back=(.62,.57,.46),tilt=(0,0),wave=1.0):
    """a real sheet of paper: slightly wavy, a corner lifting. w,h in metres; the picture lies face up with its top towards +y"""
    m=mat or picture(name,path,.72,.12,spec=.25); mb=MB(); r=random.Random(seed); a,b,c=r.random()*6,r.random()*6,r.random()*6; nx=n; ny=max(4,int(n*h/w)); P={}
    for i in range(nx+1):
        for j in range(ny+1):
            u,v=i/nx,j/ny; z=.30*curl*((u-.5)**2*4+.4*(v-.5)**2*4)*w*.25+.00010*wave*(math.sin(u*5+a)+math.sin(v*6+b)+math.sin((u+v)*7+c)); q=max(0,(u+v-1.45)/.55); z+=.35*corner*q*q*w; P[i,j]=((u-.5)*w,(v-.5)*h,z)
    for i in range(nx):
        for j in range(ny): mb.quad([P[i,j],P[i+1,j],P[i+1,j+1],P[i,j+1]],m,[(i/nx,j/ny),((i+1)/nx,j/ny),((i+1)/nx,(j+1)/ny),(i/nx,(j+1)/ny)])
    mb.keepn=1; o=mb.obj(name,smooth=True); (thin_rim(o) if thick<.0003 else slab(o,thick)); zmin=min(p[2] for p in P.values()); o.location=(loc[0],loc[1],loc[2]-zmin+thick); o.rotation_euler=(math.radians(tilt[0]),math.radians(tilt[1]),math.radians(rz))
    import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6); bm.to_mesh(o.data); bm.free(); return o
def table(tex='wood_table_worn',scale=1.1,tint=(.42,.36,.32),rough=.62,size=3.0,rot=0):
    b=MB(); b.box((-size,-size,-.05),(size,size,0),pbr(tex,scale,tint,rough=rough,bump=.8,key='tb',rot=rot),0); return b.obj('Table')
def folder(loc,rz=0,w=.33,h=.245,col=(.50,.36,.17),open_=True):
    m=flat('manila',col,.85,bump=.3,nscale=140); m2=flat('manila2',[c*.82 for c in col],.85,bump=.3,nscale=140); e=link(bpy.data.objects.new('Folder',None))
    a=sheet(None,w,h,(0,0,0),0,.02,.0,1,m,24,.0011,'Folder back'); a.parent=e
    if open_: b=sheet(None,w,h,(0,h+.002,0),0,.03,.0,2,m2,24,.0011,'Folder front'); b.parent=e
    t=sheet(None,.085,.02,(-w*.28,h*2+.002 if open_ else h/2+.01,0),0,0,0,3,m2,8,.0011,'Tab'); t.parent=e; e.location=loc; e.rotation_euler=(0,0,math.radians(rz)); return e
def clip_(loc,rz=0,s=1.0):
    pts=[(0,0),(0,.030),(.0035,.0335),(.007,.030),(.007,-.004),(.0045,-.0075),(.0015,-.004),(.0015,.026)]; cu=bpy.data.curves.new('Clip','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.00055; cu.bevel_resolution=3; sp=cu.splines.new('NURBS'); sp.points.add(len(pts)-1); sp.use_endpoint_u=True; sp.order_u=3
    for p,(x,y) in zip(sp.points,pts): p.co=(x*s,y*s,0,1)
    cu.materials.append(flat('clip',(.5,.5,.5),.25,1.0)); o=link(bpy.data.objects.new('Clip',cu)); o.location=loc; o.rotation_euler=(0,0,math.radians(rz)); return o
def dustfog(d=.35,lo=(-1.4,-1.6,0),hi=(1.4,1.4,1.3)): return fog(lo,hi,d,(1,.95,.88),.6)
def lamplight(loc,tgt,e,ang=46,col=(1,.70,.38),r=.03): return spot(loc,tgt,e,ang,.55,col,r,'Desk lamp')
def pencil(loc,rz,length=.17):
    m=flat('pencil',(.32,.03,.02),.3,coat=.5); wd=flat('pwood',(.55,.36,.2),.8); ld=flat('lead',(.02,.02,.022),.4); b=MB(); b.cyl((0,0,0),(length,0,0),.0036,m,6); b.cyl((length,0,0),(length+.016,0,0),.0036,wd,12,.0011); b.cyl((length+.016,0,0),(length+.021,0,0),.0011,ld,8,.0002); o=b.obj('Pencil'); o.location=(loc[0],loc[1],loc[2]+.0036); o.rotation_euler=(0,0,math.radians(rz)); return o
def ashtray(loc,s=1.0):
    g=flat('ashglass',(.30,.20,.08),.04,trans=.9,spec=.6); b=MB(); n=48; prof=[(.0,.0),(.062,0),(.068,.008),(.070,.030),(.062,.030),(.054,.010),(0,.008)]
    for (r0,z0),(r1,z1) in zip(prof,prof[1:]):
        for i in range(n): a,c=6.283*i/n,6.283*(i+1)/n; b.quad([(r0*math.cos(a),r0*math.sin(a),z0),(r0*math.cos(c),r0*math.sin(c),z0),(r1*math.cos(c),r1*math.sin(c),z1),(r1*math.cos(a),r1*math.sin(a),z1)],g)
    o=b.obj('Ashtray',smooth=True); o.location=loc; pap=flat('cig',(.8,.78,.72),.9); fil=flat('filter',(.62,.36,.14),.9); ash=flat('ash',(.22,.21,.2),1,bump=.8,nscale=500)
    for a,l in ((20,.05),(150,.035),(250,.042)): c=MB(); c.cyl((0,0,0),(l*.45,0,0),.0038,fil,14); c.cyl((l*.45,0,0),(l,0,0),.0038,pap,14); c.cyl((l,0,0),(l+.004,0,0),.0036,ash,14,.002); q=c.obj('Cig',smooth=False); q.location=(loc[0]+.03*math.cos(a),loc[1]+.03*math.sin(a),loc[2]+.014); q.rotation_euler=(0,.15,math.radians(a))
    return o
def cup(loc):
    e=asset('tea_set_01',loc,0,1.0,pick='cup'); return e
def wig(loc,rz=0,file='isdal_outfit_1_paris_saleswoman',head=True):
    """her wig on a turned wooden head form"""
    with bpy.data.libraries.load(f'{ROOT}/chars/{file}.blend',link=False) as (a,b): b.objects=[n for n in a.objects if n in('Wig','Wig cap')]
    e=link(bpy.data.objects.new('WigRoot',None)); obs=[o for o in b.objects if o]; sk=obs[0].parent
    for o in obs:
        mw=Matrix.Translation(Vector((0,.051,1.508))) if False else o.matrix_parent_inverse@o.matrix_basis; link(o)
    if sk and sk.name not in sc().objects: link(sk); sk.hide_render=True
    if sk and sk.animation_data: sk.animation_data_clear()
    for p in (sk.pose.bones if sk else []): p.matrix_basis=Matrix()
    if sk: sk.location=(0,0,0); sk.rotation_euler=(0,0,0); sk.parent=e
    if head:
        w=flat('form',(.30,.17,.08),.42,coat=.3,bump=.25,nscale=60); b=MB(); n=48; prof=[(0,1.35),(.075,1.35),(.078,1.362),(.05,1.375),(.042,1.41),(.050,1.455),(.066,1.50),(.074,1.55),(.073,1.60),(.055,1.645),(.0,1.665)]
        import garments as _G; _q=_G.spline(prof,5) if False else None; from numpy import interp,arange; prof=[(r,z if z<1.5 else 1.5+(z-1.5)*.72) for r,z in prof]; _z=[p[1] for p in prof]; _r=[p[0] for p in prof]; body=[(float(sum(interp(z+d,_z[2:],_r[2:]) for d in (-.012,-.006,0,.006,.012))/5),float(z)) for z in arange(1.364,prof[-2][1],.008)]; prof=prof[:3]+body+[(_r[-2]*math.cos(a),_z[-2]+.016*math.sin(a)) for a in (0.2,.5,.8,1.1,1.35,1.57)]
        for (r0,z0),(r1,z1) in zip(prof,prof[1:]):
            for i in range(n): a,c=6.283*i/n,6.283*(i+1)/n; f=lambda r,q,z:(r*.92*math.cos(q),r*1.12*math.sin(q)+.0,z); b.quad([f(r0,a,z0),f(r0,c,z0),f(r1,c,z1),f(r1,a,z1)],w)
        o=b.obj('Head form',smooth=True); o.parent=e
    e.location=(loc[0],loc[1],loc[2]-1.35); 
    p=link(bpy.data.objects.new('WigPivot',None)); p.location=loc; p.rotation_euler=(0,0,math.radians(rz)); e.parent=p; e.location=(0,0,-1.35); return p
def book(pages,loc,rz=0,w=.105,h=.148):
    """open notebook: two pages swelling from the spine"""
    e=link(bpy.data.objects.new('Notebook',None)); cv=flat('nbcover',(.030,.030,.040),.60,bump=.25,nscale=1400,spec=.3); pg=flat('nbedge',(.70,.64,.52),.9)
    b=MB(); b.box((-w-.004,-h/2-.003,0),(w+.004,h/2+.003,.0022),cv,1); b.obj('cover',bevel=.0008).parent=e
    for s in (-1,1):
        m=picture(f'pg{s}',pages[0 if s<0 else 1],.8,.1,spec=.2); mb=MB(); n=36; ny=24; g=lambda t: .0025+.0075*math.sin(min(1,t*2.6)*math.pi*.5)*(1-.45*t)
        for i in range(n):
            for j in range(ny):
                t0,t1=i/n,(i+1)/n; v0,v1=j/ny,(j+1)/ny; x0,x1=s*t0*w,s*t1*w; u0,u1=((1-t0),(1-t1)) if s<0 else (t0,t1); wob=lambda t,v:.0005*math.sin(v*5+t*4+s)
                q=[(x0,(v0-.5)*h,g(t0)+wob(t0,v0)),(x1,(v0-.5)*h,g(t1)+wob(t1,v0)),(x1,(v1-.5)*h,g(t1)+wob(t1,v1)),(x0,(v1-.5)*h,g(t0)+wob(t0,v1))]; uv=[(u0,v0),(u1,v0),(u1,v1),(u0,v1)]
                if s<0: q.reverse(); uv.reverse()
                mb.quad(q,m,uv)
        for i in range(n): t0,t1=i/n,(i+1)/n; mb.quad([(s*t0*w,-h/2,.0022),(s*t1*w,-h/2,.0022),(s*t1*w,-h/2,g(t1)),(s*t0*w,-h/2,g(t0))],pg)
        mb.quad([(s*w,-h/2,.0022),(s*w,h/2,.0022),(s*w,h/2,g(1)),(s*w,-h/2,g(1))],pg); mb.keepn=1; mb.obj('page',smooth=True).parent=e
    e.location=loc; e.rotation_euler=(0,0,math.radians(rz)); return e
def drape(loc,size=(.5,.42),mat=None,bumps=((0,0,.05),),rz=0,n=110,frames=46,seed=1,thick=.0022,fold=None,name='Cloth'):
    """drop a real cloth on hidden shapes and let it settle into folds"""
    s=sc(); cur=s.frame_current; mb=MB(); w,h_=size; nx=n; ny=int(n*h_/w)
    for i in range(nx):
        for j in range(ny): u0,u1,v0,v1=i/nx,(i+1)/nx,j/ny,(j+1)/ny; f=lambda u,v:((u-.5)*w,(v-.5)*h_,.0+.012*math.sin(u*9+seed)*math.cos(v*7)); mb.quad([f(u0,v0),f(u1,v0),f(u1,v1),f(u0,v1)],mat,[(a+.031,b_+.043) for a,b_ in ((u0*w,v0*h_),(u1*w,v0*h_),(u1*w,v1*h_),(u0*w,v1*h_))])
    mb.keepn=1; o=mb.obj(name,smooth=True); import bmesh; bm=bmesh.new(); bm.from_mesh(o.data); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-6); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(o.data); bm.free(); o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons))
    top=max(b[2] for b in bumps)+.05; o.location=(loc[0],loc[1],loc[2]+top); o.rotation_euler=(.12,.1,math.radians(rz)); cs=[]
    fl=MB(); fl.box((-1,-1,-.2),(1,1,0),mat); q=fl.obj('cfloor'); q.location=loc; cs.append(q)
    for bx,by,bh in bumps: bpy.ops.mesh.primitive_uv_sphere_add(radius=bh,location=(loc[0]+bx,loc[1]+by,loc[2]+bh*.2)); cs.append(bpy.context.object)
    for c in cs: c.modifiers.new('c','COLLISION'); c.collision.thickness_outer=.0035; c.collision.cloth_friction=18
    m=o.modifiers.new('cl','CLOTH'); t=m.settings; t.quality=5; t.mass=.25; t.tension_stiffness=18; t.compression_stiffness=18; t.shear_stiffness=8; t.bending_stiffness=.35; t.air_damping=1.5; m.collision_settings.distance_min=.003; m.point_cache.frame_start=1; m.point_cache.frame_end=frames
    for f in range(1,frames+1): s.frame_set(f)
    dg=bpy.context.evaluated_depsgraph_get(); me=bpy.data.meshes.new_from_object(o.evaluated_get(dg)); o.modifiers.clear(); o.data=me; me.polygons.foreach_set('use_smooth',[True]*len(me.polygons))
    for c in cs: bpy.data.objects.remove(c,do_unlink=True)
    sb=o.modifiers.new('sb','SUBSURF'); sb.render_levels=1; so=o.modifiers.new('so','SOLIDIFY'); so.thickness=thick; s.frame_set(cur); return o
if __name__=='__main__':
    O=sys.argv[sys.argv.index('--')+1:]; out,W_,H_,SPP=O[0],int(O[1]),int(O[2]),int(O[3]); FR=[int(x) for x in O[4].split(',')]; SHOT=os.environ.get('SHOT','idcard'); EV=lambda k,d: type(d)(os.environ.get(k,d))
    bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(5); world((.25,.4,.6),.035)
    def go(cam,lens,fs,focus,expo=0,shake=.0012): camera(cam,lens,fs,focus,shake); setup(W_,H_,SPP,expo=EV('EXPO',float(expo))); render(out,FR)
    if SHOT=='idcard':    # 14: the police card; the name line is blank; push to the stamp
        table('wood_table_worn',1.0,(.34,.29,.26)); folder((.02,-.10,.0),-7); sheet(f'{ART}/id_2.jpg',.11,.076,(.150,-.165,.0035),14,.0,0,4,wave=.2); sheet(None,.21,.297,(-.05,.035,.0025),-3,.0,.0,8,flat('typ',(.62,.58,.49),.9),name='Under',wave=.2); c=sheet(f'{ART}/index_card.jpg',.20,.1333,(0,-.045,.0062),-6,.012,.035,6,name='Index card',wave=.4); clip_((-.080,.008,.0105),4,1.1)
        pencil((-.19,-.20,0),62); ashtray((.235,.12,0)); asset('magnifying_glass_01',(-.215,.06,.012),(90,0,28)); asset('clipboard',(.34,-.22,0),40)
        lamplight((-.42,.42,.50),(.0,-.04,0),EV('KEY',26.),44); area((.6,.55,.5),(0,0,0),1.6,.4,(.42,.62,1)); dustfog(.18)
        go([(1,(-.075,-.285,.185),(-.020,-.032,.0)),(87,(-.010,-.235,.150),(.018,-.036,.0))],50,3.6,[(1,(-.035,-.02,.008)),(34,(-.030,-.02,.008)),(66,(.028,-.045,.008)),(87,(.028,-.045,.008))])
    elif SHOT=='evidence': # 13: what the suitcases held: her wig on its stand, money, coded notebook
        import money
        table('dark_wood',.9,(.40,.36,.34),.55); money.stand((-.115,.150,0)); p=wig((-.115,.150,.062),205);
        money.loose(0,(.130,-.120,.0006),17,3,dog=2); money.loose(4,(.225,-.075,.0008),-38,7,cup=.009); money.loose(1,(.235,.030,.0008),58,6,dog=3); money.bundle([2,2,0,2,2,1,2],(.150,-.038,.0075),-14,4)
        book((f'{ART}/notebook_0.jpg',f'{ART}/notebook_1.jpg'),(-.095,-.090,0),12); asset('round_spectacles',(-.005,-.190,.0),-155); pencil((-.235,-.150,0),-24)
        lamplight((-.55,.02,.50),(.04,.00,.02),EV('KEY',34.),56,(1,.72,.42)); area((.7,.35,.45),(0,0,0),3.4,.35,(.40,.62,1)); dustfog(.16)
        c_=asset('vintage_suitcase',(.50,1.15,0),-22,.8); print('CASE',c_.location[:],[round(v,2) for v in c_.dimensions]); area((1.2,.40,.80),(.50,1.0,.2),40,.3,(.55,.72,1))
        go([(1,(.17,-.62,.36),(.035,.060,.112)),(92,(.02,-.57,.32),(.030,.055,.110))],29,3.2,[(1,(.08,-.06,.012)),(92,(.05,-.05,.012))])
    elif SHOT=='map':      # 12: nine cards fan out from Bergen on a dark printed map
        W,H=1.44,1.08; J=json_=__import__('json').load(open(f'{ART}/map_europe.json')); 
        def pos(lon,lat):
            mx=lambda a:math.radians(a); my=lambda a:math.log(math.tan(math.pi/4+math.radians(a)/2)); k=J['w']/(mx(J['lon1'])-mx(J['lon0'])); x=(mx(lon)-mx(J['lon0']))*k; y=J['h']/2-(my(lat)-my(J['latc']))*k; return ((x/J['w']-.5)*W,(.5-y/J['h'])*H)
        b=MB(); b.box((-2,-2,-.06),(2,2,-.002),flat('felt',(.012,.013,.014),.95,bump=.6,nscale=300)); b.obj('Board'); sheet(f'{ART}/map_europe.jpg',W,H,(0,0,0),0,.0,0,2,n=80,name='Map',wave=.5); bx,by=pos(5.32,60.39)
        red=flat('pinred',(.55,.015,.012),.18,coat=.8); st=flat('pinst',(.6,.6,.6),.2,1); th=flat('thread',(.42,.02,.02),.8)
        def pin(x,y,z=.0): q=MB(); q.cyl((x,y,z),(x,y,z+.016),.0006,st,8); q.obj('pin'); bpy.ops.mesh.primitive_uv_sphere_add(radius=.0044,location=(x,y,z+.019),segments=32,ring_count=16); o=bpy.context.object; o.data.materials.append(red); bpy.ops.object.shade_smooth(); return o
        pin(bx,by); T=[(10.0,54.6,-9),(1.6,54.2,7),(14.0,51.2,-14),(-4.6,51.6,12),(3.0,48.3,-6),(8.6,49.0,10),(15.4,59.4,-12),(8.0,46.6,5),(13.2,47.2,-8)]
        for i,(lo,la,rz) in enumerate(T):
            x,y=pos(lo,la); c=sheet(f'{ART}/id_{i}.jpg',.088,.0603,(x,y,.0035+i*.0008),rz,.02,.05,i+2,n=20,name=f'ID{i}',wave=.5); f0=6+i*8; z=c.location.z; c.location=(bx+(x-bx)*.12,by+(y-by)*.12+.02,.16); c.rotation_euler=(.5,-.3,math.radians(rz-38)); 
            c.keyframe_insert('location',frame=f0); c.keyframe_insert('rotation_euler',frame=f0); c.location=(x,y,z); c.rotation_euler=(0,0,math.radians(rz)); c.keyframe_insert('location',frame=f0+15); c.keyframe_insert('rotation_euler',frame=f0+15); c.hide_render=True; c.keyframe_insert('hide_render',frame=1); c.keyframe_insert('hide_render',frame=f0-1); c.hide_render=False; c.keyframe_insert('hide_render',frame=f0)
            if i in(0,1,3,6):
                cu=bpy.data.curves.new('th','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.0006; sp=cu.splines.new('POLY'); sp.points.add(20)
                for k,pt in enumerate(sp.points): t=k/20; pt.co=(bx+(x-bx)*t,by+(y+.022-by)*t,.017*(1-t)+.012*t-.004*math.sin(t*math.pi)*.6,1)
                cu.materials.append(th); o=link(bpy.data.objects.new('Thread',cu)); o.hide_render=True; o.keyframe_insert('hide_render',frame=1); o.keyframe_insert('hide_render',frame=f0+13); o.hide_render=False; o.keyframe_insert('hide_render',frame=f0+14)
        spot((-.75,.75,.72),(bx+.06,by-.12,0),EV('KEY',62.),44,.7,(1,.80,.55),.03); area((.9,-.6,.6),(0,0,0),3.5,.5,(.35,.58,1)); dustfog(.12,(-1.5,-1.5,0),(1.5,1.5,1.0))
        go([(1,(bx-.10,by-.42,.24),(bx+.015,by-.03,0)),(89,(bx+.02,by-.52,.33),(bx+.045,by-.135,0))],40,3.2,[(1,(bx,by,.01)),(20,(bx,by,.01)),(60,(bx+.04,by-.13,.01)),(89,(bx+.04,by-.14,.01))])
    elif SHOT=='collar':   # 10: the coat collar; the label has been cut out, only its stitches are left
        table('dark_wood',.9,(.34,.30,.29),.6); wool=pbr('denim_fabric',5.5,(.24,.24,.29),rough=1,bump=1.7,sat=.25,key='wool'); lin=pbr('quatrefoil_jacquard_fabric',4.2,(.20,.13,.11),rough=.55,bump=.8,sat=.4,key='lining')
        drape((-.02,.10,0),(.62,.46),wool,((-.17,.09,.030),(.06,.13,.034),(.23,-.02,.024),(-.05,.05,.014)),14,80,46,3,.004,name='Coat'); l=drape((0,-.045,.012),(.30,.20),lin,((-.11,.05,.012),(.10,.05,.010)),-7,70,40,5,.0012,name='Lining'); sc().frame_set(1); bpy.context.view_layer.update()
        dg=bpy.context.evaluated_depsgraph_get(); inv=l.matrix_world.inverted(); R=Matrix.Rotation(math.radians(-7),3,'Z')
        def drop(x,y):
            p=R@Vector((x,y,0))+Vector((0,-.045,0)); ok,q,n_,_,_,_=sc().ray_cast(dg,(p.x,p.y,.4),(0,0,-1)); return (q if ok else Vector((p.x,p.y,.02))),n_
        cream=flat('labelbit',(.66,.60,.48),.9,bump=.8,nscale=700); thr=flat('cutthread',(.70,.64,.52),.8); lw,lh=.062,.026
        import itertools
        m=picture('patch',f'{ART}/label_cut.png',.9); nt=m.node_tree; b=nt.nodes['Principled BSDF']; t=next(x for x in nt.nodes if x.type=='TEX_IMAGE'); nt.links.new(t.outputs['Alpha'],b.inputs['Alpha'])
        mb=MB(); n=30
        for i in range(n):
            for j in range(12): q=[drop((u-.5)*lw*1.12,(v-.5)*lh*1.2)[0]+Vector((0,0,.0016)) for u,v in ((i/n,j/12),((i+1)/n,j/12),((i+1)/n,(j+1)/12),(i/n,(j+1)/12))]; mb.quad([tuple(p) for p in q],m,[(i/n,j/12),((i+1)/n,j/12),((i+1)/n,(j+1)/12),(i/n,(j+1)/12)])
        mb.obj('Patch',smooth=True)
        def tuft(p,nr,k):
            for a in range(k):
                cu=bpy.data.curves.new('t','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.00016; sp=cu.splines.new('NURBS'); sp.points.add(4); sp.use_endpoint_u=True; d=Vector((random.uniform(-1,1),random.uniform(-1,1),random.uniform(.3,1.2))).normalized(); L=random.uniform(.002,.009)
                for i,pt in enumerate(sp.points): s_=i/4; v=p+d*L*s_+Vector((random.uniform(-1,1),random.uniform(-1,1),-.4*s_))*.0011*i; pt.co=(*v,1)
                cu.materials.append(thr); link(bpy.data.objects.new('t',cu))
        for i in range(17):
            for sgn in (-1,1): p,nr=drop((i/16-.5)*lw,sgn*lh/2); tuft(p+Vector((0,0,.002)),nr,random.choice([1,2,3]))
        for j in range(7):
            for sgn in (-1,1): p,nr=drop(sgn*lw/2,(j/6-.5)*lh); tuft(p+Vector((0,0,.002)),nr,random.choice([1,2,2]))
        mb=MB(); g=22; mb.keepn=1                                                       # one corner of the label the scissors missed
        for i in range(g):
            for j in range(g):
                if (i+j)/g>.95+.12*math.sin(i*2.1): continue
                q=[drop(-lw/2+(i+a)/g*.013,-lh/2+(j+b_)/g*.011)[0]+Vector((0,0,.0028+.0022*((i+a+j+b_)/(2*g))**2)) for a,b_ in ((0,0),(1,0),(1,1),(0,1))]; mb.quad([tuple(p) for p in q],cream,[(0,0),(1,0),(1,1),(0,1)])
        mb.obj('Label corner',smooth=True)
        spot((-.40,.24,.20),(0,-.04,.02),EV('KEY',15.),52,.6,(1,.80,.56),.02); area((.4,.3,.35),(0,0,0),.9,.25,(.42,.62,1)); dustfog(.12)
        go([(1,(-.060,-.215,.185),(-.010,-.030,.018)),(77,(.022,-.170,.145),(.004,-.038,.018))],58,4.5,[(1,(-.0,-.05,.022)),(77,(.004,-.048,.022))],shake=.0006)
