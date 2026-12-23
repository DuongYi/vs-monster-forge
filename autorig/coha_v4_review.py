from coha_v4 import *
from PIL import ImageFont
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',16)
frames=read(out/'world.json')['Idle']['frames']
ref=Image.new('RGB',(448,385),(24,30,45));ImageDraw.Draw(ref).ellipse((112,345,336,359),fill=(12,18,28))
art=Image.open('coha_original.png').convert('RGBA').resize((364,364),Image.Resampling.LANCZOS);ref.paste(art,(42,-8),art)
for mode in ['Compare','Rig']:
 p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','640x385','-r','50','-i','-','-vf','split[a][b];[a]palettegen[pal];[b][pal]paletteuse=dither=bayer','-loop','0',str(out/(mode+'.gif'))],stdin=subprocess.PIPE)
 for f,(_,B) in enumerate(frames[:-1]):
  a=Image.open(out/'Idle'/f'{f:03}.webp');im=Image.new('RGB',(640,385));im.paste((ref if mode=='Compare' else a).crop((64,0,384,385)));im.paste(a.crop((64,0,384,385)),(320,0));g=ImageDraw.Draw(im)
  for off,label in [(0,'Mẫu gốc' if mode=='Compare' else 'Cổ Hà V4'),(320,'Idle V4 · 1×' if mode=='Compare' else 'Spine · 1×')]:g.text((off+160,12),label,font=font,anchor='mt',fill='#eef1ff')
  if mode=='Rig':
   def pt(i):return 480+.728*B[i][0],352.1-.728*B[i][1]
   for i,b in enumerate(bones):
    k=b['name'];j=B[i][2]
    if not i:continue
    x,y=pt(i);c='#ffbc65' if k in ('closed','sleeve','open','drape','farArm','censer') else '#e7a3ff' if 'hair' in k else '#75edff'
    if j:g.line([pt(j),(x,y)],fill=c,width=2)
    g.ellipse((x-3,y-3,x+3,y+3),fill=c,outline='#101320')
  p.stdin.write(im.tobytes())
 p.stdin.close();assert p.wait()==0
for file in out.glob('*.gif'):
 a=Image.open(file);assert a.n_frames==100
 for i in range(100):a.seek(i);assert a.info['duration']==20
