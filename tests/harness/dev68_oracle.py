import json,numpy as np,itertools
from PIL import Image
rng=np.random.default_rng(68)
def img(w,h,alpha=True):
    a=rng.integers(0,256,(h,w,4),dtype=np.uint8)
    if not alpha:a[...,3]=255
    return a
def hexc(s):
    s=s.strip().lstrip('#')
    if len(s)==3:s=''.join(c*2 for c in s)
    return np.array([int(s[i:i+2],16) for i in (0,2,4)],dtype=np.float64)
def studio(a,pad,bg,bg2,bw,bc):
    h,w,_=a.shape;W,H=w+2*pad,h+2*pad
    c1=hexc(bg);canvas=np.zeros((H,W,4));canvas[...,3]=255
    for y in range(H):
        if bg2.strip() and H>1:
            t=y/(H-1);c2=hexc(bg2);col=np.floor(c1+(c2-c1)*t+0.5)
        else:col=c1
        canvas[y,:,0:3]=col
    if bw:
        m=np.ones((H,W),bool);m[pad-bw:pad+h+bw,pad-bw:pad+w+bw]=False  # outside ring region
        ring=np.zeros((H,W),bool);ring[pad-bw:pad+h+bw,pad-bw:pad+w+bw]=True;ring[pad:pad+h,pad:pad+w]=False
        canvas[ring,0:3]=hexc(bc)
    reg=canvas[pad:pad+h,pad:pad+w,0:3];al=a[...,3:4].astype(np.float64)
    canvas[pad:pad+h,pad:pad+w,0:3]=np.floor((a[...,0:3].astype(np.float64)*al+reg*(255-al))/255+0.5)
    return canvas.astype(np.uint8)
def edit(a,br,ct,sa,gs,fh,fv,rot):
    add=int(np.floor(br*2.55+0.5));C=ct*2.55;f=259*(C+255)/(255*(259-C));sf=1+sa/100
    c=a[...,0:3].astype(np.float64)
    c=np.clip(c+add,0,255);c=np.clip(np.floor(f*(c-128)+128+0.5),0,255)
    gray=c[...,0]*0.299+c[...,1]*0.587+c[...,2]*0.114
    c=np.clip(np.floor(gray[...,None]+(c-gray[...,None])*sf+0.5),0,255)
    if gs:
        g2=np.floor(c[...,0]*0.299+c[...,1]*0.587+c[...,2]*0.114+0.5);c=np.stack([g2]*3,axis=-1)
    o=np.concatenate([c,a[...,3:4].astype(np.float64)],axis=-1).astype(np.uint8)
    if fh:o=o[:,::-1]
    if fv:o=o[::-1]
    k={'0':0,'90':3,'180':2,'270':1}[rot]   # clockwise 90 == np.rot90 k=3
    return np.ascontiguousarray(np.rot90(o,k))
ss=[];pe=[]
for (w,h) in [(1,1),(3,2),(7,5),(10,4)]:
    a=img(w,h)
    for pad,bg,bg2,bw,bc in [(0,'#000','',0,'#fff'),(5,'#4f46e5','',0,'#fff'),(8,'#123456','#ABCDEF',0,'#fff'),(10,'#fff','#000',3,'#ff0000'),(6,'#0f0','#f0f',6,'#00f'),(1,'#808080','#fedcba',1,'#010203')]:
        o=studio(a,pad,bg,bg2,bw,bc);ss.append({'w':w,'h':h,'px':a.reshape(-1).tolist(),'o':{'pad':str(pad),'bg':bg,'bg2':bg2,'bw':str(bw),'bc':bc},'W':o.shape[1],'H':o.shape[0],'out':o.reshape(-1).tolist()})
    for br,ct,sa,gs,fh,fv,rot in [(0,0,0,0,0,0,'0'),(20,0,0,0,0,0,'0'),(-37,0,0,0,0,0,'0'),(0,50,0,0,0,0,'0'),(0,-60,0,0,0,0,'0'),(0,0,100,0,0,0,'0'),(0,0,-100,0,0,0,'0'),(0,0,40,1,0,0,'0'),(15,25,-30,0,1,0,'90'),(100,100,100,0,0,1,'180'),(-100,-100,-100,0,1,1,'270'),(7,-13,55,1,0,0,'90'),(0,0,0,0,0,0,'270'),(0,0,0,0,1,0,'0'),(0,0,0,0,0,1,'0')]:
        o=edit(a,br,ct,sa,gs,fh,fv,rot);pe.append({'w':w,'h':h,'px':a.reshape(-1).tolist(),'o':{'br':str(br),'ct':str(ct),'sa':str(sa),'gs':bool(gs),'fh':bool(fh),'fv':bool(fv),'rot':rot},'W':o.shape[1],'H':o.shape[0],'out':o.reshape(-1).tolist()})
