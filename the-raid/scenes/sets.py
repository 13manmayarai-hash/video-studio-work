"""The Raid sets: Opera House street (TBZ showroom front) and the showroom interior."""
from rlib import *
def T(name,asset,scale=1.0,**k): return ph.tex_mat(name,asset,scale,**k)
def ph_fit(asset,loc,height=None,width=None,rz=0.0,axis=0):
    e=ph.model(asset,(0,0,0)); bpy.context.view_layer.update(); lo,hi=ph.bbox(e); sz=hi-lo
    k=(height/sz.z) if height else (width/sz[axis] if width else 1.0)
    e.scale=(k,k,k); bpy.context.view_layer.update(); lo,hi=ph.bbox(e)
    off=Vector(((lo.x+hi.x)/2,(lo.y+hi.y)/2,lo.z))
    for c in e.children: c.matrix_world=Matrix.Translation(-off)@c.matrix_world
    e.location=loc; e.rotation_euler=(0,0,math.radians(rz)); bpy.context.view_layer.update(); return e

# street frame: showroom facade on y=0 facing -y; pavement y -4..0; road y -16..-4; far pavement and buildings beyond y=-16
def facade_artdeco(x0,x1,floors=4,fh=3.6,base='old_sandstone_02',tint=(1.0,0.93,0.82),name='deco'):
    W=x1-x0; H=floors*fh+1.6; cx=(x0+x1)/2
    st=T(name+'_st',base,2.2,tint=tint,value=0.95)
    sbox(name+'_core',(W,6,H-fh),(cx,3.0,fh+(H-fh)/2),st)
    sbox(name+'_coreG',(W,3,fh),(cx,4.5,fh/2),st)
    for sx in (x0+0.15,x1-0.15): sbox(name+'_sideG',(0.3,3,fh),(sx,1.5,fh/2),st)
    sbox(name+'_ceilG',(W,3,0.15),(cx,1.5,fh-0.1),mat(name+'_ceil',(0.85,0.82,0.75),0.8))
    dark=mat(name+'_win',(0.025,0.03,0.035),0.12)
    frame=mat(name+'_frm',(0.08,0.075,0.065),0.5,metal=0.3)
    nb=max(3,int(W/2.6)); bw=W/nb
    for f in range(1,floors):
        z=f*fh
        sbox(name+'_band%d'%f,(W+0.3,0.35,0.22),(cx,-0.12,z),st)   # string course
        for i in range(nb):
            xc=x0+bw*(i+0.5)
            sbox(name+'_w%d_%d'%(f,i),(bw*0.62,0.2,fh*0.58),(xc,-0.02,z+fh*0.5),dark)
            sbox(name+'_ws%d_%d'%(f,i),(bw*0.7,0.42,0.09),(xc,-0.18,z+fh*0.2),st)   # sill
            sbox(name+'_wh%d_%d'%(f,i),(bw*0.72,0.5,0.12),(xc,-0.22,z+fh*0.86),st)  # little sunshade (chajja)
            sbox(name+'_wm%d_%d'%(f,i),(0.05,0.06,fh*0.58),(xc,-0.12,z+fh*0.5),frame)
    for i in range(nb+1):   # vertical fins: the Art Deco look
        xp=x0+bw*i
        sbox(name+'_fin%d'%i,(0.34,0.55,H-fh+0.9),(xp,-0.18,fh+(H-fh+0.9)/2-0.2),st)
    # stepped parapet with a raised centre and fluting
    sbox(name+'_par',(W+0.4,0.6,0.9),(cx,-0.05,H+0.25),st)
    sbox(name+'_par2',(W*0.36,0.62,1.6),(cx,-0.06,H+1.1),st)
    sbox(name+'_par3',(W*0.18,0.64,1.0),(cx,-0.07,H+2.1),st)
    for k in range(-3,4):
        sbox(name+'_flute%d'%k,(0.09,0.12,1.3),(cx+k*0.42,-0.41,H+1.05),st)
    return H
