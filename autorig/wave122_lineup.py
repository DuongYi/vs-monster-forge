from wave12_v2 import *
from zipfile import ZipFile
for k,N in [('Idle',110),('Move',144),('Die',108),('Attack_1',54),("Skill1",84),("Skill3",84)]:
 p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1344x320','-r','50','-i','-','-vf','split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=bayer','-loop','0',str(D/(k+'.gif'))],stdin=subprocess.PIPE)
 for f in range(N):
  a=Image.new('RGB',(1344,320))
  for i,n in enumerate(names):
   j=f%[64,58,72][i] if k=='Move' else f
   a.paste(Image.open(D/n/k/f'{j:03}.webp').crop((0,61,448,381)),(448*i,0))
  p.stdin.write(a.tobytes())
 p.stdin.close();assert p.wait()==0
with ZipFile(D/'Dot12-V2.zip') as z:
 assert z.testzip()==None and len(z.namelist())==55
 print('54 + HTML OK')
