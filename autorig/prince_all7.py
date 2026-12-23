"""Rework only 30's two basic attacks and first ability, using the V4 skin."""
from standard import *
from math import sin,cos,radians,degrees,atan2,acos,pi
D=ROOT.parent/'workspace/autorig'
src=D/'batch4-v4/30';out=D/'prince-v7-all/30';out.mkdir(parents=True,exist_ok=True)
shutil.copyfile(D/'prince-v7/parts.png',out.parent/'parts.png')
r=read(src/'rig.json');qa=read(src/'qa.json')
for fn in ['rig.atlas.txt','rig.png']:shutil.copyfile(src/fn,out/fn)
# pelvis, chest, head (absolute), sword upper arm (absolute), elbow flex,
# blade (absolute), free arm/forearm, front step/lift, hem lag
idle=[0,0,0,0,5.733,53,-.364,-35.14,-63.24,0,0,2.16]
guard=[-17,-13,5,0,-17,96,42,-27,-61,0,0,-5]
poses={
'Attack_1':[(0,idle),(5,[-6,-5,4,1,24,76,40,-28,-61,0,0,-3]),
(10,[-9,-7,7,2,62,65,94,-21,-55,0,0,-7]),
(13,[1,-6,-1,0,73,47,80,-27,-51,0,0,-4]),
(17,[17,-9,-12,-4,56,25,26,-48,-48,0,0,6]),
(20,[19,-9,-11,-6,44,29,-9,-58,-37,0,0,11]),
(24,[13,-9,-9,-4,32,34,-6,-54,-42,0,0,7]),(32,idle)],
'Attack_2':[(0,idle),(7,[-10,-9,5,1,-7,77,4,-33,-74,0,0,-5]),
(12,[-9,-10,3,-2,-8,88,-6,-43,-68,0,0,-7]),
(16,[5,-9,-6,-4,37,45,15,-56,-45,0,0,1]),
(21,[16,-3,-9,0,81,24,64,-66,-27,0,0,9]),
(24,[12,-2,-4,3,85,33,92,-58,-31,0,0,8]),
(29,[4,-3,1,2,59,48,76,-44,-43,0,0,2]),(38,idle)],
'S1_Gong':[(0,idle),(9,[-5,-5,1,0,6,75,25,-28,-67,0,0,5]),(23,[-18,-15,6,0,-19,98,46,-25,-63,0,0,-6]),(30,guard)],
'S1_Tung':[(0,guard),(5,[-19,-17,4,-1,-21,102,40,-26,-54,4,4,-6]),
(10,[11,-14,-8,-3,24,65,41,-57,-48,40,12,3]),
(14,[46,-18,-18,-5,74,18,43,-79,-21,71,0,14]),
(18,[49,-19,-19,-5,78,15,43,-85,-14,71,0,19]),
(22,[39,-16,-12,-3,54,43,42,-64,-32,71,0,13]),
(26,[20,-12,-4,0,14,78,39,-44,-54,44,9,2]),
(32,[1,-5,1,1,3,66,16,-30,-64,0,0,-4]),(36,idle)]}
def interp(p):
 t,y=zip(*p);t=np.array(t);y=np.array(y,float)
 slopes=np.diff(y,axis=0)/np.diff(t)[:,None];g=np.zeros_like(y)
 for i,(a,b) in enumerate(zip(slopes,slopes[1:]),1):
  z=a*b>0;g[i,z]=2*a[z]*b[z]/(a[z]+b[z])
 result=[]
 for i,dt in enumerate(np.diff(t)):
  for f in range(dt):
   u=f/dt;v=u*u*(3-2*u)
   result.append((1-v)*y[i]+v*y[i+1]+dt*u*(1-u)*((1-u)*g[i]-u*g[i+1]))
 return np.array(result+[y[-1]])
def R(a):
 c,s=cos(radians(a)),sin(radians(a));return np.array([[c,-s],[s,c]])
