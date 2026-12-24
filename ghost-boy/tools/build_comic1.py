"""Ghost Boy Issue #1 'Seat Next to Me' (Act 1, ep 1): 1080x1920 pages from Blender stills."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
import os
R='/home/user/TanzanArt/ghost-boy'
S=R+'/animation/ep01/still_%04d.png'; O=R+'/comic'
FB='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'; FS='/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf'
W,H=1080,1920
# (frame, crop-y offset, caption box text, position)
PAGES=[
 (36,"GHOST BOY","ISSUE #1  ·  SEAT NEXT TO ME","title"),
 (36,None,"I was fifteen.","top"),
 (130,None,"Then she walked in.","top"),
 (215,None,"She sat next to me, and the whole world got quieter —\nin a good way.","top"),
 (345,None,"She laughed. I looked at my desk.","top"),
 (400,None,"I never told her.","top"),
 (540,None,"I just kept the seat.","top"),
 (540,"NEXT: ISSUE #2 — ALMOST","Follow Ghost Boy","end"),
]
def font(p,s): return ImageFont.truetype(p,s)
def wrap(d,t,f,w):
    out=[]
    for para in t.split("\n"):
        line=""
        for wd in para.split():
            tt=(line+" "+wd).strip()
            if d.textlength(tt,font=f)<=w: line=tt
            else: out.append(line); line=wd
        out.append(line)
    return out
def grain(im):
    g=Image.effect_noise(im.size,18).convert("RGB")
    return Image.blend(im,ImageChops_add(im,g),0.0) if False else im
for i,(fr,a,b,kind) in enumerate(PAGES,1):
    im=Image.open(S%fr).convert("RGB").resize((W,H),Image.LANCZOS)
    # warm grade
    im=ImageOps.autocontrast(im,cutoff=1)
    d=ImageDraw.Draw(im,"RGBA")
    if kind=="title":
        d.rectangle([0,0,W,380],fill=(18,22,48,210))
        f1=font(FS,150); d.text((W/2,170),a,font=f1,fill=(255,245,235),anchor="mm")
        d.text((W/2,300),b,font=font(FB,38),fill=(255,150,160),anchor="mm")
    elif kind=="top":
        f=font(FB,54); lines=wrap(d,b,f,W-220); h=len(lines)*70+60
        d.rounded_rectangle([60,70,W-60,70+h],radius=18,fill=(255,250,235,238),outline=(25,25,40),width=6)
        for k,l in enumerate(lines): d.text((100,100+k*70),l,font=f,fill=(25,25,40))
    else:
        d.rectangle([0,0,W,H],fill=(18,22,48,190))
        d.text((W/2,820),"GHOST BOY",font=font(FS,130),fill=(255,245,235),anchor="mm")
        d.text((W/2,980),a,font=font(FB,46),fill=(255,150,160),anchor="mm")
        d.text((W/2,1070),b,font=font(FB,40),fill=(255,255,255),anchor="mm")
    # page number + frame border
    d.rectangle([14,14,W-14,H-14],outline=(25,25,40),width=10)
    d.text((W-50,H-60),f"{i}/{len(PAGES)}",font=font(FB,30),fill=(255,255,255),anchor="rm",stroke_width=3,stroke_fill=(0,0,0))
    im.save(f"{O}/issue01-p{i:02d}.jpg",quality=92)
print("ok")
