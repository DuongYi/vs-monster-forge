from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import subprocess,json,math
dest=Path(__file__).resolve().parent.parent/'workspace/autorig/tower-v51'
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',17)
folder='tower-v51';D=dest.parent
names=[b['name'] for b in json.load(open(dest/'45/rig.json'))['bones']]
world=json.load(open(dest/'world.json'))
chains=[('Thân','#83f5ee'),('Tay gần','#ffdb86'),('Tay xa','#ff8b9e'),('Khói','#caa6ff'),('Linh châu','#b4f691')]
def bones():
 pos=dict(zip(names,world[key]['frames'][int(f.stem)][1]))
 def pt(n,x=0,y=0):
  X,Y,_,a=pos[n];c=math.cos(a);s=math.sin(a)
  return ((224-113+.3612*(X+x*c-y*s))*576/288,26+(352.1-157-.3612*(Y+x*s+y*c))*410/205)
 if key=='Die' and int(f.stem)>59:return
 for (_,color),pts in zip(chains,[[pt('core'),pt('head'),pt('head',0,148)],[pt('Near'),pt('NearFist')],[pt('Far'),pt('FarFist')],[pt('mist'),pt('waft'),pt('curl')],[pt('orb'+str(i)) for i in range(3)]]):
  if color=='#b4f691':
   for x,y in pts:draw.ellipse((x-6,y-6,x+6,y+6),outline=color,width=2)
   continue
  draw.line(pts,fill='#182132',width=4)
  draw.line(pts,fill=color,width=2)
  for x,y in pts:draw.ellipse((x-3,y-3,x+3,y+3),fill=color,outline='#151d2a')
import sys
clips={'Idle':['Idle'],'Move':['Move'],'Attack_1':['Attack_1'],'Attack_2':['Attack_2'],**{'Skill'+str(i):['S%d_Gong'%i,'S%d_Tung'%i] for i in [1,2,3]},'Die':['Die']}
if len(sys.argv)>1:clips={k:clips[k] for k in sys.argv[1:]}
for title,keys in clips.items():
 name=title+'Rig'
 panels=[('tower-v51','45  •  Xương',''),('tower-v51','45  •  Thành phẩm','')]
 p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','1152x476','-framerate','50','-i','-','-vf','split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=bayer:bayer_scale=4',str(dest/(name+'.gif'))],stdin=subprocess.PIPE)
 for key in keys:
  for f in sorted((dest/'45'/key).glob('*.webp')):
   im=Image.new('RGB',(1152,476),'#181e2d');draw=ImageDraw.Draw(im)
   for j,(folder,label,prefix) in enumerate(panels):
    with Image.open(D/folder/'45'/(prefix+key)/f.name) as a:im.paste(a.crop((113,157,401,362)).resize((576,410),Image.Resampling.LANCZOS),(j*576,26))
    draw.text((288+j*576,20),label,font=font,fill=['#b9c4da','#ffb482'][j],anchor='mm')
    if j==0:bones()
   if name:
    for i,(label,color) in enumerate(chains):draw.text((60+i*110,455),label,fill=color,font=font,anchor='mm')
    if key=='Move' and f.stem=='006':im.save(dest/'Rig.png')
   draw.text((1010,455),key+'   /   1×',font=font,fill='#fff2e3',anchor='mm')
   p.stdin.write(im.tobytes())
 p.stdin.close();assert p.wait()==0
 with Image.open(dest/(name+'.gif')) as a:
  print(name,a.n_frames);a.seek(a.n_frames-1);a.load()


for k in clips:
 subprocess.run(['ffmpeg','-v','error','-y','-i',str(dest/(k+'Rig.gif')),'-vf','crop=576:436:576:0,split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=bayer',str(dest/(k+'.gif'))],check=True)