P=[0]*16
sserr=[({'pad':'201','bg':'#000','bg2':'','bw':'0','bc':'#fff'},'Padding must be a whole number from 0 to 200'),({'pad':'x','bg':'#000','bg2':'','bw':'0','bc':'#fff'},'Padding must be a whole number from 0 to 200'),
 ({'pad':'5','bg':'red','bg2':'','bw':'0','bc':'#fff'},'Color must be a hex value like #1a2b3c'),({'pad':'5','bg':'#000','bg2':'#12','bw':'0','bc':'#fff'},'Color must be a hex value like #1a2b3c'),
 ({'pad':'5','bg':'#000','bg2':'','bw':'6','bc':'#fff'},'Border must be a whole number from 0 to the padding'),({'pad':'5','bg':'#000','bg2':'','bw':'-1','bc':'#fff'},'Border must be a whole number from 0 to the padding'),
 ({'pad':'5','bg':'#000','bg2':'','bw':'1','bc':'zzz'},'Color must be a hex value like #1a2b3c')]
peerr=[({'br':'101','ct':'0','sa':'0','gs':False,'fh':False,'fv':False,'rot':'0'},'Brightness must be a whole number from -100 to 100'),({'br':'0','ct':'-101','sa':'0','gs':False,'fh':False,'fv':False,'rot':'0'},'Contrast must be a whole number from -100 to 100'),
 ({'br':'0','ct':'0','sa':'1.5','gs':False,'fh':False,'fv':False,'rot':'0'},'Saturation must be a whole number from -100 to 100'),({'br':'0','ct':'0','sa':'0','gs':False,'fh':False,'fv':False,'rot':'45'},'Rotation must be 0, 90, 180 or 270'),
 ({'br':'','ct':'0','sa':'0','gs':False,'fh':False,'fv':False,'rot':'0'},'Brightness must be a whole number from -100 to 100')]
imgerr=[{'w':0,'h':2,'px':[],'err':'Image is empty'},{'w':2,'h':2,'px':[0]*15,'err':'Image data does not match its size'},{'w':10000,'h':5000,'px':[],'err':'Image is too large (max 40 megapixels)'}]
# UI image
a=img(12,9,False);Image.fromarray(a,'RGBA').save('/tmp/pw/src/ed_in.png')
ui={'ss':{'o':{'pad':'20','bg':'#112233','bg2':'#ffeedd','bw':'4','bc':'#ff00aa'}},'pe':{'o':{'br':'12','ct':'-20','sa':'35','gs':False,'fh':True,'fv':False,'rot':'90'}}}
o=studio(a,20,'#112233','#ffeedd',4,'#ff00aa');ui['ss'].update(W=o.shape[1],H=o.shape[0],out=o.reshape(-1).tolist())
o=edit(a,12,-20,35,0,1,0,'90');ui['pe'].update(W=o.shape[1],H=o.shape[0],out=o.reshape(-1).tolist())
json.dump({'ss':ss,'pe':pe,'sserr':sserr,'peerr':peerr,'imgerr':imgerr,'ui':ui},open('/tmp/pw/dev68-cases.json','w'),separators=(',',':'))
print(len(ss),len(pe))
