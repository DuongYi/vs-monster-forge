import sys,subprocess,ctypes as ct,json,tempfile
from pathlib import Path
import numpy as np,cv2
from PIL import Image, ImageDraw,ImageFont
root=Path(sys.argv[1]);ref=Path(sys.argv[2])
def renderref(base,folder,keys):
 folder.mkdir(exist_ok=True)
 with tempfile.TemporaryDirectory() as tmp:
  tmp=Path(tmp)
  subprocess.run(['node','check04.mjs',base,tmp/'world'],check=True)
  subprocess.run(['cc','-O3','-fPIC','-shared','render06.c','-o',tmp/'d.so'],check=True)
  draw=ct.CDLL(str(tmp/'d.so')).draw
  draw.argtypes=[ct.c_void_p]*5+[ct.c_int,ct.c_float,ct.c_int]
  tex=np.array(Image.open(base.with_suffix('.png')).convert('RGBA'))
  data=json.loads((tmp/'world').read_text())
  for k in keys:
   dest=folder/k;dest.mkdir(exist_ok=True)
   for i,(meshes,_) in enumerate(data[k]['frames'][:-1]):
    buf=np.full((770,896,3),[24,30,45],np.uint8)
    cv2.ellipse(buf,(448,704),(216,14),0,0,360,(12,18,28),-1)
    for vs,uv,tr,alpha,page,part in meshes:
     pts=np.array(vs,np.float32).reshape(-1,2)
     pts[:,0]+=292 if base.name=='wolf' else 320
     pts[:,1]=503-pts[:,1];pts*=1.4
     uv=np.array(uv,np.float32);tr=np.array(tr,np.int32)
     draw(buf.ctypes.data,tex.ctypes.data,pts.ctypes.data,uv.ctypes.data,tr.ctypes.data,len(tr),alpha,len(tex))
    Image.fromarray(cv2.resize(buf,(448,385),interpolation=cv2.INTER_AREA)).save(dest/f'{i:03}.webp',lossless=True,method=0)
if sys.argv[-1]=='test':
 for n in ('27','32'):renderref(root/n/'rig',Path('/tmp/check06'+n),['Die'])
 sys.exit()
if not (root/'V3'/'Death'/'000.webp').exists():renderref(ref,root/'V3',['Idle','Walk','Death'])
if sys.argv[-1]=='ref':sys.exit()
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',16)
for key,v3 in [('Move','Walk'),('Idle','Idle'),('Die','Death')]:
 files=[sorted((root/n/(v3 if n=='V3' else key)).glob('*.webp')) for n in ['V3','27','28','32']]
 count=max(map(len,files))
 proc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size','704x622','-framerate','25' if key=='Die' else '50','-i','-','-vf','split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=bayer:bayer_scale=4',str(root/(key+'-V3.gif'))],stdin=subprocess.PIPE)
 for j in range(count):
  im=Image.new('RGB',(704,622),(24,30,45));d=ImageDraw.Draw(im)
  for i,title in enumerate(['U Viêm Ma Lang   /   V3','Tuyết Ma Vương   /   0.6','Lang Vương Đầu Đàn   /   0.6','Khôi Lỗi Hộ Viện   /   0.6']):
   x=352*(i%2);y=311*(i//2)
   im.paste(Image.open(files[i][int(j*len(files[i])/count)]).resize((330,284),Image.Resampling.LANCZOS),(x+11,y+23))
   d.text((x+176,y+14),title,font=font,anchor='mm',fill='#8de3d1' if i==0 else '#e6edff')
  d.line((352,0,352,622),fill='#344360');d.line((0,311,704,311),fill='#344360')
  proc.stdin.write(im.tobytes())
 if key=='Die':
  for _ in range(24):proc.stdin.write(im.tobytes())
 proc.stdin.close();assert proc.wait()==0
