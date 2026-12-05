import json,random
from PIL import Image, ImageDraw
random.seed(47)
# fixture: 130x70 "paper" with handwriting-like strokes and stains
im=Image.new('RGB',(130,70),(246,244,238))
d=ImageDraw.Draw(im)
d.line([10,45,40,20,70,42,100,25,120,40],fill=(15,20,60),width=3)
d.line([15,55,60,52],fill=(30,30,90),width=2)
d.ellipse([95,42,125,58],outline=(20,25,70),width=2)
px=im.load()
for _ in range(250):
    x=random.randrange(130);y=random.randrange(70)
    r,g,b=px[x,y];v=random.randrange(-30,10)
    px[x,y]=(max(0,min(255,r+v)),max(0,min(255,g+v)),max(0,min(255,b+v)))
im.save('/tmp/pw/src/sig_src.png')

def process(px,w,h,c):
    den=255-c;res=[]
    for i in range(w*h):
        o=3*i
        g=(77*px[o]+150*px[o+1]+29*px[o+2])>>8
        a=255-g-c
        if a<0:a=0
        a=(a*255)//den
        if a>255:a=255
        res.append([px[o],px[o+1],px[o+2],a])
    return res

cases=[]
for fname,radii in [('sig_src',[0,32,128]),('sketch_src',[48])]:
    im=Image.open('/tmp/pw/src/%s.png'%fname).convert('RGB')
    w,h=im.size;px=list(im.tobytes())
    for c in radii:
        cases.append({'file':fname+'.png','w':w,'h':h,'c':c,'in':px,'exp':process(px,w,h,c)})
random.seed(4700)
for c in cases:
    n=c['w']*c['h']
    c['probes']=sorted(random.sample(range(n),40))
json.dump({'cases':cases},open('/tmp/pw/dev47-cases.json','w'))
print('cases',len(cases),[(c['file'],c['c']) for c in cases])
