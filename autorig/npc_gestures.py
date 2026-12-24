"""Second pass for NPC cutout motions. No sequence or whole-figure attachments."""
from npc_remaining import *
from npc3 import moves,ghost,elder
from npc_floor import bottoms
import npc_remaining_review as review
from PIL import ImageDraw
import sys
dest=OUT/'gestures'
ids2=[0,1,3,4,5,10,6,7,8,9,11,12]
who=labels+['Thiên Hỏa Tôn Giả','Bách Lão','Thiên Lão']
dirs=keys+['22','BachLao','ThienLao']
def blend(P,Q,t):
 return {k:tuple(x+(y-x)*t for x,y in zip(unpack(P.get(k,0)),unpack(Q.get(k,0)))) for k in P.keys()|Q.keys()}
def ramp(x,a,b):return ease((x-a)/(b-a))
def bump(x,a,b,c,d):return ramp(x,a,b)-ramp(x,c,d)
def poseat(anim,t):
 out={}
 for k,ops in anim['bones'].items():
  v=[]
  for op,fields in [('rotate',['value']),('translate',['x','y']),('scale',['x','y'])]:
   if op not in ops:v.extend([1,1] if op=='scale' else [0]*len(fields));continue
   tr=ops[op]
   for f in fields:v.append(float(np.interp(t,[z['time'] for z in tr],[z[f] for z in tr])))
  out[k]=(-v[0],v[1],-v[2],*v[3:])
 return out
def track(r,key,d,fn):
 old=r.anim.get(key,{});i=r.i;r.i=0
 sampled(r,key,d,fn);r.i=i
 if 'slots' in old:r.anim[key]['slots']=old['slots']
def show(r,k,slot,events):
 r.anim[k].setdefault('slots',{}).setdefault(slot,{})['attachment']=[dict(time=t,name=slot if on else None) for t,on in events]
def opacity(r,k,slot,events):
 r.anim[k].setdefault('slots',{}).setdefault(slot,{})['rgba']=[dict(time=t,color='ffffff%02x'%round(255*a)) for t,a in events]
def add(r,k,b,source,s,dx=0,dy=0,weights=None):
 r.patch(k,b,source,(dx,dy),s,weights);r.extra.append(k)
def base(i):
 r=Body(i) if i<10 else Rig(i-10);r.num=i;r.extra=[];r.dir=dest/dirs[i];r.dir.mkdir(parents=True,exist_ok=True)
 if i<10:setup(r);moves_all(r)
 else:(elder if r.i else ghost)(r);r.bake();moves(r)
 return r
def blink(r,k):
 i=r.num
 coords={0:[(208,206,20),(257,206,34)],3:[(210,206,17),(251,206,35)],5:[(219,206,19),(268,206,32)],8:[(208,206,20),(257,206,34)],9:[(219,206,19),(268,206,32)]}
 if i not in coords:return
 for j,(x,y,w) in enumerate(coords[i]):
  n='blink'+str(j);X=x-w//2;Y=y-11
  add(r,n,'head','3' if i<6 else 'dung3',f'{X} {Y} {X+w} {Y} {X+w} {Y+22} {X} {Y+22}',4 if i==0 else 0,-5 if i==0 else -3 if i in (5,9) else 0)
  show(r,k,n,[(0,0),(1.27 if i<6 else .44,1),(1.44 if i<6 else .55,0)])
