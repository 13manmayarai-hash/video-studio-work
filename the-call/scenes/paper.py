"""Paper props for The Call (v18): sheets that bend and curl, bound books with curved pages, folders, report stacks,
and text textures that differ on every sheet. All text is drawn here; nothing is copied from real documents."""
import bpy, bmesh, math, os, random
from mathutils import Vector
from PIL import Image, ImageDraw, ImageFont, ImageFilter
FONTS='/home/user/fonts/'
TEX=os.path.join(os.path.dirname(os.path.abspath(__file__)),'ptex'); os.makedirs(TEX,exist_ok=True)
def F(n,s): return ImageFont.truetype(FONTS+n,s)
def link(o): bpy.context.scene.collection.objects.link(o); return o

# ------------------------------------------------------------------ filler words (neutral, for print that is too small to read)
WORDS=('the of and to in a is that for on was with as by at from his it an were are which be this has had not but or have they '
       'one their all been there more when who will would no other into time two first new some could these may than any only '
       'over also after year years after said state government police case court house members bank money officer report '
       'inquiry question statement minister evidence matter public office city district order hearing week during before under '
       'between told asked called made held work last next since through against while where people country board record').split()
def filler(rng,n):
    w=[rng.choice(WORDS) for _ in range(n)]; w[0]=w[0].capitalize(); return ' '.join(w)+'.'

