# Dark 3D map of the subcontinent; pin drops on New Delhi; camera pushes in.
import bpy, bmesh, math, sys, os
sys.path.insert(0, os.path.dirname(__file__))
from common import *
import shapefile
from shapely.geometry import shape, box, Polygon, MultiPolygon
from shapely.ops import unary_union
A=args(); OUT=A.get('out','/home/user/call/frames/map'); F0=A.get('f0',0); F1=A.get('f1',127); STEP=A.get('step',1)
SPP=A.get('spp',24); RES=A.get('res',1.0)
NE='/home/user/ne'
C_LON,C_LAT=80.0,22.0; KX=math.cos(math.radians(24))
def P(lon,lat): return ((lon-C_LON)*KX, lat-C_LAT)
s=reset(); s.cycles.samples=SPP
s.render.resolution_percentage=int(RES*100)
STYLE=A.get('style','red'); LIGHT=(STYLE=='light'); RED=(STYLE=='red')
world((0.82,0.86,0.92),0.9) if LIGHT else (world((0.5,0.5,0.52),0.35) if RED else world((0.002,0.004,0.008),1.0))
BOX=box(35,-8,130,52)
def to_mesh(name, geom, top, matl, uvimg=True):
    bm=bmesh.new()
    polys=[geom] if geom.geom_type=='Polygon' else list(geom.geoms)
    for pg in polys:
        pg=pg.simplify(0.015)
        if pg.is_empty or pg.area<0.002: continue
        # triangulate with holes via bmesh: build edges then triangle_fill
        rings=[pg.exterior]+list(pg.interiors)
        edges=[]
        for r in rings:
            cs=list(r.coords)[:-1]
            if len(cs)<3: continue
            vs=[bm.verts.new((*P(*c),top)) for c in cs]
            for i in range(len(vs)): edges.append(bm.edges.new((vs[i],vs[(i+1)%len(vs)])))
        res=bmesh.ops.triangle_fill(bm, use_beauty=True, use_dissolve=False, edges=edges)
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-5)
    # extrude down to sea level
    faces=[f for f in bm.faces]
    ex=bmesh.ops.extrude_face_region(bm, geom=faces)
    vv=[v for v in ex['geom'] if isinstance(v,bmesh.types.BMVert)]
    for v in vv: v.co.z=-0.05
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    me=bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
    uv=me.uv_layers.new()
    for l in me.loops:
        co=me.vertices[l.vertex_index].co
        lon=co.x/KX+C_LON; lat=co.y+C_LAT
        uv.data[l.index].uv=((lon+180)/360,(lat+90)/180)
    o=bpy.data.objects.new(name,me); s.collection.objects.link(o); o.data.materials.append(matl)
    for p in me.polygons: p.use_smooth=False
    return o
# land material with relief
def land_mat(name, base, bumpstr, tint=1.0):
    m=bpy.data.materials.new(name); m.use_nodes=True; nt=m.node_tree; N=nt.nodes; L=nt.links
    b=N['Principled BSDF']; b.inputs['Roughness'].default_value=0.62
    img=N.new('ShaderNodeTexImage'); img.image=bpy.data.images.load(NE+'/sr50/SR_50M.tif'); img.image.colorspace_settings.name='Non-Color'
    img.interpolation='Cubic'
    mr=N.new('ShaderNodeMapRange'); mr.inputs[1].default_value=0.55; mr.inputs[2].default_value=1.0; mr.inputs[3].default_value=0.6; mr.inputs[4].default_value=1.25
    L.new(img.outputs[0],mr.inputs[0])
    rgb=N.new('ShaderNodeRGB'); rgb.outputs[0].default_value=(*base,1)
    mul=N.new('ShaderNodeMix'); mul.data_type='RGBA'; mul.blend_type='MULTIPLY'; mul.inputs[0].default_value=1
    L.new(rgb.outputs[0],mul.inputs[6]); L.new(mr.outputs[0],mul.inputs[7])
    L.new(mul.outputs[2],b.inputs['Base Color'])
    bump=N.new('ShaderNodeBump'); bump.inputs['Strength'].default_value=bumpstr; bump.inputs['Distance'].default_value=0.02
    L.new(img.outputs[0],bump.inputs['Height']); L.new(bump.outputs[0],b.inputs['Normal'])
    return m
M_IND=land_mat('ind',(0.84,0.6,0.38) if LIGHT else ((0.3,0.014,0.012) if RED else (0.11,0.1,0.088)),1.6 if LIGHT else (3.2 if RED else 2.2))
M_OTH=land_mat('oth',(0.86,0.83,0.75) if LIGHT else ((0.2,0.2,0.2) if RED else (0.028,0.03,0.034)),1.2 if LIGHT else (3.4 if RED else 1.6))
r=shapefile.Reader(NE+'/ne_10m_admin_0_countries_ind/ne_10m_admin_0_countries_ind.shp')
flds=[f[0] for f in r.fields[1:]]
geoms={}
for sr in r.iterShapeRecords():
    rec=dict(zip(flds,sr.record)); g=shape(sr.shape.__geo_interface__)
    if not g.is_valid: g=g.buffer(0)
    g=g.intersection(BOX)
    if g.is_empty: continue
    geoms[rec['ADM0_A3']]=g
