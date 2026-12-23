"""Batch 1 • rig authoring coordinates in the original 500px setup pose."""
from standard import *
from math import sin,cos,pi
D=ROOT.parent/'workspace/autorig/guardians-v3'
def make(n):
 i=n-58
 out=(D/"clean" if "clean" in sys.argv else D)/str(n);out.mkdir(parents=True,exist_ok=True)
 src=next((ROOT.parents[1]/'fights-break-sphere-client/Assets/Monster').glob(f'{n} */1.png'))
 im=cv2.cvtColor(cv2.imread(str(src),-1),cv2.COLOR_BGRA2RGBA)
 X=[245.95,257.3,249.8][i]
 bones=[dict(name='root')];pos={'root':(X,499)};pieces={}
 def bone(k,p,x,y):
  xx,yy=pos[p];pos[k]=(x,y);bones.append(dict(name=k,parent=p,x=x-xx,y=yy-y))
 def cut(k,pts):
  mask=cv2.fillPoly(np.zeros(im.shape[:2],np.uint8),[np.int32(pts)],1)>0
  pieces[k]=np.where(mask[:,:,None],im,0);im[mask]=0
 bone('hip','root',X,371);bone('chest','hip',X,358);bone('head','chest',253,261)
 bone('cape','hip',211,376);bone('sash','hip',251,371)
 bone('arm','chest',289,286);bone('weapon','arm',323,319)
 bone('guard','chest',194,276);bone('wrist','guard',172,314)
 if i==0:
  for j,(x,y,pts) in enumerate([(111,252,[(0,202),(131,202),(151,245),(137,286),(0,286)]),(162,197,[(0,130),(193,130),(191,221),(146,226),(125,202),(0,202)]),(113,315,[(0,286),(137,286),(144,351),(0,351)]),(302,249,[(293,194),(335,194),(332,274),(293,278),(285,253)])]):
   bone('soul'+str(j),'chest',x,y);cut('soul'+str(j),pts)
  bone('lamp','weapon',398,201);cut('lamp',[(365,226),(394,215),(394,202),(405,202),(405,216),(499,216),(499,353),(365,353)])
  cut('weapon',[(326,128),(499,128),(499,401),(294,401),(290,384),(310,340),(301,333),(312,306),(321,307),(335,276),(328,240)])
 elif i==1:
  bone('flail','wrist',183,345);cut('flail',[(0,130),(197,130),(191,207),(144,252),(146,316),(175,340),(177,361),(0,361)])
  cut('weapon',[(315,250),(499,242),(499,390),(350,390),(315,345),(301,323),(310,303),(320,302)])
  cut('chain',[(194,342),(234,344),(261,356),(309,324),(319,332),(278,371),(239,369),(199,350)])
 else:
  cut('wristGrip',[(161,332),(178,323),(193,327),(201,349),(189,357),(167,357)])
  bone('wristGrip','wrist',180,340)
  cut('weapon',[(301,110),(499,110),(499,420),(345,420),(345,319),(312,322),(200,351),(175,350),(0,362),(0,320),(148,326),(161,337),(200,335),(305,304),(324,289),(316,250)])
 cut('arm',[(286,251),(305,237),(316,304),(307,347),(280,344),(273,319),(279,298)])
 cut('wrist',[(130,304),(172,306),(190,317),(192,332),(209,342),(199,364),(158,376),(123,346)])
 cut('guard',[(120,205),(181,207),(203,232),(224,262),(223,283),(204,303),(192,326),(144,312)])
 cut('head',[(123,100),(315,100),(312,232),(282,266),(250,282),(225,258),(210,234),(171,210)])
 cut('cape',[(0,364),(154,367),(202,365),(235,378),(207,420),(173,467),(0,499)])
 cut('sash',[(233,372),(269,373),(274,428),(254,487),(219,487),(224,422)])
 for j,x in enumerate(([202,276],[212,286],[207,278])[i]):
  bone('leg'+str(j),'hip',x,388);bone('shin'+str(j),'leg'+str(j),x,442)
  a,b=(110,246) if not j else (246,355)
  bone('foot'+str(j),'shin'+str(j),x,471)
  cut('foot'+str(j),[(a,467),(b,467),(b,500),(a,500)])
  cut('shin'+str(j),[(a,438),(b,438),(b,500),(a,500)])
  cut('leg'+str(j),[(a,383),(b,383),(b,438),(a,438)])
 pieces['chest']=im
 if i==2:
  for part in ("chest","arm","wrist"):
   layer=pieces[part];_,labels,stats,_=cv2.connectedComponentsWithStats((layer[:,:,3]>8).astype("uint8"))
   layer[stats[labels,4]<150]=0
 if i==1:
  del pieces['chain']
  # Keep the two grips, replace the loose connecting strip with jointed links.
  for j in range(13):
   k=f'link{j}';bone(k,'root',X,499)
   buf=np.zeros_like(im)
   for r,col in [(4,(16,10,23,255)),(2,(146,44,47,255)),(1,(237,106,80,255))]:
    cv2.ellipse(buf,(250,250),(7,3 if j%2==0 else 1),0,190 if r==1 else 0,320 if r==1 else 360,col,r,cv2.LINE_AA)
   pieces[k]=buf
 for j in range(2):
  k='shin'+str(j);x=int(pos[k][0]);m=np.zeros_like(im)
  cv2.ellipse(m,(x,466),(13,10),0,0,360,(30,24,40,255),-1)
  sel=pieces[k][:,:,3]<20;pieces[k][sel]=m[sel]
 # Underlapping costume linings behind articulated seams
 for k,x,y,rx,ry in [('chest',248,315,46,62),('chest',250,362,48,26),('chest',213,287,21,21),('chest',285,306,18,19),('guard',173,310,14,14),('arm',300,319,16,15),('hip',248,382,47,21),('wrist',180,341,14,13)] + [('leg'+str(j),int(pos['leg'+str(j)][0]),y,17,16) for j in range(2) for y in (391,438)]:
  layer=pieces.setdefault(k,np.zeros_like(im));back=np.zeros_like(im);cv2.ellipse(back,(x,y),(rx,ry),0,0,360,(33,24,45,255),-1);mask=layer[:,:,3]<25;layer[mask]=back[mask]
 color=[(46,246,180),(255,60,43),(220,72,255)][i]
 for j in range(5):
  k='fx_'+str(j);bone(k,'root',X,350);buf=np.zeros((200,200,4),np.uint8)
  for w,c in [(14,(*color,45)),(6,(*color,185)),(2,(255,246,241,255))]:
   if i==0:
    for h in range(3+j):
     a=2*pi*h/(3+j);x,y=int(99+58*cos(a)),int(99+58*sin(a))
     cv2.polylines(buf,[np.int32([(x,y-20),(x+9,y),(x,y+16),(x-9,y)])],True,c,w,cv2.LINE_AA)
    cv2.circle(buf,(99,99),38,c,w,cv2.LINE_AA)
   elif i==1:
    for h in range(9):
     a=2*pi*h/9+j;pts=[(int(99+r*cos(a+o)),int(99+r*sin(a+o))) for r,o in [(23,0),(64,.12),(55,.21),(91,.27)]]
     cv2.polylines(buf,[np.int32(pts)],False,c,w,cv2.LINE_AA)
   else:
    for r in [78,88]:cv2.ellipse(buf,(100,100),(r,80),j*18,-91,76,c,w,cv2.LINE_AA)
  pieces[k]=buf
 page=np.zeros((1024,1024,4),np.uint8);atlas='rig.png\nsize:1024,1024\nfilter:Linear,Linear\npma:false\n';slots=[];skin={}
 x=y=3;row=0
 order='cape leg1 shin1 foot1 leg0 shin0 foot0 hip arm chest sash head guard wrist chain flail weapon wristGrip lamp soul0 soul1 soul2 soul3 fx_0 fx_1 fx_2 fx_3 fx_4'.split()
 if i==1:order[order.index('wrist'):order.index('wrist')]=[f'link{j}' for j in range(13)]
 for k in sorted(pieces,key=lambda k:-cv2.boundingRect(pieces[k][:,:,3])[3]):
  buf=pieces[k];a,b,w,h=cv2.boundingRect(buf[:,:,3]);assert w*h,k
  if x+w>1021:x=3;y+=row+6;row=0
  assert y+h<1023
  page[y:y+h,x:x+w]=buf[b:b+h,a:a+w];atlas+=f'{k}\nbounds:{x},{y},{w},{h}\n';row=max(row,h);x+=w+6
  u,v=pos[k] if not k.startswith('fx') else (100,100)
  if k.startswith('link'):u=v=250
  l=a-u;r=l+w;t=v-b;bt=t-h
  skin[k]={k:dict(type='mesh',uvs=[0,0,1,0,1,1,0,1],triangles=[0,1,2,2,3,0],vertices=[l,t,r,t,r,bt,l,bt],hull=4,width=w,height=h)}
 for k in order:
  if k in skin:slots.append(dict(name=k,bone=k,attachment=k,color='ffffff00' if k.startswith('fx') else 'ffffffff'))
 cv2.imwrite(str(out/'rig.png'),cv2.cvtColor(page,cv2.COLOR_RGBA2BGRA));(out/'rig.atlas.txt').write_text(atlas)
 acts={'Move':.96,'Idle':1.6,'Attack_1':.64,'Attack_2':.72,**{f'S{j}_{k}':d for j in range(1,4) for k,d in [('Gong',.6),('Tung',.45)]},'Die':1.68}
 hull={}
 for k,buf in pieces.items():
  if k.startswith(('fx','link')):continue
  yy,xx=np.where(buf[:,:,3]>85);u,v=pos[k]
  hull[k]=cv2.convexHull(np.float32(np.stack([xx-u,v-yy],1))).reshape(-1,2).T
 anim={}
 for key,d in acts.items():
  tracks={};fx={};loop=key in ('Idle','Move') or 'Gong' in key
  attack=key.startswith('Attack');skill=key.startswith('S');j=int(key[-1])-1 if attack else int(key[1])+1 if skill else -1
  count=round(d*50)
  for z in range(count+1):
   t=z/count;sec=round(t*d,6);q=sin(t*2*pi);p=1-cos(t*2*pi)
   def add(k,kind,**kw):
    if k in pos:tracks.setdefault(k,{}).setdefault(kind,[]).append(dict(time=sec,**{a:round(float(b),4) for a,b in kw.items()}))
   def rot(k,a):add(k,'rotate',value=a)
   def tr(k,x,y):add(k,'translate',x=x,y=y)
   def ease(a,b):
    u=min(1,max(0,(t-a)/(b-a)));return u*u*(3-2*u)
   dead=key=='Die';walk=key=='Move';gong='Gong' in key
   wind=hit=drop=fall=0
   if dead:drop=ease(.08,.53);fall=ease(.39,.91)
   if attack:
    wind=ease(0,.17/d)-ease(.17/d,.30/d);hit=ease(.17/d,.30/d)-ease(.34/d,1)
   if skill:
    wind=1+.035*q if gong else 1-ease(0,.2/.45);hit=0 if gong else ease(0,.2/.45)-ease(.51,1)
   pose=[[18,-28,44,16,-45],[38,-45,22,53,-35],[36,-28,-25,27,37]][i][j]
   push=[36,48,2,53,26][j]*hit
   tr('hip',push-9*wind-28*drop+16*fall,(-48*drop-15*fall if dead else 0))
   tr('chest',0,(1.45*p if key=='Idle' else 2*q*q if walk else 0)-4*wind+3*hit)
   rot('chest',5*wind-[10,14,-5,12,7][j]*hit+9*ease(0,.16)*dead-24*drop-72*fall)
   rot('head',-2*wind+4*hit+10*drop-22*ease(.67,1)*dead)
   rot('cape',(-7*q if walk else 2*q if loop else 0)-10*hit-9*drop-2*fall)
   rot('sash',(-6*q if walk else 0)-9*hit-65*drop)
   rot('arm',pose*.37*wind+([22,33,40,12,-20][j])*hit+58*drop+88*fall)
   rot('weapon',pose*wind-pose*1.1*hit+(2*q if loop else 0)-46*drop+[-51,-25,9][i]*fall)
   rot('guard',(-7*q if walk else 0)-14*wind+[12,53,42,25,58][j]*hit+31*drop-37*fall)
   rot('wrist',-12*wind+23*hit+12*drop)
   rot('flail',-pose*.55*wind+pose*.9*hit+6*q*loop+56*drop+82*fall)
   rot('chain',3*q*loop+8*hit);rot('lamp',-pose*.65*wind+pose*.84*hit+5*q*loop+24*drop)
   for h in range(4):tr('soul'+str(h),3*sin(t*2*pi+h)*loop,(5*sin(t*2*pi+h)*loop)+wind*9+hit*(h+1)*6-12*drop)
   for h in range(2):
    s=(-1)**h;leg='leg'+str(h);shin='shin'+str(h)
    angle=(s*q*23 if walk else 0)+(5+s*4)*wind+-push*.71+(-70 if h==0 else 67)*drop
    knee=(-23*max(0,-s*cos(2*pi*t))**2 if walk else 0)-2*s*4*wind+push*.38+(-2 if h==0 else 8)*drop
    rot(leg,angle);rot(shin,knee)
    if walk:tr(leg,0,10*max(0,-s*cos(2*pi*t))**2)
   if dead:
    for part in (['soul0','soul1','soul2','soul3','lamp'] if i==0 else []):
     fx.setdefault(part,{'alpha':[]})['alpha'].append(dict(time=sec,value=round(1-ease(.34,.8),4)))
   if j>=0:
    f='fx_'+str(j);a=.14+.06*q if gong else min(.78,.12*wind+hit*.78)
    fx[f]={'alpha':fx.get(f,{}).get('alpha',[])+[dict(time=sec,value=round(a,4))]}
    tr(f,([135,116,0,156,65][j])*hit,20*wind+[0,28,14,-12,30][j]*hit)
    rot(f,pose*wind-93*hit);scale=.42+wind*.23+hit*[.48,.65,.9,.66,.84][j]
    add(f,'scale',x=scale,y=scale)
   from guardian_motion_v3 import solve
   solve(i,t,sec,key,tracks,bones,hull,wind,hit,pose,ease,add)
   if i==2:
    # orient glove with the handle until release
    get=lambda k:tracks[k]['rotate'][-1]['value']
    rot('wristGrip',(get('arm')+get('weapon')-get('guard')-get('wrist'))*(1-ease(.41,.79) if dead else 1))
  for k in list(tracks):
   for ch,keys in list(tracks[k].items()):
    if all(v==0 for f in keys for a,v in f.items() if a!='time'):del tracks[k][ch]
    else:tracks[k][ch]=[f for idx,f in enumerate(keys) if idx in (0,len(keys)-1) or any(keys[idx-1][a]!=v or keys[idx+1][a]!=v for a,v in f.items() if a!='time')]
   if not tracks[k]:del tracks[k]
  anim[key]=dict(bones=tracks,slots=fx)
 rig=dict(skeleton=dict(hash=f'guardians-{n}',spine='4.2.43'),bones=bones,slots=slots,skins=[dict(name='default',attachments=skin)],animations=anim)
 (out/'rig.json').write_text(json.dumps(rig,separators=(',',':')))
 for key in acts:
  if (out/key).exists():shutil.rmtree(out/key)
 if "skip" in sys.argv:return
 if "clean" in sys.argv:
  for action in anim.values():
   action['slots']={k:v for k,v in action['slots'].items() if not k.startswith('fx_')}
  (out/'rig.json').write_text(json.dumps(rig,separators=(',',':')))
  acts={k:v for k,v in acts.items() if k.startswith(('Attack','S'))}
  rig['animations']=dict((k,anim[k]) for k in acts)
  (out/'rig.json').write_text(json.dumps(rig,separators=(',',':')))
 with tempfile.TemporaryDirectory() as tmp:render(out,Path(tmp),{k:dict(duration=v,loop=k in ('Idle','Move') or 'Gong' in k,mode='bones') for k,v in acts.items()},ss=2,camera=.81)
if __name__=='__main__':make(int(sys.argv[1]))