# ------------------------------------------------------------------ texture painters
def _paper_base(W,H,seed,col=(222,212,186),age=0.5):
    rng=random.Random(seed)
    im=Image.new('RGB',(W,H),col); px=im.load()
    n=Image.effect_noise((W//6,H//6),40).resize((W,H),Image.BICUBIC)
    base=Image.blend(im,Image.merge('RGB',(n,n,n)),0.06*age)
    d=ImageDraw.Draw(base,'RGBA')
    for _ in range(int(6*age)):   # faint stains / foxing
        x,y=rng.randint(0,W),rng.randint(0,H); r=rng.randint(W//30,W//8)
        d.ellipse((x-r,y-r,x+r,y+r),fill=(150,120,70,rng.randint(6,16)))
    edge=Image.new('L',(W,H),0); ed=ImageDraw.Draw(edge); ed.rectangle((0,0,W-1,H-1),outline=255,width=max(3,W//90))
    edge=edge.filter(ImageFilter.GaussianBlur(W//60))
    dark=Image.new('RGB',(W,H),(150,125,85)); base=Image.composite(dark,base,edge.point(lambda v:int(v*0.35*age)))
    return base
def handwriting(seed,lines,W=800,H=1100,ink=(28,30,82),size=44,ruled=True,col=(222,212,186)):
    rng=random.Random(seed); im=_paper_base(W,H,seed,col); d=ImageDraw.Draw(im)
    if ruled:
        for y in range(150,H-40,int(size*1.6)): d.line([(30,y),(W-30,y)],fill=(150,160,190),width=2)
    f=F('Kalam-Bold.ttf',size); y=90; ink2=tuple(max(0,min(255,c+rng.randint(-12,12))) for c in ink)
    slope=rng.uniform(-0.012,0.012); x0=60+rng.randint(-10,20)
    for ln in lines:
        x=x0+rng.randint(-6,6)
        for wd in ln.split(' '):
            ws=size+rng.randint(-3,3); fw=F('Kalam-Bold.ttf',ws)
            d.text((x,y+slope*x+rng.uniform(-2,2)),wd,font=fw,fill=ink2); x+=d.textlength(wd+' ',font=fw)
        y+=int(size*1.6)+rng.randint(-3,3)
    return im
def typed(seed,blocks,W=900,H=1240,col=(218,210,190),stamp=None):
    """blocks: list of (text, size, bold)"""
    rng=random.Random(seed); im=_paper_base(W,H,seed,col,0.7); L=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(L); y=90
    for txt,sz,b in blocks:
        f=F('CourierPrime-Bold.ttf' if b else 'SpecialElite-Regular.ttf',sz)
        if txt=='---': d.line([(80,y),(W-80,y)],fill=(40,36,34,220),width=3); y+=sz; continue
        for ln in _wrap(d,txt,f,W-170):
            x=85
            for ch in ln:
                d.text((x+rng.uniform(-0.8,0.8),y+rng.uniform(-1,1)),ch,font=f,fill=(30,28,30,rng.randint(185,250))); x+=d.textlength(ch,font=f)
            y+=int(sz*1.35)
        y+=int(sz*0.5)
    if stamp:
        s_=Image.new('RGBA',(int(W*0.62),int(W*0.18)),(0,0,0,0)); sd=ImageDraw.Draw(s_)
        sd.rounded_rectangle((6,6,s_.width-6,s_.height-6),14,outline=(170,30,28,255),width=8)
        sf=F('CourierPrime-Bold.ttf',int(s_.height*0.62)); sd.text(((s_.width-sd.textlength(stamp,font=sf))/2,s_.height*0.12),stamp,font=sf,fill=(170,30,28,255))
        a=s_.split()[3].point(lambda v:int(v*rng.uniform(0.75,0.95))); n=Image.effect_noise(s_.size,90).point(lambda v:255 if v>70 else 0)
        s_.putalpha(Image.composite(a,Image.new('L',s_.size,0),n)); s_=s_.rotate(rng.uniform(-9,-4),expand=True)
        L.alpha_composite(s_,(int(W*0.18),int(H*0.55)))
    im=im.convert('RGBA'); im.alpha_composite(L); return im.convert('RGB')
def _wrap(d,txt,f,w):
    out=[];cur=''
    for wd in txt.split(' '):
        t=(cur+' '+wd).strip()
        if d.textlength(t,font=f)>w and cur: out.append(cur); cur=wd
        else: cur=t
    if cur: out.append(cur)
    return out
def ruled_register(seed,rows,W=1250,H=900,header=None,ink=(25,25,70)):
    """a page of a bound register: printed rules + handwritten rows, every page different"""
    rng=random.Random(seed); im=_paper_base(W,H,seed,(214,204,172),0.6); d=ImageDraw.Draw(im)
    for y in range(150,H,62): d.line([(30,y),(W-30,y)],fill=(140,150,185),width=2)
    for x in (150,300): d.line([(x,0),(x,H)],fill=(185,85,85),width=3)
    if header: d.text((40,60),header,font=F('Kalam-Bold.ttf',40),fill=ink)
    y=152
    for a,b,c in rows:
        f=F('Kalam-Bold.ttf',rng.randint(40,46))
        d.text((40+rng.randint(-4,4),y-8),a,font=f,fill=ink); d.text((165,y-8),b,font=f,fill=ink); (d.text((W-290+rng.randint(-4,4),y-10),c,font=f,fill=ink) if c else None); y+=62
    return im
def newspaper(seed,dateline,head1,head2,deck,W=1400,H=1900):
    rng=random.Random(seed); im=_paper_base(W,H,seed,(212,204,184),0.8); d=ImageDraw.Draw(im)
    d.text((70,60),dateline,font=F('CormorantGaramond-SemiBold.ttf',44),fill=(30,28,26)); d.line([(60,130),(W-60,130)],fill=(30,28,26),width=4)
    fH=F('Oswald.ttf',150); d.text((70,170),head1,font=fH,fill=(18,16,15)); d.text((70,350),head2,font=fH,fill=(18,16,15))
    d.text((70,560),deck,font=F('CormorantGaramond-SemiBold.ttf',62),fill=(30,28,26)); d.line([(60,660),(W-60,660)],fill=(30,28,26),width=2)
    fB=F('CormorantGaramond-Medium.ttf',22); fs=F('Oswald.ttf',34)
    colw=(W-140-3*30)//4
    for c in range(4):
        x=70+c*(colw+30); y=690
        if c==0:   # a photo block, printed as a grey halftone of shapes (no real photo)
            ph_=Image.effect_noise((colw,300),60).filter(ImageFilter.GaussianBlur(3)).point(lambda v:int(v*0.6)+40).convert('RGB'); im.paste(ph_,(x,y)); y+=320
        while y<H-60:
            if rng.random()<0.07:   # a sub-heading, printed as a solid bar (no words to read)
                d.rectangle((x,y+6,x+rng.randint(colw//2,colw-10),y+28),fill=(30,28,26)); y+=46; continue
            for ln in _wrap(d,filler(rng,rng.randint(14,30)),fB,colw):
                if y>H-60: break
                d.text((x,y),ln,font=fB,fill=(40,38,36)); y+=27
            y+=12
        if c<3: d.line([(x+colw+15,690),(x+colw+15,H-60)],fill=(120,115,110),width=1)
    # body print is meant as texture only: soften it so no filler word can be read
    body=im.crop((60,680,W-60,H-50)).filter(ImageFilter.GaussianBlur(1.6)); im.paste(body,(60,680))
    return im
def page_edges(seed,W=900,H=200):
    """side of a thick stack of paper: many uneven lines"""
    rng=random.Random(seed); im=Image.new('RGB',(W,H),(214,206,188)); d=ImageDraw.Draw(im)
    for y in range(0,H,2): c=rng.randint(170,225); d.line([(0,y),(W,y)],fill=(c,c-6,c-18))
    return im.filter(ImageFilter.GaussianBlur(0.6))
def save(im,name): p=os.path.join(TEX,name); im.save(p); return p

# ------------------------------------------------------------------ materials
def img_mat(name,path,rough=0.85,sheen=0.15,translucent=0.08):
    m=bpy.data.materials.new(name); N=m.node_tree.nodes; L=m.node_tree.links; b=N['Principled BSDF']
    t=N.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(path); L.new(t.outputs['Color'],b.inputs['Base Color'])
    b.inputs['Roughness'].default_value=rough; b.inputs['Sheen Weight'].default_value=sheen
    try: b.inputs['Subsurface Weight'].default_value=translucent; b.inputs['Subsurface Radius'].default_value=(0.002,0.002,0.002)
    except Exception: pass
    nz=N.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value=900; bp=N.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=0.08
    L.new(nz.outputs['Fac'],bp.inputs['Height']); L.new(bp.outputs['Normal'],b.inputs['Normal'])
    return m
def plain(name,col,rough=0.8):
    m=bpy.data.materials.new(name); b=m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; return m

# ------------------------------------------------------------------ meshes
def sheet(name,w,h,loc,mat,rz=0.0,curl=0.006,lift=0.004,seed=0,nx=24,ny=32,thick=0.0003,rot=(0,0,0),bend_axis='y',bend=0.0):
    """a single sheet: gentle waves, one or two corners lifted, slight thickness. bend: curve along an axis (metres of sag)."""
    rng=random.Random(seed)
    me=bpy.data.meshes.new(name); bm=bmesh.new(); uv=bm.loops.layers.uv.new('UVMap')
    ph1,ph2=rng.uniform(0,6.3),rng.uniform(0,6.3); cx,cy=rng.choice((-1,1)),rng.choice((-1,1))
    vs=[[None]*(nx+1) for _ in range(ny+1)]
    for j in range(ny+1):
        for i in range(nx+1):
            u,v=i/nx,j/ny; x,y=(u-0.5)*w,(v-0.5)*h
            z=curl*(math.sin(u*3.1+ph1)*0.5+math.sin(v*2.3+ph2)*0.5)*0.5
            cu=max(0,(u-0.5)*cx*2); cv=max(0,(v-0.5)*cy*2); z+=lift*(cu*cv)**2*4
            if bend: t_=(u if bend_axis=='x' else v)-0.5; z+=bend*(1-4*t_*t_)
            vs[j][i]=bm.verts.new((x,y,z))
    for j in range(ny):
        for i in range(nx):
            f=bm.faces.new((vs[j][i],vs[j][i+1],vs[j+1][i+1],vs[j+1][i]))
            for lp,(a,b_) in zip(f.loops,((i,j),(i+1,j),(i+1,j+1),(i,j+1))): lp[uv].uv=(a/nx,b_/ny)
    bm.to_mesh(me); bm.free()
    for p in me.polygons: p.use_smooth=True
    o=bpy.data.objects.new(name,me); link(o); o.location=loc; o.rotation_euler=(rot[0],rot[1],rot[2]+math.radians(rz)); me.materials.append(mat)
    if thick: s=o.modifiers.new('t','SOLIDIFY'); s.thickness=thick; s.offset=-1
    return o
def bound_book(name,loc,rz,left_tex,right_tex,w=0.25,h=0.34,cover=(0.25,0.05,0.04),seed=0):
    """an open bound register/ledger: two curved page blocks rising to the spine, a cloth cover under them"""
    x,y,z=loc; c,s=math.cos(math.radians(rz)),math.sin(math.radians(rz))
    def P(dx,dy,dz=0): return (x+dx*c-dy*s,y+dx*s+dy*c,z+dz)
    cm=plain(name+'_cv',cover,0.6)
    cv=sheet(name+'_cover',2*w+0.03,h+0.02,P(0,0,0.002),cm,rz=rz,curl=0.0,lift=0.0,thick=0.004,seed=seed)
    for k,(sx,tex) in enumerate(((-1,left_tex),(1,right_tex))):
        # page block thickness
        blk=sheet(f'{name}_blk{k}',w,h,P(sx*w/2,0,0.006),plain(name+f'_pg{k}',(0.8,0.77,0.68)),rz=rz,curl=0.0,lift=0.0,thick=0.008,seed=seed+k,bend=0.0)
        pg=sheet(f'{name}_page{k}',w,h,P(sx*w/2,0,0.0145),img_mat(f'{name}_pm{k}',tex),rz=rz,curl=0.002,lift=0.0,seed=seed+k*7)
        # curve: page rises towards the spine (x=0)
        for v in pg.data.vertices:
            u=(v.co.x/w+0.5) if sx>0 else (0.5-v.co.x/w)   # 0 at spine side
            v.co.z+=0.018*math.exp(-u*7)+0.004*(1-u)
        for v in blk.data.vertices:
            u=(v.co.x/w+0.5) if sx>0 else (0.5-v.co.x/w); v.co.z+=0.012*math.exp(-u*7)
    return cv
def folder(name,loc,rz,inner_tex,cover_col=(0.62,0.5,0.3),open_deg=0.0,seed=0,w=0.24,h=0.32):
    """a manila case file: back cover, the paper inside (sticking out a little), front cover (optionally lifted), a tab"""
    x,y,z=loc; cm=plain(name+'_mc',cover_col,0.75)
    back=sheet(name+'_back',w+0.01,h+0.01,(x,y,z+0.001),cm,rz=rz,curl=0.001,lift=0.0,thick=0.0006,seed=seed)
    pg=sheet(name+'_page',w-0.006,h-0.01,(x+0.004,y+0.006,z+0.003),img_mat(name+'_pm',inner_tex),rz=rz+1.5,curl=0.002,lift=0.003,seed=seed+3)
    tab=sheet(name+'_tab',0.07,0.02,(x+w*0.25,y+(h+0.01)/2+0.009,z+0.001),cm,rz=rz,curl=0,lift=0,thick=0.0006,seed=seed)
    return back,pg
def stack(name,loc,rz,w,h,t,cover_tex,edge_tex,seed=0,cover_col=(0.75,0.72,0.62)):
    """a thick report: textured page edges on the sides, a slightly bowed cover sheet on top, two loose sheets underneath"""
    x,y,z=loc
    me=bpy.data.meshes.new(name); bm=bmesh.new(); bmesh.ops.create_cube(bm,size=1.0); bm.to_mesh(me); bm.free()
    o=bpy.data.objects.new(name,me); link(o); o.scale=(w,h,t); o.location=(x,y,z+t/2); o.rotation_euler=(0,0,math.radians(rz))
    em=img_mat(name+'_edge',edge_tex,0.9); me.materials.append(em)
    bv=o.modifiers.new('b','BEVEL'); bv.width=0.0015/t; bv.segments=2
    # wavy pile: shift a few vertical loops would need subdiv; instead add 3 thin offset sheets at the bottom
    for k in range(3):
        sheet(f'{name}_loose{k}',w*0.98,h*0.98,(x+random.Random(seed+k).uniform(-0.01,0.01),y+random.Random(seed+9+k).uniform(-0.01,0.01),z+0.0005+k*0.0006),plain(f'{name}_lp{k}',(0.82,0.79,0.7)),rz=rz+random.Random(seed+k).uniform(-4,4),curl=0.001,lift=0.004,seed=seed+k)
    cv=sheet(name+'_cover',w*1.005,h*1.005,(x,y,z+t+0.0006),img_mat(name+'_cm',cover_tex,0.7),rz=rz+0.6,curl=0.0015,lift=0.003,seed=seed+5,thick=0.0008)
    return o
