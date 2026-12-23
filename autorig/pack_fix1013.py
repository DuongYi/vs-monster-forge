from review_fix1013 import *
from PIL import ImageSequence
import review1013
review1013.out=out
ns=list(names)
files=[]
tasks=[]
for i in range(3):
 units=[n for n in ns[3*i:3*i+3] if n!='65_2']
 for k in ['Die','Attack_1']:
  f=f'{k}-{i+10}.gif';files.append(f);tasks.append((units,k,f))
with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(lambda x:group(*x),tasks))
html="""<!doctype html><html lang=vi><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Đợt 10–12 • Duyệt chuyển động</title>
<style>body{margin:auto;padding:24px;max-width:986px;background:#101725;color:#f4f5ff;font:16px/1.55 system-ui}button,a{font:inherit;color:#90edd6}button{border:1px solid #344559;border-radius:8px;padding:.36em .75em;margin:3px;background:#192539;cursor:pointer}button.on{background:#85e5cd;color:#0f1728}img{display:block;width:100%;height:auto;margin:12px auto}#hero{max-width:896px}p{color:#bfd1e8}small{color:#ffcd87}h2{margin-bottom:6px}details{margin:14px 0}summary{cursor:pointer;color:#86edd7}</style>
<h1>Đợt 10–12 · Duyệt chuyển động</h1>
<p>Chọn boss và động tác. Bên trái là thành phẩm, bên phải là cùng khung hình có xương. Mỗi GIF phát 1×, 50 hình/giây. Skill gồm gồng 0,56 giây và tung 1,12 giây. Ma Viêm Cự Nhân chỉ chỉnh thời lượng của 4 skill.</p>
<div id=units></div><br><div id=actions></div>
<h2 id=title></h2><small>Xanh ngọc và cam · hai bên tay chân　 Vàng · thân　 Hồng · vũ khí, xích　 Tím · vạt áo hoặc khói</small>
<img id=hero><a id=clean target=_blank>Thành phẩm riêng</a>　<a id=rig target=_blank>Có xương</a>
<h2>So sánh theo nhóm</h2>"""
for f in files:
 title=f.split('-')[0]+' · Đợt '+f.split('-')[1][:2]
 html+=f'<details><summary>{title}</summary><img src="{f}" loading=lazy></details>'
html+='<script>const ids='+json.dumps(ns)+',names='+json.dumps(names)+',actions='+json.dumps(actions)+""";
let n=ids[0],a=actions[0];
function update(){
 if(n==='65_2'&&!a.startsWith('Skill'))a='Skill1';
 document.querySelectorAll('#actions button').forEach(b=>b.hidden=n==='65_2'&&!b.value.startsWith('Skill'));
 document.getElementById('title').textContent=names[n]+' · '+a;
 const link=n+'/'+a;
 document.getElementById('clean').href=link+'.gif';
 document.getElementById('rig').href=document.getElementById('hero').src=link+'-rig.gif';
 document.querySelectorAll('button').forEach(b=>b.className=(b.value===n||b.value===a)?'on':'');
}
for(let [key,list] of [['units',ids],['actions',actions]])list.forEach((v,i)=>{
 let b=document.createElement('button');b.value=v;b.textContent=names[v]?('Đợt '+(10+Math.floor(i/3))+' · '+names[v]):v;
 b.onclick=()=>{if(names[v])n=v;else a=v;update()};document.getElementById(key).appendChild(b);
});update()</script></html>"""
(out/'index.html').write_text(html)
for n in ns:
 qa=json.loads((out/n/'qa.json').read_text())
 for k in actions:
  if n=='65_2' and not k.startswith('Skill'):continue
  for variant in ['', '-rig']:
   f=n+'/'+k+variant+'.gif'
   with Image.open(out/f) as im:
    assert im.n_frames==(84 if k.startswith('Skill') else qa[k]['samples']),(f,im.n_frames)
    assert im.info['loop']==0 and all(frame.info['duration']==20 for frame in ImageSequence.Iterator(im))
   files.append(f)
for log,filename,pattern,expected in [('fix1013a','Unity','^(WINDOW|VERIFIED)',50),('fix1013p','Animator','^PROBE',40)]:
 lines=[l for l in Path('/tmp/Run-'+log+'.log').read_text().splitlines() if re.match(pattern,l)]
 assert len(lines)==expected
 for l in lines:
  if l.startswith('WINDOW') and 'Boss_52 ' not in l:assert l.endswith('1.12 1.12 0.24')
  if l.startswith('PROBE'):assert 'wasTung=True' in l and 'idle=True' in l and float(l.split('progress=')[1].split()[0])>.9999
 (out/(filename+'.txt')).write_text('\n'.join(lines))
with zipfile.ZipFile(out/'Review-1013-1x.zip','w') as z:
 for f in files+['index.html','timing.json','geometry.json','Unity.txt','Animator.txt']:z.write(out/f,f)
with zipfile.ZipFile(out/'Review-1013-1x.zip') as z:assert z.testzip() is None
print(len(files),'verified')
