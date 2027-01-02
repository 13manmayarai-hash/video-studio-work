# The hanging tag: thin stiff manila card after real shipping tags (13 point board, a third of a millimetre; a glued paper ring round the hole; clipped corners; cotton twine looped through the hole in a lark's head).
from kit import *
import bmesh,numpy as np,mathutils
def twine(path,r,mat,parent=None,name='Twine',pitch=.0036):
    """two-ply cotton string along a path: the plies show as a twist, with loose fibres"""
    P=np.array(path,float); Q=[]; n=len(P)
    for i in range(n-1):
        a,b,c,d=P[max(i-1,0)],P[i],P[i+1],P[min(i+2,n-1)]; m=max(4,int(np.linalg.norm(c-b)/.0004))
        for t in np.arange(m)/m: Q.append(.5*((2*b)+(-a+c)*t+(2*a-5*b+4*c-d)*t*t+(-a+3*b-3*c+d)*t**3))
    Q.append(P[-1]); Q=np.array(Q); T=np.gradient(Q,axis=0); T/=np.linalg.norm(T,axis=1)[:,None]+1e-12; s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(Q,axis=0),axis=1))]); u=np.cross(T[0],(0.3,.9,.1)); u/=np.linalg.norm(u); R=18; vs=[]; U=[]
    for k in range(len(Q)):
        u=u-T[k]*(u@T[k]); u/=np.linalg.norm(u); v=np.cross(T[k],u); U.append((u,v))
        for j in range(R): a=6.28318*j/R; w=r*(.70+.34*abs(math.cos(a-3.14159*s[k]/pitch*2)))*(1+.05*math.sin(s[k]*900)); vs.append(Q[k]+(u*math.cos(a)+v*math.sin(a))*w)
    fs=[(k*R+j,k*R+(j+1)%R,(k+1)*R+(j+1)%R,(k+1)*R+j) for k in range(len(Q)-1) for j in range(R)]; me=bpy.data.meshes.new(name); me.from_pydata([tuple(p) for p in vs],[],fs); me.polygons.foreach_set('use_smooth',[True]*len(fs)); me.materials.append(mat); o=link(bpy.data.objects.new(name,me)); o.parent=parent
    from stage import curve; rr=random.Random(len(Q))
    for _ in range(int(s[-1]/.0011)): k=rr.randrange(2,len(Q)-2); u,v=U[k]; a=rr.random()*6.28; e=u*math.cos(a)+v*math.sin(a); l=rr.uniform(.0008,.0026); p=Q[k]+e*r*.9; h=curve([tuple(p),tuple(p+e*l*.6+T[k]*l*.5),tuple(p+e*l*.8+T[k]*l*rr.uniform(.8,1.3))],.000035,mat,'Fibre'); h.parent=parent
    return o
