"""Spine 4.2. Derive only from main-client bind data and the action contract."""
from engine import ROOT,rot,smooth
from standard import render
from math import sin,cos,pi,radians,atan2,degrees
from pathlib import Path
import numpy as np,json,shutil,sys,hashlib,subprocess
from ground07 import ground
out=ROOT.parent/'workspace/autorig/trio-v2'
src=ROOT.parents[1]/'fights-break-sphere-client/Assets/Boss/BossStory'
V=lambda x,y:np.array([x,y],float)
def bind(r):
 rest={};names=[]
 for b in r['bones']:
  names.append(b['name']);rest[b['name']]=rest.get(b.get('parent'),V(0,0))+V(b.get('x',0),b.get('y',0))
 return rest,names

def weights(r,n):
 rest,names=bind(r)
 # Move the cast head, waist and integrated upper-arm plates on their actual pivots.
 if n==32:
  skin=r['skins'][0]['attachments']['body']
  m=skin['articulated']=dict(skin['body'],path='body');vs=[]
  for u,v in np.array(m['uvs']).reshape(-1,2):
   x,y=q=V(-151.05+290*u,413-368*v)
   head=smooth((y-270)/32)*smooth((105-abs(x))/32)
   waist=smooth((198-y)/70)*smooth((116-abs(x))/35)

   cap=smooth((x-66)/45)*smooth((y-177)/50)*smooth((308-y)/45)
   w={'head':head,'belt':waist,'chest':1-waist-head-cap,'shoulder2':cap}
   w={k:a for k,a in w.items() if a>1e-6};vs.append(len(w))
   for k,a in w.items():vs.extend([names.index(k),*(q-rest[k]),a/sum(w.values())])
  m['vertices']=vs
  for k,pts in [('eyeA',[(145,92),(148,101),(157,105),(170,106),(164,97),(156,94)]),('eyeB',[(187,101),(188,107),(197,108),(201,103),(200,97),(194,100)])]:
   r['slots'].append(dict(name=k,bone='head',attachment=k,color='ffffff00'))
   r['skins'][0]['attachments'][k]={k:dict(type='mesh',path='body',width=24,height=14,hull=6,
     vertices=[v for x,y in pts for v in [1,names.index('head'),x-156,101-y,1]],uvs=[v for x,y in pts for v in [(118+(x-155)*.08)/290,(95+(y-100)*.14)/368]],triangles=[0,1,5,1,2,4,2,3,4,1,4,5])}
  # Keep the pauldron above the upper arm even when the forearm crosses the chest.
  k='plate'
  r['slots'].append(dict(name=k,bone='chest',attachment=k,color='ffffff00'))
  pts=[(0,119),(0,188),(67,188),(81,163),(113,154),(122,121)]
  r['skins'][0]['attachments'][k]={k:dict(type='mesh',path='body',width=122,height=69,hull=6,vertices=[v for x,y in pts for v in [1,names.index('chest'),x-164,183-y,1]],uvs=[v for x,y in pts for v in [x/290,y/368]],triangles=[0,1,2,0,2,3,0,3,4,0,4,5])}
 if n==28:
  # A fur-coloured lid and tapered lash bound to the face. Reuse UV swatches.
  for name,pts,tex in [('lid',[(6,6),(14,-10),(27,-16),(38,-12),(35,-5),(24,0)],(285,105)),('lash',[(7,4),(15,-8),(25,-13),(36,-11),(25,-10),(16,-5)],(368,144))]:
   r['slots'].append(dict(name=name,bone='head',attachment=name,color='ffffff00'))
   m=dict(type='mesh',path='body',width=32,height=18,hull=6,vertices=[v for x,y in pts for v in [1,names.index('head'),x,y,1]],uvs=[v for x,y in pts for v in [(tex[0]+x*.24-4)/382,(tex[1]-y*.22-4)/338]],triangles=[0,1,5,1,2,4,2,3,4,1,4,5])
   r['skins'][0]['attachments'][name]={name:m}

