from wave12_v2 import *
from PIL import ImageFont
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',16)
out=Image.new('RGB',(960,550),'#181e2d')
g=ImageDraw.Draw(out)
for i,(n,name) in enumerate(names.items()):
 ref=Image.open(next((ROOT.parent.parent/'.wt-mua3/Assets/Boss/BossStory').glob(n+' */dung1.png'))).convert('RGBA')
 for j,label in enumerate(['Gốc','Idle V2']):
  x,y=320*i,275*j
  if j:
   out.paste(Image.open(D/n/'Idle'/'000.webp').crop((64,109,384,364)),(x,y+20))
  else:
   ref.thumbnail((231,231),Image.Resampling.LANCZOS)
   out.paste(ref,(x+160-round([253,282,253][i]*.462),35),ref)
  g.text((x+160,y+15),name+'  ·  '+label,fill='#ffdd9e' if j else '#e1eafa',font=font,anchor='mm')
out.save(D/'Compare.png')
