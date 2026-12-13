"""v4: fictional 1960s-style banknote textures (no real design copied): guilloche rosettes, border, value numeral. PIL only."""
import math, random
from PIL import Image, ImageDraw, ImageFont
def note(path, base, ink, value, seed):
    random.seed(seed); W, H = 600, 300
    im = Image.new('RGB', (W, H), base); d = ImageDraw.Draw(im)
    for k in range(0, W, 3):   # fine wave lines (engraving feel)
        pts = [(k + 6 * math.sin(y / 9.0 + k * 0.05), y) for y in range(0, H, 4)]
        d.line(pts, fill=tuple(int(b * 0.93 + i * 0.07) for b, i in zip(base, ink)), width=1)
    for cx, cy, R in ((130, 150, 95), (470, 150, 70)):   # rosettes
        for t in range(0, 360, 4):
            a = math.radians(t); pts = []
            for u in range(0, 361, 6):
                b = math.radians(u); r = R * (0.6 + 0.4 * math.cos(7 * b + a))
                pts.append((cx + r * math.cos(b + a * 0.3), cy + r * math.sin(b + a * 0.3)))
            d.line(pts, fill=tuple(int(b * 0.75 + i * 0.25) for b, i in zip(base, ink)), width=1)
    d.rectangle((8, 8, W - 9, H - 9), outline=ink, width=6); d.rectangle((20, 20, W - 21, H - 21), outline=ink, width=2)
    try: f = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf', 120); fs = ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf', 26)
    except Exception: f = fs = ImageFont.load_default()
    d.text((300, 150), value, font=f, fill=ink, anchor='mm')
    d.text((W - 40, 40), value, font=fs, fill=ink, anchor='rt'); d.text((40, H - 40), value, font=fs, fill=ink, anchor='lb')
    d.text((300, H - 45), 'PROMISE TO PAY THE BEARER', font=fs, fill=ink, anchor='mm')
    im.save(path)
note('tex/note_1.png', (176, 196, 160), (40, 80, 50), '£1', 1)
note('tex/note_5.png', (160, 178, 205), (30, 50, 110), '£5', 2)
note('tex/note_10s.png', (205, 170, 150), (120, 50, 40), '10/-', 3)
print('ok')
