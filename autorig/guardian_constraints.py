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
  bob=-3.1*(1-cos(2*phase-.52))
  tr('hip',0,bob);tr('chest',0,.48*cos(2*phase-.88))
  rot('chest',.42*q);rot('head',-.42*q+.22*sin(2*phase-.65))
  rot('guard',-7*q);rot('wrist',-4*sin(phase-.32))
  rot('arm',6*q);rot('weapon',-4*sin(phase-.36))
  rot('cape',-5+5*sin(phase-.8)+1.3*sin(2*phase-.45));rot('sash',4*sin(phase-.55))
  for j in range(2):
   u=(t+.5*j)%1;leg='leg'+str(j);shin='shin'+str(j);foot='foot'+str(j)
   v=max(0,2*u-1);s=sin(pi*v)**2
   x=26-104*u+104*(3*v*v-2*v**3)
   a=degrees(atan2(x,102))+20*s;b=-39*s
   rot(leg,a);rot(shin,b);rot(foot,-a-b+9*s*cos(pi*v))
   tip=mat(a)@[0,-54]+mat(a+b)@[0,-29]
   tr(leg,x-tip[0],-83-bob+15*s-tip[1])
   tr(shin,0,0)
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
