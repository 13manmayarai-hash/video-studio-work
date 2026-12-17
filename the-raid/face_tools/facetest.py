import sys; sys.path.insert(0,'/home/user/raid/scenes')
from sets import *
A=args(); OUT=A.get('out','/home/user/face/test')
s=reset(); s.cycles.samples=A.get('spp',48); s.render.resolution_x=A.get('px',960); s.render.resolution_y=A.get('px',960); s.render.resolution_percentage=100
s.view_settings.look='AgX - Medium High Contrast'
import rlib as R
a=R.person('singh','safari',top=(0.3,0.25,0.15),bottom=(0.62,0.52,0.36),face='real',tone=(0.13,0.065,0.035),hair='short02')
R.photo_face('singh',a)
if not A.get('nohair'): R.hair_strands('singh',count=A.get('hc',2500),children=A.get('hch',12))
R.place(a,(0,0,0),0,FG.ARMS_DOWN)
if A.get('shades'): R.shades_real(a)
R.two_tone(bpy.data.objects['singh_male_casualsuit05'],top=(0.42,0.33,0.19),bottom=(0.04,0.03,0.022),z_split=FG.MQ.J['pelvis'].z-0.03); R.matte_cloth(bpy.data.objects['singh_male_casualsuit05'])
world((0.05,0.05,0.06),1.0)
H=Vector((0,-0.05,1.66))
R.area('key',A.get('key',60),0.8,(1.0,0.9,0.8),tuple(H+Vector((-0.9,-1.0,0.5))),tuple(H))
R.area('fill',A.get('fill',12),1.2,(0.8,0.85,1.0),tuple(H+Vector((1.0,-1.0,0.0))),tuple(H))
R.area('rim',A.get('rim',60),0.4,(0.8,0.9,1.0),tuple(H+Vector((0.7,0.9,0.4))),tuple(H))
cam=R.camera((0,-1,1.66),tuple(H),lens=85)
for nm,az in [v for v in (('f',0),('q',-35),('p',-80),('ql',40)) if v[0] in A.get('views','f,q,p,ql').split(',')]:
    r=math.radians(az); cam.location=H+Vector((math.sin(r)*1.1,-math.cos(r)*1.1,0.02)); aim(cam,tuple(H)); bpy.context.view_layer.update()
    s.render.filepath=os.path.join(OUT,'t_%s.png'%nm); bpy.ops.render.render(write_still=True)
print('DONE')
