from standard import *
from math import *
D=ROOT.parent/'workspace/autorig';src=D/'prince-v8-4-all/30';out=D/'prince-v8-5/30';out.mkdir(parents=True,exist_ok=True)
for n in ('rig.png','casts.png','rig.atlas.txt'):shutil.copyfile(src/n,out/n)
r=read(src/'rig.json');qa=read(src/'qa.json')
def smooth(t):
 t=min(1,max(0,t));return t*t*(3-2*t)
for k,a in r['animations'].items():
 b=a['bones']
 for m in range(2):
  leg,shin,foot=[b[n+str(m)] for n in ('leg','shin','foot')]
  tr=leg.setdefault('translate',[dict(time=p['time'],x=0,y=0) for p in leg['rotate']])
  for i,p in enumerate(tr):
   if k=='Die' and i>=15:continue
   u,v,w=[z['rotate'][i] for z in (leg,shin,foot)]
   A=radians(u['value']);B=A+radians(v['value'])
   dx=54*sin(A)+49*sin(B);dy=54*cos(A)+49*cos(B)
   roll=w['value']+degrees(B)
   strength=1-smooth(i/15) if k=='Die' else 1
   if k=='Move':
    phase=(i+28*m)%56
    strength=1-smooth((phase-27)/9)+smooth((phase-47)/9)
    shift=0;target=10+4*cos((phase-3)*tau/28)
   else:
    shift=(1-2*m)*9*strength
    load=max(0,-b['hip']['translate'][i]['y'])
    target=(10 if m==0 else 13)+min(32,load*1.3)
   dx-=shift
   length2=54**2+49**2+2*54*49*cos(radians(target))
   height=sqrt(max(0,length2-dx**2))
   rise=min(height-dy,6.8+max(0,96-dy)*.74)*strength
   dy+=rise;p['x']+=shift;p['y']+=rise
   bend=acos(max(-1,min(1,(dx*dx+dy*dy-54**2-49**2)/(2*54*49))))
   angle=degrees(atan2(49*sin(bend),54+49*cos(bend))+atan2(dx,dy))
   u['value']=angle;v['value']=-degrees(bend);w['value']=roll-angle+degrees(bend)
r['skeleton']['hash']='prince-stance85'
(out/'rig.json').write_text(json.dumps(r));(out/'qa.json').write_text('{}')
for k in qa:
 if (out/k).exists():shutil.rmtree(out/k)
with tempfile.TemporaryDirectory() as t:
 render(out,Path(t),qa,ss=2,camera=.65,only=set(qa))
 data=read(Path(t)/'world.json')
 subprocess.run(['node','check04.mjs',str(src/'rig'),t+'/ref.json'],check=True,stdout=subprocess.DEVNULL)
 old=read(Path(t)/'ref.json')
 for k,d in data.items():
  delta=max(abs(np.array(a[1])[[16,19],:2]-np.array(b[1])[[16,19],:2]).max() for a,b in zip(d['frames'],old[k]['frames']))
  print(k,delta);assert delta<.01
