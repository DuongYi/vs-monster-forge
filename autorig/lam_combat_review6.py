from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import subprocess
D=Path(__file__).resolve().parent.parent/'workspace/autorig'
dest=D/'lam-v6-full'
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',18)
keys=['Attack_1','Attack_2','S1_Gong','S1_Tung']
import json,math,tempfile
world={}
for version in ['lam-v6-full']:
 base=D/version/'42'/'rig'
 with tempfile.TemporaryDirectory() as t:
  file=Path(t)/'frames.json'
  subprocess.run(['node',str(Path(__file__).with_name('check04.mjs')),str(base),str(file)],check=True)
  world[version]=([b['name'] for b in json.loads(base.with_suffix('.json').read_text())['bones']],json.loads(file.read_text()))
chains=[('Thân','#ffffff','hip body head'),('Áo','#f89898','near nearMid nearTip'),('Tóc','#ef99ff','head hair locks ends'),('Tay trái','#71edac','armL elbowL wristL'),('Tay kiếm','#ffc361','armR elbowR wristR'),('Chân gần','#63acff','leg0 shin0 foot0'),('Chân xa','#49f7ff','leg1 shin1 foot1')]
def bones():
 names,data=world[folder]
 pos=dict(zip(names,data[key]['frames'][int(f.stem)][1]))
 def pt(n,x=0,y=0):
  X,Y,_,a=pos[n];c=math.cos(a);s=math.sin(a)
  return (j*576+2*(106+.1288*(X+x*c-y*s)),26+2*(184.1-.1288*(Y+x*s+y*c)))
 for n in ['leg0','leg1','armL','armR']:
  draw.line([pt('hip'),pt(n)],fill='#a5acbf',width=1)
 for cloth in ["back","lining","cloud","sash","far"]:
  draw.line([pt(cloth),pt(cloth+"Mid"),pt(cloth+"Tip"),pt(cloth+"Tip",0,-65)],fill="#ec9eae",width=2)
 for label,color,chain in chains:
  points=[pt(n) for n in chain.split() if n in pos]
  if 'foot' in chain:points.append(pt(chain.split()[-1],75,-68))
  if 'armR' in chain:
   draw.line([pt('blade'),pt('blade',510,0)],fill=color,width=2)
  draw.line(points,fill='#0d1222',width=5)
  draw.line(points,fill=color,width=3)
  for x,y in points[:3]:draw.ellipse((x-4,y-4,x+4,y+4),fill=color,outline='#111623',width=2)
import sys
clips={'Idle':['Idle'],'Move':['Move'],'Attack_1':['Attack_1'],'Attack_2':['Attack_2'],**{'Skill'+str(i):['S%d_Gong'%i,'S%d_Tung'%i] for i in [1,2,3]},'Die':['Die']}
if len(sys.argv)>1:clips={k:clips[k] for k in sys.argv[1:]}
for title,keys in clips.items():
 name=title+'Rig'
 panels=[('lam-v6-full','42  •  Xương',''),('lam-v6-full','42  •  Thành phẩm','')]
 p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','1152x476','-framerate','50','-i','-','-vf','split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=bayer:bayer_scale=4',str(dest/(name+'.gif'))],stdin=subprocess.PIPE)
 for key in keys:
  for f in sorted((dest/'42'/key).glob('*.webp')):
   im=Image.new('RGB',(1152,476),'#181e2d');draw=ImageDraw.Draw(im)
   for j,(folder,label,prefix) in enumerate(panels):
    with Image.open(D/folder/'42'/(prefix+key)/f.name) as a:im.paste(a.crop((118,168,406,373)).resize((576,410),Image.Resampling.LANCZOS),(j*576,26))
    draw.text((288+j*576,20),label,font=font,fill=['#b9c4da','#ffb482'][j],anchor='mm')
    if j==0:bones()
   if name:
    for i,(label,color,_) in enumerate(chains):draw.text((48+i*110,455),label,fill=color,font=font,anchor='mm')
    if key=='Move' and f.stem=='006':im.save(dest/'Rig.png')
   draw.text((1010,455),key+'   /   1×',font=font,fill='#fff2e3',anchor='mm')
   p.stdin.write(im.tobytes())
 p.stdin.close();assert p.wait()==0
 with Image.open(dest/(name+'.gif')) as a:
  print(name,a.n_frames);a.seek(a.n_frames-1);a.load()


for k in clips:
 subprocess.run(['ffmpeg','-v','error','-y','-i',str(dest/(k+'Rig.gif')),'-vf','crop=576:436:576:0,split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=bayer',str(dest/(k+'.gif'))],check=True)
