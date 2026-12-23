"""Story wave 4. Generate new timelines from static costume artwork."""
from standard import *
from math import sin,cos,pi,atan2,degrees,acos
from batch3_special import art
D=ROOT.parent/'workspace/autorig/batch4'
ids=[30,31,42,45,51]
def cell(name,i,j):
 im=cv2.imread(str(ROOT/('batch4_'+name+'.png')),-1)
 h,w=im.shape[:2]
 rows=[0,.35,.69,1] if name=='legs' else [0,.61,1]
 buf=im[int(h*rows[i]):int(h*rows[i+1]),int(j*w/3):int((j+1)*w/3)]
 x,y,w,h=cv2.boundingRect((buf[:,:,3]>70).astype('uint8'))
 return cv2.cvtColor(buf[y:y+h,x:x+w],cv2.COLOR_BGRA2RGBA)
def make(n):
 i=ids.index(n);hum=i<3;out=D/str(n);out.mkdir(parents=True,exist_ok=True)
 X=[216,261,255,253,214][i];Y=[341,332,341,335,391][i];floor=494
 src=next((ROOT.parents[1]/'fights-break-sphere-client/Assets/Boss/BossStory').glob(f'{n} */1.png'))
 orig=cv2.cvtColor(cv2.imread(str(src),-1),cv2.COLOR_BGRA2RGBA);im=orig.copy()
 hull={};bones=[dict(name='root')];pos={'root':(X,floor)};slots=[];skin={};page=np.zeros((2048,2048,4),np.uint8)
 atlas='rig.png\nsize:2048,2048\nfilter:Linear,Linear\npma:false\n';xx=yy=4;row=0
 def bone(k,p,x,y):
  pos[k]=(x,y);bones.append(dict(name=k,parent=p,x=x-pos[p][0],y=pos[p][1]-y))
 def add(k,img,l,t,w,h,parent=None,off=False,alt=None):
  nonlocal atlas,xx,yy,row
  name=alt or k
  if xx+w>2044:xx=4;yy+=row+6;row=0
  assert yy+h<2044
  page[yy:yy+h,xx:xx+w]=cv2.resize(img,(w,h),interpolation=cv2.INTER_AREA)
  atlas+=f'{name}\nbounds:{xx},{yy},{w},{h}\n';xx+=w+6;row=max(row,h)
  if name=='blade':
   py,px=np.where(page[yy:yy+h,xx-w-6:xx-6,3]>95)
   hull['blade']=cv2.convexHull(np.float32(np.stack([l+px,t-py],1))).reshape(-1,2).T
  if not alt:slots.append(dict(name=k,bone=parent or k,attachment=k,color='ffffff00' if off else 'ffffffff'))
  skin.setdefault(k,{})[name]=dict(type='mesh',uvs=[0,0,1,0,1,1,0,1],triangles=[0,1,2,2,3,0],vertices=[l,t,l+w,t,l+w,t-h,l,t-h],hull=4,width=w,height=h)
 def fill(j):
  im2=cv2.imread(str(ROOT/'batch4_fill.png'),-1)
  hh,ww=im2.shape[:2];a,b=divmod(j,2)
  col=int(ww*(.50 if not a else .46))
  im2=im2[hh*a//2:hh*(a+1)//2,col if b else 0:ww if b else col]
  ax,ay,w,h=cv2.boundingRect((im2[:,:,3]>90).astype('uint8'))
  return cv2.cvtColor(im2[ay:ay+h,ax:ax+w],cv2.COLOR_BGRA2RGBA)
 def cut(k,p,x,y,poly,pad=4):
  mask=cv2.fillPoly(np.zeros((500,500),np.uint8),[np.int32(poly)],1)>0
  buf=np.where(mask[:,:,None],im,0);im[mask]=0
  if not k:return
  bone(k,p,x,y)
  if n==45 and k in ('armL','armR','chest','tail'):
   if k=='chest':add(k,fill(1),-96,114,197,179)
   elif k=='tail':add(k,fill(2),-153,58,226,199)
   else:add(k,fill(0),-66 if k=='armL' else -14,34,106,88)
   return
  if pad:
   edge=cv2.dilate((buf[:,:,3]>100).astype('uint8'),np.ones((pad*2+1,)*2,np.uint8))>0
   buf[edge]=orig[edge]
  if n==30 and k=='orb':buf[:,164:]=0
  if n==31 and k=='blade':
   staff=cv2.cvtColor(cv2.imread(str(ROOT/'batch4_staff.png'),-1),cv2.COLOR_BGRA2RGBA)
   a,b,w,h=cv2.boundingRect((staff[:,:,3]>64).astype('uint8'))
   add(k,staff[b:b+h,a:a+w],-54,193,107,387);return
  if n==31 and k=='aura':
   buf[459:,173:339]=0
   buf[360:444,122:340]=0
  if n==42 and k=='coat':buf[:389,:175]=0
  if n==42 and k=='coat':
   cv2.fillPoly(buf,[np.int32([(289,364),(313,356),(390,412),(360,469),(291,435),(277,394)])],(0,0,0,0))
  if n==42 and k=='blade':buf[:354,371:]=0
  if (n==30 and k=='orb') or (n==45 and k in ('tail','chest')) or n==30 and k=='armL' or n==42 and k=='blade':
   _,labels,stats,_=cv2.connectedComponentsWithStats((buf[:,:,3]>35).astype('uint8'))
   buf[cv2.dilate(np.uint8(labels==1+stats[1:,4].argmax()),np.ones((3,3),np.uint8))==0]=0
  a,b,w,h=cv2.boundingRect(buf[:,:,3]);assert w*h,k
  add(k,buf[b:b+h,a:a+w],a-x,y-b,w,h)
 bone('hip','root',X,Y);bone('body','hip',X,Y)
 if n==30:
  cut('orb','body',132,282,[(59,225),(167,225),(176,293),(142,296),(120,291),(115,311),(72,305)],0)
  cut('head','body',217,271,[(129,91),(312,88),(280,177),(282,222),(266,253),(225,267),(176,281),(150,247)])
  cut('hair','head',260,228,[(261,222),(368,204),(349,365),(311,349),(276,300),(239,279)],2)
  cut('armL','body',184,305,[(95,269),(153,289),(172,313),(192,299),(186,352),(158,388),(127,382)])
  cut('armR','body',252,309,[(226,303),(278,288),(314,341),(306,357),(322,373),(295,394),(263,374),(244,340)])
  cut('blade','armR',298,372,[(277,359),(460,370),(458,491),(347,484),(300,401)],3)
  cut('coat','body',212,335,[(174,326),(241,324),(312,417),(268,452),(201,452),(126,440)])
 if n==31:
  cut('head','body',262,249,[(143,56),(323,53),(331,193),(316,259),(312,305),(286,268),(271,242),(248,236),(239,313),(223,241),(172,208),(145,218)])
  cut('hair','head',214,215,[(51,214),(222,194),(164,315),(122,349),(89,299)],2)
  cut('armR','body',311,291,[(294,302),(332,278),(378,264),(381,297),(365,312),(350,306),(337,374),(310,356)])
  cut('blade','armR',360,285,[(325,91),(454,85),(418,329),(373,333),(363,467),(348,457),(347,311),(323,242)],2)
  cut('armL','body',210,267,[(162,244),(211,248),(241,288),(204,371),(126,421),(87,388),(148,327),(140,283)],3)
  cut('coat','body',266,320,[(197,313),(304,317),(356,421),(337,449),(190,445),(130,453),(170,394)])
  cut('aura','root',257,469,[(11,299),(146,308),(116,410),(142,467),(341,470),(358,379),(391,318),(481,365),(473,500),(25,500)],0)
 if n==42:
  cut('head','body',289,271,[(218,156),(307,139),(406,180),(396,299),(362,315),(345,273),(294,283),(251,259),(218,244)])
  cut('hair','head',271,154,[(49,65),(329,67),(315,165),(223,212),(208,236),(50,266)],4)
  cut('armL','body',239,288,[(65,247),(223,254),(248,273),(234,333),(144,346),(78,375)])
  cut('armR','body',303,309,[(283,302),(340,312),(362,348),(363,381),(339,382),(314,349)])
  cut('blade','armR',349,362,[(334,352),(379,343),(454,456),(419,474),(344,393)])
  cut('belt','body',264,342,[(112,377),(266,322),(292,348),(198,377),(122,408)])
  cut('coat','body',265,342,[(82,422),(227,356),(273,339),(316,346),(363,422),(328,439),(269,388),(245,472),(218,455),(154,431),(81,470)])
  cut(None,None,0,0,[(35,360),(139,380),(114,427),(30,416)])
 if hum:
  # Draw sockets on the static torso beneath the rotating sleeves.
  if n==31:add('lining',fill(3),-130,100,199,213,'body')
  cut('chest','body',X,Y,[(152,238),(305,231),(319,331),(307,350),(172,349)],7)
  for m,(x,y) in enumerate([(184,305),(252,309)] if n==30 else [(210,267),(311,291)] if n==31 else [(239,288),(303,309)]):
   patch=orig[y-13:y+13,x-12:x+12].copy()
   add('socket'+str(m),patch,x-X-17,Y-y+17,34,34,'body')
  L=[51,49,57][i];sole=[18,16,17][i];height=494-sole-2*L+6
  for m in range(2):
   s=str(m);ax=X+(-1 if not m else 1)*[28,35,45][i]
   for z,k in enumerate(['leg','shin','foot']):
    name=k+s;bone(name,['hip','leg'+s,'shin'+s][z],ax,height+z*L)
    b=cell('legs',i,z);w,h=[(51,L+26),(32,L+20),(48,32)][z]
    if m:b[:,:,:3]=(b[:,:,:3]*.75).astype('uint8')
    add(name,b,(-14 if z==2 else -w//2),h-sole if z==2 else (h-L)/2,w,h)
  add('fold',cell('fold',1,i),-123,90,176,90,'root',True)
  mm=skin['head']['head'];l,t=mm['vertices'][:2]
  add('head',cell('fold',0,i),l,t,mm['width'],mm['height'],alt='closed')
 if n==45:
  for m,(x,y,r) in enumerate([(150,174,39),(379,218,37),(125,301,40)]):
   if m==1:poly=[(355,180),(422,176),(422,261),(363,266),(354,246)]
   elif m==2:poly=[(74,254),(146,255),(162,291),(147,343),(72,342)]
   else:poly=[(100,96),(178,104),(183,182),(162,217),(110,217)]
   cut('orb'+str(m),'root',x,y,poly,0)
  cut('head','body',277,247,[(158,61),(390,62),(354,216),(324,248),(261,250),(233,233),(170,231)])
  cut('armL','body',235,302,[(157,301),(205,279),(246,282),(269,313),(246,367),(165,372)])
  cut('armR','body',337,304,[(323,285),(395,270),(424,338),(352,365),(317,346)])
  cut('tail','body',264,342,[(74,345),(390,330),(405,499),(73,499)],9)
  cut('chest','body',X,Y,[(55,192),(431,190),(420,402),(76,401)],7)
 if n==51:
  # Weight a strip mesh over the contiguous coil, from anchored base to snout.
  add('coil',orig,-X,494,500,500,'root')
  rows=list(range(0,501,10));vs=[];uv=[];tris=[]
  piv=[(210,441),(250,355),(211,285),(158,222),(203,178)]
  for j,(a,b) in enumerate(piv):bone('spine'+str(j),'root',a,b)
  for j,y in enumerate(rows):
   q=float(np.interp(y,[170,225,286,351,445],[4,3,2,1,0]))
   for x in (0,500):
    ix=[k for k in range(5) if abs(q-k)<1];vs.append(len(ix))
    for k in ix:vs.extend([3+k,x-piv[k][0],piv[k][1]-y,1-abs(q-k)])
    uv.extend([x/500,y/500])
   if j:
    a=2*j;tris.extend([a-2,a-1,a,a,a-1,a+1])
  skin['coil']['coil'].update(vertices=vs,uvs=uv,triangles=tris,hull=0)
 order='aura hair tail lining leg1 shin1 foot1 leg0 shin0 foot0 armL socket0 socket1 chest fold coat belt armR blade head orb orb0 orb1 orb2'.split()
 if n==45:order.remove('armL');order.insert(order.index('armR'),'armL')
 if n==31:order.remove('blade');order.insert(order.index('armR'),'blade')
 slots.sort(key=lambda s:order.index(s['name']) if s['name'] in order else 0)
 colors=[(255,51,47),(240,15,80),(119,218,255),(255,206,93),(255,109,13)]
 fxart=art(3,colors[i])
 for k,buf in fxart.items():
  bone(k,'root',X,494);add(k,buf,-80,80,160,160,off=True)
 for m in range(9):
  k='star'+str(m);bone(k,'root',X,494);skin[k]={k:dict(skin['spark']['spark'],path='spark')}
  slots.append(dict(name=k,bone=k,attachment=k,color='ffffff00'))
 cv2.imwrite(str(out/'rig.png'),cv2.cvtColor(page,cv2.COLOR_RGBA2BGRA));(out/'rig.atlas.txt').write_text(atlas)
 poses=np.array(read(ROOT/'batch4_poses.json')[str(n)],float)
 acts={'Idle':1.6,'Move':.96,'Die':2.,'Attack_1':.64,'Attack_2':.76,**{f'S{j}_{k}':dur for j in range(1,len(poses)-1) for k,dur in [('Gong',.6),('Tung',.72)]}}
 anim={}
 for key,d in acts.items():
  tracks={};fx={};walk=key=='Move';loop=walk or key=='Idle';dead=key=='Die';gong='Gong' in key
  j=int(key[-1])-1 if key.startswith('Attack') else int(key[1])+1 if key.startswith('S') else -1
  count=round(d*50)
  for f in range(count+1):
   t=f/count;sec=round(t*d,6);phase=t*2*pi;q=sin(phase)
   def ease(a,b):
    z=min(1,max(0,(t-a)/(b-a)));return z*z*(3-2*z)
   rot={};tr={};sc={};alpha={}
   x=y=lean=head=a=b=c=h=w=0
   if j>=0:
    hit=[.46,.52,.39,.48,.43,.55][j]
    if gong:w=ease(0,.76)+.02*q
    else:
     w=(ease(0,.23) if j<2 else 1)-ease(.23 if j<2 else .04,hit)
     h=ease(.23 if j<2 else .04,hit)-ease(hit+.09,1)
    x,y,lean,head,a,b,c=poses[j,0]*w+poses[j,1]*h
    if hum:
     a*=.54;b*=.72
     if n==30:
      a=-22*w+[12,96,28,7,-38][j]*h
      b=[72,8,4,57,25][j]*w+[12,28,77,59,19][j]*h
      c=[21,16,0,8,24][j]*w+[-53,0,-2,12,-27][j]*h
     if n==31:
      b=18*w+[8,38,31,50,15][j]*h;c=-b-lean+[18,1,-56,-32,0][j]*h
     if n==42:
      b=[96,-19,-15,117,68][j]*w+[18,117,81,14,107][j]*h
      c=[-14,9,2,20,-24][j]*w+[-31,23,-6,-17,25][j]*h
    if n==45:
     for m,k in enumerate(['armL','armR']):
      drive=[m,1-m,1,1-m,1][j]
      tr[k]=(-17*w+drive*[110,149,32,172,77][j]*h,drive*([5,4,83,0,20][j]*w+[38,8,-72,53,45][j]*h))
      sc[k]=1+.15*drive*h
     a*=.24;b*=.25
    if n==45 and j==1:tr['armL']=(83*h,9*h)
    travel=0 if gong else ease(hit-.12,.93)
    pulse=0 if gong else ease(hit-.15,hit+.04)-ease(hit+.11,.94)
    k=[['claw','wave','sword','seal','wave'],['wave','claw','sword','wave','seal'],['claw','wave','sword','claw','seal'],['wave','burst','burst','wave','claw'],['claw','wave','burst','sword','claw','seal']][i][j]
    px,py=[(123,150),(108,145),(115,167),(120,188),(99,274)][i]
    if k=='seal':px=10;py=180
    if k=='burst':py=6;px=48
    tr[k]=(px+(0 if k in ('seal','burst') else 129*travel),py)
    rot[k]=160*travel if k=='seal' else (-33+62*travel if k=='claw' else 0)
    sc[k]=.46+travel*(2.1 if k in ('seal','burst') else .92)
    alpha[k]=(.17*w if j>1 else 0)+pulse*.94
   if loop:
    y=(-5-3*cos(2*phase-.3) if walk else 1.8*q) if hum else (11 if walk else 6)*q
    lean=(-5 if walk else 0)+.7*q;head=-.6*q
    a=cos(phase)*(12 if walk else 2);b=-a*.65;c=-b*.72-lean*.5
   if dead:
    start=[.12,.2,.08,.12,.12][i];down=ease(start,start+.23);fall=ease(start+.32,start+.61)
    recoil=ease(0,.075)-ease(.075,.19)
    x=-12*recoil+[-15,-34,6,0,0][i]*down
    if hum:
     y=-(494-Y-74)*down-22*fall
     lean=11*recoil-[13,20,24][i]*down-[71,60,55][i]*fall;head=-8*down+4*fall
     a=38*down+44*fall;b=14*down+21*fall
     fx['head']=dict(attachment=[dict(time=.26,name='closed')])
     fold=ease(start+.10,start+.21)
     for k in ('leg0','leg1','foot0','foot1','shin0','shin1','coat'):alpha[k]=1-fold
     alpha['fold']=fold;tr['fold']=(x-25*fall,0);sc['fold']=1-.22*fall
     if n==30:alpha['orb']=1-ease(.03,.38)
     if n==31:alpha['aura']=1-ease(.15,.77);alpha['lining']=1-fold
    else:
     y=-72*down-48*fall;lean=8*recoil-23*fall;head=-19*down
     for s in slots:
      k=s['name']
      if k not in fxart and not k.startswith('star'):alpha[k]=1-ease(.52 if n==45 else .24,.96)
     if n==45:
      for m,k in enumerate(['armL','armR']):
       z=ease(.11+.065*m,.44+.08*m);tr[k]=((2*m-1)*88*z,-78*z);rot[k]=(-1)**m*64*z
      sc['hip']=1-.44*fall
   if hum and not dead:y=min(y,2)
   tr['hip']=(x,y);rot.update(body=lean,head=head)
   wind=sin(phase-.57) if loop else w-h if not dead else down-fall
   if hum:
    rot.update(armL=a,armR=b,blade=c,hair=4*wind if not dead else [-80,17,101][i]*fall,coat=-lean*.25-4*wind)
    if n==30:
     angle=a*pi/180
     tr['orb']=(52-52*cos(angle)-23*sin(angle)+h*(200 if j in (1,4) else 0),-23-52*sin(angle)+23*cos(angle)+9*wind);rot['orb']=22*wind
    if n==31:sc['aura']=1+.04*wind
    if n==42:
     rot['belt']=4*wind
     if dead:alpha['belt']=1-ease(.23,.47)
    for m in range(2):
     s=str(m);p=(t+.5*m)%1;v=max(0,p*2-1)
     offset=pos['leg'+s][0]-X
     if walk:
      pivot=(-7 if not m else 7)-8
      dx=[34,29,39][i]*(1-4*p+4*v*v*(3-2*v))
      lift=14*sin(pi*v)**2;roll=-15*sin(pi*v)**2*sin(2*pi*v)
      tr['leg'+s]=(pivot-offset,0)
     else:
      dx=-.48*x;lift=roll=0
      tr['leg'+s]=(-.52*x,0)
     gap=494-height+y-sole-lift;angle=degrees(acos(np.clip(np.hypot(dx,gap)/(2*L),0,1)))
     u=degrees(atan2(dx,gap))+angle
     rot['leg'+s]=u;rot['shin'+s]=-2*angle;rot['foot'+s]=roll-u+2*angle
   elif n==45:
    if not dead:rot.update(armL=a,armR=b)
    rot['tail']=10*wind
    if dead:alpha['tail']=1-ease(.16,.67)
    for m in range(3):
     k='orb'+str(m);z=phase+m*2.094 if loop else m*2.094+wind
     tr[k]=(18*cos(z),22*sin(z)+y);rot[k]=12*sin(z)
     if dead:tr[k]=((m-1)*43*fall,(pos[k][1]-453)*ease(.16+.06*m,.51+.06*m))
   else:
    for m in range(5):
     k='spine'+str(m);z=m/4;wave=sin(phase-1.1*z) if loop else wind
     tr[k]=(z*(x+lean*(-1.75)+wave*(28 if walk else 10)),z*(y+head*.65+wave*8))
     rot[k]=z*(lean*.36+head*.34+4*wave)
     if dead:tr[k]=(z*(-54*fall),z*(-226*fall-24*down));rot[k]=-z*24*down
   for m in range(9):
    k='star'+str(m);p=m*2.4
    if dead:
     z=ease(.21+.035*m,.69+.034*m)
     tr[k]=((84+92*z)*cos(p),107+65*sin(p)+z*186);alpha[k]=sin(pi*z);sc[k]=.05+.083*sin(pi*z)
    elif j>=0:
     tr[k]=(px+(56+116*travel)*cos(p)+66*travel,py+(42+89*travel)*sin(p));sc[k]=.064+.055*h;alpha[k]=pulse
    elif n==51:
     tr[k]=(145*cos(p)+12*q,182+155*sin(p)+20*q);sc[k]=.068+.04*cos(phase+p);alpha[k]=.65+.35*sin(phase+p)
   world={'root':(np.eye(2),np.zeros(2))}
   for boneData in bones[1:]:
    k=boneData['name'];M,T=world[boneData['parent']];delta=np.array([boneData['x'],boneData['y']])
    V=T+M@(delta+tr.get(k,(0,0)))
    def R(deg):
     z=deg*pi/180;return np.array([[cos(z),-sin(z)],[sin(z),cos(z)]])
    A=M@R(rot.get(k,0))*sc.get(k,1)
    if k=='blade' and dead:
     slip=ease(.12 if n!=31 else .39,.43 if n!=31 else .76)
     target=[42,89,52][i]*slip
     rot[k]=target-lean-b;A=R(target)
     V=V*(1-slip)+np.array([[-184,-48,118][i],0])*slip
    if k in skin and (k in ('blade','coat','belt') or dead and k in ('armL','armR','head','tail','chest','hair')):
     vertices=np.array(skin[k][k]['vertices']).reshape(-1,2).T
     floorY=-(A@hull.get(k,vertices))[1].min()
     if k=='blade' and dead:V[1]=max(floorY,V[1])
     elif k!='hair':V[1]=max(floorY-4,V[1])
     tr[k]=M.T@(V-T)-delta
    world[k]=(A,V)
    for ch,data in [('rotate',{'value':rot.get(k,0)}),('translate',dict(zip(('x','y'),tr.get(k,(0,0))))),('scale',dict(x=sc.get(k,1),y=sc.get(k,1)))]:
     tracks.setdefault(k,{}).setdefault(ch,[]).append(dict(time=sec,**{name:round(float(val),5) for name,val in data.items()}))
   for k,v in alpha.items():fx.setdefault(k,{}).setdefault('alpha',[]).append(dict(time=sec,value=round(float(v),5)))
  for k in list(tracks):
   for ch,keys in list(tracks[k].items()):
    if all(v==(1 if ch=='scale' else 0) for a in keys for name,v in a.items() if name!='time'):del tracks[k][ch]
    else:tracks[k][ch]=[a for m,a in enumerate(keys) if m in (0,len(keys)-1) or any(keys[m-1][name]!=v or keys[m+1][name]!=v for name,v in a.items() if name!='time')]
   if not tracks[k]:del tracks[k]
  anim[key]=dict(bones=tracks,slots=fx)
 rig=dict(skeleton=dict(hash=f'story4-{n}',spine='4.2.43'),bones=bones,slots=slots,skins=[dict(name='default',attachments=skin)],animations=anim)
 (out/'rig.json').write_text(json.dumps(rig,separators=(',',':')))
 only=set(sys.argv[2:]) or None
 if only and not (out/'qa.json').exists():(out/'qa.json').write_text('{}')
 for key in only or acts:
  if (out/key).exists():shutil.rmtree(out/key)
 with tempfile.TemporaryDirectory() as tmp:render(out,Path(tmp),{k:dict(duration=v,loop=k in ('Idle','Move'),mode='bones') for k,v in acts.items()},ss=2,camera=.65,only=only)
if __name__=='__main__':make(int(sys.argv[1]))
