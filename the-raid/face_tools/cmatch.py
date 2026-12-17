# match each warped view's skin colour to the front view, so the views blend without patches
import numpy as np
from PIL import Image
def skin(a):
    r,g,b,al=[a[...,i].astype(float) for i in range(4)]
    m=(al>250)&(r>g+12)&(g>b-5)&(r+g+b>200)&(r+g+b<690)
    return m
F=np.asarray(Image.open('w_f.png')); mf=skin(F); fs=F[...,:3][mf].astype(float)
mu_f=fs.mean(0); sd_f=fs.std(0); print('front',mu_f,sd_f)
for v in ['l45','r45','l90','r90']:
    a=np.asarray(Image.open('w_%s.png'%v)).copy(); m=skin(a); s=a[...,:3][m].astype(float)
    mu=s.mean(0); sd=s.std(0)
    c=a[...,:3].astype(float); c=(c-mu)/sd*sd_f+mu_f
    a[...,:3]=np.clip(c,0,255).astype(np.uint8); Image.fromarray(a,'RGBA').save('w_%s.png'%v); print(v,mu,'->',mu_f)
