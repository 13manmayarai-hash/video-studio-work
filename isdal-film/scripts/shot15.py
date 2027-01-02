import sys; sys.path.insert(0,'/home/user/isdal/scripts')
from street import *; import her
O=sys.argv[sys.argv.index('--')+1:]; out,w,h,spp=O[0],int(O[1]),int(O[2]),int(O[3]); fr=[float(x) for x in O[4].split(',')]
E=lambda k,d: type(d)(os.environ.get(k,d))
root,sk,bo,wo=her.open_coat(); X=2.15; her.lift(her.COAT,E('CV',2.6))
lane(X,ytop=6,ybot=E('YB',-24.),seed=E('SEED',4),res=E('RES',.02))
wall_lamp(-1,X,-7.2,2.55,E('L1',260.)); wall_lamp(1,X,-14.5,2.55,E('L2',300.)); wall_lamp(-1,X,-21.5,2.55,E('L3',300.))
F0=E('F0',20.); hy=-.21-(F0/134)*6.33
world((.16,.24,.38),E('SKY',.28))
# haze glows from the far end; one cold light high behind her draws the rim
area((.3,E('YB',-24.)+1.5,4.6),(0,0,1.2),E('BACK',900.),3.0,(.55,.72,1.0)); area((1.2,-9.5,4.6),(0,-3,1.1),E('RIM',330.),1.0,(.62,.78,1.0))
area((-1.2,3.5,3.6),(0,-2,.6),E('FILL',14.),2.5,(.5,.65,1.0))
rl=[area((-1.7,hy-1.3,2.3),(0,hy-.3,1.1),E('RW',120.),.5,(1,.58,.25)),area((1.75,hy-1.1,2.7),(0,hy-.3,1.15),E('RC',160.),.6,(.5,.72,1.0)),area((E('KX',1.6),hy+1.6,2.6),(0,hy,1.1),E('KEY',40.),1.2,(.55,.72,1.0))]
only(rl,family(root))
for o in wo:
    if 'ribbon' in o.name:
        for m in o.data.materials:
            b=next(x for x in m.node_tree.nodes if x.type=='BSDF_PRINCIPLED'); i=b.inputs['Base Color']
            for l in list(i.links): m.node_tree.links.remove(l)
            i.default_value=(.018,.05,.15,1); b.inputs['Roughness'].default_value=.55
fog((-X-.5,-30,-.1),(X+.5,E('FY',-3.2),9),E('FOG',.045),(.75,.84,1.0),.55)
fog((-X-.5,E('FY',-3.2)+.01,-.1),(X+.5,3,9),E('FOGN',.012),(.75,.84,1.0),.4)
yb=free(1,hy-1.0,hy-5,1.15); asset('wine_barrel_01',(1.70,yb,.0),20); asset('wine_barrel_01',(1.72,yb-.82,0),200,.92); asset('wooden_crate_01',(1.68,yb-.02,.87),12,.8)
yc=free(-1,hy-2.2,hy-6,1.1); asset('metal_trash_can',(-1.72,yc,0),90,1.0,pick='metal_trash_can.0'); asset('wooden_bucket_02',(-1.72,yc-.8,0),40,.7)
cam=camera([(1,(E('CX',.42),hy+E('CD',3.4),E('CZ',.82)),(E('TX',.0),hy-1.0,E('TZ',.98))),(88,(E('CX',.42)-.08,hy+E('CD',3.4)-1.75,E('CZ',.82)+.03),(0,hy-2.9,E('TZ',.98)))],lens=E('LENS',45.),fstop=E('FS',1.8),focus=[(1,(0,hy,1.1)),(88,(0,hy-1.9,1.1))])
sc().frame_start=1; root.keyframe_insert('location',frame=1)
setup(w,h,spp,expo=E('EXPO',.3),blur=.5)
for o in wo:
    if 'bow' in o.name: o.scale=(1,1,1)
# slow motion: clip runs at 0.45 speed
sc().render.frame_map_old=100; sc().render.frame_map_new=100
def go(f):
    # film frame f -> clip frame
    return F0+(f-1)*.45
for f in fr:
    g=warp(f); c=go(g); co=cam; sc().frame_set(int(g),subframe=g-int(g)); L=co.location.copy(); R=co.rotation_euler.copy(); fd=co.data.dof.focus_distance
    ad=co.animation_data; act=ad.action; cd=co.data.animation_data; cact=cd.action; ad.action=None; cd.action=None
    co.location=L; co.rotation_euler=R; co.data.dof.focus_distance=fd
    sc().frame_set(int(c),subframe=c-int(c)); sc().render.filepath=out if len(fr)==1 else f'{out}{int(f):04d}.png'; bpy.ops.render.render(write_still=True); ad.action=act; cd.action=cact
