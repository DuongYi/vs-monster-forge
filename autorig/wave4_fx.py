"""Individual attack silhouettes, in local space of their effect bone."""
import numpy as np,cv2
from math import sin,cos,pi
catalog=[
 'bloodcut bloodorb lance sigil redwave',
 'impact sweep siphon wheel ritual',
 'flick return gale crescent cyclone',
 'punch comet quake shards charge',
 'fang lash eruption breath bite nova']
def draw(name,rgb):
 canvas=np.zeros((256,256,4),np.uint8)
 def path(ps,w=2,solid=False):
  pts=np.int32(np.array(ps)+128)
  if solid:cv2.fillPoly(canvas,[pts],(*rgb,195),cv2.LINE_AA)
  cv2.polylines(canvas,[pts],solid,(*rgb,230),w+2,cv2.LINE_AA)
  cv2.polylines(canvas,[pts],solid,(255,249,216,251),w,cv2.LINE_AA)
 def ring(r,lo=0,hi=360,ys=1,dy=0,w=1):
  path([(r*cos(a),r*sin(a)*ys+dy) for a in np.linspace(lo*pi/180,hi*pi/180,81)],w)
 def shard(x,y,dx,dy,b):
  l=np.hypot(dx,dy);u,v=-dy*b/l,dx*b/l
  path([(x,y),(x+dx*.35+u,y+dy*.35+v),(x+dx,y+dy),(x+dx*.35-u,y+dy*.35-v)],1,True)
 def rays(n,r,d):
  for m in range(n):
   a=2*pi*m/n;shard(r*cos(a),r*sin(a),d*cos(a),d*sin(a),3)
 def sweep(r,a,b,thick):
  q=np.linspace(a*pi/180,b*pi/180,50)
  path([(r*cos(t),r*sin(t)) for t in q]+[((r-thick*sin(z))*cos(t),(r-thick*sin(z))*sin(t)) for t,z in zip(q[::-1],np.linspace(0,pi,len(q)))],1,True)
 if name=='bloodcut':
  sweep(106,-110,57,16);ring(85,-74,63)
  for m in range(5):shard(45+12*m,46+6*m,-7,27,3)
 elif name=='bloodorb':
  for r in [16,24,49]:ring(r)
  for m in range(3):sweep(70,120*m,120*m+97,19)
 elif name=='lance':
  shard(-113,0,230,0,12)
  for s in [-1,1]:path([(-100,s*36),(-40,s*18),(16,s*29),(81,0)])
 elif name=='sigil':
  ring(92);ring(99);rays(8,96,23)
  path([(76*cos(m*4*pi/5),76*sin(m*4*pi/5)) for m in range(6)])
 elif name=='redwave':
  for s in (-1,1):
   for j in range(3):path([(s*(10+j*6),70),(s*(40+j*7),4),(s*(90+j*11),-80+j*13),(s*60,21)])
  shard(0,82,0,-192,11)
 elif name=='impact':
  rays(11,25,77);ring(28);ring(53,25,223)
 elif name=='sweep':
  for j in range(3):ring(111-j*17,5,160+j*18,.43,-10*j,2)
 elif name=='siphon':
  for j in range(3):path([(x,(31+x*.13)*sin(x*.052+j*2*pi/3)) for x in range(-114,115,3)])
  shard(64,0,55,0,20)
 elif name=='wheel':
  ring(96);ring(58);ring(27)
  for j in range(6):sweep(84,j*60,j*60+53,24)
 elif name=='ritual':
  ring(114,ys=.26,dy=68);ring(86,ys=.24,dy=68)
  for m in range(-3,4):shard(25*m,64,0,-162+28*abs(m),8)
 elif name=='flick':
  sweep(110,-56,83,9);ring(97,-33,80)
 elif name=='return':
  sweep(95,-125,35,20);sweep(114,-98,-14,7)
 elif name=='gale':
  for m in [-1,0,1]:shard(-110,m*30,226-36*abs(m),-m*29,6)
 elif name=='crescent':
  sweep(112,-90,90,28)
  for j in range(5):shard(59-5*j,22*j-53,-25,13,4)
 elif name=='cyclone':
  for j in range(6):ring(116-j*13,j*54,300+j*54,.27,-76+j*35,2)
 elif name=='punch':
  for j in range(3):ring(44+24*j,-71,71,.95,0,3)
  shard(-60,0,115,0,9)
 elif name=='comet':
  for j in range(-2,3):shard(-103+abs(j)*14,21*j,143,0,6)
  ring(59);rays(7,54,24)
 elif name=='quake':
  for m in range(-3,4):shard(14*m,66,22*m,-140+abs(m)*26,12)
  ring(112,ys=.21,dy=68)
 elif name=='shards':
  for m in range(-2,3):shard(-70,16*m,177-25*abs(m),27*m,11)
 elif name=='charge':
  for j in range(3):path([(-98+j*57,-77),(-27+j*57,0),(-98+j*57,77)],4)
 elif name=='fang':
  for s in [-1,1]:path([(-43,78*s),(70,43*s),(56,4*s),(42,30*s),(-18,22*s)])
 elif name=='lash':
  for m in range(2):path([(x,49*sin(x*.027)+12*m) for x in range(-115,116,3)],3)
 elif name=='eruption':
  for m in range(-3,4):
   x=19*m;path([(x,87),(x-15,26),(x+8,4),(x,-113+23*abs(m)),(x+21,8),(x+7,44),(x+24,77)],1,True)
 elif name=='breath':
  for m in range(-3,4):path([(x,(x+113)*m*.10+(9+m)*sin(x*.11+m)) for x in range(-116,114,3)],3)
 elif name=='bite':
  for s in [-1,1]:
   for m in range(-2,3):shard(35*m,74*s,12,-s*(39+16*abs(m)),10)
   ring(110,20 if s>0 else 200,160 if s>0 else 340,.84)
 elif name=='nova':
  for m in range(12):sweep(97,m*30,m*30+24,17)
  ring(66);rays(17,66,53);ring(35);rays(7,9,30)
 else:raise KeyError(name)
 glow=cv2.GaussianBlur(canvas[:,:,3],(0,0),5)
 mask=glow>canvas[:,:,3];canvas[mask,:3]=rgb;canvas[mask,3]=glow[mask]
 return canvas
