from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
R=Path(__file__).resolve().parent;P=R/'previews';old=Image.open(R.parent/'lookdev_round3_life/previews/c4_day_1440x1080_256spp.png').convert('RGB');new=Image.open(P/'d3_day_1440x1080_256spp.png').convert('RGB');assert old.size==new.size==(1440,1080)
f=ImageFont.truetype(str(R.parent/'lookdev_round3_life/assets/NotoSansSC.ttf'),26)
try:f.set_variation_by_axes([600])
except Exception:pass
c=Image.new('RGB',(1440,686),(24,25,25));d=ImageDraw.Draw(c);d.text((18,14),'C4｜旧日景',font=f,fill=(235,233,225));d.text((738,14),'D3｜同机位表面／光照重做',font=f,fill=(235,233,225));c.paste(old.resize((720,540),Image.Resampling.LANCZOS),(0,60));c.paste(new.resize((720,540),Image.Resampling.LANCZOS),(720,60));d.text((18,622),'相机位置／焦段完全不变；仅实际Blender图像缩放拼接，不补画、不调色。',font=f,fill=(192,190,184));p=P/'c4_vs_d3_same_camera.jpg';assert not p.exists();c.save(p,quality=97,subsampling=0)
for name,box in [('A_wall_coats',(170,400,560,910)),('B_sill_frame',(1030,430,1440,930))]:
 crop=new.crop(box);p=P/f'd3_crop_{name}_native.png';assert not p.exists();crop.save(p)
 # Native pixels on each side, no invented high-resolution enlargement.
 oc=old.crop(box);comparison=Image.new('RGB',(crop.width*2,crop.height+50),(24,25,25));dr=ImageDraw.Draw(comparison);dr.text((10,7),'C4',font=f,fill='white');dr.text((crop.width+10,7),'D3',font=f,fill='white');comparison.paste(oc,(0,50));comparison.paste(crop,(crop.width,50));p=P/f'c4_d3_crop_{name}_compare.png';assert not p.exists();comparison.save(p)
print('Full comparison and two native crops saved')
