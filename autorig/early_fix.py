"""Review builds from current client rig, using local bone transforms only."""
from engine import ROOT,smooth,rot
from standard import render
from math import sin,cos,pi,tau,atan2,degrees,radians
from pathlib import Path
import json,shutil,sys,hashlib
import numpy as np
out=ROOT.parent/'workspace/autorig/early-fix'
client=ROOT.parents[1]/'fights-break-sphere-client/Assets'
def xy(x,y):return np.array([x,y],float)
def val(tr,k,ch,t,axis='value'):
 keys=tr.get(k,{}).get(ch,[])
 return float(np.interp(t,[f['time'] for f in keys],[f[axis] for f in keys])) if keys else 0.
def put(tr,k,ch,t,**kw):
 tr.setdefault(k,{}).setdefault(ch,[]).append(dict(time=t,**{a:round(b,6) for a,b in kw.items()}))
def change(r,n,key,d):
 an=r['animations'][key];old=an['bones'];new={}
 setup={b['name']:xy(b.get('x',0),b.get('y',0)) for b in r['bones']}
 gong=key.endswith('Gong');cast=key.startswith('S');idx=int(key[1]) if cast else 0
 steps=round(d*50);last={}
 for j in range(steps+1):
  u=j/steps;t=round(d*u,7)
  def angle(k):return val(old,k,'rotate',t)
  def move(k):return xy(*[val(old,k,'translate',t,a) for a in 'xy'])
  def R(k,z):put(new,k,'rotate',t,value=z)
  def T(k,v):put(new,k,'translate',t,x=v[0],y=v[1])
  if n!=59:
   # Excursion away from the release pose then controlled return to the same windup.
   lift=sin(pi*u)**2;lead=sin(pi*smooth(u/.88))**2;late=sin(pi*smooth((u-.12)/.88))**2
   if idx==2:
    lift=sin(pi*smooth(u/.92))**2+.24*sin(pi*smooth((u-.73)/.27))**2
    lead=sin(pi*smooth(u/.76))**2
    late=sin(pi*smooth((u-.08)/.92))**2
   dx,dy,twist,a,b,c,e={ (53,1):(-12,10,13,-36,18,38,-12),
      (53,2):(11,-13,-17,-66,-26,-25,17),
      (54,1):(7,-14,-16,-34,22,-76,39),
      (54,2):(-13,11,11,-28,-22,56,30),
      (55,1):(-4,-15,-9,-54,17,-62,27),
      (55,2):(-14,9,14,39,-21,62,10)}[n,idx]
   delta=xy(dx*lead,dy*lift)
   T('hip',move('hip')+delta)
   for k,z in [('body',twist*lead),('head',-twist*.65*late),('knot',9-16*late),('arm0',a*lift),('arm1',c*late),('hand0',b*late),('hand1',e*lead)]:
    if k in setup:R(k,angle(k)+z)
   for side in '01':
    leg,shin,foot=[s+side for s in ('leg','shin','foot')]
    a0=angle(leg);b0=angle(shin)
    a=a0-(.65*dx+.72*dy)*lead;b=b0+dy*lift
    def tip(a,b):return rot(radians(a))@setup[shin]+rot(radians(a+b))@setup[foot]
    T(leg,move(leg)-delta+tip(a0,b0)-tip(a,b))
    R(leg,a);R(shin,b);R(foot,angle(foot)+a0+b0-a-b)
   continue
  # Shift the two mace heads outside the face while keeping both grips attached.
  lean=angle('chest');arm=angle('arm');guard=angle('guard');wrist=angle('wrist')
  weapon=angle('weapon')+arm+lean;flail=angle('flail')+guard+wrist+lean
  if idx:
   blend=1 if gong else 1-smooth(u/.45)
   beat=sin(pi*u)**2 if gong else 0
   ra,ga,wa,fa=[(43,4,51,9),(-13,-14,66,29),(4,35,-38,19)][idx-1]
   arm+=(ra-arm+beat*[8,10,-6][idx-1])*blend
   guard+=(ga-guard+beat*[-11,9,7][idx-1])*blend
   wrist=-guard*.25
   weapon+=(wa-weapon+beat*[10,-19,16][idx-1])*blend
   flail+=(fa-flail+beat*[14,-18,-9][idx-1])*blend
   if idx==3 and not gong:
    weapon-=56*(smooth(u/.43)-smooth((u-.56)/.44))
   R('arm',arm);R('guard',guard);R('wrist',wrist)
   R('weapon',weapon-arm-lean);R('flail',flail-guard-wrist-lean)
  def mat(a):return rot(radians(a))
  chest=setup['hip']+move('hip')+setup['chest']+move('chest')
  def child(base,k,a):return base+mat(a)@(setup[k]+move(k))
  left=child(child(chest,'guard',lean),'wrist',lean+guard)
  right=child(child(chest,'arm',lean),'weapon',lean+arm)
  start=left+mat(lean+guard+wrist)@xy(11,-31)
  end=right+mat(weapon)@xy(-6,1)
  if idx:
   fx='fx_'+str(idx+1)
   T(fx,right+mat(weapon)@xy(86,-12)-setup[fx])
  # Equal arc-length samples prevent large centre links on steep curves.
  phase=sin(tau*u) if key in ('Move','Idle') or gong else sin(pi*u)**2
  chord=end-start;length=np.linalg.norm(chord)
  slack=np.sqrt(max(0,174**2-length**2))*.37
  sag=max(10,slack+phase*(6 if gong else 4))
  v=np.linspace(0,1,101)[:,None]
  curve=start+v*chord+4*v*(1-v)*xy(7*phase,-sag)
  curve[:,1]=np.maximum(curve[:,1],6)
  dist=np.r_[0,np.cumsum(np.linalg.norm(np.diff(curve,axis=0),axis=1))]
  pts=np.stack([np.interp(np.linspace(0,dist[-1],14),dist,c) for c in curve.T],axis=1)
  for h,(a,b) in enumerate(zip(pts,pts[1:])):
   k=f'link{h}';T(k,(a+b)*.5)
   ang=degrees(atan2(*(b-a)[::-1]));ang+=360*round((last.get(k,ang)-ang)/360);last[k]=ang
   R(k,ang);put(new,k,'scale',t,x=max(.74,min(1.21,np.linalg.norm(b-a)/11)),y=1)
 if key in ('Attack_2','S3_Gong','S3_Tung'):
  # During the return arc the off-hand mace travels behind the shoulders.
  an['drawOrder']=[dict(time=0,offsets=[dict(slot='flail',offset=-16)])]+([] if gong else [dict(time=d)])
 for k,v in new.items():old.setdefault(k,{}).update(v)
