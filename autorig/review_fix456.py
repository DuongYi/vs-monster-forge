from fix456 import *
from review456 import names,encode,font,Image,ImageDraw
import zipfile
timings=json.loads((dest/'timing.json').read_text())
def frames(n,key,old=False):
 d=out/str(n);q=json.loads((d/'qa.json').read_text())
 def get(k,j):
  folder=d if old or not (dest/str(n)/k).is_dir() else dest/str(n)
  return Image.open(folder/k/f'{j:03}.webp').convert('RGB')
 if key.startswith('Skill'):
  keys=['S'+key[-1]+s for s in ['_Gong','_Tung']]
 else:keys=[key]
 return [get(k,j) for k in keys for j in range(q[k]['samples'])]
def make(n):
 d=dest/str(n);d.mkdir(exist_ok=True)
 keys=(['Move'] if n in [56,63,67] else [])+(['Die'] if n in [63,67] else [])+['Skill'+str(i+1) for i,v in enumerate(timings.get(str(n),[]))]
 for k in keys:
  fs=frames(n,k)
  encode(d/(k+'.gif'),fs)
  if k.startswith('Skill') and (n,k)!=(59,'Skill3'):continue
  before=frames(n,k,True);comp=[]
  for old,new in zip(before,fs):
   img=Image.new('RGB',(896,385),'#181e2d');g=ImageDraw.Draw(img)
   for x,src,label,c in [(0,old,'Cũ','#ffbf99'),(448,new,'Mới','#74ebcb')]:
    img.paste(src,(x,0))
    g.text((x+16,12),label+'    /    '+names[n]+'    ·    '+k+'    1×',font=font,fill=c)
   g.line((447,6,447,379),fill='#455470')
   comp.append(img)
  encode(d/(k+'-compare.gif'),comp)
 print(n,'ok',flush=True)
 return keys
if __name__=='__main__':
 ns=[63,67,56,59,30,31,42,45,51]
 with concurrent.futures.ThreadPoolExecutor(3) as pool:items=dict(zip(ns,pool.map(make,ns)))
 html="""<!doctype html><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Spine · Đợt 4–6</title><style>body{background:#0e1320;color:#eef4ff;font:16px system-ui;max-width:920px;margin:auto;padding:18px}a{color:#8fe3d4}h2{margin-top:42px}img{max-width:100%;display:block;border-radius:10px}section{display:flex;gap:12px;flex-wrap:wrap}p{color:#bdcce2}</style><h1>Đợt 4–6 · GIF 1×</h1><p>50 hình/giây · 24 skill gồm gồng và tung liên tiếp. Thời lượng ghi bên dưới chỉ tính pha tung. GIF so sánh Skill 3 hiển thị trọn hai clip để đối chiếu đường chùy.</p>"""
 files=[]
 for n,keys in items.items():
  html+=f'<h2>{names[n]}</h2><section>'
  for k in keys:
   base=str(n)+'/'+k;files.append(base+'.gif');compare=base+'-compare.gif'
   detail=(' · '+str(timings[str(n)][int(k[-1])-1]).replace('.',',')+' s') if k.startswith('Skill') else ''
   html+=f'<div><a href="{base}.gif">{k}{detail}</a>'
   if (dest/compare).exists():
    html+=f'　<a href="{compare}">Cũ và mới</a>';files.append(compare)
   html+=f'<img loading="lazy" src="{base}.gif"></div>'
  html+='</section>'
 (dest/'index.html').write_text(html)
 with zipfile.ZipFile(dest/'Review-1x.zip','w',zipfile.ZIP_DEFLATED) as z:
  for f in files+['index.html','timing.json']:z.write(dest/f,f)
 assert len(files)==35
