from audit789 import *
import numpy as np
dest=out.parent/'fix789'
def verify(n):
 d=dest/n;r=json.loads((d/'rig.json').read_text());bones=[v['name'] for v in r['bones']]
 w=json.loads((d/'world.json').read_text());old=json.loads((out/n/'rig.json').read_text())
 assert r['animations']['Idle']==old['animations']['Idle'] and len(w)==13
 result={}
 def record(k,v):
  result[k]=max(result.get(k,0),float(v))
 for k,c in w.items():
  B=np.array([v for _,v in c['frames']]);assert np.isfinite(B).all()
  def z(k):return B[:,bones.index(k),0]+1j*B[:,bones.index(k),1]
  def R(k):return np.exp(1j*B[:,bones.index(k),3])
  if k in ('Move','Idle'):assert np.allclose(B[0],B[-1],atol=.001)
  if k.endswith('Gong'):assert np.allclose(B[-1],w[k[:3]+'Tung']['frames'][0][1],atol=.001)
  if k=='Idle':continue
  for i in '01':
   for x,y in [('thigh','shin'),('shin','foot')]:
    record('lengthDrift',np.ptp(abs(z(x+i)-z(y+i))))
   if k=='Move':
    N=len(B)-1;ids=(np.arange(int(N*.55))+int(i)*N//2)%N
    stride={'60':94,'62':88,'63':91}.get(n,82)
    record('stanceError',abs(np.diff(z('foot'+i)[ids].real)+r['bones'][0].get('scaleX',1)*stride/(.58*N)).max())
   if k=='Die':record('minProjectionLoss',abs(z('thigh'+i)-z('shin'+i))[0]-abs(z('thigh'+i)-z('shin'+i)).min())
  if k.startswith('Attack'):record('rearFootDrift',np.ptp(z('foot0').real))
  if 'grip' in bones:
   expected={'61_Ho':23+2j,'61_Ung':27+2j,'61_3':18.7-4.25j,'61_2':13.6-4.25j}[n]
   err=abs(z('grip')-z('hand1')-R('hand1')*expected)
   record('heldGripError',max(err[:15] if k=='Die' else err))
   if 'cord1' in bones and k.startswith('S'):
    for j in [-1,1]:
     b='cord'+str(j);tr=r['animations'][k]['bones'][b]['scale']
     string=z(b)-1j*R(b)*np.array([v['y'] for v in tr])
     error=abs(string-z('hand0')-R('hand0')*(36 if n=='61_Ung' else 30))
     record('drawError',max(error[-5:] if k.endswith('Gong') else error[:13]))
  if n=='62':
   for i in range(8):record('tailDrift',np.ptp(abs(z('tail'+str(i+1))-z('tail'+str(i)))))
  if n=='63':
   for i in range(4):
    key='link'+str(i);nxt='link'+str(i+1) if i<3 else 'flail'
    record('linkError',max(abs(z(nxt)-z(key)+14j*R(key))))
   record('flailStep',max(abs(np.diff(z('flail')))))
 print(n,{k:round(v,4) for k,v in result.items()},flush=True)
 return result
if __name__=='__main__':
 qa={n:verify(n) for n in cameras}
 (dest/'geometry.json').write_text(json.dumps(qa,indent=2))
 assert all(v<.01 for q in qa.values() for k,v in q.items() if k!='flailStep')
