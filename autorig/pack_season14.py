from season14 import *
import zipfile
names=dict(zip([62,64,65,66,68,69,70,71,72,73,74,75,76,77],['Huyết Vệ Huyết Tông','Truy Sát Đội Vân Lam','Hộ Sơn Đệ Tử Vân Lam','Đệ Tử Kim Nhạn Tông','Bọ Cạp Độc','Vạn Hạt Môn Đồ','Đệ Tử Ma Viêm Cốc','Đệ Tử Hắc Hoàng Tông','Hắc Giác Tích Dịch','Hư Không Thú','Hộ Vệ Hồng Gia','Đệ Tử Phong Lôi Các','Hung Lang Thiên Mục','Lôi Ưng']))
groups=[('Ưu tiên sửa chuyển tư thế',[(74,'Move','Move → Idle','Khi dừng, đao đổi từ phía sau ra trước trong một khung hình. Cần một nhịp đưa đao qua hông.'),(72,'Attack_2','Đòn 2 → Idle','Sau khi phun lửa, chân sau và thân bật về thế đứng. Cần thu trọng tâm trước khi kết thúc đòn.')]),('Cùng lỗi hạ đao khi bước',[(n,'Move','Move','Ở khoảng 0,4 giây, mũi đao xuống dưới đế giày. Nên giới hạn góc cổ tay ở nhịp tay đưa về sau.') for n in [64,65,70,75]]),('Cần duyệt thêm về dáng',[(73,'Move','Move','Hai bàn chân quét quãng đường khác nhau khi chống đất, dễ tạo cảm giác bước lệch. Cần đối chiếu thêm tốc độ dịch chuyển trong trận.'),(77,'Die','Die','Cánh cụp và thân hạ sớm, nửa sau gần như giữ nguyên. Xem có cần thêm độ rơi và nhịp chạm đất không.')])]
html="""<!doctype html><html lang=vi><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Mùa 3 · Kiểm tra Spine</title><style>body{max-width:950px;margin:auto;padding:4%;background:#0d1320;color:#f3f6ff;font:16px/1.55 system-ui}p{color:#c5d1e5}section{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,340px),1fr));gap:20px}article{background:#181e2d;border-radius:15px;overflow:hidden}article p,h3{margin:16px 20px}img{width:100%;display:block}h2{margin-top:38px;color:#8fdcce}small{color:#f1c48c}</style><small>MÙA 3　 /　 SPINE　 /　 1×</small><h1>Kiểm tra chuyển động của 14 quái</h1><p>Đã kiểm tra Idle, Move, Attack_1, Attack_2 và Die trên từng mẫu. GIF dựng từ dữ liệu Spine của client, 50 hình/giây, camera cố định trong từng GIF. Đường ngang đánh dấu gốc rig. Với 72 và 74, đoạn cuối là 0,6 giây Idle theo cấu hình chuyển tức thời. GIF lặp để xem lại, trong game đòn đánh và Die chỉ phát một lần. Nhấn vào ảnh để mở riêng.</p>"""
files=[]
for title,rows in groups:
 html+=f'<h2>{title}</h2><section>'
 for n,k,label,note in rows:
  f=out/f'{n}-{k}.gif';files.append(f)
  with Image.open(f) as im:
   t=0
   for i in range(im.n_frames):im.seek(i);im.load();t+=im.info['duration']
   assert abs(t-float(json.loads(f.with_suffix('.json').read_text())['dur'])*1000-(600 if n in [72,74] else 0))<=10
  html+=f'<article><a href="{f.name}"><img alt="{names[n]}" src="{f.name}"></a><h3>{n} · {names[n]}</h3><p><small>{label}　·　{t/1000:.2f} s</small><br>{note}</p></article>'
 html+='</section>'
html+='<h2>Chưa thấy lỗi rõ trong 5 động tác</h2><p>'+' · '.join(f'{n} {names[n]}' for n in [62,66,68,69,71,76])+'</p><p>Đây là bản xem rig tại chỗ. Chưa đo trượt chân theo vận tốc bản đồ hay thời điểm sát thương trong trận.</p></html>'
(out/'index.html').write_text(html)
with zipfile.ZipFile(out/'Mua3-Spine-1x.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in files+[out/'index.html',out/'states.txt']:z.write(f,f.name)
with zipfile.ZipFile(out/'Mua3-Spine-1x.zip') as z:assert z.testzip()==None
print(out.resolve(),len(files))
