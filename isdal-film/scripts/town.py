# Bergen outside: harbour, hotel front, taxi, fog street, coast, cemetery. SHOT is the shot number.
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from rooms import *
import street
def sea(x0,x1,y0,y1,z=-1.3,chop=.35,col=(.012,.020,.024),name='Sea'):
    m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=N['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=.07; b.inputs['IOR'].default_value=1.33; tc=N.new('ShaderNodeTexCoord'); acc=None
    for s,h,st in ((.55,.10,(1,1.9,1)),(2.6,.028,(1,1.6,1)),(11,.006,(1,1,1))):
        mp=N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value=st; n=N.new('ShaderNodeTexNoise'); n.noise_dimensions='4D'; n.inputs['Scale'].default_value=s; n.inputs['Detail'].default_value=3; n.inputs['W'].default_value=0; n.inputs['W'].keyframe_insert('default_value',frame=1); n.inputs['W'].default_value=.5+s*.03; n.inputs['W'].keyframe_insert('default_value',frame=97); L.new(tc.outputs['Object'],mp.inputs[0]); L.new(mp.outputs[0],n.inputs['Vector']); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=1; bp.inputs['Distance'].default_value=h*chop*3; L.new(n.outputs[0],bp.inputs['Height'])
        if acc: L.new(acc,bp.inputs['Normal'])
        acc=bp.outputs[0]
    L.new(acc,b.inputs['Normal']); linear(m.node_tree); q=MB(); q.quad([(x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)],m); return q.obj(name)
def railing(x0,x1,y,z=0,h=1.05,step=1.7,m=None):
    """two rail tubular harbour railing, like the 1970s quay photo"""
    m=m or flat('railp',(.10,.13,.125),.42,noise=.35,nscale=35,bump=.25); b=MB(); n=int((x1-x0)/step)
    for i in range(n+1): x=x0+i*step; b.cyl((x,y,z),(x,y,z+h),.026,m,16); b.cyl((x,y,z),(x,y,z+.02),.07,m,20)
    b.cyl((x0,y,z+h),(x0+n*step,y,z+h),.028,m,16); b.cyl((x0,y,z+h*.52),(x0+n*step,y,z+h*.52),.021,m,14); o=b.obj('Railing',smooth=True); return o
def gables(y,x0,n,seed=2,z=-.4,lit=.35,scale=1.,w0=5.2):
    """a row of old Bergen wharf houses, no two alike: lapped boards, hoist beams and loading doors, patched roofs, uneven windows, lamps along the quay"""
    rr=random.Random(seed*7+1); C=[(.36,.10,.055),(.50,.30,.11),(.56,.53,.45),(.30,.085,.055),(.20,.22,.20),(.52,.46,.34),(.42,.20,.10)]; b=MB(); tr=pbr('white_planks_clean',1.3,(.60,.58,.52),rough=.8,key='gtr'); tk=pbr('white_planks_clean',1.3,(.10,.13,.11),rough=.8,key='gtk'); rf=[pbr('clay_roof_tiles_02',.5,c,rough=.8,key=f'grf{i}') for i,c in enumerate(((.24,.13,.10),(.13,.13,.14),(.20,.16,.13)))]; dk=flat('gwin',(.012,.015,.02),.12)
    wm=[flat(f'gwarm{i}',c,.5,emit=e,ecol=c) for i,(c,e) in enumerate((((1,.56,.24),2.6),((1,.66,.36),1.5),((1,.48,.18),.9),((.95,.74,.50),.55)))]; st=pbr('old_stone_wall',.5,(.30,.30,.30),rough=.8,key='gst'); wd=pbr('wood_plank_wall',.9,(.16,.12,.09),rough=.7,key='gwd'); x=x0; last=-1
    for k in range(n):
        w=w0*rr.choice((.72,.86,1.,1.12,1.3))*rr.uniform(.95,1.05)*scale; h=rr.uniform(5.2,9.0)*scale; r_=w*rr.uniform(.42,.74); ci=rr.choice([c for c in range(7) if c!=last]); last=ci; ms=[pbr('white_planks_clean',.8,tuple(v*q for v in C[ci]),rough=.85,key=f'gb{ci}_{i}') for i,q in enumerate((1.,.84,1.13))]; d=7.; yy=y+rr.uniform(-.25,.9); T=tr if rr.random()<.65 else tk; lean=rr.uniform(-.05,.05)*scale
        half=lambda zq:w/2 if zq<=h else w/2*(1-(zq-h)/r_); cx0=x+w/2; zq=.55; bh=.19*scale
        b.box((x-.05,yy-.06,z),(x+w+.05,yy+d,z+.55),st,0); b.box((x,yy+.03,z+.5),(x+w,yy+d,z+h),ms[1],2)
        while zq<h+r_-.1:                                          # lapped boards, each catching its own edge of light
            q=half(zq); o=lean*zq/h; m=ms[0] if rr.random()<.6 else ms[rr.randint(0,2)]; b.box((cx0-q+o,yy-.012,z+zq),(cx0+q+o,yy+.10,z+zq+bh-.012),m,0,taper=None); b.box((cx0-q+o,yy-.045,z+zq),(cx0+q+o,yy,z+zq+.035),m,0); zq+=bh
        for s in(-1,1):
            X=cx0+s*(w/2+.38); a=(cx0,z+h+r_+.14); c=(X,z+h-.36); b.quad([(a[0],yy-.42,a[1]),(c[0],yy-.42,c[1]),(c[0],yy+d,c[1]),(a[0],yy+d,a[1])],rf[k%3],[(0,0),(4,0),(4,d),(0,d)]); b.quad([(a[0],yy-.43,a[1]-.02),(c[0],yy-.43,c[1]-.02),(c[0],yy-.43,c[1]-.26),(a[0],yy-.43,a[1]-.28)],T)
            b.box((cx0+s*w/2-.09,yy-.06,z+.5),(cx0+s*w/2+.09,yy+.05,z+h),T,2)
        kind=rr.choice(('loft','loft','plain','tall')); fl=max(2,int((h-.9)/(2.05*scale))); cols=max(2,int(w/(1.55*scale))); 
        def win(cx,zz,ww,hh,p):
            b.box((cx-ww-.10,yy-.075,zz-hh-.10),(cx+ww+.10,yy-.01,zz+hh+.12),T,2); on=rr.random()<p; m=rr.choice(wm) if on else dk; b.box((cx-ww,yy-.09,zz-hh),(cx+ww,yy-.07,zz+hh),m,2); bars=rr.choice((1,2)); b.box((cx-.028,yy-.11,zz-hh),(cx+.028,yy-.085,zz+hh),T,2); [b.box((cx-ww,yy-.11,zz-hh+2*hh*(i+1)/(bars+1)-.022),(cx+ww,yy-.085,zz-hh+2*hh*(i+1)/(bars+1)+.022),T,0) for i in range(bars)]
            if on and rr.random()<.55: b.box((cx-ww,yy-.095,zz-hh),(cx-ww*.66,yy-.088,zz+hh),dk,2); b.box((cx+ww*.72,yy-.095,zz-hh),(cx+ww,yy-.088,zz+hh),dk,2)     # curtains drawn aside
            if kind=='plain' and rr.random()<.5: [b.box((cx+s*(ww+.13)-(.0 if s>0 else .34),yy-.07,zz-hh),(cx+s*(ww+.13)+(.34 if s>0 else .0),yy-.03,zz+hh),tk,2) for s in(-1,1)]
        for f in range(fl):
            zz=z+1.75*scale+f*(h-1.1)/fl; p=lit*rr.choice((.3,1.,1.5)) if f else lit*.8
            for c in range(cols):
                cx=x+w*(c+.5)/cols+rr.uniform(-.05,.05); 
                if kind=='loft' and cols>=3 and c==cols//2: b.box((cx-.62*scale,yy-.07,zz-.85*scale),(cx+.62*scale,yy-.02,zz+.72*scale),wd,2); b.box((cx-.70*scale,yy-.08,zz+.72*scale),(cx+.70*scale,yy-.01,zz+.84*scale),T,0); continue
                if rr.random()<.10: continue
                win(cx,zz,(.36 if kind!='tall' else .30)*scale,(.52 if kind!='tall' else .74)*scale,p)
        if r_>2.0*scale: win(cx0,z+h+r_*.30,.32*scale,.42*scale,lit*.6)
        if kind=='loft' or rr.random()<.4: b.box((cx0-.09,yy-1.25,z+h+r_*.66),(cx0+.09,yy,z+h+r_*.66+.18),wd,1); b.cyl((cx0,yy-1.1,z+h+r_*.66),(cx0,yy-1.1,z+h+r_*.66-.5),.02,dk,6)
        x+=w+rr.choice((.10,.10,.14,1.3))*scale
    for i in range(max(2,int((x-x0)/9))):                              # lamps on the quay in front, and their light on the boards
        lx=x0+4.5+i*9+rr.uniform(-1.,1.); b.cyl((lx,y-2.2,z),(lx,y-2.2,z+3.6),.05,dk,8); b.cyl((lx,y-2.2,z+3.55),(lx,y-2.2,z+3.9),.16,wm[0],10,.22); point((lx,y-1.9,z+3.5),520*scale,(1,.62,.28),.15)
    return b.obj('Gables')
def boat(x,y,z,rz=0,s=1.):
    """small wooden fishing boat with a wheelhouse"""
    hl=pbr('white_planks_clean',1.,(.58,.58,.54),rough=.6,key='hull'); dk=flat('hulld',(.03,.05,.045),.5); wd=pbr('wood_plank_wall',.9,(.40,.30,.22),rough=.6,key='deck'); b=MB(); n=26; pr=[(0,-.5),(.55,-.38),(.85,0),(1.,.62)]
    st=[]; 
    for i in range(n+1): t=i/n; half=1.35*(1-abs(2*t-1)**2.6*(.96 if t>.5 else .55)); shr=.55*(2*t-1)**2*(1.3 if t>.5 else .6); st.append([( (t-.5)*8.2,half*u,w+shr*(w>0.1)) for u,w in pr])
    for a,c in zip(st,st[1:]):
        for k in range(3):
            for g in (1,-1): b.quad([(a[k][0],g*a[k][1],a[k][2]),(c[k][0],g*c[k][1],c[k][2]),(c[k+1][0],g*c[k+1][1],c[k+1][2]),(a[k+1][0],g*a[k+1][1],a[k+1][2])],dk if k<2 else hl,[(a[k][0],k*.4),(c[k][0],k*.4),(c[k][0],k*.4+.4),(a[k][0],k*.4+.4)])
        b.quad([(a[3][0],-a[3][1],a[3][2]-.15),(c[3][0],-c[3][1],c[3][2]-.15),(c[3][0],c[3][1],c[3][2]-.15),(a[3][0],a[3][1],a[3][2]-.15)],wd,[(a[3][0],-1),(c[3][0],-1),(c[3][0],1),(a[3][0],1)])
    b.box((-2.3,-.75,.45),(-.7,.75,2.15),hl,2); b.box((-2.45,-.88,2.15),(-.5,.88,2.25),dk,0); gl=flat('bwin',(.02,.03,.04),.08); b.box((-.70,-.6,1.45),(-.685,.6,1.95),gl,0)
    for g in(-1,1): b.box((-2.1,g*.75-.01,1.45),(-.95,g*.75+.01,1.95),gl,0)
    b.cyl((1.3,0,.5),(1.3,0,4.6),.06,wd,12); b.cyl((-2.6,0,2.2),(-2.6,0,3.6),.035,wd,10); b.cyl((1.3,0,4.4),(3.9,0,1.15),.010,dk,6); b.cyl((1.3,0,4.4),(-2.6,0,3.5),.010,dk,6); o=b.obj('Boat'); o.location=(x,y,z); o.rotation_euler=(math.radians(1.5),math.radians(-.6),math.radians(rz)); o.scale=(s,)*3; return o
def quay(night=False,lit=.3):
    """stone quay edge at y=0, water beyond, warehouses across"""
    street.random.seed(4); g=street.ground(9,.0,-9.0,.03); wl=pbr('old_stone_wall',.4,(.42,.42,.43),rough=.7,key='qs'); b=MB(); b.box((-14,0,-1.6),(14,.62,.10),wl,0); b.obj('Quay edge',.03); sea(-60,60,.5,70); gables(21,-27,11,2,-1.0,lit); 
    ql=pbr('old_stone_wall',.4,(.30,.30,.31),rough=.6,key='qs2'); b=MB(); b.box((-40,19.4,-1.7),(40,22,-1.0),ql,0); b.obj('Far quay'); hill=flat('hill',(.035,.045,.045),1,noise=.4,nscale=.6); b=MB(); P=[(-70,38),(-45,44),(-20,40),(5,46),(30,42),(70,44)]; H=[9,15,20,14,18,11]
    for (a,ya),(c,yc),h0,h1 in zip(P,P[1:],H,H[1:]):
        n=10
        for i in range(n): t0,t1=i/n,(i+1)/n; f=lambda t:(a+(c-a)*t,ya+(yc-ya)*t,h0+(h1-h0)*t+1.2*math.sin(t*9+a)); p,q=f(t0),f(t1); b.quad([(p[0],p[1],-2),(q[0],q[1],-2),q,p],hill)
    b.obj('Hill')
def bollard(x,y): 
    ir=pbr('rusty_painted_metal',1.2,(.22,.21,.20),rough=.5,key='iron2'); o=lathe([(.17,0),(.17,.03),(.12,.06),(.11,.34),(.16,.40),(.17,.46),(.10,.52),(0,.53)],ir,32,'Bollard'); o.location=(x,y,.10); return o
def facade():
    """white rendered Bergen hotel after the 1970s street photo: tall windows with shallow arched tops, shop front base, canopy and sign. front plane y=0, street towards -y"""
    pl=pbr('white_plaster_02',.35,(.66,.64,.58),rough=.9,key='hpl'); bs=pbr('castle_brick_07',.45,(.30,.30,.30),rough=.7,key='hbs'); fr=flat('hfr',(.035,.040,.038),.45,noise=.2,bump=.2); gl=flat('hgl',(.010,.014,.02),.05,spec=.8); wm=[street.room_mat(1,e_) for e_ in (7.,9.,5.)]; wd=pbr('rosewood_veneer1',.9,(.55,.40,.32),rough=.35,coat=.25,key='cw'); br=flat('hbrass',(.55,.38,.14),.28,1,noise=.15); b=MB(); rr=random.Random(5); X0,X1=-7.5,7.5; H=13.
    cols=[-6,-3.9,-1.9,1.9,3.9,6]; hw=.56; T=.28
    b.box((X0,0,0),(-1.05,T,.62),bs,0); b.box((1.05,0,0),(X1,T,.62),bs,0); zf=[(.62,2.75)]+[(4.0+k*2.9,5.85+k*2.9) for k in range(3)]
    def strips(a,c,z0,z1,holes):
        xs=[a]+[v for x in holes for v in (x-hw,x+hw)]+[c]
        for l,r in zip(xs[::2],xs[1::2]): b.box((l,0,z0),(r,T,z1),pl,0)
    z=.62
    for i,(a,c) in enumerate(zf):
        ho=cols if i else cols; 
        if a>z: b.box((X0,0,z),(X1,T,a),pl,0) if i else None
        if i==0: strips(X0,-1.05,a,c,[x for x in cols if x<0]); strips(1.05,X1,a,c,[x for x in cols if x>0])
        else: strips(X0,X1,a,c,cols+[0] if False else sorted(cols+[0.]))
        z=c
        for x in (cols if i==0 else sorted(cols+[0.])):
            k=8                                                   # shallow arch over each window
            for j in range(k):
                u0,u1=-hw+2*hw*j/k,-hw+2*hw*(j+1)/k; g=lambda u:c-.16*(u/hw)**2; b.quad([(x+u0,0,g(u0)),(x+u1,0,g(u1)),(x+u1,0,c+.01),(x+u0,0,c+.01)],pl); b.quad([(x+u0,0,g(u0)),(x+u1,0,g(u1)),(x+u1,T,g(u1)),(x+u0,T,g(u0))],pl)
            on=rr.random()<(.7 if i==0 else .42); y=.16; q=wm[rr.randrange(3)] if on else gl; b.quad([(x-hw,y+.02,a),(x+hw,y+.02,a),(x+hw,y+.02,c),(x-hw,y+.02,c)],q)
            for l,r_,p,o_ in ((x-hw,x-hw+.06,a,c),(x+hw-.06,x+hw,a,c),(x-.035,x+.035,a,c),(x-hw,x+hw,a,a+.07),(x-hw,x+hw,c-.20,c),(x-hw,x+hw,a+(c-a)*.62,a+(c-a)*.62+.05)): b.box((l,y-.04,p),(r_,y+.015,o_),fr,2)
            if on:
                for s in (-1,1): b.box((x+s*hw*.95-(.20 if s>0 else 0),y+.004,a+.05),(x+s*hw*.95+(0 if s>0 else .20),y+.018,c-.1),flat('hlace',(.5,.40,.28),1) if False else bs if False else pl,2)
            b.box((x-hw-.08,-.07,a-.09),(x+hw+.08,.03,a),bs,0)
    b.box((X0,0,z),(X1,T,H),pl,0); b.box((X0,-.10,3.25),(X1,.05,3.42),bs,0); b.box((X0,-.22,H-.35),(X1,.05,H),pl,0); b.box((-1.05,0,2.75),(1.05,T,4.0),pl,0)
    b.box((-1.05,.25,0),(-.92,.35,2.75),wd,2); b.box((.92,.25,0),(1.05,.35,2.75),wd,2); b.box((-1.05,.25,2.30),(1.05,.35,2.38),wd,0); b.quad([(-.92,.30,2.38),(.92,.30,2.38),(.92,.30,2.75),(-.92,.30,2.75)],wm[1])
    for s in(-1,1): x0,x1=(-.92,-.01) if s<0 else (.01,.92); b.box((x0,.27,0),(x0+.11,.33,2.30),wd,2); b.box((x1-.11,.27,0),(x1,.33,2.30),wd,2); b.box((x0,.27,0),(x1,.33,.34),wd,0); b.box((x0,.27,2.18),(x1,.33,2.30),wd,0); b.quad([(x0+.11,.30,.34),(x1-.11,.30,.34),(x1-.11,.30,2.18),(x0+.11,.30,2.18)],wm[1]); X=.08*s; b.cyl((X,.22,.75),(X,.22,1.45),.014,br,12)
    b.box((-1.5,-1.15,2.86),(1.5,.0,3.00),fr,0); b.box((-1.52,-1.17,2.84),(1.52,-1.13,3.02),br,0); b.box((-1.05,-.02,0),(1.05,.30,.09),bs,0)
    o=b.obj('Hotel front'); cu=bpy.data.curves.new('sign','FONT'); cu.body='HOTELL HORDAHEIMEN'; cu.font=bpy.data.fonts.load(F_('Montserrat-SemiBold')); cu.size=.46; cu.extrude=.035; cu.bevel_depth=.004; cu.align_x='CENTER'; cu.space_character=1.12; m=flat('signlit',(.70,.62,.44),.4,emit=2.6,ecol=(1,.72,.40)); cu.materials.append(m); t=link(bpy.data.objects.new('Sign',cu)); t.location=(0,-.09,3.50); t.rotation_euler=(math.radians(90),0,0); return o
def F_(n):
    import glob; c=glob.glob(f'{ROOT}/fonts/**/{n}*',recursive=True) or glob.glob(f'{ROOT}/fonts/**/Montserrat*',recursive=True); return c[0]
def pavement(y0,y1,x0=-9,x1=9):
    b=MB(); st=pbr('concrete_pavement',.5,(.34,.34,.35),rough=.45,key='pav'); kb=pbr('castle_brick_07',.6,(.32,.32,.33),rough=.5,key='kerb'); b.box((x0,y0,-.1),(x1,y1,.0),st,0); b.box((x0,y0-.14,-.1),(x1,y0,.012),kb,0); b.obj('Pavement',.01)
if __name__=='__main__':
    out,W_,H_,SPP,FR,SHOT=args(); S=int(SHOT)
    if S==57: root,sk=her.outfit(3,.42,30.); world((.55,.66,.80),.55); random.seed(5)
    elif S==90: root,sk=her.outfit(4,.42,34.); world((.20,.30,.46),.12); random.seed(5)
    elif S==93: root,sk=her.coat(.42,30.); world((.16,.24,.38),.25); random.seed(5)
    else: begin(); world((.30,.42,.60),.25)
    import town2; town2.build(S,sys.modules['__main__'],locals())
