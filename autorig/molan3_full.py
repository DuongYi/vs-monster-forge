from standard import *
from math import *
from PIL import ImageDraw
D=ROOT.parent/'workspace/autorig/molan-v3-full'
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
 tex.save(out/'rig.png');(out/'rig.atlas.txt').write_text(atlas)
 skin={};r=dict(skeleton=dict(hash=f'm6-{n}-3',spine='4.2.40'),bones=[dict(name='root')],slots=[],skins=[dict(name='default',attachments=skin)],animations={})
 qa={}
 for action,N in dict(Idle=110,Move=68,Attack_1=52,Attack_2=58,Skill1=88,Skill2=88,Skill3=88,Skill4=88,Die=108).items():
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
   hit=40 if skill else 24 if move==0 else 27
   wind=pulse(0,hit-11,hit-10,hit) if on else 0
   strike=pulse(hit-10,hit,hit+14 if skill else hit+4,N) if on else 0
   surge=strike
   if not fire:
    # absolute joint targets converted to local bone transforms
    hip=complex(-17*wind+30*surge-81*fall,124+1*h-8*wind-12*strike-52*kneel-(8 if wolf else 27)*fall)
    if attack or skill:
     # Set the centre of mass behind the leading knee.
     hip=complex(-12*wind+(40 if skill else 30)*strike,124+h-9*wind-(13 if skill else 10)*strike)
    if walk:hip=complex(1.6*sin(t),120-3*cos(2*t-.52))
    lean=9*wind-16*strike-17*kneel-61*fall+(0.85*h if not die else 0)
    if on:
     lean+=(-14 if wolf and move==3 else 8 if move==4 else 0)*strike
    if wolf:
     lean-=8*(1-fall)+7*strike
     hip-=complex(0,4+5*strike)
    else:
     lean+=2.8*sin(t-.55)*(1-fall)+6*wind-4*strike
     hip+=complex((4 if walk else 2)*sin(t-.3),2*sin(t-.8))*(1-fall)
    jump=0
    if on:
     # Brace, transfer weight, then catch the load.
     lift=pulse(10,29,30,40) if move==2 else 0
     jump=47*lift
     hip+=complex([0,3,-10,32,-15,-36][move]*strike, jump+[0,6,-18,-6,18,9][move]*strike)
     lean+=[0,10,-9,-5,21,38][move]*strike
    if die:
     kneel=ease(10,38);fall=ease(40,67)
     recoil=pulse(0,10,11,32)
     hip=complex(-24*recoil-27*kneel+16*fall,120-54*kneel-20*fall+4*pulse(67,70,70,76))
     lean=-8+20*recoil-14*kneel-65*fall
     h=0
    bone('hip','root',hip)
    chest=hip+rot(0,6+2*h*(not walk),lean);bone('body','hip',chest+16j*fall,lean)
    def fabric(name,part,parent,anchor,width,height,pivot,base,drag,phase,axis=0):
     # Three articulated segments. Skin across joints with linear weights.
     flatten=(.58 if name in ('outer','rear') else -.22 if wolf else .13)*fall
     chain=[name,name+'Mid',name+'Tip']
     point=anchor
     for j,key in enumerate(chain):
      lag=(1+j)*.49
      wave=(sin(t+phase-lag)*(5 if walk else 2.5)+1.3*sin(2*t+phase-lag))
      impulse=(pulse(hit-9+j*3,hit+2+j*3,hit+6+j*3,N) if on else 0)
      ang=base+wave*(1-fall)+drag*(impulse+.46*walk)*(1+j*.38)-fall*3*j
      if die:ang=ang*(1-fall)+(-1+4*j)*fall-19*pulse(42,61+j*3,64+j*3,85+j*3)
      bone(key,parent if j==0 else chain[j-1],point,ang)
      anim['bones'][key].setdefault('scale',[]).append(dict(time=f/50,x=1-flatten if j==0 else 1,y=1-.61*ease(46,84) if die and j==0 else 1))
      point+=rot((1-flatten)*axis/3,-height/3,ang)
     slot(name,part,width,height,pivot,0)
     if init:
      mesh=skin[name][part];verts=[];uv=[];tri=[]
      for row in range(10):
       v=row/9;p=min(2,3*v);lo=int(p);mix=p-lo
       for col in range(4):
        u=col/3;uv.extend([u,v]);idx=row*4+col
        if row*col:tri.extend([idx-5,idx-4,idx,idx-5,idx,idx-1])
        verts.append(2 if mix else 1)
        for j,wt in [(lo,1-mix),(lo+1,mix)]:
         if wt:verts.extend([next(ii for ii,b in enumerate(r['bones']) if b['name']==chain[j]),(u-pivot)*width-axis*j/3,height*(j/3-v),wt])
      mesh.update(vertices=verts,uvs=uv,triangles=tri,hull=0)
    if wolf:
     anchor=chest+rot(-22,92,lean)+complex(-61,37)*fall
     fabric('mantle','lining','body',anchor,195,220,.89,lean*.32-8-31*fall,-11,1,-97)
     fabric('cape','cape','body',anchor,240,215,.9,lean*.34-5-27*fall,-14,0,-124)
    else:
     anchor=chest+rot(-17,156,lean)
     fabric('hair','hair','body',anchor,109,176,.77,lean*.48+6-44*fall,-9,.1,-57)
     fabric('locks','hair','body',anchor+4j,82,153,.8,lean*.48+13-43*fall,-12,1,-41)
     fabric('rear','panel','hip',hip+8j,140,106,.63,-8-62*fall,-11,.7,-28)
    if wolf:
     pass
    for i in [1,0]:
     sign=2*i-1;u=(f/N+.5*i)%1
     base=sign*(8 if walk else 23)
     a=hip+rot(base,0,-45*fall)
     toe=0
     if walk:
      swing=max(0,2*u-1)
      stride=40 if wolf else 32
      x=base+stride*(1-4*u if u<=.5 else -cos(pi*swing))
      lift=(14 if wolf else 11)*sin(pi*swing)**2
      toe=-21*sin(2*pi*swing)*sin(pi*swing)
      b=complex(x,17+lift)
     else:
      b=complex(sign*(46 if wolf else 34)+((37 if skill else 25) if i else 0)*strike,17)
      if attack or skill:
       if i:
        release=53 if skill else hit+4
        step=ease(hit-10,hit-1)-ease(release+2,N)
        lift=sin(pi*step)**2
        toe=-8*lift*cos(pi*step)
        b=complex(46+(45 if skill else 28)*step,17+12*lift)
       else:
        # Rotate the trailing boot about its contact patch, not the ankle.
        toe=-(7 if skill else 5)*strike
        b=complex(-23,0)-rot(23,-17,toe)
      if die:
       b=complex(b.real-(18 if i else 45)*kneel-(167 if i else 111)*fall,17+21*kneel+3*fall)
       toe=-44*kneel
     b+=jump*1j
     diff=b-a;L=55
     if abs(diff)>109.9:
      a+=diff*(1-109.9/abs(diff));diff=b-a
     knee=(a+b)/2+1j*diff/abs(diff)*sqrt(max(0,L*L-abs(diff)**2/4))
     def angle(v):return degrees(atan2(v.real,-v.imag))
     if die:
      # Fold the femur forward and tuck the shin under the thigh.
      a=hip+rot(base,0,-24*fall)
      h0=angle(knee-a);h1=angle(b-knee)
      targetY=26 if wolf else 23
      bend=degrees(acos(min(1,max(-1,(a.imag-targetY)/55))))
      mix=ease(10,37)
      knee=a+rot(0,-55,h0*(1-mix)+bend*mix)
      tucked=-90-degrees(asin((38-targetY)/55))
      b=knee+rot(0,-55,h1*(1-mix)+tucked*mix)
      toe=-45*kneel
     thigh,shin,foot=[k+str(i) for k in ['thigh','shin','foot']]
     bone(thigh,'hip',a,angle(knee-a));bone(shin,thigh,knee,angle(b-knee));bone(foot,shin,b,toe)
     slot(thigh,'thigh',60 if wolf else 43,81,.5,.15);slot(shin,'shin',40,73,.5,.18)
     # The sole stays on the foot bone. Fit the upper to the shin axis.
     slot(foot,'foot',58 if wolf else 43,28,.30,11/28)
     mesh=skin[foot]['foot']
     rows=[(.21,11),(.30,8),(.40,5),(.50,1),(.61,-4),(.78,-10),(1,-17)]
     if init:
      verts=[];uv=[];tri=[]
      for row,(v,y) in enumerate(rows):
       for u in (0,1):
        verts.extend([(u-.295)*(58 if wolf else 43),y]);uv.extend([u,v])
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

    neck=chest+rot(0,91 if wolf else 96,lean)
    bone('neck','body',neck,lean)
    head=neck+rot(4,-7,lean)+fall*26j
    nod=(21 if move==5 else -12 if move==3 else -5)*strike
    bone('head','neck',head,lean*.76-13*kneel+16*fall+nod)
    bone('skirt','hip',hip+12j+3j*fall,3*sin(t-.6) if walk else 12*strike-6*wind-17*kneel-56*ease(33,61)*fall)
    for i in [1,0]:
     if i==0:
      slot('body','chest',152 if wolf else 100,119 if wolf else 125,.5,.91)
      slot('skirt','coat',169 if wolf else 150,85,.5,.07)
      mesh=skin['skirt']['coat']
      if init:
       uv=[];verts=[];tri=[]
       for row in range(6):
        for col in range(6):
         u,v=col/5,row/5;uv.extend([u,v]);verts.extend([(u-.5)*(169 if wolf else 150),(.07-v)*85])
         idx=6*row+col
         if row*col:tri.extend([idx-7,idx-6,idx,idx-7,idx,idx-1])
       mesh.update(uvs=uv,vertices=verts,triangles=tri,hull=0)
      if die:
       deform=anim['attachments']['default'].setdefault('skirt',{'coat':{'deform':[]}})['coat']['deform']
       offset=[];pos,ang=P['skirt'];R=rot(1,0,ang)
       for index in range(36):
        x,y=mesh['vertices'][2*index:2*index+2];u=index%6/5;v=(index//6)/5
        local=complex(x*(1-.31*fall*v),y*(1-.17*kneel+.32*fall))
        p=pos+R*local
        p+=complex(-12*v*fall,(-19*v*v+5*sin(3*pi*u)*v)*fall+9*v*pulse(38,49,50,65))
        if p.imag<20:p=complex(p.real,3+17*exp((p.imag-20)/17))
        delta=(p-pos)/R-complex(x,y);offset.extend([round(delta.real,3),round(delta.imag,3)])
       deform.append(dict(time=f/50,vertices=offset))
      if herb:
       fabric('outer','panel','hip',hip+12j,147,100,.60,-3-69*fall,-6,2,-22)
       fabric('tassel','tassel','hip',hip+complex(-8,4),21,65,.5,-6-60*fall,-18,1)
       slot('head','face',109,98,.53,.86)
      else:slot('head','head',175 if wolf else 169 if n==52 else 143,143,.5 if wolf else .68,.9 if wolf else .70 if n==52 else .53)
     sh=chest+rot(38 if i else -42,71,lean)+complex(-26,50 if i else 0)*fall
     A=(12 if i else -14)+(24*q*(1 if i else -1) if walk else h*2)
     B=A+23
     W=47 if wolf else -21
     if i:A+=-48*strike+27*wind+48*kneel;B=A+30-43*fall
     if i and die:A=A*(1-fall)+116*fall;B=B*(1-fall)+85*fall
     if not i:
      if wolf:A+=71;B+=83;W-=8*h if walk else 2*h
      A+=(80 if wolf else -28)*wind+(4 if wolf else 78)*strike+42*kneel
      B+=(73 if wolf else 24)*wind+(-13 if wolf else 70)*strike+22*kneel
      W+=(77 if wolf else 146)*wind+(-91 if wolf else 4)*strike
      if wolf and skill:
       A+=8*wind;B+=5*wind;W-=5*wind
      if skill and not wolf:
       W+=112*pulse(30,39,40,48);B-=47*pulse(30,38,39,48)
      if die:
       A=A*(1-fall)+47*fall;B=B*(1-kneel)+59*kneel-14*fall;W=W*(1-kneel)-12*kneel+12*fall
     # Per-weapon shoulder, elbow and grip poses, expressed in world angles.
     if not die:
      if i:
       A=18+6*h-44*strike+24*wind;B=(122 if n==52 else 49)+4*h+25*wind-42*strike
       if n==56:A+=39*strike;B+=72*strike
       if walk:A+=16*cos(t-.22);B+=14*cos(t-.42)
      else:
       A,B,W={52:(-17,10,-28),56:(32,95,0),59:(58,88,48)}[n]
       A+=h*2;B+=h*3
       if walk:A-=10*cos(t);B-=8*cos(t);W+=3*cos(t)
       poses={
        52:[(18,67,33,78,91,-12),(-33,12,3,89,95,3),(-21,39,67,83,91,1),(45,115,87,40,56,-36),(3,67,48,94,117,75),(68,124,96,46,47,-33)],
        56:[(9,75,-9,62,88,14),(32,112,5,48,66,-18),(18,76,0,65,114,15),(13,92,0,36,139,3),(52,129,11,66,83,-25),(63,132,12,32,58,-9)],
        59:[(81,116,103,49,51,-38),(8,47,74,85,97,10),(85,119,102,54,62,-46),(28,70,86,8,33,24),(12,21,4,71,76,-14),(67,126,108,42,57,-42)]}
       a0,b0,w0,a1,b1,w1=poses[n][move]
       A+=(a0-A)*wind+(a1-A)*strike
       B+=(b0-B)*wind+(b1-B)*strike
       W+=(w0-W)*wind+(w1-W)*strike
       sh+=rot(14*strike,8*wind-5*strike,lean)
       if skill and move==5:
        recoil=pulse(42,50,51,60)
        A+=32*recoil;B+=55*recoil;W+=(113 if not herb else 20)*recoil
     elif herb:W=-49*fall
     if wolf and not i:
      rest=(1-wind-strike)*(1-kneel)
      A+=(50-A)*rest;B+=(119-B)*rest
      W+=(158-W)*rest
      sh+=rot(8*rest,10*rest,lean)
     if herb and not die:
      sway=sin(t-.8)
      A+=6*sway+9*wind;B+=9*sin(t-1.5)+6*strike
      if i:A-=60+18*wind;B+=6-28*strike
      else:A+=7;B-=4
     if wolf and not i:
      W+=11*strike if move in (0,2,5) else 0
     if not i:
      A=lean+51
      B=lean+111
      W=lean+157
     if on and not i:
      # Separate lead arm motion from club acceleration.
      pre=[(84,145,132),(12,58,184),(122,154,112),(4,27,161),(18,61,182),(65,118,120)][move]
      contact=[(56,82,-36),(78,103,-5),(51,73,-48),(-39,6,168),(95,123,31),(12,58,127)][move]
      rise=pulse(0,hit-13,hit-10,hit)
      follow=pulse(hit-10,hit,hit+5,N)
      load=pulse(0,hit-12,hit-8,hit)
      drive=pulse(hit-8,hit,hit+7,N)
      if move==5:drive=pulse(hit-17,hit,hit+19,N);load=pulse(0,hit-19,hit-17,hit)
      if move==4:drive=pulse(hit-11,hit,hit+1,N);load=pulse(0,hit-14,hit-11,hit)
      A+=(pre[0]-A)*rise+(contact[0]-A)*follow
      B+=(pre[1]-B)*rise+(contact[1]-B)*follow
      W+=(pre[2]-W)*load+(contact[2]-W)*drive
      W+=(-16 if move==1 else 22 if move==4 else 0)*pulse(hit,hit+6,hit+7,hit+18)
     if move==4 and not i and on:
      # Cut upward from a low guard after the shoulder wind-up.
      dip=pulse(hit-18,hit-6,hit-5,hit)
      W=W*(1-dip)-18*dip
      A+=(34-A)*dip;B+=(53-B)*dip
     if die:
      drop=ease(7,29)
      A+=(9-A)*drop+(61 if i else 29)*fall
      B+=(19-B)*drop+(73 if i else 59)*fall
      if not i:W+=(174-W)*drop
     elbow=sh+rot(0,-53,A)
     wrist=elbow+rot(0,-37,B)
     palm=B if i else B+max(-23,min(23,(W+54-B)*.4))
     if not i:palm=B
     hand=wrist+rot(0,-15,palm)
     arm,fist='arm'+str(i),'fist'+str(i)
     bone(arm,'body',sh,A);bone(fist,arm,elbow,B)
     slot(arm,'arm',80 if wolf else 49,78,.5,.24)
     slot(fist,'sleeve',63 if wolf else 36,49,.5,.16)
     palmName='palm'+str(i)
     bone(palmName,fist,hand,palm)
     if not i:
      release=ease(9,28) if die else 0
      grip=hand*(1-release)+complex(-57,25+14*pulse(28,32,32,39))*release
      if herb:grip+=complex(4+22*release,36+1.6*h+1*release)
      if W<30:W=max(W,degrees(asin(max(-1,min(1,(54-grip.imag)/265)))))
      if W>150:W=min(W,180-degrees(asin(max(-1,min(1,(54-grip.imag)/255)))))
      bone('grip',palmName,grip,W);slot('grip','weapon',255 if wolf else 76 if herb else 212,109 if wolf else 70 if herb else 39,.5 if herb else .15,.5)
      if init:
       m=skin['grip']['weapon']
       # Keep the metal head broad while extending the wrapped haft.
       m.update(vertices=[-40,59,106,59,294,59,-40,-59,106,-59,294,-59],uvs=[0,0,.375,0,1,0,0,1,.375,1,1,1],triangles=[0,1,4,4,3,0,1,2,5,5,4,1],hull=0)
      bone('hammer','grip',grip+rot(208,0,W),W)
      impact=grip if herb else grip+rot(172 if wolf else 151,0,W)
     slot(palmName,'fist',54 if wolf else 34,37 if wolf else 31,.51,.55)

   # Effects use independent bones in world space.
   for j in range(16):
    part='flare' if j==0 else 'shock' if j<4 else 'dust' if j<12 else 'ray'
    v=0;pt=0j;ang=0;sx=sy=1
    if on:
     age=f-hit
     u=E(age/22);burst=pulse(hit-1,hit+2,hit+4,hit+19)
     origin=[369+8j,364+161j,364+9j,207+122j,308+337j,34+224j][move]
     if not j:
      pt=P['hammer'][0];sx=sy=1.5;v=.72*wind+.45*burst
     elif j<4:
      z=E((age-4*(j-1))/24)
      v=sin(pi*z)*.78 if skill or j==1 else 0
      pt=origin+complex(0,6*j);sx=.3+z*(2.62 if skill else 1.8);sy=sx*.14
      if move in (1,3):pt=origin+complex(54*z+12*j,0);sx=.26;sy=.6+1.5*z;ang=-15
      if move==4:pt=origin+complex(26*z,70*z);sy=sx*.24;ang=48
      if move==5:pt=head+complex(90+136*z,0);sx=.25+z;sy=.5+2*z;ang=-10
     elif j<12:
      a=j-4;z=E((age-a%3)/23);v=sin(pi*z);sx=.09+.035*(a%3);sy=sx*1.55;ang=360*z+71*a
      pt=origin+complex((a-4)*36*z,(65+29*(a%4))*sin(pi*z))
      if move not in (0,2):pt=origin+rot(25+98*z,0,-72+19*a)
     else:
      a=j-12;ang=28+36*a if move in (0,2) else -48+32*a
      pt=origin+rot(30+68*u,0,ang);sx=.9;sy=.16;v=burst
      if move==5:pt=head+rot(120+115*u,0,ang)
    if die and j>=4 and j<12:
     z=E((f-66)/20);v=sin(pi*z);pt=complex(93+(j-8)*42*z,6+48*sin(pi*z));sx=sy=.12;ang=90*j*z
    key='fx_'+str(j)
    bone(key,'root',pt,ang);slot(key,part,100,100,alpha=v)
    anim['bones'][key].setdefault('scale',[]).append(dict(time=f/50,x=sx,y=sy))
 slots=r['slots'];g=slots.pop(next(j for j,v in enumerate(slots) if v['name']=='grip'))
 slots.insert(next(j for j,v in enumerate(slots) if v['name']=='arm0'),g)
 def segment(x,start,end):
  if isinstance(x,dict):return {a:segment(b,start,end) for a,b in x.items()}
  return [dict(frame,time=round(frame['time']-start/50,4)) for frame in x if start<=round(frame['time']*50)<=end]
 for i in range(1,5):
  name='Skill'+str(i);clip=r['animations'].pop(name);qa.pop(name)
  for suffix,start,end in [('Gong',0,28),('Tung',28,88)]:
   k=f'S{i}_{suffix}';r['animations'][k]=segment(clip,start,end);qa[k]=dict(duration=(end-start)/50,loop=False,mode='spine')
 (out/'rig.json').write_text(json.dumps(r,separators=(',',':')))
 for k in qa:shutil.rmtree(out/k,ignore_errors=True)
 render(out,out,qa,ss=2,camera=.61)
if __name__=='__main__':run(59)
