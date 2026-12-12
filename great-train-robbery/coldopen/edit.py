"""Assemble the cold open rough cut: stills + camera moves + cards + mix.
usage: python3 edit.py OUT.mp4   (env: VO=path to narration 00_cold_open.wav, AUD=dir of preview audio, FPS, PREVIEW=1 for half-res)"""
import os, sys, json, math, subprocess, random
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageChops

HERE = os.path.dirname(os.path.abspath(__file__)); OUTD = os.path.join(HERE, 'out')
OUT = sys.argv[1]
FPS = int(os.environ.get('FPS', 25)); W, H = (640, 360) if os.environ.get('PREVIEW') else (1280, 720)
VO = os.environ['VO']; AUD = os.environ['AUD']
F_SERIF = '/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'; F_MONO = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf'
def font(p, s): return ImageFont.truetype(p, int(s * W / 1280))

def still(name):
    return Image.open(os.path.join(OUTD, f'{name}_hi.png')).convert('RGB')   # full render size; kb() crops from it

# ---------- map of Britain (Natural Earth, public domain)
GEO = json.load(open(os.path.join(HERE, 'britain_ne10m.json')))
def map_frame(t, dur):
    z = 1.0 + 0.9 * (t / dur) ** 1.6           # slow push toward the pin
    lon0, lat0 = -0.67, 51.88                   # Sears Crossing
    clon, clat = -2.6 + (lon0 + 2.6) * min(1, t / dur * 1.3), 54.4 + (lat0 - 54.4) * min(1, t / dur * 1.3)
    k = H / 10.5 * z
    def P(lon, lat): return (W / 2 + (lon - clon) * k * math.cos(math.radians(54)), H / 2 - (lat - clat) * k)
    im = Image.new('RGB', (W, H), (6, 9, 14)); d = ImageDraw.Draw(im)
    for name, polys in GEO.items():
        eng = name == 'England'
        for poly in polys:
            pts = [P(x, y) for x, y in poly]
            d.polygon(pts, fill=(22, 30, 38) if eng else (13, 18, 24), outline=(70, 95, 110) if eng else (38, 50, 60))
    glow = im.filter(ImageFilter.GaussianBlur(4)); im = ImageChops.add(im, glow)
    d = ImageDraw.Draw(im); px, py = P(lon0, lat0)
    if t > 1.2:                                  # pin drops and pulses
        a = min(1, (t - 1.2) / 0.35); drop = (1 - a) * 40 * W / 1280
        r = 6 * W / 1280
        d.ellipse([px - r, py - r - drop, px + r, py + r - drop], fill=(230, 50, 40))
        for ph in (0, 0.6):
            q = ((t - 1.5 + ph) % 1.2) / 1.2
            if t > 1.5:
                R = r + q * 34 * W / 1280; c = int(200 * (1 - q))
                d.ellipse([px - R, py - R, px + R, py + R], outline=(c, int(c * 0.25), int(c * 0.2)), width=max(1, int(2 * W / 1280)))
    return im

# ---------- overlays
def stamp(im, t, text, t0=0.6):
    if t < t0: return im
    n = int((t - t0) * 28); s = text[:n]
    d = ImageDraw.Draw(im); f = font(F_MONO, 26)
    x, y = int(60 * W / 1280), int(H - 90 * W / 1280)
    d.text((x, y), s, font=f, fill=(225, 215, 190))
    if n < len(text) and int(t * 4) % 2 == 0: d.text((x + d.textlength(s, font=f), y), '▌', font=f, fill=(225, 215, 190))
    return im

def big_text(im, txt, alpha, y=0.5, size=92, col=(240, 230, 205)):
    if alpha <= 0: return im
    layer = Image.new('RGBA', im.size, (0, 0, 0, 0)); d = ImageDraw.Draw(layer); f = font(F_SERIF, size)
    w = d.textlength(txt, font=f); x = (W - w) / 2; yy = H * y - size * W / 1280 / 2
    sh = Image.new('RGBA', im.size, (0, 0, 0, 0)); ImageDraw.Draw(sh).text((x + 3, yy + 4), txt, font=f, fill=(0, 0, 0, int(200 * alpha)))
    sh = sh.filter(ImageFilter.GaussianBlur(6))
    d.text((x, yy), txt, font=f, fill=(*col, int(255 * alpha)))
    return Image.alpha_composite(Image.alpha_composite(im.convert('RGBA'), sh), layer).convert('RGB')