def walk(n,t):
 iron=n==32
 a=2*pi*t;s=sin(a);c=cos(a)
 lift=-cos(2*a-.95);stride=32 if iron else 38
 lean=2.6*s
 h=V(5*s,(-5 if iron else -4)+5*lift-2*cos(4*a-1.5))
 o={'hip':(*h,lean),'chest':(0,0,-lean*.72-2.6+1.6*sin(2*a-.55)),'head':(0,0,1.6+1.7*sin(2*a-1.5)),'belt':(0,0,-lean*1.3)}
 for j in range(2):
  z=(t+.5*j)%1;u=(z-.59)/.41
  if u<0:x=1-2*z/.59;y=0;toe=0
  else:
   x=-1+2*smooth(u);y=sin(pi*u)**2*(24 if iron else 30);toe=-10*sin(2*pi*u)*sin(pi*u)
  k='leg'+str(j+1)+'_'
  rest=R[k+'2']; ankle=rest+V(stride*x,y)
  # The sole moves backwards at constant speed for the whole stance.
  o[k+'2']=(*ankle,toe,True)
  hip=R['hip']+h+rot(radians(lean))@(R[k+'0']-R['hip'])
  d=ankle-hip
  knee=hip+d*.54+V(5+10*y/28,0)
  o[k+'0']=(0,0,degrees(atan2(knee[0]-hip[0],hip[1]-knee[1]))-lean-(-18 if iron and not j else 15 if j else 5))
  o[k+'1']=(*knee,-.46*(d[0]+(22 if not j else -22)),True)
  o['thigh'+str(j+1)]=(x*9,y*.24,6*x)
  hand='arm'+str(3+j)+'_'
  amp=8 if iron else 15
  o[hand+'0']=(0,0,-amp*cos(a-j*pi-.36))
  o[hand+'1']=(0,0,3+4*sin(a-j*pi-.4))
  o[hand+'2']=(0,0,3*sin(a-j*pi-1.1))
 return o

def death(n,t):
 ramp=lambda a,b:smooth((t-a)/(b-a))
 def pulse(a,b,c):return ramp(a,b)-ramp(b,c)
 if n==28:
  sag=ramp(.12,.44);fold=ramp(.19,.61);drop=ramp(.44,.77);late=ramp(.52,.82)
  recoil=pulse(0,.12,.28);bounce=pulse(.77,.815,.91)
  o={'hip':(-12*fold,-8*recoil-47*fold,-15*sag+3*fold),
     'chest':(0,-4*sag+6*bounce,-12*sag-11*drop+5*recoil),
     'head':(23*drop,-45*drop,-16*drop+7*recoil+4*bounce),
     'mane':(-39*late,-34*late,8*recoil+44*late),'ruff':(0,0,24*drop),
     'earL':(0,0,28*late),'earR':(0,0,26*late),'jaw':(0,0,-9*pulse(.05,.25,.56)),
     'tail':(0,0,-10*recoil+36*late),'tip':(0,0,12*ramp(.6,.95))}
  for j in range(4):
   k=f'leg{j+1}_';f=ramp(.27+.05*j,.68+.035*j) if j<2 else ramp(.15+.05*(j-2),.67+.03*(j-2))
   angle=[-44,-58,102,110][j]*f
   o[k+'0']=(0,0,angle);o[k+'1']=(0,0,[18,12,5,2][j]*f);o[k+'2']=(0,0,[20,28,-46,-45][j]*f)
   o[['thigh1','thigh2','shoulder1','shoulder2'][j]]=(0,0,angle*.89)
  # Heel and paw targets remain at floor height during the buckle.
  for j in range(4):
   k=f'leg{j+1}_';b=R[k+'2']
   u=ramp([.25,.22,.18,.15][j],[.73,.62,.64,.65][j])
   o[k+'2']=(b[0]+[-82,-114,63,63][j]*u,b[1]+[5,5,1,3][j]*u-[7,6,4,9][j]*late,[-15,-18,8,9][j]*u,True)
  return o
 load=ramp(.12,.37);tilt=ramp(.37,.75);hit=pulse(.75,.79,.9);nod=ramp(.15,.34);recoil=pulse(0,.10,.24)
 angle=-5*load-90*tilt+4*hit
 o={'hip':(-12*load-48*tilt,-37*load+18*tilt,angle),
    'chest':(0,0,6*recoil-17*load+18*tilt+2*hit),
    'head':(0,0,-12*nod+8*ramp(.48,.72)-7*ramp(.73,.88)),
    'belt':(0,0,-6*load+7*tilt)}
 for j in range(2):
  k=f'leg{j+1}_'
  tuck=ramp(.13+.055*j,.38+.05*j)
  o[k+'0']=(0,0,(48 if j==0 else 24)*tuck*(1-tilt)+(30 if j==0 else 8)*tilt)
  o[k+'1']=(0,0,-65*tuck*(1-tilt)+(3 if j==0 else 12)*tilt)
  o[k+'2']=(0,0,24*tuck*(1-tilt)+(-28 if not j else -10)*tilt)
  f=ramp(.31+.04*j,.72+.1*j)
  k=f'arm{j+3}_'
  o[k+'0']=((55 if not j else -20)*f,0,(12 if not j else 16)*load+(25 if not j else -75)*f)
  o[k+'1']=(0,0,(13 if not j else 25)*load*(1-f)+(19 if not j else -32)*f+(-9 if not j else 4)*hit)
  o[k+'2']=(0,0,-8*tuck+9*f)
  if j:
   o['shoulder2']=(-22*tilt,0,2*f)
   plant=ramp(.20,.48);reach=ramp(.48,.79)
   o[k+'0']=(0,0,38*plant+144*reach)
   o[k+'1']=(126+10*plant-31*reach,176-57*plant-64*reach,25*plant+71*reach,True)
   o[k+'2']=(112+59*plant+10*reach,105-48*plant,27*plant+63*reach,True)
  k=f'leg{j+1}_'
  b=R[k+'2'];fold=ramp(.34,.74)
  o[k+'2']=(b[0]-(29 if j else 12)*load-(188 if j else 104)*fold,b[1]+(35 if j else 88)*fold,(-7 if not j else -5)*load-(65 if j else 56)*fold,True)
  o[k+'1']=((-55 if not j else 64)-12*load-(70 if not j else 145)*fold,54-9*load+(74 if not j else 28)*fold,-20*load-57*fold,True)
 return o
