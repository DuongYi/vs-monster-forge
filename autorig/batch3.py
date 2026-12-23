"""BossStory wave 3. Rig each boss from a single static design."""
from standard import *
from math import sin,cos,pi,radians,atan2,degrees
from copy import deepcopy
D=ROOT.parent/'workspace/autorig/batch3-walk'
ids=[29,33,34,35]
def make(n):
 i=ids.index(n);out=(D.parent/"hogia-v3" if n==34 else D)/str(n);out.mkdir(parents=True,exist_ok=True)
 special='--special' in sys.argv
 if special:
  import batch3_special as spec
  out=D.parent/'batch3-special'/str(n);out.mkdir(parents=True,exist_ok=True)
 src=next((ROOT.parents[1]/'fights-break-sphere-client/Assets/Boss/BossStory').glob(f'{n} */1.png'))
 im=cv2.cvtColor(cv2.imread(str(src),-1),cv2.COLOR_BGRA2RGBA);original=im.copy()
 X=[256.95,269.4,278.85,252.85][i]
 bones=[dict(name='root')];pos={'root':(X,494)};pieces={}
 def bone(k,p,x,y):
  xx,yy=pos[p];pos[k]=(x,y);bones.append(dict(name=k,parent=p,x=x-xx,y=yy-y))
 def cut(k,p,xy,pts):
  if k:bone(k,p,*xy)
  mask=cv2.fillPoly(np.zeros(im.shape[:2],np.uint8),[np.int32(pts)],1)>0
  if k:pieces[k]=np.where(mask[:,:,None],im,0)
  im[mask]=0
 hip=[322,355,334,364][i]
 bone('hip','root',X,hip);bone('body','hip',X,hip-8)
 if n==29:
  cut(None,None,None,[(0,367),(102,365),(110,414),(151,433),(139,475),(60,475)])
  cut(None,None,None,[(190,443),(261,444),(275,478),(197,478)])
  cut(None,None,None,[(343,421),(395,415),(400,480),(335,480)])
  cut('ribbon','body',(210,145),[(48,144),(171,135),(214,139),(204,163),(169,196),(62,226)])
  cut('hair','body',(220,129),[(116,67),(271,66),(230,118),(192,141),(119,153)])
  cut('head','body',(255,224),[(129,101),(361,82),(344,222),(304,232),(277,228),(233,202),(177,194),(144,171)])
  cut('hand0','body',(150,291),[(95,297),(132,284),(170,282),(183,299),(175,340),(184,374),(115,377)])
  cut('arm0','body',(192,240),[(139,228),(176,222),(209,233),(223,267),(189,294),(176,311),(121,299)])
  cut('tassel','body',(378,351),[(367,347),(393,347),(434,386),(432,441),(368,444)])
  cut('blade','body',(345,337),[(331,313),(356,304),(458,239),(461,335),(347,362)])
  cut('arm1','body',(314,247),[(308,219),(378,227),(358,309),(327,318)])
  cut('hand1','body',(333,299),[(324,283),(350,293),(351,353),(325,337)])
  cut('cape','body',(170,233),[(45,203),(157,185),(165,235),(132,272),(124,346),(103,371),(48,363)])
  cut('coat','body',(254,316),[(169,328),(224,320),(317,325),(345,360),(365,422),(334,397),(310,360),(301,402),(256,411),(259,367),(217,388),(179,405),(103,412),(99,375)])
  legs=[(198,381,173,434,166,468),(302,381,306,435,316,468)]
 elif n==33:
  cut('flag','body',(206,187),[(83,139),(177,133),(207,187),(188,215),(165,299),(111,344),(86,316)])
  cut('tassel','body',(365,264),[(363,265),(380,260),(409,315),(403,348),(367,342)])
  cut('blade','body',(352,325),[(306,102),(424,101),(413,247),(367,275),(360,313),(361,494),(334,494),(343,343),(344,282),(320,244),(335,212)])
  cut('head','body',(261,275),[(183,177),(238,171),(301,169),(328,208),(325,277),(296,288),(245,276),(199,257)])
  cut('hair','body',(234,181),[(172,108),(307,109),(304,177),(250,186),(181,226)])
  cut('cape','body',(208,242),[(114,190),(193,191),(225,255),(202,282),(176,312),(183,402),(158,424),(126,433)])
  cut('hand0','body',(200,348),[(166,339),(212,343),(223,402),(177,407)])
  cut('arm0','body',(218,298),[(179,262),(232,259),(250,288),(226,334),(214,359),(179,345),(172,302)])
  cut('hand1','body',(319,332),[(310,319),(351,305),(378,309),(373,356),(321,367)])
  cut('arm1','body',(305,295),[(279,277),(334,264),(346,317),(312,355),(299,335)])
  cut('coat','body',(263,351),[(190,349),(309,350),(335,429),(324,448),(302,458),(223,458),(180,450)])
  cut('train','body',(239,358),[(94,354),(205,349),(202,434),(174,473),(95,470)])
  cut('train1','body',(298,361),[(310,354),(401,357),(408,478),(334,464)])
  legs=[(222,419,216,451,206,475),(291,419,296,450,305,475)]
 elif n==34:
  cut('hair','body',(250,151),[(109,80),(281,78),(281,126),(229,152),(212,201),(233,242),(208,293),(153,310),(159,370),(85,354)])
  cut('head','body',(281,258),[(192,94),(373,108),(374,281),(324,269),(300,259),(281,262),(234,258),(206,239)])
  cut('hand0','body',(226,331),[(160,308),(214,307),(248,337),(225,406),(156,410)])
  cut('arm0','body',(253,287),[(215,255),(266,264),(267,309),(239,342),(209,315)])
  cut('hand1','body',(330,331),[(319,311),(387,309),(399,415),(331,406),(314,355)])
  cut('arm1','body',(312,289),[(305,264),(348,267),(344,320),(325,341),(306,315)])
  cut('coat','body',(284,330),[(254,327),(310,331),(339,381),(315,391),(288,383),(286,410),(261,406),(263,365),(235,392),(211,385)])
  legs=[(255,380,241,434,231,471),(302,382,305,435,312,471)]
 else:
  for j,(x,y,poly) in enumerate([(118,310,[(50,262),(158,250),(166,331),(147,365),(98,364),(39,332)]),(381,190,[(330,141),(440,140),(438,236),(344,228)]),(386,424,[(333,407),(374,381),(455,371),(453,481),(331,474)])]):cut('book'+str(j),'root',(x,y),poly)
  cut('halo','body',(236,219),[(80,65),(388,60),(373,261),(334,293),(333,170),(301,131),(196,124),(157,156),(128,236),(82,238)])
  cut('ribbon','body',(212,199),[(42,195),(219,188),(207,223),(137,269),(39,284)])
  cut('beard','body',(301,253),[(247,251),(291,234),(328,244),(365,302),(363,369),(296,377),(316,335),(296,292)])
  cut('head','body',(269,258),[(140,102),(327,101),(338,239),(300,253),(205,265),(154,289)])
  cut('hand0','body',(221,316),[(164,287),(212,295),(234,328),(203,339),(168,324)])
  cut('arm0','body',(235,300),[(80,296),(150,283),(218,267),(260,287),(260,342),(219,388),(164,421),(86,383)])
  cut('hand1','body',(376,282),[(348,254),(434,225),(445,290),(385,309),(367,292)])
  cut('arm1','body',(341,291),[(334,268),(399,242),(446,297),(437,388),(366,375),(350,341)])
  cut('tail','hip',(273,418),[(109,394),(179,413),(330,405),(349,498),(139,500)])
  legs=[]
 # Convert pivots to local offsets after constructing chains in paint order.
 links={'hair':'head','ribbon':'head','hand0':'arm0','hand1':'arm1','blade':'hand1','tassel':'blade','beard':'head'}
 for b in bones[1:]:
  k=b['name'];p=links.get(k,b['parent']);b.update(parent=p,x=pos[k][0]-pos[p][0],y=pos[p][1]-pos[k][1])
 sortedbones=bones[:1];pending=bones[1:]
 while pending:
  b=next(b for b in pending if b['parent'] in [a['name'] for a in sortedbones]);pending.remove(b);sortedbones.append(b)
 bones=sortedbones
 for j,(x,y,u,v,w,z) in enumerate(legs):
  k=str(j);bone('leg'+k,'hip',x,y);bone('shin'+k,'leg'+k,u,v);bone('foot'+k,'shin'+k,w,z)
  l,r=(81,int(X)) if not j else (int(X),415)
  for name,top in [('foot',z-4),('shin',v-3),('leg',y-5)]:cut('piece','root',(0,0),[(l,top),(r,top),(r,500),(l,500)]);pieces[name+k]=pieces.pop('piece');bones.pop();pos.pop('piece')
 pieces['body']=im
 for k,b in pieces.items():
  radius=9 if k in ('body','arm0','arm1','leg0','leg1','shin0','shin1','coat') else 3
  alpha=b[:,:,3];mask=(cv2.dilate(alpha,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*radius+1,)*2))>100)&(alpha<10)
  b[mask]=original[mask]
  if k.startswith(('leg','arm','shin','hand')):
   x,y=pos[k];back=np.zeros_like(im);color=original[min(499,y+5),x,:3];color=tuple(map(int,color)) if color.sum()>40 else (68,48,41)
   cv2.circle(back,(x,y),12,(*color,255),-1);mask=alpha<10;b[mask]=back[mask]
 # Contour clips avoid carrying adjacent cloth on a moving hand or blade.
 def contour(k,vertices):
  mask=cv2.fillPoly(np.zeros(im.shape[:2],np.uint8),[np.int32(vertices)],1)>0
  pieces[k]=np.where(mask[:,:,None],original,0)
 if n==33:
  contour('blade',[(301,106),(410,99),(411,250),(375,265),(358,267),(359,312),(363,317),(365,340),(357,343),(358,428),(367,444),(352,494),(336,451),(345,431),(346,345),(337,338),(337,317),(345,310),(344,261),(324,223),(329,211),(322,187),(310,172),(332,153)])
  contour('tassel',[(359,262),(381,261),(408,323),(377,344),(365,326)])
  contour('train1',[(318,371),(343,396),(344,430),(338,444),(329,452),(307,414)])
  contour('arm1',[(277,281),(307,268),(338,299),(333,317),(322,337),(298,330)])
  contour('hand1',[(311,317),(336,309),(343,316),(342,336),(337,354),(316,359),(306,335)])
  contour('hand0',[(180,346),(212,337),(215,355),(208,371),(218,388),(201,401),(184,395),(185,380)])
  contour('head',[(181,178),(306,172),(318,211),(320,246),(302,281),(270,285),(229,269),(203,260)])
  contour('cape',[(171,177),(220,167),(238,242),(199,294),(176,354),(194,397),(128,414),(136,343),(155,299)])
  contour('body',[(207,256),(278,264),(311,305),(315,360),(196,365)])
  contour('coat',[(216,347),(311,342),(342,427),(322,463),(225,468),(183,439),(215,397),(219,380)])
  contour('train',[(110,409),(170,372),(184,366),(182,402),(159,437),(179,469),(156,474),(111,449)])
  contour('cape',[(171,177),(220,167),(238,242),(199,294),(173,312),(174,353),(182,388),(128,414),(136,343),(155,299)])
  for side,x in enumerate([211,301]):
   for k,y,z in [('foot',470,496),('shin',447,478),('leg',412,458)]:
    contour(k+str(side),[(x-21,y),(x+20,y),(x+29,z),(x-27,z)])
 if n==34:
  contour('arm0',[(221,269),(263,256),(271,303),(238,337),(211,320)])
  contour('hand0',[(188,330),(213,314),(245,332),(223,381),(178,415),(167,383)])
  contour('hand1',[(314,325),(330,312),(363,313),(391,399),(351,403),(331,375)])
  contour('hair',[(107,74),(290,87),(284,130),(232,158),(228,230),(238,249),(205,299),(165,321),(165,367),(94,361)])
 if n==35:
  contour('book0',[(63,304),(101,276),(123,260),(160,291),(158,329),(117,353),(82,344)])
  contour('book1',[(329,147),(387,137),(431,162),(421,232),(354,226),(352,198)])
  contour('book2',[(336,408),(375,386),(399,377),(438,394),(416,457),(347,464)])
  contour('halo',[(87,59),(373,50),(350,194),(328,141),(286,114),(197,114),(144,152),(113,239),(92,228)])
  contour('arm1',[(323,283),(365,249),(396,276),(428,341),(394,377),(368,369),(344,320)])
  contour('arm0',[(157,298),(222,269),(267,285),(240,360),(168,399),(134,415),(152,370)])
 if n==29:
  contour('hand0',[(126,289),(151,281),(183,293),(176,335),(180,369),(131,375),(120,353)])
  contour('ribbon',[(44,134),(123,147),(180,146),(212,135),(201,153),(158,181),(121,196),(75,228)])
  contour('shin0',[(144,426),(201,436),(191,473),(141,477)])
  contour('shin1',[(275,430),(339,420),(342,470),(281,473)])
  contour('foot1',[(279,462),(343,461),(371,481),(362,498),(277,498)])
  contour('body',[(157,206),(239,195),(313,236),(330,318),(314,335),(172,335),(198,282),(213,246)])
  contour('hand1',[(314,284),(337,277),(349,333),(321,338)])
 for k,buf in pieces.items():
  if k in ('tail','halo','ribbon','banner','leg0','leg1','flag','tassel'):continue
  count,labels,stats,_=cv2.connectedComponentsWithStats((buf[:,:,3]>18).astype('uint8'))
  if count>2:
   keep=1+stats[1:,4].argmax();mask=cv2.dilate(np.uint8(labels==keep),np.ones((3,3),np.uint8))
   buf[mask==0]=0
 color=[(244,93,55),(255,213,108),(255,176,41),(125,227,255)][i]
 for j in range(5 if n==34 else 4):
  k='fx_'+str(j);bone(k,'root',X,340);buf=np.zeros((200,200,4),np.uint8)
  for width,col in [(12,(*color,43)),(5,(*color,175)),(2,(255,249,214,255))]:
   if n==35 or (n==29 and j==3):
    for r in (52,80):cv2.ellipse(buf,(100,100),(r,r),0,0,360,col,width,cv2.LINE_AA)
    for m in range(5+j):
     a=m*2*pi/(5+j);x,y=int(100+65*cos(a)),int(100+65*sin(a));cv2.polylines(buf,[np.int32([(x-8,y),(x,y-11),(x+8,y),(x,y+11)])],True,col,width,cv2.LINE_AA)
   else:
    for r in ([52,69,86] if n==34 else [79,88]):cv2.ellipse(buf,(100,100),(r,78),j*21,-72,70,col,width,cv2.LINE_AA)
  pieces[k]=buf
 # Side-view painted attachments for locomotion only.
 walking={}
 if legs:
  sheet=cv2.cvtColor(cv2.imread(str(ROOT/'batch3_legs.png'),-1),cv2.COLOR_BGRA2RGBA)
  H,W=sheet.shape[:2]
  L=[58,48,53][i];ankle=[21,17,15][i];height=[375,398,376][i]
  for m in range(2):
   for j,key in enumerate(('leg','shin','foot')):
    k=key+str(m);alt='stride_'+k;walking[k]=alt
    cell=sheet[int(H*[0,.34,.655][i]):int(H*[.34,.655,1][i]),j*W//3:(j+1)*W//3]
    a,b,w,h=cv2.boundingRect((cell[:,:,3]>65).astype('uint8'))
    size=[[(66,89),(43,80),(61,42)],[(48,73),(35,65),(47,32)],[(40,76),(29,73),(43,27)]][i][j]
    part=cv2.resize(cell[b:b+h,a:a+w],size,interpolation=cv2.INTER_AREA)
    if m:part[:,:,:3]=(part[:,:,:3]*.68).astype('uint8')
    pieces[alt]=part;pos[alt]=(size[0]*(.30 if j==2 else .5),size[1]-ankle if j==2 else (size[1]-L)/2)
 if special:
  extra=spec.art(i,color)
  for k,buf in extra.items():
   pieces[k]=buf;bone(k,'root',X,494)
   pos[k]=(buf.shape[1]/2,buf.shape[0] if k in ('kneel','rest') else 80)
  for m in range(16):bone('glint'+str(m),'root',X,494)
 page=np.zeros((1024,1024,4),np.uint8);atlas='rig.png\nsize:1024,1024\nfilter:Linear,Linear\npma:false\n';slots=[];skin={}
 if special:
  page=np.zeros((2048,2048,4),np.uint8);atlas=atlas.replace('1024,1024','2048,2048')
 x=y=3;row=0
 order='halo ribbon flag cape train train1 tail leg1 shin1 foot1 leg0 shin0 foot0 arm1 body coat hand1 blade tassel hair head beard arm0 hand0 book0 book1 book2 fx_0 fx_1 fx_2 fx_3 fx_4'.split()
 for k in sorted(pieces,key=lambda k:-cv2.boundingRect(pieces[k][:,:,3])[3]):
  buf=pieces[k];a,b,w,h=cv2.boundingRect(buf[:,:,3]);assert w*h,k
  if x+w>page.shape[1]-3:x=3;y+=row+6;row=0
  assert y+h<1023
  page[y:y+h,x:x+w]=buf[b:b+h,a:a+w];atlas+=f'{k}\nbounds:{x},{y},{w},{h}\n';row=max(row,h);x+=w+6
  u,v=pos[k] if not k.startswith('fx') else (100,100)
  if k.startswith('link'):u=v=250
  l=a-u;r=l+w;t=v-b;bt=t-h
  skin[k]={k:dict(type='mesh',uvs=[0,0,1,0,1,1,0,1],triangles=[0,1,2,2,3,0],vertices=[l,t,r,t,r,bt,l,bt],hull=4,width=w,height=h)}
 for k,alt in walking.items():
  skin[k].update(skin.pop(alt))
 # Narrow strips map opaque fabric under the shoulder sockets.
 def lining(k,bone,part,uv,xy):
  mesh=skin[part][part];m=deepcopy(mesh);m['path']=part
  l,t=mesh['vertices'][:2];px,py=pos[part];ox,oy=pos[bone]
  m['vertices']=[];m['uvs']=[]
  for (x,y),(u,v) in zip(xy,uv):
   m['vertices'].extend([x-ox,oy-y]);m['uvs'].extend([(u-px-l)/mesh['width'],(v-py+t)/mesh['height']])
  skin[k]={k:m};slots.append(dict(name=k,bone=bone,attachment=k))
 if n==29:
  lining('fur','body','cape',[(117,243),(141,238),(125,288),(107,290)],[(112,226),(234,213),(217,351),(113,341)])
  lining('vest','body','body',[(217,262),(249,263),(246,304),(206,306)],[(178,238),(264,237),(249,320),(149,332)])
 if n==33:lining('lining','body','coat',[(225,401),(243,405),(239,426),(210,434)],[(169,346),(230,350),(216,438),(160,436)])
 if n==35:lining('cloud','body','body',[(249,362),(293,349),(314,394),(243,398)],[(178,291),(340,284),(367,369),(176,381)])
 for k in order:
  if k in skin:slots.append(dict(name=k,bone=k,attachment=k,color='ffffff00' if k.startswith('fx') else 'ffffffff'))
 if special:
  for k in extra:
   slot=dict(name=k,bone=k,attachment=k,color='ffffff00')
   if k in ('kneel','rest'):slots.insert(0,slot)
   else:slots.append(slot)
  for m in range(16):
   k='glint'+str(m);skin[k]={k:dict(skin['spark']['spark'],path='spark')}
   slots.append(dict(name=k,bone=k,attachment=k,color='ffffff00'))
 cv2.imwrite(str(out/'rig.png'),cv2.cvtColor(page,cv2.COLOR_RGBA2BGRA));(out/'rig.atlas.txt').write_text(atlas)
 hull={}
 for k,buf in pieces.items():
  if k.startswith('fx'):continue
  yy,xx=np.where(buf[:,:,3]>85);u,v=pos[k];hull[k]=cv2.convexHull(np.float32(np.stack([xx-u,v-yy],1))).reshape(-1,2).T
 def R(a):
  a=radians(a);return np.array([[cos(a),-sin(a)],[sin(a),cos(a)]])
 acts={'Idle':1.6,'Move':.96,'Attack_1':.64,'Attack_2':.76,**{f'S{j}_{name}':length for j in range(1,4 if n==34 else 3) for name,length in [('Gong',.6),('Tung',.45)]},'Die':2.}
 poses=np.array(read(ROOT/'batch3_poses.json')[str(n)]);anim={}
 if special:
  poses[2:]=spec.poses[n]
  for k in acts:
   if 'Tung' in k:acts[k]=.78 if k=='S3_Tung' or n==35 else .66
 for key,d in acts.items():
  tracks={};fx={};walk=key=='Move';gong='Gong' in key;loop=key in ('Idle','Move') or (gong and not special);dead=key=='Die'
  j=int(key[-1])-1 if key.startswith('Attack') else int(key[1])+1 if key.startswith('S') else -1
  if walk:
   for k,alt in walking.items():fx[k]={'attachment':[dict(time=0,name=alt)]}
  count=round(d*50)
  for f in range(count+1):
   t=f/count;sec=round(t*d,6);phase=t*2*pi;q=sin(phase)
   def ease(a,b):
    v=min(1,max(0,(t-a)/(b-a)));return v*v*(3-2*v)
   x=y=lean=head=w=h=0;rot={};tr={};sc={}
   def alpha(k,a):
    fx.setdefault(k,{'alpha':[]})['alpha'].append(dict(time=sec,value=round(float(np.clip(a,0,1)),5)))
   if j>=0:
    hit=(.3 if j<2 else .2)/d;pre=([.16,.13,.17,.14][i]/d if j<2 else 0)
    w=1+.025*q if gong else (ease(0,pre) if pre else 1)-ease(pre,hit)
    h=0 if gong else ease(pre,hit)-ease(hit+.07,1)
    if special and j>=2:
     impact={29:[.41,.35],33:[.48,.47],34:[.27,.34,.37],35:[.36,.39]}[n][j-2]
     w=ease(0,.73)+.025*sin(pi*2*t)*ease(.5,.8) if gong else 1-ease(.03,impact)
     h=0 if gong else ease(.03,impact)-ease(impact+.15,1)
    x,y,lean,head,a,b,c,e,weapon=poses[j,0]*w+poses[j,1]*h
    if special and n==34 and j==4 and not gong:
     pull=ease(.37,.64)-ease(.67,1)
     h=ease(.03,.37)-ease(.37,.64)
     x,y,lean,head,a,b,c,e,weapon=poses[j,0]*w+poses[j,1]*h+np.array([-24,-22,14,-9,36,69,-16,46,0])*pull
    if special and n==33 and j==3 and not gong:
     weapon-=360*ease(.09,.52)*(1-ease(.54,1))*.14
    rot.update(arm0=a,hand0=b,arm1=c,hand1=e,blade=weapon-c-e-lean)
    if n==29 and j==1:tr['arm0']=(27*h,0)
    if n==34:tr['arm0']=(16*h,0)
   elif dead:
    recoil=ease(0,.07)-ease(.07,.2);down=ease(.085,.35);fall=ease(.39,.74);sink=ease(.69,.83);settle=ease(.74,.79)-ease(.79,.9)
    x=-13*recoil-16*down+15*fall;y=-(hip-85)*down-26*fall
    lean=10*recoil-17*down-62*fall-10*sink+4*settle;head=4*recoil-17*down+19*fall-17*sink
    rot.update(arm0=19*down+79*fall+32*sink,arm1=8*down+84*fall+39*sink,hand0=15*down-18*fall-22*sink,hand1=-13*down+12*fall-19*sink)
    if n==35:
     x=0;y=-77*fall;lean=11*recoil-17*down-6*fall;head=-17*down
     for k in pieces:
      if not k.startswith('fx') and (not special or k not in extra):
       a=1-ease(.54,.97) if not k.startswith('book') else 1-ease(.78,1)
       fx.setdefault(k,{'alpha':[]})['alpha'].append(dict(time=sec,value=round(a,5)))
     sc['hip']=1-.63*ease(.4,.96)
   else:
    y=(13+10*q if n==35 else -6-3.8*cos(2*phase-.55) if walk else 0)
    if walk and n==34:y=-5-3*cos(2*phase-.28)
    lean=([-6,-2,-9,-11][i]+.9*cos(phase) if walk else .4*q);head=-.7*cos(phase) if walk else -.32*q
    if not walk:tr['body']=(0,1.7*(1-cos(phase)))
    a=[17,10,23,6][i]*cos(phase) if walk else 2*q
    rot.update(arm0=-a,arm1=a*.65,hand0=-a*.3,hand1=a*.25,blade=-.9*a-lean)
   tr['hip']=(x,y);rot.update(body=lean,head=head)
   wave=sin(phase-.54) if loop else w-h if j>=0 else down-1.7*fall
   rot.update(cape=3*wave,hair=(6 if n==34 else 3)*wave,ribbon=11*wave,flag=5*wave,tassel=9*wave,beard=5*wave,tail=11*wave,halo=-lean+4*wave)
   rot['coat']=(-11*down-60*fall if dead else lean*.27-4*wave)
   rot['train']=rot['train1']=wave*2
   if n==35:
    rot['arm0']*=.38;rot['arm1']*=.38;rot['hand0']*=.5;rot['hand1']*=.5
    rot['head']*=.43;rot['halo']=-lean*.35+wave*2
   if n==33:
    rot['flag']=3*wave;rot['cape']=wave*2
   if n==29:
    rot['cape']=1.5*wave
    if j==3:rot['arm0']=75*h-9*w;rot['hand0']=17*h
   if n==35:
    rot['arm0']*=.55;rot['arm1']*=.55
    if not dead:tr['hip']=(x,16+y*.67)
   if n==35:
    for m in range(3):
     k='book'+str(m);a=phase+m*2.094
     if loop:tr[k]=(9*sin(a),12*cos(a));rot[k]=7*sin(a)
     elif dead:
      r=ease(.19+.08*m,.73+.075*m)
      tr[k]=((m-1)*27*r,-(pos['root'][1]-pos[k][1]-40)*r*r);rot[k]=(1 if m%2 else -1)*108*r;sc[k]=1-.65*r
     else:
      tr[k]=(-15*w+([208,73,44][m] if j==0 else [-42,54,54][m])*h,15*w+[24,15,72][m]*h);rot[k]=(-1)**m*(12*w-63*h)
   if special and dead:
    if n==35:
     alpha('cloud',1-ease(.54,.97))
     for m in range(3):
      k='book'+str(m);r=ease(.15+.055*m,.42+.06*m)
      rot[k]=(1 if m!=1 else -1)*86*r
      sc[k]=1-.4*r
      target=-(R(rot[k])@hull[k])[1].min()*sc[k]
      tr[k]=(([-182,90,210][m]-pos[k][0]+X)*r,(target-494+pos[k][1])*r*r+9*sin(pi*ease(.42+.06*m,.50+.06*m)))
     for m in range(16):
      k='glint'+str(m);p=ease(.28+.021*m,.73+.017*m)
      tr[k]=((85+80*p)*cos(m*2.4),110+95*sin(m*2.4)+p*218)
      sc[k]=.04+.12*sin(pi*p);rot[k]=90*p;alpha(k,sin(pi*p))
    else:
     start,end,tip,land=[(.16,.42,.51,.72),(.29,.53,.59,.82),(.09,.31,.44,.68)][i]
     down=ease(start,end);fall=ease(tip,land);bounce=sin(pi*ease(land,land+.09))
     hand=ease(end-.08,tip+.02)
     x=-13*recoil+[-24,-13,-28][i]*down+[15,-41,27][i]*fall
     y=-(494-hip-[86,85,76][i])*down-[37,35,24][i]*fall+5*bounce
     lean=9*recoil+[-18,-12,-23][i]*down+[-69,-70,-51][i]*fall+3*bounce
     tr['hip']=(x,y);rot.update(body=lean,head=6*recoil-11*down+14*fall-7*ease(land,land+.1),coat=-lean*.65,
       arm0=[63,13,49][i]*hand+[43,64,2][i]*fall,hand0=-13*hand+16*fall,
       arm1=[23,34,71][i]*hand+[1,-14,-27][i]*fall,hand1=-8*hand)
     rot.update(cape=-lean*.76,hair=-lean*(.78 if n==34 else .42)-11*bounce,flag=-lean*.64,ribbon=-lean*.64)
     fold=ease(start+(end-start)*.47,end-.01);flat=ease(tip+.05,land)
     for k in ('leg0','leg1','shin0','shin1','foot0','foot1','coat'):alpha(k,1-fold)
     alpha('kneel',fold*(1-flat));alpha('rest',flat)
     tr['kneel']=(x-19,0);tr['rest']=(x-58,0)
     if n==29:
      alpha('fur',1-ease(tip,land));rot['cape']=-lean*.19;tr['cape']=(-32*fall,-4*fall)
     if n==33:
      for k in ['lining','train','train1']:alpha(k,1-fold)
   if special and j>=2 and n==35:
    for m in range(3):
     k='book'+str(m);a=2.094*m+1.2*w+2.2*h
     tx,ty=(148*cos(a),232+119*sin(a)) if j==2 else (98+80*h,139+96*m)
     tr[k]=((tx+X-pos[k][0])*(w+h),(ty-494+pos[k][1])*(w+h))
     rot[k]=(-1)**m*21*w+42*h
   for m,(lx,ly,u,v,z,r) in enumerate(legs):
    suffix=str(m);leg='leg'+suffix;shin='shin'+suffix;foot='foot'+suffix
    if dead:
     rot[leg]=(-16 if not m else 19)*down-55*fall;rot[shin]=-79*down-rot[leg]-5*fall;rot[foot]=15*down-8*fall
     continue
    if key=='Idle':continue
    if walk:
     p=(t+.5*m)%1; swing=max(0,2*p-1)
     stride=[44,33,36][i]
     dx=stride*(1-4*p+4*swing**2*(3-2*swing))
     lift=[19,14,20][i]*sin(pi*swing)**2
     roll=-19*sin(pi*swing)**2*sin(2*pi*swing)
     ax=(1 if m else -1)*[14,9,10][i]-10
     if n==34:
      # Keep each ankle on its own hip track. Ease toe-off before heel contact.
      ax=-11+(4 if m else -4)
      dx+=ax
      lift=13*sin(pi*swing)**2
      roll=sin(pi*swing)**2*(-14-22*cos(pi*swing))
     drop=494-height+y-lift+(R(roll)@hull[walking[foot]])[1].min()
     bend=degrees(np.arccos(np.clip(np.hypot(dx-ax,drop)/(2*L),0,1)))
     a=degrees(atan2(dx-ax,drop))+bend;b=-2*bend
     rot.update({leg:a,shin:b,foot:roll-a-b})
     tr[leg]=(X+ax-lx,ly-height)
     tr[shin]=(-u+lx,v-ly-L)
     tr[foot]=(-z+u,r-v-L)
     continue
    else:dx=z-X-x;lift=0;roll=0;a=-x*.58-y*.57;b=y*1.1
    rot[leg]=a;rot[shin]=b;rot[foot]=roll-a-b
    tip=R(a)@[u-lx,ly-v]+R(a+b)@[z-u,v-r]
    tr[leg]=(dx-(lx-X)-tip[0],ly-494-y+lift-(R(roll)@hull[foot])[1].min()-tip[1])
   world={'root':(np.eye(2),np.zeros(2))}
   for b in bones[1:]:
    k=b['name'];M,T=world[b['parent']];delta=np.array([b['x'],b['y']]);V=T+M@(delta+tr.get(k,(0,0)));A=M@R(rot.get(k,0))
    if k=='blade' and dead and not special:
     free=ease(.17,.48);target=-18 if n==29 else 0
     angle=target*free;A=R(angle);rot[k]=angle-lean-rot['arm1']-rot['hand1']
     V=V*(1-free)+np.array([132 if n==29 else 175,-(A@hull[k])[1].min()])*free
     if n==33:
      angle=85*ease(.2,.68);A=R(angle);rot[k]=angle-lean-rot['arm1']-rot['hand1']
      V[0]-=134*ease(.22,.68);V[1]=max(-(A@hull[k])[1].min(),V[1]*(1-ease(.17,.68)))
    if special and dead and k=='blade':
     slip=ease(.12,.34) if n==29 else ease(.46,.78)
     angle=(-22 if n==29 else 91)*slip
     A=R(angle);rot[k]=angle-lean-rot['arm1']-rot['hand1']
     target=np.array([-141 if n==29 else -35,-(A@hull[k])[1].min()])
     if n==29:
      target[0]=185
      V=V*(1-slip)+target*slip+[0,8*sin(pi*ease(.34,.42))]
     else:
      V=np.array([83-158*slip,target[1]+6*sin(pi*ease(.78,.86))])
     rot['tassel']=-angle*.55
    if k in hull and n!=35 and (dead or k in ('blade','tassel','coat','train','train1')):
     low=V[1]+(A@hull[k])[1].min()
     V[1]+=max(0,-low)
     if dead and k.startswith('foot'):
      V[1]-=max(0,low)*down
      V[0]+=12*fall
     if dead and k.startswith('shin'):V[1]-=max(0,low-9)*down
     if dead and k in ('cape','train','train1','coat'):V[1]-=max(0,low)*fall*.70
    if k in hull:tr[k]=M.T@(V-T)-delta
    world[k]=(A,V)
   if j>=0:
    k='fx_'+str(j)
    if n in (29,33):
     A,V=world['blade'];point=V+A@([81,35] if n==29 else [0,135])
     if n==29 and j==1:point=world['hand0'][1]+[44,0]
     if n==29 and j==3:point=np.array([10,210])
     point[1]=max(82,point[1]);point[0]=min(265,point[0])
     if n==33 and j==2:point=V+A@[0,-83]
    else:point=world['hand0' if n==34 else 'book1'][1]+[35,0]
    tr[k]=point-[0,154];rot[k]=lean+36*w-55*h;sc[k]=.36+.25*w+(.47 if j<2 else .85)*h
    if not special or j<2:alpha(k,.12*w+.68*h)
    else:
     def stamp(k,xy,size,opacity,angle=0):
      tr[k]=xy;rot[k]=angle;sc[k]=max(.001,size);alpha(k,opacity)
     pulse=0 if gong else ease(impact-.15,impact+.08)-ease(impact+.12,.94)
     travel=0 if gong else ease(impact-.16,.9)
     if n==29 and j==2:stamp('fx_2',world['blade'][1]-[1,146],1.23,.06*w+.91*pulse,42-94*travel)
     if n==29 and j==3:stamp('seal',(-122,90),.45+travel,.25*w+.8*pulse,90*travel)
     if n==33 and j==2:stamp('burst',(170,6),.33+1.55*travel,pulse)
     if n==33 and j==3:stamp('fx_3',(85,12),1.85,.07*w+.88*pulse,64-127*travel)
     if n==34:
      if j==2:stamp('wave',(70+124*travel,252),.35+1.25*travel,pulse,18)
      if j==3:stamp('claw',(105+132*travel,162),1.2,pulse,-16)
      if j==4:stamp('claw',(100+130*h,131+67*h),1.1,pulse,155)
     if n==35 and j==2:stamp('seal',(39,226),1+1.4*travel,.45*w+.83*pulse,50*w+167*travel)
     if n==35 and j==3:
      for m in range(3):
       k='glint'+str(m)
       skin[k]['bladeLight']=dict(skin['sword']['sword'],path='sword')
       stamp(k,(97+172*travel,139+96*m),.75,.12*w+.88*pulse,(1-m)*10)
       fx[k]['attachment']=[dict(time=0,name='bladeLight')]
   for k in pos:
    for ch,data in [('rotate',{'value':rot.get(k,0)}),('translate',dict(zip(('x','y'),tr.get(k,(0,0))))),('scale',dict(x=sc.get(k,1),y=sc.get(k,1)))]:
     tracks.setdefault(k,{}).setdefault(ch,[]).append(dict(time=sec,**{name:round(float(val),5) for name,val in data.items()}))
  for k in list(tracks):
   for ch,keys in list(tracks[k].items()):
    if all(v==(1 if ch=='scale' else 0) for a in keys for name,v in a.items() if name!='time'):del tracks[k][ch]
    else:tracks[k][ch]=[a for m,a in enumerate(keys) if m in (0,len(keys)-1) or any(keys[m-1][name]!=v or keys[m+1][name]!=v for name,v in a.items() if name!='time')]
   if not tracks[k]:del tracks[k]
  anim[key]=dict(bones=tracks,slots=fx)
 rig=dict(skeleton=dict(hash=f'story3-{n}',spine='4.2.43'),bones=bones,slots=slots,skins=[dict(name='default',attachments=skin)],animations=anim)
 (out/'rig.json').write_text(json.dumps(rig,separators=(',',':')))
 if special:
  (out/'qa.json').write_text('{}')
 if n==34:
  (out/'qa.json').write_text('{}')
 for key in acts:
  if (out/key).exists():shutil.rmtree(out/key)
 with tempfile.TemporaryDirectory() as tmp:render(out,Path(tmp),{k:dict(duration=v,loop=k in ('Idle','Move') or ('Gong' in k and not special),mode='bones') for k,v in acts.items()},ss=2,camera=.65,only=({k for k in acts if k.startswith("S") or k=="Die"} if "--die" not in sys.argv else {"Die"}) if special else {"Move"} if "--move-only" in sys.argv else None)
if __name__=='__main__':make(int(sys.argv[1]))
