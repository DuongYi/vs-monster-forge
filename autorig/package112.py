from wave11_v2 import D
from zipfile import ZipFile
from PIL import Image
import re
p=D/'Review.html'
html=p.read_text().replace('Hồng Thần</h2>','Hồng Thần · giữ nguyên V1</h2>')
if 'Chain.gif' not in html:
 html=html.replace('</h1>','</h1><p>So sánh cùng tốc độ · V1 bên trái, V2 bên phải</p><img src="Chain.gif" alt="Hiên Hộ Pháp"><br><img src="Sleeve.gif" alt="Hồng Gia Trưởng Lão">')
p.write_text(html)
files=re.findall('(?:src|href)="([^"]+)"',html)
assert len(set(files))==56
tmp=D/'review.tmp'
with ZipFile(tmp,'w') as z:
 for k in ['Review.html']+files:z.write(D/k,k)
with ZipFile(tmp) as z:
 assert len(z.namelist())==57 and z.testzip() is None
 for k in files:assert z.read(k)==(D/k).read_bytes()
tmp.replace(D/'Dot11-V2.zip')
plan=D.parent/'unity10/Ke-hoach-FBF.csv'
plan.write_bytes(b''.join(l.replace(b'V1 ',b'V2 ') if l.startswith((b'11,Boss_66,',b'11,Boss_68_TL,')) else l for l in plan.read_bytes().splitlines(keepends=True)))
print('56 GIFs + HTML verified')