def polish(n,k,a,d):
 # Layer follow-through on the existing combat beats. No change to hit or FX times.
 tr=a['bones']
 if n==32:
  a.setdefault('slots',{})['body']={'attachment':[dict(time=0,name='articulated')]}
 def add(name,fn):
  ch=tr.setdefault(name,{});keys=ch.get('rotate',[{'time':0,'value':0}])
  ts=sorted(set([round(i*d/48,7) for i in range(49)]+[v['time'] for v in keys]))
  old=np.interp(ts,[v['time'] for v in keys],[v['value'] for v in keys])
  ch['rotate']=[dict(time=t,value=round(val+fn(t/d),5)) for t,val in zip(ts,old)]
 if k=='Idle':
  add('head',lambda t:1.7*sin(2*pi*t-.6))
  if n!=28:
   for j in (3,4):add(f'arm{j}_1',lambda t:(-1)**j*2.7*sin(2*pi*t-.8))
  else:add('earR',lambda t:9*sin(pi*smooth((t-.44)/.14)))
  return
 if k=='Die':
  add('head',lambda t:-8*smooth((t-.43)/.4))
  add('arm3_2',lambda t:12*sin(pi*smooth((t-.24)/.52)))
  return
 charge=k.endswith('Gong');second='2' in k
 def wave(t):
  if charge:return sin(pi*t)**2
  if k.startswith('Attack'):return sin(pi*smooth(t/.34))-.58*sin(pi*smooth((t-.58)/.4))
  return -sin(pi*smooth((t-.49)/.48))
 sign=-1 if second else 1
 add('head',lambda t:wave(t)*(5 if n==32 else 3)*sign)
 if n==28:
  add('mane',lambda t:-10*wave(t))
  add('earL',lambda t:12*wave(t))
  add('tip',lambda t:14*wave(t)*sign)
 else:
  add('chest',lambda t:wave(t)*(1.6 if n==32 else 2.2)*sign)
  for j in [3,4]:
   add(f'arm{j}_1',lambda t:wave(t)*(6 if j==3 else -5)*sign)
   add(f'arm{j}_2',lambda t:wave(t)*(-8 if j==3 else 7)*sign)

