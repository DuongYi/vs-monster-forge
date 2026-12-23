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
        rgb=np.array([(62,172,255),(255,125,21),(170,77,255)][kind])
        lum=np.clip(strength,0,1)
        col=rgb+(255-rgb)*lum[...,None]**2*.79
        return key,Image.fromarray(np.dstack((col,255*lum)).astype('uint8'))
    if kind==0:
        # Engraved gold sun wheel and eight diamond seals.
        u=np.abs((a+np.pi/8)%(np.pi/4)-np.pi/8)
        light=.9*line(r-.795)+.7*line(r-.675)+.6*line(r-.65)
        light+=line(abs(r-.74)+u*.73-.112)
        light+=.85*(np.cos(48*a)>.75)*glow(r-.74,.034)
        light+=.43*glow(r-.71,.11)
    elif kind==1:
        # Comet trails spiralling into the ghost flame.
        q=(a*3-6*r)%(2*np.pi)/(2*np.pi)
        light=(.9*line(r-.744-.12*q)+.62*line(r-.714+.07*q)+.6*glow(r-.756,.079))*np.sin(np.pi*q)**1.4
    else:
        q=.68+.035*np.cos(9*a)+.014*np.sin(19*a+10*r)
        light=(.8*line(r-q)+.69*glow(r-q,.118))*(.6+.4*np.cos(5*a-8*r))
    yield render('sigil',light)
    yield render('bloom',.65*glow(r,.58)*np.clip((1-r)*5,0,1))
    x,y=np.mgrid[-31:32,-31:32]/31
    yield render('mote',glow(abs(x)*.9+abs(y),.31)+.47*glow(np.hypot(x,y),.5)+.62*glow(y,.059)*glow(x,.53))

def strikes(kind):
    # Render a dedicated atlas of soft-edged strike arcs, shock waves and light shards.
    rgb=np.array([(53,165,255),(255,116,26),(166,71,255)][kind])
    page=Image.new('RGBA',(1024,256))
    for index,(ox,oy,w,h) in enumerate([(2,2,250,250),(260,83,246,84),(514,2,252,250)]):
        y,x=np.mgrid[-1:1:complex(h),-1:1:complex(w)]
        r=np.hypot(x,y)
        a=np.arctan2(y,x)
        def g(d,s):return np.exp(-(d/s)**2)
        if index==0:
            amp=g(r-.81,.019)+.5*g(r-.76,.015)+.31*g(r-.81,.095)
            amp*=.8+.2*np.cos(a*(10+kind*2))
        if index==1:
            amp=g(y,.14)*np.clip(1-x*x,0,1)+.48*g(y,.36)*g(x,.67)
        if index==2:
            radius=.81+.035*np.cos(5*a)*kind
            amp=(g(r-radius,.036)+.52*g(r-radius,.095)+.43*g(r-radius+.117,.014))*g(a,1.18)
        amp=np.clip(amp,0,1)
        pix=rgb+(255-rgb)*amp[...,None]**2*.97
        page.paste(Image.fromarray(np.dstack((pix,amp*255)).astype('uint8')),(ox,oy))
    return page

def storm(kind):
    y,x=np.mgrid[-1:1:complex(320),-1:1:complex(100)]
    c=np.interp(y,[-1,-.74,-.56,-.49,-.26,-.1,.02,.19,.35,.44,.66,1],[.45,-.18,.06,-.37,.1,-.15,.49,.19,-.05,.21,-.3,0])
    d=abs(c-x)
    alpha=np.clip(np.exp(-(d/.047)**2)+.54*np.exp(-(d/.21)**2)+.17*np.exp(-(d/.38)**2),0,1)*np.clip(8*(1-abs(y)),0,1)
    rgb=np.array([(50,153,255),(255,154,34),(177,74,255)][kind])
    return Image.fromarray(np.dstack((rgb+(255-rgb)*alpha[...,None]**2,alpha*255)).astype('uint8'))
