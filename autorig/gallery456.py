from review456 import names,out,source
from pathlib import Path
from PIL import Image
import re,json,zipfile,csv
log=Path('/tmp/Run-audit456.log').read_text()
probe=Path('/tmp/Run-probe456.log').read_text()
notes={56:'Xem chiêu 4 trước. Mốc chuyển trạng thái rơi vào khoảng 35% clip tung. Khi đi, giày chân xa đổi từ đế phẳng sang đạp mũi đúng lúc lặp bước, góc đổi khoảng 11° trong 20 ms.',59:'Khi về Idle, nhát chùy có thể mất đoạn thu tay và phần áo choàng đi theo sau. Chiêu 3 cũng đổi góc cán chùy nhanh cuối pha gồng.',63:'Khi khuỵu xuống, chân bị vạt áo che gần hết, khó nhìn ra điểm chống gối. Xem thêm lúc đổi chân trụ ở Move.',67:'Phần cẳng chân bị thân và lông che khi khuỵu. Lúc đi, cổ chân đổi hướng nhanh ở nhịp tiếp đất.',61:'Chưa thấy lỗi rõ ở thân. Một số hạt lửa đặt lại vị trí khi đã tắt hoặc gần như trong suốt.',30:'Xem đoạn thu kiếm và tan vệt đòn ở cuối chiêu.',31:'Xem đoạn hạ trượng sau khi ra đòn.',42:'Xem đoạn thu kiếm và kết thúc hiệu ứng gió.',45:'Kiểm tra hiệu ứng nguyên tố khi trở về tư thế chờ.',51:'Xem đoạn cổ và đầu rắn trở về sau khi phóng lửa.'}
page="""<!doctype html><html lang=vi><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Đợt 4–6 · Rà soát chuyển động</title><style>body{margin:auto;padding:20px;max-width:900px;font:16px/1.52 system-ui;background:#101420;color:#eaf0fa}h1,h2{line-height:1.25}section{border-top:1px solid #3b4255;padding:14px 0 30px}a{display:inline-block;color:#87dfff;margin:6px 16px 6px 0}img{max-width:100%;display:block;margin:15px auto;border-radius:12px}p{color:#c8d2e3}strong{color:#ffce99}small{color:#9ae6cd}nav{padding-bottom:18px}</style><h1>Đợt 4–6 · Chuyển động 1×</h1><p>10 nhân vật · 98 clip Spine · 50 FPS. GIF dựng từ rig trong client. Ở 7 boss, bên trái mô phỏng việc yêu cầu Idle sau 0,45 giây, bên phải phát đủ clip. Vạch cam đánh dấu phần có thể mất. Mỗi chiêu phát một lượt gồng. Thời gian cảnh báo trong trận có thể khác.</p><p>Unity đã thử chuyển Idle bằng controller thật tại khung 0,46 giây. Đây là tình huống kiểm thử, không phải bản ghi trận đấu. Với các ảnh chân, phần bên phải được phóng to 2 lần, tốc độ giữ nguyên.</p><nav>"""
page+=''.join(f'<a href="#n{n}">{n} · {s}</a>' for n,s in names.items())+'</nav>'
rows=[]
for n,label in names.items():
 d=out/str(n);batch=5 if n in (61,63,67) else 6 if n in (56,59) else 4
 page+=f'<section id="n{n}"><small>ĐỢT {batch}  ·  {"MONSTER" if batch==5 else "BOSS"} {n}</small><h2>{label}</h2><p>{notes[n]}</p>'
 if batch!=5:
  values=[]
  for j,t,length,c in re.findall(rf'^WINDOW Boss_{n} (\d) (\S+) (\S+) (\S+)',log,re.M):
   progress=float(re.search(rf'PROBE {n} S{j}_Tung wasTung=True progress=([\d.]+) idle=True',probe)[1])
   values.append(f'S{j} · {length.replace(".",",")} s')
   rows.append([n,label,j,t,length,c,round(100*progress,1)])
  page+='<strong>Tung chiêu &nbsp; '+ ' &nbsp; / &nbsp; '.join(values) +'</strong>'
 for key in (['Compare','Foot'] if batch!=5 else ['Foot','Die'] if n!=61 else ['Idle']):
  if (d/f'{key}.gif').exists():page+=f'<img loading=lazy src="{n}/{key}.gif">'
 for key,title in [('Compare','So sánh'),('Foot','Cận chân'),('Move','Move'),('Die','Die'),('Idle','Idle'),('Attack_1','Đánh 1'),('Attack_2','Đánh 2')]+[(f'Skill{i}',f'Chiêu {i}')for i in range(1,5)]:
  if (d/f'{key}.gif').exists():page+=f'<a href="{n}/{key}.gif">{title}</a>'
 page+='</section>'
assert len(rows)==24
with (out/'Timing.csv').open('w',encoding='utf-8-sig',newline='') as f:
 w=csv.writer(f);w.writerow(['Boss','Tên','Chiêu','AI kết thúc (s)','Độ dài clip (s)','Tiếp xúc (s)','Đã phát khi yêu cầu Idle ở 0,46s (%)']);w.writerows(rows)
page+='<a href="Timing.csv">Bảng kiểm tra 24 chiêu</a></html>'
(out/'Review.html').write_text(page)
files={'Review.html',*re.findall('(?:href|src)="(?!#)([^"]+)"',page)}
with zipfile.ZipFile(out/'Review.zip','w') as z:
 for f in sorted(files):
  if f.endswith('.gif'):
   with Image.open(out/f) as im:
    assert im.n_frames>1
    for i in range(im.n_frames):im.seek(i);assert im.info['duration']==20
  z.write(out/f,f)
with zipfile.ZipFile(out/'Review.zip') as z:assert z.testzip() is None
print(len(files)-2,'gifs verified')
