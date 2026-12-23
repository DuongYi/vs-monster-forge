from death_batch2 import D,duration
acts={'Die':duration}
from PIL import Image,ImageDraw,ImageFont
import subprocess,sys
names=['Khôi Lỗi Thi Đấu','Hỏa Tinh Khôi Lỗi','Địa Hỏa Ma Thạch','Địa Viêm Tông Đệ Tử','Tâm Viêm Hỏa Linh']
keys=['Idle','Move','Move','Attack_1','Attack_2','S1_Gong','S1_Tung','S2_Gong','S2_Tung','Die']
variant=sys.argv[1]
ns={'Golems':[53,54,55],'Fire':[56,57]}.get(variant,list(range(53,58)))
if variant=='Move':keys=['Move','Move']
if variant=='Combat':keys=keys[3:-1]
if variant=='Fall':keys=['Die']
w=248 if len(ns)==5 else 390;h=round(w*.87);width=w*len(ns);height=h+64
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',16 if w==248 else 19)
p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{width}x{height}','-framerate','50','-i','-','-vf','split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=bayer:bayer_scale=4',str(D/(variant+'.gif'))],stdin=subprocess.PIPE)
for k in ['Die']:
 for j in [0]*12+list(range(round(acts[k]*50))):
  im=Image.new('RGB',(width,height),'#181e2d');draw=ImageDraw.Draw(im)
  for idx,n in enumerate(ns):
   src=Image.open(D/str(n)/k/f'{j:03}.webp')
   im.paste(src.crop((22,25,426,376)).resize((w,h),Image.Resampling.LANCZOS),(w*idx,32))
   draw.text((w*idx+w//2,21),str(n)+'   '+names[n-53],font=font,anchor='mm',fill=['#ffce88','#ff975d','#ff7873','#f8dcba','#ffcc53'][n-53])
  draw.text((width//2,height-19),k+'   /   1×',font=font,anchor='mm',fill='#eaf0fa')
  p.stdin.write(im.tobytes())
 if k=='Die' or k.startswith('Attack') or 'Tung' in k:
  for _ in range(28 if k=='Die' else 12):p.stdin.write(im.tobytes())
p.stdin.close();assert p.wait()==0