def counter(im, t, t0=0.4, dur=2.2, target=2600000):
    if t < t0: return im
    q = min(1, (t - t0) / dur); q = 1 - (1 - q) ** 3
    v = int(round(target * q / 1000)) * 1000 if q < 1 else target
    return big_text(im, '£{:,}'.format(v), min(1, (t - t0) / 0.3), y=0.5)

_fp = None
def fingerprint(size):
    global _fp
    if _fp is not None and _fp.size[0] == size: return _fp
    rng = random.Random(7); im = Image.new('L', (size, size), 0); d = ImageDraw.Draw(im)
    c = size / 2
    for i in range(2, 24):
        r = i * size / 48; pts = []
        for a in np.linspace(0, 2 * math.pi, 240):
            wob = 1 + 0.06 * math.sin(3 * a + i * 0.3) + 0.03 * math.sin(7 * a + i)
            pts.append((c + r * 0.78 * wob * math.cos(a), c + r * wob * math.sin(a) * 1.0 - (r * 0.15 if math.sin(a) > 0 else 0)))
        gap = rng.uniform(0, 2 * math.pi)
        seg = [p for j, p in enumerate(pts) if not (abs(((j / 240 * 2 * math.pi) - gap + math.pi) % (2 * math.pi) - math.pi) < 0.25)]
        d.line(seg, fill=255, width=max(1, size // 90))
    mask = Image.new('L', (size, size), 0); ImageDraw.Draw(mask).ellipse([size * 0.12, 0, size * 0.88, size], fill=255)
    mask = mask.filter(ImageFilter.GaussianBlur(size / 18))
    _fp = ImageChops.multiply(im, mask); return _fp

def fp_overlay(im, alpha, cx, cy, size):
    if alpha <= 0: return im
    IW, IH = im.size; s = int(size * IW / 1280); fp = fingerprint(s)
    col = Image.new('RGB', (s, s), (255, 40, 30)); a = fp.point(lambda v: int(v * alpha))
    glow = a.filter(ImageFilter.GaussianBlur(s / 12)).point(lambda v: int(v * 0.6))
    base = im.copy(); x, y = int(cx * IW - s / 2), int(cy * IH - s / 2)
    base.paste(col, (x, y), ImageChops.add(a, glow))
    return base

# ---------- shot list (times in narration seconds; narration starts at 0)
VO_LEN = 92.9; TAIL = 3.0; TOTAL = VO_LEN + TAIL
#        start  end   source  zoom0 zoom1  pan (fx0,fy0)->(fx1,fy1) [focal point in frame fractions]   overlays
SEG = [
  (0.0,   6.1,  'MAP',  None),
  (6.1,  12.8,  's02',  (1.00, 1.15, (0.48, 0.45), (0.49, 0.38))),
  (12.8, 17.2,  's03a', (1.02, 1.18, (0.55, 0.45), (0.58, 0.35))),
  (17.2, 21.0,  's03b', (1.00, 1.10, (0.45, 0.45), (0.47, 0.35))),
  (21.0, 26.4,  's04a', (1.00, 1.30, (0.50, 0.48), (0.50, 0.47))),
  (26.4, 30.4,  's04b', (1.00, 1.12, (0.45, 0.55), (0.45, 0.50))),
  (30.4, 34.6,  's04c', (1.02, 1.12, (0.40, 0.50), (0.45, 0.45))),
  (34.6, 36.3,  's04b', (1.25, 1.35, (0.32, 0.55), (0.30, 0.55))),
  (36.3, 41.2,  's05',  (1.00, 1.14, (0.50, 0.45), (0.50, 0.42))),
  (41.2, 48.4,  's06',  (1.00, 1.10, (0.40, 0.55), (0.42, 0.50))),
  (48.4, 50.4,  's07',  (1.05, 1.15, (0.50, 0.50), (0.50, 0.50))),
  (50.4, 56.8,  's08',  (1.00, 1.08, (0.55, 0.50), (0.58, 0.48))),
  (56.8, 63.6,  's09',  (1.00, 1.25, (0.50, 0.50), (0.48, 0.45))),
  (63.6, 67.4,  's02',  (1.30, 1.45, (0.49, 0.30), (0.49, 0.25))),
  (67.4, 71.1,  's08',  (1.40, 1.50, (0.70, 0.45), (0.72, 0.42))),
  (71.1, 75.1,  's10',  (1.00, 1.10, (0.45, 0.50), (0.42, 0.45))),
  (75.1, 89.3,  's11',  (1.00, 1.55, (0.50, 0.52), (0.52, 0.50))),
  (89.3, TOTAL, 'TITLE', None),
]
HARD = {75.1, 89.3}   # hard cuts (script: HARD CUT, BLACK)
XF = 0.5

_cache = {}
def src(name):
    if name not in _cache: _cache[name] = still(name)
    return _cache[name]

def kb(name, p, z0, z1, f0, f1, im=None):
    im = im or src(name); e = p * p * (3 - 2 * p)
    z = z0 + (z1 - z0) * e; fx = f0[0] + (f1[0] - f0[0]) * e; fy = f0[1] + (f1[1] - f0[1]) * e
    SW, SH = im.size; cw, ch = SW / z, SH / z
    x0 = min(max(fx * SW - cw / 2, 0), SW - cw); y0 = min(max(fy * SH - ch / 2, 0), SH - ch)
    return im.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + cw, y0 + ch))

