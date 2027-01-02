# Runs on Kaggle (GPU). Renders isdal-film/film_jobs.json: one worker per graphics card; leaves stills and mp4 chunks in /kaggle/working/out.
import json, os, subprocess, sys, time, threading, queue, glob, shutil
def sh(c, **k): print('+', c, flush=True); subprocess.run(c, shell=True, check=True, **k)
T0=time.time(); R='/home/user/isdal'; T='/kaggle/tmp'; os.makedirs(T,exist_ok=True); O='/kaggle/working/out'; os.makedirs(O,exist_ok=True)
sh('nvidia-smi -L'); sh('nproc; free -g | head -2')
sh(f'git clone -q --depth 1 -b render/isdal-film https://github.com/13manmayarai-hash/video-studio-work.git {T}/vsw')
sh(f'mkdir -p /home/user && ln -sfn {T}/vsw/isdal-film {R} && mkdir -p {R}/assets {R}/frames')
sh('pip install -q uv; uv venv -q -p 3.13 /home/user/venv; uv pip install -q --python /home/user/venv/bin/python -r '+R+'/requirements.txt')
sh('which ffmpeg || (apt-get -qq update && apt-get -qq install -y ffmpeg > /dev/null)')
A=json.load(open(f'{R}/assets.json')); PY='/home/user/venv/bin/python'
for k,res in (('models','2k'),('tex','2k'),('hdri','2k')):
    if A.get(k): sh(f"{PY} {R}/scripts/fetch.py {k} {res} {' '.join(A[k])}")
jobs=json.load(open(f'{R}/film_jobs.json')); q=queue.Queue(); [q.put(j) for j in jobs]
n=max(1,int(subprocess.run('nvidia-smi -L | wc -l',shell=True,capture_output=True,text=True).stdout)); LIMIT=float(os.environ.get('LIMIT_H','8.5'))*3600; times={}
def work(g):
    while time.time()-T0<LIMIT:
        try: j=q.get_nowait()
        except queue.Empty: return
        t=time.time(); fd=f"{R}/frames/{j['id']}"; os.makedirs(fd,exist_ok=True)
        env=dict(os.environ,CUDA_VISIBLE_DEVICES=str(g),PYTHONUNBUFFERED='1',**{k:str(v) for k,v in j.get('env',{}).items()}); env.pop('PYTHONPATH',None)
        fr=j['frames']; lst=','.join(str(f) for f in (range(fr[0],fr[1]+1) if j.get('range') else fr))
        w,h=j.get('size',[1920,1080]); log=open(f"{O}/{j['id']}.log",'w')
        r=subprocess.run([PY,f"{R}/scripts/{j['script']}",'--',f'{fd}/f',str(w),str(h),str(j.get('spp',64)),lst],env=env,stdout=log,stderr=subprocess.STDOUT) if j.get('range') else subprocess.run(['timeout','420',PY,f"{R}/scripts/{j['script']}",'--',f'{fd}/f',str(w),str(h),str(j.get('spp',64)),lst],env=env,stdout=log,stderr=subprocess.STDOUT); log.close()
        fs=sorted(glob.glob(f'{fd}/f*.png')); dt=time.time()-t; times[j['id']]=[round(dt,1),len(fs)]
        print(f"JOB {j['id']} gpu{g} code {r.returncode} frames {len(fs)} {dt:.0f}s",flush=True)
        if r.returncode or not fs: print(open(f"{O}/{j['id']}.log").read()[-1500:],flush=True)
        for i,f in enumerate(fs): subprocess.run([PY,f'{R}/scripts/finish.py',f,f,f'seed={i}']+[f'{a}={b}' for a,b in j.get('grade',{}).items()],stderr=subprocess.DEVNULL)
        if j.get('range') and fs:
            subprocess.run(['ffmpeg','-v','error','-y','-framerate','24','-pattern_type','glob','-i',f'{fd}/f*.png','-c:v','libx264','-crf','14','-preset','slow','-pix_fmt','yuv420p',f"{O}/{j['id']}.mp4"])
        else:
            for f in fs: subprocess.run(['ffmpeg','-v','error','-y','-i',f,'-q:v','2',f"{O}/{j['id']}_{os.path.basename(f)[1:-4]}.jpg"])
        shutil.rmtree(fd,ignore_errors=True)
th=[threading.Thread(target=work,args=(g,)) for g in range(n)]; [t.start() for t in th]; [t.join() for t in th]
json.dump(dict(times=times,total=round(time.time()-T0),left=q.qsize(),gpus=n),open(f'{O}/times.json','w'),indent=1); print('ALL DONE',times)
