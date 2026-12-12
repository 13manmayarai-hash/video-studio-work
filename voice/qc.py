# flags chunks whose speaking rate is implausible (cut-off or rambling/hallucinated)
import re, glob, soundfile as sf, numpy as np, sys
sys.argv=['x']; exec(open('gen_full.py').read().split("os.makedirs")[0])  # reuse parsing (secs, chunks)
bad=[]; rates=[]
for si,(name,pars) in enumerate(secs):
    for pi,p in enumerate(pars):
        for ci,c in enumerate(chunks(p)):
            f=f'out/chunks/{si:02d}_{pi:03d}_{ci:02d}.wav'
            try: w,sr=sf.read(f)
            except Exception: continue
            # trim edge silence
            a=np.abs(w); idx=np.where(a>0.01)[0]; dur=(idx[-1]-idx[0])/sr if len(idx) else 0
            # longest internal gap
            env=np.convolve(a>0.01, np.ones(int(sr*0.05)), 'same')>0
            gaps=np.diff(np.r_[0,np.where(~env[idx[0]:idx[-1]])[0]]) if len(idx) else []
            r=len(c)/max(dur,0.1); rates.append(r)
            if r<10 or r>21 or dur<0.5: bad.append((f,round(r,1),round(dur,1),c[:60]))
print('checked',len(rates),'median chars/s',round(float(np.median(rates)),1) if rates else None)
for b in bad: print('FLAG',*b)
