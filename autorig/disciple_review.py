from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import subprocess,zipfile
d=Path('../workspace/autorig/disciple-v3');old=d.parent/'batch2-die/56'
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',18)
for comp in [True,False]:
 w=800 if comp else 480
 p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{w}x420','-framerate','50','-i','-','-vf','split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=bayer:bayer_scale=4',str(d/('Compare.gif' if comp else 'Review.gif'))],stdin=subprocess.PIPE)
 for k in (['Die'] if comp else ['Idle','Move','Attack_1','Attack_2','S1_Gong','S1_Tung','S2_Gong','S2_Tung','Die']):
  files=sorted((d/'56'/k).glob('*.webp'));assert files
  for f in ([files[0]]*12 if comp else [])+files+([files[-1]]*26 if k=='Die' else []):
   im=Image.new('RGB',(w,420),'#181e2d');draw=ImageDraw.Draw(im)
   for i,path in enumerate([old/k/f.name,f] if comp else [f]):
    src=Image.open(path)
    if comp:src=src.crop((84,80,400,380)).resize((400,380),Image.Resampling.LANCZOS)
    im.paste(src,(400*i if comp else 16,36))
    draw.text((200+i*400 if comp else 240,23),['V2','V3  •  Áo đã sửa'][i] if comp else k+'   /   1×',fill=['#f7c3a4','#86f1d5'][i],anchor='mm',font=font)
   p.stdin.write(im.tobytes())
 p.stdin.close();assert not p.wait()
with zipfile.ZipFile(d/'Disciple-56.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in (d/'56').iterdir():
  if f.is_file():z.write(f,'56/'+f.name)
