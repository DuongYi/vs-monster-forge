from wave12_v2 import D
from zipfile import ZipFile
import re
p=D/'Review.html'
html=p.read_text()
if 'DieCompare.gif' not in html:
 html=html.replace('</h1>','</h1><p>So sánh cùng tốc độ · V1 ở trên, V2 ở dưới</p><img src="DieCompare.gif" alt="Die"><br><img src="SkillsCompare.gif" alt="Skill"><h2>Thành phẩm và xương</h2><img loading="lazy" src="Highlights.gif" alt="Xương">')
p.write_text(html)
files=re.findall('(?:src|href)="([^"]+)"',html)
assert len(set(files))==57
tmp=D/'review.tmp'
with ZipFile(tmp,'w') as z:
 for k in ['Review.html']+files:z.write(D/k,k)
with ZipFile(tmp) as z:
 assert len(z.namelist())==58 and z.testzip() is None
 for k in files:assert z.read(k)==(D/k).read_bytes()
tmp.replace(D/'Dot12-V2.zip')
plan=D.parent/'unity10/Ke-hoach-FBF.csv'
plan.write_bytes(b''.join(l.replace(b'V1 ',b'V2 ') if l.startswith(b'12,Boss_') else l for l in plan.read_bytes().splitlines(keepends=True)))
print('57 GIFs + HTML verified')
