#!/usr/bin/env python3
"""Side-by-side and native crops for D7l. Cameras are not identical across rounds."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
R=Path(__file__).resolve().parent
d5=Image.open(R.parent/'lookdev_round5_volumetric/previews/d5e_day_1440x1080_512spp.png').convert('RGB')
d6=Image.open(R.parent/'lookdev_round6_shafts/previews/d6e_day_1440x1080_512spp.png').convert('RGB')
d7=Image.open(R/'previews/d7l_1440x1080_512spp.png').convert('RGB')
assert d5.size==d6.size==d7.size==(1440,1080)
fontp=R.parent/'lookdev_round3_life/assets/NotoSansSC.ttf'
F=ImageFont.truetype(str(fontp),22)
try: F.set_variation_by_axes([600])
except Exception: pass
S=ImageFont.truetype(str(fontp),16)
W,H=1440,1080
cw,ch=480,360
c=Image.new('RGB',(1440,430),(24,25,25)); d=ImageDraw.Draw(c)
labels=[
    (0,'D5e｜闭合走廊，光柱基本看不见'),
    (480,'D6e｜乳白雾+尽头缺墙（机位不同）'),
    (960,'D7l｜回到闭合走廊，低密度日光体积'),
]
for x,t in labels:
    d.text((x+10,10),t,font=F,fill=(235,233,225))
c.paste(d5.resize((cw,ch),Image.Resampling.LANCZOS),(0,42))
c.paste(d6.resize((cw,ch),Image.Resampling.LANCZOS),(480,42))
c.paste(d7.resize((cw,ch),Image.Resampling.LANCZOS),(960,42))
d.text((10,408),'三张均是真实 Cycles 帧缩放拼接，无后期假光束。D5e/D7l 同为朝向闭合尽头；D6e 机位相反。未经终审。',font=S,fill=(192,190,184))
out=R/'previews/d5e_d6e_vs_d7l_review.jpg'
assert not out.exists(), out
c.save(out,quality=96,subsampling=0)
# Native 1:1 crops from the 1440 D7l frame.
crops={
    'shafts_air':(450,270,936,648),      # mid-hall aerial blades against the dark end
    'shafts_floor':(144,576,810,1080),   # window-cut sheets on the floor
    'wear_door':(0,144,360,900),         # first door, dado, local marks
}
for name,box in crops.items():
    p=R/f'previews/d7l_crop_{name}_native.png'
    assert not p.exists(), p
    d7.crop(box).save(p)
print('review and native crops written')
