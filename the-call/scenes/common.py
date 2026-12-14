import bpy, math, os, sys, json
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s=bpy.context.scene
    s.render.engine='CYCLES'; s.cycles.device='CPU'
    s.cycles.use_denoising=True; s.cycles.denoiser='OPENIMAGEDENOISE'
    s.cycles.use_adaptive_sampling=True
    s.render.resolution_x=1920; s.render.resolution_y=1080 if os.environ.get('CALL_FULL')=='1' else 816
    s.render.fps=24
    s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'
    s.render.film_transparent=False
    s.cycles.max_bounces=4; s.cycles.diffuse_bounces=2; s.cycles.glossy_bounces=2; s.cycles.transmission_bounces=2
    s.render.use_persistent_data=True
    s.render.threads_mode='FIXED'; s.render.threads=4
    return s
def mat(name, color=(0.5,0.5,0.5), rough=0.5, metal=0.0, emit=None, estr=0.0):
    m=bpy.data.materials.new(name); m.use_nodes=True
    b=m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value=(*color,1)
    b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if emit:
        b.inputs['Emission Color'].default_value=(*emit,1); b.inputs['Emission Strength'].default_value=estr
    return m
def world(color=(0,0,0), strength=0.0):
    w=bpy.data.worlds.new('W'); bpy.context.scene.world=w; w.use_nodes=True
    bg=w.node_tree.nodes['Background']; bg.inputs[0].default_value=(*color,1); bg.inputs[1].default_value=strength
    return w
def camera(loc, look, lens=35, fstop=None, focus=None):
    c=bpy.data.cameras.new('C'); c.lens=lens; c.sensor_width=36
    o=bpy.data.objects.new('Cam',c); bpy.context.scene.collection.objects.link(o)
    bpy.context.scene.camera=o
    o.location=loc; aim(o,look)
    if fstop: c.dof.use_dof=True; c.dof.aperture_fstop=fstop; c.dof.focus_distance=focus or 5
    return o
def aim(o, look):
    from mathutils import Vector
    d=Vector(look)-o.location
    o.rotation_euler=d.to_track_quat('-Z','Y').to_euler()
def args():
    a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
    return json.loads(a[0]) if a else {}
def ease(t): t=max(0,min(1,t)); return t*t*(3-2*t)
def ease_out(t): t=max(0,min(1,t)); return 1-(1-t)**3
