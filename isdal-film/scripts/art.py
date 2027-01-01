# Printed matter for the film, all our own drawing: maps, cards, notes, tickets. Pictures go to art/.
import json,math,random,os,sys
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageChops
R='/home/user/isdal'; OUT=f'{R}/art'; F=lambda n,s: ImageFont.truetype(f'{R}/fonts/{n}.ttf',s)
def noise(w,h,s,seed=0,oct=4):
    r=np.random.default_rng(seed); a=np.zeros((h,w),np.float32); amp=1; t=0
    for o in range(oct):
        gw,gh=max(2,int(w/s)+2),max(2,int(h/s)+2); g=Image.fromarray((r.random((gh,gw))*255).astype(np.uint8)).resize((w,h),Image.BICUBIC); a+=np.asarray(g,np.float32)/255*amp; t+=amp; amp*=.55; s=max(1.5,s/2.2)
    return a/t
def paper_old(w,h,col=(226,214,186),seed=0,stain=.16,edge=.35,fold=()):
    a=np.ones((h,w,3),np.float32)*np.array(col,np.float32); n=.5*noise(w,h,w/3,seed)+.5*noise(w,h,w/14,seed+77); f=noise(w,h,5,seed+1,2); a*=(1-stain*(1-n)*1.3)[...,None]; a*=(1+.05*(f-.5))[...,None]
    y,x=np.mgrid[0:h,0:w]; d=np.minimum(np.minimum(x,w-x),np.minimum(y,h-y))/max(w,h); e=np.clip(1-d/.045,0,1)*edge*(.4+n); a*=(1-e[...,None]*np.array([.35,.5,.75]))
    for ax,p in fold:
        q=(x-p*w) if ax=='x' else (y-p*h); k=np.exp(-(q/2.2)**2)*.22+np.exp(-(q/14.)**2)*.06; a*=(1-k)[...,None]; a+=(np.exp(-((q-4)/2.)**2)*10)[...,None]
    r=np.random.default_rng(seed+9); im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)); d_=ImageDraw.Draw(im,'RGBA')
    for _ in range(int(w*h/60000)): cx,cy=r.random()*w,r.random()*h; s=r.random()**3*6+1; d_.ellipse((cx-s,cy-s*.8,cx+s,cy+s*.8),fill=(120,84,40,int(18+40*r.random())))
    return im
# after real 1970 forms and old card scans: even stock, crisp edges, faint fibres, no burnt rim, no clouds
def stock(w,h,col,seed,age=1.0,folds=(),smudge=3):
    r=np.random.default_rng(seed); R_=random.Random(seed); y,x=np.mgrid[0:h,0:w].astype(np.float32); c=np.ones((h,w,3),np.float32)*np.array(col,np.float32)
    lo=noise(w,h,w/3,seed)-.5; mid=noise(w,h,60,seed+1)-.5; c*=(1+age*(.045*lo+.022*mid))[...,None]; c*=1-age*np.clip(lo,0,1)[...,None]*np.array((.0,.02,.07))                       # yellowing comes in soft uneven patches
    g=np.asarray(Image.fromarray((r.random((h,w))*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.8)),np.float32)/255-.5; c*=(1+.055*g)[...,None]
    e=np.minimum(np.minimum(x,w-1-x),np.minimum(y,h-1-y)); ed=np.exp(-e/(7+22*np.clip(noise(w,h,150,seed+2),0,1))); c*=(1-ed*.09*age)[...,None]*np.array((1,.985,.95))**(ed*age)[...,None]                                   # edges only a little greyer from handling
    im=Image.fromarray(np.clip(c,0,255).astype(np.uint8)); d=ImageDraw.Draw(im,'RGBA')
    for _ in range(int(w*h/9000)): x_,y_=R_.random()*w,R_.random()*h; a=R_.random()*6.28; L=R_.uniform(5,16); k=R_.choice((0,1)); d.line((x_,y_,x_+L*math.cos(a),y_+L*math.sin(a),x_+L*1.8*math.cos(a+.4),y_+L*1.8*math.sin(a+.4)),fill=((255,252,242,34) if k else (120,96,66,26)),width=1)
    for _ in range(int(26*age)): x_,y_=R_.random()*w,R_.random()*h; q=R_.uniform(.8,2.6); d.ellipse((x_-q,y_-q,x_+q,y_+q),fill=(96,72,46,R_.randint(50,130)))
    a=np.asarray(im,np.float32)
    for _ in range(smudge): cx,cy=R_.random()*w,R_.choice((R_.uniform(0,.2),R_.uniform(.8,1)))*h; s=R_.uniform(50,130); m=np.exp(-(((x-cx)/s)**2+((y-cy)/(s*.6))**2))*np.clip(noise(w,h,9,seed+7)*1.6-.3,0,1); a=a*(1-.10*m[...,None])
    for ax,p in folds: q=(x-w*p) if ax=='x' else (y-h*p); q=q+1.2*(noise(w,h,90,seed+4)-.5); a=a*(1-.16*np.exp(-(q/1.6)**2)-.035*np.exp(-(q/14)**2))[...,None]+(np.exp(-((q-3)/1.7)**2)*17)[...,None]
    return Image.fromarray(np.clip(a,0,255).astype(np.uint8))
