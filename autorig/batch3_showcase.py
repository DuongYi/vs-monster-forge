from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import subprocess,sys
D=Path(__file__).resolve().parent.parent/'workspace/autorig/batch3-special'
names={29:'Thủ Lĩnh Hắc Phong Đạo',33:'Bá Nhu Vương',34:'Hổ Gia',35:'Thủ Hộ Linh'}
tag=sys.argv[1]
ns=[34] if tag=='S3' else list(names)
keys=['Die'] if tag=='Die' else [tag+'_Gong',tag+'_Tung']
w=448 if tag=='S3' else 340
h=int(330*w/416)
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',16)
p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{w*len(ns)}x{h+56}','-framerate','50','-i','-','-vf','split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=bayer:bayer_scale=4',str(D/(tag+'.gif'))],stdin=subprocess.PIPE)
for k in keys:
 seq=[sorted((D/str(n)/k).glob('*.webp')) for n in ns]
 for f in range(max(map(len,seq))):
  im=Image.new('RGB',(w*len(ns),h+56),'#181e2d');draw=ImageDraw.Draw(im)
  for i,n in enumerate(ns):
   with Image.open(seq[i][min(f,len(seq[i])-1)]) as a:im.paste(a.crop((16,51,432,381)).resize((w,h),Image.Resampling.LANCZOS),(w*i,29))
   draw.text((w*i+w//2,18),names[n],font=font,anchor='mm',fill=['#ffbe92','#ffde91','#efa4f6','#9de7ff'][i])
  draw.text((im.width//2,h+38),k+'   •   1×',font=font,anchor='mm',fill='#ecf0fa')
  p.stdin.write(im.tobytes())
for _ in range(24):p.stdin.write(im.tobytes())
p.stdin.close();assert p.wait()==0
