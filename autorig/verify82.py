from wave8_v2 import *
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
   error=g-pos('hand1')-np.exp(1j*A)*(18.7-4.25j if n=='Ho' else 13.6-4.25j)
   assert max(abs(error[:11] if k=='Die' else error))<.01,(n,k)
   W=B[:,b.index('grip'),3]
   ends=[-181j,186j] if n=='Ho' else [-26-90j,40+166j]
   for tip in ends:
    y=min((g+tip*np.exp(1j*W)).imag)
    assert y>-1,(n,k,tip,y)
  if n=='Ung' and k not in ('Move','Die'):
   j={'Attack_1':22,'Attack_2':26}.get(k,28 if k.endswith('Gong') else 12)
   for key in ('cord-1','cord1'):
    s=a[k]['bones'][key]['scale'][j]['y'];theta=B[j,b.index(key),3]
    assert abs(pos(key)[j]-1j*s*np.exp(1j*theta)-pos('hand0')[j]-30)<.01
 print(n,'13 clips verified')
if __name__=='__main__':
 for n in names:verify(n)
