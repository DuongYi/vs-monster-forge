from PIL import ImageDraw
from standard import *
from math import *
D=ROOT.parent/'workspace/autorig/coha-v42'
out=D/'56';out.mkdir(parents=True,exist_ok=True)
src=D.parent/'coha-v4/56'
r=read(src/'rig.json');bones=r['bones'];slots=r['slots'];skin=r['skins'][0]['attachments']
r['skeleton']['hash']='coha-v42'
shutil.copyfile(src/'rig.png',out/'rig.png')
atlas=(src/'rig.atlas.txt').read_text()
old=D.parent/'coha-v3/56'
fx=Image.open(old/'rig.png').crop((0,1020,2048,2048))
# Export just spell and concealed joint regions on a second texture.
tex=Image.new('RGBA',(1024,1024));atlas+='\neffects.png\nsize:1024,1024\nfilter:Linear,Linear\npma:false\n'
for i,(name,x,y,w,h) in enumerate([('glow',1023,3,215,215),('ring',3,513,231,231),('fire',513,513,209,231),('ray',1023,513,230,129)]):
 tex.paste(fx.crop((x,y,x+w,y+h)),(i*250+3,4));atlas+=f'{name}\nbounds:{i*250+3},4,{w},{h}\n'
for i,(name,x,y,w,h) in enumerate([('pants',1533,513,185,338),('inner',513,3,318,296),('gold',1023,3,320,338)]):
 im=Image.open(old/'rig.png').crop((x,y,x+w,y+h));tex.paste(im,(i*330+3,270));atlas+=f'{name}\nbounds:{i*330+3},270,{w},{h}\n'
tex.paste(Image.open(ROOT/'coha_layers.png').crop((431,622,797,1251)).resize((198,341)),(4,670))
atlas+='backhair\nbounds:4,670,198,341\n'
tex.save(out/'effects.png');(out/'rig.atlas.txt').write_text(atlas)
def add(k,parent,part,w,h,order=None,x=.5,y=.5):
 bones.append(dict(name=k,parent=parent))
 slot=dict(name=k,bone=k,attachment=part,color='ffffff00')
 if order is None:slots.append(slot)
 else:slots.insert(next(i for i,v in enumerate(slots) if v['name']==order),slot)
 l=-x*w;u=y*h
 skin[k]={part:dict(type='mesh',uvs=[0,0,1,0,1,1,0,1],triangles=[0,1,2,2,3,0],vertices=[l,u,l+w,u,l+w,u-h,l,u-h],width=w,height=h,hull=4)}
shutil.copyfile(ROOT/'coha_repair4.png',out/'repair.png')
atlas+='\nrepair.png\nsize:1254,1254\nfilter:Linear,Linear\npma:false\n'
for k,box in dict(flat=(36,33,139,134),push=(190,17,281,135),swing=(345,30,455,137),trouser=(35,172,150,308),shin=(206,173,278,302),chest=(342,155,456,226),under=(329,224,468,313),fold=(300,373,479,450)).items():
 x,y,right,bottom=[round(v*1254/480) for v in box]
 atlas+=f'{k}\nbounds:{x},{y},{right-x},{bottom-y}\n'
(out/'rig.atlas.txt').write_text(atlas)
add('underHair','hair','backhair',147,205,'hair',.75,.14)
add('hairEnds','hairMid','backhair',111,168,'hair',.72,.24)
add('lockFill','hairMid','backhair',105,145,'hair',.58,.37)
add('shoulder','body','chest',92,81,'farArm',.68,.3)
shutil.copyfile(ROOT/'coha_rest4.png',out/'rest.png')
restatlas='\nrest.png\nsize:1774,887\nfilter:Linear,Linear\npma:false\n'
for name,box in [('shut',(24,49,190,195)),('loose',(201,125,486,197))]:
 x,y,m,n=[round(i*1774/500) for i in box]
 restatlas+=f'{name}\nbounds:{x},{y},{m-x},{n-y}\n'
add('fallenHair','root','loose',224,68,'hair',.91,.5)
add('sleep','head','shut',154,137)
for suffix in ['Near','Far']:
 add('thigh'+suffix,'hip','trouser',58,100,'bootFar',.45,.13)
 add('calf'+suffix,'thigh'+suffix,'legFabric',43,101,'bootFar',.5,.12)
 for k,x,y,w,h in [('flat',-22,1,66,57),('push',-27,4,60,74),('swing',-25,0,71,54)]:
  skin['boot'+suffix][k]=dict(type='mesh',uvs=[0,0,1,0,1,1,0,1],triangles=[0,1,2,2,3,0],vertices=[x,y,x+w,y,x+w,y-h,x,y-h],width=w,height=h,hull=0)