def paper(w,h,col=(226,214,186),seed=0,stain=.16,edge=.35,fold=()): return stock(w,h,[c*.45+q*.55 for c,q in zip(col,(236,231,217))],seed,min(1.1,.7+stain),folds=fold)
def ink(im,layer,col,rough=.35,seed=0,blur=.6):
    """press a black-on-white mask into the paper with uneven ink"""
    w,h=im.size; m=np.asarray(layer.convert('L').filter(ImageFilter.GaussianBlur(blur)),np.float32)/255; n=noise(w,h,7,seed,3); m=np.clip(m*(1-rough*1.6*np.clip(n-.45,0,1)*2),0,1)
    a=np.asarray(im,np.float32); return Image.fromarray(np.clip(a*(1-m[...,None])+np.array(col,np.float32)*m[...,None],0,255).astype(np.uint8))
def lay(size): l=Image.new('L',size,0); return l,ImageDraw.Draw(l)
def typed(d,xy,s,f,sp=0,seed=0):
    r=random.Random(seed); x,y=xy
    for c in s: d.text((x+r.uniform(-.6,.6),y+r.uniform(-1.6,1.6)),c,font=f,fill=int(r.uniform(190,255))); x+=d.textlength(c,font=f)+sp
    return x
def scrawl(d,x,y,w,h,seed,wd=5):
    """handwriting that reads as writing but spells nothing"""
    r=random.Random(seed); px=x; pts=[]
    while px<x+w:
        for k in range(r.randint(3,8)):
            pts+= [(px+r.uniform(0,h*.25),y+h*(.5+r.uniform(-.12,.2))),(px+h*.28,y+h*(.5-r.choice([.28,.3,.9])*r.uniform(.6,1))),(px+h*.36,y+h*(.62+r.choice([0,0,.45])))]; px+=h*.42
            if px>x+w: break
        if len(pts)>3:
            c=[]
            for i in range(1,len(pts)-1):
                p0,p1,p2=pts[i-1],pts[i],pts[i+1]; a=((p0[0]+p1[0])/2,(p0[1]+p1[1])/2); b=((p1[0]+p2[0])/2,(p1[1]+p2[1])/2)
                for t in range(8): t/=8; c.append(((1-t)**2*a[0]+2*t*(1-t)*p1[0]+t*t*b[0],(1-t)**2*a[1]+2*t*(1-t)*p1[1]+t*t*b[1]))
            for i in range(len(c)-1): d.line((c[i],c[i+1]),fill=235,width=int(wd*(.7+.5*abs(math.sin(i*.21)))))
        pts=[]; px+=h*.5
def stamp(txt,size,col,ang,seed=0,font='Montserrat-Bold',fs=60,pad=26):
    f=F(font,fs); w=int(f.getlength(txt))+pad*2; h=fs+pad*2; l,d=lay((w+40,h+40)); d.rounded_rectangle((20,20,20+w,20+h),10,outline=255,width=8); d.text((20+pad,20+pad-fs*.12),txt,font=f,fill=255)
    n=noise(w+40,h+40,16,seed,3); a=np.asarray(l,np.float32)*np.clip((n-.28)*4.5,0,1); L=Image.fromarray(a.astype(np.uint8)).rotate(ang,expand=True,resample=Image.BICUBIC); return L
