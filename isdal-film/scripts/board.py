# The evidence board, fern style: dark felt in a scuffed wooden frame, torn prints, taped names, hotel cards, red thread. SHOT: nine (12); later every shot with the names or the map.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
os.environ.setdefault('BLUR','.10')
import numpy as np,mathutils,json
B=f'{ROOT}/art/board'; SZ=json.load(open(f'{B}/sizes.json')); nz=lambda x,y,k: mathutils.noise.noise(Vector((x,y,k)))
LAY=[0]
def cutout(n,rough=.8,shine=.22):
    m=bpy.data.materials.new(n); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=N['Principled BSDF']; t=N.new('ShaderNodeTexImage'); t.image=img(f'{B}/{n}.png','sRGB'); t.extension='EXTEND'; L.new(t.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=shine
    ns=N.new('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value=1600; ns.inputs['Detail'].default_value=3; tc=N.new('ShaderNodeTexCoord'); L.new(tc.outputs['Object'],ns.inputs['Vector']); bw=N.new('ShaderNodeMath'); bw.operation='MULTIPLY_ADD'; bw.inputs[1].default_value=.0; L.new(t.outputs[0],bw.inputs[0]); L.new(ns.outputs[0],bw.inputs[2]); bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.18; bu.inputs['Distance'].default_value=.00012; L.new(bw.outputs[0],bu.inputs['Height']); L.new(bu.outputs[0],b.inputs['Normal'])
    tr=N.new('ShaderNodeBsdfTransparent'); x=N.new('ShaderNodeMixShader'); L.new(t.outputs[1],x.inputs[0]); L.new(tr.outputs[0],x.inputs[1]); L.new(b.outputs[0],x.inputs[2]); L.new(x.outputs[0],N['Material Output'].inputs['Surface']); return m
def put(n,x,y,w,rz=0,z=0,curl=(.012,.004,.004,.012),seed=None,fold=None,rough=.8,shine=.22,bow=.004):
    """one piece on the board. curl: how far each corner lifts (tl,tr,br,bl); fold: list of (axis,pos,height) creases"""
    iw,ih=SZ[n]; h=w*ih/iw; nx=64; ny=max(12,int(64*h/w)) if h<w*1.6 else 90; r=random.Random(seed if seed is not None else n); k=r.random()*9; vs=[]; cb=max(curl); cc=((0,1),(1,1),(1,0),(0,0))[curl.index(cb)]; LAY[0]+=1
    for j in range(ny+1):
        for i in range(nx+1):
            u,v=i/nx,j/ny; co=lambda a,b: max(0,1-math.hypot((u-a)*w,(v-b)*h)/(min(w,h)*.62))**1.9
            zz=.00012*(1+nz(u*1.3+k,v*1.3,1))+.0016*(cb>.013)*max(0,1-math.hypot((u-cc[0])*w,(v-cc[1])*h)/(min(w,h)*.20))**1.5      # stiff card lies flat; at most one corner is bent
            for ax,p,hh in (fold or ()): q=abs((u if ax=='x' else v)-p); zz+=.18*hh*max(0,1-q/.05)
            vs.append(((u-.5)*w,(v-.5)*h,max(0,zz)))
    fs=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]; me=bpy.data.meshes.new(n); me.from_pydata(vs,[],fs); uv=me.uv_layers.new()
    for l in me.loops: q=l.vertex_index; uv.data[l.index].uv=((q%(nx+1))/nx,(q//(nx+1))/ny)
    me.materials.append(bpy.data.materials.get(n) or cutout(n,rough,shine)); me.polygons.foreach_set('use_smooth',[True]*len(fs)); o=link(bpy.data.objects.new(n,me)); o.location=(x,y,.0004 if n=='map' else .0011+(z+.005)*.11+LAY[0]*1.2e-5)      # every sheet lies against the one below it, no gap; o.rotation_euler=(0,0,math.radians(rz)); o['wh']=(w,h); return o
def pin(x,y,z=.004,col='red',tilt=(8,14),s=1.0):
    """steel map pin with a round head, pushed in at a slant"""
    red=bpy.data.materials.get('pin_'+col) or flat('pin_'+col,{'red':(.36,.012,.010),'steel':(.46,.45,.43),'black':(.02,.02,.022)}[col],.22 if col!='steel' else .28,1 if col=='steel' else 0,coat=.6); st=bpy.data.materials.get('pinst') or flat('pinst',(.55,.54,.52),.25,1); e=link(bpy.data.objects.new('Pin',None)); L_=.0125*s
    bpy.ops.mesh.primitive_cylinder_add(radius=.00042,depth=L_,location=(0,0,L_/2),vertices=12); a=bpy.context.object; a.data.materials.append(st); a.parent=e
    if col=='steel': bpy.ops.mesh.primitive_cylinder_add(radius=.0042*s,depth=.0011,location=(0,0,L_),vertices=40); q=bpy.context.object; bv=q.modifiers.new('b','BEVEL'); bv.width=.0005; bv.segments=3
    else: bpy.ops.mesh.primitive_uv_sphere_add(radius=.0036*s,location=(0,0,L_+.0024*s),segments=32,ring_count=18); q=bpy.context.object
    bpy.ops.object.shade_smooth(); q.data.materials.append(red); q.parent=e; e.location=(x,y,-.0008); e.rotation_euler=(math.radians(tilt[0]),math.radians(tilt[1]),0); return Vector((x+L_*.55*math.sin(math.radians(tilt[1])),y-L_*.55*math.sin(math.radians(tilt[0])),L_*.42))
def thread(pts,slack=.012,r=.00062,seed=1,turns=2):
    """red cotton from pin to pin, wound twice round each and sagging a little down the board"""
    m=bpy.data.materials.get('thread')
    if not m: m=flat('thread',(.27,.010,.012),.85,noise=.4,nscale=1400,bump=.7)
    P=[]; rr=random.Random(seed)
    for a,b in zip(pts,pts[1:]):
        n=40; L_=(b-a).length
        for k in range(n):
            t=k/n; q=a.lerp(b,t); q.y-=slack*4*t*(1-t)*(L_/.3); q.z-=.0035*4*t*(1-t)-.0; q.x+=.0006*nz(t*8,seed,3); P.append(q)
        for k in range(int(12*turns)): th=k/12*6.283; P.append(b+Vector((.0011*math.cos(th),.0011*math.sin(th),-.0012+.0024*k/(12*turns))))
    c=bpy.data.curves.new('Thread','CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=3; s=c.splines.new('POLY'); s.points.add(len(P)-1)
    for a,q in zip(s.points,P): a.co=(*q,1)
    c.materials.append(m); o=link(bpy.data.objects.new('Thread',c)); o.visible_shadow=False; return o
def frame_and_felt(W=1.9,H=1.15):
    m=bpy.data.materials.new('Felt'); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=N['Principled BSDF']; tc=N.new('ShaderNodeTexCoord'); a=N.new('ShaderNodeTexNoise'); a.inputs['Scale'].default_value=260; a.inputs['Detail'].default_value=8; a.inputs['Roughness'].default_value=.75; L.new(tc.outputs['Object'],a.inputs['Vector']); c=N.new('ShaderNodeTexNoise'); c.inputs['Scale'].default_value=9; c.inputs['Detail'].default_value=6; L.new(tc.outputs['Object'],c.inputs['Vector']); r=N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].color=(.006,.0065,.007,1); r.color_ramp.elements[0].position=.35; r.color_ramp.elements[1].color=(.040,.039,.037,1); r.color_ramp.elements[1].position=.75; mx=N.new('ShaderNodeMath'); mx.operation='MULTIPLY_ADD'; mx.inputs[1].default_value=.5; L.new(c.outputs[0],mx.inputs[0]); ml=N.new('ShaderNodeMath'); ml.operation='MULTIPLY'; ml.inputs[1].default_value=.5; L.new(a.outputs[0],ml.inputs[0]); L.new(ml.outputs[0],mx.inputs[2]); L.new(mx.outputs[0],r.inputs[0]); L.new(r.outputs[0],b.inputs['Base Color']); b.inputs['Roughness'].default_value=1; b.inputs['Specular IOR Level'].default_value=.1; b.inputs['Sheen Weight'].default_value=.25; b.inputs['Sheen Roughness'].default_value=.5
    bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=1; bu.inputs['Distance'].default_value=.0016; L.new(a.outputs[0],bu.inputs['Height']); L.new(bu.outputs[0],b.inputs['Normal']); q=MB(); q.quad([(-W/2,-H/2,0),(W/2,-H/2,0),(W/2,H/2,0),(-W/2,H/2,0)],m); q.obj('Felt'); wd=pbr('wood_table_worn',2.2,(.40,.34,.29),rough=.8,key='boardframe')
    for x0,y0,x1,y1 in ((-W/2-.055,H/2,W/2+.055,H/2+.055),(-W/2-.055,-H/2-.055,W/2+.055,-H/2),(-W/2-.055,-H/2,-W/2,H/2),(W/2,-H/2,W/2+.055,H/2)): f=MB(); f.box((x0,y0,-.02),(x1,y1,.022),wd,2); f.obj('Frame',bevel=.003)
    rr=random.Random(4); lint=flat('lint',(.30,.29,.27),.9)
    for _ in range(130):                                          # lint, old pin holes
        x,y=rr.uniform(-W/2,W/2),rr.uniform(-H/2,H/2); cu=bpy.data.curves.new('lint','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.00006; s=cu.splines.new('BEZIER'); s.bezier_points.add(2); an=rr.random()*6.28; L_=rr.uniform(.002,.009)
        for k,bp in enumerate(s.bezier_points): bp.co=(x+k*L_*math.cos(an+k*.5),y+k*L_*math.sin(an+k*.5),.0010+.0006*(k==1)); bp.handle_left_type=bp.handle_right_type='AUTO'
        cu.materials.append(lint); link(bpy.data.objects.new('lint',cu))
def person(i,p,x,y,rz=0,cardside=1,seed=0,strip=True,cw=.224):
    """one alias: hotel card underneath, torn print over its corner, taped name, small strip. returns the pin point"""
    s=cardside; put(f'card_{i}',x+s*.105,y-.018,cw,rz-s*2.2,.0005,curl=(.003,.016,.010,.004) if s>0 else (.016,.003,.004,.012),seed=seed); put(f'her_{p}',x-s*.030,y+.022,.104,rz+s*1.5,.0046,curl=(.004,.009,.003,.006),seed=seed+1,rough=.42,shine=.4)
    w=SZ[f'tape_{i}'][0]*.0000900; put(f'tape_{i}',x-s*.010,y-.044,w,rz+s*2.6,.0066,curl=(.001,.003,.002,.001),seed=seed+2,rough=.7)
    if strip and f'strip_{i}' in SZ: put(f'strip_{i}',x-s*.022,y-.066,SZ[f'strip_{i}'][0]*.000100,rz-s*1.4,.0076,curl=(.001,.002,.003,.001),seed=seed+3)
    pin(x+s*.190,y+.036,.006,'steel',(6,-10)); return pin(x-s*.030,y+.068,.010,'red')
def build():
    frame_and_felt(); 
    put('map',.02,.255,.66,-1.2,-.0010,curl=(.002,.004,.004,.0),fold=[('x',.25,.0022),('x',.5,.0016),('x',.75,.0022),('y',.5,.0016)],seed=3); pin(-.29,.485,.004,'steel'); pin(.33,.480,.004,'steel')
    A={}; A[0]=person(0,0,-.420,.030,-1.5,1,10); A[1]=person(1,1,-.105,-.010,1.2,1,20); A[2]=person(2,2,.215,.020,-1.0,1,30); A[3]=person(3,3,-.300,-.235,2.0,1,40); A[4]=person(4,4,.020,-.225,-1.6,1,50); A[5]=person(5,1,.350,-.215,1.5,1,60,cw=.19); A[6]=person(6,3,-.660,-.180,-2,1,70)
    # what lies under and between them, so that no part of the board is bare
    put('typed',-.590,.270,.225,2.2,.0,curl=(.003,.012,.02,.006)); pin(-.590,.400,.003,'steel'); put('pl_0',-.415,.335,.200,-4,.003,curl=(.004,.012,.004,.010),rough=.4,shine=.4); pin(-.42,.392,.006,'steel'); put('pl_1',.460,.285,.215,3.2,.002,curl=(.006,.004,.012,.01),rough=.4,shine=.4); k1=pin(.455,.35,.006,'black'); put('pl_2',.670,.215,.205,-4.5,.0035,curl=(.004,.014,.004,.01),rough=.4,shine=.4); pin(.675,.278,.007,'steel')
    put('pl_3',-.655,.035,.190,5,-.0004,curl=(.004,.004,.012,.006),rough=.4,shine=.4); pin(-.66,.090,.003,'steel'); put('pl_4',.600,.020,.200,-6,.000,curl=(.004,.012,.006,.004),rough=.4,shine=.4); pin(.60,.080,.003,'steel')
    for n,x,y,w,rz in (('ticket',-.318,-.088,.135,5),('note_b',-.235,-.150,.120,-7),('typed',-.395,-.215,.19,-4),('ticket',-.02,.105,.120,-5),('pl_1',-.470,-.120,.150,-8),('pl_4',-.170,-.125,.150,7),('typed',.120,-.150,.170,-5),('pl_2',.395,-.100,.150,6),('pl_0',.560,-.330,.180,3),('pl_3',-.480,-.350,.170,-3),('pl_1',.190,-.375,.170,4),('typed',-.820,-.02,.2,-6),('pl_2',-.140,-.385,.16,-6)): put(n,x,y,w,rz,-.0050,curl=(.001,.002,.002,.001),rough=.5)
    put('note_a',.125,.130,.118,5.5,.0052,curl=(.002,.010,.016,.004)); pin(.125,.166,.008,'steel'); put('note_b',.465,.105,.125,-6,.006,curl=(.002,.016,.01,.004)); k2=pin(.465,.142,.009,'red'); put('note_c',-.250,.130,.130,-7,.0052,curl=(.002,.010,.012,.004)); pin(-.250,.146,.008,'steel'); put('ticket',.330,.150,.118,8,.0062,curl=(.003,.004,.012,.004)); pin(.292,.166,.010,'steel'); put('date',.052,.243,.115,-4,.0005,curl=(.001,.004,.006,.002)); put('unknown',-.215,-.135,.155,-3,.0062); put('ticket',-.52,.155,.105,-9,.004,curl=(.003,.004,.012,.004))
    berg=pin(-.012,.268,-.0025,'red'); thread([A[0],A[1],A[2],k2],.016,seed=1); thread([A[0],berg,A[2]],.010,seed=2); thread([A[1],berg],.006,seed=5); thread([A[6],A[3],A[4],A[5]],.016,seed=3); thread([berg,k1],.010,seed=6); thread([A[3],A[1]],.008,seed=7); return A,berg
if __name__=='__main__':
    O=sys.argv[sys.argv.index('--')+1:]; out,W_,H_,SPP=O[0],int(O[1]),int(O[2]),int(O[3]); FR=[int(x) for x in O[4].split(',')]; SHOT=os.environ.get('SHOT','nine'); EV=lambda k,d: type(d)(os.environ.get(k,d))
    bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(5); world((.25,.4,.6),.02); A,berg=build()
    def go(cam,lens,fs,focus,expo=0,shake=.0012): camera(cam,lens,fs,focus,shake); setup(W_,H_,SPP,expo=EV('EXPO',float(expo))); render(out,FR)
    def lamp(x,y,e=60.): area((x-.34,y+.30,.95),(x+.03,y+.0,0),EV('KEY',e*.085),.80,(1,.84,.64),spread=70,name='Lamp'); area((x+.7,y-.5,.8),(x,y,0),EV('FILL',.8),.7,(.42,.60,1)); fog((x-1.2,y-1.2,-.06),(x+1.2,y+1.2,1.0),.10,(1,.95,.88),.6)
    if SHOT=='nine':       # 12: close on the first card, slide along the thread to the next
        lamp(-.22,.0); near=thread([Vector((-.60,-.24,.17)),Vector((.30,-.03,.155))],.006,.0009,seed=9)
        go([(1,(-.400,-.220,.315),(-.372,.012,.012)),(46,(-.215,-.250,.315),(-.190,-.004,.012)),(89,(-.055,-.260,.325),(-.030,-.014,.012))],36,7.0,[(1,(-.40,.01,.003)),(40,(-.25,.0,.003)),(89,(-.05,-.02,.003))])
    if SHOT in('pinout','pinlow'):   # 28, 29: one pin at Isdalen; threads lead out from it and end in nothing
        rr=random.Random(3); b0=Vector((berg.x,berg.y,berg.z))
        for k,(an,L_) in enumerate(((200,.17),(248,.13),(150,.15),(338,.20),(290,.15),(40,.13))):       # cut threads lying slack on the paper
            m=bpy.data.materials['thread']; P=[]; a_=math.radians(an); n=46
            for q in range(n+1): t=q/n; w_=.012*math.sin(t*5+k)*t; P.append(b0+Vector((math.cos(a_)*L_*t-math.sin(a_)*w_,math.sin(a_)*L_*t+math.cos(a_)*w_,0))); _r=sc().ray_cast(bpy.context.evaluated_depsgraph_get(),Vector((P[-1].x,P[-1].y,.004)),Vector((0,0,-1))); g_=_r[1].z if _r[0] else .0; P[-1].z=max(g_+.0006+.0006*abs(math.sin(t*9+k)),b0.z*(1-t*2.6)+.0010)
            for fr_ in range(6):
                c=bpy.data.curves.new('Loose','CURVE'); c.dimensions='3D'; c.bevel_depth=.0006 if fr_==0 else .00016; sp=c.splines.new('POLY'); e_=P[-1]; pts=P if fr_==0 else [e_+Vector((math.cos(a_+u)*L2*j/5,math.sin(a_+u)*L2*j/5,.0012*j/5)) for u,L2 in [(rr.uniform(-.7,.7),rr.uniform(.004,.010))] for j in range(6)]; sp.points.add(len(pts)-1)
                for a,q in zip(sp.points,pts): a.co=(*q,1)
                c.materials.append(m); link(bpy.data.objects.new('Loose',c)).visible_shadow=False
        lamp(.02,.25,46.)
        if SHOT=='pinout': go([(1,(berg.x-.03,berg.y-.225,.235),(berg.x+.012,berg.y-.012,0)),(58,(berg.x+.05,berg.y-.300,.315),(berg.x+.018,berg.y-.018,0))],40,3.5,[(1,(berg.x,berg.y,.012)),(58,(berg.x+.01,berg.y-.01,.008))])
        else: go([(1,(berg.x-.105,berg.y-.125,.052),(berg.x+.008,berg.y+.004,.008)),(43,(berg.x-.075,berg.y-.132,.046),(berg.x+.014,berg.y+.006,.008))],58,3.2,[(1,(berg.x,berg.y,.014)),(43,(berg.x,berg.y,.014))],shake=.0006)
    if SHOT=='wide': lamp(0,.05,160.); go([(1,(0,-.55,1.35),(0,.0,0)),(2,(0,-.55,1.35),(0,.0,0))],32,8,[(1,(0,0,0)),(2,(0,0,0))])
