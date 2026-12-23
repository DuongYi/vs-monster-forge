from early_fix import out
from trio_review import delays
from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import json,subprocess,concurrent.futures,zipfile,re
names={59:'Xích Hộ Pháp',53:'Khôi Lỗi Thi Đấu',54:'Hỏa Tinh Khôi Lỗi',55:'Địa Hỏa Ma Thạch',29:'Thủ Lĩnh Hắc Phong Đạo',33:'Bá Nhu Vương',34:'Hổ Gia',35:'Thủ Hộ Linh Tàng Thư Các'}
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',16)
timing=json.loads((out/'timing.json').read_text())
def write(name,items):
 size=items[0][0].size
 p=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','%dx%d'%size,'-r','50','-i','-','-vf','split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=bayer:bayer_scale=4','-loop','0',str(out/name)],stdin=subprocess.PIPE)
 for f,_ in items:p.stdin.write(f.tobytes())
 p.stdin.close();assert p.wait()==0
 raw=bytearray((out/name).read_bytes())
 for pos,(_,delay) in zip(delays(raw),items,strict=True):raw[pos:pos+2]=delay.to_bytes(2,'little')
 (out/name).write_bytes(raw)
 with Image.open(out/name) as g:
  assert g.n_frames==len(items)
  for j,(_,delay) in enumerate(items):
   g.seek(j);g.load();assert g.info['duration']==10*delay
def make(n):
 d=out/str(n);q=json.loads((d/'qa.json').read_text())
 allframes=[];comparison=[]
 for i in range(1,4 if n in (34,59) else 3):
  frames=[]
  for k in [f'S{i}_Gong',f'S{i}_Tung']:
   count=q[k]['samples'];cs=round(100*q[k]['duration'])
   if n<50 and 'Tung' in k:assert cs==round(timing[str(n)][i-1]*100)
   for j in range(count):
    f=Image.open(d/k/f'{j:03}.webp').convert('RGB')
    delay=round((j+1)*cs/count)-round(j*cs/count)
    frames.append((f,delay))
    single=f.copy();g=ImageDraw.Draw(single)
    g.text((16,12),f'{names[n]}   ·   S{i}   /   1×',fill='#e9f4ff',font=font)
    g.text((16,38),'Gồng' if 'Gong' in k else 'Tung',fill='#9be7ce',font=font)
    allframes.append((single,delay))
    if n<50:
     pair=Image.new('RGB',(896,385));pair.paste(f,(448,0))
     cut='Tung' in k and j>=23
     pair.paste(Image.open(out.parent/'review-early'/str(n)/'Idle.gif').convert('RGB') if cut else f,(0,0))
     g=ImageDraw.Draw(pair);g.line((447,0,447,385),fill='#445063')
     g.text((15,12),f'{names[n]}   /   S{i}',fill='white',font=font)
     g.text((15,38),'Mốc cũ   0,45 s' if not cut else 'Về Idle',fill='#ffb68b',font=font)
     g.text((464,12),'Đủ chuyển động   /   1×',fill='white',font=font)
     g.text((464,38),('Tung   %.2f s'%timing[str(n)][i-1]).replace('.',','),fill='#99f1c3',font=font)
     comparison.append((pair,delay))
  write(f'{n}/Skill{i}.gif',frames)
 write(f'{n}/Skills.gif',allframes)
 if comparison:write(f'{n}/Compare.gif',comparison)
 print(n,'verified',flush=True)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(make,names))
 pair=[]
 for i in (1,2):
  for k in [f'S{i}_Gong',f'S{i}_Tung']:
   for f in sorted((out/'53'/k).glob('*.webp')):
    im=Image.new('RGB',(896,385))
    for x,n in [(0,53),(448,55)]:
     im.paste(Image.open(out/str(n)/k/f.name),(x,0))
     ImageDraw.Draw(im).text((x+15,15),f'{names[n]}   /   S{i}   ·   '+('Gồng' if 'Gong' in k else 'Tung'),font=font,fill='white')
    pair.append((im,2))
 write('Charge.gif',pair)
 html="""<!doctype html><html lang=vi><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Rà soát kỹ năng</title><style>body{background:#111623;color:#f4f7ff;max-width:896px;margin:auto;padding:24px;font:16px/1.55 system-ui}a{color:#8edeff;margin-right:18px;display:inline-block}img{display:block;max-width:100%;border-radius:12px;margin:14px auto}h2{margin-top:36px}</style><h1>Gồng và tung chiêu · 1×</h1><p>Mỗi chiêu phát một lượt gồng rồi tung. Trong trận, thời gian gồng tùy cảnh báo. Bốn GIF so sánh mô phỏng mốc cũ bằng cách chuyển sang tư thế Idle ở khung 0,46 giây, sát mốc 0,45 giây. Bên phải phát đủ clip.</p><img src="Charge.gif">"""
 for n,name in names.items():
  html+=f'<h2>{n} · {name}</h2><img loading=lazy src="{n}/'+('Compare' if n<50 else 'Skills')+'.gif">'
  for key,title in [('Skills','Tất cả chiêu'),('Skill1','Chiêu 1'),('Skill2','Chiêu 2'),('Skill3','Chiêu 3'),('Move','Đi bộ'),('Attack_1','Đánh 1'),('Attack_2','Đánh 2'),('Idle','Đứng'),('Die','Gục ngã')]:
   if (out/f'{n}/{key}.gif').exists():html+=f'<a href="{n}/{key}.gif">{title}</a>'
 (out/'Review.html').write_text(html+'</html>')
 with zipfile.ZipFile(out/'Review.zip','w') as z:
  for f in {'Review.html',*re.findall('(?:src|href)="([^"]+)"',html)}:z.write(out/f,f)