def ease(t,a,b):
 v=min(1,max(0,(t-a)/(b-a)));return v*v*(3-2*v)
# Two tapering arcs trailing the blade on opposite sides.
page=cv2.imread(str(src/'rig.png'),-1)
for idx,label in enumerate(['downstroke','upstroke']):
 arc=np.zeros((280,280,4),np.uint8)
 for radius,opacity,thick in [(118,65,12),(118,190,6),(118,255,2),(108,170,1)]:
  for m in range(45):
   points=[np.int32([140,140]+R((-1 if not idx else 1)*z)@[radius,0]) for z in (m,m+1)]
   cv2.line(arc,*points,(84 if thick>2 else 184,57 if thick>2 else 182,255,int(opacity*(1-m/46))),thick,cv2.LINE_AA)
 xx=10+idx*300
 assert not page[1600:1880,xx:xx+280,3].any()
 page[1600:1880,xx:xx+280]=arc
 with (out/'rig.atlas.txt').open('a') as atlas:atlas.write(f'{label}\nbounds:{xx},1600,280,280\n')
 r['skins'][0]['attachments']['bloodcut'][label]=dict(type='mesh',width=280,height=280,vertices=[-140,140,140,140,140,-140,-140,-140],uvs=[0,0,1,0,1,1,0,1],triangles=[0,1,2,2,3,0],hull=4)
from prince_parts7 import rebuild
rebuild(r,out,page)
cv2.imwrite(str(out/'rig.png'),page)
r['bones'] += [dict(name='hairMid',parent='hair',x=-27,y=-47),dict(name='hairTip',parent='hairMid',x=-22,y=-41)]
indices=[next(i for i,b in enumerate(r['bones']) if b['name']==n) for n in ('hair','hairMid','hairTip')]
uv=[];vs=[];tri=[]
for j in range(13):
 v=j/12
 for u in (0,1):
  xx=-105+124*u;yy=9-162*v
  t=min(2,max(0,(-yy-14)/48))
  links=[(i,1-abs(i-t)) for i in range(3) if abs(i-t)<1]
  vs.append(len(links))
  for i,w in links:vs.extend([indices[i],xx+[0,27,49][i],yy+[0,47,88][i],w])
  uv.extend([u,v])
 a=j*2
 if j:tri.extend([a-2,a-1,a,a,a-1,a+1])
r['skins'][0]['attachments']['hair']['hair'].update(uvs=uv,vertices=vs,triangles=tri,hull=0)
import copy
lock=copy.deepcopy(r['skins'][0]['attachments']['hair']['hair'])
lock['path']='v7lock'

