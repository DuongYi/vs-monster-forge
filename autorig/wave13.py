"""Season 3, Boss_52. Keep the approved Boss_42 bind pose and ordinary attacks."""
from standard import *
from math import *
from aura12 import textures
D=ROOT.parent/'workspace/autorig/batch13'
out=D/'52';out.mkdir(parents=True,exist_ok=True)
src=D.parent/'lam-fx/42'
r=read(src/'rig.json')
client=next((ROOT.parent.parent/'fights-break-sphere-client/Assets/Boss/BossStory').glob('42 */AutoRig10/rig_json.txt'))
assert r==read(client)
qa=read(src/'qa.json')
r['skeleton']['hash']='52-wind-stances-v1'
skin=r['skins'][0]['attachments']
atlas=(src/'rig.atlas.txt').read_text()
for page in atlas.splitlines():
 if page.endswith('.png'):shutil.copyfile(src/page,out/page)
# Separate atlas for persistent FX. All are behind the torso.
atlas+='\nseason.png\nsize:1024,640\nfilter:Linear,Linear\npma:false\n'
page=Image.new('RGBA',(1024,640))
for (key,tile),(x,y) in zip(textures(0),[(0,0),(513,0),(2,515)]):
 page.paste(tile,(x,y));atlas+=f'{key}\nbounds:{x},{y},{tile.width},{tile.height}\n'
page.save(out/'season.png')
def layer(n,path,front=False):
 r['bones'].append(dict(name=n,parent='root'))
 r['slots'].insert(len(r['slots']) if front else 0,dict(name='fx_'+n,bone=n,attachment=n,color='ffffff00'))
 skin['fx_'+n]={n:dict(type='mesh',path=path,width=1,height=1,uvs=[0,0,1,0,1,1,0,1],vertices=[-.5,.5,.5,.5,.5,-.5,-.5,-.5],triangles=[0,1,2,2,3,0],hull=4)}
