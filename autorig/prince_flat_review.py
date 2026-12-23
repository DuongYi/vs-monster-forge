from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import subprocess
D=Path(__file__).resolve().parent.parent/'workspace/autorig'
dest=D/'prince-flat'
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',18)
keys=['Attack_1','Attack_2','S1_Gong','S1_Tung']
import json,math,tempfile
world={}
for version in ['prince-flat']:
 base=D/version/'30'/'rig'
 with tempfile.TemporaryDirectory() as t:
  file=Path(t)/'frames.json'
  subprocess.run(['node',str(Path(__file__).with_name('check04.mjs')),str(base),str(file)],check=True)
  world[version]=([b['name'] for b in json.loads(base.with_suffix('.json').read_text())['bones']],json.loads(file.read_text()))
chains=[('Thân','#ffffff','hip neck head'),('Áo','#f89898','coat panel edge'),('Tóc','#ef99ff','head hair hairMid hairTip'),('Tay trái','#71edac','armL elbowL wristL'),('Tay kiếm','#ffc361','armR elbowR wristR'),('Chân sau','#63acff','leg0 shin0 foot0'),('Chân trước','#49f7ff','leg1 shin1 foot1')]
def bones():
 names,data=world[folder]
 pos=dict(zip(names,data[key]['frames'][int(f.stem)][1]))
 def pt(n,x=0,y=0):
  X,Y,_,a=pos[n];c=math.cos(a);s=math.sin(a)
  return (j*500+(224+.455*(X+x*c-y*s))*500/354,26+(220.1-.455*(Y+x*s+y*c))*338/239)
 for n in ['leg0','leg1','armL','armR']:
  draw.line([pt('hip'),pt(n)],fill='#a5acbf',width=1)
 for label,color,chain in chains:
  points=[pt(n) for n in chain.split() if n in pos]
  if 'foot' in chain:points.append(pt(chain.split()[-1],28,-12))
  if 'armR' in chain:
   draw.line([pt('blade'),pt('blade',100,-98)],fill=color,width=2)
  draw.line(points,fill='#0d1222',width=5)
  draw.line(points,fill=color,width=3)
  for x,y in points[:3]:draw.ellipse((x-4,y-4,x+4,y+4),fill=color,outline='#111623',width=2)
allkeys=['Idle','Move','Move','Move']+keys+['S2_Gong','S2_Tung','S3_Gong','S3_Tung','Die']
for name,keys in [('MoveRig',['Move']),('DieRig',['Die']),('Review',allkeys)]:
 panels=[('prince-flat','2D  •  Xương',''),('prince-flat','2D  •  Thành phẩm','')]
 p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','1000x392','-framerate','50','-i','-','-vf','split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=bayer:bayer_scale=4',str(dest/(name+'.gif'))],stdin=subprocess.PIPE)
 for key in keys:
  for f in sorted((dest/'30'/key).glob('*.webp')):
   im=Image.new('RGB',(1000,392),'#181e2d');draw=ImageDraw.Draw(im)
   for j,(folder,label,prefix) in enumerate(panels):
    with Image.open(D/folder/'30'/(prefix+key)/f.name) as a:im.paste(a.crop((0,132,354,371)).resize((500,338),Image.Resampling.LANCZOS),(j*500,26))
    draw.text((250+j*500,20),label,font=font,fill=['#b9c4da','#ffb482'][j],anchor='mm')
    if j==0:bones()
   if name:
    for i,(label,color,_) in enumerate(chains):draw.text((54+i*112,373),label,fill=color,font=font,anchor='mm')
    if key=='S1_Tung' and f.stem=='015':im.save(dest/'Rig.png')
   draw.text((890,373),key+'   /   1×',font=font,fill='#fff2e3',anchor='mm')
   p.stdin.write(im.tobytes())
  if key=='Die':
   for _ in range(25):p.stdin.write(im.tobytes())
 p.stdin.close();assert p.wait()==0
 with Image.open(dest/(name+'.gif')) as a:
  print(name,a.n_frames);a.seek(a.n_frames-1);a.load()

for x,tag in [(500,'Final')]:
 subprocess.run(['ffmpeg','-v','error','-y','-i',str(dest/'Review.gif'),'-vf',f'crop=500:356:{x}:0,split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=bayer',str(dest/(tag+'.gif'))],check=True)