def build(n):
 d=next((client/('Monster' if n>50 else 'Boss/BossStory')).glob(str(n)+' */AutoRig10'));p=out/str(n);p.mkdir(parents=True,exist_ok=True)
 for name in ['rig.png','rig_atlas.txt']:shutil.copy(d/name,p/name.replace('_atlas','.atlas'))
 r=json.loads((d/'rig_json.txt').read_text());info={}
 for key,a in r['animations'].items():
  d0=float((d/(key+'.anim')).read_text().split('m_StopTime: ')[1].split()[0])
  info[key]=dict(duration=d0,loop='m_LoopTime: 1' in (d/(key+'.anim')).read_text(),mode='bones')
  if n==33 and key=='S2_Tung':
   for point in a['bones']['tassel']['rotate']:
    point['value']+=9*(1-smooth(point['time']/.14))
  if n==59 or (n>50 and key.endswith('Gong')):change(r,n,key,d0)
  if n==54 and key.startswith('S'):
   if key.startswith('S1'):
    for point in a['bones']['arm0']['rotate']:
     point['value']-=71*(1 if key.endswith('Gong') else 1-smooth(point['time']/.2))
   if key.endswith('Tung'):
    for flame in ('flame0','flame1'):
     start=r['animations'][key.replace('Tung','Gong')]['bones'][flame]['rotate'][-1]['value']
     curve=a['bones'][flame]['rotate']
     diff=start-curve[0]['value']
     for point in curve:point['value']+=diff*(1-smooth(point['time']/.14))
  if (p/key).exists():shutil.rmtree(p/key)
 r['skeleton']['hash']=hashlib.sha256(json.dumps(r).encode()).hexdigest()[:24]
 (p/'rig.json').write_text(json.dumps(r))
 (p/'qa.json').write_text('{}')
 render(p,p,info,ss=2,only=[k for k in info if n==59 or k.startswith('S')],camera=.81 if n==59 else (.92 if n>50 else .65))
if __name__=='__main__':build(int(sys.argv[1]))
