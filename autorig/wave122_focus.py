from wave12_v2 import *
from PIL import ImageFont
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',16)
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','896x385','-r','50','-i','-','-vf','split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=bayer','-loop','0',str(D/'Highlights.gif')],stdin=subprocess.PIPE)
for (n,name),number in zip(names.items(),[1,3,2]):
 d=D/n
 w=read(d/'world.json');bones=[b['name'] for b in read(d/'rig.json')['bones']]
 for suffix in ['Gong','Tung']:
  k=f'S{number}_{suffix}'
  for f,(_,B) in enumerate(w[k]['frames'][:-1]):
   im=Image.new('RGB',(896,385));a=Image.open(d/k/f'{f:03}.webp');im.paste(a);im.paste(a,(448,0));g=ImageDraw.Draw(im)
   for off,label in [(0,name),(448,'Spine')]:g.text((off+19,14),f'{label}   /   Skill {number}   ·   1×',font=font,fill='#e4edff')
   def pt(i):return (672+.462*B[i][0],352.1-.462*B[i][1])
   for i,b in enumerate(bones):
    if not i or b.startswith('fx_') or b.endswith('tex'):continue
    j=B[i][2]
    if b.startswith('fore'):j=bones.index('arm'+b[-1])
    if b.startswith('wrist'):j=bones.index('fore'+b[-1])
    x,y=pt(i);col='#75edff' if b.endswith('1') else '#ffbc55' if b.endswith('0') else '#9af4ac'
    if j:g.line([pt(j),(x,y)],fill=col,width=2)
    g.ellipse((x-3,y-3,x+3,y+3),fill=col,outline='#131433')
   p.stdin.write(im.tobytes())
p.stdin.close();assert p.wait()==0
