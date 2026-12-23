"""Run from game-distribution or pass the project root. CSV goes to stdout."""
import csv, json, re, sys
from pathlib import Path
from collections import Counter

root = Path(sys.argv[1] if len(sys.argv)>1 else '.').resolve()
client = root/'fights-break-sphere-client'
plan = root/'vs-monster-forge/workspace/autorig/unity10/Ke-hoach-FBF.csv'
if not plan.exists():
    plan = Path(__file__).resolve().parents[1]/'references/waves.csv'
planned = {}
# Legacy plan omitted paths on waves 5 and 6. Match the exact reviewed folders.
legacy = {
    'Boss_56': 'Assets/Boss/BossStory/56 Co Ha/Boss_56.prefab',
    'Boss_59': 'Assets/Boss/BossStory/59 Tien Phong Mo Lan/Boss_59.prefab',
    'Monster_61': 'Assets/Monster/61 Nham Tuong Hoa Linh/Monster_61.prefab',
    'Monster_63': 'Assets/Monster/63 Hac Minh Ve/Monster_63.prefab',
    'Monster_67': 'Assets/Monster/67 Thu Nhan Mo Lan Coc/Monster_67.prefab',
}
if plan.exists():
    with plan.open(encoding='utf-8-sig') as fh:
        for row in csv.DictReader(fh):
            planned[row['Prefab Unity'] or legacy[row['Addressables']]] = (row['Đợt đề xuất'],row['Tên bộ hình'])
pilot = {'BossStory_27':'Tuyết Ma Vương','Boss_28':'Lang Vương Đầu Đàn','Boss_32':'Khôi Lỗi Hộ Viện'}

def guid(path):
    return re.search(r'^guid: (\w+)',Path(str(path)+'.meta').read_text(),re.M)[1]

rows, seen, problems = [],set(),[]
for kind,folder in [('Quái','Monster'),('Boss','Boss/BossStory')]:
    base=client/'Assets'/folder
    if not base.is_dir():sys.exit(f'Thiếu {base}')
    for d in sorted(base.rglob('AutoRig10')):
        if not d.is_dir():continue
        try:
            skeleton=d/'Skeleton.asset'
            data=d/'rig_json.txt'
            key=guid(skeleton)
            if key in seen:raise ValueError('GUID trùng')
            seen.add(key)
            if not re.search(r'skeletonJSON: .*guid: '+guid(data),skeleton.read_text()):raise ValueError('JSON sai liên kết')
            rig=json.loads(data.read_bytes())
            if not rig['bones'] or not rig['animations']:raise ValueError('rig rỗng')
            matches=[]
            for f in d.parent.glob('*.prefab'):
                text=f.read_text()
                if re.search('skeletonDataAsset: .*guid: '+key,text) and 'SkeletonMecanim' in text:matches.append(f)
            if len(matches)!=1:raise ValueError(f'{len(matches)} prefab cùng thư mục tham chiếu rig')
            f=matches[0]
            rel=f.relative_to(client).as_posix()
            wave,name=planned.get(rel,('0',pilot[f.stem]) if f.stem in pilot else ('?',f.parent.name))
            rows.append([wave,kind,f.stem,name,len(rig['animations']),rel,key])
        except (OSError,ValueError,KeyError,TypeError) as e:problems.append(f'{d} — {e}')
writer=csv.writer(sys.stdout)
writer.writerow(['Đợt','Loại','Prefab','Tên bộ hình','Clip Spine','Đường dẫn','GUID Skeleton'])
writer.writerows(sorted(rows,key=lambda x:(int(x[0]) if x[0].isdigit() else 999,x[2])))
print(len(rows),dict(Counter(r[1] for r in rows)),sum(r[4] for r in rows),'clips',file=sys.stderr)
for missing in sorted(set(planned)-{r[5] for r in rows}):problems.append('Thiếu mục kế hoạch '+missing)
for issue in problems:print(issue,file=sys.stderr)
sys.exit(bool(problems))
