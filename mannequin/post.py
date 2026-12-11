import sys, numpy as np, OpenEXR, bpy
src, dst = sys.argv[sys.argv.index('--')+1:][:2] if '--' in sys.argv else sys.argv[1:3]
f=OpenEXR.File(src)
P={p.name():p for p in f.parts}
def get(name):
    for p in f.parts:
        for k,c in p.channels.items():
            if k==name: return np.array(c.pixels,dtype=np.float32)
C=get('ViewLayer.Combined'); M=get('ViewLayer.Mist.Z')
if M.ndim==3: M=M[...,0]
H,W=M.shape
yy=np.linspace(0,1,H)[:,None]
fog=np.array([0.62,0.66,0.70],np.float32)
m=np.clip(M*1.15,0,0.95)[...,None]
rgb=C[...,:3]*(1-m)+fog*m
img=bpy.data.images.new('o',W,H,float_buffer=True)
px=np.concatenate([rgb,np.ones((H,W,1),np.float32)],-1)[::-1].ravel()
img.pixels.foreach_set(px)
sc=bpy.context.scene
sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Base Contrast'
sc.render.image_settings.file_format='PNG'
img.save_render(dst, scene=sc)
print('ok',W,H)
