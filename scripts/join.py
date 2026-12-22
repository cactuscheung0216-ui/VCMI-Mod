from diag8 import *
from PIL import ImageDraw,ImageFilter,ImageChops
import math
f=base/'config/factions.json';data=json.loads(f.read_text('utf-8-sig'));s=data['subspace']['town']['siege']
def read(n):return Image.open('b_'+n+'.png').convert('RGBA')
def group(k,tags):
 gs=s
 for key in k.split('.'):gs=gs[key]
 imgs={}
 for tag in tags.split():
  a=read({'TPWL':'REAR','DRW1':'DRW2','DRWC':'DRW2'}.get(tag,tag))
  if tag.startswith('WA6'):
   a.putalpha(ImageChops.subtract(a.getchannel('A'),read('TW21').getchannel('A')))
  if tag.startswith('DRW'):
   mask=Image.new('RGBA',a.size);mask.paste((14,7,27,255),mask=read('DOOR').getchannel('A'))
   mask.alpha_composite(a);a=mask
  if not tag.endswith('C') and not tag.startswith('DRW'):
   sh=Image.new('RGBA',a.size,(28,11,46,0))
   sh.putalpha(a.getchannel('A').filter(ImageFilter.GaussianBlur(6)).point(lambda p:p*.42))
   a1=Image.new('RGBA',a.size);a1.alpha_composite(sh,(9,5));a1.alpha_composite(a);a=a1
  imgs[tag]=a
 boxes=[a.getbbox() for a in imgs.values()]
 l,t,r,b=[(min if j<2 else max)(q[j] for q in boxes) for j in range(4)]
 l=l//2;t=t//2;r=(r+1)//2;b=(b+1)//2
 gs.update(x=l,y=t)
 for tag,a in imgs.items():
  q=a.crop((2*l,2*t,2*r,2*b));q.save(H/('AX'+tag+'.png'));q.resize((r-l,b-t),Image.Resampling.LANCZOS).save(S/('AX'+tag+'.png'))
for k,g in [('static.background','TPWL'),('gate.gate','DRW1 DRW2 DRW3 DRWC'),('gate.arch','ARCH'),('static.top','WA5'),('static.bottom','WA2')]:group(k,g)
for k,g in zip(['upper','upperMid','bottomMid','bottom'],['WA6','WA4','WA3','WA1']):group('walls.'+k,' '.join(g+str(j) for j in range(1,4)))
for k,g,x,y in [('top','TW2',608,105),('keep','MAN',760,226),('bottom','TW1',608,461)]:
 group('towers.'+k+'.tower',g+'1 '+g+'2');group('towers.'+k+'.battlement',g+'C')
 s['towers'][k]['creature'].update(x=x-253,y=y-235)
back=Image.open('../v8/'+str(H/'AXBACK.png')).convert('RGBA')
sh=Image.new('RGBA',back.size);d=ImageDraw.Draw(sh)
for x,y,r in [(608,165,43),(760,357,44),(608,536,46),(515,322,26)]:d.ellipse(((x-r)*2,(y-13)*2,(x+r)*2,(y+18)*2),fill='#21103580')
back.alpha_composite(sh.filter(ImageFilter.GaussianBlur(8)));back.alpha_composite(read('DOOR'))
back.save(H/'AXBACK.png');back.resize((800,556),Image.Resampling.LANCZOS).save(S/'AXBACK.png')
f.write_text(json.dumps(data,ensure_ascii=False,indent=2),'utf8')
p=base.parent/'mod.json';mod=json.loads(p.read_text('utf8'));mod.update(version='9.2.0',description='亚空间 9.2 · 星垒 | Blender 立体城防、三座箭塔、吊桥、破城与墙体损毁。VCMI 1.7.5');p.write_text(json.dumps(mod,ensure_ascii=False,indent=2),'utf8')
exec(Path('review8.py').read_text().split('frames=[]')[0].replace('fort8','fort9').replace('mini8','mini9'))



