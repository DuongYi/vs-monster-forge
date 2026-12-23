from PIL import Image,ImageDraw,ImageFont
import subprocess
from pathlib import Path
D=Path('../workspace/autorig')
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','960x408','-framerate','50','-i','-','-vf','split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=bayer',str(D/'prince-v8-1/Arm.gif')],stdin=subprocess.PIPE)
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',18)
for key in ('S1_Gong','S1_Tung'):
 for f in sorted((D/'prince-v8-1/30'/key).glob('*.webp')):
  im=Image.new('RGB',(960,408),'#181e2d')
  for j,(ver,label) in enumerate([('prince-v8-all','V8'),('prince-v8-1','V8.1')]):
   a=Image.open(D/ver/'30'/key/f.name)
   im.paste(a.crop((86,167,326,357)).resize((480,380),Image.Resampling.LANCZOS),(j*480,28))
   ImageDraw.Draw(im).text((240+j*480,18),label,font=font,fill=['#bbc7dc','#ffbc82'][j],anchor='mm')
  p.stdin.write(im.tobytes())
p.stdin.close();assert not p.wait()
