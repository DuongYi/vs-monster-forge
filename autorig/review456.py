"""Build 1x motion comparisons from the rendered client rigs."""
from audit456 import out, source
from PIL import Image,ImageDraw,ImageFont
import json,subprocess,concurrent.futures,zipfile,re
names={56:'Cổ Hà',59:'Tiên Phong Mộ Lan',30:'Thiếu Chủ Huyết Tông',31:'Trưởng Lão Huyết Tông',42:'Lâm Tu Nhai',45:'Tháp Linh',51:'Vẫn Lạc Tâm Viêm',63:'Hắc Minh Vệ',67:'Thú Nhân Mộ Lan Cốc',61:'Nham Tương Hỏa Linh'}
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',16)
def encode(path,frames):
 p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','%dx%d'%frames[0].size,'-r','50','-i','-','-vf','split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=bayer:bayer_scale=4','-loop','0',str(path)],stdin=subprocess.PIPE)
 for im in frames:p.stdin.write(im.tobytes())
 p.stdin.close();assert p.wait()==0
 with Image.open(path) as g:
  assert g.n_frames==len(frames)
  for j in range(g.n_frames):g.seek(j);g.load();assert g.info['duration']==20
def make(n):
 d=out/str(n);q=json.loads((d/'qa.json').read_text())
 def get(k,i):return Image.open(d/k/f'{i:03}.webp').convert('RGB')
 if n in [56,59,63,67]:
  fs=[]
  for i in range(q['Move']['samples']):
   im=get('Move',i);dest=Image.new('RGB',(800,385),'#181e2d');dest.paste(im)
   dest.paste(im.crop((136,241,312,365)).resize((352,248),Image.Resampling.LANCZOS),(448,94))
   g=ImageDraw.Draw(dest);g.line((447,15,447,367),fill='#3a445d')
   for x,s in [(16,names[n]+'   ·   Move   /   1×'),(460,'Bàn chân   ·   Phóng lớn 2 lần')]:g.text((x,14),s,font=font,fill='#e6f3ff')
   g.line((450,316,800,316),fill='#4a5a73')
   fs.append(dest)
  encode(d/'Foot.gif',fs)
 if n in (61,63,67):return
 fs=[]
 for i in range(1,5):
  a=f'S{i}_Gong';b=f'S{i}_Tung'
  if b not in q:break
  full=[]
  for k in [a,b]:
   for j in range(q[k]['samples']):
    f=get(k,j);full.append(f);cut=k==b and j>=23
    left=get('Idle',j-23) if cut else f
    dest=Image.new('RGB',(896,385),'#181e2d');dest.paste(left);dest.paste(f,(448,0))
    g=ImageDraw.Draw(dest);g.line((447,10,447,375),fill='#3d4a62')
    g.text((15,10),names[n]+f'   /   S{i}   ·   1×',font=font,fill='white')
    g.text((463,10),'Clip Spine đầy đủ',font=font,fill='white')
    g.text((15,34),'Mô phỏng về Idle' if cut else 'Mốc AI   0,45 s',font=font,fill='#ffbc8a')
    g.text((463,34),('Tung chiêu   %.2f s'%q[b]['duration']).replace('.',','),font=font,fill='#89e8ce')
    if cut:
     g.rectangle((0,381,446,384),fill='#ec975f')
     g.rectangle((448,381,448+447*(j+1)/q[b]['samples'],384),fill='#75d9c3')
    fs.append(dest)
  encode(d/f'Skill{i}.gif',full)
 encode(d/'Compare.gif',fs)
 print(n,'verified',flush=True)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(make,names))
