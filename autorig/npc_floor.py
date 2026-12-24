from npc_remaining_review import *
def bottoms(d):
 tex=np.array(Image.open(d/'rig.png'));world=json.loads((d/'world.json').read_text())
 for k in ['Nga','Nam','Day']:
  frames=world[k]['frames'];bottom=[]
  for meshes,bones in frames:
   im=np.zeros((770,896,3),'uint8')
   for vs,uv,tr,alpha,_,name in meshes:
    v=np.array(vs,'f').reshape(-1,2);v*=[1,-1];v+=[410,520]
    uv=np.array(uv,'f');tr=np.array(tr,'i')
    draw(im.ctypes.data,tex.ctypes.data,v.ctypes.data,uv.ctypes.data,tr.ctypes.data,len(tr),alpha,1024,1024,0,0,1,1,1)
   bottom.append(int(np.where((im[:,:,0]>20).sum(axis=1)>3)[0][-1])-519)
  yield k,bottom
if __name__=='__main__':
 for i in range(6,10):
  d=OUT/keys[i]
  for k,a in bottoms(d):print(i,k,a if k=='Nga' else (min(a),max(a)))
def settle():
 for i in range(6,10):
  r=Body(i);r.rig=json.loads((r.dir/'rig.json').read_text())
  for k,a in bottoms(r.dir):
   d=r.rig['animations'][k]
   # Fit height to contact silhouette at 50 Hz. Hold constant during recovery breathing.
   y=np.array(a,dtype=float);y-=y[0] if k=='Nga' else y[-1] if k=='Day' else [-2,-1,-1,0][i-6]
   if k=='Nam':y[:]=y[0]
   ys=np.convolve(np.pad(y,1,mode='edge'),[.18,.64,.18],mode='valid');ys[[0,-1]]=y[[0,-1]]
   duration={'Nga':.366667,'Nam':1.216667,'Day':.716667}[k]
   d['bones']['root']={'translate':[dict(time=round(j*duration/(len(a)-1),6),x=0,y=round(float(v),3)) for j,v in enumerate(ys)]}
  r.save()
