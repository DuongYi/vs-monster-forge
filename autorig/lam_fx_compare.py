from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import subprocess
D=Path(__file__).resolve().parent.parent/'workspace/autorig'
dest=D/'lam-fx'
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',18)
p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','960x390','-framerate','50','-i','-','-vf','split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=bayer:bayer_scale=4',str(dest/'Compare.gif')],stdin=subprocess.PIPE)
for key in ['Attack_1','Attack_2','S1_Gong','S1_Tung','S2_Gong','S2_Tung','S3_Gong','S3_Tung']:
 for path in sorted((dest/'42'/key).glob('*.webp')):
  im=Image.new('RGB',(960,390),'#181e2d');dr=ImageDraw.Draw(im)
  for i,folder in enumerate(['lam-v6-full','lam-fx']):
   with Image.open(D/folder/'42'/key/path.name) as a:im.paste(a.crop((118,168,406,373)).resize((480,342),Image.Resampling.LANCZOS),(i*480,24))
   dr.text((240+480*i,21),['V6  /  FX cũ','V6  /  FX mới'][i],font=font,fill=['#b3bed2','#a2f3d9'][i],anchor='mm')
  dr.text((480,368),key+'    ·    1×',font=font,fill='white',anchor='mm')
  p.stdin.write(im.tobytes())
p.stdin.close();assert p.wait()==0
