import sys; sys.path.insert(0,'/home/user/isdal')
import bpy, math
from mathutils import Vector
bpy.ops.wm.read_factory_settings(use_empty=True)
import mannequin as M
sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=24; sc.cycles.use_denoising=True
sc.render.resolution_x, sc.render.resolution_y = 960, 540
sc.view_settings.view_transform='AgX'
w=bpy.data.worlds.new('w'); sc.world=w; w.node_tree.nodes['Background'].inputs[0].default_value=(0.5,0.55,0.6,1)
a=M.build('dad',{'jacket':(0.12,0.16,0.10),'trousers':(0.18,0.18,0.2),'boots':(0.1,0.06,0.04),'cap':(0.25,0.08,0.06)})
M.pose(a,{'thigh.L':('aim',(0.04,0,-1)),'thigh.R':('aim',(-0.04,0,-1)),'shin.L':('aim',(0.0,0.03,-1)),'shin.R':('aim',(0.0,0.03,-1)),'uarm.L':('aim',(0.15,0.02,-1)),'farm.L':('aim',(0.05,-0.25,-1)),
          'uarm.R':('aim',(-0.15,0.02,-1)),'farm.R':('aim',(-0.05,-0.25,-1))})
b=M.build('girl',{'jacket':(0.6,0.05,0.04),'trousers':(0.1,0.12,0.2),'boots':(0.1,0.06,0.04),'cap':(0.9,0.75,0.2)},scale=0.72,head_scale=1.2)
b.location=(0.7,0,0)
M.pose(b,{'thigh.L':('aim',(0.04,0,-1)),'thigh.R':('aim',(-0.04,0,-1)),'shin.L':('aim',(0.0,0.03,-1)),'shin.R':('aim',(0.0,0.03,-1)),'uarm.L':('aim',(0.15,0.02,-1)),'farm.L':('aim',(0.05,-0.25,-1)),'uarm.R':('aim',(-0.15,0.02,-1)),'farm.R':('aim',(-0.05,-0.25,-1))})
bpy.ops.mesh.primitive_plane_add(size=20,location=(0,0,-0.818))
L=bpy.data.lights.new('s','SUN'); L.energy=3; o=bpy.data.objects.new('s',L); sc.collection.objects.link(o); o.rotation_euler=(0.8,0.2,0.6)
cd=bpy.data.cameras.new('c'); cd.lens=50; c=bpy.data.objects.new('c',cd); sc.collection.objects.link(c); sc.camera=c
c.location=Vector((1.6,-4.2,0.3)); c.rotation_euler=(Vector((0.35,0,-0.05))-c.location).to_track_quat('-Z','Y').to_euler()
sc.render.filepath='/home/user/isdal/fig6.png'; bpy.ops.render.render(write_still=True)
