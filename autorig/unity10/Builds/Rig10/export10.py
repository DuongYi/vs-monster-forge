from pathlib import Path
import sys,hashlib,json,shutil
src=Path(sys.argv[1]);dest=Path(__file__).resolve().parent
for n in ('27','28','32'):
 d=dest/n;d.mkdir(exist_ok=True)
 data=json.loads((src/n/'rig.json').read_text())
 data['skeleton']['hash']=hashlib.sha256((src/n/'rig.json').read_bytes()).hexdigest()[:24]
 (d/'rig.json').write_text(json.dumps(data,allow_nan=False))
 for f in ('rig.png','rig.atlas.txt'):shutil.copy2(src/n/f,d/f)
