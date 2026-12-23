from pathlib import Path as P
import json,subprocess
d=P('Builds/Rig10')
s=(P.cwd().parent/'fights-break-sphere-be/src/main/java/com/forcestudio/map/expansion/arena/boss/ArenaBossStoryDacTrung.java').read_text()
cfg=json.loads((d/'config.json').read_text())['27'][2]
assert [cfg[k] for k in ('warn','cach','dot','so','phat','p')]==[2000,2500,2,3,15,[150]]
code="""import java.util.*;
class Rain{
 static class Player{int x,y;int getX(){return x;}boolean isDead(){return false;}}
 static class Dot{int so,banKinh,cham;long timeNo,timeCotDen;int[] xs;boolean isXetCuoi,isTrongCuoi;}
 static class BossStoryType{static final int DAC_TRUNG_BAO=0,MUA_NO=1,CO_NE_SAT=1;}
 static class Skill{int warn=2000,cach=2500,dot=2,phat=15,cot=2000,cotCham=40;int[] p={150};}
 final int NE_SAT_MS=300;int dotDaBao;long timeDotSau;Player player=new Player();Rain arena=this;Skill skill=new Skill();List<Dot> dots=new ArrayList<>(),cots=new ArrayList<>();
 int[] getViTriRoi(){return new int[]{-200,180,520};}int getCao(Player p){return p.y;}
 int satThuongPct(int n){return n*10;}void ketThuc(String s){}int tick,events;void gui(int type,int a,int b,int c,int[] xs,int...more){if(type==1){events++;if(tick!=2000+(events-1)*2500||b!=150)throw new AssertionError();System.out.println(tick+","+b);}}
"""
for key in ('void updateMua','int getSoTrung'):
 a=s.index('    public '+key);code+=s[a:s.index('\n    }',a)+6]+'\n'
code+='''public static void main(String[] args){Rain r=new Rain();for(int dx=149;dx<=151;dx++){r.player.x=180+dx;if(r.getSoTrung(r.player,r.getViTriRoi())!=(dx<=150?1:0))throw new AssertionError();}r.player.x=180;for(r.tick=0;r.tick<=4500;r.tick+=20)r.updateMua(r.tick);if(r.events!=2)throw new AssertionError();}}'''
(d/'Rain.java').write_text(code)
subprocess.run(['javac','Rain.java'],cwd=d,check=True)
(d/'rain.csv').write_bytes(subprocess.check_output(['java','Rain'],cwd=d))
