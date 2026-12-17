# Dec 17: capture Singh's code-built head from set directions (orthographic), so the reference photos can be
# warped onto it; also writes every skin/hair vertex's posed position and normal for the projection.
import sys; sys.path.insert(0,'/home/user/raid/scenes')
from sets import *
import numpy as np, json
A=args(); OUT=A.get('out','/home/user/face/rend')
s=reset()
import rlib as R
a=R.person('singh','safari',top=(0.62,0.52,0.36),bottom=(0.62,0.52,0.36),face='real',tone=(0.13,0.065,0.035),hair='short02')
R.place(a,(0,0,0),0,FG.ARMS_DOWN); bpy.context.view_layer.update()
world((1,1,1),1.0)
s.cycles.samples=24; s.render.resolution_x=s.render.resolution_y=640; s.render.resolution_percentage=100
s.view_settings.look='None'
C=Vector(A.get('centre',(0,-0.03,1.665))); OS=A.get('os',0.36)
cam=bpy.data.cameras.new('fc'); cam.type='ORTHO'; cam.ortho_scale=OS; co=bpy.data.objects.new('fc',cam); link(co); s.camera=co
cams={}
for nm,az in (('f',0),('l45',45),('r45',-45),('l90',90),('r90',-90),('b',180)):
    r=math.radians(az); d=Vector((math.sin(r),-math.cos(r),0))     # from the head toward the camera (az 0 = his front, -Y)
    co.location=C+d*2.0; aim(co,tuple(C)); bpy.context.view_layer.update()
    s.render.filepath=os.path.join(OUT,'r_%s.png'%nm); bpy.ops.render.render(write_still=True)
    cams[nm]=dict(loc=list(co.location),mat=[list(r_) for r_ in co.matrix_world.to_3x3()],os=OS,res=640,az=az)
json.dump(cams,open(os.path.join(OUT,'cams.json'),'w'))
# posed vertex positions and normals (subdivision off so the vertex order matches the mesh)
for o in bpy.data.objects:
    for m_ in getattr(o,'modifiers',[]):
        if m_.type=='SUBSURF': m_.show_viewport=False
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
for n in ('singh','singh_short02'):
    o=bpy.data.objects[n]; e=o.evaluated_get(dg); me=e.to_mesh()
    M=o.matrix_world; N3=M.to_3x3().inverted().transposed()
    P=np.array([tuple(M@v.co) for v in me.vertices]); Nn=np.array([tuple((N3@v.normal).normalized()) for v in me.vertices])
    print('verts',n,len(me.vertices),len(o.data.vertices))
    np.savez(os.path.join(OUT,'v_%s.npz'%n),P=P,N=Nn); e.to_mesh_clear()
print('DONE')
