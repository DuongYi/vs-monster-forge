"""World-space joint targets shared across the three rig families. Units are atlas units."""
from math import *
def ease(t):
 t=min(1,max(0,t));return t*t*(3-2*t)
def sole(a,heel,ball,h):
 return max(0,(ball if a<0 else -heel)*sin(-radians(a))+h*(cos(radians(a))-1))
def gait(u,stride,height,lift):
 # The return curve has the same slope at both ends as the planted foot.
 stance=.58
 v=max(0,(u-stance)/(1-stance))
 x=stride*(.5-u/stance if u<=stance else -.5+ease(v)+(1-stance)/stance*v*(1-v)*(2*v-1))
 roll=ease((u-.48)/.13)*(1-ease((u-.63)/.17))
 land=ease((u-.8)/.15) if u>.58 else 1-ease(u/.09)
 toe=-14*roll+7*land
 return complex(x,height+lift*sin(pi*v)**2+sole(toe,16,39,height)),toe
def solve(a,b,L):
 v=b-a
 # Clamp the reach along the horizontal, keeping the sole on its support plane.
 if abs(v)>2*L-.1:
  y=max(-2*L+.1,min(2*L-.1,v.imag))
  v=complex(copysign(sqrt(max(0,(2*L-.1)**2-y*y)),v.real),y)
  b=a+v
 return a+v*.5+1j*v/abs(v)*sqrt(max(0,L*L-abs(v)**2/4)),b
def fold(a,b,L,side,knee,fall,base):
 # One knee stays forward, the other shin trails the collapsing pelvis.
 j,_=solve(a,b,L)
 start=atan2((j-a).real,-(j-a).imag)
 floor=29+side*5
 theta=(1-knee)*start+knee*radians(38 if side else -12)
 limit=acos(min(1,max(-1,(a.imag-floor)/L)))
 theta=max(limit,theta) if side else min(-limit,theta)
 j=a-L*1j*complex(cos(theta),sin(theta))
 toe=-(34+20*fall)*knee
 y=base+sole(toe,13,44,base)
 dy=min(L-.05,max(-L+.05,j.imag-y))
 shin=-acos(dy/L)
 if side and knee<.28:
  initial=atan2((b-j).real,-(b-j).imag)
  shin+=(initial-shin)*(1-ease(knee/.28))
 return j,j-L*1j*complex(cos(shin),sin(shin)),toe

def drape(r,anim,P,t):
 # Bake the hem's contact with the floor into the slot-local mesh only during Die.
 for slot in r['slots']:
  k=slot['name'];b=slot['bone']
  if k not in ('inner','farSkirt','innerSkirt','foldCover','skirt','center','rearFold','lining','front','farSleeve','cape','sleeve','chestDress'):continue
  if b not in P:continue
  name=slot.get('attachment')
  if 'attachment' in anim['slots'].get(k,{}):name=anim['slots'][k]['attachment'][-1]['name']
  if not name:continue
  mesh=r['skins'][0]['attachments'][k][name]
  if len(mesh['vertices'])!=len(mesh['uvs']):continue
  p,a=P[b];R=complex(cos(radians(a)),sin(radians(a)))
  sc=anim['bones'][b].get('scale',[{'x':1,'y':1}])[-1]
  v=mesh['vertices'];offset=[]
  for x,y in zip(v[::2],v[1::2]):
   z=p+complex(sc['x']*x,sc['y']*y)*R
   dy=0 if z.imag>=17 else 2+15*exp((z.imag-17)/15)-z.imag
   u=complex(-.24*dy,dy)/R
   offset.extend([round(u.real/sc['x'],4),round(u.imag/sc['y'],4)])
  track=anim.setdefault('attachments',{}).setdefault('default',{}).setdefault(k,{}).setdefault(name,{'deform':[]})['deform']
  track.append(dict(time=t,vertices=offset) if any(offset) else dict(time=t))
