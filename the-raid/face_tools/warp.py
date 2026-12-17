import numpy as np, json, cv2
from PIL import Image, ImageOps
from scipy.interpolate import LinearNDInterpolator
from scipy.spatial import ConvexHull, Delaunay
import mediapipe as mp
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision
det=vision.FaceLandmarker.create_from_options(vision.FaceLandmarkerOptions(base_options=mpt.BaseOptions(model_asset_path='/home/user/face_landmarker.task'),num_faces=1,min_face_detection_confidence=0.2,min_face_presence_confidence=0.2))
def detect(im):
    arr=np.ascontiguousarray(np.asarray(im.convert('RGB'))); r=det.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=arr))
    if not r.face_landmarks: return None
    W,H=im.size; return np.array([(p.x*W,p.y*H) for p in r.face_landmarks[0]])
L3=json.load(open('lm3d.json')); RES=640
def rgba(im):
    a=np.asarray(im.convert('RGB')).astype(np.float32)
    bg=np.array([200,199,201.]); d=np.abs(a-bg).sum(2)
    al=np.clip((d-18)/25,0,1)
    return np.dstack([a,al*255]).astype(np.uint8)
def warp(photo_img, Lp, view, out):
    R=np.array([p if p else (0,0) for p in L3[view]['pts']]); vis=np.array(L3[view]['vis'])>0
    idx=np.where(vis)[0]; Rv=R[idx]; Pv=Lp[idx]
    S,_=cv2.estimateAffinePartial2D(Rv.astype(np.float32),Pv.astype(np.float32))
    hull=Delaunay(Rv)
    g=np.mgrid[0:RES+1:32,0:RES+1:32].reshape(2,-1).T[:,::-1].astype(float)   # (x,y)
    # anchors: grid points well outside the landmark hull, mapped by the overall similarity
    from scipy.spatial import cKDTree
    dmin=cKDTree(Rv).query(g)[0]; anc=g[(hull.find_simplex(g)<0)&(dmin>28)]
    ancP=(S[:,:2]@anc.T).T+S[:,2]
    src=np.vstack([Rv,anc]); dst=np.vstack([Pv,ancP])
    fx=LinearNDInterpolator(src,dst[:,0]); fy=LinearNDInterpolator(src,dst[:,1])
    yy,xx=np.mgrid[0:RES,0:RES]; q=np.c_[xx.ravel(),yy.ravel()].astype(float)
    mx=fx(q); my=fy(q)
    bad=np.isnan(mx); qq=q[bad]; t=(S[:,:2]@qq.T).T+S[:,2]; mx[bad]=t[:,0]; my[bad]=t[:,1]
    img=rgba(photo_img)
    w=cv2.remap(img,mx.reshape(RES,RES).astype(np.float32),my.reshape(RES,RES).astype(np.float32),cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
    Image.fromarray(w,'RGBA').save(out); print('warped',view,len(idx),'pts')
pairs={'f':('v0.png',False),'l45':('v1.png',False),'r45':('v7.png',False),'l90':('v2.png',False),'r90':('v2.png',True)}
for view,(f,flip) in pairs.items():
    im=Image.open(f).convert('RGB')
    if flip: im=ImageOps.mirror(im)
    Lp=detect(im)
    if Lp is None: print('no face',view); continue
    warp(im,Lp,view,'w_%s.png'%view)
# back of the head: no landmarks; fit the hair outline box of the photo onto the render's
def box(a,thr):
    m=a; ys,xs=np.where(m); return xs.min(),xs.max(),ys.min(),ys.max()
pb=np.asarray(Image.open('v4.png').convert('RGB')).astype(float); rb=np.asarray(Image.open('rend/r_b.png').convert('RGB')).astype(float)
mp_=(np.abs(pb-[200,199,201]).sum(2)>40)&(pb.sum(2)<200)       # dark hair in the photo
mr_=(np.abs(rb-rb[5,5]).sum(2)>40)&(rb.sum(2)<300)              # hair in the render
px0,px1,py0,py1=box(mp_,0); rx0,rx1,ry0,ry1=box(mr_,0)
s_=(px1-px0)/(rx1-rx0); 
S=np.array([[s_,0,px0-s_*rx0],[0,s_,py0-s_*ry0]],np.float32)
yy,xx=np.mgrid[0:RES,0:RES]; mx=(S[0,0]*xx+S[0,2]).astype(np.float32); my=(S[1,1]*yy+S[1,2]).astype(np.float32)
w=cv2.remap(rgba(Image.open('v4.png')),mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_CONSTANT,borderValue=(0,0,0,0))
Image.fromarray(w,'RGBA').save('w_b.png'); print('warped b box')