india=geoms.pop('IND')
to_mesh('India',india,0.10,M_IND)
others=unary_union(list(geoms.values()))
to_mesh('Others',others,0.04,M_OTH)
# sea
bpy.ops.mesh.primitive_plane_add(size=200,location=(0,0,0))
sea=bpy.context.object; sea.data.materials.append(mat('sea',(0.46,0.6,0.66) if LIGHT else ((0.008,0.008,0.009) if RED else (0.004,0.009,0.014)),0.45 if LIGHT else (0.6 if RED else 0.18)))
# border glow lines (curves)
def curve(name, coords_list, z, width, col, strength):
    cu=bpy.data.curves.new(name,'CURVE'); cu.dimensions='3D'; cu.bevel_depth=width; cu.bevel_resolution=0
    for cs in coords_list:
        sp=cu.splines.new('POLY'); sp.points.add(len(cs)-1)
        for i,c in enumerate(cs): sp.points[i].co=(*P(*c),z,1)
    o=bpy.data.objects.new(name,cu); s.collection.objects.link(o)
    m=mat(name+'m',col,0.8) if (LIGHT or (RED and strength<=0)) else mat(name+'m',(0,0,0),1.0,emit=col,estr=strength); o.data.materials.append(m)
    o.visible_shadow=False
    return o
def rings(g):
    out=[]
    for pg in ([g] if g.geom_type=='Polygon' else g.geoms):
        pg=pg.simplify(0.01)
        if pg.area<0.01: continue
        out.append(list(pg.exterior.coords))
    return out
curve('IndBorder',rings(india),0.106,0.017 if LIGHT else (0.016 if RED else 0.012),(0.22,0.11,0.05) if LIGHT else ((1.0,0.97,0.95) if RED else (1.0,0.78,0.5)),14.0 if RED else 2.2)
curve('OthBorder',rings(others),0.043,0.006 if not LIGHT else 0.005,(0.45,0.44,0.42) if LIGHT else ((0.02,0.02,0.02) if RED else (0.5,0.6,0.7)),0 if RED else 0.5)
# rivers
rr=shapefile.Reader(NE+'/ne_10m_rivers_lake_centerlines/ne_10m_rivers_lake_centerlines.shp')
rl=[]
for sr in rr.iterShapeRecords():
    g=shape(sr.shape.__geo_interface__).intersection(BOX)
    if g.is_empty: continue
    sc=dict(zip([f[0] for f in rr.fields[1:]],sr.record)).get('scalerank',9)
    if sc>6: continue
    for ln in ([g] if g.geom_type=='LineString' else getattr(g,'geoms',[])):
        if ln.geom_type=='LineString': rl.append(list(ln.simplify(0.01).coords))
for rv in rl:
    pass
cv=curve('Rivers',rl,0.101 if RED else 0.108,0.005 if not LIGHT else 0.0075,(0.18,0.42,0.72) if LIGHT else ((0.12,0.01,0.01) if RED else (0.25,0.55,0.7)),0 if RED else 0.9)
# city lights
pr=shapefile.Reader(NE+'/ne_10m_populated_places_simple/ne_10m_populated_places_simple.shp')
pf=[f[0] for f in pr.fields[1:]]
mc=mat('city',(0.12,0.1,0.09),0.6) if LIGHT else mat('city',(0,0,0),1,emit=(1,0.9,0.8),estr=4) if RED else mat('city',(0,0,0),1,emit=(1.0,0.62,0.3),estr=9)
for rec in pr.records():
    d=dict(zip(pf,rec))
    if not RED and 60<d['longitude']<100 and 5<d['latitude']<38 and d['pop_max']>700000 and math.hypot(d['longitude']-77.21,d['latitude']-28.61)>0.6:
        x,y=P(d['longitude'],d['latitude'])
        bpy.ops.mesh.primitive_cylinder_add(radius=0.022,depth=0.004,vertices=10,location=(x,y,0.102))
        o=bpy.context.object; o.data.materials.append(mc); o.visible_shadow=False
