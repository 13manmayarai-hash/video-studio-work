# Used banknotes as thin cloth-like paper: loose ones with creases and a folded, clipped bundle. Same notes in every shot with money.
from kit import *
import mathutils
_nm={}
def nmat(i):
    if i in _nm: return _nm[i]
    m=bpy.data.materials.new(f'Note{i}'); m.use_nodes=True; N=m.node_tree.nodes; L=m.node_tree.links; b=N['Principled BSDF']; uv=N.new('ShaderNodeTexCoord'); t=N.new('ShaderNodeTexImage'); t.image=img(f'{ROOT}/art/note_{i}.jpg','sRGB'); t.extension='EXTEND'; L.new(uv.outputs['UV'],t.inputs[0]); mu=N.new('ShaderNodeMix'); mu.data_type='RGBA'; mu.blend_type='MULTIPLY'; mu.inputs[0].default_value=1; mu.inputs[7].default_value=(1.25,1.25,1.25,1); mu.clamp_result=False; L.new(t.outputs[0],mu.inputs[6]); L.new(mu.outputs[2],b.inputs['Base Color']); b.inputs['Roughness'].default_value=.86; b.inputs['Specular IOR Level'].default_value=.18; b.inputs['Sheen Weight'].default_value=.15
    h=N.new('ShaderNodeTexImage'); h.image=img(f'{ROOT}/art/note_h{i}.jpg','Non-Color'); L.new(uv.outputs['UV'],h.inputs[0]); bu=N.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.8; bu.inputs['Distance'].default_value=.0009; L.new(h.outputs[0],bu.inputs['Height']); L.new(bu.outputs[0],b.inputs['Normal']); _nm[i]=m; return m
