from wave9_v2 import *
from PIL import ImageFont
font=ImageFont.truetype('/System/Library/Fonts/Supplemental/Arial Bold.ttf',16)
for k,N,group in [('Attack_1',54,['63']),('Move',144,list(names)),('Die',108,list(names))]:
 width=362*len(group)
 p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{width}x624','-r','50','-i','-','-vf','split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=bayer','-loop','0',str(D/(k+'Compare.gif'))],stdin=subprocess.PIPE)
 for f in range(N):
  im=Image.new('RGB',(width,624),'#181e2d')
  for i,n in enumerate(group):
   j=f%[64,58,72][i] if k=='Move' else f
   for row,base in enumerate([D.parent/'batch9',D]):
    x,y=i*362,row*312;im.paste(Image.open(base/n/k/f'{j:03}.webp').crop((43,63,405,375)),(x,y))
    g=ImageDraw.Draw(im);g.text((x+15,y+10),f'V{row+1}   ·   {names[n]}   /   {k}   1×',font=font,fill='#ffde98' if row else '#bed0ef')
    g.line((x,y,x+361,y),fill='#4b5363')
  p.stdin.write(im.tobytes())
 p.stdin.close();assert p.wait()==0
