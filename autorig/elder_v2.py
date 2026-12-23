from standard import *
from math import *
import copy
D=ROOT.parent/'workspace/autorig';src=D/'elder-v87/31';out=D/'elder-v2/31';out.mkdir(parents=True,exist_ok=True)
for fn in ['rig.png','rig.atlas.txt']:shutil.copyfile(src/fn,out/fn)
r=read(src/'rig.json');qa=read(D/'batch4-v4/31/qa.json');qa.update(read(src/'qa.json'))
idle=r['animations']['Idle']['bones']
default={n:v['rotate'][0]['value'] for n,v in idle.items() if 'rotate' in v}
skin=r['skins'][0]['attachments']
closed=copy.deepcopy(skin['head']['head']);closed['path']='closed';skin['head']['closed']=closed
# Actual occupied staff outline, not the transparent corners of the atlas region.
tex=cv2.imread(str(src/'rig.png'),-1)[4:391,448:555,3]
yy,xx=np.where(tex>55);hull=cv2.convexHull(np.float32(np.stack((xx-54,193-yy),1)))[:,0,:].T
def R(a):
 c,s=cos(radians(a)),sin(radians(a));return np.array([[c,-s],[s,c]])
def ease(v):
 v=min(1,max(0,v));return v*v*(3-2*v)
def curve(keys):
 t,row=zip(*keys);y=np.array(row,float);s=np.diff(y,axis=0)/np.diff(t)[:,None];g=np.zeros_like(y)
 for j,(a,b) in enumerate(zip(s,s[1:]),1):
  good=a*b>0;g[j,good]=2*a[good]*b[good]/(a[good]+b[good])
 res=[]
 for i,d in enumerate(np.diff(t)):
  for z in range(d):
   u=z/d;res.append(y[i]+ease(u)*(y[i+1]-y[i])+d*u*(1-u)*((1-u)*g[i]-u*g[i+1]))
 return np.asarray(res+[y[-1]])
