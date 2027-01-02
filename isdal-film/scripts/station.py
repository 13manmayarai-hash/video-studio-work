# Bergen station left luggage, 1970. SHOT: row (11), more to come for acts 2, 4 and 5.
import sys,os; sys.path.insert(0,'/home/user/isdal/scripts')
os.environ.setdefault('BLUR','.10')
from cast import *
ART=f'{ROOT}/art'
def plate_mat():
    m=picture('plates',f'{ART}/plates.jpg',.45,.1); return m
def locker_bank(x0,cols,rows=4,cw=.40,ch=.46,depth=.55,zb=.14,start=0,open_=(),keys=True,M=None):
    """bank of steel lockers in the plane y=0 facing -y, from x0 to the right"""
    M=M or {}; paint=M.setdefault('paint',pbr('green_metal_rust',.7,(.30,.40,.38),rough=.55,bump=.5,sat=.55,key='lk')); inn=M.setdefault('inn',flat('lockin',(.05,.06,.06),.6,.3)); st=M.setdefault('steel',flat('steel',(.42,.41,.38),.28,1.0,noise=.12)); br=M.setdefault('brass',flat('brass2',(.58,.41,.16),.27,1.0,noise=.12)); pl=M.setdefault('pl',plate_mat()); red=M.setdefault('fob',flat('fob',(.35,.03,.02),.35,coat=.4))
    mb=MB(); dt=[]; f=.018; W=cols*cw
    mb.box((x0-.03,0,0),(x0+W+.03,depth,zb),paint,0); mb.box((x0-.03,0,zb+rows*ch),(x0+W+.03,depth,zb+rows*ch+.05),paint,0); mb.box((x0-.03,0,0),(x0,depth,zb+rows*ch+.05),paint,2); mb.box((x0+W,0,0),(x0+W+.03,depth,zb+rows*ch+.05),paint,2); mb.box((x0,depth-.02,zb),(x0+W,depth,zb+rows*ch),inn,0)
    for c in range(cols+1): x=x0+c*cw; mb.box((x-.012,0,zb),(x+.012,depth,zb+rows*ch),paint,2)
    for r in range(rows+1): z=zb+r*ch; mb.box((x0,0,z-.012),(x0+W,depth,z+.012),paint,0)
    doors=[]
    for c in range(cols):
        for r in range(rows):
            n=(start+c*rows+(rows-1-r))%64; x=x0+c*cw+f; z=zb+r*ch+f; w=cw-2*f; h_=ch-2*f; d=MB(); th=.02
            d.box((0,-th,0),(w,0,h_),paint,2); i=.028                                                 # raised panel with pressed edge
            d.box((i,-th-.006,i),(w-i,-th,h_-i),paint,2)
            for k in range(4): zz=h_-.062-k*.016; d.box((w*.30,-th-.011,zz),(w*.70,-th-.004,zz+.007),paint,0)
            u,v=n%8,n//8; pw,ph=.082,.051; px,pz=w/2-pw/2,h_*.56; e=.012; d.quad([(px,-th-.0088,pz),(px+pw,-th-.0088,pz),(px+pw,-th-.0088,pz+ph),(px,-th-.0088,pz+ph)],pl,[((u+e)/8,1-(v+1-e)/8),((u+1-e)/8,1-(v+1-e)/8),((u+1-e)/8,1-(v+e)/8),((u+e)/8,1-(v+e)/8)])
            for a,b in (((px-.006,pz-.006),(px+pw+.006,pz)),((px-.006,pz+ph),(px+pw+.006,pz+ph+.006)),((px-.006,pz),(px,pz+ph)),((px+pw,pz),(px+pw+.006,pz+ph))): d.box((a[0],-th-.012,a[1]),(b[0],-th-.004,b[1]),st,0)
            lx,lz=w-.062,h_*.40; d.box((lx-.026,-th-.018,lz-.05),(lx+.026,-th,lz+.05),st,2); d.cyl((lx,-th-.024,lz+.016),(lx,-th-.016,lz+.016),.013,br,20); d.box((lx-.002,-th-.0255,lz+.007),(lx+.002,-th-.022,lz+.025),inn,2); d.box((lx-.012,-th-.0195,lz-.034),(lx+.012,-th-.017,lz-.030),inn,0)
            o=d.obj(f'Door {n+301}',bevel=.0016); o.location=(x,0,z); o['n']=n+301; doors.append(o)
            if (c,r) in open_: o.rotation_euler=(0,0,math.radians(-open_[(c,r)]))
            if keys and (c*7+r*5+start)%3!=0: k=key(br,red); k.parent=o; k.location=(lx,-th-.024,lz+.016)
    mb.obj('Lockers',bevel=.0015); return doors