def press(im,L,xy,col,k=.85):
    m=Image.new('L',im.size,0); m.paste(L,xy); a=np.asarray(im,np.float32); q=np.asarray(m,np.float32)[...,None]/255*k; return Image.fromarray(np.clip(a*(1-q)+a*np.array(col,np.float32)/255*q,0,255).astype(np.uint8))
# ---------- map ----------
def merc(lon,lat): return math.radians(lon),math.log(math.tan(math.pi/4+math.radians(lat)/2))
class Map:
    def __init__(s,w,h,lon0,lon1,latc):
        s.w,s.h=w,h; x0,_=merc(lon0,0); x1,_=merc(lon1,0); s.k=w/(x1-x0); s.x0=x0; s.yc=merc(0,latc)[1]
    def __call__(s,lon,lat): x,y=merc(lon,lat); return ((x-s.x0)*s.k,s.h/2-(y-s.yc)*s.k)
def polys(p):
    for f in json.load(open(p))['features']:
        g=f['geometry']; c=g['coordinates'] if g['type'] in('MultiPolygon','MultiLineString') else [g['coordinates']]
        for q in c: yield q
CITIES=[('BERGEN',5.32,60.39,1),('OSLO',10.75,59.91,1),('STAVANGER',5.73,58.97,0),('TRONDHEIM',10.4,63.43,0),('STOCKHOLM',18.07,59.33,1),('KØBENHAVN',12.57,55.68,1),('HAMBURG',9.99,53.55,0),('BERLIN',13.4,52.52,1),('LONDON',-.13,51.5,1),('PARIS',2.35,48.86,1),('BRUXELLES',4.35,50.85,0),('AMSTERDAM',4.9,52.37,0),('NÜRNBERG',11.08,49.45,0),('MÜNCHEN',11.58,48.14,0),('BASEL',7.59,47.56,0),('GENÈVE',6.14,46.2,0),('ROMA',12.5,41.9,1),('MADRID',-3.7,40.42,1),('WIEN',16.37,48.21,1),('PRAHA',14.42,50.09,1),('WARSZAWA',21.01,52.23,1),('LENINGRAD',30.3,59.94,1),('MOSKVA',37.6,55.75,1),('MURMANSK',33.08,68.97,0),('REYKJAVIK',-21.9,64.15,0),('ABERDEEN',-2.1,57.15,0),('BODØ',14.4,67.28,0),('TROMSØ',18.95,69.65,0),('HELSINKI',24.94,60.17,1),('DUBLIN',-6.26,53.35,1),('LIVERPOOL',-2.98,53.41,0),('LYON',4.84,45.76,0),('TRIESTE',13.77,45.65,0),('BUDAPEST',19.04,47.5,1)]
def make_map(name,w,h,lon0,lon1,latc,seed=3,fs=46,grat=5):
    M=Map(w,h,lon0,lon1,latc); land,d=lay((w,h))
    for q in polys(f'{OUT}/src/land.json'):
        for i,r in enumerate(q):
            pts=[M(a,max(-80,min(84,b))) for a,b in r]
            if max(p[0] for p in pts)<-200 or min(p[0] for p in pts)>w+200: continue
            d.polygon(pts,fill=0 if i else 255)
    for q in polys(f'{OUT}/src/lakes.json'):
        for r in q[:1]:
            pts=[M(a,b) for a,b in r]
            if len(pts)>2: d.polygon(pts,fill=0)
    base=paper(w,h,(214,203,176),seed,.2,.4,fold=[('x',.25),('x',.5),('x',.75),('y',.33),('y',.667)]); a=np.asarray(base,np.float32); m=np.asarray(land,np.float32)[...,None]/255
    rel=noise(w,h,90,seed+4,5); hs=np.clip(.5+(rel-np.roll(np.roll(rel,6,0),6,1))*9,0,1)            # soft relief shading
    sea=a*np.array([.30,.36,.39]); lnd=a*(.86+.22*hs)[...,None]
    ed=np.asarray(land.filter(ImageFilter.GaussianBlur(16)),np.float32)[...,None]/255; sea=sea*(1+.5*np.clip(ed*2,0,1)*(1-m))
    im=Image.fromarray(np.clip(lnd*m+sea*(1-m),0,255).astype(np.uint8))
    l,d=lay((w,h)); e=land.filter(ImageFilter.FIND_EDGES); im=ink(im,e.filter(ImageFilter.MaxFilter(3)),(36,34,32),.2,seed)
    for q in polys(f'{OUT}/src/rivers.json'):
        try: pts=[M(a_,b_) for a_,b_ in q]
        except Exception: continue
        if len(pts)>1: d.line(pts,fill=120,width=3)
    for lon in range(-60,80,grat): x=M(lon,0)[0]; d.line((x,0,x,h),fill=60,width=2)
    for lat in range(20,82,grat): y=M(0,lat)[1]; d.line((0,y,w,y),fill=60,width=2)
    im=ink(im,ImageChops.multiply(l,land.point(lambda v:255 if v else 255)),(60,66,70),.3,seed)
    l,d=lay((w,h)); f1,f2=F('Montserrat-Medium',fs),F('Montserrat-Medium',int(fs*.74))
    for n,lo,la,b in CITIES:
        x,y=M(lo,la)
        if not(0<x<w and 0<y<h): continue
        r=10 if b else 7; d.ellipse((x-r,y-r,x+r,y+r),outline=255,width=4); f=f1 if b else f2; tx=x+r+10
        d.text((tx,y-f.size*.65),n,font=f,fill=235)
    im=ink(im,l,(28,26,26),.25,seed+2); im.save(f'{OUT}/{name}.jpg',quality=92); json.dump(dict(w=w,h=h,lon0=lon0,lon1=lon1,latc=latc),open(f'{OUT}/{name}.json','w')); print(name)
