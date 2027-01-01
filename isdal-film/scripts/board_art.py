# Printed matter for the evidence board (fern style): torn photo prints, tape name labels, hotel cards, notes, map. Cut-outs are RGBA pictures.
# Names and birthplaces are the ones on the forms the police found; the card design is our own reconstruction.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from art import *
B=f'{OUT}/board'; os.makedirs(B,exist_ok=True)
WHO=[('Claudia Tielt','Brussels','Place Sainte-Walburge 17, Brussels'),('Geneviève Lancier','Leuven','Rue Sainte-Walburge 2, Leuven'),('Vera Jarle','Antwerp','Brussels'),('Claudia Nielsen','Ghent','Rue Sainte-Walburge 18, Brussels'),('Alexia Zarne-Merchez','Ljubljana','Rue St. Hildegaarde 81, Brussels'),('Elisabeth Leenhouwer','Ostend','Philipstockstraat 44A, Brussels'),('Fenella Lorck','','Brussels')]
def tear(im,sides='tblr',amt=16,rim=11,seed=0,m=44):
    """tear the edges by hand: a ragged white paper core shows outside the print"""
    w,h=im.size; W,H=w+2*m,h+2*m; r=np.random.default_rng(seed); 
    def edge(n,k): 
        a=np.zeros(n,np.float32)
        for s,q in ((n/3,1.),(70,.7),(22,.45),(7,.25),(3,.16)): g=np.asarray(Image.fromarray((r.random((1,max(3,int(n/s)+2)))*255).astype(np.uint8)).resize((n,1),Image.BICUBIC),np.float32)[0]/255-.5; a+=g*q*2
        return a*amt*k
    y,x=np.mgrid[0:H,0:W].astype(np.float32); d=np.full((H,W),1e6,np.float32); d2=d.copy()
    for s in 'tblr':
        t=s in sides; q={'t':y-m,'b':H-m-1-y,'l':x-m,'r':W-m-1-x}[s]; n=W if s in 'tb' else H; ax=(lambda e: e[None,:] if s in 'tb' else e[:,None]); e1=ax(edge(n,1)) if t else 0; rm=ax(np.abs(edge(n,.5))+rim*.35+np.clip(edge(n,.9),0,None)) if t else 0; d=np.minimum(d,q-e1); d2=np.minimum(d2,q-e1-rm)
    al=np.clip(d+.5,0,1); core=np.clip(d2/2+.5,0,1); c=np.zeros((H,W,3),np.float32); P=np.asarray(im.convert('RGB'),np.float32); c[:]=np.asarray(im.convert('RGB').resize((W,H)),np.float32); c[m:m+h,m:m+w]=P; fib=228+22*(noise(W,H,4,seed,2)-.5)*2; c=c*core[...,None]+(fib[...,None]*np.array((1,.975,.92)))*(1-core[...,None])
    return Image.fromarray(np.dstack([np.clip(c,0,255),al*255]).astype(np.uint8),'RGBA')
def photo(p,w,h,seed,crop=None,blur=0,con=1.25,tone=(1.02,.98,.88),border=0,smear=0,gam=.9):
    """old silver print: grain, faded blacks, scratches, a crease"""
    im=Image.open(p).convert('L'); 
    if crop: im=im.crop([int(c*s) for c,s in zip(crop,im.size*2)])
    k=max(w/im.width,h/im.height); im=im.resize((int(im.width*k)+1,int(im.height*k)+1),Image.LANCZOS); x0,y0=(im.width-w)//2,(im.height-h)//2; im=im.crop((x0,y0,x0+w,y0+h)).filter(ImageFilter.GaussianBlur(blur)); a=np.asarray(im,np.float32)/255
    if smear: a=np.mean([np.roll(a,int(s),1) for s in np.linspace(-smear,smear,15)],0)
    lo,hi=np.percentile(a,(1,99)); a=np.clip((a-lo)/(hi-lo),0,1); a=np.clip((a-.5)*con+.5,0,1)**gam; r=np.random.default_rng(seed); g=np.asarray(Image.fromarray((r.random((h,w))*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.1)),np.float32)/255-.5; a=.07+a*.86+g*.22*(1.15-abs(a-.5)); y,x=np.mgrid[0:h,0:w]; a*=1-.28*(((x/w-.5)**2+(y/h-.5)**2)*1.7); a+=(noise(w,h,w/2,seed+3)-.5)*.10
    c=(a[...,None]*np.array(tone)*255); im=Image.fromarray(np.clip(c,0,255).astype(np.uint8)); d=ImageDraw.Draw(im,'RGBA'); R_=random.Random(seed)
    for _ in range(9): x_,y_=R_.random()*w,R_.random()*h; an=R_.uniform(-.5,.5)+1.57*(R_.random()<.6); L=R_.uniform(20,w*.35); d.line((x_,y_,x_+L*math.cos(an),y_+L*math.sin(an)),fill=(240,235,220,R_.randint(30,110)),width=R_.choice((1,1,2)))
    xs=R_.uniform(.15,.85)*w; pts=[(xs+R_.uniform(-7,7)+i*.12*w*.2,i*h/12) for i in range(13)]; d.line(pts,fill=(246,240,226,120),width=2); d.line([(p_[0]+3,p_[1]) for p_ in pts],fill=(20,16,10,70),width=3)
    if border: q=Image.new('RGB',(w+2*border,h+2*border),(226,218,198)); q.paste(im,(border,border)); im=q
    return im
