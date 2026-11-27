"""R12 textures: windowsill carvings/stains (R=carved grooves, G=cup rings & tea stains, B=ballpoint ink),
yellowed packing tape on glass (RGBA), and two vertical couplet banners for the facade."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
import random, math
from pathlib import Path
R=Path(__file__).resolve().parent/'assets'/'r12'
FONT='/home/box/.fonts/noto-sc/NotoSansSC[wght].ttf'
def font(sz,w):
    f=ImageFont.truetype(FONT,sz)
    try: f.set_variation_by_axes([w])
    except Exception: pass
    return f
rng=random.Random(12)
# ---- sill: 2.10 m x 0.19 m  -> 4096 x 371 px (~2 mm / px)
W,H=4096,371
r=Image.new('L',(W,H),0); g=Image.new('L',(W,H),0); b=Image.new('L',(W,H),0)
dr=ImageDraw.Draw(r); dg=ImageDraw.Draw(g); db=ImageDraw.Draw(b)
def carve(text,x,y,sz,ang):
    im=Image.new('L',(sz*len(text)+40,sz+40),0); d=ImageDraw.Draw(im)
    d.text((20,10),text,font=font(sz,300),fill=255)
    im=im.rotate(ang,expand=True,resample=Image.BICUBIC)
    # hand-scratched, not typeset: wobble the strokes and break them where the knife skipped
    import numpy as np
    a=np.array(im).astype(np.float32); hh,ww=a.shape
    yy,xx=np.mgrid[0:hh,0:ww]
    dx=(3.0*np.sin(yy/7.0+rng.random()*6)+2.0*np.sin(yy/2.3)).astype(int); dy=(2.5*np.sin(xx/9.0+rng.random()*6)).astype(int)
    a=a[np.clip(yy+dy,0,hh-1),np.clip(xx+dx,0,ww-1)]
    brk=np.random.RandomState(x).rand(hh//6+1,ww//6+1).repeat(6,0).repeat(6,1)[:hh,:ww]
    a=np.where(brk<0.22,a*0.25,a)
    im=Image.fromarray(np.clip(a,0,255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3)).filter(ImageFilter.GaussianBlur(0.7))
    r.paste(Image.eval(im,lambda v:min(255,int(v*1.2))),(x,y),im)
carve('正正正正正正正丅',300,60,110,3)        # tally: days counted down to the exam
carve('早',1650,150,150,-8)
carve('加油！',2150,40,120,4)
carve('2000.6.7',2700,190,90,-2)
carve('高三(2)班',3350,70,100,6)
for _ in range(90):   # knife scratches and compass-point gouges
    x=rng.randint(0,W); y=rng.randint(0,H); L=rng.randint(30,260); a=rng.uniform(-0.5,0.5)
    dr.line([(x,y),(x+L*math.cos(a),y+L*math.sin(a))],fill=rng.choice([150,200,255]),width=rng.choice([2,3,4]))
for cx,cy,rad in [(3880,200,52),(3800,170,50),(1180,250,48),(980,120,47)]:   # tea-glass rings (glass is 7 cm)
    for k in range(3):
        dg.ellipse([cx-rad-k,cy-rad-k,cx+rad+k,cy+rad+k],outline=rng.randint(140,220),width=rng.randint(3,7))
for _ in range(6):    # dried tea splashes
    cx,cy=rng.randint(3500,4050),rng.randint(40,330)
    dg.ellipse([cx-rng.randint(10,40),cy-rng.randint(5,20),cx+rng.randint(10,40),cy+rng.randint(5,20)],fill=rng.randint(60,120))
for _ in range(14):   # blue ballpoint doodles
    x=rng.randint(100,W-300); y=rng.randint(30,H-30)
    pts=[(x+i*12,y+12*math.sin(i*0.9+rng.random())) for i in range(rng.randint(5,20))]
    db.line(pts,fill=200,width=3)
g=g.filter(ImageFilter.GaussianBlur(1.5))
Image.merge('RGB',(r,g,b)).save(R/'sill_wear.png')
# ---- tape on glass (one pane 0.88 x 1.18 m -> 880 x 1180 px)
W,H=880,1180
t=Image.new('RGBA',(W,H),(0,0,0,0)); d=ImageDraw.Draw(t)
def strip(p0,p1,wid,col,torn=True):
    (x0,y0),(x1,y1)=p0,p1; L=math.hypot(x1-x0,y1-y0); ux,uy=(x1-x0)/L,(y1-y0)/L; nx,ny=-uy,ux
    pts=[]
    for i in range(0,int(L)+1,8):
        e=rng.uniform(-3,3); pts.append((x0+ux*i+nx*(wid/2+e),y0+uy*i+ny*(wid/2+e)))
    back=[]
    for i in range(0,int(L)+1,8):
        e=rng.uniform(-3,3); back.append((x0+ux*i-nx*(wid/2+e),y0+uy*i-ny*(wid/2+e)))
    if torn:
        endpts=[(x1+ux*rng.uniform(-10,10)+nx*k,y1+uy*rng.uniform(-10,10)+ny*k) for k in range(int(wid/2),-int(wid/2),-6)]
    else: endpts=[]
    d.polygon(pts+endpts+back[::-1],fill=col)
amber=(196,150,70,200)
strip((40,60),(840,1120),48,amber)          # typhoon X-tape, years old, yellowed
strip((840,60),(40,1120),48,(190,140,62,205))
strip((300,30),(580,40),44,(205,165,90,170)) # leftover tape from a torn-down notice
for _ in range(40):   # dirt caught in the tape glue
    x,y=rng.randint(0,W),rng.randint(0,H)
    d.ellipse([x,y,x+rng.randint(2,6),y+rng.randint(2,6)],fill=(70,55,30,230))
t=t.filter(ImageFilter.GaussianBlur(0.8)); t.save(R/'glass_tape.png')
# ---- vertical couplets 1.3 x 9.0 m -> 520 x 3600
for name,text in (('couplet_L','十年寒窗磨一剑'),('couplet_R','六月沙场试锋芒')):
    W,H=520,3600
    im=Image.new('RGB',(W,H),(150,10,14)); d=ImageDraw.Draw(im)
    for x in range(0,W,3):
        v=rng.randint(-8,8); d.line([(x,0),(x,H)],fill=(150+v,10+v//4,14+v//4))
    im=im.filter(ImageFilter.GaussianBlur(0.6)); d=ImageDraw.Draw(im)
    f=font(400,800); step=H/len(text)
    for i,ch in enumerate(text):
        bb=d.textbbox((0,0),ch,font=f); cw=bb[2]-bb[0]; chh=bb[3]-bb[1]
        d.text(((W-cw)/2-bb[0],i*step+(step-chh)/2-bb[1]),ch,font=f,fill=(246,214,92))
    d.line([(18,0),(18,H)],fill=(110,5,8),width=4); d.line([(W-18,0),(W-18,H)],fill=(110,5,8),width=4)
    im.save(R/f'{name}.png')
print('ok')