def sil(w,h,seed,hair):
    """faceless passport picture: a grey figure against a plain wall"""
    s=4; im=Image.new('L',(w*s,h*s),168); d=ImageDraw.Draw(im); W,H=w*s,h*s; cx=W/2; r=random.Random(seed); g=58
    d.ellipse((cx-W*.42,H*.68,cx+W*.42,H*1.5),fill=g); d.rectangle((cx-W*.09,H*.55,cx+W*.09,H*.75),fill=132); 
    if hair==0: d.ellipse((cx-W*.25,H*.10,cx+W*.25,H*.66),fill=30); d.rectangle((cx-W*.25,H*.38,cx+W*.25,H*.66),fill=30)
    elif hair==1: d.ellipse((cx-W*.24,H*.09,cx+W*.24,H*.50),fill=64); d.ellipse((cx-W*.28,H*.28,cx-W*.1,H*.58),fill=64); d.ellipse((cx+W*.1,H*.28,cx+W*.28,H*.58),fill=64)
    else: d.ellipse((cx-W*.2,H*.09,cx+W*.2,H*.5),fill=44); d.ellipse((cx-W*.10,H*.02,cx+W*.10,H*.18),fill=44)
    d.ellipse((cx-W*.165,H*.17,cx+W*.165,H*.60),fill=150)
    if hair!=2: d.pieslice((cx-W*.18,H*.13,cx+W*.18,H*.40),180,360,fill=30 if hair==0 else 64)
    im=im.filter(ImageFilter.GaussianBlur(s*3)).resize((w,h),Image.LANCZOS); a=np.asarray(im,np.float32); n=noise(w,h,3,seed,2); a=a*(.86+.28*n); y,x=np.mgrid[0:h,0:w]; a*=1-.35*(((x/w-.5)**2+(y/h-.5)**2)*1.6); return Image.fromarray(np.clip(a,0,255).astype(np.uint8)).convert('RGB')
