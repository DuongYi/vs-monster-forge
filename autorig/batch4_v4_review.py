from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import subprocess,sys
D=Path(__file__).resolve().parent.parent/'workspace/autorig/batch4-v4'
names={30:'Thiếu Chủ Huyết Tông',31:'Trưởng Lão Huyết Tông',42:'Lâm Tu Nhai',45:'Tháp Linh Tầng Một',51:'Vẫn Lạc Tâm Viêm'}
tag=sys.argv[1]
ns={'Human':[30,31,42],'Spirit':[45,51],'S4':[51]}.get(tag,list(names))
keys=['Idle','Move','Move','Attack_1','Attack_2']+[f'S{m}_{v}' for m in range(1,5 if tag=='Spirit' else 4) for v in ['Gong','Tung']]+['Die']
if tag=='Compare':
 ns=[51,51];keys=['Idle','Move','Move']
if tag=='Serpent':
 ns=[51];keys[-1:-1]=['S4_Gong','S4_Tung']
if tag=='Compare':keys=['Move','Attack_1','Attack_2','S1_Gong','S1_Tung','S3_Gong','S3_Tung']
if tag=='Sleeves':ns=[30,31,42];keys=keys[3:-1]
if tag=='Move':keys=['Move']*2
if tag=='Die':keys=['Die']
if tag=='Attack':keys=['Attack_1','Attack_2']
if tag in ('S1','S2','S3','S4'):keys=[tag+'_Gong',tag+'_Tung']
w=288 if len(ns)==5 else 544 if tag in ('Compare','Serpent') else 424
crop={'Compare':(56,125,395,326),'Sleeves':(120,143,342,338)}.get(tag,(0,46,448,384))
h=int((crop[3]-crop[1])*w/(crop[2]-crop[0]))
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',16)
p=subprocess.Popen(['ffmpeg','-loglevel','error','-threads','2','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{w*len(ns)}x{h+56}','-framerate','50','-i','-','-filter_threads','2','-vf','split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=bayer:bayer_scale=4',str(D/(tag+'.gif'))],stdin=subprocess.PIPE)
for k in keys:
 seq=[sorted((D/str(n)/('Idle' if n==45 and k.startswith('S4') else k)).glob('*.webp')) for n in ns]
 if tag=='Compare':seq[0]=sorted((D.parent/'batch4-v3/51'/k).glob('*.webp'))
 if tag=="Spirit" and k.startswith("S4"):seq[0]=seq[0][:len(seq[-1])]
 assert all(len(v)==len(seq[-1]) and v for v in seq),k
 for f in range(len(seq[-1])):
  im=Image.new('RGB',(w*len(ns),h+56),'#181e2d');draw=ImageDraw.Draw(im)
  for i,n in enumerate(ns):
   with Image.open(seq[i][f]) as a:im.paste(a.crop(crop).resize((w,h),Image.Resampling.LANCZOS),(w*i,29))
   draw.text((w*i+w//2,18),(names[n]+'   V'+str(i+3) if tag=='Compare' else names[n]),font=font,anchor='mm',fill={30:'#ff9f86',31:'#f98ca6',42:'#a5e5ff',45:'#ffddaf',51:'#ffb559'}[n])
  draw.text((im.width//2,h+38),('Vẫn Lạc Tâm Viêm   /   ' if k.startswith('S4') else '')+k+'   •   1×',font=font,anchor='mm',fill='#ecf0fa')
  p.stdin.write(im.tobytes())
 if k=='Die' or k.startswith('Attack') or k.endswith('Tung'):
  for _ in range(24 if k=='Die' else 12):p.stdin.write(im.tobytes())
p.stdin.close();assert p.wait()==0
