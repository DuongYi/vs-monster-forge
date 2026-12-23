import numpy as np,cv2,ctypes as c,json,sys
from pathlib import Path
from PIL import Image,ImageDraw
from review456 import encode,font
out=Path('../workspace/autorig/season14')
draw=c.CDLL('/tmp/season14.so').draw
draw.argtypes=[c.c_void_p]*5+[c.c_int,c.c_float]+[c.c_int]*4+[c.c_float]*3
draw.restype=None
def render(f):
 d=json.loads(f.read_text());frames=d['frames'];tex={};parts=[]
 for u,t,name,att,sl,blend,pma in d['parts']:
  if name not in tex:tex[name]=np.array(Image.open(Path(d['path']).parent/name).convert('RGBA'))
  parts.append((np.array(u,'f'),np.array(t,'i'),tex[name],blend==1,pma))
 state=f.stem.split('-')[1]
 if 'gif' in sys.argv and f.stem in ['72-Attack_2','74-Move']:
  idle=json.loads((out/(f.stem[:2]+'-Idle.json')).read_text())
  frames=frames[:-1]+[[[m+len(parts),*r] for m,*r in fr] for fr in idle['frames'][:31]]
  for u,t,name,att,sl,blend,pma in idle['parts']:parts.append((np.array(u,'f'),np.array(t,'i'),tex[name],blend==1,pma))
 a=np.array([val for fr in frames for m,v,alpha,*_ in fr if alpha>.04 for val in v]).reshape(-1,2)
 lo=a.min(0);hi=a.max(0);scale=min(*([850,662]/(hi-lo)));offset=[448,360]-(lo+hi)*[scale,-scale]/2
 bg=np.full((770,896,3),(24,30,45),np.uint8)
 cv2.line(bg,(0,int(offset[1])),(896,int(offset[1])),(59,72,91),2)
 ims=[]
 for fr in frames:
  im=bg.copy()
  for m,v,alpha,*rgb in fr:
   uv,t,tx,add,pma=parts[m];v=np.array(v,'f').reshape(-1,2);v*=[scale,-scale];v+=offset
   draw(im.ctypes.data,tx.ctypes.data,v.ctypes.data,uv.ctypes.data,t.ctypes.data,len(t),alpha,tx.shape[1],tx.shape[0],add,pma,*rgb)
  if f.stem in ['64-Move','65-Move','70-Move','75-Move','76-Idle','73-Move']:
   for m,v,alpha,*rgb in fr:
    if d['parts'][m][3] not in ['Kiem2','P_Leg_3','F_Leg_1_1','chan14','chan24']:continue
    mask=np.zeros_like(bg);uv,t,tx,add,pma=parts[m];v=np.array(v,'f').reshape(-1,2);v*=[scale,-scale];v+=offset
    draw(mask.ctypes.data,tx.ctypes.data,v.ctypes.data,uv.ctypes.data,t.ctypes.data,len(t),alpha,tx.shape[1],tx.shape[0],add,pma,*rgb)
    yy,xx=np.nonzero(mask[:,:,0]>28)
    if len(yy):print('px',f.stem,len(ims),m,d['parts'][m][3],round((offset[1]-yy.max())/scale,1),round((np.mean(xx[yy>yy.max()-10])-offset[0])/scale,1))
  ims.append(cv2.resize(im,(448,385),interpolation=cv2.INTER_AREA))
 dif=np.array([cv2.absdiff(x,y).mean() for x,y in zip(ims,ims[1:])]);print(f.stem,*np.round([cv2.absdiff(ims[0],ims[-1]).mean(),np.median(dif),dif.max(),dif.argmax(),len(dif)],3),flush=True)
 strip=np.hstack([cv2.resize(ims[i],(136,117),interpolation=cv2.INTER_AREA) for i in np.linspace(0,len(dif),8).round().astype(int)])
 cv2.putText(strip,f.stem,(2,114),0,.4,(255,255,255),1)
 cv2.imwrite('/tmp/'+f.stem+'.png',strip[:,:,::-1])
 if 'gif' in sys.argv:
  imgs=[]
  for idx,im in enumerate(ims[:-1]):
   pic=Image.fromarray(im);ImageDraw.Draw(pic).text((14,359),(f.stem.replace('-','   /   ') if idx<len(d['frames'])-1 else f.stem[:2]+'   /   Idle')+'     1×',font=font,fill='#d8e4ef');imgs.append(pic)
  encode(f.with_suffix('.gif'),imgs)
if __name__=='__main__':
 import concurrent.futures
 with concurrent.futures.ThreadPoolExecutor(4) as pool:list(pool.map(render,sorted(out.glob('*.json')) if len(sys.argv)==1 else [out/(i+'.json') for i in sys.argv[2:]]))
