from standard import *
from math import *
from prince_extra7 import wave
D=ROOT.parent/'workspace/autorig';src=D/'prince-v8/30';base=D/'prince-flat/30';out=D/'prince-v8-all/30'
out.mkdir(parents=True,exist_ok=True)
for name in ('rig.atlas.txt','rig.png','casts.png'):shutil.copyfile(src/name,out/name)
r=read(src/'rig.json');old=read(base/'rig.json');qa=read(base/'qa.json')
fx=['bloodcut','lance','sigil','redwave']+['star'+str(i) for i in range(9)]
for kind in ['bones','slots']:r[kind]+= [b for b in old[kind] if b['name'] in fx]
for n in fx:r['skins'][0]['attachments'][n]=old['skins'][0]['attachments'][n]
live={b['name'] for b in r['bones']}
def ease(f,a,b):
 t=max(0,min(1,(f-a)/(b-a)));return t*t*(3-2*t)
def rot(a):
 a=radians(a);return np.array([[cos(a),-sin(a)],[sin(a),cos(a)]])
def add(n,v,ch='rotate'):
 vals=dict(value=v) if ch=='rotate' else dict(x=v[0],y=v[1])
 tr.setdefault(n,{}).setdefault(ch,[]).append(dict(time=i/50,**vals))
tr=r['animations']['Move']['bones']
for m in range(2):
 for n in ('leg','shin','foot'):tr[n+str(m)]['rotate']=[]
 for i in range(35):
  t=(i*12/34+6*m)%12
  dx=wave(t,[10,35,44,39,12,-15,-42,-56,-57,-51,-34,-12])
  lift=max(0,wave(t,[22,23,13,0,0,0,5,19,29,31,26,21]))
  roll=wave(t,[-12,0,7,4,0,-6,-18,-32,-41,-43,-38,-24])
  floor=18*cos(radians(roll))-(35 if roll<0 else -14)*sin(radians(roll))
  dy=114+tr['hip']['translate'][i]['y']-floor-lift
  dy=min(dy,sqrt(102**2-dx*dx))
  bend=acos((dx*dx+dy*dy-54**2-49**2)/(2*54*49))
  a=degrees(atan2(49*sin(bend),54+49*cos(bend))+atan2(dx,dy))
  for n,v in zip(('leg','shin','foot'),(a,-degrees(bend),roll+degrees(bend)-a)):add(n+str(m),v)
for n in ('front','lining','tail'):
 tr[n]['scale']=[]
 for i in range(35):add(n,(1,dict(front=.85,lining=.84,tail=.88)[n]),'scale')
for k,anim in old['animations'].items():
 if k in r['animations']:continue
 tr={n:a for n,a in anim['bones'].items() if n in live}
 slots={n:a for n,a in anim['slots'].items() if n in fx+['head','orb']}
 r['animations'][k]=dict(bones=tr,slots=slots)
 N=round(qa[k]['duration']*50)
 for i in range(N+1):
  def val(n,j=i):return tr[n]['rotate'][max(0,j)]['value']
  body=val('body');hip=tr['hip']['translate'][i]
  # Reproject sword effects to the new shoulder. The old release translation is wrist-local.
  change=rot(body)@[-7,6]
  for n in fx:
   if n in tr and 'translate' in tr[n] and k in ('Attack_1','Attack_2','S1_Tung'):
    p=tr[n]['translate'][i];p['x']+=change[0];p['y']+=change[1]
  if k=='Die':
   wrist=body+val('armR')+val('elbowR')+val('wristR')
   p=tr['blade']['translate'][i];delta=rot(-wrist)@(rot(body)@[-4,6])*ease(i,34,51)
   delta-=rot(-wrist)@[76*ease(i,34,54),0]
   p['x']-=delta[0];p['y']-=delta[1]
   q=ease(i,14,32);fall=ease(i,43,66);late=ease(i,47,70)
   add('belt',.84*body)
   for n,a,b,scale in [('front',16*q-70*fall,31*q-57*late,.78),('lining',-8*q-51*fall,-19*late,.68),('tail',-20*q-20*fall,-24*q-7*late,.81),('jade',7*q-55*fall,-22*late,.93)]:
    add(n,a);add(n+'End',b);squash=ease(i,43,59)*dict(front=.27,lining=.22,tail=.04,jade=0)[n]
    add(n,((1-.17*q)*(1-squash), (1-(1-scale)*q)*(1-squash)),'scale')
  else:
   fade=ease(i,0,6)*(1-ease(i,N-7,N))
   stride=val('leg1')-20
   drag=(hip['x']-tr['hip']['translate'][max(i-4,0)]['x'])*fade
   add('belt',body*.42)
   for n,a,b in [('front',.40*stride-.21*drag,.27*(val('leg1',i-3)-val('leg1'))*fade),('lining',body*.36,-.16*drag),('tail',body*.45-.38*drag,-.36*drag),('jade',body*.4-.44*drag,-.27*drag)]:
    add(n,a);add(n+'End',b-1.8*sin(.8))
r['skeleton']['hash']='prince-v8-complete'
(out/'rig.json').write_text(json.dumps(r));(out/'qa.json').write_text('{}')
for k in qa:
 if (out/k).exists():shutil.rmtree(out/k)
with tempfile.TemporaryDirectory() as t:render(out,Path(t),qa,ss=2,camera=.65,only=set(qa))

with tempfile.TemporaryDirectory() as t,tempfile.TemporaryDirectory() as scratch:
 clean=Path(t);(clean/'qa.json').write_text('{}')
 for name in ('rig.png','casts.png','rig.atlas.txt'):shutil.copyfile(src/name,clean/name)
 r['animations']={'Move':r['animations']['Move']}
 for n in ('tail','front','lining','jade'):
  r['animations']['Move']['slots'][n]={'alpha':[dict(time=0,value=.10)]}
 (clean/'rig.json').write_text(json.dumps(r))
 render(clean,Path(scratch),{'Move':qa['Move']},ss=2,camera=.65,only={'Move'})
 shutil.copytree(clean/'Move',out/'bareMove',dirs_exist_ok=True)
