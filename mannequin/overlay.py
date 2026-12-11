import sys, json, math, numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
src, dst = sys.argv[1], sys.argv[2]
im = Image.open(src).convert('RGB'); W, H = im.size; S = W / 1920
a = np.asarray(im).astype(np.float32) / 255
# grade: slight desat, cool shadows, lifted blacks
lum = a @ np.array([0.2126, 0.7152, 0.0722], np.float32)
a = lum[..., None] + (a - lum[..., None]) * 0.82
sh = np.clip(1 - lum * 1.6, 0, 1)[..., None]
a = a + sh * np.array([-0.010, 0.004, 0.022]) * 1.0
a = 0.035 + a * 0.95
# bloom
bl = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(28 * S))
b = np.asarray(bl).astype(np.float32) / 255
a = a + np.clip(b - 0.55, 0, 1) * 0.35
# vignette
yy, xx = np.mgrid[0:H, 0:W]; r = np.sqrt(((xx - W / 2) / (W / 2)) ** 2 + ((yy - H / 2) / (H / 2)) ** 2)
a = a * (1 - 0.32 * np.clip(r - 0.55, 0, 1) ** 1.6)[..., None]
im = Image.fromarray((np.clip(a, 0, 1) * 255).astype(np.uint8))

F = '/usr/share/fonts/opentype/inter/'
def font(n, s): return ImageFont.truetype(F + n, int(s * S))
def tracked(d, xy, text, f, fill, track, anchor_center=True):
    widths = [d.textlength(ch, font=f) for ch in text]
    total = sum(widths) + track * (len(text) - 1)
    x = xy[0] - total / 2 if anchor_center else xy[0]
    for ch, w in zip(text, widths):
        d.text((x, xy[1]), ch, font=f, fill=fill); x += w + track
    return total

# ---- title layer with glow
layer = Image.new('RGBA', (W, H), (0, 0, 0, 0)); d = ImageDraw.Draw(layer)
cx, ty = W * 0.5, H * 0.20
tracked(d, (cx, ty - 46 * S), "PROLOGUE", font('Inter-Medium.otf', 24), (235, 238, 242, 200), 14 * S)
tw = tracked(d, (cx, ty), "ICE VALLEY", font('InterDisplay-Black.otf', 178), (246, 248, 250, 240), 34 * S)
ly = ty + 214 * S
d.line([(cx - tw * 0.18, ly), (cx + tw * 0.18, ly)], fill=(235, 238, 242, 170), width=max(1, int(2 * S)))
tracked(d, (cx, ly + 22 * S), "ISDALEN  ·  BERGEN, NORWAY", font('Inter-SemiBold.otf', 30), (240, 242, 245, 230), 7 * S)
tracked(d, (cx, ly + 66 * S), "29 NOVEMBER 1970  ·  MORNING", font('Inter-Medium.otf', 26), (225, 230, 236, 200), 7 * S)
glow = layer.filter(ImageFilter.GaussianBlur(14 * S))
ga = np.asarray(glow).astype(np.float32); ga[..., 3] *= 0.55; glow = Image.fromarray(ga.astype(np.uint8))
shadow = Image.new('RGBA', (W, H), (0, 0, 0, 0)); sa = np.asarray(layer.filter(ImageFilter.GaussianBlur(5 * S))).copy()
sa[..., :3] = (20, 26, 32); sa[..., 3] = (sa[..., 3] * 0.35).astype(np.uint8); shadow = Image.fromarray(sa)
im = im.convert('RGBA')
for L in (shadow, glow, layer): im = Image.alpha_composite(im, L)

# ---- locator map (Natural Earth, public domain)
gj = json.load(open('/home/user/isdal/assets/ne/countries50.geojson'))
lon0, lon1, lat0, lat1 = 2.0, 31.5, 57.0, 71.4
mw, mh = int(250 * S), int(330 * S); mx, my = int(70 * S), H - mh - int(70 * S)
KX = math.cos(math.radians(64))
SC = min(mw / ((lon1 - lon0) * KX), mh / (lat1 - lat0))
def P(lon, lat):
    return (mx + (lon - lon0) * KX * SC, my + (lat1 - lat) * SC)
mp = Image.new('RGBA', (W, H), (0, 0, 0, 0)); md = ImageDraw.Draw(mp)
md.rounded_rectangle([mx - 18 * S, my - 18 * S, mx + mw + 18 * S, my + mh + 18 * S], radius=int(10 * S), fill=(12, 16, 20, 120), outline=(230, 235, 240, 60))
for ft in gj['features']:
    nm = ft['properties'].get('ADMIN')
    if nm not in ('Norway', 'Sweden', 'Finland', 'Denmark', 'Russia', 'Estonia', 'United Kingdom', 'Germany'): continue
    g = ft['geometry']; polys = g['coordinates'] if g['type'] == 'MultiPolygon' else [g['coordinates']]
    for poly in polys:
        ring = poly[0]
        if not any(lon0 - 3 < x < lon1 + 3 and lat0 - 3 < y < lat1 + 3 for x, y in ring): continue
        pts = [P(x, y) for x, y in ring]
        if nm == 'Norway': md.polygon(pts, fill=(235, 240, 245, 70), outline=(240, 244, 248, 230))
        else: md.polygon(pts, fill=(235, 240, 245, 18), outline=(235, 240, 245, 90))
# crop to the map frame
mask = Image.new('L', (W, H), 0); ImageDraw.Draw(mask).rectangle([mx - 17 * S, my - 17 * S, mx + mw + 17 * S, my + mh + 17 * S], fill=255)
frame = Image.new('RGBA', (W, H), (0, 0, 0, 0)); frame.paste(mp, (0, 0), mask)
bx, by = P(5.32, 60.39)
dot = Image.new('RGBA', (W, H), (0, 0, 0, 0)); dd = ImageDraw.Draw(dot)
for rr, al in ((26, 40), (16, 80), (9, 160)): dd.ellipse([bx - rr * S, by - rr * S, bx + rr * S, by + rr * S], fill=(255, 60, 45, al))
dot = dot.filter(ImageFilter.GaussianBlur(6 * S)); dd = ImageDraw.Draw(dot)
dd.ellipse([bx - 5 * S, by - 5 * S, bx + 5 * S, by + 5 * S], fill=(255, 90, 70, 255))
dd.ellipse([bx - 13 * S, by - 13 * S, bx + 13 * S, by + 13 * S], outline=(255, 90, 70, 200), width=max(1, int(2 * S)))
fb = font('Inter-Bold.otf', 22)
dd.text((bx + 20 * S, by - 14 * S), "BERGEN", font=fb, fill=(255, 255, 255, 240))
fl = font('Inter-Medium.otf', 15)
dd.text((mx, my - 6 * S), "NORWAY", font=font('Inter-SemiBold.otf', 15), fill=(235, 240, 245, 170))
dd.text((mx, my + mh - 4 * S), "60.39° N   5.32° E", font=fl, fill=(235, 240, 245, 170))
for L in (frame, dot): im = Image.alpha_composite(im, L)

# grain
a = np.asarray(im.convert('RGB')).astype(np.float32)
rng = np.random.default_rng(3); g = rng.normal(0, 5.0, (H, W, 1)).astype(np.float32)
g = np.asarray(Image.fromarray(np.clip(g[..., 0] + 128, 0, 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(0.6))).astype(np.float32)[..., None] - 128
a = np.clip(a + g, 0, 255)
Image.fromarray(a.astype(np.uint8)).save(dst, optimize=True)
print('ok', dst)