def idcard(i):
    w,h=1400,960; im=paper(w,h,[(222,210,182),(196,206,196),(214,196,178),(202,206,214)][i%4],20+i,.2,.4); p=sil(430,560,i,i%3); q=Image.new('RGB',(460,590),(222,218,206)); q.paste(p,(15,15)); an=random.Random(i).uniform(-1.4,1.4); mk=Image.new('L',(460,590),255).rotate(an,expand=True,resample=Image.BICUBIC); q=q.rotate(an,expand=True,resample=Image.BICUBIC); im.paste(q,(80,190),mk)
    l,d=lay((w,h)); d.rectangle((34,34,w-34,h-34),outline=200,width=4); d.text((80,70),['REGISTRATION','MELDESCHEIN','FICHE DE VOYAGEUR','REISENDE'][i%4],font=F('Montserrat-Bold',58),fill=235); d.line((80,150,w-80,150),fill=200,width=4)
    for k,t in enumerate(['NAME','BORN','NATIONALITY','PROFESSION','SIGNATURE']): y=205+k*138; d.text((600,y),t,font=F('Montserrat-Medium',26),fill=190); d.line((600,y+104,w-80,y+104),fill=150,width=3)
    im=ink(im,l,(44,42,46),.3,i); l,d=lay((w,h)); [scrawl(d,610,205+k*138+34,random.Random(i*9+k).uniform(300,640),58,i*31+k,6) for k in range(5)]; im=ink(im,l,(24,30,72),.25,i+3,.8)
    im=press(im,stamp(['ANK. BERGEN','PASSKONTROLL','INNREIST','VISTO'][i%4],0,0,random.Random(i).uniform(-14,10),i,fs=54),(560,640),(150,36,40),.75); im.save(f'{OUT}/id_{i}.jpg',quality=92)
def index_card():
    w,h=2400,1600; im=paper(w,h,(226,214,184),51,.22,.4,fold=[]); l,d=lay((w,h)); f=F('Montserrat-Medium',44)
    d.text((130,96),'BERGEN POLITIKAMMER',font=F('Montserrat-Bold',74),fill=240); d.text((w-640,112),'KRIMINALAVDELINGEN',font=f,fill=200); d.line((130,206,w-130,206),fill=230,width=7)
    rows=['NAVN','FØDT','NASJONALITET','FUNNET','SAK NR.']
    for i,t in enumerate(rows): y=280+i*205; d.text((130,y),t,font=f,fill=210); d.line((560,y+72,w-150,y+72),fill=150,width=4)
    im=ink(im,l,(42,40,42),.25,3); l,d=lay((w,h)); t=F('typed',92); typed(d,(590,280+3*205-30),'ISDALEN  29.11.1970',t,4,5); im=ink(im,l,(26,25,34),.4,8,1.1)
    im=press(im,stamp('UKJENT',0,0,9,4,fs=300,pad=70),(880,190),(176,24,26),.9)
    l,d=lay((w,h)); typed(d,(1500,1400),'56 YEARS LATER',F('typed',72),4,9); im=ink(im,l,(26,25,34),.4,9,1.1); im.save(f'{OUT}/index_card.jpg',quality=93)
def note(i,val,col,country):
    """banknote of no real country's design"""
    w,h=1800,900; im=paper(w,h,(228,222,204),70+i,.12,.2,fold=[('x',.5)]); y,x=np.mgrid[0:h,0:w]; a=np.asarray(im,np.float32)
    g=(np.sin(x*.045+26*np.sin(y*.008+i))+np.sin(y*.09+18*np.sin(x*.006)))*.25+.5; r=np.sqrt((x-w*.72)**2+(y-h*.5)**2); ro=np.sin(r*.11+3*np.sin(np.arctan2(y-h*.5,x-w*.72)*12))*.5+.5; g=np.where(r<300,ro,g); c=np.array(col,np.float32); k=(.30+.42*g)[...,None]; a=a*(1-k)+a*c/255*k; im=Image.fromarray(np.clip(a,0,255).astype(np.uint8))
    l,d=lay((w,h)); d.rectangle((44,44,w-44,h-44),outline=230,width=10); d.rectangle((66,66,w-66,h-66),outline=180,width=3); d.text((110,86),str(val),font=F('Montserrat-ExtraBold',190),fill=235); d.text((w-110-F('Montserrat-ExtraBold',120).getlength(str(val)),h-240),str(val),font=F('Montserrat-ExtraBold',120),fill=225); d.text((112,h-190),country,font=F('Montserrat-Bold',62),fill=215); typed(d,(620,110),f'{"ABCDEF"[i]}{i+3}7{i}4918{i}2',F('typed',58),3,i)
    im=ink(im,l,tuple(int(q*.38) for q in col),.2,i); pt=sil(420,540,i+5,(i+1)%3).convert('L'); q=np.asarray(im,np.float32).copy(); yy,xx=int(h*.5-270),int(w*.72-210); m=np.asarray(pt,np.float32)/255; hat=(np.sin((np.mgrid[0:540,0:420][0]+np.mgrid[0:540,0:420][1])*.9)*.18+m)>.42; el=((np.mgrid[0:540,0:420][1]-210)/200)**2+((np.mgrid[0:540,0:420][0]-270)/262)**2<1; sub=q[yy:yy+540,xx:xx+420]; k=(el&~hat); sub[k]=np.array(col)*.4; k2=el&hat; sub[k2]=sub[k2]*.5+np.array([226,220,202])*.5; Image.fromarray(q.astype(np.uint8)).save(f'{OUT}/note_{i}.jpg',quality=92)
