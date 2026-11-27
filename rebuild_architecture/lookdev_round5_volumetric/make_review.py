from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
R=Path(__file__).resolve().parent
old=Image.open(R.parent/'lookdev_round4_surface/previews/d3_day_1440x1080_256spp.png').convert('RGB')
new=Image.open(R/'previews/d5e_day_1440x1080_512spp.png').convert('RGB')
assert old.size==new.size==(1440,1080)
fontp=R.parent/'lookdev_round3_life/assets/NotoSansSC.ttf'
F=ImageFont.truetype(str(fontp),26)
try:F.set_variation_by_axes([600])
except Exception:pass
S=ImageFont.truetype(str(fontp),20)
c=Image.new('RGB',(1440,700),(24,25,25));d=ImageDraw.Draw(c)
d.text((18,14),'D3 日景｜26mm 轴线机位',font=F,fill=(235,233,225))
d.text((738,14),'D5e 日景｜45mm + 真实体积散射',font=F,fill=(235,233,225))
c.paste(old.resize((720,540),Image.Resampling.LANCZOS),(0,58))
c.paste(new.resize((720,540),Image.Resampling.LANCZOS),(720,58))
d.text((18,612),'机位和焦段有意改变，以便光柱衬在暗墙上；不是严格同机位光照AB。',font=S,fill=(192,190,184))
d.text((18,644),'仅缩放拼接实际Blender帧，不补画、不调色、不加假光束。未经终审。',font=S,fill=(192,190,184))
p=R/'previews/d3_vs_d5e_review.jpg';assert not p.exists();c.save(p,quality=97,subsampling=0)
# Native crop of mid-hall air, where shafts should be judged, no upscaling invention.
box=(520,260,980,700)
crop=new.crop(box)
p=R/'previews/d5e_crop_shafts_native.png';assert not p.exists();crop.save(p)
print('review written',p)
