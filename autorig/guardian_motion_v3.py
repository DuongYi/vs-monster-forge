"""Bake two-hand sockets, articulated chain, stance and floor constraints in Spine space."""
from math import sin,cos,pi,atan2,degrees,radians
import numpy as np
def solve(i,t,sec,key,tracks,bones,hull,wind,hit,pose,ease,add):
 walk=key=='Move';dead=key=='Die';phase=2*pi*t;q=sin(phase)
 def put(k,ch,**v):
  bank=tracks.setdefault(k,{}).setdefault(ch,[])
  if bank and bank[-1]['time']==sec:bank.pop()
  add(k,ch,**v)
 def rot(k,a):put(k,'rotate',value=a)
 def tr(k,x,y):put(k,'translate',x=x,y=y)
 def mat(a):
  a=radians(a);return np.array([[cos(a),-sin(a)],[sin(a),cos(a)]])
 def angle(v):return degrees(atan2(v[1],v[0]))
 def at(k,ch):return tracks.get(k,{}).get(ch,[{}])[-1]
 def read(k):return at(k,'rotate').get('value',0)
 if walk:
  # Stance travels linearly with the ground. The swing foot overtakes the stance foot.
  stride=[43,49,46][i];beat=2*phase-.55
  bob=-6-[3.3,4.4,3.6][i]*cos(beat)
  tr('hip',0,bob);tr('chest',0,.8*cos(beat-.5))
  rot('chest',[-2,-7,-5][i]+1.15*cos(phase));rot('head',-.95*cos(phase)+.32*sin(beat))
  rot('guard',[-15,-19,-6][i]*cos(phase));rot('wrist',-5*cos(phase-.32))
  rot('arm',[6,15,3][i]*cos(phase));rot('weapon',[-6,-23,-2][i]*cos(phase-.36))
  rot('cape',-8+6*sin(phase-.8)+2*sin(2*phase-.45));rot('sash',10*cos(phase-.5))
  for j in range(2):
   u=(t+.5*j)%1;leg='leg'+str(j);shin='shin'+str(j);foot='foot'+str(j)
   v=max(0,2*u-1);s=sin(pi*v)**2
   x=stride*(1-4*u+4*(3*v*v-2*v**3))
   offset=[[-43.95,30.05],[-45.3,28.7],[-42.8,28.2]][i][j]
   # Roll from heel to flat sole to toe, pivoting about the contact point.
   heel=max(0,1-u/.095)**2+max(0,(u-.88)/.12)**2
   toe=sin(pi*min(1,max(0,(u-.395)/.32)))**2
   roll=10*heel-17*toe
   h=[23,28,25][i]*s-28-(mat(roll)@hull[foot])[1].min()
   a=degrees(atan2(x,76))+[20,24,22][i]*s+6
   b=-12-44*s-9*toe
   rot(leg,a);rot(shin,b);rot(foot,roll-a-b)
   tip=mat(a)@[0,-54]+mat(a+b)@[0,-29]
   tr(leg,x-offset-tip[0],-83-bob+h-tip[1]);tr(shin,0,0)
 if dead:
  recoil=ease(0,.13)-ease(.13,.35)
  kneel=ease(.12,.54);fall=ease(.41,.79);settle=ease(.79,.90)-ease(.90,1)
  tr('hip',-12*recoil-26*kneel+18*fall,-47*kneel-19*fall+2*settle)
  tr('chest',0,0);rot('chest',12*recoil-25*kneel-65*fall+3*settle)
  rot('head',6*recoil-14*kneel+19*fall-17*ease(.69,.88)+4*settle)
  rot('cape',4*recoil-14*ease(.23,.81)+3*settle);rot('sash',-76*ease(.17,.69))
  rot('guard',-10*recoil+33*kneel+64*fall+13*ease(.75,.96))
  rot('wrist',-13*kneel+9*fall)
  rot('arm',8*recoil+45*kneel+82*fall)
  rot('weapon',-22*kneel+[-64,-35,-44][i]*fall)
  for j in range(2):
   leg='leg'+str(j);shin='shin'+str(j);foot='foot'+str(j)
   a=(-61 if j==0 else 53)*kneel+(-12 if j==0 else 15)*fall
   b=(-12 if j==0 else 15)*kneel
   rot(leg,a);rot(shin,b);rot(foot,(-11 if j else 9)*fall)
 if i==1:
  rot('flail',(-11*sin(phase-.65) if walk else 4*q if key=='Idle' else -.46*pose*wind+.62*pose*hit) if not dead else 18*kneel+37*ease(.45,.88)-6*settle)
 if i==2:
  # Drive the primary hand with the shoulder, keep the second grip on the shaft.
  if not dead:
   swing=pose*.33*(wind-hit)+(2*q if walk else 0)
   rot('arm',swing*1.45+5*hit)
   rot('weapon',-swing*.45-5*hit)
   tr('arm',3*hit,1.12*swing)
  else:
   rot('arm',20*kneel+25*fall);rot('weapon',-10*kneel+58*fall)
 if key.startswith(('Attack','S')):
  idx=int(key[-1])-1 if key.startswith('Attack') else int(key[1])+1
  gong=key.endswith('Gong')
  # Separate timings for torso, hands, and weapon follow-through.
  impact=.30 if idx<2 else .20
  start=[[.15,.19,0,0,0],[.11,.14,0,0,0],[.17,.12,0,0,0]][i][idx]
  duration=[.64,.72,.45,.45,.45][idx]
  def ramp(a,b):
   u=min(1,max(0,(sec-a)/(b-a)));return u*u*(3-2*u)
  def motion(delay):
   if gong:return 1+.025*q,0
   pull=ramp(0,start) if start else 1
   release=ramp(start+delay,impact+delay)
   return pull*(1-release),release*(1-ramp(impact+.035+delay,duration))
  w,h=motion(-.035 if start else 0);wa,ha=motion(0);wt,ht=motion(.036)
  # tuples are anticipation and strike values for translation, lean and weapon joints
  def mix(pairs,w=w,h=h):
   a,b=pairs[idx];return a*w+b*h
  if i==0:
   # Staff jab, downward plant, summon, horizontal projection, raised curse.
   x=mix([(-15,24),(4,5),(-6,0),(-18,30),(8,-6)])
   y=mix([(-4,-4),(3,-17),(-11,4),(-7,-6),(4,-9)])
   lean=mix([(6,-12),(-3,-8),(-7,8),(12,-14),(9,-5)])
   arm=mix([(-19,25),(54,-15),(-8,68),(-32,34),(62,9)],wa,ha)
   shaft=mix([(13,-53),(7,10),(-21,18),(24,-72),(22,-16)],wa,ha)
   rot('arm',arm);rot('weapon',shaft-arm-lean)
   rot('lamp',-shaft+mix([(-8,24),(12,-13),(-5,6),(-17,34),(20,-20)],wt,ht))
   rot('guard',mix([(8,-17),(-15,17),(23,98),(28,66),(-8,72)]))
   rot('wrist',mix([(0,8),(15,27),(22,30),(12,-18),(0,24)]))
   for m in range(4):
    tr('soul'+str(m),(-1)**m*(7*wa+ha*[7,10,53,21,32][idx]),(4*sin(phase+m) if gong else 0)+wa*15+ha*[8,-12,47,17,66][idx])
  elif i==1:
   # Right mace overhead, left hook, both slam, long lash, crossed guard.
   x=mix([(-18,19),(-9,29),(0,9),(-21,34),(10,-9)])
   y=mix([(2,-12),(-13,1),(5,-21),(-8,-8),(-15,4)])
   lean=mix([(10,-15),(-6,-12),(4,-16),(14,-18),(-14,8)])
   arm=mix([(40,-12),(-23,5),(56,-18),(-35,24),(4,58)],wa,ha)
   guard=mix([(-18,8),(2,88),(58,23),(35,-21),(57,91)],wa,ha)
   rot('arm',arm);rot('guard',guard);rot('wrist',-.25*guard)
   rot('weapon',mix([(75,-52),(-30,27),(97,-63),(130,-12),(-44,108)],wt,ht)-arm-lean)
   rot('flail',mix([(-9,24),(41,-139),(-52,53),(-21,30),(28,-101)],wt,ht)-.75*guard-lean)
  else:
   # Draw cut, rising hook, low reap, forward thrust, high cleave.
   x=mix([(-11,17),(-18,14),(7,19),(-22,32),(-11,10)])
   y=mix([(4,-9),(-16,2),(-10,-19),(-8,-6),(4,-13)])
   lean=mix([(8,-9),(-7,6),(3,-12),(13,-14),(8,-13)])
   arc=mix([(31,-25),(-25,36),(14,-19),(-9,2),(40,-26)],wa,ha)
   a=arc-lean
   rot('arm',a*1.37);rot('weapon',-.37*a)
   tr('arm',mix([(-9,14),(-12,9),(4,16),(-15,26),(-7,9)],wa,ha),a*.63)
  tr('hip',x,y);rot('chest',lean);rot('head',-.46*lean);tr('chest',0,0)
  rot('cape',-.41*x+4*wt);rot('sash',-.48*x)
  for m in range(2):
   a=-x*.64+(-y*.62);b=y*1.36
   tip=mat(a)@[0,-54]+mat(a+b)@[0,-29]
   rot('leg'+str(m),a);rot('shin'+str(m),b);rot('foot'+str(m),-a-b)
   tr('leg'+str(m),-x-tip[0],-83-y-tip[1])
 world={'root':(np.eye(2),np.zeros(2))}
 for b in bones[1:]:
  k=b['name']
  if k.startswith(('fx','link')):continue
  R,T=world[b['parent']];base=np.array([b['x'],b['y']]);xy=at(k,'translate')
  V=T+R@(base+[xy.get('x',0),xy.get('y',0)]);r=R@mat(read(k))
  if i==2 and k=='guard':
   A,B=world['weapon'];target=B+A@[-143,-21]
   rel=R.T@(target-V)
   swing=angle(rel)+90
   swing=(swing+180)%360-180
   a=swing+15
   if dead:a=a*(1-fall)+110*fall
   rot(k,a);r=R@mat(a)
  if i==2 and k=='wrist':
   V=T+R@base
   if dead:
    target=target*(1-fall)+(V+R@[7,-26])*fall
   dst=R.T@(target-V);a=angle(dst)+73
   rot(k,a);r=R@mat(a)
   correction=R.T@(target-r@[8,-26]-V)
   tr(k,*correction);V+=R@correction
  if dead and k in ('weapon','flail','cape','sash','foot0','foot1','leg0','leg1','shin0','shin1','head','chest','arm','guard','wrist'):
   low=(r@hull[k])[1].min()+V[1]
   lift=max(0,-low)
   if k=='weapon':lift-=max(0,low)*ease(.66,.89)
   if k=='flail':lift-=min(12,max(0,low))*ease(.66,.89)
   if k.startswith('foot'):lift-=max(0,low)*ease(.1,.38)
   V[1]+=lift;tr(k,*(R.T@(V-T)-base))
  world[k]=(r,V)
 if key.startswith(('Attack','S')):
  f='fx_'+str(idx)
  R,T=world['flail' if i==1 and idx==1 else 'weapon']
  end=T+R@([58,122] if i==0 else ([-82,80] if idx==1 else [86,-12]) if i==1 else [111,51])
  if i==0 and idx==2:end=np.array([0,175])
  tr(f,end[0],end[1]-149)
  if i==2:rot(f,angle(R[:,0])+[0,18,-45,8,-18][idx])
 if i==1:
  A,B=world['wrist'];start=B+A@[11,-31]
  A,B=world['weapon'];end=B+A@[-6,1]
  def point(u):
   v=start+(end-start)*u
   sag=25+4*sin(phase-.9*u) if walk or key=='Idle' or 'Gong' in key else 25+13*wind-9*hit
   v[1]=max(6,v[1]-4*u*(1-u)*sag)
   return v
  for h in range(13):
   a=point(h/13);b=point((h+1)/13);k=f'link{h}'
   tr(k,*((a+b)/2));ang=angle(b-a)
   last=read(k);ang+=360*round((last-ang)/360)
   rot(k,ang);put(k,'scale',x=max(.45,np.linalg.norm(b-a)/11),y=1)
