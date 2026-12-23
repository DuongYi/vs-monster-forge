from standard import *
from math import *
from PIL import ImageDraw
D=ROOT.parent/'workspace/autorig/batch5-v2'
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
 for name in ['shock','flameV','ray']:
  im=Image.new('RGBA',(240,240));g=ImageDraw.Draw(im)
  for i,c in enumerate([color,'#ffa120' if fire else '#ffcb72' if wolf else '#df95ff','#fff6c7']):
   if name=='shock':g.ellipse((5+i*5,5+i*5,235-i*5,235-i*5),outline=c,width=7)
   if name=='ray':g.polygon([(4,120),(162,56+i*23),(233,120),(162,184-i*23)],c)
   if name=='flameV':
    def flame(x,y):return (120+(x-120)*(1-i*.26),225+(y-225)*(1-i*.26))
    g.polygon([flame(x,y) for x,y in [(120,234),(43,212),(18,152),(47,173),(42,80),(85,129),(144,4),(150,104),(190,71),(181,149),(226,123),(202,201)]],c)
  tile(name,im)
 tex.save(out/'rig.png');(out/'rig.atlas.txt').write_text(atlas)
 skin={};r=dict(skeleton=dict(hash=f'm5-{n}-2',spine='4.2.40'),bones=[dict(name='root')],slots=[],skins=[dict(name='default',attachments=skin)],animations={})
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
    bone('skirt','hip',hip+12j+3j*fall,6*sin(t-.6) if walk else 12*strike-6*wind-17*kneel-56*ease(33,61)*fall)
    for i in [1,0]:
     if i==0:
      slot('body','chest',128 if wolf else 100,119,.5,.91)
      slot('skirt','coat',139 if wolf else 121,85,.5,.07)
      mesh=skin['skirt']['coat']
      if init:
       uv=[];verts=[];tri=[]
       for row in range(6):
        for col in range(6):
         u,v=col/5,row/5;uv.extend([u,v]);verts.extend([(u-.5)*(139 if wolf else 121),(.07-v)*85])
         idx=6*row+col
         if row*col:tri.extend([idx-7,idx-6,idx,idx-7,idx,idx-1])
       mesh.update(uvs=uv,vertices=verts,triangles=tri,hull=0)
      if die:
       deform=anim.setdefault('attachments',{'default':{'skirt':{'coat':{'deform':[]}}}})['default']['skirt']['coat']['deform']
       offset=[];pos,ang=P['skirt'];R=rot(1,0,ang)
       for index in range(36):
        x,y=mesh['vertices'][2*index:2*index+2];u=index%6/5;v=(index//6)/5
        local=complex(x*(1-.31*fall*v),y*(1-.17*kneel+.32*fall))
        p=pos+R*local
        p+=complex(-12*v*fall,(-19*v*v+5*sin(3*pi*u)*v)*fall+9*v*pulse(38,49,50,65))
        if p.imag<20:p=complex(p.real,3+17*exp((p.imag-20)/17))
        delta=(p-pos)/R-complex(x,y);offset.extend([round(delta.real,3),round(delta.imag,3)])
       deform.append(dict(time=f/50,vertices=offset))
      slot('head','head',166 if wolf else 137,142,.5,.91)
     sh=chest+rot(30 if i else -32,67,lean)
     A=(12 if i else -14)+(24*q*(1 if i else -1) if walk else h*2)
     B=A+23
     W=47 if wolf else -21
     if i:A+=-48*strike+27*wind+48*kneel;B=A+30-43*fall
     if i and die:A=A*(1-fall)+116*fall;B=B*(1-fall)+85*fall
     if not i:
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
     if wolf and not i and (attack or skill):
      drive=pulse(hit-11,hit-1,hit+3,N-3)
      load=pulse(0,hit-13,hit-12,hit-3)
      sh=chest+rot(-32+20*drive+8*load,67+9*load-6*drive,lean)
      A=57+47*load+1*drive
      B=92+70*wind-30*strike
      W=47+84*wind-89*strike+9*pulse(hit,hit+5,hit+6,hit+14)
     elbow=sh+rot(0,-53,A);hand=elbow+rot(0,-52,B)
     arm,fist='arm'+str(i),'fist'+str(i)
     bone(arm,'body',sh,A);bone(fist,arm,elbow,B)
     if not i:
      if die:hand=hand*(1-fall)+complex(53,53 if wolf else 16)*fall
      bone('grip',fist,hand,W);slot('grip','weapon',199 if wolf else 210,109 if wolf else 31,.15,.5)
      impact=hand+rot(122 if wolf else 151,0,W)
     slot(arm,'arm',68 if wolf else 49,78,.5,.24);slot(fist,'fist',55 if wolf else 36,72,.5,.11)
   for j in range(21):
    if f==N and action in ("Idle","Walk"):
     k="fx_"+str(j);tr=anim["bones"][k]
     for seq in [*tr.values(),anim["slots"][k]["alpha"]]:seq.append(dict(seq[0],time=f/50))
     continue
    k='fx_'+str(j);a=0;v=0;point=impact;part='flare';size=22;sx=sy=1
    u=E((f-hit)/24);on=skill or attack
    origin=complex(224 if skill else 205,10) if wolf else complex(196,136)
    if j==0:
     size=115;point=z if fire else impact;v=.81*wind
    elif j==1:
     size=152;point=origin;v=pulse(hit-3,hit+1,hit+2,hit+13) if on else 0
     if wolf:sy=.46
    elif j in (2,3):
     if n==63:
      part='arc';size=222;a=(36 if j==2 else -42);point=origin+complex(12*j,0)
      start=hit+17*(j-2)
      if skill or attack and j==2:v=pulse(start-5,start,start+2,start+13)
      sx=.67+.39*ease(start-5,start+8)
     elif wolf:
      part='shock';size=212;point=complex(origin.real,11+11*(j-2));sx=.2+u*(1.57 if skill else 1.18);sy=.22*sx
      if skill or attack and j==2:v=pulse(hit-1+j,hit+3+j,hit+6+j,hit+19+j)
     else:
      part='flameV';size=122;point=z+complex(72+u*135,0);a=-86+7*(j-2);sx=.57;sy=1.35
      if attack:v=pulse(hit-4,hit,hit+3,hit+14)
      if skill:
       a=0;point=complex(154+(j-2)*68,71+u*52);sx=.78;sy=1+u
       v=pulse(hit-2,hit+3,hit+11,hit+25)
    elif j<12:
     i=j-4;phase=t+i*pi/4;delay=hit+i%4;w=E((f-delay)/24)
     if fire:
      part='flameV';size=48
      point=z+rot(101-56*wind,0,45*i+f*7);a=6*sin(phase)
      v=.72*wind
      if f>=hit and on:
       point=complex(169+26*(i-3),25+sin(pi*w)*(90+19*(i%4)));sy=2 if skill else .7;v=sin(pi*w)
     elif wolf:
      part='dust';size=21;a=i*41+w*243
      point=origin+complex((i-3.5)*w*(51 if skill else 26),sin(pi*w)*(50+24*(i%4))*(1 if skill else .61))
      if on:v=sin(pi*w)**.55
     else:
      part='ray';size=89;point=origin+rot(29+112*w,0,-75+21*i);a=-75+21*i;sy=.19
      if on:v=sin(pi*w)
    else:
     i=j-12;size=44;w=((f/N+i/9)%1);p=2*pi*i/9
     if fire:
      point=complex(107*sin(p)+14*sin(t+p),63+245*w);v=.72*sin(pi*w)
      if die:
       w=E((f-i*4)/50);point=complex(90*sin(p)*w,94+w*(148+65*cos(p)));v=sin(pi*w);sy=1.65
     elif wolf:
      part='ray';a=20+i*17;point=origin+rot(37+u*113,0,a);sy=.23;sx=1.8
      if on:v=pulse(hit,hit+3,hit+4,hit+14)
      if die:point=complex(-58+(i-4)*24,13+29*ease(47,68));part='ray';a=0;v=.21*pulse(47,53,54,71)
     else:
      point=impact+rot(66-51*wind,0,40*i+f*8);v=.81*wind
      if die:point=complex(-87+24*i,24+89*ease(48+i,82));v=.46*pulse(48+i,58+i,61+i,84)
    bone(k,'root',point,a);slot(k,part,size,size,alpha=v)
    anim['bones'][k].setdefault('scale',[]).append(dict(time=f/50,x=sx,y=sy))
 if not fire:
  ss=r['slots'];ss.insert(next(i for i,v in enumerate(ss) if v['name']=='body'),ss.pop(next(i for i,v in enumerate(ss) if v['name']=='grip')))
 (out/'rig.json').write_text(json.dumps(r,separators=(',',':')))
 for k in qa:shutil.rmtree(out/k,ignore_errors=True)
 render(out,out,qa,ss=2,camera=.79)
if __name__=='__main__':run(int(sys.argv[1]))
