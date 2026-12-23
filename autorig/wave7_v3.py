from standard import *
from math import *
from PIL import ImageDraw,ImageFont
from seven_uv import paths
D=ROOT.parent/'workspace/autorig/batch7-v3'
ref=Image.open(ROOT/'sevenReference.png')
names={'Ho':'Xích Lão Hổ','Soi':'Thanh Lão Sói','Ung':'Hoàng Lão Ưng'}
def layout(n):
 # Coordinates in approved 1774 x 887 design. Paint order defines visible ownership.
 rows={}
 def put(k,p,x,y,poly=''):
  rows[k]=(p,x,y,poly)
 if n=='Ho':
  x0,x1=32,629
  put('hip','root',358,502)
  put('chest','hip',358,478)
  put('mane','chest',309,284,'36 95 337 95 323 329 248 435 176 668 38 715')
  put('maneTip','mane',137,459,'37 412 146 466 199 566 177 691 35 706')
  put('lining','hip',336,523,'131 514 433 515 387 697 231 738 141 667')
  for i,x,y,z in [(0,244,590,212),(1,411,586,430)]:
   put('thigh'+str(i),'hip',x,531,f'{x-65} 549 {x+55} 552 {z+65} 696 {z-64} 697')
   put('shin'+str(i),'thigh'+str(i),z,672,f'{z-57} 661 {z+49} 669 {z+47} 753 {z-47} 748')
   put('foot'+str(i),'shin'+str(i),z,738,f'{z-58} 733 {z+42} 729 {z+78} 756 {z+76} 799 {z-58} 795')
  put('farFlap','hip',401,509,'367 494 434 490 493 643 411 669')
  put('nearFlap','hip',311,502,'210 503 365 502 343 644 243 626 164 628')
  put('front','hip',372,510,'353 504 402 503 428 666 334 695 361 600')
  put('belt','hip',356,499,'230 495 294 475 428 482 432 520 393 538 368 533 351 565 278 576 245 555')
  put('arm1','chest',411,388,'418 371 468 390 460 480 431 503 402 475')
  put('fore1','arm1',441,465,'431 442 482 414 510 462 485 503 431 516')
  put('weapon','root',522,780,'424 113 625 114 625 494 549 477 548 796 490 796 492 439 482 405 480 283 453 299 451 204')
  put('ribbon','weapon',530,296,'539 284 629 335 620 477 552 443 560 390')
  put('collar','chest',365,340,'285 302 406 326 453 369 427 448 355 449 327 410 283 415')
  put('head','chest',339,320,'216 294 267 250 323 223 370 193 452 233 452 350 409 371 356 349 302 298 266 311')
  put('arm0','chest',238,362,'105 403 154 347 239 304 294 328 310 391 280 376 232 408 214 474 154 481')
  put('fore0','arm0',197,466,'147 484 168 459 212 458 249 485 250 531 191 557')
 elif n=='Soi':
  x0,x1=603,1150
  put('hip','root',937,511);put('chest','hip',930,482)
  put('tail','hip',824,523,'617 521 788 475 862 551 783 724 673 740 617 710')
  put('tailTip','tail',710,607,'612 617 695 581 761 648 739 737 622 745')
  put('mane','chest',897,309,'660 115 982 103 963 279 814 396 720 492 653 423')
  put('maneTip','mane',763,324,'653 254 765 285 781 409 715 504 645 439')
  put('lining','hip',931,524,'767 520 1023 512 1045 661 874 691 779 665')
  for i,x in enumerate([816,1005]):
   put('thigh'+str(i),'hip',x,542,f'{x-70} 561 {x+60} 540 {x+61} 682 {x-61} 694')
   put('shin'+str(i),'thigh'+str(i),x,668,f'{x-52} 669 {x+50} 659 {x+48} 748 {x-45} 749')
   put('foot'+str(i),'shin'+str(i),x,740,f'{x-71} 733 {x+41} 731 {x+85} 753 {x+85} 798 {x-71} 798')
  put('farFlap','hip',994,512,'965 497 1025 494 1083 634 1015 653')
  put('nearFlap','hip',885,503,'819 487 967 528 906 649 847 628 754 651 786 571')
  put('front','hip',973,527,'947 521 991 513 1014 676 894 697 932 592')
  put('belt','hip',943,495,'834 461 951 470 965 456 983 470 1024 472 1028 513 996 515 972 540 937 512 835 495')
  put('arm1','chest',1002,383,'1015 341 1074 373 1068 462 1035 500 1005 477')
  put('fore1','arm1',1043,477,'1010 469 1043 448 1084 461 1102 510 1050 545 1024 511')
  put('collar','chest',931,345,'837 324 868 302 956 351 1031 339 1027 391 987 447 932 444 897 405 837 378')
  put('head','chest',944,334,'863 298 941 217 991 184 1083 285 1076 365 1028 337 997 373 950 372 896 345')
  put('braid','head',928,220,'942 208 968 213 917 270 901 304 930 346 906 374 844 330 841 314 885 285 907 237')
  put('arm0','chest',806,379,'712 385 756 355 795 340 855 367 871 418 852 408 825 468 736 460')
  put('fore0','arm0',779,435,'726 476 751 437 797 423 824 445 832 496 756 529')
 else:
  x0,x1=1150,1758
  put('hip','root',1507,457);put('chest','hip',1508,426)
  put('wing','chest',1380,271,'1152 151 1360 223 1438 285 1367 538 1216 724 1152 680')
  put('wingMid','wing',1285,365,'1152 373 1273 341 1342 366 1284 609 1244 722 1152 723')
  put('wingTip','wingMid',1236,512,'1152 467 1274 478 1240 719 1152 715')
  put('quiver','chest',1391,297,'1271 125 1365 112 1434 278 1369 319')
  put('lining','hip',1501,478,'1319 531 1588 501 1644 670 1452 690 1302 664')
  for i,x in enumerate([1407,1576]):
   put('thigh'+str(i),'hip',x,538,f'{x-47} 556 {x+49} 552 {x+51} 685 {x-47} 688')
   put('shin'+str(i),'thigh'+str(i),x,669,f'{x-47} 660 {x+40} 657 {x+43} 745 {x-39} 751')
   put('foot'+str(i),'shin'+str(i),x,732,f'{x-87} 742 {x+3} 721 {x+86} 738 {x+88} 799 {x-84} 799')
  put('farFlap','hip',1562,462,'1546 440 1595 450 1660 644 1592 666')
  put('nearFlap','hip',1479,447,'1391 452 1522 445 1448 698 1290 666')
  put('front','hip',1530,450,'1518 452 1556 444 1618 662 1482 701 1462 666')
  put('belt','hip',1512,451,'1427 424 1589 414 1596 459 1556 476 1426 467')
  put('tassel','belt',1552,459,'1527 453 1567 448 1589 603 1532 612')
  put('arm1','chest',1571,332,'1576 326 1623 337 1625 444 1594 476 1573 415')
  put('fore1','arm1',1602,437,'1586 418 1610 394 1653 414 1660 472 1626 503 1599 499')
  put('weapon','hand1',1675,465,'1623 154 1743 147 1744 510 1710 648 1588 715 1611 606 1650 485 1650 404')
  put('collar','chest',1509,292,'1364 314 1433 244 1556 281 1599 323 1594 410 1543 341 1515 392 1478 336 1404 311')
  put('head','chest',1482,268,'1375 128 1597 127 1594 246 1554 253 1561 308 1530 313 1473 253 1409 239')
  put('braid','head',1419,272,'1419 262 1430 288 1388 331 1354 432 1320 481 1290 457 1331 362 1376 287')
  put('arm0','chest',1420,349,'1310 454 1354 404 1370 345 1412 318 1470 341 1443 411 1421 468')
  put('fore0','arm0',1374,448,'1337 452 1372 425 1420 440 1431 512 1352 527')
 for i,(pt,poly) in enumerate(paths[n][:2]):
  put('wrist'+str(i),'fore'+str(i),*pt)
  put('hand'+str(i),'wrist'+str(i),*pt,poly)
 return x0,x1,rows