def tape(txt,seed,fs=92,col=(176,184,62)):
    """yellow-green paper tape with a typed name, ends torn"""
    f=F('typed',fs); w=int(sum(f.getlength(c)+4 for c in txt))+130; h=int(fs*1.52); im=paper(w,h,col,seed,.12,.12); l,d=lay((w,h)); typed(d,(65,h*.5-fs*.50),txt,f,4,seed); im=ink(im,l,(24,24,18),.45,seed,1.0); return tear(im,'lr',26,0,seed,30)
def strip(txt,seed,fs=60): f=F('typed',fs); w=int(f.getlength(txt))+110; h=int(fs*1.7); im=paper(w,h,(228,222,206),seed,.10,.12); l,d=lay((w,h)); typed(d,(52,h*.5-fs*.5),txt,f,1,seed); im=ink(im,l,(34,30,30),.4,seed,.9); return tear(im,'tblr',5,3,seed,14)
def pen(d,xy,s,f,seed,press_=1.):
    """a hand with uneven pressure: letters drift, ink pools and thins"""
    r=random.Random(seed); x,y=xy; ph=r.random()*6
    for i,c in enumerate(s):
        v=int(255*min(1,(.80+.17*math.sin(i*.33+ph)+r.uniform(-.05,.05))*press_)); yy=y+r.uniform(-3,3)-i*.35
        d.text((x,yy),c,font=f,fill=max(120,v)); 
        if r.random()<.6: d.text((x+1.6,yy+.8),c,font=f,fill=max(110,v))
        x+=d.textlength(c,font=f)*r.uniform(.95,1.03)
    return x
