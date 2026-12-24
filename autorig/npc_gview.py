from npc_gestures import *
from review456 import encode,font
def shot(i,k,ts,sz=.6,crop=340):
 d=dest/dirs[i];tex=np.array(Image.open(d/'rig.png'));frames=json.loads((d/'world.json').read_text())[k]['frames'];pics=[]
 for u in ts:
  meshes,bones=frames[round(u*(len(frames)-1))]
  im=np.full((770,896,3),(24,30,45),'uint8')
  for vs,uv,tr,alpha,_,name in meshes:
   v=np.array(vs,'f').reshape(-1,2);v*=[1,-1];v+=[448,680]
   uv=np.array(uv,'f');tr=np.array(tr,'i')
   review.draw(im.ctypes.data,tex.ctypes.data,v.ctypes.data,uv.ctypes.data,tr.ctypes.data,len(tr),alpha,1024,1024,0,0,1,1,1)
  pics.append(cv2.resize(im[215:700,448-crop//2:448+crop//2],None,fx=sz,fy=sz,interpolation=cv2.INTER_AREA))
 return np.hstack(pics)
if __name__=='__main__':
 k=sys.argv[1];l=list(map(int,sys.argv[2:]))
 if k=='Idle':a=np.hstack([np.vstack([shot(i,k,[u],.72) for u in [0,.44,.6]]) for i in l])
 else:a=np.vstack([shot(i,k,([0,.21,.4,.55,.68,.84,1] if k=='Day' else [.2,.4,.53,.68]),.42,530) for i in l])
 Image.fromarray(a).save('/tmp/gest.png')
