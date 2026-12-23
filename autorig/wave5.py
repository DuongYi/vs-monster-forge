from standard import *
from math import *
from PIL import ImageDraw
D=ROOT.parent/'workspace/autorig/batch5'
def rot(x,y,a):
 c,s=cos(radians(a)),sin(radians(a));return complex(x*c-y*s,x*s+y*c)
def E(t):
 t=min(1,max(0,t));return t*t*(3-2*t)
def run(n):
 out=D/str(n);out.mkdir(exist_ok=True,parents=True)
 wolf=n==67;fire=n==61
 tex=Image.new('RGBA',(2048,2048)); atlas='rig.png\nsize:2048,2048\nfilter:Linear,Linear\npma:false\n'
 tiles={}
 def tile(name,img):
  nonlocal atlas
  x,y=len(tiles)%4*510+3,len(tiles)//4*510+3
  img=img.crop(img.getchannel('A').point(lambda x:255 if x>(0 if name=="flare" else 75) else 0).getbbox());tex.paste(img,(x,y));tiles[name]=img.size
  atlas+=f'{name}\nbounds:{x},{y},{img.width},{img.height}\n'
 if not fire:
  sheet=Image.open(f'parts{n}.png').convert('RGBA')
  for i,k in enumerate('head chest coat arm fist weapon thigh shin foot'.split()):
   j=i%3;l=i//3;xs=[0,418,765 if l==1 else 833,1254]
   tile(k,sheet.crop((xs[j],l*418,xs[j+1],l*418+418)))
 else:
  src=Image.open('five61.png').convert('RGBA')
  parts=dict(tip=(178,434,277,500),tail=(174,404,288,447),core=(202,337,303,425),claw=(164,344,235,403),far=(300,338,357,387),face=(140,266,336,355),fire=(140,201,335,298))
  for k,b in parts.items():tile(k,src.crop(b))
 for k in ['flare','arc','dust']:
  im=Image.new('RGBA',(240,240));g=ImageDraw.Draw(im);color=['#ff5312','#b359ff','#ee963e'][[61,63,67].index(n)]
  if k=='arc':
   for j in range(16):g.arc((5+j,6+j,234-j,234-j),-88+j*2,88-j*2, color if j<11 else '#fff7b8',3)
  elif k=='dust':g.polygon([(20,190),(110,20),(220,104),(155,211)],color);g.polygon([(20,190),(110,20),(120,110)],'#fff6ae')
  else:
   for j in range(115,0,-1):g.ellipse((120-j,120-j,120+j,120+j),tuple(bytes.fromhex(color[1:]))+(int(255*(1-j/115)**2),))
   g.ellipse((91,91,149,149),'#fff5bf')
  tile(k,im)
 tex.save(out/'rig.png');(out/'rig.atlas.txt').write_text(atlas)
 skin={};r=dict(skeleton=dict(hash=f'm5-{n}-1',spine='4.2.40'),bones=[dict(name='root')],slots=[],skins=[dict(name='default',attachments=skin)],animations={})
 qa={}
 for action,N in dict(Idle=80,Walk=56,Attack=44,Skill=76,Die=90).items():
  qa[action]=dict(duration=N/50,loop=action in ['Idle','Walk'],mode='spine')
  anim=r['animations'][action]=dict(bones={},slots={})
  for f in range(N+1):
   init=action=='Idle' and f==0;P={'root':(0j,0)}
   def bone(k,parent,z,a=0):
    P[k]=(z,a);o,b=P[parent];u=(z-o)*rot(1,0,-b)
    if init:r['bones'].append(dict(name=k,parent=parent))
    track=anim['bones'].setdefault(k,dict(translate=[],rotate=[]))
    track['translate'].append(dict(time=f/50,x=round(u.real,4),y=round(u.imag,4)))
    track['rotate'].append(dict(time=f/50,value=round(a-b,4)))
   def slot(k,part,w,h,x=.5,y=.5,alpha=1):
    if init:
     r['slots'].append(dict(name=k,bone=k,attachment=part))
     L,T=-w*x,h*y
     skin[k]={part:dict(type='mesh',uvs=[0,0,1,0,1,1,0,1],triangles=[0,1,2,2,3,0],vertices=[L,T,L+w,T,L+w,T-h,L,T-h],hull=4,width=w,height=h)}
    anim['slots'][k]=anim['slots'].get(k,dict(alpha=[]))
    anim['slots'][k]['alpha'].append(dict(time=f/50,value=round(alpha,4)))
   def ease(a,b):return E((f-a)/(b-a))
   def pulse(a,b,c,d):return ease(a,b)-ease(c,d)
   walk=action=='Walk';die=action=='Die';skill=action=='Skill';attack=action=='Attack'
   t=tau*f/N;q=sin(t);h=sin(t*2) if walk else q
   kneel=ease(6,29) if die else 0;fall=ease(29,54) if die else 0
   hit=(42 if skill else 21) if wolf else (30 if skill else 16)
   wind=pulse(0,hit-8,hit-8,hit) if attack or skill else 0
   strike=pulse(hit-8,hit,hit+4,N) if attack or skill else 0
   if skill and n==63:strike=pulse(21,30,53,76)
   surge=strike*(1.55 if skill else 1)
   if fire:
    shrink=1-.97*ease(9,70) if die else 1
    z=complex(6*q if walk else 77*surge-24*wind,158+10*h+58*wind-9*surge-40*kneel+28*fall)
    bone('core','root',z,8*wind-10*strike)
    anim['bones']['core'].setdefault('scale',[]).append(dict(time=f/50,x=shrink,y=shrink))
    def flame(k,p,x,y,a,w,H,X,Y):
     bone(k,p,P[p][0]+complex(x,y),a);slot(k,k,w,H,X,Y,1-ease(49,71) if die else 1)
    flame('tip','core',-29,-68,12*sin(t-.9)+22*strike,87,72,.48,.15)
    flame('tail','core',-3,-37,7*q+10*strike,120,53,.65,.24)
    flame('far','core',49,10,12*h+40*strike,67,56,.15,.5)
    slot('core','core',111,98,.5,.46,1-ease(49,71) if die else 1)
    flame('claw','core',-23,7,8*h-36*strike+12*wind,76,64,.76,.43)
    flame('fire','core',-9,96,4*q,197,99,.52,.79)
    flame('face','core',-3,33,3*h-6*strike,197,97,.53,.88)
    impact=complex(199,137) if not skill else complex(130,50)
   else:
    # absolute joint targets converted to local bone transforms
    hip=complex(-23*wind+34*surge+-92*fall,121+(2*h if not die else 0)-7*wind-9*strike-56*kneel+(-1 if wolf else -10)*fall)
    if walk:hip=complex(0,119-3*cos(2*t))
    lean=9*wind-16*strike-17*kneel-61*fall+(1.5*h if not die else 0)
    bone('hip','root',hip)
    chest=hip+rot(0,5,lean);bone('body','hip',chest,lean)
    for i in [1,0]:
     sign=2*i-1;u=(f/N+.5*i)%1
     a=hip+complex(sign*16,0)
     dx=(22-88*u if u<=.5 else -22+44*E(2*u-1)) if walk else sign*17+(-56 if i==0 else -2)*kneel-(113 if i==0 else 212)*fall
     b=complex(sign*16+dx,15+(15*sin(2*pi*(u-.5))**2 if walk and u>.5 else 0)+(27 if wolf else 20)*kneel)
     diff=b-a;L=55
     knee=(a+b)/2+1j*diff/abs(diff)*sqrt(max(0,L*L-abs(diff)**2/4))
     def angle(v):return degrees(atan2(v.real,-v.imag))
     thigh,shin,foot=[k+str(i) for k in ['thigh','shin','foot']]
     bone(thigh,'hip',a,angle(knee-a));bone(shin,thigh,knee,angle(b-knee));bone(foot,shin,b,-48*kneel+(-16*sin(2*pi*(u-.5)) if walk and u>.5 else 0))
     slot(thigh,'thigh',64 if wolf else 45,79,.5,.16);slot(shin,'shin',51 if wolf else 34,72,.5,.1);slot(foot,'foot',62 if wolf else 47,34,.31,.55)
    neck=chest+rot(0,90,lean)
    bone('head','body',neck+rot(5,-8,lean),lean*.68-14*kneel-9*fall)
    bone('skirt','hip',hip+12j+16j*fall,6*sin(t-.6) if walk else 12*strike-6*wind-91*fall)
    for i in [1,0]:
     if i==0:
      slot('body','chest',128 if wolf else 100,119,.5,.91)
      slot('skirt','coat',139 if wolf else 121,85,.5,.07)
      slot('head','head',166 if wolf else 137,142,.5,.91)
     sh=chest+rot(30 if i else -32,67,lean)
     A=(12 if i else -14)+(24*q*(1 if i else -1) if walk else h*2)
     B=A+23
     W=47 if wolf else -21
     if i:A+=-48*strike+27*wind+48*kneel;B=A+30-43*fall
     if i and die:A=A*(1-fall)+116*fall;B=B*(1-fall)+85*fall
     else:
      if wolf:A+=71;B+=83;W-=8*h if walk else 2*h
      A+=(68 if wolf else -28)*wind+(4 if wolf else 78)*strike+42*kneel
      B+=(73 if wolf else 24)*wind+(-13 if wolf else 70)*strike+22*kneel
      W+=(77 if wolf else 146)*wind+(-91 if wolf else 4)*strike
      if wolf and skill:
       A+=8*wind;B+=5*wind;W-=5*wind
      if skill and not wolf:
       W+=112*pulse(30,39,40,48);B-=47*pulse(30,38,39,48)
      if die:
       A=A*(1-fall)+47*fall;B=B*(1-kneel)+59*kneel-14*fall;W=W*(1-kneel)-12*kneel+12*fall
     elbow=sh+rot(0,-53,A);hand=elbow+rot(0,-52,B)
     arm,fist='arm'+str(i),'fist'+str(i)
     bone(arm,'body',sh,A);bone(fist,arm,elbow,B)
     if not i:
      if die:hand=hand*(1-fall)+complex(53,53 if wolf else 16)*fall
      bone('grip',fist,hand,W);slot('grip','weapon',199 if wolf else 210,109 if wolf else 31,.15,.5)
      impact=hand+rot(122 if wolf else 151,0,W)
     slot(arm,'arm',68 if wolf else 49,78,.5,.24);slot(fist,'fist',55 if wolf else 36,72,.5,.11)
   for j in range(10):
    k='fx_'+str(j);u=E((f-hit)/22);a=j*137;v=0;point=impact;part='dust';size=9+j%3*3
    if j==0:
     part='flare';size=118;point=z if fire else P['grip'][0];v=.83*wind
    elif j==1:
     part='arc';size=169;a=0
     if attack or skill:
      v=pulse(hit-6,hit,hit+1,hit+10);point=complex(193,112)
      if wolf:a=-56;point=complex(146,94)
      if skill and (wolf or fire):
       a=-90;point=complex(173,43)
       if fire:point=complex(147,80)
      if skill and n==63:v+=pulse(39,47,49,58);a=38-76*ease(32,43)
    elif die and fire:
     u=E((f-j*4)/48);point=complex(56*sin(j*6.7)*u,65+139*u);v=sin(pi*u);part='flare';size=34
    elif attack or skill:
     point=(complex(172,46) if wolf else complex(193,132))+rot((92 if skill else 49)*u,0,j*39 if not wolf else j*19)
     v=sin(pi*u);part='flare' if fire else 'dust'
    if skill and j>1 and (wolf or fire):
     point=complex(167+(j-5.5)*u*54,18+sin(pi*u)*(80 if wolf else 125)*(1-.17*(j%3)))
     size=29 if wolf else 68
    bone(k,'root',point,a);slot(k,part,size,size,alpha=v)
    if skill and (wolf or fire) and j:
     anim['bones'][k]['scale']=[dict(time=i/50,x=(.54 if j==1 else 1.7),y=(2 if j==1 else 2.6)) for i in [0,N]]
 if not fire:
  ss=r['slots'];ss.insert(next(i for i,v in enumerate(ss) if v['name']=='body'),ss.pop(next(i for i,v in enumerate(ss) if v['name']=='grip')))
 (out/'rig.json').write_text(json.dumps(r,separators=(',',':')))
 for k in qa:shutil.rmtree(out/k,ignore_errors=True)
 render(out,out,qa,ss=2,camera=.79)
if __name__=='__main__':run(int(sys.argv[1]))
