"""Extra attachment angles and independent timelines for story bosses."""
import cv2,numpy as np
from math import sin,cos,pi
from pathlib import Path

def art(i,color):
 out={}
 if i<3:
  sheet=cv2.cvtColor(cv2.imread(str(Path(__file__).with_name('batch3_fold.png')),-1),cv2.COLOR_BGRA2RGBA)
  h,w=sheet.shape[:2]
  for j,name in enumerate(('kneel','rest')):
   buf=sheet[int(h*(.56 if j else 0)):int(h*(1 if j else .56)),w*i//3:w*(i+1)//3]
   x,y,a,b=cv2.boundingRect((buf[:,:,3]>80).astype('uint8'))
   out[name]=cv2.resize(buf[y:y+b,x:x+a],([(193,112),(160,99),(139,91)] if not j else [(204,87),(182,85),(161,69)])[i],interpolation=cv2.INTER_AREA)
 for name in ('spark','seal','sword','wave','claw','burst'):
  buf=np.zeros((160,160,4),np.uint8)
  for thick,c in [(10,(*color,42)),(5,(*color,205)),(1,(255,255,233,255))]:
   def path(points,closed=False):cv2.polylines(buf,[np.int32(points)],closed,c,thick,cv2.LINE_AA)
   def polar(r,a):return 80+r*cos(a),80+r*sin(a)
   if name=='seal':
    for r in (51,67,73):cv2.circle(buf,(80,80),r,c,thick,cv2.LINE_AA)
    for k in range(12):
     a=k*pi/6;path([polar(60,a-.06),polar(65,a),polar(60,a+.06),polar(55,a)],True)
    path([polar(50,k*4*pi/5) for k in range(5)],True)
   if name=='wave':
    for r in (45,62,73):cv2.ellipse(buf,(69,80),(r,r),0,-70,70,c,thick,cv2.LINE_AA)
   if name=='sword':
    path([(8,80),(148,80)]);path([(36,80),(52,71),(151,80),(52,89)],True);path([(48,60),(37,80),(48,100)])
   if name=='claw':
    for k in range(3):path([(10,70+k*28),(62,60+k*25),(147,14+k*32),(80,60+k*22)])
   if name=='burst':
    for k in range(9):
     a=k*pi/8;path([polar(14,-a),polar(50+23*(k%2),-a+.1)])
   if name=='spark':path([polar(12 if k%2 else 70,k*pi/4) for k in range(8)],True)
  out[name]=buf
 return out

# hip XY, chest, neck, near shoulder/wrist, far shoulder/wrist, world blade
poses={
29:[((-20,-14,18,-13,-27,12,102,24,68),(36,-19,-29,17,45,10,68,-27,-42)),
    ((-9,-18,-13,12,39,20,12,6,-14),(0,4,9,4,121,13,135,22,78))],
33:[((-12,-4,12,-9,63,15,117,23,26),(18,-21,-32,16,37,-20,51,0,-130)),
    ((-24,-13,21,-16,-25,9,12,15,72),(29,-14,-20,10,112,6,95,4,-98))],
34:[((-9,-17,-20,14,62,53,-33,36,0),(0,3,11,17,-30,-12,49,-22,0)),
    ((-20,-18,12,-11,1,43,-47,38,0),(44,-14,-23,16,114,1,79,9,0)),
    ((-14,-23,-13,11,-18,9,8,11,0),(55,-19,-27,18,124,14,90,6,0))],
35:[((0,-16,-7,9,74,32,-26,24,0),(0,28,6,-6,136,9,101,18,0)),
    ((-13,11,8,-6,-26,29,54,34,0),(21,-9,-11,9,97,12,88,14,0))]}
