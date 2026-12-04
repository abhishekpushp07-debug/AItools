import json,random
from PIL import Image
random.seed(41)
def layout(sizes,cols,pad):
    if not isinstance(sizes,list) or not sizes:return 'ERR'
    cols=int(cols//1);pad=int(pad//1)
    if not 1<=cols<=32 or not 0<=pad<=64:return 'ERR'
    for w,h in sizes:
        if not(isinstance(w,int) and isinstance(h,int) and w>0 and h>0):return 'ERR'
    n=len(sizes);c=min(cols,n);rows=-(-n//c);cw=max(s[0] for s in sizes);ch=max(s[1] for s in sizes)
    W=pad+c*(cw+pad);H=pad+rows*(ch+pad)
    if W>16384 or H>16384:return 'ERR'
    return {'w':W,'h':H,'cols':c,'rows':rows,'cell':[cw,ch],'items':[{'i':i,'x':pad+(i%c)*(cw+pad),'y':pad+(i//c)*(ch+pad),'w':s[0],'h':s[1]} for i,s in enumerate(sizes)]}
L=[]
for _ in range(150):
    n=random.choice([1,2,3,5,8,13,40,3,5,8,0]);sizes=[[random.randint(1,300),random.randint(1,300)] for _ in range(n)]
    r=random.random()
    if r<.05 and sizes:sizes[0][0]=0
    if .05<=r<.08 and sizes:sizes[0][1]=1.5
    if .08<=r<.1:sizes=[[9000,10],[9000,10]]
    cols=random.choice([1,2,3,4,8,32,2,3,4,33,2.7]);pad=random.choice([0,1,2,5,64,0,1,2,5,65,3.9])
    L.append([sizes,cols,pad,layout(sizes,cols,pad)])
# UI
files=[('sp_red',(255,0,0,255)),('sp_green',(0,255,0,255)),('sp_blue',(0,0,255,255))]
ims=[Image.open('/tmp/pw/src/%s.png'%f[0]).convert('RGBA') for f in files]
lay=layout([list(i.size) for i in ims],2,3)
sh=Image.new('RGBA',(lay['w'],lay['h']),(0,0,0,0))
for it,im in zip(lay['items'],ims):sh.paste(im,(it['x'],it['y']))
ui={'lay':lay,'px':list(sh.tobytes()),'names':[f[0]+'.png' for f in files]}
json.dump({'L':L,'ui':ui},open('/tmp/pw/dev41-cases.json','w'));print(len(L),sum(c[3]=='ERR' for c in L),lay['w'],lay['h'])