def idle(r):
 i=r.num;k='Idle';old=r.anim[k];blink(r,k)
 if i==0:
  for key,b,m,*_ in r.parts:
   if key=='hair':m[365:,:348]=0
 if i==3:
  # Grip and scabbard share a pivot. The sleeve follows the wrist near the cuff.
  r.b('scabbard','hand0',183,282)
  for j,(key,b,m,n,f,w,art) in enumerate(r.parts):
   if key=='sleeve0':
    cuff=mask('185 277 205 281 216 270 222 301 205 373 196 353 193 302 185 298')
    r.parts[j]=(key,'arm0',cuff,3,f,gradient('hand0','arm0',191,218,0),art)
  # Last silver pixel above the toe is row 487. Do not extrude the tip.
  r.part('swordGrip','scabbard','148 241 190 241 188 269 195 272 194 294 198 301 194 304 198 362 205 450 209 481 207 486 204 487 191 487 183 482 169 305 148 308',0)
 if i==4:
  for j,x in enumerate([147,305]):
   n='spark'+str(j);r.b(n,'hand'+str(j),x+32,334)
   a=np.array(Image.open(r.src/'3.png').convert('RGBA'));u=a.astype(float)
   a[:,:,3]=np.where((u[:,:,2]>u[:,:,1]*1.18)&(u[:,:,2]>110),a[:,:,3],0)
   r.part(n,n,f'{x} 278 {x+68} 278 {x+68} 373 {x} 373',0,art=a);r.extra.append(n)
   show(r,k,n,[(0,1)])
   opacity(r,k,n,[(0,0),(.57,.2),(.68,1),(.8,.1),(1,1),(1.17,.4),(1.41,1),(1.56,0),(2.15,.7),(2.26,0),(3,0)])
 if i==10:
  r.b('crownFlame','topknot',297,117);r.b('wisp','flame',230,443)
  r.part('crownFlame','crownFlame','271 53 351 59 335 124 313 125 296 109 276 109',3)
  r.part('wisp','wisp','174 443 206 433 249 450 296 440 278 498 211 509',3,blend=gradient('flame','wisp',446,488))
 if i==5:
  r.b('leftLock','head',193,181);r.b('leftTip','leftLock',186,295)
  r.part('leftTail','leftLock','146 147 198 154 210 206 211 228 222 248 218 275 204 315 182 353 140 355',4,blend=gradient('leftLock','leftTip',211,333))
 def fn(u):
  t=3*u;a=math.tau*u;z=math.sin(a);p=poseat(old,1.516667*(2*u%1));v=bump(t,.35,1.23,1.55,2.74);lag=bump(t,.56,1.42,1.63,2.93)
  if i in (0,1):
   # Relaxed open hands, following only the breathing motion of the torso.
   p.update(arm0=0,elbow0=0,hand0=0,arm1=0,elbow1=0,hand1=0)
   if i==0:p.update(head=-2*v,locks=-1.3*v,ends=-2.4*lag,hem1=-1.8*lag,hem0=1.4*v)
   else:p.update(head=-2*lag)
  if i==3:p.update(hand0=(0,-2*v,-2.5*v),scabbard=(1.1*v,0,0),hem1=-7*lag,arm1=-3*v,elbow1=-5*lag,head=-2*v,ends=-9*lag,locks=-3*v)
  if i==4:
   p.update(chest=(0,0,-6*v,1+.035*v,1+.015*v),head=-1.9*v,arm0=3*v,arm1=-3*v)
   for j in range(2):
    h=math.sin(a*8+j);p['spark'+str(j)]=(6*h,3*h,0,1.12+.08*h,1+.09*h)
  if i==5:p.update(head=-3*v,locks=-4*z,ends=-8*math.sin(a*2)*lag,leftLock=4*z,leftTip=8*math.sin(a*2)*lag,hem1=-4*lag)
  if i==10:p.update(crownFlame=(9*math.sin(a*4),0,-2*v,1+.1*z,1+.15*math.sin(5*a)),wisp=(-9*z,0,0,1+.09*z,1+.09*math.sin(a*3)),flame=7*z,hem=-6*z)
  return p
 track(r,k,3,fn)
def bake(r):
 r.bake()
 for s in r.rig['slots']:
  if s['name'] in r.extra or s['name'].startswith('lid') or s['name'] in ['thrust','palmStrike']:s.pop('attachment',None)
 if r.num in (0,8,9):
  a=np.array(Image.open(r.dir/'rig.png'))
  for name,x,y,w,h in re.findall(r'(\w+)\nbounds:(\d+),(\d+),(\d+),(\d+)',(r.dir/'rig.atlas.txt').read_text()):
   if name not in (['relax'] if r.num==9 else ['coat','sleeve0','openHand','hair']):continue
   x,y,w,h=map(int,(x,y,w,h));tex=a[y:y+h,x:x+w]
   _,lab,stats,_=cv2.connectedComponentsWithStats((tex[:,:,3]>0).astype('uint8'))
   tex[lab!=1+stats[1:,4].argmax()]=0
  Image.fromarray(a).save(r.dir/'rig.png')
 r.save()
def run(i):
 r=base(i)
 if i<6 or i==10:idle(r)
 else:combat(r)
 bake(r)
if __name__=='__main__':
 for i in map(int,sys.argv[1:]):run(i)