def wolfwalk(t):
 a=2*pi*t
 o={'hip':(0,4*sin(2*a),1.2*cos(2*a)),'chest':(0,-4*sin(2*a),-1.2*cos(2*a)),
    'head':(0,1.4*sin(2*a-.5),1.2*sin(2*a-.8)),'tail':(0,0,6*sin(a)),'tip':(0,0,9*sin(a-.9)),
    'mane':(0,0,3*sin(2*a-.45)),'ruff':(0,0,2*sin(2*a-.75))}
 for j,offset in enumerate([0,.5,.72,.22]):
  k=f'leg{j+1}_';u=((t+offset)%1-.62)/.38
  x=1-2*(.62+u*.38)/.62 if u<0 else 2*smooth(u)-1
  y=0 if u<0 else sin(pi*u)**2
  b=R[k+'2'];c=R[k+'1']
  o[k+'0']=(0,0,10*x)
  o[k+'1']=(c[0]+17*x+(-8 if j<2 else 7)*y,c[1]+11*y,15*x,True)
  o[k+'2']=(b[0]+34*x,b[1]+22*y,-7*y,True)
 return o

def build(n):
 global R
 d=next(src.glob(f'{n} */AutoRig10'));p=out/str(n);p.mkdir(exist_ok=True,parents=True)
 for name in ['rig.png','rig_atlas.txt']:shutil.copy(d/name,p/name.replace('_atlas','.atlas'))
 r=json.loads((d/'rig_json.txt').read_text());weights(r,n);R,B=bind(r)
 actions={27:{'Move':1.2},28:{'Die':1.84,'Move':1.12},32:{'Move':1.4,'Die':1.96}}[n]
 for key,duration in actions.items():
  if (p/key).exists():shutil.rmtree(p/key)
  tracks={};anim=r['animations'][key]=dict(bones=tracks)
  if n==32:
   anim['slots']={'body':{'attachment':[dict(time=0,name='articulated')]}}
  if key=='Die' and n==32:
   for k in ('eyeA','eyeB','plate'):
    anim['slots'][k]=dict(alpha=[dict(time=a,value=b) for a,b in ([(.48,0),(.54,1)] if k=='plate' else [(.68,0),(.93,.85),(1.06,.36),(1.34,1)])])
   anim['drawOrder']=[dict(time=.55,offsets=[dict(slot='arm3',offset=1)])]
  if key=='Die' and n==28:
   anim['slots']={k:dict(alpha=[dict(time=duration*t,value=v) for t,v in [(.24,0),(.32,1)]]) for k in ('lid','lash')}
  count=round(duration*50)
  for i in range(count+1):
   t=i/count;time=i/50
   pose=(wolfwalk(t) if n==28 else walk(n,t)) if key=='Move' else death(n,t)
   world={'root':(V(0,0),0)}
   for b in r['bones'][1:]:
    k=b['name'];par=b['parent'];q,a=world[par];base=R[k]-R[par]
    x,y,z,*abspos=pose.get(k,(0,0,0))
    if abspos:x,y=rot(-radians(a))@(V(x,y)-q)-base;z-=a
    world[k]=(q+rot(radians(a))@(base+V(x,y)),a+z)
    if k not in pose:continue
    tr=tracks.setdefault(k,dict(rotate=[],translate=[]))
    tr['rotate'].append(dict(time=time,value=round(z,5)));tr['translate'].append(dict(time=time,x=round(x,5),y=round(y,5)))
  for k,tr in tracks.items():
   for ch,keys in list(tr.items()):
    def v(f):return list(f.values())[1:]
    tr[ch]=[f for i,f in enumerate(keys) if not i or i==count or not v(keys[i-1])==v(f)==v(keys[i+1])]
 for k,anim in r['animations'].items():
  if k in actions:continue
  duration={'Idle':1.66,'Attack_1':.575,'Attack_2':.6,'Die':1.2333}.get(k,.5 if 'Gong' in k else .45)
  if (p/k).exists():shutil.rmtree(p/k)
  polish(n,k,anim,duration)
  actions[k]=duration
 path=p/'rig.json';path.write_text(json.dumps(r))
 if n==27:r['animations']['Die']['bones'].pop('root',None);path.write_text(json.dumps(r))
 ground(p,p)
 r=json.loads(path.read_text());r['skeleton']['hash']=hashlib.sha256(json.dumps(r).encode()).hexdigest()[:24];path.write_text(json.dumps(r))
 (p/'qa.json').write_text('{}')
 render(p,p,{k:dict(duration=actions.get(k),loop=k in ('Move','Idle'),mode='rig') for k in r['animations']},ss=2,only=actions,camera=.88)
if __name__=='__main__':build(int(sys.argv[1]))
