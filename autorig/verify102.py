from wave10_v2 import *
def verify(n):
 d=D/n;rig=read(d/'rig.json');a=rig['animations'];b=[v['name'] for v in rig['bones']]
 assert len(a)==13
 for k,c in read(d/'world.json').items():
  frames=c['frames'];B=np.array([v for _,v in frames]);assert np.isfinite(B).all()
  pos=lambda key:B[:,b.index(key),0]+1j*B[:,b.index(key),1]
  if k in ('Move','Idle'):
   assert np.allclose(B[0,:,:2],B[-1,:,:2],atol=.001),(k,n)
  if k=='Move' and n!='65_2':
   for i in range(2):
    x=pos('foot'+str(i));N=len(x)-1;t=(np.arange(int(.1*N)+1,int(.49*N))+i*N//2)%N
    assert np.ptp(x[t].imag)<.001 and np.ptp(np.diff(x[t].real))<.001
  if n=='65' and k!='Die':
   assert max(abs(pos('staff')-pos('hand0')))<.01,k
   angle=B[:,b.index('staff'),3];assert min((pos('staff')+(30-269j)*np.exp(1j*angle)).imag)>-.01
  if n=='65_2' and k=='Die':assert all(m[3]<.001 for m in frames[-1][0])
 print(n,'13 clips verified')
if __name__=='__main__':
 for n in names:verify(n)
