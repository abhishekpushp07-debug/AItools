import json,random
from PIL import Image, ImageDraw
random.seed(46)

# fixture: 120x90 mixed content, no ICC profile
im=Image.new('RGB',(120,90))
px=im.load()
for y in range(90):
    for x in range(120):
        px[x,y]=(int(255*x/119),int(255*y/89),int(255*(x+y)/208))
d=ImageDraw.Draw(im)
d.rectangle([30,20,80,60],fill=(20,200,90))
d.ellipse([70,40,110,80],fill=(240,240,240))
d.line([0,0,119,89],fill=(0,0,0),width=3)
for _ in range(400):
    x=random.randrange(120);y=random.randrange(90)
    px[x,y]=(random.randrange(256),random.randrange(256),random.randrange(256))
im.save('/tmp/pw/src/sketch_src.png')

def process(px,w,h,rad):
    n=w*h
    g=[(77*px[3*i]+150*px[3*i+1]+29*px[3*i+2])>>8 for i in range(n)]
    inv=[255-v for v in g]
    win=2*rad+1
    # brute-force separable box blur with edge clamping (definition, not sliding window)
    tmp=[0]*n;out=[0]*n
    for y in range(h):
        for x in range(w):
            tmp[y*w+x]=sum(inv[y*w+min(max(x+dx,0),w-1)] for dx in range(-rad,rad+1))//win
    for y in range(h):
        for x in range(w):
            out[y*w+x]=sum(tmp[min(max(y+dy,0),h-1)*w+x] for dy in range(-rad,rad+1))//win
    assert max(tmp)<=255 and max(out)<=255
    res=[]
    for i in range(n):
        b=out[i]
        v=255 if b>=255 else min(255,(g[i]*255)//(255-b))
        res.append(v)
    return res

cases=[]
for fname in ['sketch_src','mk_wide']:
    im=Image.open('/tmp/pw/src/%s.png'%fname).convert('RGB')
    w,h=im.size
    px=list(im.tobytes())
    for rad in [1,7,20] if fname=='sketch_src' else [4]:
        cases.append({'file':fname+'.png','w':w,'h':h,'rad':rad,'in':px,'exp':process(px,w,h,rad)})
probes={}
for c in cases:
    n=c['w']*c['h']
    random.seed(4600+c['rad'])
    idx=sorted(random.sample(range(n),40))
    probes[len(probes)]=idx
for i,c in enumerate(cases): c['probes']=probes[i]
json.dump({'cases':cases},open('/tmp/pw/dev46-cases.json','w'))
print('cases',len(cases),'sizes',[(c['file'],c['w'],c['h'],c['rad']) for c in cases])
