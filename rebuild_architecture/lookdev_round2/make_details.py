from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from fontTools.ttLib import TTFont
import random,math,json
R=Path(__file__).resolve().parent;random.seed(637);fontfile=R/'assets/NotoSansSC.ttf';cmap=TTFont(fontfile).getBestCmap()
def font(sz,weight=600):
 f=ImageFont.truetype(str(fontfile),sz);f.set_variation_by_axes([weight]);return f
def check(t):assert not [x for x in t if ord(x) not in cmap and not x.isspace()],t
# Text remains real Chinese, whether or not small props are readable in a wide shot.
check('高三（2）班课程表星期一二三四五语文数学英语物理化学生物政治历史地理')
im=Image.new('RGB',(1024,256),(196,208,192));d=ImageDraw.Draw(im);d.rectangle((8,8,1015,247),outline=(61,80,62),width=7);d.text((512,121),'高三（2）班',font=font(132,650),fill=(35,59,44),anchor='mm');im.save(R/'assets/class_plaque.png')
im=Image.new('RGB',(900,1200),(215,207,181));d=ImageDraw.Draw(im);d.text((450,90),'课程表',font=font(76,650),fill=(54,58,43),anchor='mm');cols=['','星期一','星期二','星期三','星期四','星期五'];subjects=['语文','数学','英语','物理','化学','生物','政治','历史','地理']
for i in range(7):d.line((70+i*126,200,70+i*126,1090),fill=(82,86,67),width=2)
for j in range(10):d.line((70,200+j*98,826,200+j*98),fill=(82,86,67),width=2)
for i,t in enumerate(cols):d.text((133+i*126,248),t,font=font(26),fill=(58,61,48),anchor='mm')
for j in range(1,9):
 d.text((133,248+j*98),str(j),font=font(27),fill=(58,61,48),anchor='mm')
 for i in range(1,6):d.text((133+i*126,248+j*98),subjects[(j*2+i)%len(subjects)],font=font(32),fill=(58,61,48),anchor='mm')
im.save(R/'assets/timetable.png')
# Local transparent decals. Their physical footprints, not random global dirt, give their meaning.
def patina(name,kind):
 n=512;im=Image.new('RGBA',(n,n),(0,0,0,0));d=ImageDraw.Draw(im)
 if kind=='hand':
  for i in range(75):
   x=random.gauss(260,60);y=random.gauss(245,105);r=random.uniform(9,31);d.ellipse((x-r,y-r,x+r,y+r*1.4),fill=(49,39,23,random.randrange(10,35)))
  im=im.filter(ImageFilter.GaussianBlur(15))
 elif kind=='dust':
  for i in range(4300):
   x=random.randrange(n);y=random.randrange(n);prob=(abs(x-n/2)/(n/2))**3*.7+.10
   if random.random()<prob:d.ellipse((x,y,x+random.choice([1,2,3]),y+random.choice([1,2,4])),fill=(119,108,79,random.randrange(14,60)))
 elif kind=='rust':
  for i in range(70):
   x=random.gauss(256,82);y=random.gauss(270,62);r=random.randrange(5,23);d.ellipse((x-r,y-r,x+r,y+r),fill=(103,53,24,random.randrange(40,160)))
  im=im.filter(ImageFilter.GaussianBlur(.8))
 elif kind=='tape':
  for i in range(35):
   x=random.randrange(80,420);y=random.randrange(80,420);r=random.randrange(8,45);d.ellipse((x-r,y-r,x+r,y+r),fill=(140,113,63,random.randrange(20,60)))
  im=im.filter(ImageFilter.GaussianBlur(5))
 elif kind=='scuff':
  for i in range(40):
   x=random.gauss(256,80);y=random.gauss(256,60);d.line((x,y,x+random.uniform(40,120),y+random.uniform(-5,8)),fill=(63,57,39,random.randrange(12,50)),width=random.randrange(1,5))
  im=im.filter(ImageFilter.GaussianBlur(1))
 im.save(R/f'assets/{name}.png')
for key in ['hand','dust','rust','tape','scuff']:patina(key,key)
# Several true fabric slogans; texture aspect matches physical widths/heights in the new banners.
texts={'hero':'提高一分，干掉千人','study':'只要学不死，就往死里学','surpass':'多考一分，超越千人','effort':'拼一载春秋，搏一生无悔','vertical':'决战高考'}
for k,t in texts.items():
 check(t)
 if k=='vertical':
  im=Image.new('RGB',(512,3072),(151,12,17));d=ImageDraw.Draw(im)
  for i,ch in enumerate(t):d.text((256,384+i*768),ch,font=font(355,700),fill=(232,216,168),anchor='mm')
 else:
  im=Image.new('RGB',(4096,512),(151,12,17));d=ImageDraw.Draw(im);sz=370
  while d.textlength(t,font=font(sz,700))>3800:sz-=2
  d.text((2048,246),t,font=font(sz,700),fill=(232,218,176),anchor='mm')
 im.save(R/f'assets/banner_{k}.png')
(R/'assets/text_manifest.json').write_text(json.dumps(texts,ensure_ascii=False,indent=2),encoding='utf8')
print('LOCALIZED_ART_AND_CHINESE_OK')
