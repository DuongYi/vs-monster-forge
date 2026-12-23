"""World-space choreography. Each row pairs wind-up and contact."""
import numpy as np
from math import sin,tau
from engine import smooth
# torso pitch, travel, compression, neck, trailing arm, leading arm
plans={
'ice':[
 ([-.11,-24,5,-.11,.47,-1.69],[.17,29,24,.14,-.41,-.35]),
 ([-.16,-27,8,-.09,.82,-.24],[.11,26,-6,-.16,-1.38,-.86]),
 ([-.11,-14,-10,-.17,1.65,-1.67],[.31,19,56,.18,-.39,-.07]),
 ([.16,-20,27,.16,-.56,.29],[-.17,4,-23,-.32,1.24,-1.22])],
'bronze':[
 ([-.06,-17,8,0,-.46,.43],[.083,33,1,0,.35,-1.06]),
 ([.074,-21,30,0,-.23,-.18],[-.08,17,-14,0,-1.23,-1.69]),
 ([-.062,-22,18,0,.51,.29],[.076,33,-3,0,-1.25,-.97]),
 ([-.07,-13,-11,0,.36,-1.87],[.19,27,69,0,.65,-.10])],
'wolf':[
 ([-.09,-29,7,-.11,0,0],[.105,41,10,.11,0,0]),
 ([.07,-19,20,.09,0,0],[-.11,16,-12,-.09,0,0]),
 ([.085,-15,21,.09,0,0],[-.235,-7,-22,-.31,0,0]),
 ([.14,-27,30,.07,0,0],[-.04,58,-43,.08,0,0])]}
def strike(style,k,t):
 i={'Attack_1':0,'Attack_2':1}.get(k,2 if k.startswith('S1') else 3)
 prep,contact=np.array(plans[style][i])
 if k.endswith('Gong'):
  return prep*(.79+.016*sin(tau*t))
 first,peak,hold=[(.34,.52,.6),(.39,.62,.69),(.16,.43,.54),(.2,.46,.56)][i]
 if style=='bronze' and i==3:first,peak,hold=.22,.52,.63
 wind=(.79 if i>1 else 0)
 load=wind+(1-wind)*smooth(t/first)
 drive=smooth((t-first)/(peak-first))
 recover=smooth((t-hold)/(1-hold))
 out=(prep*load*(1-drive)+contact*drive)*(1-recover)
 if style=='wolf' and i==3:
  out[2]+=29*(smooth((t-.55)/.18)-smooth((t-.73)/.27))
 return out
