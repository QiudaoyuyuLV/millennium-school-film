"""R12b: one long horizontal spandrel banner for the S6 facade (breaks the 8x4 window grid)."""
import random
from pathlib import Path
from PIL import Image, ImageDraw, ImageFilter, ImageFont
R=Path(__file__).parent/'assets/window_banners_v2'
F=Path(__file__).parent/'assets/NotoSansSC-Black-static.ttf'
rng=random.Random(12)
for name,text,W,H in (('long_A','拼搏一百天　圆梦在六月',6500,600),):
    im=Image.new('RGB',(W,H),(156,12,16)); d=ImageDraw.Draw(im)
    for x in range(0,W,3):
        v=rng.randint(-8,8); d.line([(x,0),(x,H)],fill=(156+v,12+v//4,16+v//4))
    im=im.filter(ImageFilter.GaussianBlur(0.6)); d=ImageDraw.Draw(im)
    f=ImageFont.truetype(str(F),430); step=W/len(text)
    for i,ch in enumerate(text):
        bb=d.textbbox((0,0),ch,font=f); cw=bb[2]-bb[0]; chh=bb[3]-bb[1]
        d.text((i*step+(step-cw)/2-bb[0],(H-chh)/2-bb[1]),ch,font=f,fill=(250,240,225))
    d.line([(0,22),(W,22)],fill=(110,5,8),width=5); d.line([(0,H-22),(W,H-22)],fill=(110,5,8),width=5)
    im.save(R/f'{name}.png'); print(name,im.size)