A_GLOW=[6000]
A_SHOPGLOW=2500
def shopfront(x0,x1,fh=3.6,name='shop',interior_glow=True):
    cx=(x0+x1)/2; W=x1-x0
    brass=mat(name+'_brass',(0.55,0.4,0.16),0.28,metal=1.0)
    # shop window glass: clear see-through with a light reflection (full refractive glass rendered the lit
    # interior as a black, grainy wall in the street shots)
    gl=bpy.data.materials.new(name+'_gl'); nt=gl.node_tree; N=nt.nodes; N.remove(N['Principled BSDF'])
    _tr=N.new('ShaderNodeBsdfTransparent'); _gs=N.new('ShaderNodeBsdfGlossy'); _gs.inputs['Roughness'].default_value=0.04
    _fr=N.new('ShaderNodeFresnel'); _fr.inputs['IOR'].default_value=1.5; _mx=N.new('ShaderNodeMixShader')
    nt.links.new(_fr.outputs[0],_mx.inputs[0]); nt.links.new(_tr.outputs[0],_mx.inputs[1]); nt.links.new(_gs.outputs[0],_mx.inputs[2])
    nt.links.new(_mx.outputs[0],N['Material Output'].inputs['Surface'])
    marble=T(name+'_mb','marble_01',1.2,value=0.9)
    sbox(name+'_plinth',(W,0.5,0.45),(cx,-0.2,0.225),marble)
    # canopy over the shopfront
    can=T(name+'_can','concrete',2.0,tint=(0.95,0.92,0.86))
    sbox(name+'_canopy',(W+0.6,1.8,0.28),(cx,-0.9,fh+0.05),can)
    # sign board on the canopy face
    sg=mat(name+'_signbg',(0.05,0.03,0.025),0.4)
    sbox(name+'_sign',(W*0.8,0.08,0.75),(cx,-1.82,fh+0.62),sg)
    gold=mat(name+'_signtx',(0.8,0.58,0.2),0.25,metal=1.0)
    text3d('TRIBHOVANDAS BHIMJI ZAVERI',0.42,(cx,-1.87,fh+0.64),(math.radians(90),0,0),gold,extrude=0.03,name=name+'_signt')
    # display windows (left and right) and glass double doors in the middle
    door_w=2.4
    for side in (-1,1):
        a=cx+side*door_w/2; b=x0 if side<0 else x1; wx=(a+b)/2; ww=abs(b-a)-0.5
        sbox(name+'_disp%d'%side,(ww,0.04,fh-0.85),(wx,-0.05,0.45+(fh-0.85)/2),gl)
        sbox(name+'_dfrB%d'%side,(ww+0.1,0.12,0.08),(wx,-0.08,0.47),brass); sbox(name+'_dfrT%d'%side,(ww+0.1,0.12,0.08),(wx,-0.08,fh-0.42),brass)
        sbox(name+'_pil%d'%side,(0.45,0.5,fh),(a+side*0.22,-0.2,fh/2),marble)
    sbox(name+'_doorL',(door_w/2-0.05,0.03,2.5),(cx-door_w/4,-0.1,1.25+0.0),gl); sbox(name+'_doorR',(door_w/2-0.05,0.03,2.5),(cx+door_w/4,-0.1,1.25),gl)
    for x in (cx-door_w/2+0.02,cx,cx+door_w/2-0.02): sbox(name+'_dfr',(0.06,0.08,2.55),(x,-0.1,1.27),brass)
    for z in (0.05,2.52): sbox(name+'_dfh',(door_w,0.08,0.06),(cx,-0.1,z),brass)
    for x in (cx-0.18,cx+0.18): cyl(name+'_handle',0.018,0.6,(x,-0.2,1.15),brass)
    sbox(name+'_transom',(door_w,0.04,fh-2.6),(cx,-0.05,2.6+(fh-2.6)/2),gl)
    # what you see through the glass: warm lit showroom (simple)
    inn=mat(name+'_inner',(0.35,0.25,0.15),0.6)
    sbox(name+'_backwall',(W,0.1,fh),(cx,2.8,fh/2),T(name+'_teak','teak_veneer',1.0,value=1.0))
    for i in range(int(W/1.6)): sbox(name+'_shelf%d'%i,(1.2,0.3,1.6),(x0+0.8+i*1.6,2.6,1.9),mat(name+'_shelfm',(0.55,0.42,0.2),0.3,metal=0.6))
    sbox(name+'_floor_in',(W,3,0.02),(cx,1.4,0.46),T(name+'_mf','marble_tiles',1.0))
    if interior_glow:
        # warm showroom light inside, so the shop windows read as a lit jewellery shop, not a black wall (Rajiv)
        for i,xx in enumerate((cx-W/3,cx,cx+W/3)):
            l=bpy.data.lights.new(name+'_inL%d'%i,'AREA'); l.shape='RECTANGLE'; l.size=W/3-0.4; l.size_y=2.2; l.energy=A_SHOPGLOW; l.color=(1.0,0.82,0.6)
            lo=bpy.data.objects.new(name+'_inL%d'%i,l); link(lo); lo.location=(xx,1.4,fh-0.15)
        sbox(name+'_strip',(W-0.6,0.05,0.04),(cx,2.7,fh-0.4),mat(name+'_stripm',(0,0,0),1,emit=(1.0,0.85,0.6),estr=6.0))
    for i in range(int(W/2.2)):
        xc=x0+1.1+i*2.2
        sbox(name+'_cnt%d'%i,(1.6,0.6,0.95),(xc,1.6,0.47+0.47),inn)
        sbox(name+'_cntg%d'%i,(1.6,0.6,0.02),(xc,1.6,1.43),gl)
    if interior_glow:
        area(name+'_inglow',A_GLOW[0],W*0.8,(1.0,0.82,0.6),(cx,1.4,fh-0.1),(cx,1.4,0),size_y=2.2)
