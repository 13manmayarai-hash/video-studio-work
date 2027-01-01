# plain grey pictures of one posed person from several sides, to check limbs
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from cast import *
def views(objs,c,out,angs=(0,40,90,180,-60),r=1.75,z=.12,W=420,H=520,lens=50,spp=10,name=''):
    import cv2,numpy as np
    s=sc(); s.render.engine='CYCLES'; s.cycles.samples=spp; s.cycles.use_denoising=True; s.render.resolution_x,s.render.resolution_y=W,H; s.render.resolution_percentage=100; s.view_settings.view_transform='Standard'; w=bpy.data.worlds.new('clay'); w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.55,.58,.62,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55; s.world=w
    vis=[(o,o.hide_render) for o in s.objects]
    for o in s.objects: o.hide_render=o not in objs or o.hide_render
    cam=bpy.data.objects.new('Clay',bpy.data.cameras.new('Clay')); link(cam); cam.data.lens=lens; old=s.camera; s.camera=cam; L=[]; c=Vector(c); s.render.image_settings.file_format='PNG'; T=[]
    for a in angs:
        d=Vector((math.sin(math.radians(a)),-math.cos(math.radians(a)),0)); cam.location=c+d*r+Vector((0,0,z)); cam.rotation_euler=(c-cam.location).to_track_quat('-Z','Y').to_euler(); l=area(tuple(c+d*1.6+d.cross(Vector((0,0,1)))*1.4+Vector((0,0,1.3))),tuple(c),45,.7,(1,.96,.9)); s.render.filepath=f'/tmp/clay_{os.getpid()}.png'; bpy.ops.render.render(write_still=True); T.append(cv2.imread(s.render.filepath)); bpy.data.objects.remove(l,do_unlink=True)
    im=np.hstack(T); cv2.putText(im,name,(8,H-10),0,.6,(20,20,220),2); cv2.imwrite(out,im); s.camera=old; bpy.data.objects.remove(cam,do_unlink=True); [setattr(o,'hide_render',h) for o,h in vis]
