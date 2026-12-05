import json,numpy as np,base64
from PIL import Image
rng=np.random.default_rng(65)
def mk(w,h,kind):
    if kind=='noise':a=rng.integers(0,256,(h,w,4),dtype=np.uint8)
    elif kind=='nearwhite':a=rng.integers(200,256,(h,w,4),dtype=np.uint8)
    elif kind=='white':a=np.full((h,w,4),255,np.uint8)
    elif kind=='black':a=np.zeros((h,w,4),np.uint8);a[...,3]=255
    elif kind=='grad':
        a=np.zeros((h,w,4),np.uint8);a[...,0]=np.linspace(0,255,w).astype(np.uint8)[None,:];a[...,1]=np.linspace(0,255,h).astype(np.uint8)[:,None];a[...,2]=((np.arange(w)[None,:]*7+np.arange(h)[:,None]*13)%256);a[...,3]=255
    elif kind=='mixed':
        a=rng.integers(0,256,(h,w,4),dtype=np.uint8);m=rng.random((h,w))<0.5;a[m,0:3]=rng.integers(240,256,(m.sum(),3));
    return a
def ref(a,t):
    thr=255-int(np.floor(t*255/100+0.5))
    o=a.copy();m=(a[...,0]>=thr)&(a[...,1]>=thr)&(a[...,2]>=thr);o[m,3]=0
    return o,int(m.sum())
cases=[]
for (w,h) in [(1,1),(7,5),(16,16),(33,2)]:
    for kind in ['noise','nearwhite','white','black','grad','mixed']:
        a=mk(w,h,kind)
        for t in [0,1,5,10,25,50,99,100]:
            o,n=ref(a,t);cases.append({'w':w,'h':h,'px':a.reshape(-1).tolist(),'t':str(t),'out':o.reshape(-1).tolist(),'removed':n})
errs=[{'w':2,'h':2,'px':[0]*16,'t':'x','err':'Tolerance must be a whole number from 0 to 100'},{'w':2,'h':2,'px':[0]*16,'t':'101','err':'Tolerance must be a whole number from 0 to 100'},
 {'w':2,'h':2,'px':[0]*16,'t':'-1','err':'Tolerance must be a whole number from 0 to 100'},{'w':2,'h':2,'px':[0]*16,'t':'2.5','err':'Tolerance must be a whole number from 0 to 100'},
 {'w':2,'h':2,'px':[0]*16,'t':'','err':'Tolerance must be a whole number from 0 to 100'},{'w':2,'h':2,'px':[0]*15,'t':'5','err':'Image data does not match its size'},
 {'w':0,'h':2,'px':[],'t':'5','err':'Image is empty'},{'w':2.5,'h':2,'px':[0]*20,'t':'5','err':'Image is empty'},{'w':10000,'h':5000,'px':[],'t':'5','err':'Image is too large (max 40 megapixels)'}]
# UI image: opaque PNG
a=mk(12,9,'mixed');a[...,3]=255
Image.fromarray(a,'RGBA').save('/tmp/pw/src/rwb_in.png')
ui={}
for t in [10,60]:
    o,n=ref(a,t);ui[str(t)]={'out':o.reshape(-1).tolist(),'removed':n}
json.dump({'cases':cases,'errs':errs,'ui':ui},open('/tmp/pw/dev65-cases.json','w'),separators=(',',':'))
print(len(cases),len(errs))