def plain_building(x0,x1,floors,asset,tint,name,depth=10,fh=3.3,y0=0.0,facing=-1,shutters=True):
    W=x1-x0; H=floors*fh; cx=(x0+x1)/2; yc=y0-facing*depth/2
    m=T(name+'_m',asset,2.5,tint=tint)
    sbox(name+'_core',(W,depth,H),(cx,yc,H/2),m)
    dark=mat(name+'_win',(0.03,0.03,0.032),0.2)
    shut=mat(name+'_shut',tuple(c*0.45 for c in tint),0.7)
    nb=max(2,int(W/3.0)); bw=W/nb
    for f in range(1,floors):
        z=f*fh
        for i in range(nb):
            xc=x0+bw*(i+0.5)
            sbox(name+'_w',(bw*0.5,0.12,fh*0.55),(xc,y0+facing*0.02,z+fh*0.48),dark if (i+f)%3 else shut)
            sbox(name+'_bal',(bw*0.7,0.9,0.1),(xc,y0+facing*0.45,z+0.05),m)   # balcony slab
            sbox(name+'_rail',(bw*0.7,0.04,0.8),(xc,y0+facing*0.88,z+0.45),mat(name+'_rl',(0.06,0.06,0.06),0.5,metal=0.6))
        sbox(name+'_band',(W,0.2,0.15),(cx,y0+facing*0.05,z-0.05),m)
    if shutters:
        sh=T(name+'_rs','metal_plate',1.0,tint=(0.6,0.62,0.6))
        for i in range(nb): sbox(name+'_gs',(bw*0.8,0.06,2.6),(x0+bw*(i+0.5),y0+facing*0.03,1.3),sh)
    return H
def street(cam_far=True):
    # ground
    asp=T('asphalt','asphalt_02',3.0,value=0.8,rough_mul=1.8)
    sbox('road',(260,40,0.2),(0,-10,-0.1),asp)
    pav=T('pav','checkered_pavement_tiles',1.4,value=0.9,tint=(0.95,0.9,0.82))
    sbox('pavN',(260,4,0.18),(0,-2,0.09),pav); sbox('pavS',(260,4,0.18),(0,-18,0.09),pav)
    kerb=T('kerb','concrete',1.0,tint=(0.8,0.8,0.78))
    sbox('kerbN',(260,0.25,0.2),(0,-4.0,0.1),kerb); sbox('kerbS',(260,0.25,0.2),(0,-16.0,0.1),kerb)
    # faded road paint
    pm=mat('paint',(0.75,0.72,0.6),0.8)
    for i in range(-30,31): sbox('lane',(2.0,0.14,0.012),(i*5.0,-10,0.006),pm)
    # north side: showroom building in the middle, neighbours either side
    facade_artdeco(-11,11,floors=4,name='tbz'); shopfront(-11,11,name='tbz')
    plain_building(-34,-11.3,5,'plastered_stone_wall',(0.85,0.8,0.7),'nbW')
    plain_building(11.3,32,4,'beige_wall_001',(0.95,0.88,0.78),'nbE')
    plain_building(-70,-34.3,4,'clay_plaster',(0.9,0.84,0.76),'nbW2')
    plain_building(32.3,70,6,'concrete_tile_facade',(0.85,0.85,0.82),'nbE2')
    # south side across the road (faces +y)
    plain_building(-60,-20,4,'beige_wall_002',(0.9,0.85,0.75),'sb1',y0=-20,facing=1)
    plain_building(-19.7,6,5,'plastered_stone_wall',(0.8,0.78,0.72),'sb2',y0=-20,facing=1)
    plain_building(6.3,40,4,'clay_plaster',(0.92,0.86,0.78),'sb3',y0=-20,facing=1)
    plain_building(40.3,80,3,'beige_wall_001',(0.9,0.85,0.8),'sb4',y0=-20,facing=1)
    # street furniture
    for x in (-40,-24,20,44): ph_fit('street_lamp_01',(x,-3.6,0.18),height=7.0,rz=180)
    for x in (-42,-18,30): ph_fit('modular_electricity_poles',(x,-16.5,0.18),height=8.5) if False else None
    for x,a in ((-26,'island_tree_02'),(24,'island_tree_01'),(-52,'island_tree_03')): ph_fit(a,(x,-3.3,0.18),height=7.5)
    ph_fit('utility_box_01',(14,-0.6,0.18),height=1.3,rz=180)
    ph_fit('metal_trash_can',(16,-0.6,0.18),height=0.9)
