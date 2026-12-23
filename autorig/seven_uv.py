from PIL import Image
from pathlib import Path
from math import *
def triangulate(poly):
 def cross(a,b,c):return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
 seq=list(range(len(poly)))
 if sum(cross((0,0),poly[i-1],p) for i,p in enumerate(poly))<0:seq.reverse()
 tris=[]
 while len(seq)>3:
  for j,b in enumerate(seq):
   a,c=seq[j-1],seq[(j+1)%len(seq)]
   A,B,C=[poly[i] for i in (a,b,c)]
   if cross(A,B,C)<=0:continue
   if any(min(cross(A,B,poly[k]),cross(B,C,poly[k]),cross(C,A,poly[k]))>=0 for k in seq if k not in [a,b,c]):continue
   tris.extend([a,b,c]);seq.pop(j);break
  else:raise ValueError(poly)
 return tris+seq
paths={
'Ho':[
((214,514), '177 537 192 519 214 510 235 506 253 516 270 533 278 553 274 569 259 585 240 594 217 597 198 589 187 578 183 558'),
((478,444),'474 426 480 404 490 397 500 406 511 398 531 395 546 401 552 415 548 424 553 437 548 444 550 454 544 461 544 471 531 480 504 476 486 467 478 453'),
((360,337),'294 312 312 299 335 327 361 348 400 367 438 359 446 385 442 420 423 459 397 480 339 482 283 475 269 443 273 404 303 372 287 343')],
'Soi':[
((778,476),'720 525 732 499 746 483 773 471 805 470 825 487 844 501 855 524 854 548 844 566 838 543 822 527 808 532 805 549 815 569 834 591 811 584 788 566 777 541 768 548 769 571 792 603 767 600 747 585 736 566 732 551 733 576 751 601 735 591 721 564'),
((1065,505),'1027 539 1035 519 1051 506 1074 497 1098 503 1120 516 1134 539 1139 565 1131 593 1115 615 1118 585 1109 560 1100 553 1103 574 1093 591 1074 605 1084 583 1086 565 1075 547 1062 543 1055 559 1062 583 1046 571 1036 558'),
((925,343),'830 314 855 307 899 345 953 368 1006 367 1031 339 1044 375 1033 414 1012 456 998 490 942 469 870 470 826 468 826 422 830 397 801 366')],
'Ung':[
((1391,505),'1358 532 1368 514 1387 501 1410 499 1425 509 1438 528 1440 544 1431 554 1421 563 1408 568 1395 571 1377 568 1362 557'),
((1629,465),'1629 449 1640 434 1651 428 1662 425 1672 429 1678 440 1691 436 1701 442 1702 451 1698 457 1701 467 1696 475 1695 487 1684 499 1666 496 1651 490 1635 480'),
((1508,309),'1414 284 1452 253 1501 279 1528 312 1556 322 1586 302 1601 345 1605 384 1576 417 1500 434 1420 440 1411 384 1439 343 1408 324')]}
def pack(n,d):
 src=Image.open(Path(__file__).with_name('sevenReference.png'))
 page=Image.new('RGBA',(1024,512));meshes={};atlas='\nreference.png\nsize:1024,512\nfilter:Linear,Linear\npma:false\n'
 for i,((x,y),raw) in enumerate(paths[n]):
  vals=list(map(int,raw.split()));poly=list(zip(vals[::2],vals[1::2]));tri=triangulate(poly)
  k=['nearRef','farRef','collarRef'][i]
  l=min(vals[::2])-2;t=min(vals[1::2])-2;w=max(vals[::2])-l+3;h=max(vals[1::2])-t+3
  page.paste(src.crop((l,t,l+w,t+h)),(4+320*i,4))
  atlas+=f'{k}\nbounds:{4+320*i},4,{w},{h}\n'
  scale=.55 if i<2 else .55
  meshes[k]=dict(type='mesh',vertices=[v for px,py in poly for v in ((px-x)*scale,(y-py)*scale)],uvs=[v for px,py in poly for v in ((px-l)/w,(py-t)/h)],triangles=tri,width=w,height=h,hull=0)
 if n=='Ung':
  tip=Image.open(Path(__file__).with_name('elderHands.png'));page.paste(tip.crop((1558,177,2065,559)),(4,130))
  atlas+='pinch\nbounds:4,130,507,382\n'
 page.save(d/'reference.png')
 return atlas,meshes
