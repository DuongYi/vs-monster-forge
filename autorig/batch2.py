"""Five field monsters. One setup sprite per monster. Coordinates are artwork pixels."""
from standard import *
from math import sin,cos,pi,radians,atan2,degrees
D=ROOT.parent/'workspace/autorig/batch2'
acts={'Idle':1.6,'Move':.96,'Attack_1':.64,'Attack_2':.76,'S1_Gong':.6,'S1_Tung':.46,'S2_Gong':.6,'S2_Tung':.46,'Die':1.54}
def make(n):
 i=n-53;out=D/str(n);out.mkdir(parents=True,exist_ok=True)
 src=next((ROOT.parents[1]/'fights-break-sphere-client/Assets/Monster').glob(f'{n} */1.png'))
 im=cv2.cvtColor(cv2.imread(str(src),-1),cv2.COLOR_BGRA2RGBA)
 original=im.copy()
 X=[251.5,254.65,257.95,230.35,242][i]
 bones=[dict(name='root')];pos={'root':(X,494)};pieces={}
 def bone(k,p,x,y):
  xx,yy=pos[p];pos[k]=(x,y);bones.append(dict(name=k,parent=p,x=x-xx,y=yy-y))
 def cut(k,pts):
  mask=cv2.fillPoly(np.zeros(im.shape[:2],np.uint8),[np.int32(pts)],1)>0
  pieces[k]=np.where(mask[:,:,None],im,0);im[mask]=0
 def joint(k,x,y,r,c):
  layer=pieces[k];b=np.zeros_like(im)
  for size,scale in [(r,0.32),(r-2,1),(int(r*.62),1.14)]:
   cv2.circle(b,(x,y),size,tuple(int(v*scale) for v in c)+(255,),-1,cv2.LINE_AA)
  m=layer[:,:,3]<24;layer[m]=b[m]
 hipY=[386,392,423,371,383][i];bone('hip','root',X,hipY);bone('body','hip',X,hipY-12)
 if n!=55:bone('head','body',*[ (241,299),(267,303),(),(232,275),(262,343)][i])
 arms=[[(194,329,170,348),(288,330,319,342)],[(215,322,181,358),(309,327,329,362)],[(174,365,147,390),(347,383,365,403)],[(189,306,183,348),(256,317,272,351)],[(213,356,193,371),(296,351,315,363)]][i]
 for j,(x,y,u,v) in enumerate(arms):
  bone('arm'+str(j),'body',x,y);bone('hand'+str(j),'arm'+str(j),u,v)
 if n==53:
  cut('head',[(100,130),(390,130),(390,279),(301,300),(250,308),(194,301),(100,281)])
  cut('hand0',[(84,301),(163,307),(182,328),(199,356),(193,390),(171,413),(85,426)])
  cut('hand1',[(308,272),(403,272),(403,393),(331,386),(311,358),(316,333)])
  cut('arm0',[(145,299),(191,305),(205,339),(202,363),(161,375)])
  cut('arm1',[(271,305),(301,300),(329,324),(324,373),(296,365),(274,345)])
  bone('knot','hip',238,381);cut('knot',[(230,377),(243,378),(254,442),(228,443)])
 elif n==54:
  for j,(x,y) in enumerate([(149,389),(369,397)]):bone('flame'+str(j),'hand'+str(j),x,y)
  cut('head',[(130,132),(375,140),(377,312),(308,315),(240,303),(135,296)])
  cut('flame0',[(100,335),(153,333),(173,372),(180,390),(120,395)])
  cut('flame1',[(349,349),(402,348),(398,440),(370,432),(364,394)])
  cut('hand0',[(99,355),(165,340),(200,359),(205,391),(207,436),(186,464),(100,462)])
  cut('hand1',[(317,361),(349,346),(392,416),(362,461),(322,453),(319,429),(307,404)])
  cut('arm0',[(143,299),(224,298),(241,318),(230,344),(207,370),(195,389),(144,374)])
  cut('arm1',[(304,310),(352,332),(352,386),(312,382)])
 elif n==55:
  cut('hand0',[(74,370),(134,381),(155,379),(189,403),(195,448),(151,470),(74,451)])
  cut('arm0',[(80,341),(126,330),(184,354),(203,398),(181,425),(82,417)])
  cut('hand1',[(363,389),(421,382),(421,460),(353,455),(345,424)])
  cut('arm1',[(361,354),(412,377),(398,437),(351,450),(323,427),(346,405)])
 elif n==56:
  bone('hair','head',237,187)
  cut('hair',[(140,130),(268,120),(253,184),(220,199),(181,229),(148,219)])
  cut('head',[(145,128),(330,131),(330,289),(246,286),(210,265),(166,267)])
  cut('hand1',[(262,347),(370,315),(368,385),(277,396),(262,368)])
  cut('arm1',[(244,290),(292,320),(287,363),(264,367),(250,341)])
  cut('hand0',[(152,346),(185,338),(199,350),(204,400),(156,399)])
  cut('arm0',[(148,269),(203,270),(225,296),(206,336),(192,353),(151,351)])
  bone('coat','hip',213,364);cut('coat',[(142,388),(197,393),(216,365),(232,369),(208,431),(148,476)])
  bone('wand','hand1',284,374);wand=pieces['hand1'];m=np.indices(wand.shape[:2])[1]>290;pieces['wand']=np.where(m[:,:,None],wand,0);wand[m]=0
 else:
  bone('tail','hip',252,405);bone('tip','tail',215,441);bone('crown','head',240,271)
  cut('tip',[(159,433),(224,436),(276,448),(280,499),(166,499)])
  cut('tail',[(174,405),(246,405),(288,413),(267,448),(169,448)])
  cut('hand0',[(138,349),(189,351),(207,366),(199,381),(214,404),(131,412)])
  cut('arm0',[(156,349),(197,340),(225,352),(231,380),(201,399),(166,386)])
  cut('hand1',[(310,337),(380,324),(378,397),(312,392),(308,368)])
  cut('arm1',[(288,350),(331,325),(329,374),(292,378)])
  cut('crown',[(125,180),(370,180),(338,273),(297,257),(242,279),(176,277)])
  cut('head',[(128,208),(357,218),(356,332),(292,354),(254,353),(210,339),(128,354)])
 legs=[[(207,414,192,442,183,466),(296,414,308,440,318,466)],[(236,421,219,448,209,470),(290,422,296,450,299,470)],[(222,440,211,457,206,476),(299,440,306,457,311,474)],[(201,427,193,454,185,477),(248,427,251,455,256,476)],[]][i]
 for j,(x,y,u,v,w,z) in enumerate(legs):
  k=str(j);bone('leg'+k,'hip',x,y);bone('shin'+k,'leg'+k,u,v);bone('foot'+k,'shin'+k,w,z)
  l,r=(85,int(X)) if not j else (int(X),400)
  for name,top in [('foot',z-3),('shin',v-4),('leg',y-5)]:cut(name+k,[(l,top),(r,top),(r,500),(l,500)])
 pieces['body']=im
 # Overlap seams under adjacent parts at the joint, retaining original shading.
 for k,layer in pieces.items():
  radius=12 if n==57 else 7 if k in ('body','leg0','leg1','arm0','arm1') else 0
  if not radius:continue
  alpha=layer[:,:,3]
  mask=(cv2.dilate(alpha,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(radius*2+1,)*2))>100)&(alpha<10)
  layer[mask]=original[mask]
 c=[(144,81,44),(64,44,42),(68,46,51),(91,55,36),(241,102,12)][i]
 for j,(x,y,u,v) in enumerate(arms):
  r=[16,17,23,13,13][i];joint('arm'+str(j),u,v,r,c);joint('arm'+str(j),x,y,r-3,c);joint('hand'+str(j),u,v,r-2,c)
 for j,(x,y,u,v,w,z) in enumerate(legs):
  r=[16,17,23,13][i];joint('leg'+str(j),x,y,r-3,c);joint('leg'+str(j),u,v,r,c);joint('shin'+str(j),w,z,r-2,c)
 color=[(255,207,106),(255,95,22),(246,48,45),(255,151,50),(255,218,48)][i]
 for j in range(4):
  k='fx_'+str(j);bone(k,'root',X,357);buf=np.zeros((200,200,4),np.uint8)
  for width,col in [(12,(*color,58)),(5,(*color,192)),(2,(255,243,178,255))]:
   if i in (0,3):
    for radius in (68,82):cv2.ellipse(buf,(100,100),(radius,43+j*11),-38+24*j,-72,67+i*16,col,width,cv2.LINE_AA)
   for h in range(6+j):
    a=2*pi*h/(6+j)+.34*j;pts=[(int(100+r*cos(a+b)),int(100+r*sin(a+b))) for r,b in [(28,0),(55,.09),(49,.17),(87,.22+i*.06)]]
    cv2.polylines(buf,[np.int32(pts)],False,col,width,cv2.LINE_AA)
  pieces[k]=buf
 page=np.zeros((1024,1024,4),np.uint8);atlas='rig.png\nsize:1024,1024\nfilter:Linear,Linear\npma:false\n';slots=[];skin={}
 x=y=3;row=0
 order='tail tip leg1 shin1 foot1 leg0 shin0 foot0 arm1 flame1 hand1 wand body coat knot hair crown head arm0 flame0 hand0 fx_0 fx_1 fx_2 fx_3'.split()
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
 hull={}
 for k,buf in pieces.items():
  if k.startswith('fx'):continue
  yy,xx=np.where(buf[:,:,3]>85);u,v=pos[k];hull[k]=cv2.convexHull(np.float32(np.stack([xx-u,v-yy],1))).reshape(-1,2).T
 def R(a):
  a=radians(a);return np.array([[cos(a),-sin(a)],[sin(a),cos(a)]])
 if n!=57:
  skin['foot0']['forward']=dict(skin['foot1']['foot1'],path='foot1')
 poses=np.array(read(ROOT/'batch2_poses.json')[str(n)]);anim={}
 for key,d in reversed(acts.items()):
  tracks={};fx={};walk=key=='Move';gong='Gong' in key;loop=key in ('Idle','Move') or gong;dead=key=='Die'
  j=int(key[-1])-1 if key.startswith('Attack') else int(key[1])+1 if key.startswith('S') else -1
  for f in range(round(50*d)+1):
   sec=round(f/50,5);t=sec/d;q=sin(t*2*pi);phase=t*2*pi
   def ease(a,b):
    v=min(1,max(0,(t-a)/(b-a)));return v*v*(3-2*v)
   x=y=lean=head=w=h=0;rot={};tr={};sc={}
   if j>=0:
    contact=(.25 if j==1 else .30 if j==0 else .20)/d
    pre=[.15,.13,0,0][j]/d
    w=1+.03*q if gong else (ease(0,pre) if pre else 1)-ease(pre,contact)
    h=0 if gong else ease(pre,contact)-ease(contact+.06,1)
    x,y,lean,head,a,b,c1,c2=poses[j,0]*w+poses[j,1]*h
    rot.update(arm0=a,hand0=b,arm1=c1,hand1=c2)
    rot['wand']=[12,64,-42,37][j]*w+[6,-68,26,-65][j]*h
    if n==57:y+=15*(w+h);head*=.38
    if n in (53,54,55,56) and j==0:
     tr['arm0']=(35*h,0)
    if n==56:rot['wand']+=10*h
   elif dead:
    recoil=ease(0,.15)-ease(.15,.33);drop=ease(.16,.58);fall=ease(.4,.82);bounce=ease(.82,.9)-ease(.9,1)
    x=-12*recoil-13*drop+17*fall
    lean=11*recoil-[18,24,11,22,32][i]*drop-[69,65,60,66,49][i]*fall+3*bounce
    head=9*recoil-19*ease(.53,.92)+6*fall
    rot.update(arm0=16*drop+42*fall,arm1=22*drop+[23,106,85,121,52][i]*fall,hand0=20*drop-32*fall,hand1=22*drop-26*fall,wand=-55*fall)
    if n==57:
     y=-79*drop-13*fall
     for k in pieces:
      if not k.startswith('fx'):fx.setdefault(k,{'alpha':[]})['alpha'].append(dict(time=sec,value=round(1-ease(.68,1),4)))
   else:
    y=(9*q+12 if n==57 else -4-3*cos(2*phase-.5) if walk else 0)
    if not walk:tr['body']=(0,1.8*(1-cos(phase)))
    lean=([-3,-6,-4,-8,-16][i]+1.3*cos(phase) if walk else .48*q)
    head=-.6*q if not walk else -.9*cos(phase)
    swing=[12,25,14,31,19][i]*cos(phase) if walk else 3*q
    rot.update(arm0=-swing,arm1=swing,hand0=-.24*swing,hand1=.28*swing,wand=-.62*swing)
   rot.update(body=lean,head=head)
   wave=q if loop else w-h if not dead else fall
   rot.update(knot=wave*9,hair=-12*wave,coat=-8*wave,tail=-11*wave,tip=15*sin(phase-.75) if loop else 14*wave,crown=3*wave)
   for m in range(2):
    rot['flame'+str(m)]=10*sin(phase+m) if loop else 12*wave
   for m,(lx,ly,u,v,z,r) in enumerate(legs):
    k=str(m);leg='leg'+k;shin='shin'+k;foot='foot'+k
    if dead:
     rot[leg]=(-42 if not m else 27)*drop+(-21 if not m else 40)*fall
     rot[shin]=(-16 if not m else 8)*drop;rot[foot]=(-5 if not m else 5)*fall
     continue
    if key=='Idle':continue
    if walk:
     phase1=(t+.5*m)%1;v1=max(0,phase1*2-1);s=sin(pi*v1)**2
     dx=[46,38,32,43][i]*(1-4*phase1+4*(3*v1*v1-2*v1**3))+(6 if m else -6)
     roll=6*max(0,1-min(phase1,1-phase1)/.10)**2-13*sin(pi*min(1,max(0,(phase1-.405)/.35)))**2
     lift=[14,16,10,18][i]*s
     a=degrees(atan2(dx,r-ly+17))+15*s+6+(9 if not m else -9)
     b=-12-31*s
    else:
     dx=z-X-x;lift=0;roll=0;a=-x*.72-y*.75;b=1.1*y
    rot[leg]=a;rot[shin]=b;rot[foot]=roll-a-b
    tip=R(a)@[u-lx,ly-v]+R(a+b)@[z-u,v-r]
    tr[leg]=(dx-(lx-X)-tip[0],ly-494-y+lift-(R(roll)@hull['foot1' if walk else foot])[1].min()-tip[1])
   tr['hip']=(x,y)
   world={'root':(np.eye(2),np.zeros(2))};low=999
   for b in bones[1:]:
    k=b['name'];M,T=world[b['parent']];V=T+M@(np.array([b['x'],b['y']])+tr.get(k,(0,0)));A=M@R(rot.get(k,0));world[k]=(A,V)
    if k in hull:low=min(low,V[1]+(A@hull[k])[1].min())
   if dead and n==57:tr['hip']=(x,y+max(0,-low))
   if dead and n!=57:
    floors={k:world[k][1][1]+(world[k][0]@v)[1].min() for k,v in hull.items()}
    core=min(floors.get('head',999),floors['body'])
    settle=ease(.36,.83)
    dy=-low*ease(0,.16)*(1-settle)-(core-3)*settle
    tr['hip']=(x,y+dy)
    if n==56:tr['coat']=(0,max(0,-floors['coat']-dy))
    for side in ('0','1'):
     for group,anchor in [(['arm'+side,'hand'+side]+(['wand'] if side=='1' and n==56 else []),'arm'+side),(['leg'+side,'shin'+side,'foot'+side],'leg'+side)]:
      gap=min(floors[k] for k in group)+dy
      shift=max(0,-gap)-max(0,gap)*settle
      tr[anchor]=R(-lean if anchor.startswith('arm') else 0)@[0,shift]
   if walk and n!=57:
    fx['foot0']={'attachment':[{'time':0,'name':'forward'}]}
   if j>=0:
    k='fx_'+str(j);target='wand' if n==56 and j else 'hand'+str(j%2)
    A,V=world[target];point=V+A@([48,17] if target=='wand' else [(-18 if not j%2 else 17),-19])
    tr[k]=point-[0,137];rot[k]=lean+36*w-55*h;sc[k]=.25+.26*w+(.64 if j<2 else .95)*h
    fx.setdefault(k,{'alpha':[]})['alpha'].append(dict(time=sec,value=round(.15*w+.63*h,5)))
   for k in pos:
    for ch,data in [('rotate',{'value':rot.get(k,0)}),('translate',dict(zip(('x','y'),tr.get(k,(0,0))))),('scale',dict(x=sc.get(k,1),y=sc.get(k,1)))]:
     tracks.setdefault(k,{}).setdefault(ch,[]).append(dict(time=sec,**{name:round(float(val),5) for name,val in data.items()}))
  for k in list(tracks):
   for ch,keys in list(tracks[k].items()):
    if all(v==(1 if ch=='scale' else 0) for a in keys for name,v in a.items() if name!='time'):del tracks[k][ch]
    else:tracks[k][ch]=[a for m,a in enumerate(keys) if m in (0,len(keys)-1) or any(keys[m-1][name]!=v or keys[m+1][name]!=v for name,v in a.items() if name!='time')]
   if not tracks[k]:del tracks[k]
  anim[key]=dict(bones=tracks,slots=fx)
 rig=dict(skeleton=dict(hash=f'field-{n}',spine='4.2.43'),bones=bones,slots=slots,skins=[dict(name='default',attachments=skin)],animations=anim)
 (out/'rig.json').write_text(json.dumps(rig,separators=(',',':')))
 for key in acts:
  if (out/key).exists():shutil.rmtree(out/key)
 with tempfile.TemporaryDirectory() as tmp:render(out,Path(tmp),{k:dict(duration=v,loop=k in ('Idle','Move') or 'Gong' in k,mode='bones') for k,v in acts.items()},ss=2,camera=.92)
if __name__=='__main__':make(int(sys.argv[1]))