CODE=['10 M  11 M  16 S','17 S  18 S  ML 23','20 M  22 M  B 26','N  3  5  28 S','P 7  R 9  S 12 14','O 2 2 0  O 2 8','A  4 S  6 M','23 N  24 N  L 30']
def notebook():
    w,h=1500,2100
    for k in (0,1):
        im=paper(w,h,(228,218,192),90+k,.18,.35); l,d=lay((w,h))
        for y in range(230,h-60,92): d.line((40,y,w-40,y),fill=120,width=3)
        im=ink(im,l,(92,116,150),.2,1); l,d=lay((w,h)); d.line((190,0,190,h),fill=130,width=4); im=ink(im,l,(176,70,70),.2,2); l,d=lay((w,h)); r=random.Random(40+k); f=F('hand',118) if os.path.exists(f'{R}/fonts/hand.ttf') else F('FreeMonoOblique',84)
        y=230-100; j=0
        while y<h-200:
            s=''.join(random.Random(j*7+k*99).choice(['%d'%r.randint(1,30),r.choice('MSNLPBORA'),'%d'%r.randint(1,30),r.choice('MSNLPBORA')+' ','%d '%r.randint(2,30)])+' ' for _ in range(r.randint(5,8))); d.text((230+r.uniform(-8,8),y+r.uniform(-4,4)),s,font=f,fill=240); y+=92; j+=1
        im=ink(im,l,(28,34,66),.22,5,.7); im.save(f'{OUT}/notebook_{k}.jpg',quality=92)
