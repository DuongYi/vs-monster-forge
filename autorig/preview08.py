from pathlib import Path
from PIL import Image
import sys,subprocess
d=Path(sys.argv[1])
for name,n,keys in [('Bite','28',['Attack_1']),('Roar','28',['S1_Gong','S1_Tung']),('Fall','32',['Die'])]:
 for zoom in ([False,True] if n=='28' else [False]):
  dims='480x420' if zoom else '448x385'
  proc=subprocess.Popen(['ffmpeg','-loglevel','error','-y','-f','rawvideo','-pixel_format','rgb24','-video_size',dims,'-framerate','50','-i','-','-vf','split[a][b];[a]palettegen[p];[b][p]paletteuse=dither=bayer:bayer_scale=4',str(d/(name+('-detail' if zoom else '')+'.gif'))],stdin=subprocess.PIPE)
  for key in keys:
   for f in sorted((d/n/key).glob('*.webp')):
    im=Image.open(f).convert('RGB')
    if zoom:im=im.crop((199,81,439,291)).resize((480,420),Image.Resampling.LANCZOS)
    proc.stdin.write(im.tobytes())
  for _ in range(40 if n=='32' else 16):proc.stdin.write(im.tobytes())
  proc.stdin.close();assert proc.wait()==0