r['skins'][0]['attachments']['lock']['lock']=lock
from prince_extra7 import extra,cycle,runfoot
poses.update(extra(idle))
qa['Move']['duration']=.68
qa['Idle']['duration']=1.32
poses['Attack_1'][2]=(10,[-14,-14,7,2,62,65,94,-21,-55,0,0,-7])
old=r['animations']
r['animations']={}
qa={k:qa[k] for k in poses}
for key,p in poses.items():
 seq=interp(p);cycle(seq,key);last=len(seq)-1;assert abs(last-qa[key]['duration']*50)<.001
 tracks={};fx={}
 def record(k,ch,**vals):
  dest=fx if ch=='alpha' else tracks.setdefault(k,{})
  if ch=='alpha':dest=fx.setdefault(k,{})
  dest.setdefault(ch,[]).append(dict(time=f/50,**{a:round(float(v),5) for a,v in vals.items()}))
 for f,(x,y,body,head,upper,bend,angle,left,le,step,lift,hem) in enumerate(seq):
  root=np.array([x,y+153]);rot=dict(body=body,head=head-body,coat=hem-body*.55,hair=-hem*1.24,armR=upper-body,elbowR=bend,armL=left-body,elbowL=le,wristL=-44)
  flow=lambda d:seq[max(0,f-d),0]-1.1*seq[max(0,f-d),2]
  fade=1-ease(f,last-8,last)
  rot.update(hair=-.18*(flow(0)-flow(2))*fade,hairMid=-.39*(flow(2)-flow(4))*fade,hairTip=-.37*(flow(4)-flow(6))*fade)
  if key in ('Idle','Move'):
   t=f*2*pi/last;w=2 if key=='Idle' else 5
   rot.update(hair=w*sin(t)-w,hairMid=w*sin(t-.65),hairTip=w*sin(t-1.3))
  if key=='Move':
   record('coat','scale',x=1,y=.81)
   rot['hair']=-14+3*sin(2*t)
   rot['hairMid']=-9+4*sin(2*t-.9)
   rot['hairTip']=-7+6*sin(2*t-1.8)
  if key=="Die":
   down=ease(f,19,36);fall=ease(f,43,66)
   rot.update(hair=-head*.45+7*sin(pi*fall),hairMid=-6*fall,hairTip=-9*fall)
   record('orb','alpha',value=1-ease(f,5,26))
   fx['head']={'attachment':[dict(time=.26,name='closed')]}
   record('coat','scale',x=1,y=1-.38*down)
   record('coat','alpha',value=1-ease(f,43,58))
   record('drape','alpha',value=ease(f,42,56))
   record('drape','translate',x=26-15*fall,y=0)
   record('drape','scale',x=.68+.21*fall,y=.94)
  reach=7*np.tanh((upper-idle[4])/46);rise=4*np.tanh((upper+bend-58.733)/40)
  record('armR','translate',x=reach,y=rise)
  record('armL','translate',x=-reach*.66,y=-rise*.5)
  rot['wristL']=-left-le+8+.14*(left+le+98)
  wrist=-23.85+.75*(angle+.364-(upper+bend-58.733))
  rot.update(wristR=wrist,blade=angle-upper-bend-wrist,orb=-11.87-hem*1.6)
  hand=root+R(body)@[37+reach,34+rise]+R(upper)@[0,-41]+R(upper+bend)@[0,-35]
  if key=="Die":
   drop=ease(f,34,51)
   change=R(-upper-bend-wrist)@((np.array([116,15+5*sin(pi*ease(f,51,58))])-hand)*drop)
   record('blade','translate',x=change[0],y=change[1])
  orb=np.array([-34-reach*.66,37-rise*.5])+R(left-body)@[0,-41]+R(left+le-body)@[0,-41]+R(-body)@[0,43]-[-84,59]
  record('orb','translate',x=orb[0],y=orb[1]);record('hip','translate',x=x,y=y)
  for m in (0,1):
   roll=0
   if key=='Attack_1' and m==0:
    step=-22*(ease(f,0,10)-ease(f,19,32))
    lift=6*sin(pi*step/22)**2
   if key.startswith('Attack') and m:
    start,plant,back,dist=(6,17,23,26) if key=='Attack_1' else (9,20,27,18)
    progress=ease(f,start,plant)-ease(f,back,last)
    step=dist*progress;lift=9*sin(pi*progress)**2
    if m:roll=(10 if f<plant else -8)*sin(pi*progress)**2
   if not m and key!='Die':
    roll=-min(15,max(0,x*.69))
   if key=='Move':
    step,lift,roll=runfoot(f,m)
    record('leg'+str(m),'translate',x=(1-2*m)*26,y=0)
   pivot=np.array([35,-18] if roll<0 else [-14,-18])
   delta=pivot-R(roll)@pivot
   dx=step*(1 if key in ("Move","Attack_1") else m)-x+delta[0];dy=96+y-lift*m-delta[1]
   if key=='Move':
    dx-=delta[0]
    dy=min(dy,np.sqrt(102**2-dx**2))
   assert np.hypot(dx,dy)<=103.01
   knee=.5*degrees(acos((dx*dx+dy*dy-54**2-49**2)/(2*54*49)));a=degrees(atan2(49*sin(radians(2*knee)),54+49*cos(radians(2*knee))))+degrees(atan2(dx,dy))
   if key=="Die":
    kneel=ease(f,14+3*m,32+3*m)

    a+=(53+7*m-a)*kneel
    knee+=(.5*(a+86+4*m)-knee)*kneel
    roll=-10*kneel
    ankle=114+y-54*cos(radians(a))-49*cos(radians(a-2*knee))
    base=18*cos(radians(roll))-35*sin(radians(roll))
    record('leg'+str(m),'translate',x=-22*fall,y=max(0,base-ankle))
   rot['leg'+str(m)]=a;rot['shin'+str(m)]=-2*knee;rot['foot'+str(m)]=roll+2*knee-a
  for side,u,v in [('L',7,8),('R',4,5)]:
   fore=sum(seq[f,u:v+1]);delay=sum(seq[max(0,f-3),u:v+1])-fore
   damp=1-ease(f,last-6,last)
   rot['silk'+side]=-.84*fore+.31*delay*damp
   rot['hem'+side]=.09*fore+.36*delay*damp
   rot['sleeve'+side]=-.37*seq[f,v]+.09*delay*damp
  for name,val in rot.items():record(name,'rotate',value=val)
  if key.startswith(('S2','S3')):
   for n in old[key]['slots']:
    fx[n]=old[key]['slots'][n];tracks[n]=old[key]['bones'][n]
  if key not in ('Attack_1','Attack_2','S1_Tung'):continue
  stab=key.startswith('S');start,peak,end={'Attack_1':(12,17,24),'Attack_2':(15,21,28),'S1_Tung':(9,15,23)}[key]
  prog=ease(f,start,end);strength=ease(f,start,peak)-ease(f,peak+1,end)
  effect='lance' if stab else 'bloodcut'
  if not stab:fx.setdefault(effect,{})['attachment']=[dict(time=0,name='downstroke' if key=='Attack_1' else 'upstroke')]
  center=hand+R(angle)@[118,-108] if stab else hand
  record(effect,'translate',x=center[0],y=center[1]);record(effect,'rotate',value=angle-(44 if stab else 39))
  scale=(.45+.54*strength) if stab else (1.01+.11*strength)
  record(effect,'scale',x=scale,y=scale);record(effect,'alpha',value=strength*(.84 if stab else .77))
  for m in range(7):
   name='star'+str(m);a=angle-42+(m-3)*6
   point=hand+R(a)@[138+prog*(40+m*6),0]
   record(name,'translate',x=point[0],y=max(7,point[1]));record(name,'scale',x=.045,y=.045)
   record(name,'alpha',value=strength*.86)
 r['animations'][key]=dict(bones=tracks,slots=fx)
r['skeleton']['hash']='story4-prince-v7'
(out/'rig.json').write_text(json.dumps(r,separators=(',',':')))
(out/'qa.json').write_text('{}')
for key in poses:
 if (out/key).exists():shutil.rmtree(out/key)
with tempfile.TemporaryDirectory() as tmp:render(out,Path(tmp),qa,ss=2,camera=.65,only=set(poses))

with tempfile.TemporaryDirectory() as tmp:
 clean=Path(tmp);(clean/'qa.json').write_text('{}')
 for fn in ['rig.atlas.txt','rig.png']:shutil.copyfile(out/fn,clean/fn)
 for key in poses:r['animations'][key]['slots']=r['animations'][key]['slots'] if key=='Die' else {}
 (clean/'rig.json').write_text(json.dumps(r))
 with tempfile.TemporaryDirectory() as scratch:render(clean,Path(scratch),qa,ss=2,camera=.65,only=set(poses))
 for key in poses:shutil.copytree(clean/key,out/('plain'+key),dirs_exist_ok=True)
