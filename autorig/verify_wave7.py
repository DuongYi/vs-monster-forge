from wave7 import *
def verify(n):
 d=D/n;r=read(d/'rig.json');b=[i['name'] for i in r['bones']];s=[i['name'] for i in r['slots']]
 w=read(d/'world.json');assert len(w)==13
 for i in '01':
  chain=['arm'+i,'fore'+i,'hand'+i]
  for k,l in zip(chain,chain[1:]):assert r['bones'][b.index(l)]['parent']==k
  assert s.index('lining')<s.index('foot'+i)<s.index('sideNear')<s.index('tab')
  assert {e['name'] for e in r['animations']['Move']['slots']['foot'+i]['attachment']}=={'push','land','flat'}
 for k,v in w.items():
  p=np.array([a[1] for a in v['frames']])
  if k in ['Idle','Move']:assert np.allclose(p[0],p[-1],atol=.001)
  if k!='Die':
   if 'grip' in b:assert np.max(abs(p[:,b.index('grip'),:2]-p[:,b.index('hand1'),:2]))<.01
   for i in '01':
    for a,c,L in [('thigh','shin',66),('shin','foot',66),('arm','fore',62),('fore','hand',70)]:
     err=np.max(abs(np.linalg.norm(p[:,b.index(a+i),:2]-p[:,b.index(c+i),:2],axis=1)-L))
     assert err<.1,(n,k,i,a,err)
 print(n,len(b),'bones verified')
if __name__=='__main__':
 for n in names:verify(n)
