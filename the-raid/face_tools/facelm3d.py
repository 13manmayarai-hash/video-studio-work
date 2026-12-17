# Dec 17: lift the front-view landmarks of the code-built head to 3D (ray cast), then project them into every
# capture view with a visibility flag, so each reference photo can be warped onto the head's own outline.
import sys; sys.path.insert(0,'/home/user/raid/scenes')
from sets import *
import numpy as np, json
from mathutils.bvhtree import BVHTree
A=args(); D=A.get('dir','/home/user/face')
s=reset()
import rlib as R
a=R.person('singh','safari',top=(0.62,0.52,0.36),bottom=(0.62,0.52,0.36),face='real',tone=(0.13,0.065,0.035),hair='short02')
R.place(a,(0,0,0),0,FG.ARMS_DOWN)
for o in bpy.data.objects:
    for m_ in getattr(o,'modifiers',[]):
        if m_.type=='SUBSURF': m_.show_viewport=False
bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get()
o=bpy.data.objects['singh']; e=o.evaluated_get(dg); me=e.to_mesh()
M=o.matrix_world
verts=[M@v.co for v in me.vertices]; polys=[tuple(p.vertices) for p in me.polygons]
bvh=BVHTree.FromPolygons(verts,polys)
cams=json.load(open(D+'/rend/cams.json')); lm=json.load(open(D+'/lm2.json'))
def cam_axes(c):
    R3=Matrix(c['mat']); right=R3.col[0]; up=R3.col[1]; back=R3.col[2]; return Vector(c['loc']),right,up,back
def px_to_ray(c,px,py):
    loc,right,up,back=cam_axes(c); OS=c['os']; res=c['res']
    x=(px/res-0.5)*OS; y=(0.5-py/res)*OS
    return loc+right*x+up*y, -back
def proj(c,P):
    loc,right,up,back=cam_axes(c); OS=c['os']; res=c['res']; d=P-loc
    return ((d.dot(right)/OS+0.5)*res, (0.5-d.dot(up)/OS)*res)
P3=[];N3=[]
for (px,py) in lm['r_f']:
    org,dr=px_to_ray(cams['f'],px,py); hit,nrm,idx,dist=bvh.ray_cast(org,dr)
    P3.append(hit); N3.append(nrm)
print('miss',sum(1 for p in P3 if p is None))
out={'P3':[list(p) if p else None for p in P3]}
for k,c in cams.items():
    loc,right,up,back=cam_axes(c); pts=[];vis=[]
    for p,n in zip(P3,N3):
        if p is None: pts.append(None); vis.append(0); continue
        pts.append(proj(c,p))
        # visible: faces the camera and nothing in front of it
        fac=n.dot(back)
        org=p+back*1.5; hit,_,_,dist=bvh.ray_cast(org,-back)
        ok= fac>0.15 and hit is not None and (hit-p).length<0.004
        vis.append(1 if ok else 0)
    out[k]=dict(pts=pts,vis=vis); print(k,'visible',sum(vis))
json.dump(out,open(D+'/lm3d.json','w')); print('DONE')
