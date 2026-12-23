from wave8_v2 import *
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',16)
out=Image.new('RGB',(960,820),'#181e2d')
g=ImageDraw.Draw(out)
for i,(n,name) in enumerate(names.items()):
 for j,(label,folder,clip) in enumerate([('Idle',D,'Idle'),('Move V1',D.parent/'batch8','Move'),('Move V2',D,'Move')]):
  x,y=320*i,275*j
  out.paste(Image.open(folder/n/clip/'000.webp').crop((64,116,384,366)),(x,y+22))
  g.text((x+160,y+15),name+'  ·  '+label,fill='#ffdd9e' if j==2 else '#e1eafa',font=font,anchor='mm')
out.save(D/'Compare.png')
