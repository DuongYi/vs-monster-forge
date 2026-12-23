from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import sys,subprocess
root=Path(sys.argv[1])
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',14)
proc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','768x252','-framerate','25','-i','-','-vf','split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=none',str(root/'Boss-05.gif')],stdin=subprocess.PIPE)
for k in 'Idle Idle Move Attack_1 Attack_2 S1_Gong S1_Tung S2_Gong S2_Tung Die'.split():
 files=[sorted((root/n/k).glob('*.webp')) for n in ['27','28','32']]
 for j in range(0,len(files[0]),2):
  im=Image.new('RGB',(768,252),(24,30,45));draw=ImageDraw.Draw(im)
  for i,title in enumerate(['27   Tuyết Ma Vương','28   Lang Vương Đầu Đàn','32   Khôi Lỗi Hộ Viện']):
   im.paste(Image.open(files[i][j]).resize((256,220),Image.Resampling.LANCZOS),(256*i,28))
   draw.text((128+256*i,17),title,font=font,anchor='mm',fill='#c7e9ff')
  draw.text((12,233),k,font=font,fill='#8de3d1')
  proc.stdin.write(im.tobytes())
for i in range(22):proc.stdin.write(im.tobytes())
proc.stdin.close()
assert proc.wait()==0
