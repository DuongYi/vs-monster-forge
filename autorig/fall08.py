from engine import smooth,rot
import numpy as np
from math import pi
def collapse(o,r,t):
 def ramp(a,b):return smooth((t-a)/(b-a))
 def pulse(a,b,c):return ramp(a,b)-ramp(b,c)
 # Delayed heel release, shoulder impact and damped rebound.
 fall=ramp(.31,.80);impact=pulse(.8,.85,.95)
 ang=1.59*fall+.19*pulse(.16,.4,.69)-.10*pulse(0,.13,.28)-.065*impact
 hip=r['hip']+np.array([-82*fall-20*pulse(.1,.34,.58),37*ramp(.15,.42)-35*fall-7*impact])
 for k in ('hip','chest','head','belt'):
  o[k]=(hip+rot(ang)@(r[k]-r['hip']),ang)
 for i in range(4):
  arm=i>=2;key=('arm' if arm else 'leg')+str(i+1)+'_'
  u=hip+rot(ang)@(r[key+'0']-r['hip'])
  blend=ramp(.29 if arm else .35,.83 if i!=2 else .93)
  v=np.array([[131,347],[130,408],[256,308],[361,451]][i])
  w=np.array([[70,372],[72,425],[204,353],[435,450]][i])
  for j,target in enumerate([u,v,w]):
   pos,z=o[key+str(j)]
   angle=[1.41,1.57,.65,-1.23][i]
   if j==0:pos=u
   o[key+str(j)]=(pos*(1-blend)+target*blend,z*(1-blend)+angle*blend)
  pad=('shoulder' if arm else 'thigh')+str(i%2+1)
  o[pad]=(u+rot(ang)@(r[pad]-r[key+'0']),ang)
 return o
