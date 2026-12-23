import motion789 as motion
from wave7_v3 import *
import copy
from wave7_v2 import rot,angle,smooth
source=D
D=D.parent/'batch7-v3-full'
def run(n):
 H,S,U=(n==x for x in names);idx=list(names).index(n)
 d=D.parent/'fix789'/(['61_Ho','61_Soi','61_Ung'][idx]);d.mkdir(exist_ok=True,parents=True)
 left,right,rows=layout(n)
 orig=source/n;parts=D.parent/'batch7-v2'/n
 r=read(orig/'rig.json');base=read(parts/'rig.json')
 skin=r['skins'][0]['attachments'];atlas=(orig/'rig.atlas.txt').read_text()
 for src,dest in [(orig/'rig.png','rig.png'),(parts/'rig.png','joints.png'),(parts/'reference.png','reference.png'),(parts/'fx.png','fx.png')]:shutil.copyfile(src,d/dest)
 extra=(parts/'rig.atlas.txt').read_text().replace('rig.png','joints.png')
 for k in ['head','chest','belt','thigh','shin','front','plume','side','back','extra','upper','palm','fore','tool','flat','push']:
  extra=extra.replace('\n'+k+'\n','\nj_'+k+'\n')
 atlas+='\n'+extra
 data=np.asarray(ref).astype(float);fg=((data[:,:,0]-data[:,:,2]>-8)|(data[:,:,0]>43)).astype('uint8')
 fg[:120]=0;fg[:, :left]=0;fg[:,right:]=0
 fg=cv2.morphologyEx(fg,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
 images={};reg={}
 def path(raw):
  mask=np.zeros_like(fg);cv2.fillPoly(mask,[np.array(raw.split(),np.int32).reshape(-1,2)],1)
  return mask
 def sprite(key,raw,anchor,exclude=[]):
  mask=path(raw)*fg
  if key in ('sash','outer','brush','hair','flight','apron','bib','arrows'):
   mask*=1-path(paths[n][0][1])
  if key=='brush':mask*=1-path('724 492 852 505 849 621 742 608')
  if key=='flight':mask*=1-path('1311 451 1353 391 1412 324 1440 466 1367 575 1332 486')
  if key=='hair' and H:mask*=1-path('147 421 265 382 296 498 284 570 210 610 154 551')
  if key=='outer' and U:mask*=1-path('1335 417 1435 422 1438 526 1351 548')
  if key=='sash' and H:mask*=1-path('234 439 268 450 276 531 243 581')
  if key=='bib' and H:mask*=1-path('403 307 461 331 456 367 410 363')
  for ex in exclude:mask*=1-path(ex)
  x,y,w,h=cv2.boundingRect(mask);p=ref.crop((x,y,x+w,y+h));p.putalpha(Image.fromarray(mask[y:y+h,x:x+w]*255))
  images[key]=p;reg[key]=(w*.55,h*.55,(anchor[0]-x)/w,(anchor[1]-y)/h)
 def pt(k):return rows[k][1:3]
 hipx,hipy=pt('hip')
 def offset(k,parent):
  x,y=pt(k);a,b=pt(parent);return complex(x-a,b-y)*.55
 skull=['272 202 331 182 407 190 457 225 453 353 419 370 360 343 308 300 269 316 217 281',
 '850 285 922 225 991 176 1087 264 1089 333 1053 337 1016 347 1007 372 957 374 915 347 884 346',
 '1370 124 1604 123 1604 246 1540 261 1566 309 1520 308 1460 253 1413 241'][idx]
 sprite('face',skull,pt('head'))
 chest=['243 309 325 291 442 349 455 405 421 476 364 483 284 482 243 407',
 '799 288 875 282 1028 325 1026 414 1005 478 835 474 787 409',
 '1341 285 1448 227 1555 263 1605 331 1605 396 1576 425 1400 456 1341 388'][idx]
 sprite('bib',chest,pt('chest'),[skull])
 cloth=['181 612 254 485 358 494 329 642 217 621 171 650','761 646 834 502 946 509 906 645 835 628','1314 662 1418 443 1521 445 1444 689'][idx]
 panel=['330 699 380 513 399 513 427 663','895 697 966 513 986 525 1010 670','1481 700 1522 455 1554 447 1617 663'][idx]
 sprite('apron',panel,pt('hip'))
 sprite('outer',cloth,pt('hip'),[paths[n][0][1]])
 sprite('sash',rows['belt'][3],pt('hip'))
 if U:
  sprite('pendant',rows['tassel'][3],pt('tassel'))
  sprite('flight','1150 235 1300 207 1408 246 1394 345 1291 523 1240 724 1152 670',pt('wing'))
  sprite('arrows',rows['quiver'][3],pt('quiver'))
 if H:
  sprite('hair','43 111 374 101 386 213 313 297 248 357 163 467 158 542 143 658 42 682',pt('mane'))
 if S:
  sprite('hair','666 120 996 112 990 207 908 307 824 395 717 413 649 321',pt('mane'))
  sprite('brush','606 515 765 531 784 654 724 747 602 731',pt('tail'))
 if not H:sprite('plait',rows['braid'][3],pt('braid'))
 if not S:
  sprite('implement',('433 125 630 124 630 463 541 453 536 787 493 787 495 395 465 317 458 256 423 231' if H else '1619 147 1749 145 1749 690 1610 708 1616 641 1649 498 1672 395 1642 319'),(520,440) if H else (1679,462),[paths[n][1][1]])
 rest=Image.open(ROOT/'elder7rest.png').convert('RGBA');w,h=rest.size
 rest=rest.crop((idx*w//3,0,(idx+1)*w//3,h));images['sleep']=rest.crop(rest.getchannel('A').point(lambda x:255 if x>90 else 0).getbbox())
 atlas+='\nwardrobe.png\nsize:2048,2048\nfilter:Linear,Linear\npma:false\n'
 page=Image.new('RGBA',(2048,2048));X=Y=3;line=0
 for key,img in sorted(images.items(),key=lambda j:-j[1].height):
  w,h=img.size
  if X+w>=2046:X=3;Y+=line+6;line=0
  assert Y+h<2046
  page.paste(img,(X,Y));atlas+=f'{key}\nbounds:{X},{Y},{w},{h}\n';X+=w+6;line=max(line,h)
 page.save(d/'wardrobe.png');(d/'rig.atlas.txt').write_text(atlas)
 old=[s['name'] for s in r['slots']];new={}
 def slot(k,b,part,*dims):
  dims=dims or reg[part]
  w,h,x,y=dims;L=-w*x;T=h*y
  if k not in new:
   new[k]=part;r['slots'].append(dict(name=k,bone=b));skin[k]={}
  skin[k][part]=dict(type='mesh',vertices=[L,T,L+w,T,L+w,T-h,L,T-h],uvs=[0,0,1,0,1,1,0,1],triangles=[0,1,2,2,3,0],width=w,height=h,hull=0)
 def add(k,p):r['bones'].append(dict(name=k,parent=p))
 if not S:add('grip','hand1');add('tip','grip')
 for j in range(12):add('fx_'+str(j),'root')
 if U:
  for j in [-1,1]:add('cord'+str(j),'grip')
  slot('feathers','wing','flight');slot('bolts','quiver','arrows')
 else:
  slot('maneFill','mane','j_plume' if H else 'j_extra',148,242 if H else 139,.87,.24)
  slot('locks','mane','hair')
  if S:slot('tailBack','tail','j_plume',136,153,.84,.19);slot('tailFace','tail','brush')
 slot('inner','lining','j_back',150,96,.5,.11)
 for i in '10':
  slot('upperLeg'+i,'thigh'+i,'j_thigh',73,99,.52,.16)
  slot('lowerLeg'+i,'shin'+i,'j_shin',49,89,.5,.15)
  for part,w,h,x,y in [('j_flat',76,49,.32,.55),('j_push',65,64,.29,.52),('land',74,48,.32,.55)]:
   key='paw'+i;slot(key,'foot'+i,part,w,h,x,y)
   if part=='land':skin[key][part]['path']='j_flat'
 for i in '10':
  if i=='0':
   slot('core','chest','j_chest',128,109,.52,.92)
   slot('chestDress','chest','bib')
   slot('farSkirt','farFlap','j_side',-87,101,.5,.12)
   slot('innerSkirt','front','j_back',162,101,.5,.1)
   slot('foldCover','nearFlap','j_side',99,95,.88,.06)
   slot('skirt','nearFlap','outer');slot('center','front','apron')
   slot('waist','belt','sash')
   if U:slot('knot','tassel','pendant')
   slot('neckFill','head','j_head',65,58,.53,.52)
   slot('expression','head','face')
   slot('expression','head','sleep',131 if not U else 119,113,.48,.69)
   if not H:slot('braided','braid','plait')
  slot('shoulder'+i,'arm'+i,'j_upper',80,87,.51,.24)
  slot('cuff'+i,'fore'+i,'j_fore',58,73,.5,.19)
  if i=='1' and not S:
   slot('handle','grip','j_tool',19,83,.5,.5)
   skin['handle']['j_tool']['uvs']=[.24,.45,.46,.45,.46,.65,.24,.65] if H else [.56,.45,.84,.45,.84,.55,.56,.55]
   slot('weaponSkin','grip','implement')
   if U:
    for j in [-1,1]:slot('string'+str(j),'cord'+str(j),'line',1.5,1,.5,0)
  key='glove'+i;part='nearRef' if i=='0' else 'farRef'
  slot(key,'hand'+i,part,1,1,0,0);skin[key][part]=base['skins'][0]['attachments']['hand'+i][part]
  if i=='1' and not S:
   slot(key,'hand1','j_palm',42,44,.46,.20)
  if U and i=='0':slot(key,'hand0','pinch',51,35,.18,.5)
 if not S:
  for oldk in ['handle','weaponSkin']:
   k='lost'+oldk;new[k]=None
   r['slots'].append(dict(name=k,bone='grip'));skin[k]=copy.deepcopy(skin[oldk])
 for j in range(12):
  key='fx_'+str(j);slot(key,key,'ring' if j<3 else ('arrow' if U else 'slash') if j<6 else 'spark',1,1,.5,.5)
 parents={b['name']:b.get('parent') for b in r['bones']}
 restpos={b['name']:complex(b.get('x',0),b.get('y',0)) for b in r['bones']}
 qa={'Idle':dict(duration=[2.24,2,2.4][idx],loop=True,mode='spine')}
 for action,N in dict(Move=[66,56,62][idx],Attack_1=52,Attack_2=58,Skill1=84,Skill2=84,Skill3=84,Skill4=84,Die=106).items():
  walk=action=='Move';dead=action=='Die';on=not(walk or dead);m=int(action[-1])-1+(2 if action.startswith('Skill') else 0) if on else 0
  anim=dict(bones={},slots={k:dict(attachment=[]) for k in old+list(new)});hit=40 if m>=2 else 22+4*m
  for f in range(N+1):
   T=f/50;t=tau*f/N;P={'root':(0j,0)};visible=dict(new)
   def E(a,b):return smooth((f-a)/(b-a))
   def pulse(a,b,c,d):return E(a,b)-E(c,d)
   def bone(k,z,A=0,scale=None):
    p,b=P[parents[k]];P[k]=(z,A);v=(z-p)*rot(-b)-restpos[k]
    tr=anim['bones'].setdefault(k,dict(translate=[],rotate=[]));tr['translate'].append(dict(time=T,x=round(v.real,4),y=round(v.imag,4)));tr['rotate'].append(dict(time=T,value=round(A-b,4)))
    if scale:tr.setdefault('scale',[]).append(dict(time=T,x=max(.001,scale[0]),y=max(.001,scale[1])))
   wind=pulse(0,hit-14,hit-11,hit) if on else 0
   strike=pulse(hit-10,hit,hit+5,N) if on else 0
   follow=pulse(hit-7,hit+4,hit+9,N) if on else 0
   landAt=[36,32,40][idx];impactAt=landAt+[29,27,32][idx]
   knee=E(8,landAt) if dead else 0;fall=E(landAt+2,impactAt) if dead else 0
   stagger=pulse(0,10,12,32) if dead else 0
   reach=[[17,32,32,4,17,25],[45,31,50,0,28,41],[4,32,7,0,40,2]][idx][m]
   jump=([0,0,39,0,0,0] if not U else [0,9,33,0,65,18])[m]*wind
   hip=complex(-16*wind+reach*strike-23*stagger-27*knee+27*fall,(783-hipy)*.55-3*cos(2*t-.4)*walk-12*wind-13*strike+jump)
   span=[70,68,82][idx]
   if dead:
    # Fold over the knees, then let the shoulders settle after contact.
    restY=span+31
    hip=complex(hip.real+16*fall,hip.imag*(1-knee)+restY*knee+(53-restY)*fall+4*pulse(impactAt,impactAt+4,impactAt+4,impactAt+13))
   if walk:hip=complex(0,min(hip.imag,22+2*span-7)-1.3*cos(2*t))
   if on:
    hip=complex(hip.real,min(hip.imag,22+jump+sqrt((2*span-1)**2-(24+abs(hip.real))**2)))
   lean=10*wind+[-13,-24,-34,17,-7,-19][m]*strike+17*stagger-20*knee-66*fall+1.8*walk*sin(t)
   if U:lean+=12*strike
   if dead:lean+=5*pulse(impactAt,impactAt+5,impactAt+6,impactAt+14)
   bone('hip',hip)
   centerTorso=hip+offset('chest','hip')*rot(lean)+14j*fall
   bone('chest',centerTorso,lean)
   def target(k):return centerTorso+offset(k,'chest')*rot(lean)
   head=target('head')+complex(0,18*fall)
   bone('head',head,lean*.78-8*knee+9*pulse(landAt+3,impactAt-4,impactAt-4,impactAt+5)*dead-7*fall+(-8 if m!=3 else 12)*strike)
   if dead and f>25:
    visible['expression']='sleep';visible['neckFill']=None
    if not H:visible['braided']=None
   drag=-8*follow+4*wind+walk*(3*sin(t-.85)-4)
   if U:
    bone('wing',target('wing'),drag-37*wind-22*strike-65*fall-25*knee*(1-fall),(1-.31*fall,1-.38*fall-.1*knee*(1-fall)))
    bone('quiver',target('quiver'),lean)
   else:
    bone('mane',target('mane'),lean*.48+drag-19*fall,(1,1-.42*fall))
    if S:bone('tail',hip+offset('tail','hip')+29j*fall+20j*knee*(1-fall),drag+7*sin(t)*(not dead)-45*fall-26*knee*(1-fall),(1,1-.32*fall-.17*knee*(1-fall)))
   if not H:bone('braid',head+offset('braid','head')*rot(P['head'][1]),lean*.68+drag)
   bone('lining',hip,-83*fall,(1-.5*fall,1-.2*knee))
   for i in [1,0]:
    suf=str(i);sg=2*i-1;ph=(f/N+i*.5)%1;sw=max(0,2*ph-1)
    L=[70,68,82][idx]
    a=hip+sg*(9 if walk else 30)
    step=pulse(hit-14,hit-2,hit+7,N-2) if on and i else 0
    toe=-9*(not i)*strike-7*sin(tau*step)
    b=complex(sg*54+step*reach,22+jump+15*sin(pi*step)**2+motion.sole(toe,16,39,22))
    if walk:
     b,toe=motion.gait(ph,82,22,16)
     b+=sg*8
     visible['paw'+suf]='j_flat'
    if dead:
     a=hip+sg*(30-12*knee)
     j,b,toe=motion.fold(a,b,L,i,knee,fall,22)
    else:j,b=motion.solve(a,b,L)
    bone('thigh'+suf,a,angle(j-a));bone('shin'+suf,j,angle(b-j));bone('foot'+suf,b,toe)
   for k,A in [('nearFlap',drag),('front',drag*.56),('farFlap',drag*.32)]:
    bone(k,hip+(43 if k=='farFlap' else 0)*rot(-83*fall),A-(78 if k=='nearFlap' else 88)*fall+9*dead*pulse(landAt,impactAt-3,impactAt,impactAt+9),(1-.48*fall,1-.24*knee))
   bone('belt',hip,-84*fall,(1-.48*fall,1))
   if U:bone('tassel',hip+offset('tassel','hip')*rot(-84*fall)+26j*fall+10j*knee*(1-fall),drag-81*fall)
   for i in [1,0]:
    suf=str(i);sh=target('arm'+suf)+complex(-12,42 if i else 14)*fall
    A0,B0=((18,38) if i else (-33,9)) if S else ((8,100 if H else 87) if i else (-30,16 if H else 6))
    A=A0+walk*(4 if i and not S else 19)*cos(t)*(1 if i else -1)
    B=B0+walk*(3 if i and not S else 12)*cos(t-.32)*(1 if i else -1)
    if U:
     A+=(34 if i else 18)*wind+(50 if i else -5)*strike;B+=(-10 if i else 80)*strike
    elif H and i:
     A+=[41,18,70,32,54,12][m]*wind+[31,60,49,42,60,31][m]*strike
     B+=43*wind+[-21,-10,-35,26,14,-17][m]*strike
    else:
     strong=(i==m%2 or m>=3)
     A+=(-20 if strong else 14)*wind+([106,66,108,37,128,74][m] if strong else 15)*strike
     B+=([116,26,82,15,45,112][m] if strong else 5)*wind+([55,83,48,113,101,30][m] if strong else -16)*strike
    if dead:
     sh+=1j*(28 if S else 9)*knee*(1-fall)
     brace=pulse(landAt-9,landAt+7,landAt+10,impactAt+2)
     A+=(9-A)*knee+((57 if H else 63) if i else -42)*fall+(18 if i else 9)*brace
     B+=(15-B)*knee+(63 if i else -65)*fall+(27 if i else 15)*brace
    if i and not S:
     W=(-5 if H else 0)+2*cos(t)*walk
     W+=([24,61,79,0,45,64][m]*wind-[10,75,115,0,84,32][m]*strike) if H else 6*wind+[0,-18,16,9,-31,24][m]*strike
     if H and (not dead or f<=14):
      y=max(189*cos(radians(W))+7*abs(sin(radians(W))), -162*cos(radians(W))+45*abs(sin(radians(W))))-(complex(23,2)*rot(W)).imag
      B=max(B,degrees(acos(np.clip((sh.imag-53*cos(radians(A))-y)/48,-1,1))))
    if U and not i and on:
     aim=bow+rot(W)*complex(-31-70*pulse(5,hit-6,hit,hit+8),0)-36*rot(W)
     v=aim-sh;v*=min(1,100/max(.1,abs(v)))
     solve=sh+v*(.5+505/(2*max(1,abs(v)**2)))
     joint=solve-1j*v/max(.1,abs(v))*sqrt(max(0,53**2-abs(solve-sh)**2))
     mix=pulse(0,hit-12,hit,hit+10)
     A+=(angle(joint-sh)-A)*mix;B+=((angle(sh+v-joint)-B+180)%360-180)*mix
    elbow=sh-53j*rot(A);wrist=elbow-48j*rot(B)
    bone('arm'+suf,sh,A);bone('fore'+suf,elbow,B);bone('wrist'+suf,wrist,B)
    handAngle=B-B0
    if i and not S:
     release=E(14,35) if dead else 0
     handAngle=W*(1-release)+handAngle*release
    if U and not i and on and 7<=f<hit+3:visible['glove0']='pinch';handAngle=W
    bone('hand'+suf,wrist,handAngle)
    if i and not S:
     grip=wrist+rot(handAngle)*(complex(23,2) if H else complex(27,2))
     grip=grip*(1-release)+complex((147 if H else 118)+18*E(31,49),34+7*pulse(35,39,39,45))*release
     if dead and f>=14:
      visible['glove1']='j_palm'
      for oldk in ['handle','weaponSkin']:
       visible['lost'+oldk]=visible[oldk];visible[oldk]=None
     W+=(-90-W)*release
     if dead:
      low=max(189*cos(radians(W))+5*abs(sin(radians(W))),34*release) if H else max(126*cos(radians(W))-34*sin(radians(W)),28*release)
      grip=complex(grip.real,max(low,grip.imag))
     bone('grip',grip,W);tip=grip+rot(W)*153j;bone('tip',tip,W)
     bow=grip
   if U:
    hold=pulse(5,min(hit-12,22),hit,hit+3) if on else 0
    rest=bow+rot(W)*complex(-31,0)
    if on and f<=hit:
     anchor=wrist+36*rot(handAngle)
     releasePos=rest
     releaseAngle=W
    draw=rest*(1-hold)+(anchor if on else rest)*hold
    for l in [-1,1]:
     end=bow+rot(W)*(complex(-15,155) if l==1 else complex(-34,-124));k='cord'+str(l)
     bone(k,end,angle(draw-end),[1,abs(draw-end)])
   for j in range(12):
    v=0;p=0j;W=0;w=h=1;part='ring' if j<3 else 'slash' if j<6 else 'spark'
    if U and 3<=j<6:part='arrow'
    if on:
     u=E(hit-2,hit+20);burst=pulse(hit-4,hit+1,hit+4,hit+16)
     center=complex([185,186,200,112,210,187][m],[190,146,18,234,251,121][m])
     if H and m in [1,2,4,5]:center=tip
     if H and m==3:center=head+69
     if S:center=P['hand'+str(int(m%2==1))][0]+(98 if m in (2,3,4) else 62)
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
       q=max(0,f-hit-3)/12;W=releaseAngle+(j-4)*(14 if m in [2,5] else 5)*E(hit,hit+5)
       p=(draw if f<hit else anchor+(releasePos-anchor)*E(hit,hit+3))+rot(W)*(77+208*q);h=21;w=154
       v=pulse(6,hit-8,hit+6,hit+14)*(1 if j==4 else E(hit,hit+4)*(m>=2))
      elif H and m in (2,3):v=0
     else:
      W=(j-6)*60+13*m+15*sin(j*3);w=22+11*(j%3);h=7;p=center+rot(W)*(16+54*u+6*(j%3));v=burst*.74
    if U and j>=6 and on:v*=.48
    if dead and j<3:
     q=E(64+j*2,83+j*2);p=complex(78,9+j*6);v=sin(pi*q)*.5;w=253*q;h=27*q
    k='fx_'+str(j);bone(k,p,W,(max(.01,w),max(.01,h)));anim['slots'][k].setdefault('alpha',[]).append(dict(time=T,value=v))
   for k in anim['slots']:
    anim['slots'][k]['attachment'].append(dict(time=T,name=visible.get(k)))
   if dead:motion.drape(r,anim,P,T)
  def split(x,start,end):
   if isinstance(x,dict):return {k:split(v,start,end) for k,v in x.items()}
   return [dict(v,time=round(v['time']-start/50,4)) for v in x if start<=round(v['time']*50)<=end]
  clips=[(action,0,N)] if m<2 else [('S'+action[-1]+'_Gong',0,28),('S'+action[-1]+'_Tung',28,N)]
  for k,a,b in clips:
   clip=split(anim,a,b)
   for slot in clip['slots'].values():
    track=slot['attachment'];slot['attachment']=[v for i,v in enumerate(track) if not i or v['name']!=track[i-1]['name']]
   r['animations'][k]=clip;qa[k]=dict(duration=(b-a)/50,loop=k in ['Idle','Move'],mode='spine')
 import hashlib
 obj=r
 obj['skeleton']['hash']=hashlib.sha256(json.dumps(obj['animations']).encode()).hexdigest()[:24]
 (d/'rig.json').write_text(json.dumps(r,separators=(',',':')))
 only=set(sys.argv[2:]) or None
 if only and not (d/'qa.json').exists():(d/'qa.json').write_text('{}')
 for k in (only or qa):shutil.rmtree(d/k,ignore_errors=True)
 render(d,d,qa,ss=2,camera=.77,only=only)
if __name__=='__main__':run(sys.argv[1])
