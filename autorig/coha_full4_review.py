from standard import *
D=ROOT.parent/'workspace/autorig/coha-v4-full'
from PIL import ImageFont,ImageDraw
from math import cos,sin
from zipfile import ZipFile
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',16)
names={56:'Cổ Hà'}
html='<meta charset="utf-8"><style>body{background:#101422;color:#eef;font:16px system-ui;text-align:center}img{max-width:100%}a{color:#7de}</style><h1>Cổ Hà V4 · Spine · 1×</h1>'
for n,name in names.items():
 d=D/str(n);w=read(d/'world.json');bones=[b['name'] for b in read(d/'rig.json')['bones']]
 for i in range(1,5):
  k='Skill'+str(i);a,b=[f'S{i}_{suffix}' for suffix in ['Gong','Tung']]
  l,r=w.pop(a)['frames'],w.pop(b)['frames']
  assert np.allclose(l[-1][1],r[0][1],atol=.01)
  for x,y in zip(l[-1][0],r[0][0]):assert np.allclose(x[0],y[0],atol=.01) and abs(x[3]-y[3])<.01
  w[k]={'frames':l[:-1]+r}
  (d/k).mkdir(exist_ok=True)
  for index,file in enumerate(sorted((d/a).glob('*.webp'))+sorted((d/b).glob('*.webp'))):shutil.copyfile(file,d/k/f'{index:03}.webp')
  subprocess.run(['ffmpeg','-v','error','-y','-framerate','50','-i',str(d/k/'%03d.webp'),'-vf','split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=bayer',str(d/(k+'.gif'))],check=True)
 html+=f'<h2>{name}</h2>'
 for k in ['Idle','Move','Attack_1','Attack_2','Skill1','Skill2','Skill3','Skill4','Die']:
  v=w[k]
  target=d/(k+'Rig.gif')
  p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','896x385','-r','50','-i','-','-vf','split[a][b];[a]palettegen[pal];[b][pal]paletteuse=dither=bayer','-loop','0',str(target)],stdin=subprocess.PIPE)
  for f,(meshes,B) in enumerate(v['frames'][:-1]):
   im=Image.new('RGB',(896,385));a=Image.open(d/k/f'{f:03}.webp');im.paste(a);im.paste(a,(448,0));g=ImageDraw.Draw(im)
   for off,label in [(0,name),(448,'Spine')]:g.text((off+19,14),f'{label}   /   {k}   ·   1×',font=font,fill='#e4edff')
   def pt(i):return (672+.63*B[i][0],352.1-.63*B[i][1])
   for i,b in enumerate(bones):
    if not i or b.startswith('fx_') or b in ('fold','sleep','vest','shoulder','underHair','inside','lockFill','hairEnds','fallenHair'):continue
    if k=='Idle' and b.startswith(('thigh','calf')):continue
    if k=='Die' and f>68 and b in ('hair','hairMid','hairEnd','lock'):continue
    j=B[i][2];x,y=pt(i);col='#75edff' if b.endswith('1') else '#ffbc55' if b.endswith('0') else '#9af4ac'
    if j and not (b=='censer' and k=='Die' and f>32):g.line([pt(j),(x,y)],fill=col,width=2)
    if b in ['bootNear','bootFar'] and k!='Idle':
     g.line([pt(bones.index('calf'+b[4:])),pt(i)],fill='#6ef0ff',width=2)
    if b=='grip' and n!=56 and not(k=='Die' and f>34):g.line([(x,y),(x+91*cos(B[i][3]),y-91*sin(B[i][3]))],fill='#ff70b4',width=2)
    g.ellipse((x-3,y-3,x+3,y+3),fill=col,outline='#131433')
   p.stdin.write(im.tobytes())
  p.stdin.close();assert p.wait()==0
  for path in [target,d/(k+'.gif')]:
   a=Image.open(path);assert a.n_frames==len(v['frames'])-1
   for i in range(a.n_frames):a.seek(i);assert a.info['duration']==20
  html+=f'<p><a href="{n}/{k}.gif">{k} · GIF sạch</a></p><img loading="lazy" src="{n}/{k}Rig.gif">'
(D/'Review.html').write_text(html)
with ZipFile(D/'CoHa-V4.zip','w') as z:
 for p in [D/'Review.html',*D.glob('*/*.gif')]:
  if not ('_Gong' in p.name or '_Tung' in p.name):z.write(p,p.relative_to(D))
