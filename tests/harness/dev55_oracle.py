import json,random
random.seed(5510)
class Bad(Exception):pass
def plan(v):
    n=int(v['count'])
    if not n>=1:raise Bad("Choose at least one frame image")
    if n>50:raise Bad("Up to 50 frames")
    w,h=int(v['width']),int(v['height'])
    if not(w>0 and h>0):raise Bad("Could not read frame size")
    if w>2000 or h>2000:raise Bad("Frames must be at most 2000 x 2000")
    if str(v.get('dimsok','yes'))=="no":raise Bad("All frames must be the same size")
    dm=str(v['delay']).strip()
    import re
    if not re.fullmatch(r'[0-9]{1,5}',dm):raise Bad("Delay must be a whole number of milliseconds")
    dms=int(dm)
    if dms<20 or dms>60000:raise Bad("Delay must be from 20 to 60000 ms")
    dcs=round(dms/10)
    loop=str(v['loop'])!="no"
    return {"frames":n,"dims":"%d \u00d7 %d"%(w,h),"delay":dcs,"loop":"Forever" if loop else "Once"}
def q(x):
    v=(x*6)//256
    return 5 if v>5 else v
def quant(r,g,b,a):
    if a<128:return (0,0,0)
    return (q(r)*51,q(g)*51,q(b)*51)
ca=[];er=[]
for i in range(26):
    n=random.randint(1,5);w=random.choice([8,16,6,12]);h=random.choice([6,10,8])
    dms=random.choice([20,100,500,999,1000,60000])
    v={"count":n,"width":w,"height":h,"delay":str(dms),"loop":random.choice(["yes","no"]),"dimsok":"yes"}
    ca.append({"kind":"gifplan","vals":v,"exp":plan(v)})
for v,msg in [
 ({"count":0,"width":8,"height":8,"delay":"500","loop":"yes","dimsok":"yes"},"Choose at least one frame image"),
 ({"count":51,"width":8,"height":8,"delay":"500","loop":"yes","dimsok":"yes"},"Up to 50 frames"),
 ({"count":2,"width":0,"height":8,"delay":"500","loop":"yes","dimsok":"yes"},"Could not read frame size"),
 ({"count":2,"width":2001,"height":8,"delay":"500","loop":"yes","dimsok":"yes"},"Frames must be at most 2000 x 2000"),
 ({"count":2,"width":8,"height":2001,"delay":"500","loop":"yes","dimsok":"yes"},"Frames must be at most 2000 x 2000"),
 ({"count":2,"width":8,"height":8,"delay":"500","loop":"yes","dimsok":"no"},"All frames must be the same size"),
 ({"count":2,"width":8,"height":8,"delay":"x","loop":"yes","dimsok":"yes"},"Delay must be a whole number of milliseconds"),
 ({"count":2,"width":8,"height":8,"delay":"","loop":"yes","dimsok":"yes"},"Delay must be a whole number of milliseconds"),
 ({"count":2,"width":8,"height":8,"delay":"19","loop":"yes","dimsok":"yes"},"Delay must be from 20 to 60000 ms"),
 ({"count":2,"width":8,"height":8,"delay":"60001","loop":"yes","dimsok":"yes"},"Delay must be from 20 to 60000 ms"),
 ({"count":2,"width":8,"height":8,"delay":"12.5","loop":"yes","dimsok":"yes"},"Delay must be a whole number of milliseconds")]:
    er.append({"kind":"gifplan","vals":v,"errmsg":msg})
# encode cases: synthetic frames + expected quantized pixels
enc=[]
for i in range(10):
    n=random.randint(1,4);w=random.choice([6,8,16]);h=random.choice([6,8])
    frames=[]
    for f in range(n):
        px=[]
        for p in range(w*h):
            px+=[random.randint(0,255),random.randint(0,255),random.randint(0,255),random.choice([255,255,255,255,0,64,127,128,255])]
        frames.append(px)
    dms=random.choice([100,500,999,50]);loop=random.choice([True,False])
    dcs=round(dms/10)
    expq=[[list(quant(f[p],f[p+1],f[p+2],f[p+3])) for p in range(0,len(f),4)] for f in frames]
    enc.append({"w":w,"h":h,"frames":frames,"dcs":dcs,"loop":loop,"exp":expq})
json.dump({"cases":ca,"errs":er,"enc":enc},open('/tmp/pw/dev55-cases.json','w'))
print(len(ca),len(er),len(enc))
