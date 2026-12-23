import numpy as np, json, ctypes as ct, subprocess
from pathlib import Path
from PIL import Image
def ground(out,tmp):
 root=Path(__file__).parent
 subprocess.run(['node',root/'check04.mjs',out/'rig',tmp/'sample'],check=True)
 subprocess.run(['cc','-O3','-shared','-fPIC',root/'render04.c','-o',tmp/'ground.so'],check=True)
 draw=ct.CDLL(str(tmp/'ground.so')).draw
 draw.argtypes=[ct.c_void_p]*5+[ct.c_int,ct.c_float,ct.c_int]
 tex=np.array(Image.open(out/'rig.png'))
 data=json.loads((tmp/'sample').read_text())['Die']
 heights=[];centers=[]
 for meshes,_ in data['frames']:
  buf=np.zeros((550,640,3),np.uint8)
  for vs,uv,tr,alpha,page,part in meshes:
   if alpha<=0:continue
   if part in ('wake','pulse'):continue
   pts=np.array(vs,np.float32).reshape(-1,2)
   pts[:,0]+=320
   pts[:,1]=370-pts[:,1]
   uv=np.array(uv,np.float32);tr=np.array(tr,np.int32)
   draw(buf.ctypes.data,tex.ctypes.data,pts.ctypes.data,uv.ctypes.data,tr.ctypes.data,len(tr),alpha,len(tex))
  ys,xs=np.where(buf.max(2)>25)
  heights.append(np.flatnonzero(np.bincount(ys)>=22)[-1]);centers.append(.5*(xs.min()+xs.max()))
 # Anchor touchdown to the original support area without per-frame camera tracking.
 from engine import smooth
 shift=centers[0]-centers[-1]
 print('ground shift',shift,'height',heights[-1]-heights[0],flush=True)
 y=np.convolve(np.pad(heights,2,mode='edge'),np.array([1,4,6,4,1])/16,'valid')
 path=out/'rig.json';rig=json.loads(path.read_text())
 rig['animations']['Die']['bones']['root']={'translate':[dict(time=i*data['duration']/(len(y)-1),x=shift*smooth((i/(len(y)-1)-.21)/.58),y=h-y[0]) for i,h in enumerate(y)]}
 path.write_text(json.dumps(rig))
