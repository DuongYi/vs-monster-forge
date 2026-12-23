from wave8 import *
def verify(n):
 d=D/n;rig=read(d/'rig.json');a=rig['animations'];b=[v['name'] for v in rig['bones']]
 assert len(a)==13 and a['Idle']==read(source/n/'rig.json')['animations']['Idle']
 w=read(d/'world.json')
 for k,c in w.items():
  if k=='Idle':continue
  frames=c['frames'];B=np.array([v for _,v in frames])
  pos=lambda key:B[:,b.index(key),0]+1j*B[:,b.index(key),1]
  if k=='Move':
   assert np.allclose(B[0],B[-1],atol=.001)
   for i in range(2):
    x=pos('foot'+str(i));N=len(x)-1
    t=np.arange(N//2)+i*N//2
    assert np.max(abs(np.diff(x[t])+(-168 if n=='Soi' else 168)/N))<.01
    assert np.max(abs(x[t].imag-22))<.01
  if n!='Soi':
   g=pos('grip');A=B[:,b.index('hand1'),3]
   error=g-pos('hand1')-np.exp(1j*A)*(22+5j if n=='Ho' else 15+0j)
   assert max(abs(error[:11] if k=='Die' else error))<.01,(n,k)
   W=B[:,b.index('grip'),3]
   ends=[-178j,178j] if n=='Ho' else [-69-95j,39+175j]
   for tip in ends:assert min((g+tip*np.exp(1j*W)).imag)>-1,(n,k,tip)
  if n=='Ung' and k.startswith('S'):
   j=28 if k.endswith('Gong') else 0
   for key in ('cord-1','cord1'):
    s=a[k]['bones'][key]['scale'][j]['y'];theta=B[j,b.index(key),3]
    assert abs(pos(key)[j]-1j*s*np.exp(1j*theta)-pos('hand0')[j]-36)<.01
 print(n,'13 clips verified')
if __name__=='__main__':
 for n in names:verify(n)
