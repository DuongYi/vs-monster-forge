from review1013 import *
def draw(n):
 d=out/n;r=json.loads((d/'rig.json').read_text());b=[x['name'] for x in r['bones']]
 w=json.loads((d/'world.json').read_text())
 for k in ['Die','Attack_1']:
  frames=[]
  for j,(_,points) in enumerate(w[k]['frames'][:-1]):
   src=get(n,k,j);im=Image.new('RGB',(896,385));im.paste(src);im.paste(src,(448,0));g=ImageDraw.Draw(im)
   label(im,14,12,names[n]+'   /   '+k+'   1×')
   for side,color in enumerate(['#66f2da','#ffc669']):
    label(im,460+side*162,12,['Chân gần','Chân xa'][side],color)
    line=[]
    for name in ['thigh','shin','foot']:
     x,y=points[b.index(name+str(side))][:2];line.append((round(672+x*.7*cameras[n]),round(352.1-y*.7*cameras[n])))
    g.line(line,fill=color,width=2)
    for x,y in line:g.ellipse((x-3,y-3,x+3,y+3),fill=color,outline='#161821')
   frames.append(im)
  encode(d/(k+'-legs.gif'),frames)
 print(n,flush=True)
with concurrent.futures.ThreadPoolExecutor(3) as pool:list(pool.map(draw,[n for n in cameras if n not in ('65_2','52')]))
