from standard import *
from math import *
import copy, wave4_fx
D=ROOT.parent/'workspace/autorig';src=D/'lam-v6/42';out=D/'lam-v6-full/42'
for fn in ['rig.png','casts.png']:shutil.copyfile(src/fn,out/fn)
r=read(src/'rig.json');qa=read(D/'batch4-v4/42/qa.json');qa.update(read(src/'qa.json'))
r['skeleton']['hash']='lam6combat'
skin=r['skins'][0]['attachments'];bones=r['bones'];slots=r['slots'];B={b['name']:b for b in bones}
atlas=(src/'rig.atlas.txt').read_text()
def page(name,w,h,region):
 return f'\n{name}.png\nsize:{w},{h}\nfilter:Linear,Linear\npma:false\n{region}\nbounds:0,0,{w},{h}\n'
atlas+=page('closed',1254,1254,'sleep')+page('jian',2172,724,'steel')
skin['face']['sleep']=dict(copy.deepcopy(skin['face']['face']),path='sleep')
def quad(path,x,y,w,h):
 return dict(type='mesh',path=path,width=w,height=h,uvs=[0,0,1,0,1,1,0,1],vertices=[x,y,x+w,y,x+w,y-h,x,y-h],triangles=[0,1,2,2,3,0],hull=4)
skin['sword']['sword']=quad('steel',-66,150,579,306)
B['tassel'].update(x=-63,y=0)
names=lambda:[s['name'] for s in slots]
for n in ['sword','tassel']:
 a=slots.pop(names().index(n));slots.insert(names().index('armFar'),a)
for key in ['Idle','Move']:
 t=r['animations'][key]['bones']
 for j,k in enumerate(t['blade']['rotate']):
  k['value']-=23
  t['tassel']['rotate'][j]['value']+=23
fxs=wave4_fx.catalog[2].split()
for n in fxs:
 bones.append(dict(name=n,parent='root'))
 slots.insert(0,dict(name='fx_'+n,bone=n,attachment=n,color='ffffff00'))
 skin['fx_'+n]={n:quad(n,-128,128,256,256)}
 Image.fromarray(wave4_fx.draw(n,(84,209,255))).save(out/(n+'.png'))
 atlas+=page(n,256,256,n)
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
A=[-65,438,9,0,-32,74,7,43,22,0,0]
C=[-45,425,5,-6,-27,10,-32,36,40,0,0]
E=[-25,420,-7,-8,32,48,54,-42,4,0,0]
P={
'Attack_1':[(0,I),(10,[-32,478,7,3,67,32,68,-16,15,28,31]),(13,[8,468,0,0,80,12,42,-21,9,81,24]),(17,[76,442,-16,-9,61,8,-12,-48,0,128,0]),(21,[92,426,-21,-14,36,4,-29,-51,-4,128,0]),(25,[66,453,-10,-7,24,10,-25,-22,4,96,18]),(32,I)],
'Attack_2':[(0,I),(11,[-56,458,9,1,-37,61,-5,23,25,0,0]),(16,[-29,445,6,1,-23,69,2,43,17,20,22]),(21,[143,430,-20,-3,89,-1,3,-59,0,189,0]),(24,[147,431,-19,-4,89,-1,2,-58,0,189,0]),(30,[42,463,-4,-1,26,37,-7,-24,8,116,41]),(38,I)],
'S1_Gong':[(0,I),(14,[-29,470,5,4,-17,43,44,26,27,0,0]),(30,A)],
'S1_Tung':[(0,A),(6,[-79,423,11,1,-41,76,6,52,25,0,0]),(15,[197,404,-24,-6,95,-6,1,-74,3,274,0]),(19,[208,408,-23,-8,93,-4,0,-68,1,274,0]),(27,[86,447,-9,-4,54,6,-16,-38,5,170,44]),(36,I)],
'S2_Gong':[(0,I),(14,[-22,471,-6,-6,17,22,-20,11,19,0,0]),(30,C)],
'S2_Tung':[(0,C),(9,[25,408,-16,-12,25,19,-26,20,10,80,29]),(14,[76,430,-13,-5,59,15,-14,-42,5,158,0]),(18,[94,466,-5,5,84,10,24,-64,-8,158,0]),(23,[64,484,6,10,83,20,73,-56,5,158,0]),(29,[21,485,3,4,48,26,36,-20,6,61,35]),(36,I)],
'S3_Gong':[(0,I),(13,[-10,463,5,5,19,28,15,17,34,0,0]),(30,E)],
'S3_Tung':[(0,E),(7,[-20,468,1,4,55,34,67,-56,3,0,0]),(12,[6,550,5,11,84,26,79,-65,0,46,85]),(16,[36,591,4,12,91,22,79,-74,2,83,124]),(21,[60,522,-9,3,81,19,37,-61,0,121,60]),(25,[63,405,-18,-12,53,12,-17,-53,-2,121,0]),(30,[23,460,-6,-4,34,8,-14,-26,-3,59,23]),(36,I)],
'Die':[(0,I),(9,[-63,482,14,8,21,19,-16,-25,9,0,0]),(22,[-45,379,1,-18,4,3,-22,-5,13,0,0]),(37,[-38,247,-14,-31,18,13,-18,18,18,0,0]),(44,[-38,258,-16,-34,23,9,-12,23,22,0,0]),(54,[-41,232,-29,-38,33,21,-8,36,19,0,0]),(68,[-70,154,-68,-82,55,20,0,52,39,0,0]),(73,[-71,166,-65,-79,50,27,0,51,38,0,0]),(86,[-73,147,-68,-83,55,25,0,53,39,0,0]),(100,[-73,147,-68,-83,55,25,0,53,39,0,0])]}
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
  if not dead:
   j,peak={'Attack_1':(0,16),'Attack_2':(1,21),'S1':(2,15),'S2':(3,18),'S3':(4,16)}[key[:2] if key.startswith('S') else key]
   name=fxs[j];gong=key.endswith('Gong');z=ease((f-peak+5)/14)
   power=0 if gong else ease((f-peak+6)/6)*(1-ease((f-peak-2)/(12 if j>=2 else 6)))
   px,py,w,h,rot=[(256,564,1030,950,22-57*z),(419,592,910,540,-27),(562+305*z,528,840,630,0),(250+360*z,488+200*z,1070,1070,0),(143+245*z,518,1140,1250,0)][j]
   put(name,(px,py),'translate');put(name,rot);put(name,((.75+.25*z)*w/256,h/256),'scale')
   st.setdefault('fx_'+name,dict(alpha=[]))['alpha'].append(dict(time=f/50,value=power*.92))
 if dead:st['face']=dict(attachment=[dict(time=0,name='face'),dict(time=.32,name='sleep')])
 r['animations'][key]=dict(bones=tr,slots=st)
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
(out/'rig.json').write_text(json.dumps(r));(out/'rig.atlas.txt').write_text(atlas);(out/'qa.json').write_text('{}')
only=set(sys.argv[1:]) or set(qa)
for k in only:
 if (out/k).exists():shutil.rmtree(out/k)
with tempfile.TemporaryDirectory() as tmp:
 render(out,Path(tmp),qa,ss=2,camera=.184,only=only)
 shutil.copyfile(Path(tmp)/'world.json',out.parent/'world.json')
