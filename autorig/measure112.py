from wave11_v2 import *
for n in ('66','68_TL'):
 d=D/n;b=[x['name'] for x in read(d/'rig.json')['bones']]
 err=0;contact=0
 for k,v in read(d/'world.json').items():
  X=np.array([f[1] for f in v['frames']]);J=lambda name:X[:,b.index(name),:2]
  def measure(p,q,length):
   global err
   err=max(err,abs(np.linalg.norm(J(p)-J(q),axis=1)-length).max())
  if n=='66':
   for j in '01':
    path=['link'+j+'_'+str(l) for l in range(10)]+['hook'+j]
    measure('wrist'+j,path[0],0)
    for p,q in zip(path,path[1:]):measure(p,q,19.2)
    assert J(path[-1])[:,1].min()>21.99
  else:
   measure('arm0','fore0',45);measure('fore0','wrist0',38);measure('wrist0','hand0',13);measure('weapon','hand0',0);measure('hem','wrist0',0)
  if k in ('Idle','Move'):
   for m0,m1 in zip(v['frames'][0][0],v['frames'][-1][0]):
    assert np.allclose(m0[0],m1[0],atol=.01),m0[-1]
 assert err<.003,err
 print(n,'max residual',err)
