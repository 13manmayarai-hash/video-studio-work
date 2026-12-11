import bpy,time
bpy.ops.wm.read_factory_settings(use_empty=False)
s=bpy.context.scene
for eng in ('BLENDER_EEVEE_NEXT','BLENDER_EEVEE','BLENDER_WORKBENCH'):
    try:
        s.render.engine=eng; s.render.resolution_x=640; s.render.resolution_y=360
        s.render.filepath=f'/tmp/claude-0/-home-user-saveitok/dbae4fea-4621-57e1-9dce-bed146ed0fca/scratchpad/t_{eng}.png'
        t=time.time(); bpy.ops.render.render(write_still=True); print('OK',eng,round(time.time()-t,2))
    except Exception as e: print('FAIL',eng,e)
