from wave9 import *
def verify(n):
 d=D/n;rig=read(d/'rig.json');a=rig['animations'];b=[v['name'] for v in rig['bones']]
 assert len(a)==13
 for k,c in read(d/'world.json').items():
  B=np.array([v for _,v in c['frames']]);assert np.isfinite(B).all()
  pos=lambda key:B[:,b.index(key),0]+1j*B[:,b.index(key),1]
  if k in ('Move','Idle'):assert np.allclose(B[0],B[-1],atol=.001)
  if k=='Move':
   for i in range(2):
    x=pos('foot'+str(i));N=len(x)-1;t=np.arange(N//2)+i*N//2
    assert np.ptp(x[t].imag)<.001 and np.ptp(np.diff(x[t].real))<.001
  for key,other in [('weapon','hand1'),('handle','hand0'),('fore1','arm1'),('fore0','arm0'),('hand0','fore0'),('hand1','fore1')]:
   if key in b:assert np.ptp(abs(pos(key)-pos(other)))<.003,(n,k,key)
 print(n,'13 clips verified')
if __name__=='__main__':
 for n in names:verify(n)
