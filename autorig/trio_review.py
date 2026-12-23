from trio_v2 import out,bind
from PIL import Image,ImageDraw,ImageFont
import json,subprocess,concurrent.futures,zipfile,math
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',16)
labels={32:'Khôi Lỗi Hộ Viện',28:'Lang Vương Đầu Đàn',27:'Tuyết Ma Vương'}
clips={'Move':'Bước đi','Die':'Gục ngã','Idle':'Đứng','Attack_1':'Đánh 1','Attack_2':'Đánh 2','Skill1':'Chiêu 1','Skill2':'Chiêu 2','S1_Gong':'Gồng 1','S1_Tung':'Tung 1','S2_Gong':'Gồng 2','S2_Tung':'Tung 2'}
def delays(raw):
 pos=13+(3*(2<<(raw[10]&7)) if raw[10]&128 else 0)
 while raw[pos]!=59:
  if raw[pos]==33:
   if raw[pos+1]==249:yield pos+4
   pos+=2
  else:
   assert raw[pos]==44
   flags=raw[pos+9];pos+=11+(3*(2<<(flags&7)) if flags&128 else 0)
  while raw[pos]:pos+=raw[pos]+1
  pos+=1
def export(n):
 d=out/str(n);w=json.load(open(d/'world.json'));r=json.load(open(d/'rig.json'));R,B=bind(r)
 def draw(frame,bones,k):
  im=Image.new('RGB',(896,385),'#181e2d')
  im.paste(frame);im.paste(frame,(448,0));g=ImageDraw.Draw(im)
  g.line((447,10,447,375),fill='#354157')
  for a in (0,448):g.line((a+39,354,a+409,354),fill='#4a586e')
  g.text((18,15),f'{labels[n]}   /   {clips[k]}   ·   1×',fill='#f1f5ff',font=font)
  g.text((466,15),'Spine   /   Xương và khớp   ·   1×',fill='#b7eaff',font=font)
  def point(b):return (672+b[0]*.616,352.1-b[1]*.616)
  pts=[]
  for j,b in enumerate(bones):
   name=B[j];parent=b[2]
   if not j or name.startswith(('fx_','shoulder','thigh')):continue
   c='#ffbc65' if name.startswith(('leg2','leg4','arm4')) else '#56eeff' if name.startswith(('leg','arm')) else '#ed9def' if name in ['mane','tail','tip','earR','earL','jaw','belt','ruff'] else '#aff59b'
   x,y=point(b);pts.append((x,y,c))
   if parent:
    line=[point(bones[parent]),(x,y)]
    g.line(line,fill='#101828',width=4);g.line(line,fill=c,width=2)
   if name.endswith('_2') or name=='head':
    l=15 if name=='head' else 11
    g.line([(x,y),(x+l*math.cos(b[3]),y-l*math.sin(b[3]))],fill=c,width=2)
  for x,y,c in pts:g.ellipse((x-3,y-3,x+3,y+3),fill=c,outline='#142034')
  return im
 for k in clips:
  parts=['S'+k[-1]+s for s in ['_Gong','_Tung']] if k.startswith('Skill') else [k]
  steps=[(a,j) for a in parts for j in range(len(w[a]['frames'])-1)]
  for rig in (False,True):
   target=d/(k+('Rig' if rig else '')+'.gif')
   width=896 if rig else 448
   proc=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{width}x385','-r','50','-i','-','-vf','split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=bayer:bayer_scale=4',str(target)],stdin=subprocess.PIPE)
   for a,j in steps:
    im=Image.open(d/a/f'{j:03}.webp').convert('RGB')
    if rig:im=draw(im,w[a]['frames'][j][1],k)
    proc.stdin.write(im.tobytes())
   proc.stdin.close();assert proc.wait()==0
   # GIF delay is in centiseconds. Distribute rounding over the whole clip.
   raw=bytearray(target.read_bytes());offsets=delays(raw);prev=0
   for a in parts:
    m=len(w[a]['frames'])-1
    for j in range(1,m+1):
     pos=next(offsets)
     now=round(100*w[a]['duration']*j/m)
     raw[pos:pos+2]=(now-prev).to_bytes(2,'little');prev=now;pos+=2
    prev=0
   target.write_bytes(raw)
   with Image.open(target) as g:
    assert g.n_frames==len(steps)
    total=0
    for j in range(g.n_frames):g.seek(j);total+=g.info['duration']
    assert abs(total-sum(w[a]['duration'] for a in parts)*1000)<10
 print(n,'passed',flush=True)
if __name__=='__main__':
 with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(export,labels))
 html="""<!doctype html><html lang=vi><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>Ba boss · V2</title><style>body{max-width:896px;margin:auto;padding:20px;background:#101521;color:#e6efff;font:16px system-ui}img{width:100%;border-radius:14px}a{color:#9bdfff;text-decoration:none}h2{margin-top:36px}p{line-height:1.6}td{padding:8px 12px}tr:nth-child(odd){background:#192333}table{width:100%}</style><h1>Ba boss · V2</h1><p>Tốc độ 1× · Thành phẩm bên trái, xương bên phải. Các chiêu ghép một vòng gồng và một lượt tung. Thời gian gồng thực tế tùy trận.</p>"""
 with zipfile.ZipFile(out/'Review.zip','w',compression=zipfile.ZIP_STORED) as z:
  for n,name in labels.items():
   html+=f'<h2>{n} · {name}</h2>'
   for k in (['Move','Die'] if n==32 else ['Die'] if n==28 else ['Move']):html+=f'<img src="{n}/{k}Rig.gif">'
   html+='<table>'
   for k,title in clips.items():
    html+=f'<tr><td>{title}</td>'
    for suf,link in [('', 'Thành phẩm'),('Rig','Có xương')]:
     p=f'{n}/{k}{suf}.gif';z.write(out/p,p)
     html+=f'<td><a href="{p}">{link}</a></td>'
    html+='</tr>'
   html+='</table>'
  (out/'Review.html').write_text(html+'</html>');z.write(out/'Review.html','Review.html')