for n,path in [('aura','bloom'),('mandala','sigil'),('floor','sigil'),('wake','sigil')]:layer(n,path)
for j in range(10):layer('spark'+str(j),'mote')
for j in range(7):layer('spirit'+str(j),'steel',j>4)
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
# hip shift, height, spine, head world, weapon shoulder, elbow, sword world, free arm, flex, step, foot lift
I=[0,498,0,-.15,0,0,-23,0,0,0,0]
# Hoanh, Hoan, Lac. The fourth stance is a preview for the unused controller pair.
H=[-86,419,13,2,-48,68,51,35,17,0,0]
O=[-21,403,-6,-10,-8,24,-39,18,42,0,0]
L=[-26,484,6,3,78,34,78,40,58,0,0]
F=[-44,445,8,-6,18,45,85,57,22,0,0]
P={
'S1_Gong':[(0,I),(15,[-35,468,6,2,-13,40,24,15,14,0,0]),(30,H)],
'S1_Tung':[(0,H),(6,[-88,409,13,1,-51,71,46,31,21,0,0]),(12,[85,410,-16,-4,69,8,5,-52,6,170,35]),(16,[177,407,-22,-7,97,-4,-3,-73,4,238,0]),(21,[184,412,-25,-8,83,-8,-16,-61,5,238,0]),(32,[60,453,-9,-4,19,36,-17,-17,11,101,33]),(42,I)],
'S2_Gong':[(0,I),(13,[-18,456,-4,-8,23,25,-27,15,21,0,0]),(30,O)],
'S2_Tung':[(0,O),(7,[-55,391,9,-3,-31,61,-6,52,24,15,14]),(14,[65,413,-19,-11,36,24,-27,-45,19,124,0]),(19,[72,473,-6,4,94,2,25,-66,4,124,0]),(25,[21,488,7,9,81,7,69,-33,15,48,20]),(34,[-23,456,4,-4,-6,51,12,4,10,0,0]),(42,I)],
'S3_Gong':[(0,I),(15,[-34,443,3,-6,25,42,29,31,35,0,0]),(30,L)],
'S3_Tung':[(0,L),(7,[-41,494,12,10,113,4,84,55,60,0,0]),(14,[25,451,-8,2,81,13,29,75,1,95,51]),(18,[94,404,-24,-16,47,4,-24,88,0,162,0]),(24,[88,399,-26,-17,42,6,-27,89,1,162,0]),(32,[39,447,-9,-5,18,24,-11,42,22,81,43]),(42,I)],
'S4_Gong':[(0,I),(13,[-12,483,2,-3,-16,62,11,25,24,0,0]),(30,F)],
'S4_Tung':[(0,F),(9,[-72,428,15,2,4,72,84,86,12,0,0]),(16,[66,418,-14,-7,81,11,8,57,13,113,0]),(20,[55,402,-21,-15,62,8,-16,4,7,113,0]),(28,[43,425,-12,-3,36,24,-22,-11,10,101,15]),(42,I)]}
idle=r['animations']['Idle']['bones']
for key,keys in P.items():
 seq=curve(keys);N=len(seq)-1;dead=key=='Die';tr={};st={}
 def put(n,v,ch='rotate'):
  p=dict(value=float(v)) if ch=='rotate' else dict(x=float(v[0]),y=float(v[1]))
  tr.setdefault(n,{}).setdefault(ch,[]).append(dict(time=f/50,**p))
 for f,(x,y,a,head,arm,el,blade,left,free,step,lift) in enumerate(seq):
  fall=ease((f-42)/26) if dead else 0;kneel=ease((f-14)/23) if dead else 0
  prev=seq[max(0,f-3)];dx=x-prev[0];dy=y-prev[1]
  if dead:
   y+=55*sin(pi*fall)-31*fall
   arm+=90*fall;el+=14*fall;left+=62*fall+13*kneel;free-=10*fall
  put('hip' ,(x,y-504),'translate')
  for n,val in dict(body=a,head=head-a,armR=arm,elbowR=el,armL=left,elbowL=free).items():put(n,val)
  for n,val in dict(hair=-.09*dx+.06*dy+.18*a+50*fall,locks=-.08*dx+.045*dy-7*fall,ends=-.05*dx-7*fall,jade=-.11*dx-66*kneel,sheath=-.05*dx-24*kneel-10*fall).items():
   put(n,val+idle[n]['rotate'][0]['value'])
  for j,n in enumerate(['back','lining','cloud','far','near','sash']):
   drift=x-seq[max(0,f-2-j%3)][0]
   swing=-.039*drift+step*[-.035,-.02,-.048,.048,-.027,.022][j]
   fold=[-85,-81,-69,-79,-65,-73][j]*kneel-28*fall
   if dead:
    put(n,(1-[.53,.4,.15,.1,.1,.1][j]*kneel,1-.24*kneel+.19*fall),'scale')
   for suf,co in [('',.36),('Mid',.44),('Tip',.20)]:
    nn=n+suf;put(nn,idle[nn]['rotate'][0]['value']+co*swing+fold*({'':.78,'Mid':.20,'Tip':.02}[suf]))
  for i in range(2):
   delta=(step if i else 0)-x
   z=y-124-(lift if i else max(0,y-489)*1.13)
   if dead:
    delta-=kneel*(133+35*i)+fall*160;z=max(18,z)
   rise=min(0,sqrt(max(1,379.99**2-delta**2))-z)
   put('leg'+str(i),(0,rise),'translate')
   k=degrees(acos(min(1,hypot(delta,z+rise)/380)));b=k+degrees(atan2(delta,z+rise))
   angles=np.array([b,-2*k,2*k-b])
   if dead:
    angles=angles*(1-kneel)+kneel*np.array([39,-142,26])
    angles=angles*(1-fall)+fall*np.array([-90-i*3,-5,82])
   for n,v in zip(['leg','shin','foot'],angles):put(n+str(i),v)
  wrist=np.array([x+10,y])+R(a)@[67,110]+R(a+arm)@[31,-126]+R(a+arm+el)@[41,-82]+R(a+arm+el)@[1,1]
  if dead:
   release=ease((f-18)/21)
   blade=blade*(1-release)+release*(-2)
   p=wrist*(1-release)+release*np.array([472,53+20*sin(pi*min(1,max(0,(f-39)/7)))])
   put('blade',R(-a-arm-el)@(p-wrist),'translate')
  put('blade',blade-a-arm-el);put('tassel',-blade-.11*dx-74*kneel)
 r['animations'][key]=dict(bones=tr,slots=st)
 qa[key]=dict(duration=N/50,loop=False,mode='bones')
fxs=[]
# Match all local channels exactly at the windup / release and Idle boundaries.
for key in P:
 t=r['animations'][key]['bones']
 for n,channels in t.items():
  if n in fxs:continue
  for ch,values in channels.items():
   for start in [True,False]:
    if not start and (key=='Die' or key.endswith('Gong')):continue
    prev=r['animations'][key[:2]+'_Gong']['bones'] if start and key.endswith('Tung') else idle
    ref=prev.get(n,{}).get(ch,[{}])[-1 if prev is not idle else 0]
    for field,val in list(values[0 if start else -1].items()):
     if field=='time':continue
     diff=ref.get(field,1 if ch=='scale' else 0)-val
     for j in range(5):values[j if start else -1-j][field]+=diff*(1-ease(j/5))
