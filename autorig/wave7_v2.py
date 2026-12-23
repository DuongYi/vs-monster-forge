from standard import *
from math import *
from PIL import ImageDraw
D=ROOT.parent/'workspace/autorig/batch7-v2'
names={'Ho':'Xích Lão · Hổ','Soi':'Thanh Lão · Sói','Ung':'Hoàng Lão · Ưng'}
def rot(a):return complex(cos(radians(a)),sin(radians(a)))
def angle(d):return degrees(atan2(d.real,-d.imag))
def smooth(u):
 u=min(1,max(0,u));return u*u*(3-2*u)
def run(n):
 d=D/n;d.mkdir(exist_ok=True,parents=True)
 H=n=='Ho';S=n=='Soi';U=n=='Ung';idx=list(names).index(n)
 shutil.copyfile(ROOT/f'elder{n}.png',d/'rig.png')
 atlas='rig.png\nsize:1254,1254\nfilter:Linear,Linear\npma:false\n'
 parts='head chest belt plume upper fore palm tool side front back extra thigh shin flat push'.split()
 a=np.array(Image.open(d/'rig.png'))
 boxes={}
 for x,y,w,h,area in cv2.connectedComponentsWithStats((a[:,:,3]>85).astype('uint8'))[2][1:]:
  if area>2200:
   part=parts[int((x+w/2)//313.5)+4*int((y+h/2)//313.5)]
   boxes[part]=(x,y,w,h)
   atlas+=f'{part}\nbounds:{x},{y},{w},{h}\n'
 assert len(boxes)==16
 im=Image.new('RGBA',(1024,256));g=ImageDraw.Draw(im)
 c=['#ff5223','#56e0af','#ffbe33'][idx]
 for j,col in enumerate([c,'#ffeba2','#fffce7']):
  g.ellipse((4+j*5,4+j*5,248-j*5,248-j*5),outline=col,width=5)
  g.polygon([(262,125),(430,86+14*j),(503,125),(430,164-14*j)],col)
  g.arc((518+j*9,5,764,250),95,265,col,10-j*3)
 g.line((776,125,1013,125),'#fcd886',6);g.polygon([(973,104),(1020,125),(973,146)],'#ffffce');g.rectangle((800,200,1010,210),'#ffe3a6')
 im.save(d/'fx.png');atlas+='\nfx.png\nsize:1024,256\nfilter:Linear,Linear\npma:false\nring\nbounds:2,2,250,250\nspark\nbounds:260,83,246,84\nslash\nbounds:514,2,252,250\narrow\nbounds:774,101,248,50\nline\nbounds:801,201,208,8\n'
 from seven_uv import pack
 page,refs=pack(n,d);atlas+=page
 (d/'rig.atlas.txt').write_text(atlas)
 skin={};r=dict(skeleton=dict(hash='elder7-'+n,spine='4.2.40'),bones=[dict(name='root')],slots=[],skins=[dict(name='default',attachments=skin)],animations={})
 qa={}
 for action,N in dict(Idle=100,Move=[66,54,60][idx],Attack_1=52,Attack_2=58,Skill1=84,Skill2=84,Skill3=84,Skill4=84,Die=102).items():
  walk=action=='Move';dead=action=='Die';on=action.startswith(('Attack','Skill'));m=int(action[-1])-1+(2 if action.startswith('Skill') else 0) if on else 0
  anim=dict(bones={},slots={});hit=40 if m>=2 else 22+4*m
  for f in range(N+1):
   T=f/50;t=2*pi*f/N;P={'root':(0j,0)};init=action=='Idle' and f==0
   def E(a,b):return smooth((f-a)/(b-a))
   def pulse(a,b,c,d):return E(a,b)-E(c,d)
   def bone(k,parent,z,A=0,scale=None):
    if dead and k in ('sideFar','sideNear','tab','lining','belt'):scale=(1-.48*fall,1-.3*fall)
    if init:r['bones'].append(dict(name=k,parent=parent))
    p,b=P[parent];v=(z-p)*rot(-b);P[k]=z,A
    tr=anim['bones'].setdefault(k,dict(translate=[],rotate=[]))
    tr['translate'].append(dict(time=T,x=round(v.real,4),y=round(v.imag,4)))
    tr['rotate'].append(dict(time=T,value=round(A-b,4)))
    if scale:tr.setdefault('scale',[]).append(dict(time=T,x=scale[0],y=scale[1]))
   def slot(k,part,w,h,x=.5,y=.5,alpha=1):
    if init:
     r['slots'].append(dict(name=k,bone=k,attachment=part))
     L=-w*x;B=h*y
     skin[k]={part:dict(type='mesh',vertices=[L,B,L+w,B,L+w,B-h,L,B-h],uvs=[0,0,1,0,1,1,0,1],triangles=[0,1,2,2,3,0],width=abs(w),height=h,hull=4)}
    if alpha!=None:anim['slots'].setdefault(k,dict(alpha=[]))['alpha'].append(dict(time=T,value=alpha))
   def chain(k,part,parent,z,A,w,h,x,y,drag):
    p=z
    for j in range(3):
     key=[k,k+'Mid',k+'Tip'][j];ang=A+j*drag+2*j*sin(t-j*.5)*(1-fall)
     bone(key,[parent,k,k+'Mid'][j],p,ang)
     p+=rot(ang)*complex(-abs(w)*.13,-h/3)
    slot(k,part,w,h,x,y)
    if init:
     verts=[];uv=[];tri=[]
     for l in range(10):
      v=l/9;q=min(2,3*v);j=int(q)
      for col in range(4):
       u=col/3;uv.extend([u,v]);i=l*4+col
       if l*col:tri.extend([i-5,i-4,i,i-5,i,i-1])
       verts.append(1 if q==j else 2)
       for a1,weight in [(j,1-q+j),(j+1,q-j)]:
        if weight:verts.extend([len(r['bones'])-3+a1,(u-x)*w+abs(w)*.13*a1,(y-v+a1/3)*h,weight])
     skin[k][part].update(vertices=verts,uvs=uv,triangles=tri,hull=0)
   wind=pulse(0,hit-12,hit-9,hit) if on else 0
   strike=pulse(hit-9,hit,hit+6,N) if on else 0
   delay=pulse(hit-6,hit+4,hit+10,N) if on else 0
   knee=E(9,36) if dead else 0;fall=E(39,67) if dead else 0
   recoil=pulse(0,10,11,28) if dead else 0
   breath=sin(t)*(not dead);lift=([0,0,26,0,12,0][m] if not U else [0,10,45,0,68,32][m])*wind
   drive=[[18,32,38,4,10,23],[46,25,50,0,36,42],[5,32,10,0,36,4]][idx][m]
   hip=complex(-14*wind+drive*strike-18*recoil-24*knee+16*fall,144-2.2*cos(t*2)*walk-11*wind-13*strike+lift-65*knee-24*fall)
   bend=-5+(1.2*sin(t) if not dead else 0)+12*wind+[-16,-24,-32,15,-8,-19][m]*strike+15*recoil-18*knee-64*fall
   if U:bend+=12*strike
   bone('hip','root',hip)
   z=hip+complex(0,3+2*breath*(not walk)+17*fall);bone('chest','hip',z,bend)
   neck=z+rot(bend)*complex(5,108)+2j*fall
   bone('neck','chest',neck,bend)
   head=neck+rot(bend)*complex(-4,2)
   bone('head','neck',head,bend*.65-9*knee+(-8 if m!=3 else 13)*strike)
   drag=-4*walk-9*delay+3*wind
   if not S:
    chain('wing' if U else 'mane','plume','chest',z+rot(bend)*complex(-32,105 if U else 146),(-8 if U else -6)+drag-(32*wind+13*strike if U else 0)-45*fall,147 if U else 163,234 if U else 244,.87,.12,drag*.5)
   else:
    chain('tail','plume','hip',hip-33+30j,-19+8*sin(t)+drag-41*fall,155,165,.85,.15,drag*.45)
    chain('mane','extra','neck',neck+complex(-6,61),-4+drag-42*fall,156,178,.8,.29,drag*.55)
   if U:
    bone('quiver','chest',z+rot(bend)*complex(-43,106),bend+18);slot('quiver','extra',63,133)
   bone('lining','hip',hip,-88*fall);slot('lining','back',154,103,.5,.09)
   for i in [1,0]:
    suf=str(i);sign=2*i-1;ph=(f/N+i*.5)%1;sw=max(0,ph*2-1)
    a=hip+sign*(9 if walk else 25)
    step=pulse(hit-13,hit-2,hit+8,N) if on and i else 0
    x=sign*51+step*drive
    if walk:x=sign*8+39*(1-4*ph if ph<=.5 else -cos(pi*sw))
    b=complex(x,21+lift+17*walk*sin(pi*sw)**2+12*sin(pi*step)**2)
    toe=-13*sin(2*pi*sw)*walk-9*(not i)*strike
    variant='flat'
    if walk and .52<ph<.68:variant='push';b+=5j
    if walk and .83<ph<.98:variant='land'
    if dead:
     a=hip+sign*16*rot(-64*fall)
     b=b*(1-knee)+knee*(a+complex(-15-44*fall,39-a.imag));toe=-52*knee
    diff=b-a;L=66
    if abs(diff)>131.9 and not dead:a+=diff*(1-131.9/abs(diff));diff=b-a
    j=(a+b)*.5+1j*diff/abs(diff)*sqrt(max(0,L*L-abs(diff)**2/4))
    if dead:
     j=j*(1-knee)+knee*(a+complex(sqrt(max(0,L*L-(a.imag-28)**2)),28-a.imag))
     j=j*(1-fall)+fall*(a+complex(-60,26-a.imag))
     b=j+rot(-102)*(-66j)*knee+(b-j)*(1-knee)
    thigh,shin,foot=['%s%s'%(s,suf) for s in ('thigh','shin','foot')]
    bone(thigh,'hip',a,angle(j-a));slot(thigh,'thigh',69,94,.52,.14)
    bone(shin,thigh,j,angle(b-j));slot(shin,'shin',48 if not U else 41,91,.5,.15)
    bone(foot,shin,b,toe)
    slot(foot,'flat',69,46,.30,.54)
    if init:
     import copy
     for att in ('push','land'):
      mesh=skin[foot][att]=copy.deepcopy(skin[foot]['flat']);mesh['path']='flat' if att=='land' else 'push'
      mesh['vertices']=[-18,34,41,34,41,-26,-18,-26] if att=='push' else [-20,24,48,33,48,-12,-20,-22]
    anim['slots'][foot].setdefault('attachment',[]).append(dict(time=T,name=variant))
   for i in [1,0]:
    if not i:
     slot('chest','chest',142,62,.51,.82) if not U else slot('chest','chest',151,146,.51,.94)
     if init and not U:skin['chest']['chest']['uvs']=[0,.63,1,.63,1,1,0,1]
     for k,part,offset,w,h,A in [('sideFar','side',44,-92,100,9),('sideNear','side',-36,107,110,-9),('tab','front',19,57,111,0)]:
      chain(k,part,'hip',hip+offset*(1-.59*fall)*rot(-78*fall)+fall*6j,A*(1-fall)-86*fall+drag+walk*4*sin(t+offset),w,h,.5,.1,drag*.35)
     bone('belt','hip',hip+8j,-77*fall);slot('belt','belt',137,61 if not U else 112,.47,.36 if not U else .19)
     bone('collar','chest',z+rot(bend)*complex(-6,100 if not U else 112),bend+5+0.6*breath-2*strike)
     if not U:slot('collar','collarRef',1,1)
     if init and not U:skin['collar']['collarRef']=refs['collarRef']
     slot('head','head',158 if not U else 128,144 if not U else 125,.51,.76)
    suf=str(i);sh=z+rot(bend)*complex(39 if i else -57,87)+complex(-21,47 if i else 12)*fall
    A,B=(21,48) if i else (-21,14)
    if i and not S:A,B=38,114
    if S:A,B=(20,35) if i else (-36,5)
    elif i:A,B=10,106 if H else 91
    else:A,B=(-40 if H else -28,16 if H else 6)
    A+=breath*2+walk*(13 if not i or S else 3)*cos(t)*(1 if i else -1)
    B+=breath*3+walk*(12 if not i or S else 2)*cos(t-.4)*(1 if i else -1)
    if on:
     if U:
      A+=((43 if i else 23)*wind+(45 if i else -12)*strike)
      B+=(0 if i else 124)*wind+(-19 if i else 52)*strike
     elif H and i:
      A+=[43,16,68,36,64,9][m]*wind+[10,45,14,38,48,19][m]*strike
      B+=38*wind+[-36,-9,-64,30,12,-28][m]*strike
     else:
      strong=(not i if m%2==0 else i) or m>=3
      A+=(-24 if strong else 10)*wind+([92,45,101,38,130,75][m] if strong else 24)*strike
      B+=([125,18,90,14,33,120][m] if strong else 5)*wind+([47,79,55,121,97,27][m] if strong else -19)*strike
    if dead:
     A+=(7-A)*knee+(62 if i else -54)*fall;B+=(11-B)*knee+(80 if i else -65)*fall
    if H and i and on:
     staff=-5+2*breath+wind*[26,56,83,-6,44,61][m]-strike*[20,72,114,3,80,42][m]
     # Limit the swing by both ends of the staff in ground coordinates.
     extent=max(193*cos(radians(staff)), -172*cos(radians(staff))+36*abs(sin(radians(staff))))
     target=extent-sh.imag+49*cos(radians(A))-(complex(22,4)*rot(staff-4)).imag
     B=max(B,degrees(acos(max(-1,min(1,-target/41)))))
    elbow=sh-49j*rot(A);wrist=elbow-41j*rot(B)
    if U and not i and on:
     target=bow+rot(bowAngle)*complex(-47-89*wind,0)-36
     v=target-sh
     v=v*min(1,89/max(.01,abs(v)))
     solve=sh+v*(.5+720/max(2,2*abs(v)**2))
     joint=solve-1j*v/max(.01,abs(v))*sqrt(max(0,49**2-abs(solve-sh)**2))
     mix=pulse(0,hit-12,hit-5,hit+4)
     A+=(angle(joint-sh)-A)*mix
     B+=(angle(sh+v-joint)-B)*mix
     elbow=sh-49j*rot(A);wrist=elbow-41j*rot(B)
    bone('arm'+suf,'chest',sh,A);slot('arm'+suf,'upper',69,78,.51,.21)
    bone('fore'+suf,'arm'+suf,elbow,B);slot('fore'+suf,'fore',53,64,.5,.2)
    hand=wrist-rot(B)*17j
    bone('wrist'+suf,'fore'+suf,wrist,B)
    restB=(35 if i else 5) if S else ((106 if H else 91) if i else 16 if H else 6)
    handAngle=B-restB
    if i and not S:
     handAngle=(-5+2*breath+walk*2*cos(t)+((wind*[26,56,83,-6,44,61][m]-strike*[20,72,114,3,80,42][m]) if H else wind*4+strike*[0,-20,17,8,-30,22][m]))-4
     if dead:handAngle+=(B-restB-handAngle)*E(10,33)
    bone('hand'+suf,'wrist'+suf,wrist,handAngle)
    if i and not S:
     W=-5+2*breath+walk*2*cos(t)
     if H:W+=wind*[26,56,83,-6,44,61][m]-strike*[20,72,114,3,80,42][m]
     else:W+=wind*4+strike*[0,-20,17,8,-30,22][m]
     release=E(10,33) if dead else 0
     W+=(-86-W)*release
     hold=complex(22,4) if H else complex(25,0)
     hand=wrist+hold*rot(handAngle)
     grip=hand*(1-release)+complex(144,53+12*pulse(33,37,37,44))*release
     height=365 if H else 254
     bone('grip','hand1',grip,W)
     slot('grip','tool',109 if H else 76,height,.39 if H else .67,.47 if H else .49)
     tip=grip+rot(W)*complex(0,height*.46)
     bone('tip','grip',tip,W)
     if U:
      bow=grip;bowAngle=W
    
    key='hand'+suf;part='farRef' if i else 'nearRef'
    slot(key,part,1,1)
    if init:skin[key][part]=refs[part]
    if U and not i:
     if init:skin[key]['pinch']=dict(type='mesh',vertices=[-9,17,42,17,42,-18,-9,-18],uvs=[0,0,1,0,1,1,0,1],triangles=[0,1,2,2,3,0],width=51,height=35,hull=4)
     anim['slots'][key].setdefault('attachment',[]).append(dict(time=T,name='pinch' if on and 7<=f<hit+5 else part))
     if on and 7<=f<hit+5:anim['bones'][key]['rotate'][-1]['value']=-B
   if U:
    hold=pulse(5,hit-12,hit-5,hit-1) if on else 0
    draw=(bow+rot(bowAngle)*complex(-45,0))*(1-hold)+(wrist+36)*hold
    for l in [-1,1]:
     end=bow+rot(bowAngle)*complex(-45,l*118);k='cord'+str(l)
     bone(k,'grip',end,angle(draw-end),[1,abs(draw-end)])
     slot(k,'line',1.6,1,.5,0)
   for j in range(12):
    v=0;p=0j;W=0;w=h=1;part='ring' if j<3 else 'slash' if j<6 else 'spark'
    if U and 3<=j<6:part='arrow'
    if on:
     u=E(hit-2,hit+20);burst=pulse(hit-4,hit+1,hit+4,hit+16)
     center=complex([185,186,200,112,210,187][m],[190,146,18,234,251,121][m])
     if H and m in [1,2,4,5]:center=tip
     if H and m==3:center=head+69
     if S:center=P['hand'+str(int(m%2==1))][0]+42
     if U:center=bow+rot([0,-17,13,5,-31,24][m])*(44+126*u)
     if j<3:
      q=E(hit+4*j,hit+22+4*j);p=center+complex(55*q,7*j)
      v=sin(pi*q)*(.68 if m>=2 else .25)*(j==0 or m>=2)
      w=52+234*q;h=w*[.9,.4,.17,1,.53,.24][m]
      if m==3:p=head+complex(80+q*138,0);w*=.45
     elif j<6:
      W=[-14,29,-49,0,37,-6][m]+(j-4)*11
      w=142;h=186;p=center+complex((j-4)*16,0);v=burst*.72
      if U:
       q=E(hit-5,hit+14);W=[0,-17,13,5,-31,24][m]+(j-4)*(14 if m in [2,5] else 5)
       p=draw+rot(W)*(77+208*q);h=21;w=154
       v=pulse(0,hit-13,hit+6,hit+14)*(j==4 or m>=2)
      elif H and m in (2,3):v=0
     else:
      W=(j-6)*60+13*m+15*sin(j*3);w=22+11*(j%3);h=7;p=center+rot(W)*(16+54*u+6*(j%3));v=burst*.74
    if U and j>=6 and on:v*=.48
    if dead and j<3:
     q=E(64+j*2,83+j*2);p=complex(78,9+j*6);v=sin(pi*q)*.5;w=253*q;h=27*q
    k='fx_'+str(j);bone(k,'root',p,W,(max(.01,w),max(.01,h)));slot(k,part,1,1,alpha=v)
  def split(x,start,end):
   if isinstance(x,dict):return {k:split(v,start,end) for k,v in x.items()}
   return [dict(v,time=round(v['time']-start/50,4)) for v in x if start<=round(v['time']*50)<=end]
  clips=[(action,0,N)] if m<2 else [('S'+action[-1]+'_Gong',0,28),('S'+action[-1]+'_Tung',28,N)]
  for k,a,b in clips:
   r['animations'][k]=split(anim,a,b);qa[k]=dict(duration=(b-a)/50,loop=k in ['Idle','Move'],mode='spine')
 (d/'rig.json').write_text(json.dumps(r,separators=(',',':')))
 only=set(sys.argv[2:]) or None
 if only and not (d/'qa.json').exists():(d/'qa.json').write_text('{}')
 for k in (only or qa):shutil.rmtree(d/k,ignore_errors=True)
 render(d,d,qa,ss=2,camera=.76,only=only)
if __name__=='__main__':run(sys.argv[1])
