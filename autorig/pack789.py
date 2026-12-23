from review789 import *
from PIL import ImageSequence
files=[]
html="""<!doctype html><html lang=vi><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Kiểm tra động tác • Đợt 7–9</title><style>body{margin:0 auto;padding:24px;max-width:1000px;background:#101622;color:#edf4ff;font:16px/1.5 system-ui}a{color:#89efdc}img{display:block;max-width:100%;border-radius:10px;margin:10px 0}summary{cursor:pointer;padding:8px 0;color:#98e3ff}h2{margin-top:36px}p{color:#bcc9de}section{border-top:1px solid #344059;margin-top:24px}small{color:#ffc385}</style>
<h1>Kiểm tra động tác · Đợt 7–9</h1><p>9 boss · 117 clip Spine · 50 hình/giây. Mở từng mục để xem GIF 1×. Bản có xương hiển thị các điểm gốc đùi, gối và cổ chân trên cùng hình.</p>
<p>Với 36 skill, bên trái mô phỏng về Idle ở khung đầu tiên sau 0,45 giây. Bên phải phát hết 1,12 giây tung chiêu. Hai bên dùng cùng rig hiện tại. Đây là bản dựng để kiểm tra thời lượng, không phải video chiến đấu.</p>"""
def item(title,f):
 global html
 files.append(f);html+=f'<details><summary>{title}</summary><a href="{f}">Mở GIF riêng</a><img loading=lazy src="{f}" alt="{title}"></details>'
html+='<h2>So sánh nhanh</h2>'
for i,v in enumerate(['Xích Lão','Thanh Lão','Hoàng Lão']):item(v+' · Move dạng thú và dạng người',f'Move{i}.gif')
for i in [7,8,9]:item(f'Đợt {i} · Die',f'Die{i}.gif')
item('Đợt 9 · Đánh thường','Attack9.gif')
for i,n in enumerate(cameras):
 html+=f'<section id="boss{n}"><h2>Đợt {7+i//3} · {names[n]}</h2>'
 if i<6:html+='<p>Chú ý chân sau khi nhấc gót và lúc thu chân dưới thân khi quỳ.'+(' Đối chiếu lúc bàn tay mở với lúc vũ khí bắt đầu rời tay.' if i%3!=1 else '')+'</p>'
 else:html+='<p>Chú ý bàn chân trước trượt khi đánh và khoảng cách từ hông đến gối lúc đổ người.</p>'
 for k in ['Move' if i<6 else 'Attack_1','Die']:item(k+' · Thành phẩm và xương chân',n+'/'+k+'-legs.gif')
 for j in range(1,5):item(f'Skill {j} · Mốc hiện tại và clip đầy đủ',n+f'/Skill{j}.gif')
 html+='</section>'
(out/'index.html').write_text(html+'</html>')
for f in files:
 with Image.open(out/f) as im:
  assert im.info['loop']==0 and im.n_frames>1
  assert all(frame.info['duration']==20 for frame in ImageSequence.Iterator(im)),f
  if 'Skill' in f:assert im.n_frames==84
with zipfile.ZipFile(out/'Review789.zip','w') as z:
 for f in files+['index.html','Unity.txt','Animator.txt']:z.write(out/f,f)
with zipfile.ZipFile(out/'Review789.zip') as z:assert z.testzip() is None
print('verified',len(files))
