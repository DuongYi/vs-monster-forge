from wave7_v2 import *
from PIL import ImageFont,ImageDraw
baseline={'Ho':(360,[(214,514),(478,444)]),'Soi':(925,[(778,476),(1065,505)]),'Ung':(1508,[(1391,505),(1629,465)])}
sheet=Image.new('RGB',(1200,1090),'#121826');draw=ImageDraw.Draw(sheet)
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',20)
for i,k in enumerate(['Ảnh duyệt','Spine V1','Spine V2']):draw.text((400*i+200,22),k,fill='#fff2cd',font=font,anchor='mm')
src=Image.open('sevenReference.png')
rows=[];scores=[[],[]]
for i,n in enumerate(names):
 x,p=baseline[n];ref=np.array([(u-x,783-v) for u,v in p])*.55
 sy=46+i*348
 crop=src.crop((x-375,105,x+375,795)).resize((370,340),Image.Resampling.LANCZOS)
 # Confine the neighboring figures to the edges of their respective panels.
 l,r=[(64,628),(630,1152),(1154,1774)][i]
 crop=src.crop((l,105,r,795)).resize((round((r-l)*.494),340),Image.Resampling.LANCZOS)
 sheet.paste(crop,(200-round((x-l)*.494),sy))
 for j,d in enumerate([D.parent/'batch7'/n,D/n]):
  b=[s['name'] for s in read(d/'rig.json')['bones']];f=np.array(read(d/'world.json')['Idle']['frames'][0][1]);est=[]
  for suf in '01':
   fore=f[b.index('fore'+suf)]
   est.append(f[b.index('wrist'+suf),:2] if j else fore[:2]+53*np.array([sin(fore[3]),-cos(fore[3])]))
  err=np.linalg.norm(np.array(est)-ref,axis=1)*.532
  scores[j].extend(err);rows.append([n,j+1,*err.round(2)])
  raw=Image.open(d/'Idle/000.webp');sheet.paste(raw.crop((106,151,342,356)).resize((398,345),Image.Resampling.LANCZOS),(401+j*400,sy))
sheet.save(D/'Compare.png')
print(rows,np.mean(scores,axis=1))
assert max(scores[1])<18 and np.mean(scores[1])<np.mean(scores[0])*.65
