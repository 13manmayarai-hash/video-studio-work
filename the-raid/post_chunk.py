# grade one job's frames (per-frame grain seed) and pack them into a near-lossless video chunk
import sys, os, glob, subprocess
sys.path.insert(0, '/home/user/raid/scenes')
from grade import grade
src, mode, out = sys.argv[1], sys.argv[2], sys.argv[3]
fs = sorted(glob.glob(os.path.join(src, '*.png')))
tmp = src + '_g'; os.makedirs(tmp, exist_ok=True)
for i, f in enumerate(fs):
    n = int(os.path.basename(f).split('_')[-1].split('.')[0])
    dst = os.path.join(tmp, '%05d.png' % i)
    if mode == 'none': os.symlink(os.path.abspath(f), dst)
    else: grade(f, dst, mode, seed=n)
first = int(os.path.basename(fs[0]).split('_')[-1].split('.')[0])
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', '24', '-i', os.path.join(tmp, '%05d.png'),
                '-c:v', 'libx264', '-preset', 'slow', '-crf', '12', '-pix_fmt', 'yuv420p', out], check=True)
print('chunk', out, 'first frame', first, 'frames', len(fs))
