from npc_gestures import *
import zipfile
changes=['Thả lỏng hai tay, chớp mắt, tóc và vạt áo chuyển động nhẹ.','Để tay tự nhiên theo nhịp thở.','','Tách kiếm khỏi mũi giày, giữ bàn chân đứng yên.','Nở ngực, nâng vai, tia điện tím quanh hai cổ tay sáng theo nhịp.','Đổi nét mắt và vung hai đuôi tóc lệch nhịp.','Đâm thương có lóe sáng, hạ thương khi nằm, chống tay nhấc người.','Cuộn khí, bước tấn, thu khí khi ngã và chống tay đẩy người lên.','Đổi tay tụ lửa và phóng chưởng, thu chân sau, chống tay khi đứng dậy.','Lao người đấm, xòe tay thu quyền và ngắt quầng tím khi ngã.','Lửa búi tóc và đuôi lửa chuyển động riêng.','Xòe bàn tay đẩy chưởng, hạ tấn, một tay tì gối một tay chống đất.','Bước tấn quét ngang, tua phất trần trễ nhịp, tay trống chống đất.']
titles={'Idle':'Đứng','Dung':'Thủ thế','Danh':'Ra đòn','Trung':'Trúng đòn','Nga':'Ngã','Nam':'Nằm','Day':'Đứng dậy'}
s="""<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Chuyển động NPC · V2</title><style>
body{margin:0;background:#101521;color:#e6edf6;font:16px/1.55 system-ui}main{max-width:1040px;margin:32px auto;padding:0 4%}a,button{color:#c8d9f0;background:#202e43;border:1px solid #334865;font:inherit;padding:6px 13px;border-radius:8px;display:inline-block;margin:3px;cursor:pointer;text-decoration:none}button[aria-pressed=true],a:hover{background:#156964;color:white}img{display:block;width:100%;height:auto;margin:18px auto;border-radius:10px}small{color:#7ddbc8;letter-spacing:.1em}p{color:#c1cddd}h1,h2{margin:9px 0}section{margin:38px auto;border-top:1px solid #354561;padding-top:19px}summary{cursor:pointer;font-size:18px;padding:10px}details img{max-width:896px}</style><main><small>SPINE 4.2　/　V2　·　50 FPS</small><h1>Chuyển động NPC</h1>
<p>6 bộ bản đồ và 6 bộ đồng hành. GIF phát ở tốc độ 1×. Hiệu ứng đạn do client tạo riêng không có trong GIF.</p>
<nav>"""
for key,label in [('Recovery','Ngã → nằm → đứng dậy'),('Attack','Thủ thế → đánh → trúng đòn'),('Idle','Idle bản đồ')]:s+=f'<button aria-pressed="{str(key=="Recovery").lower()}" onclick="pick(this,\'{key}\')">{label}</button>'
s+='''</nav><img id="board" width="1008" height="600" src="Recovery.gif" alt="So sánh sáu nhân vật"><a href="Idle-hands-sword.gif">Ba Idle vừa chỉnh</a><a href="NPC_19/shoe-check.gif">Cận cảnh kiếm và giày</a><a href="NPC-V2.zip">Tải bộ GIF</a><a href="../NPC_18-v2/bones.gif">Mang Thiên Xích V2 trong client</a><script>function pick(b,k){document.querySelector("#board").src=k+".gif";for(const el of document.querySelectorAll("button"))el.setAttribute("aria-pressed",String(el===b))}</script>'''
files=[];count=0
for i in ids2:
 d=dest/dirs[i];rig=json.loads((d/'rig.json').read_text())
 if i in [0,6]:s+='<section><h2>'+('NPC bản đồ' if i==0 else 'Đồng hành chiến đấu')+'</h2></section>'
 s+=f'<details><summary>{who[i]} · {len(rig["bones"])} xương</summary><p>{changes[i]}</p>'
 for k,l in [('clean','Thành phẩm'),('bones','Có xương')]+[(a,titles[a]) for a in rig['animations'] if a!='Idle']:
  f=d/(k+'.gif');s+=f'<a href="{f.relative_to(dest)}">{l}</a>';files.append(f)
 s+=f'<img loading="lazy" src="{dirs[i]}/bones.gif" width="896" height="385" alt="{who[i]}"></details>'
 for key,a in rig['animations'].items():
  count+=1;g=Image.open(d/(key+'.gif'))
  D=max(tr[-1]['time'] for b in a['bones'].values() for tr in b.values())
  assert abs(D-.02*g.n_frames)<.011
  for j in range(g.n_frames):
   g.seek(j);assert g.info['duration']==20
assert count==42
s+='<p>Chân dung và động tác được dựng thử từ xương. Các phiên bản trên trang này chờ duyệt, trừ Mang Thiên Xích V2.</p></main></html>'
with zipfile.ZipFile(dest/'NPC-V2.zip','w',compression=zipfile.ZIP_DEFLATED,compresslevel=1) as z:
 for f in files+[dest/'Idle-hands-sword.gif',dest/'NPC_19/shoe-check.gif']+[dest/(t+'.gif') for t in ['Recovery','Attack','Idle']]:z.write(f,f.relative_to(dest))
for f in re.findall('(?:href|src)="([^"]+)"',s):assert (dest/f).exists(),f
(dest/'index.html').write_text(s)
print(count,len(files))