def run(n):
 d=D/n;d.mkdir(exist_ok=True,parents=True)
 left,right,rows=layout(n)
 center=rows['hip'][1];scale=.55
 img=np.asarray(ref.convert('RGB')).astype(float);h,w=img.shape[:2]
 # Sprite ownership and shared skin weights in source coordinates.
 fg=(img[:,:,0]-img[:,:,2]>-8)|(img[:,:,0]>43)
 fg[:120]=False;fg[793:]=False;fg[:,:left]=False;fg[:,right:]=False
 if n=='Soi':fg[:520,:650]=False
 fg=cv2.morphologyEx(fg.astype('uint8'),cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
 ct,labels,stats,_=cv2.connectedComponentsWithStats(fg)
 fg=np.isin(labels,np.where(stats[:,4]>75)[0][1:])
 if n=='Ho':fg[507:,604:]=False
 if n=='Soi':fg[:480,1139:]=False
 own=np.full((h,w),list(rows).index('chest'),np.int32)
 for i,(k,(p,x,y,poly)) in enumerate(rows.items()):
  if poly:cv2.fillPoly(own,[np.array(poly.split(),np.int32).reshape(-1,2)],i)
 own[~fg]=-1
 bones=[dict(name='root')];points={'root':(center,783)}
 def add(k):
  if k in points:return
  p,x,y,_=rows[k];add(p);points[k]=(x,y)
  bones.append(dict(name=k,parent=p,x=(x-points[p][0])*scale,y=(points[p][1]-y)*scale))
 for k in rows:add(k)
 skin={};slots=[];anim={'bones':{}}
 r=dict(skeleton=dict(hash='molan-idle-v3-'+n,spine='4.2.40'),bones=bones,slots=slots,skins=[dict(name='default',attachments=skin)],animations={'Idle':anim})
 tex=Image.new('RGBA',(2048,2048));atlas='rig.png\nsize:2048,2048\nfilter:Linear,Linear\npma:false\n'
 step=20
 grid=np.zeros((len(rows),h//step+2,w//step+2),float)
 masks={}
 for i,k in enumerate(rows):
  if k.startswith('wrist') or k=='hip':continue
  mask=(own==i).astype(np.uint8)
  if not np.any(mask):continue
  masks[k]=mask
  grid[i,:len(mask[::step]),:len(mask[0,::step])]=cv2.GaussianBlur(mask.astype('float32'),(61,61),12)[::step,::step]
 from functools import lru_cache
 @lru_cache(None)
 def weights(x,y):
  if y>=700:
   anchor='weapon' if n=='Ho' and x>=500 else 'foot0' if x<center else 'foot1'
   px,py=points[anchor]
   return [1,list(points).index(anchor),(x-px)*scale,(py-y)*scale,1]
  m=grid[:,y//step,x//step].copy()
  if not m.any():
   a,b=y//step,x//step;m=grid[:,max(0,a-1):a+2,max(0,b-1):b+2].sum((1,2))
  if not m.any():m[1]=1
  ids=np.argsort(-m)[:4];ids=ids[m[ids]>.015*m.max()]
  vals=[len(ids)]
  for i in ids:
   key=list(rows)[i];px,py=points[key]
   vals.extend([list(points).index(key),(x-px)*scale,(py-y)*scale,float(m[i]/sum(m[ids]))])
  return vals
 X=Y=4;line=0
 for k,mask in masks.items():
  mask=cv2.dilate(mask,np.ones((5,5),np.uint8))*fg
  l,t,W,H=cv2.boundingRect(mask);R=ceil((l+W+1)/step)*step;B=ceil((t+H+1)/step)*step;l=(l-1)//step*step;t=(t-1)//step*step
  W=R-l;H=B-t
  if X+W+4>2048:X=4;Y+=line+6;line=0
  assert Y+H<2048
  part=ref.crop((l,t,R,B));part.putalpha(Image.fromarray(mask[t:B,l:R]*255))
  tex.paste(part,(X,Y));atlas+=f'{k}\nbounds:{X},{Y},{W},{H}\n';line=max(line,H);X+=W+6
  vs=[];uv=[];tri=[];ids={}
  for y in range(t,B,step):
   for x in range(l,R,step):
    if not np.any(mask[y:y+step,x:x+step]):continue
    q=[]
    for u,v in [(x,y),(x+step,y),(x+step,y+step),(x,y+step)]:
     if (u,v) not in ids:
      ids[u,v]=len(ids);vs.extend(weights(u,v));uv.extend([(u-l)/W,(v-t)/H])
     q.append(ids[u,v])
    tri.extend([q[0],q[1],q[2],q[2],q[3],q[0]])
  slots.append(dict(name=k,bone=k,attachment=k))
  skin[k]={k:dict(type='mesh',vertices=vs,uvs=uv,triangles=tri,width=W,height=H,hull=0)}
 N={'Ho':112,'Soi':100,'Ung':120}[n]
 for k in rows:
  a=[];z=[]
  for f in range(0,N+1,2):
   t=tau*f/N
   wave=lambda lag:sin(t-lag)+sin(lag)
   v=0;x=y=0
   if k=='chest':y=2.35*sin(t);v=.63*sin(t)
   if k=='head':v=-1.15*wave(.43);y=.65*wave(.45)
   if k in ('mane','tail','wing'):v=1.6*wave(.6)
   if k in ('wingMid','maneTip','tailTip','wingTip'):v=(3 if k=='tailTip' else 1.5)*wave(1.15)
   if k in ('braid','ribbon','tassel'):v=2.6*wave(.86)
   if k in ('front','nearFlap','farFlap'):v=1.1*wave(.75+list(rows).index(k)*.09)
   if k=='arm0':v=1.5*sin(t)
   if k=='fore0':v=-1.8*wave(.32)
   if k=='arm1':v=-1.3*sin(t)
   if k=='fore1':v=.65*wave(.35)
   if k=='collar':v=.6*wave(.28);y=.55*sin(t)
   if k=='weapon' and n=='Ung':v=1.1*wave(.5)
   if k=='wrist1' and n=='Ho':x=-1.1*sin(t);y=-2.7*sin(t)
   a.append(dict(time=f/50,value=round(v,5)));z.append(dict(time=f/50,x=round(x,5),y=round(y,5)))
  tr={}
  if any(i['value'] for i in a):tr['rotate']=a
  if any(i['x'] or i['y'] for i in z):tr['translate']=z
  if tr:anim['bones'][k]=tr
 tex.save(d/'rig.png');(d/'rig.atlas.txt').write_text(atlas);(d/'rig.json').write_text(json.dumps(r,separators=(',',':')))
 shutil.rmtree(d/'Idle',ignore_errors=True)
 render(d,d,{'Idle':dict(duration=N/50,mode='spine',loop=True)},ss=2,camera=1.16)
if __name__=='__main__':run(sys.argv[1])