def card(i,seed=None):
    nm,born,adr=WHO[i]; s=60+i; w,h=2000,1360; col=[(222,206,164),(206,205,176),(224,200,160),(214,206,184)][i%4]; im=paper(w,h,col,s,.30,.62,fold=[('x',.5)] if i%3==0 else [('y',.52)] if i%3==1 else [])
    l,d=lay((w,h)); B_,M=F('Montserrat-Bold',74),F('Montserrat-Medium',33); no=i%2==0
    d.text((110,80),'MELDESEDDEL' if no else 'FICHE DE VOYAGEUR',font=B_,fill=235); d.text((w-110,92),'HOTELL' if no else 'HÔTEL',font=F('Montserrat-Bold',48),fill=215,anchor='ra'); d.line((110,186,w-110,186),fill=235,width=7); d.line((110,198,w-110,198),fill=190,width=2)
    rows=[('Navn  /  Name',nm),('Født i  /  Born in',born),('Nasjonalitet  /  Nationality','Belgian'),('Adresse  /  Address',adr),('Underskrift  /  Signature',nm)] if no else [('Nom et prénom',nm),('Lieu de naissance',born),('Nationalité','Belge'),('Domicile',adr),('Signature',nm)]
    Y=[232+k*208 for k in range(5)]
    for k,(t,_) in enumerate(rows): d.text((118,Y[k]),t,font=M,fill=205); d.line((110,Y[k]+186,w-110,Y[k]+186),fill=170,width=3)
    d.line((1330,Y[1],1330,Y[2]+186),fill=170,width=3); d.text((1350,Y[1]),'Ankomst' if no else 'Arrivée',font=M,fill=200); d.text((1350,Y[2]),'Rom nr.' if no else 'Chambre',font=M,fill=200); d.text((110,h-62),'Skjema 14 B' if no else 'Mod. 7',font=F('Montserrat-Medium',24),fill=170)
    im=ink(im,l,(58,50,48),.42,s,.9); l,d=lay((w,h)); hf=F('hand2' if i%2 else 'hand2',112)
    for k,(_,v) in enumerate(rows): pen(d,(150+random.Random(s+k).uniform(-8,40),Y[k]+(34 if k<4 else 26)),v,F('hand2',{4:124}.get(k,104 if len(v)<26 else 86)),s*7+k)
    im=ink(im,l,[(28,34,78),(30,30,40),(24,38,84)][i%3],.40,s+3,1.1); L=stamp(['REGISTRERT','VU','KONTROLLERT','ENREGISTRÉ'][i%4],0,0,random.Random(s).uniform(-16,12),s,fs=88); im=press(im,L,(1180,Y[3]-90+random.Random(s).randint(-40,60)),[(168,44,44),(70,64,130)][i%2],.72)
    a=np.asarray(im,np.float32); y,x=np.mgrid[0:h,0:w]; rr=np.hypot(x-w*(.2+.6*random.Random(s+9).random()),y-h*.62); ring=np.exp(-((rr-230)/9)**2)*.16*np.clip(noise(w,h,60,s)*2.4-.7,0,1) if i in(1,4) else 0; a*=(1-(ring if np.isscalar(ring) else ring[...,None])*np.array((.6,.9,1.3))); return tear(Image.fromarray(np.clip(a,0,255).astype(np.uint8)),['','r','b','','l','','t'][i],15,7,s,24)
def typedpage():
    w,h=1500,1900; im=stock(w,h,(234,231,220),91,.8,folds=[('y',.34),('y',.67)]); l,d=lay((w,h)); f=F('typed',58); y=150; typed(d,(150,y),'BERGEN, DEC. 1970',f,2,1); y+=130; typed(d,(150,y),'TWO SUITCASES, RAILWAY STATION',f,1,2); y+=120; hl=[]
    for k,t in enumerate(['wigs','glasses, plain lenses','sunglasses','make-up','a teaspoon, handle filed down','five hundred German marks','a notebook in code','','no labels in any clothing','no passport','no name']):
        if t: typed(d,(190,y),'- '+t,f,1,k+5)
        if k in(5,8,10): hl.append((180,y-6,190+f.getlength('- '+t)+40,y+72))
        y+=112 if t else 60
    hh=Image.new('L',(w,h)); D=ImageDraw.Draw(hh); [D.rounded_rectangle(b,14,fill=235) for b in hl]; im=press(im,Image.fromarray((np.asarray(hh,np.float32)*np.clip(noise(w,h,40,5)*1.4,.3,1)).astype(np.uint8)),(0,0),(228,196,60),.9); im=ink(im,l,(30,28,32),.45,9,1.0); return cut(im,3)
def note_(lines,seed,w=1100,h=820,col=(232,226,196),fs=120):
    im=paper(w,h,col,seed,.14,.25); l,d=lay((w,h))
    for y in range(150,h,92): d.line((0,y,w,y),fill=70,width=2)
    im=ink(im,l,(90,110,150),.2,seed); l,d=lay((w,h))
    for k,t in enumerate(lines): pen(d,(90+k*14,110+k*fs*1.28),t,F('hand',fs),seed*3+k)
    im=ink(im,l,(26,28,40),.5,seed+1,1.2); return tear(im,'tr' if seed%2 else 'bl',16,8,seed,30)
