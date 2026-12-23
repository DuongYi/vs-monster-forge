from audit789 import *
import numpy as np
for n in cameras:
 d=out/n
 r=json.loads((d/'rig.json').read_text());bones=[b['name'] for b in r['bones']]
 w=json.loads((d/'world.json').read_text())
 def pos(k,key):
  j=bones.index(key)
  return np.array([complex(*b[j][:2]) for m,b in w[k]['frames']])
 def length(k,a,b):
  x=abs(pos(k,a)-pos(k,b))
  return np.round([x[0],x.min(),x.max()],1).tolist()
 print(n,'die upper leg',length('Die','thigh0','shin0'),'attack foot',np.ptp(pos('Attack_1','foot1').real),np.ptp(pos('Attack_1','foot1').imag))
 if 'grip' in bones:print('grip hand1',np.round(abs(pos('Die','grip')-pos('Die','hand1'))[[0,10,15,16,20]],1))
 if n=='63':
  for k in ['Attack_1','S2_Tung','S4_Tung']:
   v=np.diff(pos(k,'flail'));j=np.argmax(abs(np.diff(v)));print(k,j,np.round(abs(v[max(0,j-3):j+6]),1))
 if n=='62':print('tail', [length('Die','tail'+str(i),'tail'+str(i+1)) for i in range(8)])
