from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import subprocess
D=Path(__file__).resolve().parent.parent/'workspace/autorig'
dest=D/'prince-v5'
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',18)
keys=['Attack_1','Attack_2','S1_Gong','S1_Tung']
for name,panels in [('Compare',[('batch4-v4','V4',''),('prince-v5','V5','')]),('Motion',[('prince-v5','V5  •  Không VFX','plain'),('prince-v5','V5  •  Có VFX','')])]:
 p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','1000x392','-framerate','50','-i','-','-vf','split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=bayer:bayer_scale=4',str(dest/(name+'.gif'))],stdin=subprocess.PIPE)
 for key in keys:
  for f in sorted((dest/'30'/key).glob('*.webp')):
   im=Image.new('RGB',(1000,392),'#181e2d');draw=ImageDraw.Draw(im)
   for j,(folder,label,prefix) in enumerate(panels):
    with Image.open(D/folder/'30'/(prefix+key)/f.name) as a:im.paste(a.crop((94,132,448,371)).resize((500,338),Image.Resampling.LANCZOS),(j*500,26))
    draw.text((250+j*500,20),label,font=font,fill=['#b9c4da','#ffb482'][j],anchor='mm')
   draw.text((500,373),key+'   /   1×',font=font,fill='#fff2e3',anchor='mm')
   p.stdin.write(im.tobytes())
  if key!='S1_Gong':
   for _ in range(14):p.stdin.write(im.tobytes())
 p.stdin.close();assert p.wait()==0
 with Image.open(dest/(name+'.gif')) as a:
  print(name,a.n_frames);assert a.n_frames==178;a.seek(177);a.load()