def seg_frame(i, t):
    s0, s1, name, mv = SEG[i]; lt = t - s0; p = min(1, max(0, lt / (s1 - s0)))
    if name == 'MAP':
        im = map_frame(lt, s1 - s0); im = stamp(im, lt, '8 AUGUST 1963 · 3:00 AM · SEARS CROSSING, BUCKINGHAMSHIRE')
        return im
    if name == 'TITLE':
        im = Image.new('RGB', (W, H), (0, 0, 0))
        a = 1.0 if lt > 0.05 else 0.0
        a *= min(1, max(0, (TOTAL - t) / 0.8))
        im = big_text(im, 'THE GREAT TRAIN ROBBERY', a, y=0.47, size=60)
        return big_text(im, '1963', a * min(1, max(0, (lt - 0.6) / 0.5)), y=0.6, size=30, col=(200, 60, 45))
    base = None
    if name == 's11':                                   # fingerprint glows on the board ("...they've made one mistake")
        fa = min(1, max(0, (t - 81.0) / 1.6))
        if fa > 0: base = fp_overlay(src(name), fa * (0.85 + 0.15 * math.sin(t * 3)), 0.535, 0.50, 110)
    im = kb(name, p, *mv, im=base)
    if name == 's05': im = counter(im, lt)
    return im

def frame(t):
    i = max(k for k, sg in enumerate(SEG) if sg[0] <= t)
    im = seg_frame(i, t)
    if i + 1 < len(SEG) and SEG[i + 1][0] not in HARD and t > SEG[i + 1][0] - XF / 2 - 1e-9 and False: pass
    # crossfade into this segment from the previous one
    s0 = SEG[i][0]
    if i > 0 and s0 not in HARD and t - s0 < XF:
        prev = seg_frame(i - 1, t); im = Image.blend(prev, im, (t - s0) / XF)
    return im

