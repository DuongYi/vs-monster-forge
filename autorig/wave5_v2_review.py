from wave5_v2 import *
from PIL import ImageFont
from zipfile import ZipFile
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',16)
names={61:'Nham Tương Hỏa Linh',63:'Hắc Minh Vệ',67:'Thú Nhân Mộ Lan Cốc'}
html='<meta charset="utf-8"><style>body{background:#101422;color:#eef;font:16px system-ui;text-align:center}img{max-width:100%}a{color:#7de}</style><h1>Đợt 5 V2 · Spine · 1×</h1>'
for n,name in names.items():
 d=D/str(n);w=read(d/'world.json');bones=[b['name'] for b in read(d/'rig.json')['bones']]
 html+=f'<h2>{name}</h2>'
 for k,v in w.items():
  target=d/(k+'Rig.gif')
  p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','896x385','-r','50','-i','-','-vf','split[a][b];[a]palettegen[pal];[b][pal]paletteuse=dither=bayer','-loop','0',str(target)],stdin=subprocess.PIPE)
  for f,(meshes,B) in enumerate(v['frames'][:-1]):
   im=Image.new('RGB',(896,385));a=Image.open(d/k/f'{f:03}.webp');im.paste(a);im.paste(a,(448,0));g=ImageDraw.Draw(im)
   for off,label in [(0,name),(448,'Spine')]:g.text((off+19,14),f'{label}   /   {k}   ·   1×',font=font,fill='#e4edff')
   def pt(i):return (672+.553*B[i][0],352.1-.553*B[i][1])
   for i,b in enumerate(bones):
    if not i or b.startswith('fx_') or (n==61 and k=='Die' and f>70):continue
    j=B[i][2];x,y=pt(i);col='#75edff' if b.endswith('1') else '#ffbc55' if b.endswith('0') else '#9af4ac'
    if j:g.line([pt(j),(x,y)],fill=col,width=2)
    if b=='grip' and not(k=='Die' and f>34):g.line([(x,y),(x+81*cos(B[i][3]),y-81*sin(B[i][3]))],fill='#ff70b4',width=2)
    g.ellipse((x-3,y-3,x+3,y+3),fill=col,outline='#131433')
   p.stdin.write(im.tobytes())
  p.stdin.close();assert p.wait()==0
  for path in [target,d/(k+'.gif')]:
   a=Image.open(path);assert a.n_frames==len(v['frames'])-1
   for i in range(a.n_frames):a.seek(i);assert a.info['duration']==20
  html+=f'<p><a href="{n}/{k}.gif">{k} · GIF sạch</a></p><img loading="lazy" src="{n}/{k}Rig.gif">'
(D/'Review.html').write_text(html)
with ZipFile(D/'Dot5-V2.zip','w') as z:
 for p in [D/'Review.html',*D.glob('*/*.gif')]:z.write(p,p.relative_to(D))
