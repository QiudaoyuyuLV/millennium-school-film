"""Window-covering slogan banners for the red phase (frame >=169). Real Chinese gaokao slogans, Noto Sans SC (OFL).
Front: painted yellow-white characters on scarlet cotton. Alpha channel unused; G channel separates paint from cloth."""
from PIL import Image, ImageDraw, ImageFont, ImageFilter
from fontTools.ttLib import TTFont
import json, random
from pathlib import Path
R=Path(__file__).resolve().parent
FONT='../assets/NotoSansSC.ttf'
SLOGANS=[ # (lower, upper) per window bay, bay 0 nearest the start of the hall
 ('提高一分，干掉千人','只要学不死，就往死里学'),
 ('多考一分，超越千人','拼一载春秋，搏一生无悔'),
 ('高考不拼，何时拼','今天多流汗，明天少流泪'),
 ('提高一分，干掉千人','只要学不死，就往死里学'),
 ('多考一分，超越千人','拼一载春秋，搏一生无悔'),
 ('高考不拼，何时拼','提高一分，干掉千人'),
 ('只要学不死，就往死里学','多考一分，超越千人'),
 ('拼一载春秋，搏一生无悔','高考不拼，何时拼'),
]
cmap=TTFont(FONT).getBestCmap()
missing=sorted({c for pair in SLOGANS for s in pair for c in s if ord(c) not in cmap})
assert not missing, missing
W,H=2400,700
rng=random.Random(8)
def banner(text, seed):
    rng=random.Random(seed)
    im=Image.new('RGB',(W,H),(150,10,14))
    d=ImageDraw.Draw(im)
    # cotton weave + dye unevenness
    for y in range(0,H,3):
        v=rng.randint(-8,8); d.line([(0,y),(W,y)],fill=(150+v,10+v//4,14+v//4))
    im=im.filter(ImageFilter.GaussianBlur(0.6)); d=ImageDraw.Draw(im)
    f=ImageFont.truetype(FONT, 10)
    try: f.set_variation_by_axes([700])
    except Exception: pass
    # fit: one line, no horizontal squeeze
    size=440
    while True:
        f=ImageFont.truetype(FONT,size)
        try: f.set_variation_by_axes([700])
        except Exception: pass
        bb=d.textbbox((0,0),text,font=f)
        if bb[2]-bb[0] <= W*0.90 and bb[3]-bb[1] <= H*0.62: break
        size-=8
    bb=d.textbbox((0,0),text,font=f)
    x=(W-(bb[2]-bb[0]))//2-bb[0]; y=(H-(bb[3]-bb[1]))//2-bb[1]
    d.text((x,y),text,font=f,fill=(246,214,92))
    # faint fold creases and hem stitching
    for k in range(5):
        xx=rng.randint(100,W-100); d.line([(xx,0),(xx+rng.randint(-40,40),H)],fill=(120,6,10),width=3)
    d.line([(0,18),(W,18)],fill=(110,5,8),width=4); d.line([(0,H-18),(W,H-18)],fill=(110,5,8),width=4)
    return im,size
meta=[]
for i,(lo,up) in enumerate(SLOGANS):
    for part,t in (('lo',lo),('up',up)):
        im,size=banner(t, i*10+(part=='up'))
        p=R/f'assets/window_banners_v2/win_{i}_{part}.png'
        if not p.exists(): im.save(p)
        meta.append({'bay':i,'part':part,'text':t,'font_px':size,'file':p.name})
(R/'assets/window_banners_v2/banners.json').write_text(json.dumps({'font':'Noto Sans SC (OFL)','cmap_missing':missing,'banners':meta},ensure_ascii=False,indent=1))
print('ok',len(meta))