def card(png,W,H,top,s,parent,seed=3):
    m=picture('Hangtag',f'{ROOT}/art/a2/{png}.png',.86,0,spec=.16); N=m.node_tree.nodes; L=m.node_tree.links; b=next(q for q in N if q.type=='BSDF_PRINCIPLED'); t=next(q for q in N if q.type=='TEX_IMAGE'); L.new(t.outputs['Alpha'],b.inputs['Alpha']); hs=N.new('ShaderNodeHueSaturation'); hs.inputs['Saturation'].default_value=.80; hs.inputs['Value'].default_value=1.10; L.new(t.outputs['Color'],hs.inputs['Color']); L.new(hs.outputs[0],b.inputs['Base Color'])
    tc=N.new('ShaderNodeTexCoord'); n1=N.new('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=1500; n1.inputs['Detail'].default_value=4; n2=N.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=260; n2.inputs['Detail'].default_value=5; [L.new(tc.outputs['Object'],q.inputs['Vector']) for q in (n1,n2)]; ad=N.new('ShaderNodeMath'); ad.operation='ADD'; L.new(n1.outputs[0],ad.inputs[0]); L.new(n2.outputs[0],ad.inputs[1]); bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.55; bp.inputs['Distance'].default_value=.00020; L.new(ad.outputs[0],bp.inputs['Height']); bw=N.new('ShaderNodeRGBToBW'); L.new(t.outputs['Color'],bw.inputs[0]); b0=N.new('ShaderNodeBump'); b0.inputs['Strength'].default_value=.75; b0.inputs['Distance'].default_value=.00030; L.new(bw.outputs[0],b0.inputs['Height']); L.new(b0.outputs[0],bp.inputs['Normal']);        # type pressed into the card, creases and fibres stand in the light L.new(bp.outputs[0],b.inputs['Normal'])
    bm=bmesh.new(); nx,ny=48,80; uvl=bm.loops.layers.uv.new('UVMap'); V=[[bm.verts.new(((i/nx-.5)*W,0,(j/ny-1)*H+top)) for j in range(ny+1)] for i in range(nx+1)]
    for i in range(nx):
        for j in range(ny): f=bm.faces.new((V[i][j],V[i+1][j],V[i+1][j+1],V[i][j+1]))
    cx,cz=W*.1667,H*.1034                                            # clipped corners, cut through the card
    for sg in (-1,1): no=Vector((sg*cz,0,cx)).normalized(); geo=bm.verts[:]+bm.edges[:]+bm.faces[:]; bmesh.ops.bisect_plane(bm,geom=geo,plane_co=Vector((sg*(W/2-cx),0,top)),plane_no=no,clear_outer=True)
    for f in bm.faces:
        f.smooth=True
        for l in f.loops: c=l.vert.co; l[uvl].uv=(c.x/W+.5,(c.z-top)/H+1)
    for v in bm.verts:                                               # stiff card: almost flat, one soft bow, one corner once folded and pressed back, tiny waves at the lower edge
        x,z=v.co.x/W,(v.co.z-top)/H+1; y=.0026*s*(4*x*x-.4)*(1-.6*z)+.0016*s*math.sin(z*2.6+.3)+.0005*s*mathutils.noise.noise(Vector((x*3,z*4,seed))); k=(-x*.85+(.17-z)*1.55)-.50; y-=max(0,k)*.030*s; k2=(x*.9+(.10-z)*1.3)-.475; y+=max(0,k2)*.022*s; v.co.y=y
    me=bpy.data.meshes.new('Tag'); bm.to_mesh(me); bm.free(); me.materials.append(m); ed=flat('TagEdge',(.50,.40,.27),.95,noise=.3,nscale=900); me.materials.append(ed); o=link(bpy.data.objects.new('Tag',me)); q=o.modifiers.new('s','SOLIDIFY'); q.thickness=.00036*s; q.offset=0; q.material_offset_rim=1; q.use_even_offset=True; q=o.modifiers.new('e','EDGE_SPLIT'); q.split_angle=math.radians(40); o.parent=parent; return o
def ring(s,parent,y0):
    """the glued paper ring, front and back: a punched washer of darker board, slightly crooked, its edge a little lifted"""
    mt=flat('TagRing',(.29,.115,.055),.9,noise=.22,nscale=240,bump=.45,spec=.15); vs=[]; fs=[]; R=96; pr=((.0039,0),(.0039,.00022),(.0042,.00027),(.0084,.00027),(.0087,.00022),(.0087,0))
    for r,h in pr:
        for j in range(R): a=6.28318*j/R; w=1+(.010*math.sin(a*3+1)+.006*math.sin(a*7)) if r>.006 else 1; vs.append(((r*w*math.cos(a)+.0002)*s,-h*s,(r*w*math.sin(a)-.0002)*s))
    for i in range(len(pr)-1):
        for j in range(R): fs.append((i*R+j,i*R+(j+1)%R,(i+1)*R+(j+1)%R,(i+1)*R+j))
    for sg in (1,-1): me=bpy.data.meshes.new('Ring'); me.from_pydata([(x,y*sg,z) for x,y,z in vs],[],fs); me.materials.append(mt); me.polygons.foreach_set('use_smooth',[True]*len(fs)); me.set_sharp_from_angle(angle=math.radians(35)); o=link(bpy.data.objects.new('Ring',me)); o.parent=parent; o.location=(0,y0-sg*.00018*s,0)
def rig(png,s=1.,parent=None,tie=None):
    """tag, ring and string under one pivot at the hole. tie: where the string's two ends go, in the pivot's space"""
    H=.201*s; W=H*1300/2320; top=.0187*s; piv=link(bpy.data.objects.new('TagPivot',None)); piv.parent=parent; c=card(png,W,H,top,s,piv); z=1-.0187*s/H; y0=.0026*s*(-.4)*(1-.6*z)+.0016*s*math.sin(z*2.6+.3); c.location.y=-y0; ring(s,piv,0.); k=.001*s; e=18.7; tp=Vector(tie or (.004,.004,.115*s))/k
    half=[(-.9,1.2,e+30),(-1.1,1.0,e+9),(-1.5,1.3,e+2.5),(-1.7,1.5,e-3),(-1.6,1.5,8),(-1.5,.9,3.0),(-1.7,-.6,2.6),(-2.2,-1.25,5.2),(-2.9,-1.35,11),(-3.3,-1.3,e-2),(-3.0,-1.5,e+2.2),(-1.9,-1.9,e+4.9),(0,-2.05,e+5.9)]; mir=[(-x,y,z) for x,y,z in half[:-1]][::-1]; A=[tuple(tp+Vector((-.5,0,0))),tuple(tp*.62+Vector((-.8,.6,e*.38)))]; B=[tuple(tp*.62+Vector((.8,.6,e*.38))),tuple(tp+Vector((.5,0,0)))]
    st=flat('TagTwine',(.44,.37,.26),.95,noise=.25,nscale=1400,bump=.6,spec=.1); twine([tuple(Vector(p)*k) for p in A+half+mir+B],.00062*s,st,piv); return piv
