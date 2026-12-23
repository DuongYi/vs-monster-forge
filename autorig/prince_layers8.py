from standard import *
D=ROOT.parent/'workspace/autorig';src=D/'prince-v8-all/30';out=D/'prince-v8-1/30';out.mkdir(parents=True,exist_ok=True)
for name in ('rig.atlas.txt','rig.png','casts.png'):shutil.copyfile(src/name,out/name)
r=read(src/'rig.json');qa=read(src/'qa.json')
slots=r['slots'];group=['armR','elbowR','blade','wristR']
# Keep the sword-side shoulder and arm on the far side throughout the entire motion.
idx=next(i for i,s in enumerate(slots) if s['name']=='lining')
arm=[s for s in slots if s['name'] in group]
slots[:]=slots[:idx]+arm+[s for s in slots[idx:] if s['name'] not in group]
r['skeleton']['hash']='prince-v8-1'
(out/'rig.json').write_text(json.dumps(r));(out/'qa.json').write_text('{}')
for k in qa:
 if (out/k).exists():shutil.rmtree(out/k)
with tempfile.TemporaryDirectory() as t:render(out,Path(t),qa,ss=2,camera=.65,only=set(qa))
with tempfile.TemporaryDirectory() as t,tempfile.TemporaryDirectory() as scratch:
 clean=Path(t);(clean/'qa.json').write_text('{}')
 for name in ('rig.png','casts.png','rig.atlas.txt'):shutil.copyfile(src/name,clean/name)
 r['animations']={'Move':r['animations']['Move']}
 for n in ('tail','front','lining','jade'):
  r['animations']['Move']['slots'][n]={'alpha':[dict(time=0,value=.10)]}
 (clean/'rig.json').write_text(json.dumps(r))
 render(clean,Path(scratch),{'Move':qa['Move']},ss=2,camera=.65,only={'Move'})
 shutil.copytree(clean/'Move',out/'bareMove',dirs_exist_ok=True)
