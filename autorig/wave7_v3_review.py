from wave7_v3 import *
from zipfile import ZipFile,ZIP_DEFLATED
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',16)
sheet=Image.new('RGB',(680,3*364),'#101524')
for row,(n,name) in enumerate(names.items()):
 d=D/n;w=read(d/'world.json');assert list(w)==['Idle'];frames=w['Idle']['frames']
 r=read(d/'rig.json');b=[i['name'] for i in r['bones']];slots=[i['name'] for i in r['slots']]
 assert slots.index('chest')<slots.index('collar')<slots.index('head')
 p=np.array([x[1] for x in frames]);assert np.allclose(p[0],p[-1],atol=.001)
 for key in ['foot0','foot1']+(['weapon'] if n=='Ho' else []):assert np.ptp(p[:,b.index(key),:2],axis=0).max()<.001
 for j in range(len(slots)):
  vertices=np.array([f[0][j][0] for f in frames]);assert np.isfinite(vertices).all() and np.allclose(vertices[0],vertices[-1],atol=.02)
  if slots[j].startswith('foot'):assert np.ptp(vertices,axis=0).max()<.01
  if slots[j] in ['foot0','foot1','head','weapon','chest']:print(n,slots[j],np.round(np.ptp(vertices,axis=0).max(),2))
 left,right,rows=layout(n);cx=rows['hip'][1];z=.7*1.16*.55
 base=Image.new('RGB',(1020,364),'#181e2d');g=ImageDraw.Draw(base)
 # Render the reference independently, with the same baseline and magnification.
 for y1,y2,a,c in [(90,510,650 if n=='Soi' else left,right),(510,823,left,603 if n=='Ho' else right)]:
  x=round(170+(a-cx)*z);x2=round(170+(c-cx)*z)
  y=round(337+(y1-783)*z);yb=round(337+(y2-783)*z)
  base.paste(ref.crop((a,y1,c,y2)).resize((x2-x,yb-y),Image.Resampling.LANCZOS),(x,y))
 for x,label in [(0,name+'  /  Ảnh gốc'),(340,'V3  /  Idle  1×'),(680,'V3  /  Xương')]:
  g.rectangle((x,0,x+339,33),fill='#0e1320');g.text((x+170,16),label,anchor='mm',font=font,fill='#f6e0b7')
 proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1020x364','-r','50','-i','-','-vf','split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=bayer','-loop','0',str(D/(n+'.gif'))],stdin=subprocess.PIPE)
 for f,(_,B) in enumerate(frames[:-1]):
  out=base.copy();view=Image.open(d/'Idle'/f'{f:03}.webp').crop((54,49,394,379))
  out.paste(view,(340,34));out.paste(view,(680,34))
  if not f:sheet.paste(out.crop((0,0,680,364)),(0,row*364))
  g=ImageDraw.Draw(out)
  def pt(i):return (850+.812*B[i][0],337.1-.812*B[i][1])
  for i,key in enumerate(b):
   if not i:continue
   x,y=pt(i);j=B[i][2];col='#6de1ff' if key.endswith('0') else '#ffba59' if key.endswith('1') else '#94f3b2'
   if j:g.line([pt(j),(x,y)],col,width=2)
   g.ellipse((x-3,y-3,x+3,y+3),fill=col,outline='#171b25')
  proc.stdin.write(out.tobytes())
 proc.stdin.close();assert proc.wait()==0
 for path in [D/(n+'.gif'),d/'Idle.gif']:
  im=Image.open(path);assert im.n_frames==len(frames)-1
  for j in range(im.n_frames):im.seek(j);assert im.info['duration']==20
sheet.save(D/'Compare.png')
with ZipFile(D/'Idle-V3.zip','w',ZIP_DEFLATED) as z:
 for path in [D/'Compare.png',*D.glob('*.gif'),*D.glob('*/Idle.gif')]:z.write(path,path.relative_to(D))
