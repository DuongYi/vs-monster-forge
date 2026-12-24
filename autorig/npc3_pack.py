from npc3_unity import *
import zipfile
labels={'Idle':'Lơ lửng','Dung':'Thủ thế','Danh':'Ra đòn','Trung':'Trúng đòn','Nga':'Ngã','Nam':'Nằm','Day':'Đứng dậy'}
page="""<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>NPC mùa 3 · Spine 4.2</title><style>body{background:#101421;color:#ecf3fb;max-width:960px;margin:auto;padding:4%;font:16px/1.6 system-ui}article{background:#181e2d;margin:25px 0;padding:3%;border-radius:18px}img{width:100%;display:block}a{color:#9fe4e2;text-decoration:none;padding:6px 12px;background:#253345;display:inline-block;border-radius:7px;margin:0 6px 6px 0}a:hover{background:#30445f}p{color:#bfc9d9}h2{margin:0}small{color:#ffca87}</style><small>MÙA 3　/　SPINE 4.2　/　50 FPS</small><h1>Ba NPC · 13 động tác</h1><p>Bên trái là thành phẩm, bên phải là khớp xương cùng thời điểm. GIF dựng trực tiếp từ rig ở tốc độ 1×. Chọn tên động tác để xem riêng.</p>"""
files=[]
for i,title in enumerate(['Thiên Hỏa Tôn Giả','Bách Lão','Thiên Lão']):
 r=Rig(i);d=r.dir;n=d.name
 world=json.loads((d/'world.json').read_text());rig=json.loads((d/'rig.json').read_text())
 page+=f'<article><h2>{title}</h2><small>{len(rig["bones"])} xương · {len(world)} động tác</small><img alt="{title}" src="{n}/bones.gif">'
 for k in ['clean','bones',*world]:
  f=d/(k+'.gif')
  with Image.open(f) as im:
   expect=sum(len(a['frames'])-1 for a in world.values()) if k not in world else len(world[k]['frames'])-1
   assert im.n_frames==expect,(f,im.n_frames,expect)
   for j in range(expect):
    im.seek(j);im.load();assert im.info['duration']==20
  files.append(f)
  if k=='Idle':continue
  page+=f'<a href="{n}/{k}.gif">{labels.get(k,"Thành phẩm" if k=="clean" else "Kèm xương")}</a>'
 page+='</article>'
(OUT/'index.html').write_text(page+'</html>')
with zipfile.ZipFile(OUT/'NPC-Mua3-GIF.zip','w',zipfile.ZIP_DEFLATED) as z:
 for f in files+[OUT/'index.html']:z.write(f,f.relative_to(OUT))
targets=['NPC/Scripts/DongHanhFbf.cs','Editor/NPC/NpcFbfBuilder.cs','Editor/NPC/DongHanhFbfBuilder.cs','Editor/Tests/NpcFbfTests.cs','AddressableAssetsData/AssetGroups/NPC.asset']
bundle=[root/f for f in targets]
for i in range(3):
 r=Rig(i);d=root/r.src.relative_to(assets)
 bundle.extend([d/'AutoRig10.meta',*(d/'AutoRig10').glob('*')])
 if i:bundle.extend([*d.glob('*.prefab'),*d.glob('*.controller')])
with zipfile.ZipFile(OUT/'NPC-Mua3-Unity.zip','w',zipfile.ZIP_DEFLATED) as z:
 before={}
 for f in bundle:
  rel=f.relative_to(root.parent);z.write(f,rel)
  src=assets.parent/rel
  before[str(rel)]=hashlib.sha256(src.read_bytes()).hexdigest() if src.exists() else None
 z.writestr('before-sha256.json',json.dumps(before,indent=2))
for z in OUT.glob('*.zip'):
 with zipfile.ZipFile(z) as f:assert f.testzip()==None
print(len(files),len(bundle))
