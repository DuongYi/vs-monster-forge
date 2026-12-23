from review1013 import *
from PIL import ImageSequence
ns=list(cameras)
tasks=[(ns[3*i:3*i+3],k,f'{k}-{i+10}.gif') for i in range(3) for k in ['Die','Attack_1']]
with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(lambda t:group(*t),tasks))
files=[]
html="""<!doctype html><html lang=vi><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Kiểm tra Spine • Đợt 10–13</title><style>body{max-width:1000px;margin:24px auto;padding:16px;background:#101725;color:#f1f5ff;font:16px/1.5 system-ui}a,summary{color:#90ebd1;cursor:pointer}details{margin:10px 0}img{display:block;max-width:100%;border-radius:8px;margin:12px 0}h2{margin-top:38px}p{color:#c6d3e5}section{border-top:1px solid #354159;margin:20px 0}small{color:#ffca8a}</style>
<h1>Rà soát chuyển động · Đợt 10–13</h1><p>10 boss · 130 clip · GIF 1×, 50 hình/giây. Ảnh dựng từ rig của client. Bản có xương nối gốc đùi, đầu gối và cổ chân.</p>
<p>Đợt 10–11 có 24 pha tung chiêu dài 1,12 giây nhưng chỉ được cấp 0,45 giây. GIF bên trái mô phỏng trả về Idle ở khung đầu tiên sau mốc này, bên phải chạy hết clip. Đây là bản đối chiếu thời lượng, chưa sửa chuyển động.</p>
<h2>So sánh nhanh</h2>"""
def add(title,file):
 global html
 files.append(file)
 html+=f'<details><summary>{title}</summary><a href="{file}">Mở GIF riêng</a><img loading="lazy" src="{file}" alt="{title}"></details>'
for units,k,f in tasks:add(f'Đợt {10+ns.index(units[0])//3} · {k}',f)
for i,n in enumerate(ns):
 d=out/n;q=json.loads((d/'motion.json').read_text())
 html+=f'<section><h2>Đợt {10+i//3} · {names[n]}</h2>'
 if n=='52':
  html+='<p>Không thấy lỗi tương tự cần sửa. Độ dài đùi giữ ổn định khi ngã. Cả 4 pha tung khớp mốc 0,84 giây.</p>'
 elif n!='65_2':
  a,m,M,_=q['leg0']
  html+=f'<p>Khi đánh thường, chân trước dịch 35 đơn vị ngang và không nhấc lên. Khi ngã, khoảng cách từ gốc đùi đến gối bên gần thay đổi từ {a:g} xuống {m:g} đơn vị rig.</p>'
  for k in ['Die','Attack_1']:add(k+' · Thành phẩm và xương chân',n+'/'+k+'-legs.gif')
  add('Attack_2 · Thành phẩm',n+'/Attack_2.gif')
 else:html+='<p>Thân khói không có chân. Cần xem lại thời lượng cả 4 skill.</p>'
 if i<6:
  for j in range(1,5):add(f'Skill {j} · So sánh thời lượng',f'{n}/Skill{j}.gif')
 html+='</section>'
(out/'index.html').write_text(html+'</html>')
for log,filename,pattern,expected in [('audit1013','Unity','^(WINDOW|VERIFIED)',50),('probe1013','Animator','^PROBE',40)]:
 lines=[l for l in Path('/tmp/Run-'+log+'.log').read_text().splitlines() if re.match(pattern,l)]
 assert len(lines)==expected
 (out/(filename+'.txt')).write_text('\n'.join(lines))
for f in files:
 with Image.open(out/f) as im:
  assert im.info['loop']==0 and im.n_frames>1 and all(x.info['duration']==20 for x in ImageSequence.Iterator(im)),f
  if 'Skill' in f:assert im.n_frames==84
with zipfile.ZipFile(out/'Review1013.zip','w') as z:
 for f in files+['index.html','Unity.txt','Animator.txt']+[n+'/motion.json' for n in ns]:z.write(out/f,f)
with zipfile.ZipFile(out/'Review1013.zip') as z:assert z.testzip() is None
print(len(files),'GIFs validated')