def taj_sky(): ph.hdri_world('kloofendal_43d_clear_puresky',0.9,rot_z=40)

# ---------------- showroom interior: x -10..10, y 0..16 (front glass at y=0), floor z=0
SR=dict(x0=-10,x1=10,y0=0,y1=16,h=3.6)
def counter(name,loc,L,rz=0,trays=True,cut=False):
    """glass-topped jewellery counter: teak base, glass case, red velvet trays with gold"""
    x,y=loc; r=math.radians(rz)
    base=bpy.data.materials.get('cnt_teak') or T('cnt_teak','dark_wood',0.8,value=0.9)
    vel=bpy.data.materials.get('velvet') or T('velvet','crepe_satin',0.4,tint=(0.42,0.04,0.06),value=0.55)
    gl=bpy.data.materials.get('cnt_glass') or glass_mat('cnt_glass',(0.95,0.97,0.96),0.0)
    brass=bpy.data.materials.get('cnt_brass') or mat('cnt_brass',(0.6,0.43,0.17),0.25,metal=1.0)
    par=bpy.data.objects.new(name,None); link(par); par.location=(x,y,0); par.rotation_euler=(0,0,r)
    def ch(o): o.parent=par; return o
    ch(sbox(name+'_b',(L,0.7,0.92),(0,0,0.46),base,bevel=0.02))
    ch(sbox(name+'_kick',(L-0.06,0.64,0.08),(0,0,0.04),mat('kick',(0.02,0.02,0.02),0.4)))
    ch(sbox(name+'_vel',(L-0.08,0.62,0.02),(0,0,0.93),vel))
    ch(sbox(name+'_gt',(L,0.7,0.012),(0,0,1.22),gl))
    for sx in (-1,1): ch(sbox(name+'_gs',(0.012,0.7,0.29),(sx*L/2,0,1.075),gl))
    ch(sbox(name+'_gf',(L,0.012,0.29),(0,-0.35,1.075),gl)); ch(sbox(name+'_gk',(L,0.012,0.29),(0,0.35,1.075),gl))
    for sx in (-1,1):
        for sy in (-1,1): ch(sbox(name+'_post',(0.025,0.025,0.3),(sx*L/2,sy*0.35,1.075),brass))
    ch(sbox(name+'_rim',(L+0.04,0.74,0.03),(0,0,0.915),brass))
    if trays:
        n=max(1,int(L/0.55))
        for i in range(n):
            xx=-L/2+0.3+i*(L-0.6)/max(1,n-1) if n>1 else 0
            t=ch(sbox(name+'_tr%d'%i,(0.42,0.32,0.03),(xx,-0.05,0.955),vel,bevel=0.01))
            k='necklace_gold' if i%2==0 else 'necklace_bangle_01'
            e=sf_model(k,(0,0,0),length=0.3 if k=='necklace_gold' else 0.26)
            # the models stand upright: lay each necklace flat on its velvet tray
            e.rotation_euler=(math.radians(90),0,math.radians(random.uniform(-10,10))); bpy.context.view_layer.update()
            lo_,hi_=bbox_objs([o for o in e.children_recursive if o.type=='MESH']); e.location.z-=lo_.z; bpy.context.view_layer.update()
            e.parent=par; e.location=(xx,-0.05,0.972)
    # a strip light inside the case makes the gold glow
    l=bpy.data.lights.new(name+'_cl','AREA'); l.shape='RECTANGLE'; l.size=L-0.1; l.size_y=0.1; l.energy=40*L; l.color=(1.0,0.86,0.62)
    lo=bpy.data.objects.new(name+'_cl',l); link(lo); lo.parent=par; lo.location=(0,0.25,1.2); lo.rotation_euler=(math.radians(-20),0,0)
    return par
