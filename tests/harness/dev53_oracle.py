import json,random,math
random.seed(5341)
def human(n):
    if n<1024:return "%d B"%n
    U=["KB","MB","GB","TB"];v=float(n);i=-1
    while True:
        v/=1024;i+=1
        if not(v>=1024 and i<3):break
    sc=1024**(i+1);c=(n*200+sc)//(2*sc)
    return "%.2f %s"%(c/100,U[i])
class Bad(Exception):pass
PAD=16
def layout(v):
    code=str(v['code'])
    if not code.strip():raise Bad("Paste some code first")
    import re
    lines=re.sub(r'\n+$','',code).split("\n")
    if len(lines)>5000:raise Bad("Up to 5000 lines")
    size=int(v['size'])
    if size not in (12,14,16,18,24):raise Bad("Pick a font size")
    ln=str(v.get('ln','no'))=="yes"
    cw=math.ceil(size*0.6);lh=round(size*1.5)
    maxc=max(len(l) for l in lines)
    gutter=len(str(len(lines)))+2 if ln else 0
    return {"lines":len(lines),"maxchars":maxc,"width":PAD*2+(gutter+maxc)*cw,"height":PAD*2+len(lines)*lh,"cw":cw,"lh":lh,"gutter":gutter}
def stats(v):
    files=v['files']
    if not files:raise Bad("Choose a folder")
    if len(files)>10000:raise Bad("Up to 10000 files")
    tot=0;exts={}
    for f in files:
        p=str(f['path']);s=int(f['size']);tot+=s
        base=p.split("/")[-1];dot=base.rfind(".")
        e=base[dot+1:].lower() if dot>0 else "(none)"
        exts.setdefault(e,{"n":0,"s":0});exts[e]["n"]+=1;exts[e]["s"]+=s
    order=sorted(exts,key=lambda e:(-exts[e]["n"],-exts[e]["s"],e))
    top=sorted(files,key=lambda f:(-int(f['size']),str(f['path'])))[:5]
    return {"count":len(files),"total":human(tot),
            "exts":"\n".join("%s: %d (%s)"%(e,exts[e]["n"],human(exts[e]["s"])) for e in order),
            "largest":"\n".join("%s (%s)"%(f['path'],human(int(f['size']))) for f in top)}
SNIP=["function a() {\n  return 1;\n}","x","a\nb\ncc\n","  indented\n\tTabbed line\n","console.log(\"hi\");\n".join(["// line %d"%i for i in range(1,40)]),"trailing\n\n\n","if (x) {\n\tconsole.log(longerlinehere + \"stuff\");\n}"]
cic=[];cie=[]
for i in range(30):
    v={"code":random.choice(SNIP),"size":random.choice([12,14,16,18,24]),"theme":random.choice(["dark","light"]),"ln":random.choice(["yes","no"])}
    cic.append({"kind":"layout","vals":v,"exp":layout(v)})
cie+=[{"kind":"layout","vals":{"code":"  \n ","size":14,"theme":"dark","ln":"no"},"errmsg":"Paste some code first"},
{"kind":"layout","vals":{"code":"","size":14,"theme":"dark","ln":"no"},"errmsg":"Paste some code first"},
{"kind":"layout","vals":{"code":"x","size":13,"theme":"dark","ln":"no"},"errmsg":"Pick a font size"},
{"kind":"layout","vals":{"code":"\n".join("l%d"%i for i in range(5001)),"size":14,"theme":"dark","ln":"no"},"errmsg":"Up to 5000 lines"}]
fic=[];fie=[]
WORDS=["a","b.txt","c.PNG","noext","d.tar.gz",".hidden","e.jpeg","f","g.mp4","h.txt"]
for i in range(26):
    n=random.randint(1,40)
    files=[{"path":"fld/"+random.choice(WORDS),"size":random.choice([0,1,1023,1024,1536,random.randint(0,10**7)])} for _ in range(n)]
    if random.random()<.25:files.append(dict(files[0]))
    fic.append({"kind":"stats","vals":{"files":files},"exp":stats({"files":files})})
fie+=[{"kind":"stats","vals":{"files":[]},"errmsg":"Choose a folder"},
{"kind":"stats","vals":{"files":[{"path":"f/x","size":1}]*10001},"errmsg":"Up to 10000 files"}]
json.dump({"cic":cic,"cie":cie,"fic":fic,"fie":fie},open('/tmp/pw/dev53-cases.json','w'))
print(len(cic),len(cie),len(fic),len(fie))