# ---------- finishing: bloom, vignette, grain
_vig = None
def finish(im, t):
    global _vig
    a = np.asarray(im).astype(np.float32)
    small = im.resize((W // 4, H // 4), Image.BILINEAR)
    br = np.asarray(small).astype(np.float32); br = np.clip(br - 150, 0, None) * 1.6
    bl = Image.fromarray(br.clip(0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(6 * W / 1280)).resize((W, H), Image.BILINEAR)
    a = a + np.asarray(bl).astype(np.float32) * 0.45
    if _vig is None:
        yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
        _vig = (1 - 0.22 * np.clip(r - 0.45, 0, None) ** 1.5)[..., None].astype(np.float32)
    a = a * _vig
    rng = np.random.default_rng(int(t * 1000)); a += rng.normal(0, 1.0, (H, W, 1)).astype(np.float32)
    return a.clip(0, 255).astype(np.uint8)

def video(path):
    n = int(TOTAL * FPS)
    p = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', f'{W}x{H}', '-r', str(FPS), '-i', '-',
                          '-c:v', 'libx264', '-preset', 'medium', '-crf', '23', '-pix_fmt', 'yuv420p', path], stdin=subprocess.PIPE)
    for k in range(n):
        p.stdin.write(finish(frame(k / FPS), k / FPS).tobytes())
        if k % 250 == 0: print('frame', k, '/', n, flush=True)
    p.stdin.close(); p.wait()

# ---------- sound
def mix(path):
    A = lambda f: os.path.join(AUD, f)
    T = TOTAL
    fc = []
    ins = ['-i', VO, '-i', A('m_tension1.mp3'), '-i', A('s_night.mp3'), '-i', A('s_diesel.mp3'), '-i', A('s_brake.mp3'),
           '-f', 'lavfi', '-t', '6', '-i', 'anoisesrc=color=pink:amplitude=0.6:seed=3',                    # 5 air release (stand-in)
           '-f', 'lavfi', '-t', '16', '-i', 'sine=frequency=55:sample_rate=48000',                          # 6 single low note
           '-f', 'lavfi', '-t', '4', '-i', "aevalsrc='0.9*sin(2*PI*(38+30*exp(-3*t))*t)*exp(-1.6*t)':s=48000", # 7 low hit
           '-f', 'lavfi', '-t', '0.12', '-i', "aevalsrc='0.5*sin(2*PI*2400*t)*exp(-60*t)':s=48000"]           # 8 battery clip click (stand-in)
    fc.append('[0:a]aresample=48000,aformat=channel_layouts=stereo,volume=1.0,apad=whole_dur=%.2f,asplit=2[vo][vok]' % T + '')
    # music: in low, swells at 71.1, drops out at 75.1, back for the title
    fc.append("[1:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:%.2f,volume='if(lt(t,71.1),0.20,if(lt(t,75.1),0.20+0.25*(t-71.1)/4,0))':eval=frame,afade=t=in:d=3[mu]" % T)
    fc.append("[2:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:56,volume=0.32,afade=t=in:d=2,afade=t=out:st=48:d=6[nt]")
    fc.append("[3:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:27,volume='0.05+0.5*min(1,t/22)':eval=frame,afade=t=out:st=24:d=3,adelay=21000|21000[ds]")
    fc.append("[4:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.55,afade=t=out:st=2.2:d=1.2,adelay=48300|48300[bk]")
    fc.append("[5:a]aresample=48000,aformat=channel_layouts=stereo,highpass=f=900,lowpass=f=6000,volume=0.22,afade=t=in:d=0.08,afade=t=out:st=0.6:d=2.6,adelay=50500|50500[air]")
    fc.append("[6:a]aformat=channel_layouts=stereo,volume=0.10,afade=t=in:d=1.0,afade=t=out:st=12:d=2.2,adelay=75100|75100[note]")
    fc.append("[7:a]aformat=channel_layouts=stereo,volume=0.9,adelay=89300|89300[hit]")
    fc.append("[8:a]aformat=channel_layouts=stereo,volume=0.35,adelay=18600|18600[clk]")
    fc.append("[mu][nt][ds][bk][air][note][hit][clk]amix=inputs=8:normalize=0:duration=longest,atrim=0:%.2f[bed]" % T)
    fc.append("[bed][vok]sidechaincompress=threshold=0.04:ratio=4:attack=20:release=400[duck]")
    fc.append("[duck][vo]amix=inputs=2:normalize=0,atrim=0:%.2f,loudnorm=I=-16:TP=-1.5:LRA=11[out]" % T)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', *ins, '-filter_complex', ';'.join(fc), '-map', '[out]', '-ar', '48000', path], check=True)

if __name__ == '__main__':
    tmpv = OUT + '.video.mp4'; tmpa = OUT + '.mix.wav'
    mix(tmpa); print('mix done')
    video(tmpv)
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', tmpv, '-i', tmpa, '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-shortest', OUT], check=True)
    os.remove(tmpv); print('wrote', OUT)