nz=lambda x,y,s,k: mathutils.noise.noise(Vector((x*s+k*3.7,y*s-k*1.3,k*.61)))
def _mesh(P,nx,ny,m,name,flipu=False):
    vs=[P[i,j] for j in range(ny+1) for i in range(nx+1)]; fs=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]; me=bpy.data.meshes.new(name); me.from_pydata(vs,[],fs); u=me.uv_layers.new()
    for l in me.loops: k=l.vertex_index; u.data[l.index].uv=((k%(nx+1))/nx,(k//(nx+1))/ny)
    me.materials.append(m); me.polygons.foreach_set('use_smooth',[True]*len(fs)); o=link(bpy.data.objects.new(name,me)); s=o.modifiers.new('s','SOLIDIFY'); s.thickness=.00012; s.offset=0; return o
def loose(i,loc,rz,seed=0,w=.156,h=.078,cup=.006,vee=.006,dog=0,tilt=(0,0)):
    """one tired note: remembers being folded in half and quarters, edges wander, a corner may be turned over (dog 1..4)"""
    nx,ny=104,52; P={}; r=random.Random(seed)
    for a in range(nx+1):
        for b in range(ny+1):
            u,v=a/nx,b/ny; e=min(u,1-u)*w; e2=min(v,1-v)*h; x=(u-.5)*w+.0006*nz(v,seed,9,1)*(e<.004); y=(v-.5)*h+.0006*nz(u,seed,14,2)*(e2<.004)
            z=vee*(1-abs(u-.5)*2)*.9+vee*.35*(1-min(1,abs(abs(u-.5)-.25)*8))-vee*.35*(1-min(1,abs(v-.5)*5))*(1 if seed%2 else -1)+cup*((v-.5)*2)**2*(.6+.8*u)+cup*.8*((u-.5)*2)**2+.0022*nz(u*2,v,2.2,seed)+.0009*nz(u*2,v,7,seed+5)
            P[a,b]=[x,y,z]
    if dog:                                                        # corner folded over
        cx,cy=(-1,-1) if dog==1 else (1,-1) if dog==2 else (1,1) if dog==3 else (-1,1); c0=Vector((cx*w/2,cy*h/2)); n=Vector((cx*.62,cy*.78)).normalized(); D=c0.dot(n)-.017
        for k,p in P.items():
            q=Vector((p[0],p[1])).dot(n)-D
            if q>0: R=.0016; th=min(math.pi,q/R); off=R*math.sin(th)-(max(0,q-math.pi*R)); p[0]+=n.x*(off-q); p[1]+=n.y*(off-q); p[2]+=R*(1-math.cos(th))
    zm=min(p[2] for p in P.values()); 
    for p in P.values(): p[2]-=zm
    o=_mesh({k:tuple(p) for k,p in P.items()},nx,ny,nmat(i),f'Loose note {i}'); o.location=(loc[0],loc[1],loc[2]+.0004); o.rotation_euler=(math.radians(tilt[0]),math.radians(tilt[1]),math.radians(rz)); return o
def bundle(kinds,loc,rz,seed=0,w=.156,h=.078,clip=True):
    """notes folded in half together round a soft spine, springing open, held by a steel paper clip"""
    e=link(bpy.data.objects.new('Bundle',None)); n=len(kinds); t=.00055
    for k,i in enumerate(kinds):                                  # k=0 is the innermost
        nx,ny=120,40; R=.0022+k*t; P={}; r=random.Random(seed*31+k); sk=r.uniform(-.0035,.0035); sy=r.uniform(-.0022,.0022); ang=r.uniform(-.018,.018); open_=.10+.020*k*r.uniform(.6,1.3); L_=w/2+sk-math.pi*R/2
        for a in range(nx+1):
            for b in range(ny+1):
                s=(a/nx)*w; v=b/ny; y=(v-.5)*h+sy; m=.0011*nz(a/nx*3,v,3,seed+k)
                if s<L_: x=-(L_-s); z=-R+0*m; x_=x; z_=z+abs(m)*.6
                elif s<L_+math.pi*R: th=(s-L_)/R; x_=R*math.sin(th); z_=-R*math.cos(th)
                else: q=s-L_-math.pi*R; x_=-q*math.cos(open_*.35); z_=R+q*math.sin(open_)*.62*(.55+.45*(q/(w/2)))+m*(q/(w/2))
                P[a,b]=(x_*math.cos(ang)-y*math.sin(ang),x_*math.sin(ang)+y*math.cos(ang),z_+.0022+n*t)
        o=_mesh(P,nx,ny,nmat(i),f'Folded note {k}'); o.parent=e
    if clip:
        st=flat('ClipSteel',(.42,.41,.39),.32,1,noise=.4,nscale=300); cu=bpy.data.curves.new('clip','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.00055; sp=cu.splines.new('BEZIER'); zt=.0062+2*n*t; pts=[(-.010,-.0045,.0002),(.0015,-.0045,.0002),(.0040,0,.004),(.0015,.0045,zt),(-.020,.0045,zt+.0006),(-.0235,.0010,zt+.0008),(-.020,-.0025,zt+.0006),(-.004,-.0025,zt)]
        sp.bezier_points.add(len(pts)-1)
        for bp,p in zip(sp.bezier_points,pts): bp.co=p; bp.handle_left_type=bp.handle_right_type='AUTO'
        cu.materials.append(st); c=link(bpy.data.objects.new('Paper clip',cu)); c.parent=e; c.location=(0,.014,0)
    e.location=loc; e.rotation_euler=(0,0,math.radians(rz)); return e
def stand(loc,rz=0,up=.085):
    """turned beech wig stand: round foot, thin stem"""
    w=pbr('dark_wood',5,(.80,.52,.30),rough=.6,coat=.3,key='wigstand'); prof=[(0,0),(.074,0),(.077,.004),(.076,.011),(.066,.015),(.030,.020),(.016,.028),(.0125,.042),(.0155,.054),(.0125,.066),(.013,up+.03),(.020,up+.055),(0,up+.056)]; n=64; vs=[(r*math.cos(6.28318*j/n),r*math.sin(6.28318*j/n),z) for r,z in prof for j in range(n)]; fs=[(i*n+j,i*n+(j+1)%n,(i+1)*n+(j+1)%n,(i+1)*n+j) for i in range(len(prof)-1) for j in range(n)]; me=bpy.data.meshes.new('WigStand'); me.from_pydata(vs,[],fs); me.materials.append(w); me.polygons.foreach_set('use_smooth',[True]*len(fs)); u=me.uv_layers.new()
    for l in me.loops: k=l.vertex_index; u.data[l.index].uv=((k%n)/n*.4,prof[k//n][1]*2+prof[k//n][0]*2)
    o=link(bpy.data.objects.new('Wig stand',me)); b=o.modifiers.new('b','SUBSURF'); b.levels=b.render_levels=1; o.location=loc; return o
