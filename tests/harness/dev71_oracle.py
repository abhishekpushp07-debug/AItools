import json,random,math
random.seed(71)
def even(n):return n-n%2
def comp(sw,sh,pct,kb):
    if not(10<=pct<=100):return {"error":"Size must be a whole number from 10 to 100 percent"}
    if not(30<=kb<=20000):return {"error":"Bitrate must be a whole number from 30 to 20000 kbps"}
    w=even(math.floor(sw*pct/100+.5));h=even(math.floor(sh*pct/100+.5))
    if w<16 or h<16:return {"error":"The video would be too small, use a larger size"}
    return {"w":w,"h":h,"bps":kb*1000}
def gif(vd,sw,sh,s,d,fps,w):
    if not(1<=fps<=15):return {"error":"Frames per second must be a whole number from 1 to 15"}
    if not(16<=w<=480):return {"error":"Width must be a whole number from 16 to 480"}
    if not(s>=0):return {"error":"Start cannot be negative"}
    if not(0.2<=d<=10):return {"error":"Length must be from 0.2 to 10 seconds"}
    n=math.floor(d*fps+1e-9)
    if n<1:return {"error":"Length is too short for this frame rate"}
    t=[math.floor((s+i/fps)*1000+.5)/1000 for i in range(n)]
    if t[-1]>=vd:return {"error":"The range goes past the end of the video"}
    return {"n":n,"w":w,"h":max(1,math.floor(sh*w/sw+.5)),"dcs":math.floor(100/fps+.5),"times":t}
D={"comp":[],"gif":[]}
for _ in range(70):
    sw=random.randint(160,3000);sh=random.randint(160,3000)
    pct=random.choice([random.randint(10,100),random.randint(10,100),random.randint(0,9),random.randint(101,150)]);kb=random.choice([random.randint(30,20000),random.randint(30,20000),random.randint(0,29),random.randint(20001,30000)])
    D["comp"].append({"a":[sw,sh,pct,kb],"out":comp(sw,sh,pct,kb)})
for _ in range(90):
    vd=round(random.uniform(3,60),2);sw=random.randint(16,2000);sh=random.randint(16,2000)
    if random.random()<.7:
        fps=random.randint(1,15);w=random.randint(16,480);d=round(random.uniform(0.2,min(10,vd-0.5)),2);s=round(random.uniform(0,max(0,vd-d-1.0)),2)
    else:
        fps=random.choice([0,16,5,5]);w=random.choice([10,500,160,160]);s=round(random.choice([-1.0,vd-0.1,1.0]),2);d=round(random.choice([0.1,11,2.0,8.0]),2)
    D["gif"].append({"a":[vd,sw,sh,s,d,fps,w],"out":gif(vd,sw,sh,s,d,fps,w)})
json.dump(D,open('/tmp/pw/dev71-cases.json','w'))
print({k:(sum('error' in c['out'] for c in v),len(v)) for k,v in D.items()})
