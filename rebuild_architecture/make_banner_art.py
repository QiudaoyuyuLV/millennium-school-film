from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
R=Path(__file__).resolve().parent
font=R/'assets/NotoSansSC.ttf'
for key,text in {'hero':'提高一分，干掉千人','study':'只要学不死，就往死里学','surpass':'多考一分，超越千人'}.items():
 w,h=4096,512;im=Image.new('RGB',(w,h),(163,15,20));d=ImageDraw.Draw(im);sz=370
 while True:
  f=ImageFont.truetype(str(font),sz);f.set_variation_by_axes([700])
  if d.textlength(text,font=f)<w*.93:break
  sz-=2
 d.text((w/2,h*.48),text,font=f,fill=(238,228,194),anchor='mm')
 # Photographic ink is not emissive; no baked light or shadow.
 im.save(R/f'assets/{key}.png')

# Side hero needs extra print margins inside a clear foreground pane. Uniform 0.92 scale preserves glyph aspect.
im=Image.open(R/'assets/hero.png');small=im.resize((round(im.width*.92),round(im.height*.92)),Image.Resampling.LANCZOS);out=Image.new('RGB',im.size,(163,15,20));out.paste(small,((im.width-small.width)//2,(im.height-small.height)//2));out.save(R/'assets/hero_side.png')
