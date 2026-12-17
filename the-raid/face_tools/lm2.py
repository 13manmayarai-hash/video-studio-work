import mediapipe as mp, numpy as np, json, sys
from PIL import Image, ImageOps
from mediapipe.tasks import python as mpt
from mediapipe.tasks.python import vision
opt=vision.FaceLandmarkerOptions(base_options=mpt.BaseOptions(model_asset_path='/home/user/face_landmarker.task'),num_faces=1,min_face_detection_confidence=0.2,min_face_presence_confidence=0.2)
det=vision.FaceLandmarker.create_from_options(opt)
def run(path, flip=False):
    im=Image.open(path).convert('RGB')
    if flip: im=ImageOps.mirror(im)
    arr=np.ascontiguousarray(np.asarray(im))
    r=det.detect(mp.Image(image_format=mp.ImageFormat.SRGB,data=arr))
    if not r.face_landmarks: return None
    W,H=im.size
    L=np.array([(p.x*W,p.y*H) for p in r.face_landmarks[0]])
    if flip: L[:,0]=W-L[:,0]
    return L.tolist()
out={}
for k in ['v0','v1','v2','v6','v7']:
    L=run(k+'.png') or run(k+'.png',True); out[k]=L; print(k, None if L is None else len(L))
for k in ['f','l45','r45','l90','r90']:
    p='rend/r_%s.png'%k; L=run(p) or run(p,True); out['r_'+k]=L; print('r_'+k, None if L is None else len(L))
json.dump(out,open('lm2.json','w'))
