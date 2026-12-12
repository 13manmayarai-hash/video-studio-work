import numpy as np, subprocess, sys
from PIL import Image, ImageDraw, ImageFont, ImageEnhance
import os
S = os.environ.get('STILLS', '../mannequin/stills') + '/'  # folder with mannequin_test7_*.png
W,H,FPS=1920,1080,30
full=Image.open(S+'mannequin_test7_full.png').convert('RGB')
close=Image.open(S+'mannequin_test7_closeup.png').convert('RGB')
side=Image.open(S+'mannequin_test7_side.png').convert('RGB')
# (img, start (cx,cy,w), end (cx,cy,w), grade rgb mult, label, dur)
ST=[(full,(800,450,1600),(780,420,1150),(0.80,0.90,1.15),'1  COLD OPEN  -  night, train approaching',11),
    (close,(300,330,900),(290,300,620),(1.08,1.0,0.86),'2  THE PLAN  -  jazz + typewriter',11),
    (close,(1400,500,900),(1400,460,620),(1.04,0.95,0.93),'3  THE ROBBERY  -  brakes + tension',11),
    (side,(600,450,1100),(640,380,700),(0.90,0.92,0.96),'4  CAUGHT  -  bell, cell door, piano',13)]
XF=1.0
try: font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf',30)
except: font=ImageFont.load_default()
def ease(t): return t*t*(3-2*t)
def frame(st,t):
    img,a,b,g,lab,d=st; e=ease(min(max(t/d,0),1))
    cx,cy,w=[a[i]+(b[i]-a[i])*e for i in range(3)]; h=w*9/16
    w=min(w,img.width); h=min(h,img.height); cx=min(max(cx,w/2),img.width-w/2); cy=min(max(cy,h/2),img.height-h/2)
    f=img.resize((W,H),Image.BICUBIC,box=(cx-w/2,cy-h/2,cx+w/2,cy+h/2))
    arr=np.asarray(f).astype(np.float32)*np.array(g,np.float32)
    # vignette
    yy,xx=np.mgrid[0:H,0:W]; v=1-0.45*(((xx-W/2)/(W/2))**2+((yy-H/2)/(H/2))**2)/2
    arr*=v[...,None]
    im=Image.fromarray(np.clip(arr,0,255).astype(np.uint8))
    if t<4.0:
        al=int(255*min(1,(4.0-t)/0.8)*min(1,t/0.4))
        ov=Image.new('RGBA',im.size,(0,0,0,0)); dr=ImageDraw.Draw(ov)
        dr.text((70,H-100),lab,font=font,fill=(235,230,215,al)); im=Image.alpha_composite(im.convert('RGBA'),ov).convert('RGB')
    return np.asarray(im)
starts=[];t0=0
for st in ST: starts.append(t0); t0+=st[5]-XF
total=t0+XF; N=int(total*FPS)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-','-c:v','libx264','-crf','18','-pix_fmt','yuv420p','video.mp4'],stdin=subprocess.PIPE)
for n in range(N):
    t=n/FPS; out=None
    for i,st in enumerate(ST):
        lt=t-starts[i]
        if 0<=lt<=st[5]:
            fr=frame(st,lt).astype(np.float32)
            if i>0 and lt<XF: a=lt/XF; out=out*(1-a)+fr*a if out is not None else fr
            else: out=fr if out is None else out
    fade=min(1,t/1.2,(total-t)/1.5)
    p.stdin.write(np.clip(out*fade,0,255).astype(np.uint8).tobytes())
p.stdin.close(); p.wait(); print('total',total,'starts',starts)
