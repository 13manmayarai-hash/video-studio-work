# Runs on Kaggle (GPU). Renders The Raid jobs listed in the-raid/kaggle-jobs.json and leaves graded MP4 chunks in /kaggle/working/chunks.
import json, os, subprocess, sys, shutil, glob
def sh(c, **k):
    print('+', c, flush=True); subprocess.run(c, shell=True, check=True, **k)
W = '/kaggle/working'; T = '/kaggle/tmp'; os.makedirs(T, exist_ok=True)
REPO = 'https://github.com/13manmayarai-hash/video-studio-work.git'
sh(f'git clone -q --depth 1 -b render/the-raid {REPO} {T}/vsw')
V = f'{T}/vsw'
sh('pip install -q uv')
sh(f'uv venv -q -p 3.13 /home/user/venv')
sh(f'uv pip install -q --python /home/user/venv/bin/python -r {V}/the-raid/requirements.txt')
sh('/home/user/venv/bin/python -c "import bpy, numpy; print(bpy.app.version_string)"')
sh('which ffmpeg || (apt-get -qq update && apt-get -qq install -y ffmpeg > /dev/null)')
os.makedirs('/home/user/mhdata', exist_ok=True)
sh('cd /home/user/mhdata && curl -sSL -o mhd.deb http://old-releases.ubuntu.com/ubuntu/pool/universe/m/makehuman/makehuman-data_1.1.1-1.2_all.deb && dpkg-deb -x mhd.deb x && rm mhd.deb')
sh(f'cd {V} && PHRES=2k /home/user/venv/bin/python the-raid/ph_fetch.py $(cat the-raid/ph_assets.txt) | tail -3')
for d in ('/home/user/call', '/home/user/fonts', '/home/user/dl/amb', '/home/user/raid/chunks'): os.makedirs(d, exist_ok=True)
sh(f'cp -r {V}/the-call/scenes {V}/the-call/assets /home/user/call/ && cp {V}/the-raid/call_overrides/*.py /home/user/call/scenes/')
sh(f'cp {V}/the-call/fonts/*.ttf /home/user/fonts/ && cp {V}/the-call/amb/hindustan_ambassador.glb /home/user/dl/amb/')
sh(f'cp -r {V}/the-raid/scenes {V}/the-raid/assets {V}/the-raid/mocap /home/user/raid/ && ln -sfn {V} /home/user/video-studio-work')
sh("sed -i 's/s.render.threads=4/s.render.threads=os.cpu_count()/' /home/user/call/scenes/common.py")
jobs = json.load(open(f'{V}/the-raid/kaggle-jobs.json'))
os.makedirs(f'{W}/chunks', exist_ok=True); env = dict(os.environ, CALL_FULL='1', RAID_GPU='1'); env.pop('PYTHONPATH', None)
for j in jobs:
    try:
        sh(f"cd /home/user/raid/scenes && /home/user/venv/bin/python cold.py -- '{j['args']}' 2>&1 | grep -E 'GPU devices|Error|Traceback|DONE|^frame S[0-9a-z]* [0-9]*[05] update'", env=env)
        sh(f"/home/user/venv/bin/python {V}/the-raid/post_chunk.py /home/user/raid/frames/{j['id']} {j['grade']} {W}/chunks/{j['id']}.mp4")
    except subprocess.CalledProcessError as e:
        print('FAILED', j['id'], e, flush=True)
print('ALL DONE', sorted(os.listdir(f'{W}/chunks')))
