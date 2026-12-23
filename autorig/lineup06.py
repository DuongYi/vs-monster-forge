from PIL import Image,ImageDraw,ImageFont
import sys,subprocess
from pathlib import Path
d=Path(sys.argv[1])
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',15)
def save(name,keys,slow=False):
 proc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','864x298','-framerate','25' if slow else '50','-i','-','-vf','split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=bayer:bayer_scale=4',str(d/(name+'.gif'))],stdin=subprocess.PIPE)
 for k in keys:
  files=[sorted((d/n/k).glob('*.webp')) for n in ['27','28','32']]
  assert len(set(map(len,files)))==1 and files[0]
  for j in range(len(files[0])):
   im=Image.new('RGB',(864,298),(24,30,45));draw=ImageDraw.Draw(im)
   for i,title in enumerate(['Tuyết Ma Vương','Lang Vương Đầu Đàn','Khôi Lỗi Hộ Viện']):
    im.paste(Image.open(files[i][j]).resize((288,248),Image.Resampling.LANCZOS),(288*i,25))
    draw.text((144+288*i,15),title,font=font,anchor='mm',fill='#e1efff')
   draw.text((432,282),k+('   /   0.5x' if slow else '   /   1x'),font=font,anchor='mm',fill='#81ebce')
   proc.stdin.write(im.tobytes())
  if k=='Die' or k.endswith('Tung') or k.startswith('Attack'):
   for _ in range(18 if k=='Die' else 6):proc.stdin.write(im.tobytes())
 proc.stdin.close();assert proc.wait()==0
for name,keys in [('Attacks',['Attack_1','Attack_2']),('S1',['S1_Gong','S1_Tung']),('S2',['S2_Gong','S2_Tung']),('Die',['Die']),('Idle',['Idle']),('Move',['Move'])]:
 save(name,keys,name not in ['Idle','Move'])
