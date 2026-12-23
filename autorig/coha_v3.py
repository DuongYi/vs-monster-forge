from standard import *
from math import *
from PIL import ImageDraw
D=ROOT.parent/'workspace/autorig/coha-v3'
def rot(x,y,a):
 c,s=cos(radians(a)),sin(radians(a));return complex(x*c-y*s,x*s+y*c)
def E(t):
 t=min(1,max(0,t));return t*t*(3-2*t)
def run(n):
 out=D/str(n);out.mkdir(exist_ok=True,parents=True)
 wolf=n==59;herb=n==56;fire=False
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
   j=i%3;l=i//3;xs=[0,418,(770 if wolf else 790) if l==1 else (783 if n==52 and l==0 else 830),1254]
   img=sheet.crop((xs[j],l*418,xs[j+1],l*418+418))
   if k in ('chest','coat','arm','fist','head','weapon','thigh','foot','shin'):
    mask=np.array(img)[:,:,3]
    count,labels,stats,_=cv2.connectedComponentsWithStats((mask>75).astype('uint8'))
    x,y,w,h,_=stats[1+np.argmax(stats[1:,4])]
    img=img.crop((x,y,x+w,y+h))
   if k=='fist':
    img=img.crop(img.getchannel('A').point(lambda a:255 if a>75 else 0).getbbox())
    tile('sleeve',img.crop((0,0,img.width,int(img.height*(.77 if n==52 else .65)))))
    img=img.crop((0,int(img.height*(.71 if n==52 else .55)),img.width,img.height))
   tile(k,img)
 if wolf:
  flag=Image.open('flag_source59.png').convert('RGBA')
  stencil=Image.new('L',flag.size)
  ImageDraw.Draw(stencil).polygon([(int(x*500/360),int(y*500/360)) for x,y in [(42,70),(119,70),(126,121),(92,152),(73,151),(43,181)]],255)
  flag.putalpha(Image.fromarray(np.minimum(np.asarray(stencil),np.asarray(flag)[:,:,3])))
  tile('banner',flag)
 for k in (['flare','arc','dust'] if wolf else ['flare','arc']):
  im=Image.new('RGBA',(240,240));g=ImageDraw.Draw(im);color=['#50e5fd','#ffaa23','#ed5835'][[52,56,59].index(n)]
  if k=='arc':
   for j in range(16):g.arc((5+j,6+j,234-j,234-j),-88+j*2,88-j*2, color if j<11 else '#fff7b8',3)
  elif k=='dust':g.polygon([(20,190),(110,20),(220,104),(155,211)],color);g.polygon([(20,190),(110,20),(120,110)],'#fff6ae')
  else:
   for j in range(115,0,-1):g.ellipse((120-j,120-j,120+j,120+j),tuple(bytes.fromhex(color[1:]))+(int(255*(1-j/115)**2),))
   g.ellipse((110,110,130,130),'#fff5bf')
  tile(k,im)
 for name in (['shock','ray'] if wolf else ['shock','flameV','ray']):
  im=Image.new('RGBA',(240,240));g=ImageDraw.Draw(im)
  for i,c in enumerate([color,'#ffa120' if fire else '#ffcb72' if wolf else '#df95ff','#fff6c7']):
   if name=='shock':g.ellipse((5+i*5,5+i*5,235-i*5,235-i*5),outline=c,width=7)
   if name=='ray':g.polygon([(4,120),(162,56+i*23),(233,120),(162,184-i*23)],c)
   if name=='flameV':
    def flame(x,y):return (120+(x-120)*(1-i*.26),225+(y-225)*(1-i*.26))
    g.polygon([flame(x,y) for x,y in [(120,234),(43,212),(18,152),(47,173),(42,80),(85,129),(144,4),(150,104),(190,71),(181,149),(226,123),(202,201)]],c)
  tile(name,im)
 cloth=Image.open('sixcloth.png').convert('RGBA')
 atlas+='\ncloth.png\nsize:1254,1254\nfilter:Linear,Linear\npma:false\n'
 regions={'face':(12,44,142,166),'hair':(144,12,280,214),'panel':(282,42,440,194),'tassel':(28,257,88,407),'cape':(103,226,274,438),'lining':(275,231,438,439)}
 for key,box in regions.items():
  if wolf!=(key in ('cape','lining')):continue
  x,y,rgt,btm=[int(i*1254/440) for i in box]
  atlas+=f'{key}\nbounds:{x},{y},{rgt-x},{btm-y}\n'
 cloth.save(out/'cloth.png')
 shutil.copyfile(ROOT/'coha_layers.png',out/'silk.png')
 atlas+='\nsilk.png\nsize:1254,1254\nfilter:Linear,Linear\npma:false\n'
 for key,box in dict(left=(12,24,140,200),right=(186,20,300,200),ivory=(330,30,462,203),belt=(16,323,153,383),mane=(165,238,305,479),wisp=(348,240,457,455)).items():
  x,y,rgt,btm=[round(i*1254/480) for i in box]
  atlas+=f'{key}\nbounds:{x},{y},{rgt-x},{btm-y}\n'
 shutil.copyfile(ROOT/'coha_hands.png',out/'hands.png')
 atlas+='\nhands.png\nsize:1254,1254\nfilter:Linear,Linear\npma:false\n'
 for key,box in dict(closed=(76,64,148,151),cup=(254,78,366,137),bell=(56,231,159,397),drape=(242,229,379,406)).items():
  x,y,rgt,btm=[round(i*1254/420) for i in box]
  atlas+=f'{key}\nbounds:{x},{y},{rgt-x},{btm-y}\n'
 tex.save(out/'rig.png');(out/'rig.atlas.txt').write_text(atlas)
 skin={};r=dict(skeleton=dict(hash=f'coha-3',spine='4.2.40'),bones=[dict(name='root')],slots=[],skins=[dict(name='default',attachments=skin)],animations={})
 qa={}
 for action,N in dict(Idle=80,Move=62 if wolf else 56,Attack_1=44,Attack_2=48,Skill1=80,Skill2=80,Skill3=80,Skill4=80,Die=90).items():
  qa[action]=dict(duration=N/50,loop=action in ['Idle','Move'],mode='spine')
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
   walk=action=='Move';die=action=='Die';skill=action.startswith('Skill');attack=action.startswith('Attack');on=attack or skill
   move=int(action[-1])+1 if skill else int(action[-1])-1 if attack else 0
   t=tau*f/N;q=sin(t);h=sin(t*2) if walk else q
   kneel=ease(6,29) if die else 0;fall=ease(29,54) if die else 0
   hit=39 if skill else 22 if wolf else 18
   wind=pulse(0,hit-11,hit-10,hit) if on else 0
   strike=pulse(hit-10,hit,hit+14 if skill else hit+4,N) if on else 0
   surge=strike
   if not fire:
    # absolute joint targets converted to local bone transforms
    hip=complex(-17*wind+30*surge-81*fall,124+1*h-8*wind-12*strike-52*kneel-(8 if wolf else 27)*fall)
    if attack or skill:
     # Set the centre of mass behind the leading knee.
     hip=complex(-12*wind+(40 if skill else 30)*strike,124+h-9*wind-(13 if skill else 10)*strike)
    if walk:hip=complex(0,123-3.6*cos(2*t))
    lean=9*wind-16*strike-17*kneel-61*fall+(1.5*h if not die else 0)
    if on:
     lean+=(-14 if wolf and move==3 else 8 if move==4 else 0)*strike
    if wolf:
     lean-=5*(1-fall)+7*strike
     hip-=complex(0,4+5*strike)
    else:
     lean+=1.6*sin(t-.55)*(1-fall)+6*wind-4*strike
     hip+=complex((4 if walk else 2)*sin(t-.3),2*sin(t-.8))*(1-fall)
    bone('hip','root',hip)
    chest=hip+rot(0,5,lean);bone('body','hip',chest,lean)
    neck=chest+rot(0,91 if wolf else 96,lean)
    bone('neck','body',neck,lean)
    bone('head','neck',neck+rot(4 if wolf else -3,-7 if wolf else -4,lean),lean*.76-13*kneel-7*fall)
    def fabric(name,part,parent,anchor,width,height,pivot,base,drag,phase,axis=0):
     # Three articulated segments. Skin across joints with linear weights.
     hair=parent=='head'
     flatten=(.16 if hair else .54)*fall
     chain=[name,name+'Mid',name+'Tip']
     point=anchor
     for j,key in enumerate(chain):
      lag=.62*j
      if hair:
       wave=(1+j*1.85)*(sin(t+phase-lag)+.38*sin(2*t+.55*phase-lag*1.2))
       wave*=1.38 if walk else .83
      else:
       wave=(.4+.77*j)*sin(t+phase-lag)*(.65 if not walk else 1.7)
      impulse=pulse(hit-9+j*3,hit+1+j*3,hit+4+j*2,N) if on else 0
      settle=pulse(hit+4+j*2,hit+12+j*2,hit+14+j*2,N) if on else 0
      death=ease(30+3*j,54+5*j) if die else 0
      ang=base+wave*(1-fall)+drag*(impulse-.58*settle+.41*walk)*(1+j*.31)-(52 if hair else 78)*death
      bone(key,parent if j==0 else chain[j-1],point,ang)
      anim['bones'][key].setdefault('scale',[]).append(dict(time=f/50,x=1-flatten if j==0 else 1,y=1))
      point+=rot((1-flatten)*axis/3,-height/3,ang)
     slot(name,part,width,height,pivot,0)
     if init:
      mesh=skin[name][part];verts=[];uv=[];tri=[]
      for row in range(10):
       v=row/9;p=min(2,3*v);lo=int(p);mix=p-lo
       for col in range(4):
        u=col/3;uv.extend([u,v]);idx=row*4+col
        if row*col:tri.extend([idx-5,idx-4,idx,idx-5,idx,idx-1])
        spread=(1+.86*(1-v)**2) if name in ('front','near','lining','rear') else 1
        shift=(-16 if name=='near' else 13 if name=='front' else 0)*(1-v)**2
        uvx=(u-.5)*spread+.5
        verts.append(2 if mix else 1)
        for j,wt in [(lo,1-mix),(lo+1,mix)]:
         if wt:verts.extend([next(ii for ii,b in enumerate(r['bones']) if b['name']==chain[j]),(uvx-pivot)*width+shift-axis*j/3,height*(j/3-v),wt])
      mesh.update(vertices=verts,uvs=uv,triangles=tri,hull=0)
    headpos,headangle=P['head']
    anchor=headpos+rot(-19,57,headangle)
    fabric('wisp','wisp','head',anchor-3j,111,188,.82,-8,-16,1.1,-74)
    fabric('hair','mane','head',anchor,123,215,.76,3,-9,.35,-62)
    fabric('locks','hair','head',anchor-7j,108,178,.77,8,-13,1.8,-60)
    fabric('rear','left','hip',hip+rot(-6,10,-70*fall),82,98,.89,-3,-10,.47,-41)
    for i in [1,0]:
     sign=2*i-1;u=(f/N+.5*i)%1
     base=sign*(4 if walk else 19)
     a=hip+rot(base,0,-45*fall)
     toe=0
     if walk:
      swing=max(0,2*u-1)
      stride=36 if wolf else 32
      x=base+stride*(1-4*u if u<=.5 else -cos(pi*swing))
      lift=(14 if wolf else 11)*sin(pi*swing)**2
      toe=-21*sin(2*pi*swing)*sin(pi*swing)
      b=complex(x,17+lift)
     else:
      b=complex(sign*(38 if wolf else 34)+((37 if skill else 25) if i else 0)*strike,17)
      if attack or skill:
       if i:
        release=53 if skill else hit+4
        step=ease(hit-10,hit-1)-ease(release+2,N)
        lift=sin(pi*step)**2
        toe=-8*lift*cos(pi*step)
        b=complex(34+(63 if skill else 49)*step,17+12*lift)
       else:
        # Rotate the trailing boot about its contact patch, not the ankle.
        toe=-(7 if skill else 5)*strike
        b=complex(-11,0)-rot(23,-17,toe)
      if die:
       b=complex(b.real-(18 if i else 45)*kneel-(167 if i else 111)*fall,17+21*kneel+3*fall)
       toe=-44*kneel
     diff=b-a;L=55
     if abs(diff)>109.9:
      a+=diff*(1-109.9/abs(diff));diff=b-a
     knee=(a+b)/2+1j*diff/abs(diff)*sqrt(max(0,L*L-abs(diff)**2/4))
     def angle(v):return degrees(atan2(v.real,-v.imag))
     if die:
      # Fold the femur forward and tuck the shin under the thigh.
      a=hip+rot(base,0,-69*fall)
      h0=angle(knee-a);h1=angle(b-knee)
      targetY=26 if wolf else 23
      bend=degrees(acos(min(1,max(-1,(a.imag-targetY)/55))))
      mix=ease(6,24)
      knee=a+rot(0,-55,h0*(1-mix)+bend*mix)
      tucked=-90-degrees(asin((38-targetY)/55))
      b=knee+rot(0,-55,h1*(1-mix)+tucked*mix)
      toe=-45*kneel
     thigh,shin,foot=[k+str(i) for k in ['thigh','shin','foot']]
     bone(thigh,'hip',a,angle(knee-a));bone(shin,thigh,knee,angle(b-knee));bone(foot,shin,b,toe)
     slot(thigh,'thigh',60 if wolf else 43,81,.5,.15);slot(shin,'shin',34,73,.5,.18)
     # The sole stays on the foot bone. Fit the upper to the shin axis.
     slot(foot,'foot',53 if wolf else 43,28,.30,11/28)
     mesh=skin[foot]['foot']
     rows=[(.21,11),(.30,8),(.40,5),(.50,1),(.61,-4),(.78,-10),(1,-17)]
     if init:
      verts=[];uv=[];tri=[]
      for row,(v,y) in enumerate(rows):
       for u in (0,1):
        verts.extend([(u-.295)*(53 if wolf else 43),y]);uv.extend([u,v])
       m=row*2
       if m:tri.extend([m-2,m-1,m+1,m-2,m+1,m])
      mesh.update(vertices=verts,uvs=uv,triangles=tri,hull=0)
     deform=anim.setdefault('attachments',{}).setdefault('default',{}).setdefault(foot,{'foot':{'deform':[]}})['foot']['deform']
     rel=(knee-b)*rot(1,0,-toe)
     slope=max(-1.15,min(1.15,rel.real/max(1,rel.imag)))
     offset=[]
     for v,y in rows:
      shift=max(0,y)*slope
      for u in (0,1):
       offset.extend([round(shift+(u-.295)*43*.08*E((y+2)/10),4),0])
     deform.append(dict(time=f/50,vertices=offset))

    for i in [1,0]:
     if i==0:
      slot('body','chest',128 if wolf else 100,119 if wolf else 125,.5,.91)
      fold=-76*fall
      center=hip+rot(5,10,fold)
      fabric('lining','ivory','hip',center,108,97,.5,-2,-4,.5)
      fabric('front','right','hip',center+rot(5,0,fold),71,96,.13,2,-3,1.2,23)
      fabric('near','left','hip',center+rot(3,0,fold),91,98,.84,-3,-6,3.5,-33)
      bone('belt','hip',center,fold+lean*.08)
      slot('belt','belt',91,27,.5,.5)
      fabric('tassel','tassel','belt',center+rot(-9,-5,fold),15,55,.5,-6,-16,2)
      slot('head','face',109,98,.53,.86)
     sh=chest+rot(30 if i else -32,67,lean)
     arm,fist,palmName='arm'+str(i),'fist'+str(i),'palm'+str(i)
     if i:
      A=26+2*h+4*cos(t)*walk
      B=137+2*sin(t-.7)
      poses=[(14,150,58,100),(38,151,44,94),(18,148,59,126),(30,154,55,150),(47,151,68,100),(64,143,35,98)]
      pre,preB,swing,swingB=poses[move]
      A+=(pre-A)*wind+(swing-A)*strike
      B+=(preB-B)*wind+(swingB-B)*strike
      A+=9*kneel+87*fall;B-=24*kneel+18*fall
      elbow=sh+rot(0,-49,A);wrist=elbow+rot(0,-47,B)
      palm=2*h-6*strike-37*fall
      hand=wrist+rot(16,1,palm)
      bone(arm,'body',sh,A);bone(fist,arm,elbow,B)
      bone('drape',fist,wrist,.36*(B-137)+3*sin(t-.8)-69*fall)
      slot(arm,'arm',47,71,.5,.21)
      slot('drape','drape',59,82,.84,.1)
      bone(palmName,fist,hand,palm)
      release=ease(35,54) if die else 0
      grip=(hand+rot(2,32,palm))*(1-release)+complex(140,34)*release
      bone('grip',palmName,grip,palm-24*release)
      slot('grip','weapon',70,63)
      slot(palmName,'cup',44,23,.48,.5)
      impact=grip
     else:
      A=-21-12*cos(t)*walk+2*h
      B=15-12*cos(t-.25)*walk+2*q
      A+=(-25 if move!=3 else 23)*wind+[87,62,95,54,72,102][move]*strike
      B+=(24 if move!=3 else 98)*wind+[89,51,104,116,84,43][move]*strike
      A+=31*kneel+41*fall;B+=43*kneel+7*fall
      elbow=sh+rot(0,-48,A);wrist=elbow+rot(0,-42,B)
      palm=B*.84;hand=wrist+rot(0,-9,palm)
      bone(arm,'body',sh,A);bone(fist,arm,elbow,B)
      bone(palmName,fist,hand,palm)
      slot(arm,'arm',49,70,.51,.26)
      slot(fist,'bell',54,62,.54,.18)
      slot(palmName,'closed',32,35,.5,.5)
   for j in range(21):
    k='fx_'+str(j);point=0j;v=0;ang=0;size=86;part='flare';sx=sy=1
    u=E((f-hit)/23);burst=pulse(hit-3,hit+2,hit+4,hit+18) if on else 0
    center=complex(195,137) if n==52 else complex(170,114) if herb else complex(264,18)
    if j==0:
     size=144;v=.77*wind;point=impact
    elif j<4:
     part='arc' if n==52 else 'flare' if herb else 'shock'
     size=204;point=center;v=burst if j==1 else 0
     if n==52:
      ang=[-20,0,12,-75,0,-41][move];sx=.77
      if move in (1,2):sy=.28;point+=complex(u*91,12*j);v=burst*(1-.25*j)
      if move==3:point=complex(48,56+j*37);sy=.35;sx=1.63;ang=-90+180*(j%2);v=burst
      if move==4:v=0
      if move==5 and j==2:v=pulse(53,59,61,73);ang=42
     elif herb:
      point=center+complex(44*(j-2),20*j);sx=sy=.58;v=burst*.44
      if move==3:point=complex(0,164);sx=sy=1.2+.28*j;v=.37*burst
     else:
      sy=.19;sx=.38+1.23*u;point+=complex(0,11*j);v=burst/j
      if move in (1,3,4):point=complex(152+78*u,134);sx=.25;sy=.6+.16*j
      if move==5 and j==2:v=pulse(56,60,63,75)
    elif j<12:
     i=j-4
     part='ray' if n==52 else 'flameV' if herb else 'dust'
     size=102 if not wolf else 24;w=E((f-hit-1-i%4)/19)
     v=sin(pi*w) if on else 0
     if n==52:
      ang=22*i-77;point=center+rot(29+w*121,0,ang);sy=.11
      if move==4:
       ang=-90;point=complex(31+39*i,361-293*w);sx=1.8;sy=.18
     elif herb:
      ang=-85 if move in (0,4) else 0;sx=.48;sy=.86
      point=complex(125+150*w,100+15*i) if move in (0,4) else complex(50+33*i,49+118*sin(pi*w))
      if move==3:point=rot(128,0,i*45+90*w)+145j
      if move==5:sy=2.2;point=complex(18+i*39,111)
     else:
      ang=91*i+w*143;point=center+complex((i-3.5)*w*46,sin(pi*w)*(66+23*(i%4)))
      if move==3:point=complex(-i*19+80,20+40*w)
    else:
     i=j-12;size=38
     v=wind*.82;point=impact+rot(78-58*wind,0,40*i+f*6)
     if die:
      w=E((f-40-i)/30);point=complex(-110+28*i,21+w*(61 if not wolf else 21));v=.62*sin(pi*w)
     if herb and not die and not on:
      w=(f/N+i/9)%1;v=.32*sin(pi*w);point=impact+complex(13*sin(i+t),20+74*w)
    if f==N and action in ('Idle','Move'):
     for seq in [*anim['bones'][k].values(),anim['slots'][k]['alpha']]:seq.append(dict(seq[0],time=N/50))
     continue
    bone(k,'root',point,ang);slot(k,part,size,size,alpha=v)
    anim['bones'][k].setdefault('scale',[]).append(dict(time=f/50,x=sx,y=sy))
 if wolf:
  slots=r['slots'];g=slots.pop(next(j for j,v in enumerate(slots) if v['name']=='grip'))
  slots.insert(next(j for j,v in enumerate(slots) if v['name']=='head'),g)
 # Split continuous skill at an identical sampled pose.
 def segment(x,start,end):
  if isinstance(x,dict):return {a:segment(b,start,end) for a,b in x.items()}
  return [dict(frame,time=round(frame['time']-start/50,4)) for frame in x if start<=round(frame['time']*50)<=end]
 for i in range(1,5):
  name='Skill'+str(i);clip=r['animations'].pop(name);qa.pop(name)
  for suffix,start,end in [('Gong',0,28),('Tung',28,80)]:
   k=f'S{i}_{suffix}';r['animations'][k]=segment(clip,start,end);qa[k]=dict(duration=(end-start)/50,loop=False,mode='spine')
 (out/'rig.json').write_text(json.dumps(r,separators=(',',':')))
 for k in qa:shutil.rmtree(out/k,ignore_errors=True)
 render(out,out,qa,ss=2,camera=.70)
if __name__=='__main__':run(56)