# Delhi pin
DX,DY=P(77.209,28.614)
pin=bpy.data.objects.new('Pin',None); s.collection.objects.link(pin)
bpy.ops.mesh.primitive_cylinder_add(radius=0.006,depth=0.32,location=(0,0,0.16)); n=bpy.context.object; n.parent=pin
bpy.ops.mesh.primitive_uv_sphere_add(radius=0.035,location=(0,0,0.33)); h=bpy.context.object; h.parent=pin
mp=mat('pin',(0.62,0.05,0.04),0.25) if LIGHT else mat('pin',(0.95,0.95,0.95),0.25,emit=(1,1,1),estr=2.5) if RED else mat('pin',(0.9,0.88,0.84),0.25,emit=(1,0.95,0.85),estr=1.5); n.data.materials.append(mp); h.data.materials.append(mp); n.visible_shadow=False; h.visible_shadow=False
lp=bpy.data.lights.new('pinL','POINT'); lp.energy=0.0 if LIGHT else (1.2 if RED else 0.6); lp.color=(1,0.85,0.65); lp.shadow_soft_size=0.05
lo=bpy.data.objects.new('pinL',lp); s.collection.objects.link(lo); lo.parent=pin; lo.location=(0,0,0.12)
bpy.ops.mesh.primitive_torus_add(major_radius=1,minor_radius=0.02,location=(DX,DY,0.105)); ring=bpy.context.object
mr_=mat('ring',(0,0,0),1,emit=(0.85,0.12,0.06) if LIGHT else ((1,1,1) if RED else (1,0.85,0.6)),estr=4); ring.data.materials.append(mr_)
ring.visible_shadow=False
fnt=bpy.data.fonts.load('/home/user/fonts/Oswald.ttf')
tc=bpy.data.curves.new('lbl','FONT'); tc.body='NEW DELHI'; tc.font=fnt; tc.size=A.get('lbl',0.17); tc.space_character=1.25
tc.align_x='CENTER'; tl=bpy.data.objects.new('lbl',tc); s.collection.objects.link(tl); tl.location=(DX,DY-0.2,0.102)
ml=mat('lblm',(0.08,0.06,0.05),0.6,emit=(1,0.97,0.94) if RED else (0.08,0.06,0.05),estr=1.5 if RED else 0.0); tc.materials.append(ml); tl.visible_shadow=False
# lights
sun=bpy.data.lights.new('sun','SUN'); sun.energy=3.6 if LIGHT else (3.0 if RED else 2.2); sun.color=(1,1,1) if RED else (1,0.82,0.62); sun.angle=math.radians(3)
so=bpy.data.objects.new('sun',sun); s.collection.objects.link(so); so.rotation_euler=(math.radians(72),0,math.radians(-120))
fill=bpy.data.lights.new('fill','SUN'); fill.energy=0.25; fill.color=(0.5,0.65,1.0)
fo=bpy.data.objects.new('fill',fill); s.collection.objects.link(fo); fo.rotation_euler=(math.radians(40),0,math.radians(60))
cam=camera((0,-14,26),(0,3,0),lens=35,fstop=2.8,focus=20)
from mathutils import Vector
N=128
start_loc=Vector((0.3,-9,47)); start_tgt=Vector((0,1.8,0))
end_tgt=Vector((DX,DY,0.26)); end_loc=end_tgt+Vector((0.55,-1.55,0.75))
os.makedirs(OUT,exist_ok=True)
for f in range(F0,F1,STEP):
    t=f/(N-1)
    # camera: slow push for most, accelerating at end
    u=ease(t)**1.35
    loc=start_loc.lerp(end_loc,u); tgt=start_tgt.lerp(end_tgt,ease(min(1,t*1.15)))
    cam.location=loc; aim(cam,tgt)
    cam.data.dof.focus_distance=(tgt-loc).length
    cam.data.lens=27+9*u
    cam.data.dof.aperture_fstop=11-9.2*u
    # pin drop 0.7s..1.3s
    td=(f/24-0.7)/0.55
    zdrop=8*(1-ease_out(min(1,max(0,td)))) if td<1 else 0
    bounce=0.12*math.sin(min(1,max(0,(f/24-1.25)/0.35))*math.pi) if f/24>1.25 else 0
    pin.location=(DX,DY,0.1+zdrop+bounce) if td>0 else (DX,DY,40)
    tr=(f/24-1.25)/1.6
    if 0<tr<1:
        sc=0.05+1.2*ease_out(tr); ring.scale=(sc,sc,1); mr_.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=5*(1-tr)
    else:
        ring.scale=(0.001,0.001,1)
    tl.hide_render = (f/24 < 1.6)
    ml.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value=(4.0 if RED else 2.5)*ease((f/24-1.6)/0.8)
    # keep NEW DELHI the same size on screen through the zoom (big from the first sight of it)
    _d=(loc-tl.location).length/cam.data.lens; _de=(end_loc-tl.location).length/36.0
    import numpy as _np; _k=float(_np.interp(f,[38,65,100,127],A.get('kk',[14,10.5,2.8,1.2]))); tl.scale=(_k,_k,_k); tl.location=(DX,DY-0.2*_k,0.102)
    s.render.filepath=f'{OUT}/{f:04d}.png'
    bpy.ops.render.render(write_still=True)
    print('frame',f,flush=True)
