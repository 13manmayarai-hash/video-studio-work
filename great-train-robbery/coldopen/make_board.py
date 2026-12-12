"""Generic board-game texture (no logo, no text)."""
from PIL import Image, ImageDraw
img = Image.new('RGB', (1024, 1024), (205, 225, 200)); d = ImageDraw.Draw(img)
cols = [(150, 80, 50), (120, 190, 230), (200, 60, 140), (240, 140, 40), (210, 40, 40), (240, 220, 40), (40, 150, 70), (30, 60, 150)]
n = 11; c = 1024 / n
for i in range(n):
    for (x0, y0) in ((i * c, 0), (i * c, 1024 - c), (0, i * c), (1024 - c, i * c)):
        d.rectangle([x0, y0, x0 + c, y0 + c], outline=(20, 20, 20), width=3, fill=(235, 240, 230))
        if 0 < i < n - 1: d.rectangle([x0 + 4, y0 + 4, x0 + c - 4, y0 + c * 0.25], fill=cols[(i * 7) % 8])
img.save('board_tex.png')
