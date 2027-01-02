# Shot 1 as a film: the approved opening scene (the .blend is kept in parts under 100 MB) with the thin tag. python shot01_film.py -- OUT W H SPP 1,2,3
import sys; sys.path.insert(0,'/home/user/isdal/scripts')
import bpy,math,os,glob,shutil
from mathutils import Vector
R_='/home/user/isdal/shot01'; B_='/tmp/shot01_open_walk.blend'
if not os.path.exists(B_):
    with open(B_+'.part','wb') as q_:
        for p_ in sorted(glob.glob(R_+'/open_walk.blend.*')): shutil.copyfileobj(open(p_,'rb'),q_)
    os.replace(B_+'.part',B_)
bpy.ops.wm.open_mainfile(filepath=B_)
from kit import *
import tagprop
A_=sys.argv[sys.argv.index('--')+1:]; out,W,H,SPP=A_[0],int(A_[1]),int(A_[2]),int(A_[3]); FR=[int(x) for x in A_[4].split(',')]; O=bpy.data.objects; ph,pt=O['pivot_hole'],O['pivot_top']; sc=bpy.context.scene; old=[o for o in O if o.parent in (ph,pt) and o.type=='MESH']; print('replaced',[o.name for o in old]); yaw=math.radians(-12)
sc.frame_set(1); tie=pt.matrix_world.translation-ph.matrix_world.translation; print('tie',tie); t=Vector((tie.x*math.cos(-yaw)-tie.y*math.sin(-yaw),tie.x*math.sin(-yaw)+tie.y*math.cos(-yaw),tie.z))
piv=tagprop.rig('hang_date',1.,parent=ph,tie=tuple(t)); piv.rotation_euler=(0,0,yaw); [bpy.data.objects.remove(o,do_unlink=True) for o in old]
# the trail under the back light was burnt out between the father's legs: the ground gets a third of that lamp, fog and figures keep all of it
SL=O['SL']; gr=[o for o in O if o.type=='MESH' and o.data.polygons and max(o.dimensions.x,o.dimensions.y)>6]; print('ground',[o.name for o in gr]); S2=SL.copy(); S2.data=SL.data.copy(); S2.data.energy*=.13; sc.collection.objects.link(S2)
c1=bpy.data.collections.new('not ground'); c2=bpy.data.collections.new('ground only'); [c1.objects.link(o) for o in gr]; [c2.objects.link(o) for o in gr]; SL.light_linking.receiver_collection=c1; S2.light_linking.receiver_collection=c2
for co in c1.collection_objects: co.light_linking.link_state='EXCLUDE'
r=sc.render; r.resolution_x,r.resolution_y,r.resolution_percentage=W,H,100; sc.cycles.samples=SPP; sc.cycles.use_denoising=True; sc.cycles.adaptive_threshold=float(os.environ.get('NOISE',.03)); r.image_settings.file_format='PNG'; r.use_persistent_data=True; gpu() or setattr(sc.cycles,'device','CPU')
for f in FR:
    a_,b_=int(os.environ.get('SPAN',0)),int(os.environ.get('NEW',0)); g=f if a_<2 or b_<2 or a_==b_ else 1+(f-1)*(a_-1)/(b_-1)
    sc.frame_set(int(g),subframe=g-int(g)); r.filepath=out if len(FR)==1 else f'{out}{f:04d}.png'; bpy.ops.render.render(write_still=True); print('RENDERED',r.filepath,flush=True)