def ticket():
    w,h=1300,620; im=stock(w,h,(214,180,146),71,.9); l,d=lay((w,h)); d.text((80,60),'BERGEN STASJON',font=F('Montserrat-Bold',72),fill=235); d.text((80,160),'BAGASJEOPPBEVARING',font=F('Montserrat-Medium',44),fill=215); d.line((80,240,w-80,240),fill=220,width=5); d.text((80,280),'2 KOFFERTER',font=F('typed',96),fill=235); d.text((80,440),'Beholdes til utlevering',font=F('Montserrat-Medium',36),fill=180)
    for y in range(20,h,40): d.ellipse((w-190-9,y-9,w-190+9,y+9),fill=230)
    return tear(ink(im,l,(60,28,24),.25,7,.9),'r',5,3,8,20)
def mapsheet():
    """printed road-map look of the same coast: pale sea, folded in eight"""
    a=np.asarray(Image.open(f'{OUT}/map_europe.jpg').convert('RGB'),np.float32); L=a.mean(2)/255; sea=(L<.42)&(a[...,2]>a[...,0]*.80); S=np.asarray(Image.fromarray((sea*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(2)),np.float32)/255; h,w=L.shape; B1=lambda k:np.asarray(Image.fromarray((L*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(k)),np.float32)/255; dt=L-B1(14); lnd=np.clip(.84+.10*(B1(60)-.6)+np.where(dt<-.16,dt*1.5,0),0,1); g=lnd[...,None]*255*np.array((1,.975,.89)); s_=(np.clip(.60+(L-.2)*.55,0,.82))[...,None]*255*np.array((.86,.95,.98)); c=g*(1-S[...,None])+s_*S[...,None]; n=noise(w,h,w/4,5)[...,None]; c*=.97+.05*n
    y,x=np.mgrid[0:h,0:w].astype(np.float32)
    for q in ([x-w*k/4 for k in (1,2,3)]+[y-h/2]): c*=(1-np.exp(-(q/3)**2)*.30-np.exp(-(q/26)**2)*.10)[...,None]; c+=(np.exp(-((q-5)/3)**2)*22)[...,None]
    return tear(Image.fromarray(np.clip(c,0,255).astype(np.uint8)),'',0,0,4,6)

# ---- second version, after looking at a scan of one of her real 1970 forms and at real aged card: flat even stock, crisp cut edges, faint fibres, no burnt rims, no clouds
def cut(im,seed=0,worn=5,m=6,corner=None):
    """scissor or guillotine cut: straight edges, corners rubbed round, maybe one torn-off corner"""
    w,h=im.size; k=3; M=Image.new('L',(w,h),0); d=ImageDraw.Draw(M); d.rounded_rectangle((1,1,w-2,h-2),worn*2,fill=255); a=np.asarray(M.filter(ImageFilter.GaussianBlur(.8)),np.float32)
    P=np.asarray(im.convert('RGB'),np.float32); y,x=np.mgrid[0:h,0:w]; e=np.minimum(np.minimum(x,w-1-x),np.minimum(y,h-1-y)); wh=np.clip(1-e/3.5,0,1)*np.clip(noise(w,h,26,seed)*2-.7,0,1); P=P*(1-.5*wh[...,None])+np.array((240,236,226))*.5*wh[...,None]
    return Image.fromarray(np.dstack([np.clip(P,0,255),a]).astype(np.uint8),'RGBA')
FULL={4:{'dob':'27-11-1943','job':'Verziererin','ank':'30.10.70','fra':'LONDON','til':'OSLO','why':'Handelsverkehr','big':'30 - 10 - 70','hot':'HOTELL NEPTUN'},5:{'hot':'HOTELL HORDAHEIMEN','big':'19 - 11 - 70','rom':'407'}}
def card(i):
    nm,born,adr=WHO[i]; f=FULL.get(i,{}); s=60+i; w,h=2000,1130; col=[(233,228,213),(228,226,212),(235,229,210),(230,227,216),(236,232,220),(231,226,208),(229,226,214)][i]; im=stock(w,h,col,s,1.0,folds=[('x',.5)] if i in(0,3) else [('y',.52)] if i==5 else ())
    l,d=lay((w,h)); b_=lambda z:F('Montserrat-Bold',z); m_=lambda z:F('Montserrat-Medium',z); X0,X1,XM=180,w-40,1068
    for k,t in enumerate(('Trykte bokstaver!','In block letters!','En grand caractères!','In Blockschrift!')): d.text((86,34+k*31),t,font=b_(26),fill=240)
    d.line((60,168,w-40,166),fill=235,width=4); d.line((440,30,440,166),fill=235,width=4); d.line((X0,166,X0,h-30),fill=235,width=6)
    def cell(x,y,t,sm):
        d.text((x,y),t,font=b_(25),fill=240)
        for k,q in enumerate(sm): d.text((x,y+31+k*21),q,font=m_(18),fill=215)
    cell(456,40,'Etternavn og alle fornavn:',('Full name (surname first):','Nom et prénoms:','Vollständiger Name (Zuname zuerst):'))
    R=[(178,'Fødselsdato:',('Date of birth:','Date de naissance:','Geburtsdatum:'),'Fødested:',('Place of birth:','Lieu de naissance:','Geburtsort:')),(292,'Yrke:',('Occupation:','Profession:','Beruf:'),'Hjemsted:',('Permanent address:','Adresse permanente:','Ständiger Wohnsitz:')),(406,'Nasjonalitet:',('Nationality:','Nationalité:','Nationalität:'),'Passnummer:',('Number of passport:','Le numéro du passeport:','Die Nummer des Passes:')),(520,'Dato for ankomst til Skandinavia:',('Date of arrival in Scandinavia:',"Date d'arrivée en Scandinavie:",'Einreisedatum in Skandinavien:'),'Dato for ankomst til Norge:',('Date of arrival in Norway:',"Date d'arrivée en Norvège:",'Einreisedatum in Norwegen:')),(634,'Siste oppholdssted:',('Arrival from what place:','Venant de quel lieu:','Letzter Aufenthaltsort:'),'Neste oppholdssted:',('Place of destination:','Lieu de destination:','Nächster Aufenthaltsort:')),(748,'Hensikt med opphold:',('Motive for visit:','Motif du voyage:','Zweck der Reise:'),'Underskrift:',('Signature:','Unterschrift:'))]
    for y,a,sa,c,sc_ in R: cell(X0+18,y,a,sa); cell(XM+14,y,c,sc_); d.line((X0,y+106,X1,y+104),fill=225,width=3); d.line((XM,y-8,XM,y+104),fill=225,width=3)
    d.text((X0+18,868),'Ankomstdato:',font=b_(25),fill=240); d.text((X0+500,868),'Hotellets (Herbergets, Campingplassens etc.) navn:',font=b_(25),fill=240)
    v=Image.new('L',(760,34),0); ImageDraw.Draw(v).text((0,0),'Meldeskjema for utlending',font=b_(26),fill=235); v=v.rotate(90,expand=True); l.paste(v,(128,230))
    im=ink(im,l,(26,25,28),.06,s,1.1); l,d=lay((w,h)); hf=lambda z:F('hand',z); inkc=[(26,30,74),(24,24,30),(28,36,92)][i%3]; rr=random.Random(s); sur=nm.split()[-1]; giv=' '.join(nm.split()[:-1])
    P=lambda x,y,t,z=70: t and [pen(d,(X_+q,Y_+q*.6),t,hf(int(z*1.16)),s*7+int(y)+int(x)) for X_,Y_ in [(x+rr.uniform(-10,14),y-10+rr.uniform(-5,6))] for q in(0,1.8,3.4)]
    P(880,52,sur+'  '+giv,84); P(XM+290,196,born,74); P(XM+300,300,adr.split(',')[0],58 if len(adr)>18 else 70); ',' in adr and P(XM+330,350,adr.split(',')[1].strip(),58); P(X0+240,428,'belgisch' if i%2==0 else 'Belge',74); P(X0+235,196,f.get('dob'),70); P(X0+190,310,f.get('job'),70); P(X0+500,548,f.get('ank'),70); P(XM+420,548,f.get('ank'),70); P(X0+350,662,f.get('fra'),70); P(XM+370,662,f.get('til'),70); P(X0+340,776,f.get('why'),70)
    x_=XM+230; [pen(d,(x_+q,768),giv[0]+' '+nm.split()[-1],F('hand2',66 if len(nm.split()[-1])>8 else 84),s+5) for q in(0,2.2)]; d.line((x_-10,868,x_+420,846),fill=200,width=4)
    im=ink(im,l,inkc,.14,s+3,1.05); l,d=lay((w,h)); big=f.get('big')
    if big: pen(d,(X0+210,905),big,F('hand2',128),s+8,.75)
    if f.get('rom'): pen(d,(w-230,40),f['rom'],F('hand2',110),s+2,.75)
    a0=rr.uniform(.25,.36)*w; pts=[(a0+q*7.2,h*.80-q*5.6+14*math.sin(q/17)) for q in range(100)]; d.line(pts,fill=150,width=4); d.line([(x+44,y+26) for x,y in pts[6:86]],fill=120,width=3)
    im=ink(im,l,(92,92,98),.38,s+11,.8); L=stamp(f.get('hot','REGISTRERT'),0,0,rr.uniform(-5,4),s,fs=62); return cut(press(im,L,(XM+130,930),(74,72,92),.62),s)
def note_(lines,seed,w=1100,h=820,col=(236,232,216),fs=120):
    im=stock(w,h,col,seed,.8,smudge=2); l,d=lay((w,h))
    for y in range(150,h,92): d.line((0,y,w,y),fill=80,width=2)
    im=ink(im,l,(96,120,160),.12,seed); l,d=lay((w,h))
    for k,t in enumerate(lines): pen(d,(90+k*14,110+k*fs*1.28),t,F('hand',fs),seed*3+k)
    return tear(ink(im,l,(26,28,40),.25,seed+1,1.2),'t',7,5,seed,30)                                      # torn off a pad: only the top edge is ragged
def tape(txt,seed,fs=92,col=(206,206,120)):
    f=F('typed',fs); w=int(sum(f.getlength(c)+4 for c in txt))+130; h=int(fs*1.42); im=stock(w,h,(232,227,208),seed,.6,smudge=0); l,d=lay((w,h)); typed(d,(65,h*.5-fs*.50),txt,f,4,seed); return cut(ink(im,l,(22,22,24),.18,seed,1.05),seed,2)
def strip(txt,seed,fs=60): f=F('typed',fs); w=int(f.getlength(txt))+110; h=int(fs*1.7); im=stock(w,h,(234,230,216),seed,.6,smudge=0); l,d=lay((w,h)); typed(d,(52,h*.5-fs*.5),txt,f,1,seed); return cut(ink(im,l,(34,30,30),.2,seed,.95),seed,2)
def print_(p,w,h,seed,crop,blur,con,**k): return cut(photo(p,w,h,seed,crop,blur,con,border=44,**k),seed,3)
if __name__=='__main__':
    S=f'{OUT}/src'; J={}
    sv=lambda n,im: (im.save(f'{B}/{n}.png',compress_level=4),J.__setitem__(n,im.size))
    for k,(src,cr,bl,sm) in enumerate([('her_0',(.05,.0,.95,.80),2.2,0),('her_1',(.05,.0,.98,.80),1.5,5),('her_2',(.05,0,.95,.8),1.6,0),('her_5',(.05,0,.98,.8),1.8,0),('her_4',(.08,0,.92,.75),1.8,6)]): sv(f'her_{k}',print_(f'{S}/{src}.png',900,1000,k+1,cr,bl,1.0,smear=sm,gam=1.9))
    for k,f in enumerate(['02_isdalen_and_svartediket_dam_undated','04_bergen_station_front_1980','06_street_with_hotell_hordaheimen_wall_1969','10_bryggen_row_two_walkers_undated','08_woman_with_bag_flooded_quay_undated']): sv(f'pl_{k}',print_(f'{S}/{f}.jpg',1200,820,k+30,None,.8,1.15))
    for i in range(7): sv(f'card_{i}',card(i)); sv(f'tape_{i}',tape(WHO[i][0].upper(),i+80)); WHO[i][1] and sv(f'strip_{i}',strip(WHO[i][1]+'?' if i in(1,4) else 'Born in '+WHO[i][1],i+90))
    sv('typed',typedpage()); sv('note_a',note_(['one woman,','at least','eight names'],5)); sv('note_b',note_(['Room 407','paid in cash'],6,1050,700,(238,228,176))); sv('note_c',note_(['Who is she?'],7,1000,430)); sv('ticket',ticket()); sv('map',mapsheet()); sv('date',strip('ISDALEN  29.11.1970',99,70)); sv('unknown',tape('NAME UNKNOWN',99,92)); json.dump(J,open(f'{B}/sizes.json','w'))
