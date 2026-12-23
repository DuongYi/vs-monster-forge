from standard import *
from math import *
import copy
D=ROOT.parent/'workspace/autorig';src=D/'prince-v8-1/30';out=D/'prince-v8-3/30';out.mkdir(parents=True,exist_ok=True)
for n in ('rig.png','rig.atlas.txt','casts.png'):shutil.copyfile(src/n,out/n)
r=read(src/'rig.json');qa=read(src/'qa.json');N=56
qa['Move']['duration']=N/50
a=r['animations'];tr={};a['Move']=dict(bones=tr,slots={})
def add(b,v,c='rotate'):
 data=dict(value=v) if c=='rotate' else dict(x=v[0],y=v[1])
 tr.setdefault(b,{}).setdefault(c,[]).append(dict(time=f/50,**data))
def ease(x):
 x=min(1,max(0,x));return x*x*(3-2*x)
for f in range(N+1):
 t=tau*f/N;c=cos(t-.25);h=3.5-2.65*cos(2*t-.7)
 add('hip',(0,h),'translate')
 body=-3+.8*cos(2*t-.3)
 for n,v in dict(body=body,neck=-body*.32,head=-body*.68-.7*cos(2*t-.9),hair=-4+2*sin(2*t),hairMid=-3+2*sin(2*t-.5),hairTip=-3+3*sin(2*t-1),belt=-1+.8*sin(2*t),tail=-5+2*sin(2*t-.4),tailEnd=-3+3*sin(2*t-1),front=2+5*c,frontEnd=-3+3*cos(t-.9),lining=-2+1.8*sin(2*t),liningEnd=-2+2*sin(2*t-.7),jade=-3+5*cos(t-.7),jadeEnd=-3+4*cos(t-1)).items():add(n,v)
 for n in ['front','lining','tail']:add(n,(1,.94),'scale')
 for m in range(2):
  u=(f+28*m)%56;v=max(0,(u-34)/22)
  x=34-2*u+112*ease(v)
  roll=6*(1-ease(u/5))-12*ease((u-27)/8)+18*ease((u-35)/18)
  lift=11*sin(pi*v)**2
  pivot=35 if roll<0 else -14
  dx=x+pivot*(1-cos(radians(roll)))-18*sin(radians(roll))
  dy=114+h-(18*cos(radians(roll))-pivot*sin(radians(roll))+lift)
  bend=acos((dx*dx+dy*dy-54**2-49**2)/(2*54*49))
  thigh=degrees(atan2(49*sin(bend),54+49*cos(bend))+atan2(dx,dy))
  add('leg'+str(m),((1-2*m)*26,0),'translate')
  for n,z in zip(('leg','shin','foot'),(thigh,-degrees(bend),roll+degrees(bend)-thigh)):add(n+str(m),z)
 upper=9-12*c;bend=52+4*c;angle=5-6*cos(t-.46)
 left=-35+9*c;le=-62-4*c
 for n,val in dict(armR=upper-body,elbowR=bend,wristR=-24,blade=angle-upper-bend+24,armL=left-body,elbowL=le,wristL=8-left-le,orb=-14+2*sin(t)).items():add(n,val)
 def tip(deg,l):return np.array([sin(radians(deg)),-cos(radians(deg))])*l
 add('orb',np.array([54,-18])+tip(left-body,41)+tip(left+le-body,35)-tip(-body,43),'translate')
r['slots'].insert(2,r['slots'].pop(next(i for i,s in enumerate(r['slots']) if s['name']=='tail')))
r['skeleton']['hash']='prince-walk83'
(out/'rig.json').write_text(json.dumps(r));(out/'qa.json').write_text(json.dumps(qa))
if (out/'Move').exists():shutil.rmtree(out/'Move')
with tempfile.TemporaryDirectory() as t:
 render(out,Path(t),qa,ss=2,camera=.65,only={'Move'})
 frames=read(Path(t)/'world.json')['Move']['frames']
 soles=np.array([[min(m[0][1::2]) for m in ms if m[-1] in ('foot0','foot1')] for ms,b in frames[:-1]])
 print(sole:=soles.min(1).max(),soles.min(),soles.max(0),sum(solepair.max()<.01 for solepair in soles))
 assert abs(soles.min(1)).max()<.01
