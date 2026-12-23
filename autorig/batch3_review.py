from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import subprocess,sys
D=Path(__file__).resolve().parent.parent/'workspace/autorig/batch3-walk'
names={29:'Thủ Lĩnh Hắc Phong Đạo',33:'Bá Nhu Vương – Trấn Quan',34:'Hổ Gia',35:'Thủ Hộ Linh Tàng Thư Các'}
tag=sys.argv[1];ns={'Blade':[29,33],'Spirit':[34,35],'HoGia':[34]}.get(tag,list(names))
if tag in ("Move","Feet"):ns=[29,33,34]
keys=['Idle','Move','Move','Attack_1','Attack_2','S1_Gong','S1_Tung','S2_Gong','S2_Tung','Die']
if tag in ("Move","Feet"):keys=['Move','Move']
if tag=='Combat':keys=keys[3:-1]
if tag=='Die':keys=['Die']
if tag=='HoGia':keys=['S3_Gong','S3_Tung']
if tag=='Spirit':keys[-1:-1]=['S3_Gong','S3_Tung']
w=308 if len(ns)==4 else 438;h=round(w*.8);width=w*len(ns);height=h+62
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',16 if len(ns)==4 else 18)
p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',f'{width}x{height}','-framerate','50','-i','-','-vf','split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=bayer:bayer_scale=4',str(D/(tag+'.gif'))],stdin=subprocess.PIPE)
for k in keys:
 frames=sorted((D/str(ns[0])/k).glob('*.webp'));assert frames,k
 for j,f in enumerate(frames):
  im=Image.new('RGB',(width,height),'#181e2d');draw=ImageDraw.Draw(im)
  for idx,n in enumerate(ns):
   path=D/str(n)/k/f.name
   if n==35 and k.startswith('S3'):path=D/'35/Idle'/f'{j:03d}.webp'
   a=Image.open(path)
   im.paste(a.crop((139,232,309,368) if tag=="Feet" else (25,65,423,383)).resize((w,h),Image.Resampling.LANCZOS),(w*idx,31))
   draw.text((w*idx+w//2,20),str(n)+'  '+names[n],font=font,anchor='mm',fill={29:'#f3b488',33:'#fbe19c',34:'#f0bcec',35:'#abeaff'}[n])
  label='Hổ Gia  /  '+k if k.startswith('S3') else k
  draw.text((width//2,height-18),label+'   •   1×',font=font,anchor='mm',fill='#eaf0fa')
  p.stdin.write(im.tobytes())
 if k=='Die' or k.startswith('Attack') or 'Tung' in k:
  for _ in range(25 if k=='Die' else 11):p.stdin.write(im.tobytes())
p.stdin.close();assert p.wait()==0
