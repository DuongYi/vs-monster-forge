from wave7_motion import *
from zipfile import ZipFile
for k,N in [('Move',132),('Die',106),('Attack_1',52),('Skill1',84)]:
 p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1104x320','-r','50','-i','-','-vf','split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=bayer','-loop','0',str(D/(k+'.gif'))],stdin=subprocess.PIPE)
 for f in range(N):
  a=Image.new('RGB',(1104,320))
  for i,n in enumerate(names):
   j=f%[66,56,62][i] if k=='Move' else f
   a.paste(Image.open(D/n/k/f'{j:03}.webp').crop((56,61,424,381)),(368*i,0))
  p.stdin.write(a.tobytes())
 p.stdin.close();assert p.wait()==0
with ZipFile(D/'Dot7-V3.zip') as z:
 assert z.testzip()==None and len(z.namelist())==55
 print('54 + HTML OK')