# Each cast uses one clock across Gong and Tung, with keys at precisely 20ms.
for key,anim in r['animations'].items():
 N=round(qa[key]['duration']*50)
 skill=int(key[1]) if key.startswith('S') else 0
 for f in range(N+1):
  t=f-N if key.endswith('Gong') else f
  def fx(n,x,y,w,h,angle,alpha):
   tr=anim['bones'].setdefault(n,dict(rotate=[],translate=[],scale=[]))
   for k,v in [('translate',dict(x=x,y=y)),('rotate',dict(value=angle)),('scale',dict(x=max(w,.1),y=max(h,.1)))]:
    tr[k].append(dict(time=f/50,**v))
   anim.setdefault('slots',{}).setdefault('fx_'+n,dict(alpha=[]))['alpha'].append(dict(time=f/50,value=min(1,max(0,alpha))))
  def pulse(a,b,c,d):return ease((t-a)/(b-a))-ease((t-c)/(d-c))
  phase=2*pi*((t+30)/72 if skill else f/N)
  charge=pulse(-28,-3,4,17) if skill else 0
  power=1-ease((f-6)/48) if key=='Die' else 1
  pos=anim['bones']['hip']['translate'][f]
  cx=.73*pos['x'];cy=567+.48*pos['y']
  radius=1360+47*sin(phase)+charge*201
  fx('aura',cx,cy,1530,1460,0,power*(.44+.31*charge))
  fx('mandala',cx,max(cy,radius*.422),radius,radius,9*sin(phase)+24*charge,power*(.4+.32*charge))
  fx('floor',cx,30,radius,169+18*cos(phase),0,power*(.65+.24*charge))
  for j in range(10):
   u=(phase/(2*pi)+j*.618)%1
   x=cx+(-1)**j*(395+119*sin(j*2+phase)+73*charge)
   fx('spark'+str(j),x,29+1110*(.5-.5*cos(2*pi*u)),63+48*charge,94+37*charge,76+18*cos(j+phase),power*sin(pi*u)**2)
  if not skill:continue
  for j in range(3):
   if skill!=3:fx('wind'+str(j),cx,106+202*j+79*sin(phase+j),829+charge*514,166+charge*131,8*sin(phase+2*j),charge*(.57-.12*j))
  if skill==1:
   z=ease((t-9)/17)
   for j in range(3):
    fx('slash'+str(j),315+609*z,719-j*65-126*z,430,944-j*80,92-26*z,pulse(8+j,15+j,17+j,26+j)*(.94-.23*j))
   for j in range(5):
    fx('ray'+str(j),437+923*z,622+(j-2)*58,852,67,1-3*j,.9*pulse(11+j,15+j,22,31+j))
  elif skill==2:
   z=ease((t-8)/25)
   fx('wake',cx,45,645+1510*z,130+202*z,0,.95*pulse(6,16,21,38))
   for j in range(3):
    fx('wind'+str(3+j),cx,121+j*153+104*z,751+1252*z,243+85*j,-6+6*j,pulse(7+j,15+j,21+j,36+j))
   for j in range(6):
    a=phase*2.4+j*pi/3
    fx('ray'+str(j),cx+(340+546*z)*cos(a),251+141*sin(a)+127*z,265,72,11*cos(a),pulse(7,13,25,35))
  elif skill==3:
   for j in range(6):
    u=ease((t-10-j*1.6)/11)
    x=303+180*j
    fx('spirit'+str(j),x,1140-908*u,471,235,-90,.88*pulse(-19+j*2,-9+j*2,22+j*1.6,30+j*1.6))
    fx('ray'+str(j),x,1190-891*u,625,126,-90,.48*pulse(-20+j*2,-9+j*2,20+j*1.6,29+j*1.6)+.52*pulse(7+j*1.6,14+j*1.6,19+j*1.6,26+j*1.6))
    fx('wind'+str(j),x,45,359,147,0,pulse(17+j*1.6,21+j*1.6,23+j*1.6,31+j*1.6))
  else:
   for j in range(7):
    a=pi*(.23+.095*j);u=ease((t-7-j*1.1)/16)
    x=cx+727*cos(a);y=502+743*sin(a)
    fx('spirit'+str(j),x*(1-u)+(980+59*j)*u,y*(1-u)+(249+52*j)*u,421,222,-34+6*j,pulse(-24+j*2,-13+j*2,22+j,31+j)*.84)
    fx('ray'+str(j),x*(1-u)+(980+59*j)*u,y*(1-u)+(249+52*j)*u,510,133,-34+6*j,.48*pulse(-24+j*2,-13+j*2,22+j,31+j)+.52*pulse(6+j,14+j,21+j,29+j))
  if skill!=2:
   fx('wake',cx,40,820+921*ease((t-9)/23),201,0,.73*pulse(9,17,20,32))
# Animate the entire first-round telegraph up to the contact frame.
contacts=[16,19,21,16]
(out/'timing.json').write_text(json.dumps(dict(releaseSeconds=.84,**{'skill'+str(j+1):t/50 for j,t in enumerate(contacts)})))
for j,t in enumerate(contacts,1):
 k=f'S{j}_Gong';frames=60-t
 for group in r['animations'][k].values():
  for channels in group.values():
   for values in channels.values():
    for v in values:v['time']=round(v['time']*frames/30,7)
 qa[k]['duration']=frames/50
(out/'rig.json').write_text(json.dumps(r,allow_nan=False))
(out/'rig.atlas.txt').write_text(atlas)
for k in qa:shutil.rmtree(out/k,ignore_errors=True)
render(out,out,qa,ss=2,camera=.184)