add('inside','hip','under',154,132,'lining',.5,.07)
add('vest','body','chest',99,97,'farArm',.5,.92)
add('fold','root','fold',197,65,'farArm')
for j in range(26):
 part='glow' if j<4 or j>=18 else 'ring' if j<7 else 'fire' if j<13 else 'ray'
 add('fx_'+str(j),'root',part,1,1)
base={b['name']:complex(b.get('x',0),b.get('y',0)) for b in bones}
pa={b['name']:b.get('parent') for b in bones}
def rot(a):return complex(cos(radians(a)),sin(radians(a)))
def ease(z):return max(0,min(1,z))**2*(3-2*max(0,min(1,z)))
def meshgrid(k):
 m=next(iter(skin[k].values()));x,y=m['vertices'][:2];uv=[];tri=[];v=[]
 for j in range(11):
  for i in range(6):
   u=i/5;w=j/10;uv.extend([u,w]);v.extend([x+u*m['width'],y-w*m['height']])
   h=j*6+i
   if i*j:tri.extend([h-7,h-6,h,h-7,h,h-1])
 m.update(uvs=uv,vertices=v,triangles=tri,hull=0)
shutil.copyfile(ROOT/'coha_under.png',out/'underlay.png')
restatlas+='''
underlay.png
size:1774,887
filter:Linear,Linear
pma:false
backPanel
bounds:50,135,825,660
legFabric
bounds:1150,84,370,740
'''
add('backPanel','hip','backPanel',198,155,'bootFar',.56,0)
pa['backPanel']='hip';base['backPanel']=0j
layers='backPanel lining rear thighFar calfFar bootFar thighNear calfNear bootNear inside ivory right left'.split()
group={a['name']:a for a in slots if a['name'] in layers}
idx=slots.index(group['backPanel'])
slots[:]=[a for a in slots if a['name'] not in group]
slots[idx:idx]=[group[k] for k in layers]
m=skin['bootNear']['bootNear']
for i in (0,4):
 m['vertices'][i]+=23
 m['uvs'][i]=23/69
idle=r['animations']['Idle']
idle.setdefault('slots',{})['lining']=dict(alpha=[dict(time=0,value=0)])
for k in ['backPanel','inside','thighNear','thighFar','calfNear','calfFar']:
 idle.setdefault('slots',{})[k]=dict(alpha=[dict(time=0,value=1)])
for suffix,x,dx in [('Near',-22,-39),('Far',22,3)]:
 for k,u,v in [('thigh',x,0),('calf',dx,-70)]:
  idle['bones'][k+suffix]=dict(translate=[dict(time=0,x=u,y=v)])
for k in ['backPanel','left','right','ivory','lining','rear','inside','sleeve','drape']:meshgrid(k)
qa={'Idle':dict(duration=2,loop=True,mode='spine')}
import copy
hairtex=Image.open(src/'rig.png').crop((4,4,237,292))
mask=Image.new('L',hairtex.size);ImageDraw.Draw(mask).polygon([(0,0),(100,0),(94,53),(114,69),(80,184),(118,205),(69,245),(56,286),(0,286)],255)
hairtex.putalpha(Image.fromarray(np.minimum(np.asarray(mask),np.asarray(hairtex)[:,:,3])))
tex.paste(hairtex,(230,664));tex.save(out/'effects.png')
# Atlas region belongs to effects.png
atlas=atlas.replace('\nrepair.png','flowHair\nbounds:230,664,233,288\n\nrepair.png')
(out/'rig.atlas.txt').write_text(atlas+restatlas)
skin['hair']['flowHair']=copy.deepcopy(skin['hair']['hair'])
def split(data,start,end):
 if isinstance(data,dict):return {k:split(v,start,end) for k,v in data.items()}
 return [dict(key,time=round(key['time']-start/50,4)) for key in data if start<=round(key['time']*50)<=end]
