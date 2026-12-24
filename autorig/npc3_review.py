from npc3 import *
from review456 import encode,font,ImageDraw
import ctypes as c,sys
so=OUT/'draw.so'
if not so.exists():subprocess.run(['cc','-O3','-shared','-fPIC','season14.c','-o',so],check=True)
draw=c.CDLL(str(so)).draw
draw.argtypes=[c.c_void_p]*5+[c.c_int,c.c_float]+[c.c_int]*4+[c.c_float]*3
draw.restype=None
def render(i,full=False):
 d=OUT/names[i].split()[0];tex=np.array(Image.open(d/'rig.png'));world=json.loads((d/'world.json').read_text())
 sheet=[];both=[];clean=[];scale=1.34
 def coord(x,y):return (round(448+scale*x),round(706-scale*y))
 for k,a in world.items():
  frames=a['frames'][:-1];parts=[]
  for j,(meshes,bones) in enumerate(frames):
   if not full and j not in (0,len(frames)//2,len(frames)-1,round(.4*len(frames))):continue
   im=np.full((770,896,3),(24,30,45),'uint8')
   cv2.ellipse(im,(448,707),(171,14),0,0,360,(10,14,24),-1)
   for vs,uv,tr,alpha,_,name in meshes:
    v=np.array(vs,'f').reshape(-1,2);v*=[scale,-scale];v+=[448,706]
    uv=np.array(uv,'f');tr=np.array(tr,'i')
    draw(im.ctypes.data,tex.ctypes.data,v.ctypes.data,uv.ctypes.data,tr.ctypes.data,len(tr),alpha,1024,1024,0,0,1,1,1)
   pic=Image.fromarray(cv2.resize(im,(448,385),interpolation=cv2.INTER_AREA))
   ImageDraw.Draw(pic).text((12,360),['Thiên Hỏa Tôn Giả','Bách Lão','Thiên Lão'][i]+'   /   '+{'Idle':'Lơ lửng','Dung':'Thủ thế','Danh':'Ra đòn','Trung':'Trúng đòn','Nga':'Ngã','Nam':'Nằm','Day':'Đứng dậy'}[k]+'   1×',font=font,fill='#b8cce0')
   if not full:
    parts.append(np.array(pic)[42:385,37:411]);continue
   clean.append(pic);rig=pic.copy()
   for idx,(x,y,parent,ang) in enumerate(bones):
    if parent==0:continue
    p=coord(x,y);q=coord(*bones[parent][:2])
    cv2.line(im,p,q,(27,233,240),3,cv2.LINE_AA);cv2.circle(im,p,6,(9,30,36),-1);cv2.circle(im,p,4,(255,194,50),-1)
   rig.paste(Image.fromarray(cv2.resize(im,(448,385),interpolation=cv2.INTER_AREA)))
   ImageDraw.Draw(rig).text((12,360),['Thiên Hỏa Tôn Giả','Bách Lão','Thiên Lão'][i]+'   /   '+{'Idle':'Lơ lửng','Dung':'Thủ thế','Danh':'Ra đòn','Trung':'Trúng đòn','Nga':'Ngã','Nam':'Nằm','Day':'Đứng dậy'}[k]+'   1×',font=font,fill='#b8cce0')
   pair=Image.new('RGB',(896,385));pair.paste(pic);pair.paste(rig,(448,0));both.append(pair)
  if not full:sheet.append(np.hstack(parts))
  if full:
   encode(d/(k+'.gif'),clean[-len(frames):])
 if full:
  encode(d/'clean.gif',clean);encode(d/'bones.gif',both)
 else:
  cv2.imwrite('/tmp/np%d.png'%i,cv2.resize(np.vstack(sheet),None,fx=.64,fy=.64)[:,:,::-1])
if __name__=='__main__':
 for i in range(3):render(i,'gif' in sys.argv)
