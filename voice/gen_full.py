import os, re, time, json, torch, torchaudio as ta
from chatterbox.tts import ChatterboxTTS
import sys
SRC=sys.argv[1] if len(sys.argv)>1 else '../great-train-robbery/great_train_robbery_VO_v3.txt'
lines=open(SRC).read().split('\n')[3:]   # skip title + instruction lines
secs=[]; cur=None
for l in lines:
    s=l.strip()
    if re.fullmatch(r"[A-Z0-9 :,'&-]{4,}", s): cur=[s,[]]; secs.append(cur); continue
    if s and cur: cur[1].append(s)
def chunks(par):
    sents=re.split(r'(?<=[.!?])\s+(?=[A-Z"\'0-9])', par); out=[]; buf=''
    for s in sents:
        if buf and len(buf)+len(s)>220: out.append(buf); buf=s
        else: buf=(buf+' '+s).strip()
    if buf: out.append(buf)
    return out
os.makedirs('out/chunks',exist_ok=True)
m=ChatterboxTTS.from_pretrained(device='cpu'); sr=m.sr
total=sum(len(chunks(p)) for _,ps in secs for p in ps); done=0; t0=time.time()
for si,(name,pars) in enumerate(secs):
    parts=[]
    for pi,p in enumerate(pars):
        for ci,c in enumerate(chunks(p)):
            f=f'out/chunks/{si:02d}_{pi:03d}_{ci:02d}.wav'
            if not os.path.exists(f):
                torch.manual_seed(1000+si*100+pi*10+ci)
                w=m.generate(c, audio_prompt_path='ref/ref18.wav', exaggeration=0.45, cfg_weight=0.5)
                ta.save(f,w,sr)
            w,_=ta.load(f); parts+=[w, torch.zeros(1,int(sr*0.35))]; done+=1
            print(f'{done}/{total} {name} {time.time()-t0:.0f}s', flush=True)
        parts.append(torch.zeros(1,int(sr*0.45)))
    slug=re.sub(r'[^a-z0-9]+','_',name.lower()).strip('_')
    ta.save(f'out/{si:02d}_{slug}.wav', torch.cat(parts,1), sr)
print('DONE', flush=True)