for action,N in dict(Move=60,Attack_1=44,Attack_2=50,Skill1=80,Skill2=84,Skill3=90,Skill4=110,Die=105).items():
 walk=action=='Move';dead=action=='Die';skill=action.startswith('Skill');active=not(walk or dead)
 idx=int(action[-1])+(2 if skill else 0) if active else 0
 hit=[0,18,23,40,43,45,57][idx]
 anim=dict(bones={},slots={},attachments={'default':{}})
 for frame in range(N+1):
  f=frame if not walk or frame<N else 0;t=f*tau/N
  T=frame/50;pos={'root':(0j,0)}
  def E(a,b):return ease((f-a)/(b-a))
  def pulse(a,b,c,d):return E(a,b)-E(c,d)
  def key(k,a=0,z=0j,world=False,alpha=None,scale=None):
   p,b=pos[pa[k]]
   u=(z-p)*rot(-b)-base[k] if world else z
   v=a-b if world else a
   pos[k]=(p+(base[k]+u)*rot(b),b+v)
   d=anim['bones'].setdefault(k,dict(rotate=[],translate=[]))
   d['rotate'].append(dict(time=T,value=round(v,4)))
   d['translate'].append(dict(time=T,x=round(u.real,4),y=round(u.imag,4)))
   if scale:d.setdefault('scale',[]).append(dict(time=T,x=scale[0],y=scale[1]))
   if alpha!=None:anim['slots'].setdefault(k,dict(alpha=[]))['alpha'].append(dict(time=T,value=round(alpha,4)))
  def warp(k,fn):
   m=skin[k][next(iter(skin[k]))];v=m['vertices'];off=[]
   for x,y in zip(v[::2],v[1::2]):
    diff=fn(complex(x,y));off.extend([round(diff.real,3),round(diff.imag,3)])
   anim['attachments']['default'].setdefault(k,{next(iter(skin[k])):{'deform':[]}})[next(iter(skin[k]))]['deform'].append(dict(time=T,vertices=off))
  wind=pulse(0,hit-12,hit-10,hit) if active else 0
  cast=pulse(hit-10,hit,hit+8,N) if active else 0
  settle=pulse(hit,hit+8,hit+11,N) if active else 0
  kneel=E(6,36) if dead else 0;fall=E(36,68) if dead else 0
  stag=pulse(0,9,10,26) if dead else 0
  hipX=-12*wind+[0,35,22,20,14,10,36][idx]*cast+1.4*sin(t)*walk-12*stag-101*fall
  hipY=-8*wind-12*cast-2*walk*cos(2*t)-101*kneel-35*fall
  bend=[0,-15,-9,-4,-12,-6,-19][idx]*cast+wind*(10 if idx!=4 else -6)+.7*walk*sin(t)-19*kneel-66*fall+11*stag
  key('hip',-12*kneel-65*fall,complex(hipX,hipY))
  hip=pos['hip'][0]
  key('body',bend-pos['hip'][1],complex(0,0))
  key('head',-.54*bend*(1-fall)-7*fall+3*stag+1.1*sin(t)*walk)
  rest=E(50,69) if dead else 0
  close=E(31,36) if dead else 0
  key('sleep',0,-6+59j,alpha=close)
  key('fallenHair',-6*(1-rest),complex(119,40+54*(1-rest)),True,rest)
  if dead:
   for slot in ('lock','head','hair'):
    anim['slots'].setdefault(slot,{}).setdefault('alpha',[]).append(dict(time=T,value=1-(rest if slot=='hair' else close)))
  key('lock',1.8*sin(t-.9)*walk+2*cast-2*wind-2*kneel)
  for i,k in enumerate(['hair','hairMid','hairEnd']):
   lag=i*3
   drag=pulse(hit-8+lag,hit+lag,hit+5+lag,N) if active else 0
   key(k,(-4-2*i+(i+1)*2.3*sin(t-i*.87))*walk+(2+i)*wind-(5+i*3)*drag+(3+i)*settle-(7+i*2)*kneel+([25,24,12][i])*fall)
  key('underHair',5-5*kneel-8*fall,-5-4j,alpha=1-rest)
  key('hairEnds',-2+3*sin(t)*walk,14-2j,alpha=1-rest)
  key('lockFill',9-5*kneel-9*fall,20-12j,alpha=1-rest)
  key('shoulder',0,-15+64j,alpha=1-fall)
  # The original idle remains untouched. The movement skin removes tiny stray islands on the hair atlas.

  for i,suf in enumerate(['Near','Far']):
   side=2*i-1;phase=(f/N+i*.5)%1;sw=max(0,(phase-.5)*2)
   stride=36*(1-4*phase if phase<=.5 else -cos(pi*sw))
   step=pulse(hit-12,hit-2,hit+8,N) if active and i else 0
   ankle=complex((-35 if not i else 51)+(stride-side*33 if walk else 31*step),base['boot'+suf].imag+16*sin(pi*sw)**2*walk+12*sin(pi*step)**2)
   toe=0
   if skill:
    # Roll the supporting boot around the ball of the foot, not the ankle.
    if not i:
     toe=-[0,0,0,10,7,5,16][idx]*pulse(hit-11,hit+1,hit+6,N-5)
     pivot=15-55j
     ankle+=pivot*(1-rot(toe))
    else:
     forward=E(hit-16,hit-2)
     recover=E(N-20,N-4)
     stridePhase=forward-recover
     toe=6*sin(tau*stridePhase)*(-1 if f<hit else 1)
     ankle=complex(51+[0,0,0,23,16,12,32][idx]*stridePhase,57+10*sin(pi*stridePhase)**2)
     pivot=complex(35 if toe<0 else -12,-56)
     ankle+=pivot*(1-rot(toe))
   if walk:
    # Match ground contact at the toe through the roll and heel through landing.
    extra=13 if .50<=phase<.66 else -2 if .78<phase<.96 else 0
    if .43<=phase<.5:
     toe=-13*ease((phase-.43)/.07)
     extra=7*ease((phase-.43)/.07)
    if .66<=phase<=.78:toe=-11+22*ease((phase-.66)/.12)
    if .96<=phase:toe=9*(1-ease((phase-.96)/.04))
    extra+=57-base['boot'+suf].imag
    ankle+=complex(0,extra)
   if dead:
    ankle=ankle*(1-kneel)+complex(-36+side*12-118*fall,49+10*i)*kneel
    toe=-68*kneel
   thigh=hip+complex(side*22,0)
   diff=ankle-thigh;knee=(ankle+thigh)*.5+1j*diff/abs(diff)*min(10,sqrt(max(0,72**2-abs(diff)**2/4)))
   if skill:
    # Keep the knee flexion continuous as the weight moves across the stance.
    knee=thigh+diff*.51+1j*diff/abs(diff)*(9+6*wind+(9 if i else -4)*cast)
   if dead:knee=knee*(1-kneel)+(hip+complex(42-38*fall,-52+33*fall))*kneel
   for k,start,end in [('thigh',thigh,knee),('calf',knee,ankle)]:
    u=end-start
    # Stretch thigh fabric locally so the child shin never inherits its scale.
    localFabric=skill and k=='thigh'
    key(k+suf,degrees(atan2(u.real,-u.imag)),start,True,1,(1,1 if localFabric else abs(u)/67))
    if localFabric:warp(k+suf,lambda z:1j*z.imag*(abs(u)/67-1))
   key('boot'+suf,toe,ankle,True)
  key('fold',0,complex(-108,34),True,E(46,56) if dead else 0)
  key('inside',0,-4j,alpha=1-fall)
  key('vest',0,-1+2j,alpha=1-fall)
  for i,k in enumerate(['lining','rear','ivory','right','left','inside','backPanel']):
   if k!='inside':key(k,alpha=0 if k=='lining' else (1-E(47,56) if dead else 1))
   def cloth(z):
    anchor,ang=pos[k];p=anchor+z*rot(ang);local=(p-hip)*rot(-ang)
    depth=ease(-local.imag/143)
    swing=(7*sin(t-.55-depth+i*.18)-9)*walk+4*wind-13*cast+5*settle
    if k=="backPanel":swing*=.65
    u=local+depth*complex(swing+side*0,1.5*walk*sin(t*2-depth)+25*kneel-22*fall)
    u=complex(u.real*(1-.55*fall),u.imag)
    pt=hip+u*rot(ang)
    if pt.imag<18:pt=complex(pt.real,3+15*exp((pt.imag-18)/15))
    return (pt-p)*rot(-ang)
   warp(k,cloth)
  key('belt');key('tassel',-5*walk*sin(t-.7)-7*cast+4*wind-10*kneel)
  key('guard',2*wind-3*cast)
  # Fold the near sleeve at the elbow, keep the shoulder seam behind the guard.
  elbow=[0,61,38,19,56,82,77][idx]*cast+[0,-16,28,-13,19,15,-22][idx]*wind+13*cos(t)*walk+28*kneel+17*fall
  key('sleeve',elbow*.34-bend*.23)
  def sleeve(z):
   u=ease((-z.imag-12)/57)
   return (z+38j)*(rot(elbow*.63*u)-1)
  warp('sleeve',sleeve)
  key('closed',elbow*.63,sleeve(base['closed']))
  # Keep the original hand-to-base registration as one articulated unit.
  reach=[0,17,31,44,18,38,52][idx]*cast+[0,-10,14,20,30,-9,36][idx]*wind
  key('farArm',reach*.6-bend*.46+3*sin(t)*walk+74*fall)
  key('drape',reach*.4+2*sin(t-.8)*walk+16*fall)
  def drape(z):
   origin,theta=pos['drape']
   d=complex(-.47*reach*ease(-z.imag/85),0)
   height=(origin+(z+d)*rot(theta)).imag
   return d+rot(-theta)*1j*max(0,6-height)
  warp('drape',drape)
  key('open',-pos['drape'][1]+(1.2*sin(t)*walk-6*cast-26*fall))
  release=E(32,60) if dead else 0
  hand,ha=pos['open'];basepot=hand+base['censer']*rot(ha)
  pot=basepot*(1-release)+complex(177,37)*release
  key('censer',ha*(1-release)-77*release,pot,True)
  for i in range(26):
   k='fx_'+str(i);p=pot+59j;alpha=0;spin=0;w=h=42
   if active:
    u=E(hit,hit+24);burst=pulse(hit-3,hit+2,hit+6,hit+20)
    if i==0:
     w=h=141;alpha=.76*wind
    elif i<4:
     w=h=105;alpha=burst*.7
     p+=complex(40+u*123,(i-2)*31+32*sin(pi*u))
    elif i<7:
     w=177+u*176;h=w*.28;spin=-4;alpha=burst*.78;p=complex(147,24+32*(i-4))
     if idx in [2,5]:p=complex(28,113+53*(i-4)+42*u);w=225+i*12
     if idx in [1,3,6]:alpha=0
    elif i<13:
     j=i-7;v=E(hit+j,hit+23+j)
     w=43;h=86;alpha=sin(pi*v)
     p=complex(116+34*j,366-302*v);spin=180
     if idx==1:p=pot+complex(44+v*138,22+7*j);spin=-83;h=49
     if idx==2:alpha=0
     if idx==4:p=complex(119+34*j,47+45*sin(pi*v));h=151
     if idx==5:p=complex(42+94*cos(j*1.047+v*4),175+65*sin(j*1.047+v*4));h=55
     if idx==6:p=pot+complex(45+153*v-16*j,55+55*sin(7*v-j*.67));spin=-88+31*cos(7*v-j*.67);w=76;h=111
    elif i<18:
     spin=(i-15)*24;w=81;h=9;alpha=burst*(1 if idx in [1,3] else .22)
     p=pot+43j+rot(spin)*(39+u*155)
    else:
     spin=45*i+f*6;alpha=.85*wind;w=h=39;p+=rot(spin)*(85-73*wind)
   if dead and i>=18:
    u=E(51+i-18,84+i-18);p=pot+complex((i-21)*15*u,32+91*u);alpha=.6*sin(pi*u)
   key(k,spin,p,True,alpha,(w,h))
  if walk:
   for side,suffix in enumerate(['Near','Far']):
    phase=(f/N+.5*side)%1
    boot='boot'+suffix
    variant='flat' if phase<.50 or phase>=.96 else 'push' if phase<.66 else 'swing' if phase>.78 else 'flat'
    a=anim['slots'].setdefault(boot,{'attachment':[]})['attachment']
    if not a or a[-1]['name']!=variant:a.append(dict(time=T,name=variant))
 def save(name,start,end):
  r['animations'][name]=split(anim,start,end);r['animations'][name]['slots'].setdefault('hair',{})['attachment']=[dict(time=0,name='flowHair')];qa[name]=dict(duration=(end-start)/50,loop=walk,mode='spine')
 if skill:
  cut=hit-12;save('S%d_Gong'%(idx-2),0,cut);save('S%d_Tung'%(idx-2),cut,N)
 else:save(action,0,N)
(out/'rig.json').write_text(json.dumps(r,separators=(',',':')))
only=set(sys.argv[1:]) or None
for k in (only or qa):shutil.rmtree(out/k,ignore_errors=True)
render(out,out,qa,ss=2,camera=.9,only=only)
