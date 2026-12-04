import json,random,mimetypes
from fractions import Fraction as F
random.seed(12);ca=[]
T=json.load(open('mime_tab.json'))
def vp(x,u,W,H):
    mn,mx=min(W,H),max(W,H)
    px={'px':F(1),'vw':F(W)/100,'vh':F(H)/100,'vmin':F(mn)/100,'vmax':F(mx)/100}[u]*F(x)
    return {'px':float(px),'vw':float(px/(F(W)/100)),'vh':float(px/(F(H)/100)),'vmin':float(px/(F(mn)/100)),'vmax':float(px/(F(mx)/100))}
def n(x):return str(x)
for _ in range(200):
    W=random.choice([320,375,768,1024,1440,1920,random.randint(200,3000)]);H=random.choice([480,667,900,1080,random.randint(200,3000)])
    x=random.choice([1,10,100,50.5,-20,0,random.randint(1,500),round(random.uniform(0,300),2)])
    for u in['px','vw','vh','vmin','vmax']:
        ca.append(['vp',{'value':n(x),'unit':u,'w':n(W),'h':n(H)},vp(x,u,W,H)])
for bad in [('a','px','1440','900'),('1','px','0','900'),('1','px','1440','-5'),('1','px','','900'),('1','em','1440','900')]:
    ca.append(['vp',dict(zip(['value','unit','w','h'],bad)),'ERR'])
def grid(W,c,g,m):
    col=(F(W)-2*F(m)-(c-1)*F(g))/c
    sp=lambda k:float(k*col+(k-1)*F(g))
    return {'col':float(col),'gutters':float((c-1)*F(g)),'span2':sp(2) if c>=2 else None,'span3':sp(3) if c>=3 else None,'span4':sp(4) if c>=4 else None,'pct':float(col/F(W)*100)}
for _ in range(300):
    W=random.choice([960,1140,1200,1440,random.randint(300,2400)]);c=random.choice([1,2,3,4,6,8,12,16,random.randint(1,64)])
    g=random.choice([0,8,16,20,24,30,random.randint(0,40)]);m=random.choice([0,10,15,32,random.randint(0,100)])
    if (F(W)-2*m-(c-1)*g)/c<=0:ca.append(['grid',{'w':n(W),'cols':n(c),'gutter':n(g),'margin':n(m)},'ERR']);continue
    ca.append(['grid',{'w':n(W),'cols':n(c),'gutter':n(g),'margin':n(m)},grid(W,c,g,m)])
for bad in [('0','12','24','0'),('1200','0','24','0'),('1200','65','24','0'),('1200','2.5','24','0'),('1200','12','-1','0'),('1200','12','24','-3'),('x','12','24','0'),('100','12','24','0')]:
    ca.append(['grid',dict(zip(['w','cols','gutter','margin'],bad)),'ERR'])
for e in T:
    for q in [e,'.'+e,'file.'+e,e.upper(),'  My.Photo.'+e.upper()+' ','a.b.c.'+e]:
        ca.append(['mime',{'q':q},{'ext':e,'mime':T[e],'family':T[e].split('/')[0]}])
for q in ['','   ','.','noext.','xyz','file.unknownext','a/b','my file.p ng']:
    ca.append(['mime',{'q':q},'ERR'])
json.dump({'tx':[],'ca':ca},open('dev12-cases.json','w'));print(len(ca))