def plates():
    w,h=512,320; at=Image.new('RGB',(w*8,h*8))
    for i in range(64):
        n=301+i if i!=27 else 328; im=paper(w,h,(214,210,196),200+i%9,.25,.5); l,d=lay((w,h)); f=F('Montserrat-Bold',190); t=str(n); d.text((w/2-f.getlength(t)/2,30),t,font=f,fill=245); im=ink(im,l,(24,24,26),.3,i); at.paste(im,(i%8*w,i//8*h))
    at.save(f'{OUT}/plates.jpg',quality=92)
def fingerprint():
    """police fingerprint card, name left empty; the print is drawn from a formula, not taken from anyone"""
    w,h=2400,1600; im=paper(w,h,(222,214,192),61,.2,.35); l,d=lay((w,h)); d.text((110,80),'FINGERAVTRYKK',font=F('Montserrat-Bold',84),fill=240); d.text((w-820,104),'BERGEN POLITIKAMMER',font=F('Montserrat-Medium',46),fill=200); d.line((110,196,w-110,196),fill=230,width=6)
    d.text((110,250),'NAVN:',font=F('Montserrat-Medium',60),fill=220); d.line((330,320,w-110,320),fill=170,width=4); d.text((110,390),'FUNNET PÅ:',font=F('Montserrat-Medium',60),fill=220); d.line((530,460,w-110,460),fill=170,width=4)
    for i in range(5): d.rectangle((110+i*440,560,110+i*440+420,1180),outline=200,width=5); d.text((130+i*440,1194),['TOMMEL','PEKEF.','LANGF.','RINGF.','LILLEF.'][i],font=F('Montserrat-Medium',38),fill=180)
    im=ink(im,l,(40,40,44),.25,3); l,d=lay((w,h)); typed(d,(560,382),'SOLBRILLER, KOFFERT',F('typed',84),4,3); im=ink(im,l,(28,26,34),.4,4,1.1)
    yy,xx=np.mgrid[0:620,0:420].astype(np.float32); X=(xx-210)/170; Y=(yy-300)/250; r=np.sqrt(X**2+(Y*(1+.25*X))**2); th=np.arctan2(Y,X); n=noise(420,620,120,5,3); f=np.sin(58*(r+.18*np.sin(th*1.0+r*2.2)+.10*n+.22*np.clip(Y,0,1)*np.abs(X))); g=np.clip(f*1.6+.25,0,1)*np.clip((1-(X**2+Y**2)**2)*3,0,1)*np.clip((noise(420,620,26,9,3)-.22)*3.4,0,1)
    a=np.asarray(im,np.float32).copy(); x0,y0=110+440,560; sub=a[y0:y0+620,x0:x0+420]; a[y0:y0+620,x0:x0+420]=sub*(1-.88*g[...,None])+np.array((24,24,30))*.88*g[...,None]; Image.fromarray(a.astype(np.uint8)).save(f'{OUT}/fingerprint.jpg',quality=93)
def label_cut():
    """what is left of a sewn-in label: the paler patch, two rows of needle holes"""
    w,h=1200,600; a=np.zeros((h,w,4),np.uint8); l,d=lay((w,h)); d.rounded_rectangle((60,60,w-60,h-60),14,fill=90); n=noise(w,h,20,4,3); m=np.asarray(l.filter(ImageFilter.GaussianBlur(14)),np.float32)*(.6+.8*n); a[...,:3]=(196,186,168); a[...,3]=np.clip(m,0,255).astype(np.uint8); Image.fromarray(a).save(f'{OUT}/label_cut.png')
def woven():
    """act card one: a woven clothing label, ONE / THE ERASURE"""
    w,h=2600,1300; l,d=lay((w,h)); f=F('Montserrat-ExtraBold',420); f2=F('Montserrat-Bold',190); d.text((w/2-f.getlength('ONE')/2,150),'ONE',font=f,fill=255); t='THE ERASURE'; x=w/2-(f2.getlength(t)+14*10)/2
    for c in t: d.text((x,760),c,font=f2,fill=255); x+=f2.getlength(c)+14
    d.rectangle((260,1040,w-260,1056),fill=255); d.rectangle((60,60,w-60,h-60),outline=255,width=10)
    m=np.asarray(l,np.float32)/255; y,xx=np.mgrid[0:h,0:w]; m=m[(y//9)*9,(xx//5)*5]                              # letters step with the weave
    base=np.ones((h,w,3),np.float32)*np.array((206,192,158)); th=np.array((74,20,22),np.float32); a=base*(1-m[...,None])+th*m[...,None]
    warp=.80+.20*np.abs(np.sin(xx*math.pi/5)); weft=.82+.18*np.abs(np.sin(y*math.pi/9+ (xx//5%2)*math.pi/2)); n=noise(w,h,60,7,4); a*=(warp*weft*(.82+.3*n))[...,None]; s_=np.clip((noise(w,h,340,17,3)-.52)*4,0,1); a=a*(1-.55*s_[...,None])+np.array((44,34,26))*.55*s_[...,None]
    Image.fromarray(np.clip(a,0,255).astype(np.uint8)).save(f'{OUT}/woven_one.jpg',quality=93); hgt=(warp*weft*(.7+.5*m)); Image.fromarray(np.clip(hgt*150,0,255).astype(np.uint8)).save(f'{OUT}/woven_one_h.png')
if __name__=='__main__':
    what=sys.argv[1:] 
    if 'map' in what: make_map('map_europe',7200,5400,-24,42,56.5,3,50); make_map('map_norway',5200,3900,-1,16,60.6,5,64,2)
    if 'act1' in what: woven(); fingerprint()
    if 'cards' in what: [idcard(i) for i in range(9)]; index_card(); [note(i,v,c,n) for i,(v,c,n) in enumerate([(100,(70,110,150),'MARK'),(50,(150,84,60),'KRONER'),(10,(74,120,90),'FRANCS'),(500,(140,110,60),'MARK'),(20,(120,80,130),'FRANCS')])]; notebook(); plates()
