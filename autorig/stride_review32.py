from guardian_stride32 import D
base=D.with_name('guardians-v3.1')
from PIL import Image,ImageDraw,ImageFont
import subprocess,zipfile
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',16)
proc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','960x440','-framerate','50','-i','-','-vf','split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=bayer:bayer_scale=4',str(D/'Feet.gif')],stdin=subprocess.PIPE)
for i in range(96):
 im=Image.new('RGB',(960,440),'#181e2d');d=ImageDraw.Draw(im)
 for j,name in enumerate(['U Minh','Xích','Vụ']):
  d.text((160+320*j,16),name+' Hộ Pháp',font=font,anchor='mm',fill='#ebf2ff')
  for row,root in enumerate((base,D)):
   frame=Image.open(root/str(58+j)/'Move'/f'{i%48:03}.webp')
   im.paste(frame.crop((144,270,304,370)).resize((320,200),Image.Resampling.LANCZOS),(320*j,34+200*row))
   d.text((320*j+10,38+200*row),['V3.1','V3.2'][row],fill=['#ffa98f','#78edd4'][row],font=font)
   d.line((320*j+5,196+200*row,320*j+315,196+200*row),fill='#48556b')
 proc.stdin.write(im.tobytes())
proc.stdin.close();assert not proc.wait()
with zipfile.ZipFile(D/'Spine-3.2.zip','w',zipfile.ZIP_DEFLATED) as z:
 for n in ('58','59','60'):
  for f in (D/n).glob('rig.*'):z.write(f,f.relative_to(D))
