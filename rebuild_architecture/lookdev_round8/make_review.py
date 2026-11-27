#!/usr/bin/env python3
"""D7l vs D8p same-family closed-end lookdev, plus native crops."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
R=Path(__file__).resolve().parent
old=Image.open(R.parent/'lookdev_round7/previews/d7l_1440x1080_512spp.png').convert('RGB')
new=Image.open(R/'previews/d8p_1440x1080_512spp.png').convert('RGB')
assert old.size==new.size==(1440,1080)
fontp=R.parent/'lookdev_round3_life/assets/NotoSansSC.ttf'
F=ImageFont.truetype(str(fontp),26)
try: F.set_variation_by_axes([600])
except Exception: pass
S=ImageFont.truetype(str(fontp),18)
c=Image.new('RGB',(1440,700),(24,25,25)); d=ImageDraw.Draw(c)
d.text((18,14),'D7l｜远处一束丁达尔，旧痕几乎读不出',font=F,fill=(235,233,225))
d.text((738,14),'D8p｜同构图框架，非均匀体积+放大旧痕',font=F,fill=(235,233,225))
c.paste(old.resize((720,540),Image.Resampling.LANCZOS),(0,58))
c.paste(new.resize((720,540),Image.Resampling.LANCZOS),(720,58))
d.text((18,612),'两张均是真实 Cycles 1440 帧缩放拼接，无后期假光束。机位同属闭合走廊中轴，D8p 略后退 20cm。未经终审。',font=S,fill=(192,190,184))
out=R/'previews/d7l_vs_d8p_review.jpg'
assert not out.exists(), out
c.save(out,quality=96,subsampling=0)
crops={
    'shafts_air':(480,260,1080,700),
    'shafts_floor':(130,520,900,1080),
    'wear_left':(0,140,520,920),
    'wear_sill':(780,420,1440,980),
}
for name,box in crops.items():
    p=R/f'previews/d8p_crop_{name}_native.png'
    assert not p.exists(), p
    new.crop(box).save(p)
print('review and native crops written')
