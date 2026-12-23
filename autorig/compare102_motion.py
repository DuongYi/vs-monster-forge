from wave10_v2 import D,names
import subprocess
from PIL import Image,ImageFont,ImageDraw
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',16)
for n,k,count,target in [('65','Attack_1',54,'Hair'),('64','Move',64,'Robe'),('65_2','Move',72,'Smoke')]:
 p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','760x320','-r','50','-i','-','-vf','split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=bayer','-loop','0',str(D/(target+'.gif'))],stdin=subprocess.PIPE)
 for f in range(count):
  im=Image.new('RGB',(760,320))
  for j,path in enumerate([D.parent/'batch10',D]):
   im.paste(Image.open(path/n/k/f'{f:03}.webp').crop((34,65,414,385)),(380*j,0))
   ImageDraw.Draw(im).text((190+380*j,14),f'V{j+1}   ·   {names[n]}   /   {k}   ·   1×',anchor='mm',font=font,fill=['#b3bfd7','#ffdc99'][j])
  p.stdin.write(im.tobytes())
 p.stdin.close();assert p.wait()==0
