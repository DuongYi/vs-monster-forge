from standard import *
from PIL import ImageFont,ImageDraw
from math import sin,cos
from zipfile import ZipFile
D=ROOT.parent/'workspace/autorig/batch13';d=D/'52'
w=read(d/'world.json');r=read(d/'rig.json');B=[b['name'] for b in r['bones']]
assert len(w)==13 and len(B)==len(set(B))
for k,a in r['animations'].items():
 for group in a.values():
  for channels in group.values():
   for seq in channels.values():
    assert all(x.get('time',0)<y['time'] for x,y in zip(seq,seq[1:])),k
for k,v in w.items():
 v['source']=[(k,f) for f in range(len(v['frames'])-1)]
 assert np.isfinite(np.asarray([b for _,b in v['frames']])).all()
for j in range(1,5):
 a,b=w.pop(f'S{j}_Gong'),w.pop(f'S{j}_Tung')
 assert np.allclose(a['frames'][-1][1],b['frames'][0][1],atol=.002)
 for x,y in zip(a['frames'][-1][0],b['frames'][0][0]):
  assert np.allclose(x[0],y[0],atol=.01) and abs(x[3]-y[3])<.001
 w[f'Skill{j}']=dict(frames=a['frames'][:-1]+b['frames'],source=a['source']+b['source'])
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',16)
def encode(k,rig):
 target=D/(k+('Rig' if rig else '')+'.gif')
 p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','896x338' if rig else '448x338','-r','50','-i','-','-vf','split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=bayer','-loop','0',str(target)],stdin=subprocess.PIPE)
 for action in (['Skill1','Skill2','Skill3'] if k=='Three' else [k]):
  for idx,(src,f) in enumerate(w[action]['source']):
   im=Image.new('RGB',(896 if rig else 448,338),'#181e2d')
   a=Image.open(d/src/f'{f:03}.webp').crop((0,47,448,385));im.paste(a)
   g=ImageDraw.Draw(im)
   if rig:
    im.paste(a,(448,0))
    for off,title in [(0,labels[action]),(448,'Spine   /   Lâm Tu Nhai')]:
     g.text((off+20,13),title+'   ·   1×',font=font,fill='#e6efff')
    bones=w[action]['frames'][idx][1]
    def pt(i,length=0):
     x,y,parent,A=bones[i];return 672+.1288*(x+length*cos(A)),305.1-.1288*(y+length*sin(A))
    for i,n in enumerate(B):
     if not i or i>=B.index('wind0'):continue
     parent=bones[i][2];col='#efacfd' if n in ['hair','locks','ends'] else '#67dfff' if 'L' in n or n.endswith('1') else '#ffc667' if n.endswith('R') or n=='blade' else '#95eaad'
     if parent and not (n=='blade' and action=='Die' and f>18):g.line([pt(parent),pt(i)],fill=col,width=2)
     if n=='blade':g.line([pt(i),pt(i,500)],fill=col,width=2)
     x,y=pt(i);g.ellipse((x-2,y-2,x+2,y+2),fill=col,outline='#152138')
   p.stdin.write(im.tobytes())
 p.stdin.close();assert p.wait()==0
 return target
labels=dict(Idle='Đứng',Move='Đi bộ',Attack_1='Đánh thường 1',Attack_2='Đánh thường 2',Skill1='Phong Kiếm Hoành',Skill2='Phong Kiếm Hoàn',Skill3='Phong Kiếm Lạc',Skill4='Kiếm trận · dự phòng',Die='Gục ngã')
html="""<!doctype html><html lang="vi"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Lâm Tu Nhai · Đợt 13</title><style>body{background:#101521;color:#e6efff;max-width:896px;margin:auto;padding:20px;font:16px system-ui}img{width:100%;border-radius:14px}a{color:#90dffa}h2{margin-top:36px}p{line-height:1.6}</style><h1>Lâm Tu Nhai · Boss 52</h1><p>Đợt 13 V1 · 50 FPS · 1×<br>Ba thế phong kiếm của trận 52. Skill 4 là phương án dự phòng cho controller, chưa gắn vào trận.</p>"""
files=[]
for k,name in labels.items():
 for rig in [False,True]:
  path=encode(k,rig);files.append(path)
  a=Image.open(path);assert a.n_frames==len(w[k]['source'])
  for f in range(a.n_frames):a.seek(f);assert a.info['duration']==20
 html+=f'<h2>{name}</h2><p><a href="{k}.gif">Thành phẩm</a> · <a href="{k}Rig.gif">Kèm xương</a> · {len(w[k]["source"])/50:.2f} giây</p><img loading="lazy" src="{k}Rig.gif">'
 print(k,len(w[k]['source']))
for rig in [False,True]:files.append(encode('Three',rig))
html=html.replace('<h2>Đứng','<a href="Three.gif">Ba thế liên tiếp</a> · <a href="ThreeRig.gif">Ba thế kèm xương</a><h2>Đứng')
(D/'Review.html').write_text(html+'</html>')
with ZipFile(D/'Dot13-V1.zip','w') as z:
 for p in [D/'Review.html']+files:z.write(p,p.name)
with ZipFile(D/'Dot13-V1.zip') as z:assert z.testzip()==None and len(z.namelist())==21
