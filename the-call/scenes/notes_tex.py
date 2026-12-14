# draw a generic (not real) 100-rupee bundle texture: band + edge stack. No real banknote design.
from PIL import Image, ImageDraw, ImageFont
import random
def bundle_top(path):
    W,H=512,256; im=Image.new('RGB',(W,H),(196,170,150)); d=ImageDraw.Draw(im)
    random.seed(3)
    for i in range(0,W,4):
        c=random.randint(-10,10); d.line([(i,0),(i+random.randint(-3,3),H)],fill=(186+c,160+c,142+c))
    d.rectangle([8,8,W-8,H-8],outline=(150,110,100),width=3)
    f=ImageFont.truetype('/home/user/fonts/Oswald.ttf',96)
    d.text((30,60),'100',font=f,fill=(120,70,70)); d.text((W-170,60),'100',font=f,fill=(120,70,70))
    d.ellipse([W//2-55,H//2-55,W//2+55,H//2+55],outline=(140,95,90),width=4)
    # paper band
    d.rectangle([W//2-40,0,W//2+40,H],fill=(232,222,196)); d.line([(W//2-40,0),(W//2-40,H)],fill=(160,150,130),width=2)
    d.text((W//2-30,H//2-20),'100x\n100',font=ImageFont.truetype('/home/user/fonts/CourierPrime-Bold.ttf',22),fill=(60,40,30))
    im.save(path)
def bundle_side(path):
    W,H=1024,640; im=Image.new('RGB',(W,H),(175,160,168)); d=ImageDraw.Draw(im); random.seed(4)
    L=10; lh=H//L
    for li in range(L):
        y0=li*lh
        for j in range(lh):
            c=random.randint(-30,20); tone=(178+c,162+c,170+c)
            if j<2: tone=(90,80,85)
            d.line([(0,y0+j),(W,y0+j)],fill=tone)
        bx=W//2-60+random.randint(-25,25)
        d.rectangle([bx,y0+3,bx+120,y0+lh-2],fill=(236,228,205))
        d.line([(bx,y0+3),(bx,y0+lh-2)],fill=(150,140,120),width=2)
    d.rectangle([W//4-6,0,W//4+6,H],fill=(120,100,70)); d.rectangle([3*W//4-6,0,3*W//4+6,H],fill=(120,100,70))
    im.save(path)
if __name__=='__main__':
    bundle_top('/home/user/call/scenes/tex_bundle_top.png'); bundle_side('/home/user/call/scenes/tex_bundle_side.png')
