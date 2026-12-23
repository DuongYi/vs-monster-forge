"""Fixed-layer skeletal actions. Coordinates in 500-pixel artist canvas."""
from math import sin,cos,pi,tau,atan2,exp
import numpy as np
from engine import rot,smooth

def pose06(p,k,t,r,par):
 wolf=p['style']=='wolf';ice=p['style']=='ice';dead=k=='Die'
 phi=tau*t
 def ramp(a,b):return smooth((t-a)/(b-a))
 def hit(a,b,c):return ramp(a,b)-ramp(b,c)
 # tilt, forward reach, downward compression, neck, near arm, far arm
 neutral=np.zeros(6)
 charge1=np.array([-.12,-11,-12,-.24,-.85,-1.1] if ice else [-.09,-9,-6,-.14,.82,-.93])
 charge2=np.array([.09,-18,18,.19,.39,-.34])
 if wolf:
  charge1=np.array([-.14,-10,-7,-.4,0,0]);charge2=np.array([.1,-18,18,.2,0,0])
 if dead:
  drop=ramp(.18,.56);fall=ramp(.3,.67);bounce=hit(.65,.73,.84)
  state=np.array([.13*drop,-10*drop,30*drop-5*bounce,.29*fall,.32*drop,-.38*drop])
  state+=hit(0,.12,.29)*np.array([-.14,-11,-9,-.19,.3,-.38])
  if not wolf:
   knee=ramp(.12,.49); slump=ramp(.36,.77); settle=ramp(.71,.91)
   brace=hit(.19,.46,.79);recoil=hit(0,.13,.31)
   drop=knee
   state=np.array([-.13*recoil+.18*knee+(.88 if ice else .73)*slump-.05*bounce,
     -18*recoil-53*knee+32*slump, (91 if ice else 108)*knee+22*settle-6*bounce,
     -.14*recoil+.15*knee+.27*settle, .19*recoil-.39*brace-.28*slump,
     -.25*recoil-.83*brace-.93*slump])
 elif k.startswith('S'):
  first=k[1]=='1';prep=charge1 if first else charge2
  if k.endswith('Gong'):
   state=prep+sin(phi)*np.array([.018,2,3,.038,.065,-.065])
  else:
   release=([.23,23,38,.21,-.25,-.18] if not wolf else [-.1,13,-12,-.32,0,0]) if first else ([.16,34,5,-.05,-.48,-.99] if not wolf else [.04,48,4,-.08,0,0])
   state=prep*(1-ramp(0,.32))+np.array(release)*hit(0,.32,.98)
 elif k=='Attack_1':
  state=np.array([-.12,-13,-6,-.17,.26,-.4])*hit(0,.23,.47)+np.array([.08,15,1,-.12,-.24,-.83])*hit(.18,.43,.94)
 else:
  state=np.array([-.13,-20,9,-.12,.5,-.8])*hit(0,.28,.52)+np.array([.19,32,12,.16,-.87,-.38])*hit(.26,.52,.95)
 if p.get('stable06') and not dead and not ice:
  state[:4]*=([.55,.82,.72,.43] if wolf else [.39,.64,.53,.25])
  if k.endswith('Gong'): state[:4]-=sin(phi)*np.array([.018,2,3,.038])*.29
 tilt,dx,dy,neck,near,far=state
 o={'root':(r['root'],0.)}
 hip=r['hip']+np.array([dx*.63,dy*.65])
 chest=hip+rot(tilt*.66)@(r['chest']-r['hip'])+np.array([dx*.25,dy*.28])
 if p.get('stable06') and not wolf and not ice:
  chest=hip+rot(tilt)@(r['chest']-r['hip'])
 o['hip']=(hip,tilt*.42);o['chest']=(chest,tilt)
 for name in p['body']:
  if name in o:continue
  parent=par[name];v,a=o[parent]
  extra=neck if name=='head' else 0
  if name in ('tail','tip','mane','ruff','earL','earR'):
   extra=-.35*tilt+.065*sin(phi)*(-1 if name in ('tip','mane') else 1)
   if dead:extra=-.24*fall if name in ('tail','tip') else .09*fall
  o[name]=(v+rot(a)@(r[name]-r[parent]),a+extra)
 for idx in range(4):
  arm=not wolf and idx>=2
  key=('arm' if arm else 'leg')+str(idx+1)+'_'
  a,b,c=[r[key+str(i)] for i in range(3)]
  base=par[key+'0'];h,angle=o[base];u=h+rot(angle)@(a-r[base])
  if arm:
   swing=near if idx==2 else far
   aa=angle*.55+swing
   bb=aa+.22*swing
   mid=u+rot(aa)@(b-a);end=mid+rot(bb)@(c-b)
   # Fold the fist at floor contact.
   lift=max(0,end[1]+(59 if ice else 54)-494)
   mid=mid-[.35*lift,.55*lift];end=end-[0,lift]
   wrist=bb*.83
   if dead:
    # Let the leading hand catch the fall before the trailing elbow gives way.
    plant=ramp(.38 if idx==3 else .50,.65 if idx==3 else .78)
    target=np.array([383 if idx==3 else 193,420 if ice else 437])
    end=end*(1-plant)+target*plant
    mid=mid*(1-plant)+(.5*(u+end)+[-32 if idx==2 else 21,8])*plant
    wrist=wrist*(1-plant)+(-.46 if idx==3 else .22)*plant
  else:
   end=c.copy().astype(float);wrist=0.
   if dead and not wolf:
    end+=[(-26 if idx==0 else -12)*slump,-4*slump]
    wrist=.12*slump
   elif dead:
    end+=np.array([(-32 if idx%2==0 else 22)*drop,-6*drop])
   elif wolf and k=='Attack_2':
    leap=hit(.25,.46,.76)
    end+=[42*leap,-42*leap] if idx>=2 else [8*leap,-9*leap]
    wrist=-.25*leap
   elif wolf and k=='S2_Tung':
    reach=hit(0,.3,.81);end+=[34*reach,-12*reach]
   elif wolf and k=='S1_Tung' and idx>=2:
    rise=hit(0,.28,.68);end+=[12*rise,-33*rise]
   bend=(b-(a+c)*.5)
   mid=.5*(u+end)+bend+np.array([(-.45 if wolf else .52)*max(0,dy),0])
   def angle_delta(v,w):return atan2(v[0]*w[1]-v[1]*w[0],v@w)
   aa=angle_delta(b-a,mid-u);bb=angle_delta(c-b,end-mid)
  for j,(v,z) in enumerate([(u,aa),(mid,bb),(end,wrist)]):o[key+str(j)]=(v,z)
  pad=('thigh' if idx<2 else 'shoulder')+str(idx%2+1)
  o[pad]=(u+rot(aa*.45)@(r[pad]-a),aa*.45)
 if dead and wolf:
  # Roll gradually around the pelvis. Grounding is solved from the deformed silhouette.
  roll=(.16 if wolf else 1.38)*fall-.06*bounce
  if wolf:
   for name in o:
    if name=='root':continue
    pos,ang=o[name];pos=pos.copy();pos[1]=475+(pos[1]-475)*(1-.50*fall)
    o[name]=(pos,ang)
  for name,(v,a) in list(o.items()):
   if name!='root':o[name]=(hip+rot(roll)@(v-hip)+[-(82 if not wolf else 0)*fall,0],a+roll)
 return o
