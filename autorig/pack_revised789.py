from review_revised789 import *
import review789
review789.out=out
ns=list(names)
def strip(row):
 group(ns[row*3:row*3+3],'Die',f'Die{row+7}.gif')
 group([ns[row],ns[row+3]],'Move',f'Move{row}.gif')
with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(strip,range(3)))
group(ns[6:],'Attack_1','Attack9.gif')
files=[f'Die{i}.gif' for i in (7,8,9)]+[f'Move{i}.gif' for i in range(3)]+['Attack9.gif']
html="""<!doctype html><html lang=vi><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Đợt 7–9 • Duyệt chuyển động</title>
<style>body{margin:auto;padding:24px;max-width:986px;background:#101725;color:#f4f5ff;font:16px/1.55 system-ui}button,a{font:inherit;color:#90edd6}button{border:1px solid #344559;border-radius:8px;padding:.36em .75em;margin:3px;background:#192539;cursor:pointer}button.on{background:#85e5cd;color:#0f1728}img{display:block;width:100%;height:auto;margin:12px auto}#hero{max-width:896px}p{color:#bfd1e8}small{color:#ffcd87}h2{margin-bottom:6px}details{margin:14px 0}summary{cursor:pointer;color:#86edd7}</style>
<h1>Đợt 7–9 · Duyệt chuyển động</h1>
<p>Chọn boss và động tác. Bên trái là thành phẩm, bên phải là cùng khung hình có xương. Mỗi GIF phát 1×, 50 hình/giây. Skill gồm gồng 0,56 giây và tung 1,12 giây.</p>
<div id=units></div><br><div id=actions></div>
<h2 id=title></h2><small>Xanh ngọc và cam · hai bên tay chân　 Vàng · thân　 Hồng và tím · vũ khí hoặc đuôi</small>
<img id=hero><a id=clean target=_blank>Thành phẩm riêng</a>　<a id=rig target=_blank>Có xương</a>
<h2>So sánh theo nhóm</h2>"""
for f,title in zip(files,['Die · Đợt 7','Die · Đợt 8','Die · Đợt 9','Move · Xích Lão','Move · Thanh Lão','Move · Hoàng Lão','Đánh thường · Đợt 9']):
 html+=f'<details><summary>{title}</summary><img src="{f}" loading=lazy></details>'
html+='<script>const ids='+json.dumps(ns)+',names='+json.dumps(names)+',actions='+json.dumps(actions)+""";
let n=ids[0],a=actions[0];
function update(){
 document.getElementById('title').textContent=names[n]+' · '+a;
 const link=n+'/'+a;
 document.getElementById('clean').href=link+'.gif';
 document.getElementById('rig').href=document.getElementById('hero').src=link+'-rig.gif';
 document.querySelectorAll('button').forEach(b=>b.className=(b.value===n||b.value===a)?'on':'');
}
for(let [key,list] of [['units',ids],['actions',actions]])list.forEach((v,i)=>{
 let b=document.createElement('button');b.value=v;b.textContent=names[v]?('Đợt '+(7+Math.floor(i/3))+' · '+names[v]):v;
 b.onclick=()=>{if(names[v])n=v;else a=v;update()};document.getElementById(key).appendChild(b);
});update()</script></html>"""
(out/'index.html').write_text(html)
for n in ns:
 qa=json.loads((out/n/'qa.json').read_text())
 for k in actions:
  for variant in ['', '-rig']:
   f=n+'/'+k+variant+'.gif'
   with Image.open(out/f) as im:
    assert im.n_frames==(84 if k.startswith('Skill') else qa[k]['samples']),(f,im.n_frames)
    assert im.info['loop']==0 and im.info['duration']==20
   files.append(f)
for log,filename,pattern,expected in [('fixa789','Unity','^(WINDOW|VERIFIED)',45),('fixp789','Animator','^PROBE',36)]:
 lines=[l for l in Path('/tmp/Run-'+log+'.log').read_text().splitlines() if re.match(pattern,l)]
 assert len(lines)==expected
 for l in lines:
  if l.startswith('WINDOW'):assert l.endswith('1.12 1.12 0.24')
  if l.startswith('PROBE'):assert 'wasTung=True' in l and 'idle=True' in l and float(l.split('progress=')[1].split()[0])>.9999
 (out/(filename+'.txt')).write_text('\n'.join(lines))
with zipfile.ZipFile(out/'Review-789-1x.zip','w') as z:
 for f in files+['index.html','timing.json','geometry.json','Unity.txt','Animator.txt']:z.write(out/f,f)
with zipfile.ZipFile(out/'Review-789-1x.zip') as z:assert z.testzip() is None
print(len(files),'verified')
