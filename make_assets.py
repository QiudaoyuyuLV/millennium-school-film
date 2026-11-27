from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
import shutil,json
from fontTools.ttLib import TTFont
ROOT=Path(__file__).resolve().parent
font=Path('/home/box/.fonts/noto-sc/NotoSansSC[wght].ttf')
dst=ROOT/'assets/NotoSansSC.ttf'
if not dst.exists(): shutil.copy2(font,dst)
phrases={'hero':'提高一分，干掉千人','study':'只要学不死，就往死里学','surpass':'多考一分，超越千人','classroom':'高三（2）班'}
cmap=TTFont(dst).getBestCmap()
for key,text in phrases.items():
 missing=[c for c in text if ord(c) not in cmap]
 assert not missing,(key,missing)
 w,h=(4096,256) if key!='classroom' else (1024,256)
 img=Image.new('RGB',(w,h),(155,12,15) if key!='classroom' else (220,213,188))
 d=ImageDraw.Draw(img); fs=int(h*(.80 if key!='classroom' else .64))
 f=ImageFont.truetype(str(dst),fs); f.set_variation_by_axes([700])
 while d.textlength(text,font=f)>w*.90:
  fs-=2; f=ImageFont.truetype(str(dst),fs); f.set_variation_by_axes([700])
 d.text((w/2,h/2),text,font=f,fill=(240,222,174) if key!='classroom' else (29,45,36),anchor='mm',stroke_width=1)
 img.save(ROOT/f'assets/{key}.png')
(ROOT/'assets/text_manifest.json').write_text(json.dumps(phrases,ensure_ascii=False,indent=2),encoding='utf8')
print('ASSETS_OK',phrases)