# x, height, chest, head, upper arm, flex, staff world angle, free arm, flex, lead step, lift
I=[0,162,0,0,54.688,78,-.5,-35.14,-63.24,0,0]
A=[-12,154,7,1,38,104,-32,-23,-84,0,0]
B=[-16,147,11,3,96,51,6,-40,-55,0,0]
C=[-3,165,4,8,129,35,-5,-86,-68,0,0]
poses={
'Attack_1':[(0,I),(6,[-6,158,5,2,83,70,6,-26,-66,0,0]),(11,[-8,158,9,5,116,39,9,-20,-70,6,6]),(16,[18,149,-15,-8,77,19,-77,-79,-18,35,0]),(20,[23,144,-18,-11,57,20,-106,-82,-13,35,0]),(24,[16,150,-10,-6,57,38,-85,-61,-29,35,0]),(28,[6,155,-4,-1,52,65,-36,-43,-46,18,6]),(32,I)],
'Attack_2':[(0,I),(9,[-14,150,8,-3,32,76,-43,-27,-75,0,0]),(14,[-9,143,4,-7,25,55,-101,-42,-50,6,5]),(18,[6,146,-6,-6,42,36,-107,-68,-23,23,9]),(22,[20,150,-12,-3,75,20,-72,-75,-16,38,0]),(26,[16,161,-5,4,106,29,-32,-58,-30,38,0]),(30,[11,164,3,5,114,35,-17,-47,-47,30,5]),(38,I)],
'S1_Gong':[(0,I),(12,[-4,160,2,1,64,77,-19,-31,-74,0,0]),(24,[-14,152,8,1,35,106,-35,-22,-86,0,0]),(30,A)],
'S1_Tung':[(0,A),(6,[-15,151,9,-1,34,105,-54,-26,-75,4,4]),(10,[7,147,-5,-4,58,56,-74,-54,-38,28,10]),(14,[31,145,-17,-6,82,12,-89,-84,-16,53,0]),(20,[32,146,-16,-6,84,13,-90,-80,-17,53,0]),(25,[23,152,-10,-5,63,44,-74,-59,-32,44,4]),(30,[6,157,-3,-2,44,84,-33,-41,-55,12,6]),(36,I)],
'S2_Gong':[(0,I),(13,[-6,152,4,-3,49,87,-28,-46,-41,0,0]),(24,[-17,145,12,3,100,49,7,-43,-51,0,0]),(30,B)],
'S2_Tung':[(0,B),(5,[-18,145,11,1,92,49,-10,-34,-63,0,0]),(11,[10,153,-9,-3,77,30,-76,-64,-28,34,10]),(16,[40,150,-19,-7,92,56,-161,-87,-18,66,3]),(19,[49,150,-20,-6,100,50,-218,-89,-16,72,0]),(22,[48,152,-17,-4,97,33,-271,-78,-18,72,0]),(27,[26,156,-10,0,85,36,-333,-54,-35,52,7]),(32,[5,160,-2,1,66,64,-359,-39,-54,9,4]),(36,I[:6]+[-360.5]+I[7:])],
'S3_Gong':[(0,I),(13,[0,154,-3,-4,62,62,-34,-56,-59,0,0]),(24,[-5,166,6,10,134,31,-9,-92,-68,0,0]),(30,C)],
'S3_Tung':[(0,C),(8,[-6,168,8,11,136,34,-3,-88,-72,0,0]),(15,[8,144,-12,-12,53,88,0,-56,-29,0,0]),(18,[8,141,-14,-15,45,90,0,-52,-24,0,0]),(23,[6,149,-9,-9,50,88,-2,-51,-32,0,0]),(36,I)],
'Die':[(0,I),(10,[-14,166,12,8,66,62,-6,-62,-33,0,0]),(22,[-10,145,1,-12,51,78,-11,-47,-32,0,0]),(38,[-9,78,-17,-27,29,46,-34,-21,-22,0,0]),(44,[-10,85,-13,-29,31,53,-51,-15,-29,0,0]),(53,[-16,78,-27,-30,39,55,-60,2,-16,0,0]),(64,[-24,51,-61,-52,64,38,-80.2,-15,-34,0,0]),(71,[-26,42,-74,-82,75,18,-80.2,-31,-49,0,0]),(76,[-26,45,-72,-78,76,19,-80.2,-32,-50,0,0]),(88,[-26,43,-73,-81,74,20,-80.2,-34,-52,0,0]),(100,[-26,43,-73,-81,74,20,-80.2,-34,-52,0,0])]}
for key,keys in poses.items():
 tr={};slots={};seq=curve(keys);N=len(seq)-1;dead=key=='Die'
 assert abs(N-qa[key]['duration']*50)<.001
 def put(n,v,ch='rotate'):
  fields=dict(value=v) if ch in ('rotate','alpha') else dict(x=v[0],y=v[1])
  (slots if ch=='alpha' else tr).setdefault(n,{}).setdefault(ch,[]).append(dict(time=i/50,**fields))
 for i,(x,h,body,head,u,e,angle,l,le,step,lift) in enumerate(seq):
  def ramp(a,b):return ease((i-a)/(b-a))
  def lag(col,d):return (seq[max(0,i-d),col]-seq[i,col])*(1-ramp(N-7,N))
  hip=np.array([x,h]);put('hip',hip-[0,162],'translate')
  rot=default.copy();rot.update(body=body,head=head-body,armR=u-body,elbowR=e,armL=l-body,elbowL=le,wristR=-35.1+12*tanh((angle+0.5)/48))
  if key.startswith('S2'):
   rot['wristR']=-35.1+10*sin(radians(angle+.5))
  rot['blade']=angle-u-e-rot['wristR']
  rot.update(hair=-2+.3*lag(0,3)-.35*head,locks=default['locks']+.34*lag(0,6),beard=default['beard']+.46*lag(3,4),beardTip=default['beardTip']+.32*lag(3,6),coat=-.8*body,train=default['train']+.42*lag(0,5),front=default['front']+.16*step+.22*lag(0,3))
  for s,fore,ref,el in [('R',u+e,132.688,e-78),('L',l+le,-98.38,le+63.24)]:
   rot['silk'+s]-=.89*(fore-ref);rot['hem'+s]+=.12*(fore-ref);rot['sleeve'+s]-=.36*el
  put('aura',(.99,.94),'scale')
  hand=hip+R(body)@[50,41]+R(u)@[0,-37]+R(u+e)@[0,-37]
  wrist=u+e+rot['wristR'];origin=hand+R(wrist)@[0,-1]
  low=-(R(angle)@hull)[1].min()+1
  center=origin.copy()
  if dead:
   kneel=ramp(15,38);fall=ramp(49,71);release=ramp(22,42)
   center[0]+=(59-181*sin(radians(angle))-origin[0])*release
   center[1]+=(low-origin[1])*ramp(13,24)
   center[1]+=5*sin(pi*ramp(64,72))
   slots['head']={'attachment':[dict(time=.4,name='closed')]}
   put('aura',1-ramp(12,78),'alpha')
   rot.update(hair=-2-.63*head,beard=-9*kneel+18*fall+.18*lag(3,6),beardTip=12*fall,coat=-.95*body-53*fall,front=-15*fall,train=-13*fall)
   put('coat',(1-.51*fall,1-.44*kneel-.19*fall),'scale')
   put('lining',1-ramp(21,43),'alpha')
   put('drape',ramp(43,64),'alpha');put('drape',(6-31*fall,1),'translate');put('drape',(.62+.39*fall,.78-.16*fall),'scale')
  if key=='S3_Tung':center[1]+=(low-origin[1])*(ramp(9,15)-ramp(22,32))
  center[1]=max(low,center[1])
  if dead:
   fold=ramp(29,56)
   rot['silkR']-=98*fold
   rot['silkL']+=65*fall
   rot['locks']+=32*fall
   rot['beard']-=18*fall
   rot['beardTip']-=24*fall
   put('silkL',(1-.33*fall,1-.31*fall),'scale')
   put('socket1',1-fall,'alpha')
   put('armL',R(-body)@[0,-21*fall],'translate')
   put('silkR',(1-.18*fold,1-.36*fold),'scale')
   put('armR',R(-body)@[0,29*fall],'translate')
   put('head',R(-body)@[0,7*fall],'translate')
   put('coat',R(-body)@[0,27*fall],'translate')
   center[0]+=(46+100*ramp(25,61))*release
   origin[1]+=29*fall
  elif abs(cos(radians(angle)))>.24:
   center[0]=origin[0]-(center[1]-origin[1])*tan(radians(angle))
  put('blade',R(-wrist)@(center-origin),'translate')
  for m in range(2):
   side=2*m-1;dx=side*8+step*m-x;dy=h-70-lift*m
   roll=0 if m else -min(13,max(0,x*.48))
   pivot=np.array([34,-16]);d=pivot-R(roll)@pivot;dx+=d[0];dy-=d[1]
   rise=min(sqrt(97.55**2-dx**2)-dy,5.54+.53*(162-h))
   dy+=rise
   knee=degrees(acos(min(1,hypot(dx,dy)/98)));thigh=knee+degrees(atan2(dx,dy))
   if dead:
    q=ramp(14+3*m,37+3*m)
    thigh+=(51+9*m-thigh)*q;knee+=((thigh+88)/2-knee)*q;roll=-11*q
    ank=h-54+rise-49*cos(radians(thigh))-49*cos(radians(thigh-2*knee))
    rise+=max(0,16*cos(radians(roll))-34*sin(radians(roll))-ank)
   put('leg'+str(m),(-8*side-(23*fall if dead else 0),rise),'translate')
   for n,v in zip(('leg','shin','foot'),(thigh,-2*knee,roll+2*knee-thigh)):rot[n+str(m)]=v
  for n,v in rot.items():put(n,v)
  if dead:continue
  name,peak={'Attack_1':('impact',16),'Attack_2':('sweep',21),'S1':('siphon',15),'S2':('wheel',18),'S3':('ritual',16)}[key.split('_')[0] if key.startswith('S') else key]
  gong=key.endswith('Gong');skill=key.startswith('S')
  tip=center+R(angle)@[0,155]
  power=ramp(peak-6,peak)-ramp(peak+2,peak+11) if not gong else 0
  charge=(ramp(2,N) if gong else 1-ramp(0,peak)) if skill else 0
  pos=tip;scale=.35+.4*power;anglefx=0
  if name=='sweep':pos=center+R(angle)@[0,122];anglefx=angle+86;scale=1.1
  if name=='siphon':pos=tip+[65*power,0];scale=.23+power*.85
  if name=='wheel':pos=center;scale=.4+power*1.12;anglefx=angle
  if name=='ritual':pos=np.array([0,93]);scale=.48+power*.92
  put(name,pos,'translate');put(name,anglefx);put(name,(scale,scale),'scale');put(name,.36*charge+.57*power if name=='wheel' else .44*charge+.93*power,'alpha')
  for j in range(9):
   n='star'+str(j);theta=j*tau/9+charge*1.8+.9*power
   radius=22+charge*19+power*(34+7*j)
   pos0=tip if name=='ritual' else pos
   put(n,pos0+[radius*cos(theta),radius*.64*sin(theta)],'translate');put(n,(.055,.055),'scale');put(n,.65*charge+.8*power,'alpha')
 r['animations'][key]=dict(bones=tr,slots=slots)
for name in ('S2_Gong','S2_Tung'):
 idx=next(i for i,s in enumerate(r['slots']) if s['name']=='wheel')
 r['animations'][name]['drawOrder']=[dict(time=0,offsets=[dict(slot='wheel',offset=1-idx)])]
r['skeleton']['hash']='elder-v2-31'
only={'Die','S2_Gong','S2_Tung'}
orig=read(D/'elder-full/31/rig.json')
for name in orig['animations']:
 if name not in only:assert r['animations'][name]==orig['animations'][name]
(out/'rig.json').write_text(json.dumps(r,default=float));(out/'qa.json').write_text(json.dumps(qa))
for k in only:
 if (out/k).exists():shutil.rmtree(out/k)
with tempfile.TemporaryDirectory() as t:
 render(out,Path(t),qa,ss=2,camera=.49,only=only)
 shutil.copyfile(Path(t)/'world.json',out.parent/'world.json')
