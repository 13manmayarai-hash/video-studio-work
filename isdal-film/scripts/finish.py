# finish.py in out [grade] : bloom, teal shadows and warm lights, vignette, fine grain. Same finish for every shot.
import sys,os,glob
if __name__=='__main__' and sys.argv[1]==sys.argv[2] and os.path.exists(os.path.join(os.path.dirname(sys.argv[1]),'.finished')): sys.exit(0)        # a whole shot is finished in one go, see below
import cv2,numpy as np
def finish(a,seed=0,bloom=.22,sat=1.05,con=1.08,teal=.5,vig=.3,grain=.010,lift=.0,gamma=1.0):
    h,w=a.shape[:2]; x=a.astype(np.float32)/255; lin=x**2.2
    hi=np.clip(lin-.45,0,None); g=0
    for k,wt in ((.006,.5),(.02,.3),(.06,.2)):
        q=1 if k<.01 or w<900 else (4 if k<.03 else 8)                                   # wide glows from a small copy: same look, far quicker
        if q==1: g=g+wt*cv2.GaussianBlur(hi,(0,0),max(1,w*k))
        else: m=cv2.resize(hi,(w//q,h//q),interpolation=cv2.INTER_AREA); g=g+wt*cv2.resize(cv2.GaussianBlur(m,(0,0),w*k/q),(w,h),interpolation=cv2.INTER_CUBIC)
    lin=lin+g*bloom*np.array([.8,.95,1.25],np.float32)*1.6; x=np.clip(lin,0,None)**(1/2.2); x=x/(1+np.clip(x-0.85,0,None)*.6)
    x=np.clip(x,0,1)**gamma; x=np.clip((x-.42)*con+.42+lift,0,1)
    L=x@np.array([.0722,.7152,.2126],np.float32); L=L[...,None]
    sh=np.clip(1-L*2.2,0,1); mid=np.clip(L*1.6-.3,0,1)
    x=x+teal*(sh*np.array([.030,.010,-.016],np.float32)+mid*np.array([-.022,.002,.018],np.float32)); x=L+(x-L)*sat
    yy,xx=np.mgrid[0:h,0:w].astype(np.float32); r=np.sqrt(((xx/w-.5)*1.05)**2+((yy/h-.5)*.95)**2); x=x*(1-vig*np.clip((r-.28)/.45,0,1)**1.6)[...,None]
    n=np.random.default_rng(seed).normal(0,1,(h,w,1)).astype(np.float32); n=cv2.GaussianBlur(n,(0,0),.7)[...,None]*1.6; x=x+n*grain*(1-.6*L)
    return (np.clip(x,0,1)*255+.5).astype(np.uint8)
def one(a):
    f,i,kw=a; cv2.setNumThreads(1); cv2.imwrite(f,finish(cv2.imread(f),seed=i,**kw),[cv2.IMWRITE_PNG_COMPRESSION,1])
if __name__=='__main__':
    kw={k:float(v) for k,v in (q.split('=') for q in sys.argv[3:])}; d=os.path.dirname(sys.argv[1]); fs=sorted(glob.glob(d+'/f*.png'))
    if sys.argv[1]==sys.argv[2] and len(fs)>1:
        from multiprocessing import Pool; kw.pop('seed',None)
        with Pool(max(1,(os.cpu_count() or 2)//2)) as p: p.map(one,[(f,i,kw) for i,f in enumerate(fs)])
        open(d+'/.finished','w').write('1')
    else: cv2.imwrite(sys.argv[2],finish(cv2.imread(sys.argv[1]),**kw),[cv2.IMWRITE_JPEG_QUALITY,95])
