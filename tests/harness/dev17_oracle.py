import sys,json,struct,io
from PIL import Image,ImageChops,ImageStat
path,src,sizes=sys.argv[1],sys.argv[2],json.loads(sys.argv[3])
b=open(path,'rb').read();fails=[]
r,t,n=struct.unpack('<HHH',b[:6])
if (r,t,n)!=(0,1,len(sizes)):fails.append('header %s'%((r,t,n),))
S=Image.open(src).convert('RGBA')
for i,s in enumerate(sizes):
    w,h,c,rs,pl,bpp,sz,off=struct.unpack('<BBBBHHII',b[6+16*i:22+16*i])
    if (w or 256)!=s or (h or 256)!=s:fails.append('entry dim %d'%s)
    if pl!=1 or bpp!=32 or c!=0 or rs!=0:fails.append('entry flags')
    data=b[off:off+sz]
    if len(data)!=sz or data[:8]!=b'\x89PNG\r\n\x1a\n':fails.append('png magic %d'%s);continue
    e=Image.open(io.BytesIO(data)).convert('RGBA')
    if e.size!=(s,s):fails.append('png size %d'%s);continue
    k=min(s/S.width,s/S.height);W=max(1,round(S.width*k));H=max(1,round(S.height*k))
    ref=Image.new('RGBA',(s,s),(0,0,0,0));ref.paste(S.resize((W,H),Image.LANCZOS),((s-W)//2,(s-H)//2))
    if S.size==(s,s) and (W,H)==(s,s):
        if ImageChops.difference(e,S).getbbox() is not None:fails.append('exact %d'%s)
    else:
        # alpha mask must match letterbox geometry; colour close
        a=e.getchannel('A');ra=ref.getchannel('A')
        bad=sum(1 for x,y in zip(a.getdata(),ra.getdata()) if abs(x-y)>128 and True)
        if bad>s*4:fails.append('alpha geometry %d (%d)'%(s,bad))
        m=ImageStat.Stat(ImageChops.difference(e.convert('RGB'),ref.convert('RGB')).crop((s//4,s//4,3*s//4,3*s//4)))
        if max(m.mean)>25:fails.append('colour %d %s'%(s,m.mean))
# whole file opens as a real icon in PIL
ic=Image.open(path);got=sorted(ic.info.get('sizes',[]))
if got!=sorted((s,s) for s in sizes):fails.append('PIL sizes %s'%got)
print(json.dumps(fails))