def showroom(cut=False, wall_h=None, lights=True):
    x0,x1,y0,y1,h=SR['x0'],SR['x1'],SR['y0'],SR['y1'],SR['h']
    W=x1-x0; D=y1-y0; cx=(x0+x1)/2; cy=(y0+y1)/2
    wh=wall_h or h
    sbox('sr_floor',(W+0.6,D+0.6,0.1),(cx,cy,-0.05),T('sr_floor','terrazzo_tiles',1.6,value=0.9))
    sbox('sr_inlay',(W-4,D-6,0.004),(cx,cy+0.5,0.002),T('sr_inlay','marble_01',1.4,value=0.85,tint=(1.0,0.95,0.88)))
    panel=T('sr_panel','teak_veneer',1.0,value=0.85)
    for (sx,sy,lx,ly) in ((cx,y1,W,0.25),(x0,cy,0.25,D),(x1,cy,0.25,D)):
        sbox('sr_wall',(lx,ly,wh),(sx,sy,wh/2),panel)
    # mirrors and brass display shelves on the back wall
    mir=mat('sr_mirror',(0.9,0.9,0.9),0.02,metal=1.0); brass=mat('sr_brass',(0.6,0.43,0.17),0.25,metal=1.0)
    for i in range(6):
        xx=x0+1.9+i*3.25
        sbox('sr_mir',(1.6,0.02,1.3),(xx,y1-0.14,2.0),mir); sbox('sr_mirf',(1.72,0.03,1.42),(xx,y1-0.13,2.0),brass)
    # front wall: glass shopfront with the doors in the middle
    gl=glass_mat('sr_front',(0.9,0.94,0.92),0.02)
    for sx in (-1,1):
        sbox('sr_fg',(W/2-1.3,0.04,wh-0.4),(cx+sx*(W/4+0.65),y0,0.2+(wh-0.4)/2),gl)
        sbox('sr_fgb',(W/2-1.3,0.25,0.45),(cx+sx*(W/4+0.65),y0,0.225),T('sr_plinth','marble_01',1.0))
    # counters: two long side runs, a back run, two islands
    C=[]
    C.append(counter('cnt_L',(x0+1.4,cy+0.5),11.0,rz=90))
    C.append(counter('cnt_R',(x1-1.4,cy+0.5),11.0,rz=-90))
    C.append(counter('cnt_B',(cx,y1-1.6),12.0,rz=180))
    C.append(counter('cnt_I1',(cx-2.6,cy-0.3),4.2,rz=0)); C.append(counter('cnt_I2',(cx+2.6,cy-0.3),4.2,rz=0))
    if not cut:
        sbox('sr_ceil',(W,D,0.2),(cx,cy,h+0.1),mat('sr_ceilm',(0.88,0.86,0.82),0.8))
    if lights:
        for (xx,yy) in ((cx-4,cy-2),(cx+4,cy-2),(cx,cy+3.5)):
            ch=ph_fit('Chandelier_02',(xx,yy,h-1.3),height=1.2)
            point('chand',A_INT[0],(1.0,0.8,0.55),(xx,yy,h-0.9),r=0.3)
        for yy in (3,7,11):
            for xx in (cx-6,cx,cx+6):
                if not cut: sbox('tube',(1.25,0.1,0.04),(xx,yy,h-0.03),mat('tube',(1,1,1),1,emit=(0.85,0.95,1.0),estr=8))
                area('fluo',A_INT[1],1.2,(0.82,0.93,1.0),(xx,yy,h-0.06),(xx,yy,0),size_y=0.15)
    return C
A_INT=[150,220]
