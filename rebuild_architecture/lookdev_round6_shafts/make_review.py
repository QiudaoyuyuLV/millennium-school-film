from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
R=Path(__file__).resolve().parent
old=Image.open(R.parent/'lookdev_round5_volumetric/previews/d5e_day_1440x1080_512spp.png').convert('RGB')
new=Image.open(R/'previews/d6e_day_1440x1080_512spp.png').convert('RGB')
assert old.size==new.size==(1440,1080)
fontp=R.parent/'lookdev_round3_life/assets/NotoSansSC.ttf'
F=ImageFont.truetype(str(fontp),26)
try:F.set_variation_by_axes([600])
except Exception: pass
S=ImageFont.truetype(str(fontp),20)
c=Image.new('RGB',(1440,700),(24,25,25)); d=ImageDraw.Draw(c)
d.text((18,14),'D5e｜光柱基本看不见',font=F,fill=(235,233,225))
d.text((738,14),'D6e｜逆光体积光柱（机位已改）',font=F,fill=(235,233,225))
c.paste(old.resize((720,540),Image.Resampling.LANCZOS),(0,58))
c.paste(new.resize((720,540),Image.Resampling.LANCZOS),(720,58))
d.text((18,612),'机位/焦段/太阳方向均已重设，不是同机位AB。仅缩放拼接真实Blender帧，无假光束。',font=S,fill=(192,190,184))
d.text((18,644),'未经终审。',font=S,fill=(192,190,184))
p=R/'previews/d5e_vs_d6e_review.jpg'; assert not p.exists(); c.save(p,quality=96,subsampling=0)
# Native crops: shafts over windows, and wear on the classroom wall/door.
for name,box in [('shafts',(80,40,720,760)),('wear_wall',(900,200,1440,1000))]:
    crop=new.crop(box)
    p=R/f'previews/d6e_crop_{name}_native.png'; assert not p.exists(); crop.save(p)
print('review and native crops written')
