import json,random,math
random.seed(69)
def even(n):return n-n%2
def dims(sw,sh,w,h,keep):
    if not(isinstance(w,int) and 16<=w<=4096):return {"error":"Width must be a whole number from 16 to 4096"}
    if keep:
        hh=even(math.floor(sh*w/sw+0.5))
        return {"w":even(w),"h":hh}
    if not(isinstance(h,int) and 16<=h<=4096):return {"error":"Height must be a whole number from 16 to 4096"}
    return {"w":even(w),"h":even(h)}
def rng(dur,s,e):
    if s<0:return {"error":"Start cannot be negative"}
    if e>dur+0.001:return {"error":"End is after the end of the video"}
    if e<=s:return {"error":"End must be after start"}
    return {"v":math.floor((e-s)*1000+0.5)/1000}
D={"dims":[],"range":[]}
for _ in range(60):
    sw=random.randint(16,4000);sh=random.randint(16,4000);w=random.choice([random.randint(16,4096),random.randint(-5,15),random.randint(4097,5000),random.randint(16,4096)]);h=random.choice([random.randint(16,4096),3,9000]);k=random.random()<.5
    c={"sw":sw,"sh":sh,"w":w,"h":h,"k":k};r=dims(sw,sh,w,h,k)
    if "error" not in r and r["h"]<2:continue
    c["out"]=r;D["dims"].append(c)
for _ in range(60):
    dur=round(random.uniform(1,60),2);s=round(random.uniform(-3,dur),2);e=round(random.uniform(0,dur+3),2)
    c={"dur":dur,"s":s,"e":e,"out":rng(dur,s,e)};D["range"].append(c)
json.dump(D,open('/tmp/pw/dev69-cases.json','w'))
print(sum('error' in c['out'] for c in D['dims']),len(D['dims']),sum('error' in c['out'] for c in D['range']),len(D['range']))
