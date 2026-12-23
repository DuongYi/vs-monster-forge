from pathlib import Path
import csv
d=Path(__file__).resolve().parent
read=lambda n:list(csv.reader(open(d/n)))
casts=read('hits.csv');ticks=read('frames.csv')
assert len(casts)==36 and len(ticks)==1635
assert read('rain.csv')==[['2000','150'],['4500','150']]
events=[]
for j,row in enumerate(ticks):
 f,n,i,kind,ms,p,q,t,k,local,hit,summon,dmg=[int(x) if ix!=8 else x for ix,x in enumerate(row)]
 assert j==f
 if t!=ms and not (kind==6 and t==4500):continue
 goal=[299,372,193.5,{27:207,28:306,32:234}[n],207][i]
 assert abs(goal-local)<=1
 if kind!=6:
  tests=[r for r in casts if int(r[0])==n and int(r[1])==i]
  assert len(tests)==3
  assert [int(r[7]) for r in tests]==([0,0,0] if kind==3 else [1,1,0])
  assert int(tests[0][3])==t and int(tests[0][-1])==dmg
 if kind==3:assert dmg==hit==0 and summon==1
 shape={0:'abs(dx) <= 250 khi chốt',1:f'R={p}',2:f'{p} x {q}',3:'Gọi 24 x 1',4:f'Lao tối đa {p} x {q}',6:'3 vùng R=150'}[kind]
 events.append([n,['Attack_1','Attack_2','S1','S2','Mưa Băng Trùy'][i],shape,f,f/50,t,k,local,dmg])
assert len(events)==14
with (d/'timing.csv').open('w',encoding='utf-8-sig') as f:
 w=csv.writer(f);w.writerow(['Boss','Đòn','Vùng (đơn vị server)','Khung 0-based','Video (s)','Mốc từ lúc bắt đầu (ms)','Clip','Vị trí clip (ms)','Sát thương thử trước phòng thủ']);w.writerows(events)
