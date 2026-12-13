"""Fictional 1960s survey-style map sheet (no real place, no names) for the planning-table shots.
Cream paper, blue kilometre grid, brown contours, green woods, a double-track railway with a bridge,
lanes, a stream, and the planners' red-pencil marks.  ->  tex/survey_map.png (2400 x 1700)"""
import math, random, os
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

W, H = 2400, 1700
random.seed(11); rng = np.random.default_rng(11)
here = os.path.dirname(os.path.abspath(__file__))

def smooth_noise(w, h, cells, octaves=4):
    out = np.zeros((h, w))
    amp = 1.0
    for o in range(octaves):
        c = cells * 2 ** o
        g = rng.random((c + 2, int(c * h / w) + 2))
        img = Image.fromarray((g.T * 255).astype(np.uint8)).resize((w, h), Image.BICUBIC)
        out += amp * np.asarray(img, dtype=float) / 255.0; amp *= 0.5
    return (out - out.min()) / (out.max() - out.min())

paper = np.ones((H, W, 3)) * np.array([236, 230, 208]) / 255.0
paper *= (0.97 + 0.03 * smooth_noise(W, H, 40, 2))[..., None]
height = smooth_noise(W, H, 4, 4)
# woods: green fill where another noise field is high
wood = smooth_noise(W, H, 6, 3) > 0.68
paper[wood] = paper[wood] * 0.55 + np.array([150, 190, 120]) / 255.0 * 0.45
img = Image.fromarray((paper * 255).astype(np.uint8))
d = ImageDraw.Draw(img)
# contours: brown isolines of the height field (thin, every 0.05; index every 0.25 thicker)
levels = np.floor(height / 0.045)
edge = (np.abs(np.diff(levels, axis=0, prepend=levels[:1])) + np.abs(np.diff(levels, axis=1, prepend=levels[:, :1]))) > 0
cont = Image.fromarray((edge * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))
img.paste(Image.new('RGB', (W, H), (170, 110, 60)), (0, 0), cont.point(lambda v: 150 if v else 0))
d = ImageDraw.Draw(img)
# tree symbols scattered in the woods
ys, xs = np.nonzero(wood[::28, ::28])
for y, x in zip(ys * 28, xs * 28):
    if random.random() < 0.55:
        x += random.randint(-8, 8); y += random.randint(-8, 8)
        d.ellipse((x - 5, y - 5, x + 5, y + 5), outline=(60, 110, 50), width=2)
# kilometre grid
for k in range(0, W, 200): d.line((k, 0, k, H), fill=(70, 120, 190), width=2)
for k in range(0, H, 200): d.line((0, k, W, k), fill=(70, 120, 190), width=2)
for k in range(0, W, 200): d.text((k + 6, 6), '%02d' % (k // 200 + 41), fill=(70, 120, 190))
for k in range(0, H, 200): d.text((6, k + 6), '%02d' % (k // 200 + 27), fill=(70, 120, 190))
# stream
pts = [(0, 1350)]
for k in range(1, 25): pts.append((k * 100, 1350 - k * 22 + 60 * math.sin(k * 0.7)))
d.line(pts, fill=(60, 130, 200), width=5, joint='curve')
# the railway: a gentle curve top to bottom, black line with cross ticks (double track)
rail = [(1150 + 260 * math.sin(t / 1700 * 2.2) - t * 0.12, t) for t in range(-20, H + 40, 20)]
d.line(rail, fill=(15, 15, 15), width=9, joint='curve')
d.line(rail, fill=(236, 230, 208), width=3, joint='curve')
for (x0, y0), (x1, y1) in zip(rail[::3], rail[1::3]):
    nx, ny = -(y1 - y0), (x1 - x0); L = math.hypot(nx, ny) or 1; nx, ny = nx / L * 11, ny / L * 11
    d.line((x0 - nx, y0 - ny, x0 + nx, y0 + ny), fill=(15, 15, 15), width=3)
# lanes (orange with black casing), one crossing the railway on a bridge
def lane(p, w=11):
    d.line(p, fill=(30, 30, 30), width=w + 4, joint='curve'); d.line(p, fill=(235, 150, 60), width=w, joint='curve')
lane([(0, 640), (500, 700), (900, 820), (1400, 860), (1900, 760), (2400, 820)])
lane([(1650, 0), (1600, 400), (1720, 860), (1800, 1300), (1760, 1700)], 8)
lane([(300, 1700), (420, 1200), (700, 900), (900, 820)], 8)
bx, by = 1203, 845   # bridge where the lane crosses the line
d.line((bx - 40, by - 34, bx + 40, by - 24), fill=(20, 20, 20), width=4); d.line((bx - 40, by + 28, bx + 40, by + 38), fill=(20, 20, 20), width=4)
# buildings: small black blocks
for k in range(14):
    x, y = random.randint(100, 2300), random.randint(100, 1600)
    d.rectangle((x, y, x + random.randint(12, 26), y + random.randint(10, 20)), fill=(30, 30, 30))
# the planners' red pencil: a ring round the signal, the line north of the bridge marked, a cross at the bridge
red = (190, 30, 25)
sx, sy = 1260, 560
for k in range(3): d.ellipse((sx - 70 - k, sy - 70 + k, sx + 70 + k, sy + 70 - k), outline=red, width=4)
for k in range(2): d.line((bx - 30 + k * 3, by - 30, bx + 30, by + 30), fill=red, width=5); d.line((bx + 30, by - 30, bx - 30 + k * 3, by + 30), fill=red, width=5)
seg = [p for p in rail if 560 < p[1] < 860]
d.line([(x + 26, y) for x, y in seg], fill=red, width=5)
# fold creases + wear
arr = np.asarray(img, dtype=float) / 255.0
for fx in (W // 3, 2 * W // 3): arr[:, fx - 3:fx + 3] *= 0.86
arr[H // 2 - 3:H // 2 + 3, :] *= 0.86
arr *= (0.92 + 0.08 * smooth_noise(W, H, 8, 3))[..., None]
Image.fromarray((np.clip(arr, 0, 1) * 255).astype(np.uint8)).save(os.path.join(here, 'tex', 'survey_map.png'))
print('ok')
