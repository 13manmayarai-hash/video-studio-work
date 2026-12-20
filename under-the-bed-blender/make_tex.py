# Painted textures for the Blender bedroom (our own drawings): block-print bedsheet, rug, the handwritten notes, calendar.
import sys, random, math
from PIL import Image, ImageDraw, ImageFont
out = sys.argv[1]
SERIF_I = "/usr/share/fonts/truetype/liberation/LiberationSerif-BoldItalic.ttf"
BOLD = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"

def sheet():
    W = 1024; im = Image.new("RGB", (W, W), "#fbf3e4"); d = ImageDraw.Draw(im)
    def flower(x, y, R, c1, c2):
        for k in range(6):
            a = k / 6 * 2 * math.pi; cx, cy = x + math.cos(a) * R * .55, y + math.sin(a) * R * .55
            d.ellipse([cx - R * .38, cy - R * .38, cx + R * .38, cy + R * .38], fill=c1)
        d.ellipse([x - R * .28, y - R * .28, x + R * .28, y + R * .28], fill=c2)
    for i in range(4):
        for j in range(4):
            x = (i + .5 + (j % 2) * .5) * W / 4; y = (j + .5) * W / 4
            flower(x % W, y, 64, "#d8343f" if (i + j) % 2 else "#e9a521", "#2d5aa8")
            flower((x + W / 8) % W, y + W / 8, 24, "#2f8f6b", "#d8343f")
    im.save(f"{out}/sheet.png")

def rug():
    im = Image.new("RGB", (768, 1152), "#a8282f"); d = ImageDraw.Draw(im); W, H = im.size
    d.rectangle([26, 26, W - 26, H - 26], fill="#1f3a6e"); d.rectangle([78, 78, W - 78, H - 78], fill="#b8303a")
    d.rectangle([54, 54, W - 54, H - 54], outline="#f0b93a", width=12)
    for k in range(14):
        y = 90 + k * (H - 180) / 13
        for x in (54, W - 54): d.ellipse([x - 13, y - 13, x + 13, y + 13], fill="#f0b93a")
    d.ellipse([W / 2 - 150, H / 2 - 220, W / 2 + 150, H / 2 + 220], fill="#1f3a6e", outline="#f0b93a", width=12)
    d.ellipse([W / 2 - 55, H / 2 - 55, W / 2 + 55, H / 2 + 55], fill="#f7e6c4")
    im.save(f"{out}/rug.png")

def note(name, lines, ink="#1f3c9c", seed=3):
    W, H = 1024, 724; im = Image.new("RGB", (W, H), "#fdfbf4"); d = ImageDraw.Draw(im)
    for y in range(120, H, 96): d.line([0, y, W, y], fill="#a9c4e8", width=3)
    d.line([80, 0, 80, H], fill="#e7a0a0", width=3)
    f = ImageFont.truetype(SERIF_I, 68); r = random.Random(seed)
    for i, l in enumerate(lines):
        x = 120
        for ch in l:
            g = Image.new("RGBA", (110, 120), (0, 0, 0, 0)); ImageDraw.Draw(g).text((15, 10), ch, font=f, fill=ink)
            g = g.rotate(r.uniform(-6, 4), resample=Image.BICUBIC); im.paste(g, (int(x) - 15, int(140 + i * 96 - 70 + r.uniform(-4, 4))), g)
            x += f.getlength(ch) * r.uniform(.94, 1.02)
    im.save(f"{out}/{name}.png")

def calendar():
    im = Image.new("RGB", (512, 768), "#fff8ec"); d = ImageDraw.Draw(im)
    for y in range(330): c = (255, int(154 + (211 - 154) * y / 330), int(60 + (110 - 60) * y / 330)); d.line([0, y, 512, y], fill=c)
    d.polygon([(150, 300), (256, 90), (362, 300)], fill="#c8452a"); d.rectangle([200, 220, 312, 300], fill="#f6f0e0")
    f = ImageFont.truetype(BOLD, 70); w = d.textlength("DECEMBER", font=f); d.text(((512 - w) / 2, 345), "DECEMBER", font=f, fill="#c8202a")
    g = ImageFont.truetype(BOLD, 34)
    for day in range(1, 32):
        i, j = (day + 1) % 7, (day + 1) // 7; d.text((36 + i * 69, 450 + j * 58), str(day), font=g, fill="#c8202a" if i == 0 else "#333")
    im.save(f"{out}/calendar.png")

sheet(); rug(); calendar()
note("note1", ["I'm leaving.", "Don't look for me."])
note("note2", ["I'm leaving too."], ink="#2a2a2a", seed=9)
