import json,random,math,re
random.seed(5407)
def jround(x):return math.floor(x+0.5)
class Bad(Exception):pass
PAD=12
def wraplines(text,cw,maxw):
    out=[]
    for par in str(text).split("\n"):
        words=[x for x in re.split(r'(\s+)',par) if x!=""]
        cur=""
        for w in words:
            if (len(cur+w)*cw<=maxw) or cur=="":
                cur+=w
            else:
                if cur.strip()!="":out.append(cur.rstrip())
                cur=w.lstrip()
        if cur.strip()!="" or par=="":out.append(cur.rstrip())
    while out and not out[0].strip():out.pop(0)
    while out and not out[-1].strip():out.pop()
    return out
def num(x,nm='Pick a text size'):
    try:return int(x)
    except:raise Bad(nm)
def cap(v):
    w,h=num(v['width'],'Choose an image first'),num(v['height'],'Choose an image first')
    if not(w>0 and h>0):raise Bad("Choose an image first")
    text=str(v['text'])
    if not text.strip():raise Bad("Write a caption first")
    size=num(v['size'])
    if size not in (14,18,24,32):raise Bad("Pick a text size")
    cw=math.ceil(size*0.55);lh=jround(size*1.3)
    lines=wraplines(text,cw,w-2*PAD)
    if len(lines)>10:raise Bad("Caption fits at most 10 lines")
    bar=PAD*2+len(lines)*lh
    return {"width":w,"height":h+bar,"bar":bar,"lines":len(lines),"cw":cw,"lh":lh}
def ov(v):
    w,h=num(v['width'],'Choose an image first'),num(v['height'],'Choose an image first')
    if not(w>0 and h>0):raise Bad("Choose an image first")
    text=str(v['text'])
    if not text.strip():raise Bad("Write some text first")
    size=num(v['size'])
    if size not in (14,24,36,48):raise Bad("Pick a text size")
    pos=str(v['pos'])
    if pos not in ("tl","tc","tr","c","bl","bc","br"):raise Bad("Pick a position")
    lines=re.sub(r'\n+$','',text).split("\n")
    if len(lines)>10:raise Bad("Up to 10 lines")
    cw=math.ceil(size*0.55);lh=jround(size*1.3)
    tw=max(len(l) for l in lines)*cw;th=len(lines)*lh
    m=max(4,jround(min(w,h)*0.04))
    if pos.endswith("l") and pos!="c":pass
    if "l" in pos and pos!="c" and pos[-1]=="l":x=m
    if pos in ("tl","bl"):x=m
    elif pos in ("tr","br"):x=w-m-tw
    else:x=jround((w-tw)/2)
    if pos.startswith("t"):y=m
    elif pos.startswith("b"):y=h-m-th
    else:y=jround((h-th)/2)
    if x<0:x=0
    if y<0:y=0
    return {"width":w,"height":h,"x":x,"y":y,"tw":tw,"th":th,"cw":cw,"lh":lh}
TEXTS=["A quiet morning by the lake.","Hi","one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen sixteen","line one\nline two\nline three","supercalifragilisticexpialidocious antidisestablishmentarianism","short\n\n\n","a  b   c"]
SIZES=[200,120,64,48,37,500]
acc=[];ace=[]
for i in range(28):
    v={"width":random.choice(SIZES),"height":random.choice(SIZES),"text":random.choice(TEXTS),"size":random.choice([14,18,24,32]),"bar":random.choice(["white","black"]),"fg":"auto"}
    try:acc.append({"kind":"cap","vals":v,"exp":cap(v)})
    except Bad as b:ace.append({"kind":"cap","vals":v,"errmsg":str(b)})
ace+=[{"kind":"cap","vals":{"width":0,"height":100,"text":"x","size":18},"errmsg":"Choose an image first"},
{"kind":"cap","vals":{"width":100,"height":100,"text":" \n ","size":18},"errmsg":"Write a caption first"},
{"kind":"cap","vals":{"width":100,"height":100,"text":"x","size":15},"errmsg":"Pick a text size"},
{"kind":"cap","vals":{"width":80,"height":80,"text":" ".join("word%d"%i for i in range(200)),"size":32},"errmsg":"Caption fits at most 10 lines"}]
atc=[];ate=[]
for i in range(28):
    v={"width":random.choice(SIZES),"height":random.choice(SIZES),"text":random.choice(TEXTS),"size":random.choice([14,24,36,48]),"pos":random.choice(["tl","tc","tr","c","bl","bc","br"]),"color":"#ffffff"}
    try:atc.append({"kind":"ov","vals":v,"exp":ov(v)})
    except Bad as b:ate.append({"kind":"ov","vals":v,"errmsg":str(b)})
ate+=[{"kind":"ov","vals":{"width":0,"height":100,"text":"x","size":24,"pos":"c"},"errmsg":"Choose an image first"},
{"kind":"ov","vals":{"width":100,"height":100,"text":"","size":24,"pos":"c"},"errmsg":"Write some text first"},
{"kind":"ov","vals":{"width":100,"height":100,"text":"x","size":20,"pos":"c"},"errmsg":"Pick a text size"},
{"kind":"ov","vals":{"width":100,"height":100,"text":"x","size":24,"pos":"middle"},"errmsg":"Pick a position"},
{"kind":"ov","vals":{"width":100,"height":100,"text":"\n".join("l%d"%i for i in range(11)),"size":24,"pos":"c"},"errmsg":"Up to 10 lines"}]
# UI cases on cap_bg.png (200x120)
uic=cap({"width":200,"height":120,"text":"A quiet morning by the lake.","size":18,"bar":"white","fg":"auto"})
uio=ov({"width":200,"height":120,"text":"Hi","size":24,"pos":"c","color":"#ffffff"})
json.dump({"acc":acc,"ace":ace,"atc":atc,"ate":ate,"uic":uic,"uio":uio},open('/tmp/pw/dev54-cases.json','w'))
v=len(acc)+len(atc);e=len(ace)+len(ate);print(v,e,"%d%%"%(100*e//(v+e)))
