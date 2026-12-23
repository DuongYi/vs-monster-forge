"""Run original BossStory targeting and submission methods with in-memory game services."""
from pathlib import Path as P
import re,json,subprocess
root=P.cwd().parent
base=root/'fights-break-sphere-be/src/main/java/com/forcestudio/entity/boss'
src=(base/'impl/cottruyen/BossStory.java').read_text()
out=P('Builds/Rig10')
config={}
for s in open(root/'database/remake_server_1412_2348.sql'):
 if s.startswith('INSERT INTO `fb_boss_story`'):
  for row in re.split(r'\),\(',s.split('VALUES (')[1]):
   n=int(row.split(',')[0])
   if n in (27,28,32):
    config[n]=json.loads(row.split(",'[",1)[1].split("]'",1)[0].replace('\\"','"').join(['[',']']))
assert set(config)=={27,28,32}
(out/'config.json').write_text(json.dumps(config,indent=2))
def extract(name):
 start=src.index('    public '+{'hit':'void','submitAttack':'void','isInLine':'boolean','createSkillContext':'BossCastContext'}[name]+' '+name+'(')
 return src[start:src.index('\n    }',start)+6]
code='''import java.util.*;
class Probe {
 static class Entity {Zone zone; int x,y;boolean isDead(){return false;}boolean isUntargetable(){return false;}int getX(){return x;}int getY(){return y;}}
 static class Player extends Entity {}
 static class Zone {Zone map=this,template=this,playerState=this;int minX=-2000,maxX=2000;Map<Integer,Player> players=new HashMap<>();Map<Integer,Player> maps(){return players;}}
 static class BossStorySkill {int type,warn,rate,nhamHoi,effId=-1,effTime,effOption,effValue,day;int[] p;}
 static class BossCastContext {int x,y,typeAttack;long timeEnd;Entity target;BossCastContext(Probe p,Entity e,int t,long end,int...extra){typeAttack=t;timeEnd=end;target=e;}}
 int x,y,xCast,yCast,damage=100,hits,summons;boolean isChoKetLieu;Probe boss=this,arena=this;Zone zone=new Zone();List<Integer> clones=new ArrayList<>();
 boolean isFighting(){return true;}boolean isDead(){return false;}int getThuongPct(){return 100;}
 double raw;
 static class ArenaBossStoryCoChe {ArenaBossStoryCoChe b;void trungChieu(BossStorySkill s){}void dayNguoi(Probe x,int y){}}
 ArenaBossStoryCoChe coChe;Player player;
 static class Option{Option(int x,int y){}}
 static class Effect{Effect(int x,Probe b,int t,Option o){}}
 static class AttackContextResult{double totalDamageHp;}
 int getHeSoCd(){return 100;}
 class AttackContext {AttackContext(Entity e){}AttackContext setDamageHp(double v){raw=v;return this;}void addEff(Effect e){}}
 AttackContextResult applyAttack(AttackContext a){hits++;return null;}void addSummon(int id,int count,int max){summons+=count;}
 void addClone(int...p){}void addClone(int a,int b,int c,int d,int e,long f){}void setXY(int a,int b){x=a;y=b;}void hitDongHanh(BossStorySkill s,BossCastContext c){}
 BossStorySkill sk;BossStorySkill getSkill(int t){return t==0?null:sk;}
'''+(base/'BossStoryType.java').read_text().split('public class',1)[1].replace(' BossStoryType {',' static class BossStoryType {',1)+'\n'+ '\n'.join(extract(n) for n in ['createSkillContext','submitAttack','isInLine','hit'])+'''
 BossCastContext basic(Entity mucTieu,long now){
'''+src[src.index('        if (Math.abs(mucTieu.getX() - x) > TAM_DANH)'):src.index('\n    }',src.index('        if (Math.abs(mucTieu.getX() - x) > TAM_DANH)'))].replace('TAM_DANH',re.search('int TAM_DANH = (\\d+)',src)[1]).replace('mucTieu, now + 300','mucTieu, 0, now + 300')+'''
 }
 void test(int id,int anim,int type,int warn,int rate,int...params){
  sk=new BossStorySkill();sk.type=type;sk.warn=warn;sk.rate=rate;sk.p=params;
  Player pl=new Player();pl.zone=zone;zone.players.put(1,pl);
  for(int mode=0;mode<3;mode++){
   raw=0;hits=summons=x=y=0;pl.x=type==0?249+mode:450;pl.y=0;
   BossCastContext c=type==0?basic(pl,0):createSkillContext(sk,anim-1,pl,0);
   if(type==1)pl.x+=mode==0?0:params[0]+mode-1;
   if(type==2||type==4)pl.y=mode==0?0:params[1]/2+mode-1;
   if(c!=null)submitAttack(c);
   if(raw!=hits*rate||hits!=((mode==2||type==3)?0:1)||summons!=(type==3?1:0))throw new AssertionError(id+" "+anim+" "+mode);
   System.out.println(id+","+anim+","+type+","+(c==null?-1:c.timeEnd)+","+params[0]+","+params[1]+","+mode+","+hits+","+summons+","+(int)raw);
  }
 }
 public static void main(String[] args){
'''
for n,skills in config.items():
 for i,s in enumerate([dict(type=0,warn=300,rate=100,p=[250])]*2+skills[:2]):
  args=[n,i,s['type'],s['warn'],s['rate']]+s['p']+[0]
  code+='new Probe().test('+','.join(map(str,args))+');\n'
code+='}}'
(out/'Probe.java').write_text(code)
subprocess.run(['javac','Probe.java'],cwd=out,check=True)
(out/'hits.csv').write_bytes(subprocess.check_output(['java','Probe'],cwd=out))
