# Mixamo FBX (no skin) -> joint world positions per frame (npz), for mocap.Clip
import bpy, sys, numpy as np, os
src, dst = sys.argv[sys.argv.index('--')+1:][:2]
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=src, automatic_bone_orientation=False)
arm=[o for o in bpy.data.objects if o.type=='ARMATURE'][0]
act=arm.animation_data.action; f0,f1=[int(x) for x in act.frame_range]
sc=bpy.context.scene; fps=sc.render.fps/sc.render.fps_base
names=[b.name for b in arm.pose.bones]
P=[]; T=[]
for f in range(f0,f1+1):
    sc.frame_set(f); M=arm.matrix_world
    P.append([tuple(M@b.head) for b in arm.pose.bones]); T.append([tuple(M@b.tail) for b in arm.pose.bones])
np.savez_compressed(dst, names=np.array(names), head=np.array(P), tail=np.array(T), fps=fps)
print('OK', os.path.basename(src), 'frames', f1-f0+1, 'fps', fps, 'bones', len(names), names[:8])
