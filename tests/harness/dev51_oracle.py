import json,re,random,math
M=0xffffffff
def fnv(s):
    h=2166136261
    for b in s.encode('utf-8'):h=((h^b)*16777619)&M
    return h
class R:
    def __init__(s,seed):s.a=fnv(seed.strip())
    def __call__(s):
        s.a=(s.a+0x6D2B79F5)&M;a=s.a
        t=((a^(a>>15))*(1|a))&M
        t=(((t+(((t^(t>>7))*(61|t))&M))&M)^t)
        return ((t^(t>>14))&M)/4294967296
pg=open('/downloads/AItools/util/random-name.html').read()
def lst(nm):return json.loads(re.search(r'(?:const |,)%s=(\[[^\]]*\])'%nm,pg).group(1))
MALE,FEMALE,LAST=lst('MALE'),lst('FEMALE'),lst('LAST')
assert len(MALE)==40 and len(FEMALE)==40 and len(LAST)==60
class Bad(Exception):pass
def iv(x,lo,hi,nm):
    s=str(x).strip()
    if not re.fullmatch(r'-?[0-9]{1,10}',s):raise Bad(nm+" must be a whole number")
    v=int(s)
    if v<lo or v>hi:raise Bad(nm+" must be from "+str(lo)+" to "+str(hi))
    return v
def names(v):
    n=iv(v['count'],1,50,"Count");g=str(v['gender'])
    if g not in ("any","male","female"):raise Bad("Pick a gender")
    pool=MALE if g=='male' else FEMALE if g=='female' else MALE+FEMALE
    sur=str(v['surname'])!="no";r=R(v['seed']);out=[]
    for i in range(n):
        f=pool[math.floor(r()*len(pool))]
        out.append(f+" "+LAST[math.floor(r()*len(LAST))] if sur else f)
    return {"names":"\n".join(out),"count":n}
random.seed(5126);ca=[];er=[]
genders=["any","male","female"];surs=["yes","no"]
for i in range(48):
    v={"gender":random.choice(genders),"count":str(random.randint(1,50)),"surname":random.choice(surs),"seed":"seed-%d"%random.randint(0,10**6)}
    ca.append({"kind":"rname","vals":v,"exp":names(v)})
for bad,msg in [("0","Count must be from 1 to 50"),("51","Count must be from 1 to 50"),("abc","Count must be a whole number"),("1.5","Count must be a whole number"),("","Count must be a whole number"),("-3","Count must be from 1 to 50")]:
    er.append({"kind":"rname","vals":{"gender":"any","count":bad,"surname":"yes","seed":"s"},"errmsg":msg})
for g in ["Any","MALE","x",""]:
    er.append({"kind":"rname","vals":{"gender":g,"count":"3","surname":"yes","seed":"s"},"errmsg":"Pick a gender"})
json.dump({"cases":ca,"errs":er},open('/tmp/pw/dev51-cases.json','w'))
print(len(ca),"valid",len(er),"error")
