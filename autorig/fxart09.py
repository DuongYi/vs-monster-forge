"""Vector paths rasterized once per atlas; all motion lives in Spine."""
import math,cv2,numpy as np
from math import pi,tau,cos,sin
def sprite(kind,n):
 color={'27':(40,165,255),'28':(22,233,152),'32':(255,131,18)}[n]
 if kind in ['coil','beam','gear']:color=(12,227,217)
 size=576
 m=np.zeros((size,size),np.uint8)
 def points(p):return np.rint((np.array(p)+72)*4).astype(np.int32)
 def line(p,w=2,b=255):cv2.polylines(m,[points(p)],False,b,max(1,round(4*w)),cv2.LINE_AA)
 def poly(p,b=230):cv2.fillPoly(m,[points(p)],b,cv2.LINE_AA)
 def arc(x,y,rx,ry,a,b,w=2,v=255):
  line([(x+rx*cos(t),y+ry*sin(t)) for t in np.linspace(a,b,70)],w,v)
 def star(x,y,r):
  poly([(x+cos(i*pi/4)*(r if i%2==0 else r*.18),y+sin(i*pi/4)*(r if i%2==0 else r*.18)) for i in range(8)])
 def radial(t,r):return (r*cos(t),r*sin(t))
 if kind in ['claw','scythe','rake']:
  for j in range({'claw':3,'scythe':1,'rake':3}[kind]):
   y=0 if kind=='scythe' else (j-1)*17
   t=np.linspace(0,1,54)
   edge=[(-61+119*u,y+18-44*sin(u*pi*.87)+8*u) for u in t]
   poly(edge+[(x,v+(13 if kind=='scythe' else 6)*sin(pi*u)**1.6) for (x,v),u in zip(edge,t)][::-1],180)
   line(edge,1.9);line([(x,v-5) for x,v in edge[8:32]],.9,160)
  star(44,-3,8)
 elif kind=='spires':
  for x,h in [(-50,36),(49,47),(-27,67),(27,78),(0,108)]:
   tip=(x*1.24,53-h)
   poly([(x-14,53),tip,(x+14,53)],138);line([(x-14,53),tip,(x+14,53)],2)
   poly([(x-11,50),tip,(x+2,33)],232);star(*tip,6)
 elif kind in ('snow','gear','coil','seal','moon'):
  count={'snow':6,'gear':12,'coil':8,'seal':4,'moon':3}[kind]
  arc(0,0,44,44,0,tau,1.4,175)
  for j in range(count):
   a=j*tau/count
   arc(0,0,53,53,a+.04,a+tau/count-.07,3,210)
   if kind=='snow':
    line([(0,0),radial(a,59)],2.6)
    line([radial(a-.26,41),radial(a,28),radial(a+.26,41)],2)
   elif kind in ('gear','coil'):
    poly([radial(a-.1,48),radial(a-.08,62),radial(a+.08,62),radial(a+.1,48)])
    line([radial(a,28),radial(a,41)],2)
   else:
    line([radial(a,42),radial(a+pi/count,22),radial(a+tau/count,42)],2.5)
    star(*radial(a,53),8)
  arc(0,0,18,18,0,tau,1.8);star(0,0,17)
 elif kind=='fang':
  for sign in [-1,1]:
   for x,r in [(-30,41),(0,30),(30,41)]:
    poly([(x-12,sign*49),(x+9,sign*45),(x+6,sign*(49-r))],204)
    line([(x-12,sign*49),(x+6,sign*(49-r)),(x+9,sign*45)],1.7)
   line([(-48,sign*42),(0,sign*53),(48,sign*42)],2)
 elif kind=='howl':
  for j in range(3):
   arc(-55,0,42+j*31,31+j*15,-1.12,1.12,4-j*.8)
   arc(-55,0,36+j*31,26+j*15,-.65,.65,1,160)
 elif kind=='dash':
  for j in range(-2,3):
   y=j*14;poly([(-64+abs(j)*13,y+5),(49-abs(j)*11,y-5),(60-abs(j)*12,y),(20,y+3)],220)
 elif kind=='beam':
  for j in (-1,1):
   line([(-63,j*18),(-39,j*8),(26,j*9),(57,j*3)],3)
   line([(-45,j*28),(-24,j*16),(34,j*17)],1.4)
  poly([(-61,-6),(63,0),(-61,6)]);star(44,0,17)
 elif kind=='quake':
  for j in [-1,1]:
   for z in [-1,1]:line([(0,0),(j*23,z*6),(j*16,z*14),(j*39,z*21),(j*31,z*27),(j*61,z*48)],3)
  star(0,0,29)
 elif kind=='ring':
  for r,w in [(53,3),(46,1)]:arc(0,0,r,r,0,tau,w)
 elif kind=='shard':
  poly([(-10,7),(0,-48),(12,4),(0,45)],180);poly([(0,-48),(12,4),(0,45)])
 elif kind=='upper':
  for r in [42,52,60]:arc(-6,0,r,r,-1.46,1.54,2.8 if r==52 else 1.5)
  star(4,-52,11)
 else:
  for i in range(13):
   t=i*tau/13
   poly([radial(t-.14,11),radial(t,36+(i*13)%29),radial(t+.12,10)],210)
  star(0,0,33)
 core=cv2.resize(m,(144,144),interpolation=cv2.INTER_AREA).astype(float)/255
 light=cv2.GaussianBlur(core,(0,0),2.4)*1.35+cv2.GaussianBlur(core,(0,0),6)*1.25
 tex=np.zeros((144,144,4),np.uint8)
 tex[:,:,:3]=np.array(color)+(255-np.array(color))*np.clip((core**2*.94)[:,:,None],0,1)
 tex[:,:,3]=255*np.clip(core+light,0,1)
 return tex
