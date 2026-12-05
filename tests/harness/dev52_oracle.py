import json,random,os
from PIL import Image
random.seed(5212)
M=0xffffffff
def human(n):
    if n<1024:return "%d B"%n
    U=["KB","MB","GB","TB"];v=float(n);i=-1
    while True:
        v/=1024;i+=1
        if not(v>=1024 and i<3):break
    sc=1024**(i+1);c=(n*200+sc)//(2*sc)
    return "%.2f %s"%(c/100,U[i])
# mirror check against known values
assert human(0)=="0 B" and human(1023)=="1023 B" and human(1024)=="1.00 KB" and human(1536)=="1.50 KB" and human(1048576)=="1.00 MB" and human(1073741824)=="1.00 GB"
class Bad(Exception):pass
def iv(name,size,w,h,typ):
    if not name:raise Bad("Choose an image file")
    if not(w>0 and h>0):raise Bad("Could not read image dimensions")
    if not(size>=0):raise Bad("Could not read file size")
    t=typ.split("/")[1].upper() if typ else "Unknown"
    return {"name":name,"dims":"%d \u00d7 %d"%(w,h),"size":human(size),"type":t}
def ivint(x,lo,hi,nm):
    s=str(x).strip()
    import re
    if not re.fullmatch(r'-?[0-9]{1,10}',s):raise Bad(nm+" must be a whole number")
    v=int(s)
    if v<lo or v>hi:raise Bad("%s must be from %d to %d"%(nm,lo,hi))
    return v
def rplan(v):
    names=v['names']
    if not names:raise Bad("Choose files first")
    if len(names)>500:raise Bad("Up to 500 files")
    f,rp,pre,suf=str(v['find']),str(v['replace']),str(v['prefix']),str(v['suffix'])
    num=str(v['num'])=="yes"
    st=ivint(v.get('start','1'),0,10**6,"Start")
    pad=len(str(st+len(names)-1)) if num else 0
    used={};out=[]
    for i,nm in enumerate(names):
        nm=str(nm);dot=nm.rfind(".")
        ext=nm[dot:] if dot>0 else "";base=nm[:dot] if dot>0 else nm
        if f!="":base=base.replace(f,rp)
        nb=pre+base+suf+("-"+str(st+i).zfill(pad) if num else "")
        if nb==""and ext=="":raise Bad('New name would be empty for "%s"'%nm)
        cand=nb+ext
        if cand in used:
            k=used[cand]+1;used[cand]=k;c2="%s_%d%s"%(nb,k,ext)
            while c2 in used:k+=1;c2="%s_%d%s"%(nb,k,ext)
            used[cand]=k;cand=c2
        used[cand]=1;out.append({"from":nm,"to":cand})
    return {"plan":"\n".join(p["from"]+" \u2192 "+p["to"] for p in out),"count":len(out),"pairs":out}
ivc=[];ive=[]
for i in range(26):
    nm=random.choice(["photo.png","IMG_2041.jpg","scan 3.tiff","my file.gif","noext","","x.avif"])
    w=random.randint(1,8000);h=random.randint(1,8000);sz=random.choice([0,1,1023,1024,1025,1536,random.randint(0,10**9)])
    typ=random.choice(["image/png","image/jpeg","","image/avif"])
    vv={"name":nm,"width":w,"height":h,"size":sz,"type":typ}
    try:ivc.append({"kind":"meta","vals":vv,"exp":iv(nm,sz,w,h,typ)})
    except Bad as b:ive.append({"kind":"meta","vals":vv,"errmsg":str(b)})
for nm,w,h,sz,msg in [("",100,100,10,"Choose an image file"),("a.png",0,100,10,"Could not read image dimensions"),("a.png",100,0,10,"Could not read image dimensions"),("a.png",100,100,-1,"Could not read file size")]:
    ive.append({"kind":"meta","vals":{"name":nm,"width":w,"height":h,"size":sz,"type":"image/png"},"errmsg":msg})
WORDS=["report","IMG","my file","scan","data_2024","final","photo","a.b","résumé"]
EXTS=[".png",".jpg",".txt","",".tar.gz",".PDF"]
brc=[];bre=[]
for i in range(30):
    n=random.randint(1,20)
    names=[]
    for j in range(n):
        nm=random.choice(WORDS)+(" %d"%random.randint(1,9) if random.random()<.4 else "")+random.choice(EXTS)
        names.append(nm)
    if random.random()<.3:names.append(names[0])  # force collision
    v={"names":names,"find":random.choice(["","IMG"," ","final","o"]),"replace":random.choice(["","_","done","0"]),"prefix":random.choice(["","new_","2026-"]),"suffix":random.choice(["","_v2","-final"]),"num":random.choice(["yes","no"]),"start":str(random.choice([0,1,7]))}
    try:exp=rplan(v);brc.append({"kind":"rename","vals":v,"exp":exp})
    except Bad as b:bre.append({"kind":"rename","vals":v,"errmsg":str(b)})
bre+=[{"kind":"rename","vals":{"names":[],"find":"","replace":"","prefix":"","suffix":"","num":"no","start":"1"},"errmsg":"Choose files first"},
{"kind":"rename","vals":{"names":["a.txt"]*501,"find":"","replace":"","prefix":"","suffix":"","num":"no","start":"1"},"errmsg":"Up to 500 files"},
{"kind":"rename","vals":{"names":["abc"],"find":"abc","replace":"","prefix":"","suffix":"","num":"no","start":"1"},"errmsg":'New name would be empty for "abc"'},
{"kind":"rename","vals":{"names":["a.txt"],"find":"","replace":"","prefix":"","suffix":"","num":"yes","start":"x"},"errmsg":"Start must be a whole number"},
{"kind":"rename","vals":{"names":["a.txt"],"find":"","replace":"","prefix":"","suffix":"","num":"yes","start":"-1"},"errmsg":"Start must be from 0 to 1000000"},
{"kind":"rename","vals":{"names":["a.txt"],"find":"","replace":"","prefix":"","suffix":"","num":"yes","start":"1000001"},"errmsg":"Start must be from 0 to 1000000"},
{"kind":"rename","vals":{"names":["a.txt"],"find":"","replace":"","prefix":"","suffix":"","num":"yes","start":"1.5"},"errmsg":"Start must be a whole number"}]
# UI fixture cases for image-viewer
ui=[]
for fx in ["s.png","s.gif","s.jpg"]:
    p="/tmp/pw/src/"+fx;im=Image.open(p)
    mime={"png":"image/png","gif":"image/gif","jpg":"image/jpeg"}[fx.rsplit(".",1)[1]]
    ui.append({"file":fx,"exp":iv(fx,os.path.getsize(p),im.width,im.height,mime)})
json.dump({"ivc":ivc,"ive":ive,"brc":brc,"bre":bre,"ui":ui},open('/tmp/pw/dev52-cases.json','w'))
print(len(ivc),"iv valid",len(ive),"iv err",len(brc),"br valid",len(bre),"br err",len(ui),"ui")
