from guardians import D
from PIL import Image,ImageDraw,ImageFont
import subprocess,zipfile
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',17)
keys=['Idle','Move','Move','Attack_1','Attack_2','S1_Gong','S1_Tung','S2_Gong','S2_Tung','S3_Gong','S3_Tung','Die']
proc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','1080x368','-framerate','50','-i','-','-vf','split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=bayer:bayer_scale=4',str(D/'Guardians.gif')],stdin=subprocess.PIPE)
for k in keys:
 paths=[sorted((D/str(n)/k).glob('*.webp')) for n in [58,59,60]]
 assert len(set(map(len,paths)))==1 and paths[0]
 for files in zip(*paths):
  pic=Image.new('RGB',(1080,368),'#181e2d');draw=ImageDraw.Draw(pic)
  for j,(f,name,color) in enumerate(zip(files,['58   U Minh Hộ Pháp','59   Xích Hộ Pháp','60   Vụ Hộ Pháp'],['#72f5ce','#ff978b','#e6abff'])):
   pic.paste(Image.open(f).resize((360,310),Image.Resampling.LANCZOS),(360*j,26))
   draw.text((180+360*j,22),name,fill=color,font=font,anchor='mm')
  draw.text((540,345),k+'   /   1×',fill='white',font=font,anchor='mm')
  proc.stdin.write(pic.tobytes())
 if k.startswith('Attack') or 'Tung' in k or k=='Die':
  for _ in range(35 if k=='Die' else 12):proc.stdin.write(pic.tobytes())
proc.stdin.close();assert not proc.wait()
with zipfile.ZipFile(D/'Guardians-Spine.zip','w',zipfile.ZIP_DEFLATED) as z:
 for n in ('58','59','60'):
  for f in (D/n).iterdir():
   if f.is_file():z.write(f,f.relative_to(D))
