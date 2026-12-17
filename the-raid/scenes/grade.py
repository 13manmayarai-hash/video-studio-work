"""post grades: gritty = desaturated gritty film (blueprint scene 01); cool = fluorescent interior tint"""
import sys, numpy as np
from PIL import Image
def grade(src, dst, mode='gritty', seed=3):
    im=np.asarray(Image.open(src).convert('RGB')).astype(np.float32)/255.0
    h,w,_=im.shape; rng=np.random.default_rng(seed)
    lum=(im*[0.2126,0.7152,0.0722]).sum(2,keepdims=True)
    if mode=='gritty':
        im=lum+(im-lum)*0.58                      # desaturate
        im=im*[1.03,1.0,0.92]                     # dusty warm
        im=np.clip((im-0.5)*1.12+0.5,0,1)         # a little more contrast
        im=im*0.94+0.03                           # lifted blacks, softer whites (film)
        g=rng.normal(0,0.035,(h,w,1)); im=im+g*(0.6+0.4*(1-lum))
    elif mode=='cool':
        im=lum+(im-lum)*0.85; im=im*[0.94,1.0,1.07]
        g=rng.normal(0,0.015,(h,w,1)); im=im+g
    elif mode=='cine':
        # film look: soft bloom round bright spots, cool shadows and warm highlights, gentle S-curve, fine grain
        from PIL import ImageFilter
        hi=np.clip(im-0.72,0,1)
        bl=np.asarray(Image.fromarray((hi*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(w/90))).astype(np.float32)/255.0
        im=im+bl*0.55
        lum=(im*[0.2126,0.7152,0.0722]).sum(2,keepdims=True)
        sh=np.clip(1-lum*2.2,0,1); hl=np.clip((lum-0.45)*1.8,0,1)
        im=im+sh*np.array([-0.018,0.006,0.028])+hl*np.array([0.035,0.012,-0.03])
        im=lum+(im-lum)*0.88
        x=np.clip(im,0,1); im=x+0.35*(x-x*x)*(x-0.5)*2.0*1.0   # S-curve
        g=rng.normal(0,0.018,(h,w,1)); im=im+g*(0.5+0.5*(1-lum))
    yy,xx=np.mgrid[0:h,0:w]; r=np.sqrt(((xx-w/2)/(w/2))**2+((yy-h/2)/(h/2))**2)
    im=im*(1-0.28*np.clip(r-0.55,0,1)[...,None]**1.5)
    if mode=='cine':   # 2.39:1 cinema frame
        bh=int(round((h-w/2.39)/2)); im[:bh]=0; im[h-bh:]=0
    Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)).save(dst)
if __name__=='__main__': grade(sys.argv[1],sys.argv[2],sys.argv[3] if len(sys.argv)>3 else 'gritty')
