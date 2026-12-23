"""Generate game FX textures in normalized polar coordinates."""
import numpy as np
from PIL import Image

def textures(kind):
    y,x=np.mgrid[-255:256,-255:256]/255
    a=np.arctan2(y,x)
    r=np.hypot(x,y)
    def glow(d,w):return np.exp(-(d/w)**2)
    def line(d):return glow(d,.006)+.32*glow(d,.025)
    def render(key,strength):
        rgb=np.array([(173,63,255),(255,59,41),(99,172,255)][kind])
        lum=np.clip(strength,0,1)
        col=rgb+(255-rgb)*lum[...,None]**2*.79
        return key,Image.fromarray(np.dstack((col,255*lum)).astype('uint8'))
    if kind==0:
        # Engraved gold sun wheel and eight diamond seals.
        u=np.abs((a+np.pi/8)%(np.pi/4)-np.pi/8)
        light=.9*line(r-.795)+.7*line(r-.675)+.6*line(r-.65)
        light+=line(abs(r-.74)+u*.73-.112)
        light+=.85*(np.cos(64*a)>.75)*glow(r-.74,.034)
        light+=.43*glow(r-.71,.11)
    elif kind==1:
        # Comet trails spiralling into the ghost flame.
        q=(a*3-6*r)%(2*np.pi)/(2*np.pi)
        light=(.9*line(r-.744-.12*q)+.62*line(r-.714+.07*q)+.6*glow(r-.756,.079))*np.sin(np.pi*q)**1.4
    else:
        q=.68+.035*np.cos(7*a)+.014*np.sin(19*a+10*r)
        light=(.8*line(r-q)+.69*glow(r-q,.118))*(.6+.4*np.cos(5*a-8*r))
    yield render('sigil',light)
    yield render('bloom',.65*glow(r,.58)*np.clip((1-r)*5,0,1))
    x,y=np.mgrid[-31:32,-31:32]/31
    yield render('mote',glow(abs(x)*.9+abs(y),.31)+.47*glow(np.hypot(x,y),.5)+.62*glow(y,.059)*glow(x,.53))