def key(br,red,swing=0):
    e=link(bpy.data.objects.new('Key',None)); k=MB(); k.box((-.0012,-.018,-.004),(.0012,.004,.004),br,1); k.obj('Key blade').parent=e
    bpy.ops.mesh.primitive_torus_add(major_radius=.0105,minor_radius=.0022,major_segments=32,minor_segments=10,location=(0,-.026,0),rotation=(0,math.radians(90),0)); t=bpy.context.object; t.data.materials.append(br); t.parent=e; bpy.ops.object.shade_smooth()
    f=MB(); f.cyl((0,-.0275,-.028),(0,-.0305,-.028),.0145,red,28); fo=f.obj('Fob',bevel=.0008); fo.parent=e; r=MB(); r.cyl((0,-.029,-.011),(0,-.029,-.016),.0012,br,8); r.obj('link').parent=e; return e
def hall(w=9,dp=4.2,h_=3.6,M=None):
    """floor, back wall behind the lockers, ceiling and tall windows on the left that throw one hard shaft of light"""
    fl=pbr('terrazzo_tiles',.55,(.62,.60,.56),rough=.42,bump=.4,key='fl'); wl=pbr('painted_plaster_wall',.5,(.50,.50,.43),rough=.8,key='wl'); dado=pbr('painted_plaster_wall',.5,(.16,.24,.21),rough=.5,key='dd'); tr=pbr('dark_wood',.8,(.5,.42,.36),rough=.55,key='tr')
    b=MB(); b.box((-w,-dp,-.05),(w,.62,0),fl,0); b.box((-w,.58,0),(w,.7,h_),wl,0); b.box((-w,-dp,h_),(w,.62,h_+.1),wl,0); b.box((-w,-dp-.1,0),(w,-dp,h_),wl,0); b.box((-w,.565,0),(w,.585,1.35),dado,0); b.box((-w,.55,1.35),(w,.585,1.41),tr,0); b.box((-w,.55,0),(w,.585,.14),tr,0); return b.obj('Hall')
def far_window(x,M):
    """tall frosted windows closing the far end, the only daylight"""
    b=MB(); g=flat('frost',(.6,.7,.8),.6,emit=2.6,ecol=(.62,.80,1.0)); d=flat('frame',(.03,.035,.035),.5); wl=pbr('painted_plaster_wall',.5,(.40,.42,.38),rough=.8,key='wl2')
    b.box((x,-4.3,0),(x+.1,.7,3.7),wl,1)
    for y0 in (-3.4,-1.55):
        b.quad([(x-.02,y0,.95),(x-.02,y0+1.2,.95),(x-.02,y0+1.2,3.1),(x-.02,y0,3.1)],g)
        for k in range(4): y=y0+k*.4; b.box((x-.06,y-.018,.95),(x-.02,y+.018,3.1),d,2)
        for k in range(5): z=.95+k*.5375; b.box((x-.06,y0,z-.018),(x-.02,y0+1.2,z+.018),d,1)
    area((x-.1,-2.2,2.0),(0,-1.2,.4),150,2.6,(.62,.80,1.0),name='FarGlow'); return b.obj('Far window')
def suitcase(loc,rz=0,which=1,scale=1.0,flat_=False):
    e=asset('vintage_suitcase',(0,0,0),0,scale,pick='vintage_suitcase_%02d'%which if False else None); return e
def shaft(loc,tgt,e,dens=.05): return area(loc,tgt,e,.8,(.80,.90,1.0),name='Shaft',spread=60)
if __name__=='__main__':
    O=sys.argv[sys.argv.index('--')+1:]; out,W_,H_,SPP=O[0],int(O[1]),int(O[2]),int(O[3]); FR=[int(x) for x in O[4].split(',')]; SHOT=os.environ.get('SHOT','row'); EV=lambda k,d: type(d)(os.environ.get(k,d))
    bpy.ops.wm.read_factory_settings(use_empty=True); random.seed(5); M={}
    hall(); locker_bank(-3.6,18,4,start=0,M=M); world((.3,.4,.55),.05)
    if SHOT=='row':     # 11: low push along the row; two suitcases wait in the cold light
        s1=asset('vintage_suitcase',(.62,-.42,0),0); 
        far_window(6.6,M); spot((-2.6,-3.4,3.3),(.75,-.1,.55),EV('KEY',900.),26,.25,(.74,.87,1.0),.10,'Shaft'); area((4.2,-2.2,3.1),(2.2,0,1.0),EV('WARM',60.),.5,(1,.58,.26),name='Lamp'); area((-2.2,-2.6,2.6),(0,0,1),EV('FILL',6.),2,(.5,.7,1),name='Fill'); fog((-6,-4.1,0),(7.4,.5,3.5),.05,(.85,.92,1),.5)
        cam=[(1,(-1.75,-.72,.52),(.9,-.10,.78)),(91,(-1.15,-.74,.50),(1.3,-.12,.74))]
        camera(cam,38,2.2,[(1,(.1,-.05,.75)),(40,(.1,-.05,.75)),(80,(.75,-.42,.35)),(91,(.75,-.42,.35))],.004); setup(W_,H_,SPP,expo=EV('EXPO',.0)); render(out,FR)
