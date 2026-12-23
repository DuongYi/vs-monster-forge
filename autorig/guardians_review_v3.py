from guardians_v3 import D
import sys
from PIL import Image,ImageDraw,ImageFont
import subprocess,zipfile
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',17)
keys=['Idle','Move','Move','Attack_1','Attack_2','S1_Gong','S1_Tung','S2_Gong','S2_Tung','S3_Gong','S3_Tung','Die']
variant=sys.argv[1]
if variant=='Move':keys=['Move']*2
if variant in ('Combat','Clean'):keys=keys[3:-1]
source=D/'clean' if variant=='Clean' else D
step=0
if variant=='Grip':keys=['Move','Attack_1','Attack_2','S3_Gong','S3_Tung']
proc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','1080x368','-framerate','50','-i','-','-vf','split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=bayer:bayer_scale=4',str(D/(variant+'.gif'))],stdin=subprocess.PIPE)
for k in keys:
 paths=[sorted((source/str(n)/k).glob('*.webp')) for n in [58,59,60]]
 assert len(set(map(len,paths)))==1 and paths[0]
 for files in zip(*paths):
  pic=Image.new('RGB',(1080,368),'#181e2d');draw=ImageDraw.Draw(pic)
  for j,(f,name,color) in enumerate(zip(files,['58   U Minh Hộ Pháp','59   Xích Hộ Pháp','60   Vụ Hộ Pháp'],['#72f5ce','#ff978b','#e6abff'])):
   frame=Image.open(f)
   if variant=='Grip':frame=frame.crop((103,147,343,354))
   pic.paste(frame.resize((360,310),Image.Resampling.LANCZOS),(360*j,26))
   draw.text((180+360*j,22),name,fill=color,font=font,anchor='mm')
   if k=='Move':
    travel=step*4*[43,49,46][j]*.81*.7*360/448/48
    draw.line((360*j+6,311,360*j+354,311),fill='#506077')
    for l in range(12):
     x=360*j+8+l*30+(-travel)%30
     if x<360*j+353:draw.line((x,311,x-4,316),fill='#7f96ae',width=2)
  if k=='Move':step+=1
  draw.text((540,345),k+'   /   1×',fill='white',font=font,anchor='mm')
  proc.stdin.write(pic.tobytes())
 if k.startswith('Attack') or 'Tung' in k or k=='Die':
  for _ in range(35 if k=='Die' else 12):proc.stdin.write(pic.tobytes())
proc.stdin.close();assert not proc.wait()
if variant!='Full':sys.exit()
with zipfile.ZipFile(D/'Guardians-Spine.zip','w',zipfile.ZIP_DEFLATED) as z:
 for n in ('58','59','60'):
  for f in (D/n).iterdir():
   if f.is_file():z.write(f,f.relative_to(D))
