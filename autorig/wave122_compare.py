from wave12_v2 import *
from PIL import ImageFont
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',16)
for action,count in [('Die',108),('Skills',84)]:
 W,H=1212,612
 p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','50','-i','-','-vf','split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=bayer','-loop','0',str(D/(action+'Compare.gif'))],stdin=subprocess.PIPE)
 for f in range(count):
  im=Image.new('RGB',(W,H),'#101624');draw=ImageDraw.Draw(im)
  for r,root in enumerate([D.parent/'batch12',D]):
   for j,(n,name) in enumerate(names.items()):
    sn=[1,3,2][j]
    k='Die' if action=='Die' else f'S{sn}_'+('Gong' if f<28 else 'Tung')
    idx=f-28 if 'Tung' in k else f
    frame=Image.open(root/n/k/f'{idx:03}.webp')
    x,y=404*j,306*r
    im.paste(frame.crop((22,95,426,375)),(x,y+26))
    label='Die' if action=='Die' else f'Skill {sn}'
    draw.text((x+202,y+13),f'V{1+r}   ·   {name}   /   {label}   ·   1×',anchor='mm',font=font,fill=['#b2bed7','#ffda93'][r])
  p.stdin.write(im.tobytes())
 p.stdin.close();assert p.wait()==0
