# A Storm class boat of the Royal Norwegian Navy, as the test firings of spring 1970 had it: 36.5 x 6.2 m, long low hull with a raked bow, round 76 mm turret
# forward, small deckhouse with an open bridge, radar dome on a lattice tower, covered 40 mm gun aft, box launchers on the after deck. Shape checked against photographs
# on seaforces.org (P967 Skudd, P975 Odd).
from kit import *
def storm(x,y,z,rz=0,s=1.,roll=2.,foam=True):
    gy=flat('stormgreen',(.105,.115,.090),.62,noise=.18,nscale=1.2); dk=flat('stormdeck',(.052,.058,.058),.75,noise=.2,nscale=2); gl=flat('stormglass',(.01,.012,.014),.12); dm=flat('stormdome',(.085,.10,.115),.5,noise=.1,nscale=3); cv=flat('stormcanvas',(.15,.165,.16),.9,noise=.2,nscale=4); b=MB(); n=48; st=[]
    dz=lambda t:1.75+.30*t+1.35*max(0,t-.45)**1.7*2.0
    for i in range(n+1):
        t=i/n; X=-18.0+36.3*t; w=3.1*(.88+.12*min(1,t/.3))*(1 if t<.55 else max(0,1-((t-.55)/.45)**2.3)); d=dz(t); rk=2.6*max(0,t-.6)**1.4*2.2
        st.append([(X-rk*1.15,w*.30,-.9),(X-rk*.75,w*.74,.05),(X-rk*.35,w*.90,d*.52),(X-rk*.33,w*.96,d*.53),(X,w*1.0,d),(X,w*1.0+.06,d+.02),(X,w*1.0+.06,d+.14),(X,w-.08,d+.14)])
    for a,c in zip(st,st[1:]):
        for k in range(7):
            for g in(1,-1): q=[(a[k][0],g*a[k][1],a[k][2]),(c[k][0],g*c[k][1],c[k][2]),(c[k+1][0],g*c[k+1][1],c[k+1][2]),(a[k+1][0],g*a[k+1][1],a[k+1][2])]; b.quad(q if g>0 else q[::-1],gy)
        b.quad([(a[4][0],-a[4][1],a[4][2]+.02),(c[4][0],-c[4][1],c[4][2]+.02),(c[4][0],c[4][1],c[4][2]+.02),(a[4][0],a[4][1],a[4][2]+.02)],dk)
    e=st[0]; b.quad([(p[0],p[1],p[2]) for p in e[:5]]+[(p[0],-p[1],p[2]) for p in e[:5][::-1]],gy)
    D=lambda X:dz((X+18)/36.3)
    def prism(P,y0,y1,m,tp=.0):
        """outline in side view, drawn across the boat, a little narrower at the top"""
        zl=min(p[1] for p in P); hw=lambda q:1-tp*(q-zl); L=[(p[0],y0*hw(p[1]),p[1]) for p in P]; R=[(p[0],y1*hw(p[1]),p[1]) for p in P]; b.quad(L,m); b.quad(R[::-1],m); [b.quad([L[i],R[i],R[(i+1)%len(P)],L[(i+1)%len(P)]],m) for i in range(len(P))]
    h=D(1.)
    prism([(-3.6,h-.1),(6.9,h),(6.6,h+2.1),(5.2,h+2.25),(-1.2,h+2.05),(-2.6,h+1.0)],-2.15,2.15,gy,.05)                  # deckhouse, sloping down aft
    prism([(1.9,h+2.0),(6.5,h+2.0),(6.15,h+3.35),(5.6,h+3.55),(2.5,h+3.3)],-1.75,1.75,gy,.06); b.box((2.2,-1.45,h+3.3),(4.4,1.45,h+3.75),gy,0)           # wheelhouse and open bridge
    prism([(6.24,h+2.65),(6.42,h+2.62),(6.26,h+3.2),(6.08,h+3.2)],-1.45,1.45,gl,.06)
    for g in(-1,1):
        for X in(2.7,3.9,5.1): b.box((X,g*1.60-.03,h+2.62),(X+.85,g*1.60+.03,h+3.08),gl,0)
    tw=[(-.9,g*.95) for g in(-1,1)]+[(1.5,g*.95) for g in(-1,1)]; zt=h+4.7
    for X,Y in tw: b.cyl((X,Y,h+2.0),(.3+(X-.3)*.42,Y*.42,zt),.06,gy,8)
    for (p,q) in ((0,1),(2,3),(0,2),(1,3)):
        for z0,z1,k0,k1 in ((h+2.0,h+3.35,1.,.71),(h+3.35,zt,.71,.42)): A,B_=tw[p],tw[q]; b.cyl((.3+(A[0]-.3)*k0,A[1]*k0,z0),(.3+(B_[0]-.3)*k1,B_[1]*k1,z1),.035,gy,6); b.cyl((.3+(B_[0]-.3)*k0,B_[1]*k0,z0),(.3+(A[0]-.3)*k1,A[1]*k1,z1),.035,gy,6)
    b.cyl((.3,0,zt-.05),(.3,0,zt+.22),1.0,gy,32); b.cyl((-1.05,0,zt-.4),(-1.05,0,zt+2.5),.10,gy,12); b.box((-1.25,-1.35,zt+2.5),(-.95,1.35,zt+2.68),dk,0); b.cyl((-1.9,0,zt+.1),(-.8,0,zt+.1),.06,gy,8); b.cyl((-1.9,0,zt+.1),(-1.9,0,zt+.9),.09,gy,8)
    b.cyl((-2.3,1.2,h+1.2),(-2.9,1.4,h+9.6),.035,dk,6,.012); b.cyl((3.0,-1.4,h+3.4),(2.7,-1.5,h+8.2),.030,dk,6,.010); b.cyl((1.6,1.5,h+2.2),(1.5,1.5,h+6.4),.025,dk,6,.010)
    f=D(9.6); b.cyl((9.6,0,f-.1),(9.6,0,f+.5),1.25,gy,36); b.cyl((10.5,0,f+1.05),(13.9,0,f+1.50),.085,dk,12,.06); b.cyl((10.3,0,f+1.02),(11.6,0,f+1.2),.16,gy,12)
    f2=D(-5.6); b.cyl((-5.6,0,f2-.1),(-5.6,0,f2+1.15),1.45,cv,32); b.cyl((-5.6,0,f2+1.15),(-5.6,0,f2+1.75),1.45,cv,32,.55); b.cyl((-6.8,.1,f2+1.25),(-9.3,.4,f2+1.65),.07,dk,10)
    for X in range(-17,18,2):
        w=3.1*(.88+.12*min(1,((X+18)/36.3)/.3))*(1 if (X+18)/36.3<.55 else max(0,1-(((X+18)/36.3-.55)/.45)**2.3))-.12
        if w>.3: [b.cyl((X,g*w,D(X)),(X,g*w,D(X)+.95),.022,gy,6) for g in(-1,1)]
    o=b.obj('Storm class boat',.015); R=link(bpy.data.objects.new('Storm',None)); o.parent=R
    for p,r,sc_,m in (((.3,0,zt+1.15),1.28,(1,1,.98),dm),((9.6,0,f+.55),1.25,(1,1,1.02),gy)):
        bpy.ops.mesh.primitive_uv_sphere_add(radius=r,segments=40,ring_count=24,location=p); q=bpy.context.object; q.scale=sc_; q.data.materials.append(m); bpy.ops.object.shade_smooth(); q.parent=R
    for X,g,a in ((-8.6,1,-26),(-8.9,-1,26),(-12.2,1,-26),(-12.4,-1,26),(-15.6,1,-22),(-15.8,-1,22)):             # launch boxes, tilted up and turned outward
        k=MB(); P=[(-1.45,-.45),(-1.45,.45),(-.75,.62),(.85,.62),(1.5,.35),(1.5,-.35),(.85,-.62),(-.75,-.62)]
        L=[(p[0],-.55*(1 if abs(p[1])>.5 else .72),p[1]) for p in P]; Q=[(p[0],.55*(1 if abs(p[1])>.5 else .72),p[1]) for p in P]; k.quad(L,dm); k.quad(Q[::-1],dm); [k.quad([L[i],Q[i],Q[(i+1)%8],L[(i+1)%8]],dm) for i in range(8)]; q=k.obj('Launcher',.03); q.location=(X,g*1.55,D(X)+1.25); q.rotation_euler=(0,math.radians(-14),math.radians(180-a*1. if 0 else a+(0))); q.parent=R
        k=MB(); k.cyl((X,g*1.55,D(X)-.05),(X,g*1.55,D(X)+.8),.42,dk,16); k.obj('Pedestal').parent=R
    if foam:
        fm=flat('foam',(.72,.76,.78),.9,noise=.3,nscale=3); k=MB(); r=random.Random(3)
        for i in range(420):
            t=r.random(); g=r.choice((-1,1)); X=15.5-33*t; w=3.1*(1 if t>.25 else .25+3*t)+r.uniform(-.1,.6)*(1+t); k.cyl((X,g*w,-.05),(X,g*w,.03+r.uniform(0,.12)*(1-t)),r.uniform(.06,.30),fm,7,.03)
        for i in range(200): X=-18-r.uniform(0,9); k.cyl((X,r.uniform(-2.4,2.4),-.04),(X,r.uniform(-2.4,2.4),.04),r.uniform(.08,.35),fm,7,.04)
        k.obj('Foam').parent=R
    R.location=(x,y,z); R.rotation_euler=(math.radians(roll),0,math.radians(rz)); R.scale=(s,)*3; return R
if __name__=='__main__':
    import clay,cv2; bpy.ops.wm.read_factory_settings(use_empty=True); R=storm(0,0,0,foam=False); bpy.context.view_layer.update(); clay.views([o for o in sc().objects if o.type=='MESH'],(0,0,3),f'{ROOT}/look/z.jpg',angs=(-20,40),r=44,z=8,W=760,H=420,lens=40,name='storm',spp=14)
