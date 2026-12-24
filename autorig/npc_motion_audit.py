from npc_remaining import *
from PIL import ImageDraw
from review456 import font
d=OUT/'NPC_18-v2'
notes=[
'Thiếu nhắm mắt, đưa tay ra và xòe ngón. Tóc và vạt váy ít bung hơn.',
'Thiếu siết hai nắm tay rồi thả, hạ vai và cúi đầu.',
'V2 đã thêm vuốt râu, chuyển động tay áo, nhả râu và chớp mắt. Bản client ở cuối mục để đối chiếu.',
'Thiếu nhắm mắt, nhích tay giữ kiếm và nhịp áo trắng bung theo tóc.',
'Thiếu nhịp tia điện tím sáng mạnh rồi rút lại quanh hai cổ tay. Ngực nở, vai nhấc còn nhẹ.',
'Thiếu nhắm mắt, đổi nét mặt và nhịp vung hai đuôi tóc.',
'Đã đâm thương. Chưa hạ trọng tâm và bước dài như gốc. Thiếu chớp xanh ở mũi thương và đặt thương xuống khi nằm.',
'Đã đẩy chưởng. Thiếu nhịp cuộn khí sát tay trước khi đẩy và bước chân trụ rộng. Dải khí vẫn hiện lúc nằm.',
'Thiếu đổi tay tụ lửa, vươn tay phóng lửa và nhấc chân sau. Đạn của game chạy riêng. Thiếu nhắm mắt khi đứng.',
'Thiếu lao người đấm thẳng và mở tay thu quyền. Quầng tím vẫn bám nắm tay lúc nằm.',
'Đã có chuyển động lơ lửng, tóc, râu và lửa. Chưa thấy mất hẳn cử chỉ lớn. Lửa trên búi tóc và mép lửa dưới thân biến đổi ít hơn.',
'Đã đẩy tay nhưng thiếu xòe ngón và hạ tấn. Khi nằm chưa co người và chống tay như gốc.',
'Đã vung phất trần. Thiếu bước tấn, tay còn thấp và tua chưa quét ngang đủ xa. Khi dậy chưa chống tay rõ.']
html="""<!doctype html><html lang=vi><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Đối chiếu chuyển động NPC</title><style>body{max-width:1080px;margin:40px auto;background:#101725;color:#e3edf8;font:16px/1.55 system-ui;padding:0 4%}section{border-top:1px solid #475770;margin:30px 0}a{color:#80e4cc;display:inline-block;margin:4px 10px 4px 0}img{max-width:100%;height:auto}summary{cursor:pointer;padding:8px 0;color:#ffca88}small{color:#afc1da}p{max-width:800px}div{display:flex;align-items:center;gap:6px;flex-wrap:wrap}</style>
<small>NPC　/　13 bộ · 43 động tác · 124 khung nguồn</small><h1>Đối chiếu FBF và Spine</h1>
<p>Mở từng động tác để xem các khung nguồn theo số thứ tự và GIF Spine 1×. Các khung tĩnh cho thấy tư thế, không biểu thị thời lượng. Chỉ Mang Thiên Xích có bản thử V2.</p>
<p>Cả sáu đồng hành đều cần xem lại cách đứng dậy. Bản Spine nghiêng người trở lại thay vì chống tay hoặc chống vũ khí rồi mới đứng. Bốn đồng hành đánh số còn thiếu tia va chạm trong hình nhân vật khi trúng đòn. Hiệu ứng do game phát riêng nằm ngoài phép so sánh này.</p>
"""
nav='';body='';count=0;total=0
for j in [2,0,1,3,4,5,10,6,7,8,9,11,12]:
 r=Body(j) if j<10 else Rig(j-10)
 sub=r.dir.name;name=(labels+['Thiên Hỏa Tôn Giả','Bách Lão','Thiên Lão'])[j]
 rig=json.loads((r.dir/'rig.json').read_text())
 name+=' · '+('Bản đồ' if 'Idle' in rig['animations'] else 'Đồng hành')
 nav+=f'<a href="#{sub}">{name}</a>'
 body+=f'<section id="{sub}"><h2>{name}</h2><p>{notes[j]}</p>'
 for key in rig['animations']:
  count+=1
  files=sorted(r.src.glob(('[1-9]' if key=='Idle' else key.lower()+'[1-9]')+'.png'));total+=len(files)
  assert files
  strip=Image.new('RGB',(224*len(files),230),'#181e2d')
  for k,f in enumerate(files):
   a=Image.open(f).convert('RGBA').resize((224,224),Image.Resampling.LANCZOS);strip.paste(a,(224*k,0),a)
   ImageDraw.Draw(strip).text((224*k+6,2),str(k+1),font=font,fill='#adbbcd')
  png=sub+'-'+key+'.png';strip.save(d/png)
  path='.' if j==2 else '../'+sub
  body+=f'<details {"open" if j==2 else ""}><summary>{key} · {len(files)} khung gốc</summary><img loading="lazy" src="{png}"><div><img loading="lazy" src="{path}/{key}.gif"><a href="{path}/bones.gif">Xem bộ xương</a></div></details>'
 if j==2:body+='<a href="../NPC_18/Idle.gif">Idle cũ trong client</a>'
 body+='</section>'
assert count==43 and total==124
(d/'index.html').write_text(html+nav+body+'</html>')
