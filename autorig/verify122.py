from wave12_v2 import *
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
  if n=="70_3" and k!="Die":
   assert max(abs(pos('weapon')-pos('hand0')))<.01
   assert max(abs(pos('hand1')-pos('weapon')-(106+87j)*np.exp(1j*B[:,b.index('weapon'),3])))<.01
  for meshes,_ in frames:
   for vs,uv,tr,alpha,page,name in meshes:
    assert max(map(abs,vs))<1300,(name,k)
  if k=='Die':
   assert all(m[3]<.001 for m in frames[-1][0] if m[-1].startswith('fx_aura'))
 print(n,'13 clips verified')
if __name__=='__main__':
 for n in names:verify(n)
if __name__=='__main__':
 for n in names:
  d=D/n;rig=read(d/'rig.json');bones=[b['name'] for b in rig['bones']]
  worst=0
  for k,c in read(d/'world.json').items():
   for M,B in c['frames']:
    for vs,uv,tr,a,page,key in M:
     if key not in ['hand0','hand1']:continue
     center=np.reshape(vs,(-1,2)).mean(axis=0)
     worst=max(worst,np.linalg.norm(center-B[bones.index(key)][:2]))
  print(n,'palm offset',round(worst,3))
  assert worst<14
