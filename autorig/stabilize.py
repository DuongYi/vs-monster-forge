from math import sin,tau
import numpy as np

def steady(p,clip,t,r,o):
    phase=tau*t
    walk=clip=='Walk'
    if p['style']=='bronze':
        dx=1.9*sin(phase) if walk else .25*sin(phase)
        dy=(2.8*sin(2*phase-.6) if walk else 1.25*sin(phase))
        angle=(.009 if walk else .003)*sin(phase-.2)
        for k in ('hip','chest','head','belt'):
            o[k]=(r[k]+[dx,dy],angle)
        for k in ('arm3_0','arm4_0','leg1_0','leg2_0'):
            o[k]=(r[k]+[dx,dy],o[k][1])
    if p['style']=='wolf':
        # World-space head target. Ear motion stays relative to the skull.
        pos,z=o['head']
        delta=np.array([1.45*sin(phase),2.4*sin(2*phase-.58)]) if walk else np.array([.36*sin(phase),1.25*sin(phase-.38)])
        angle=(.009 if walk else .005)*sin(phase-.45)
        for k in ('earL','earR'):
            v,a=o[k]
            o[k]=(r[k]+delta+.22*((v-pos)-(r[k]-r['head'])),angle+.25*(a-z))
        o['head']=(r['head']+delta,angle)
        for k,scale in [('mane',.48),('chest',.59),('ruff',.42)]:
            v,a=o[k];o[k]=(r[k]+(v-r[k])*scale,a*scale)
