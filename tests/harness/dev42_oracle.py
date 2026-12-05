import json,random,re
random.seed(42)
def wrap(t,mx):
    ws=[x for x in re.split(r'[ \t\r\n]+',t.upper()) if x!='']
    out=[];cur=''
    for wd in ws:
        while len(wd)>mx:
            if cur!='':out.append(cur);cur=''
            out.append(wd[:mx]);wd=wd[mx:]
        if wd=='':continue
        if cur=='':cur=wd
        elif len(cur)+1+len(wd)<=mx:cur+=' '+wd
        else:out.append(cur);cur=wd
    if cur!='':out.append(cur)
    return out
def layout(w,h,top,bottom):
    w=int(w//1);h=int(h//1)
    if not(16<=w<=8192 and 16<=h<=8192):return 'ERR'
    font=max(12,w//10);mx=max(1,w*10//(font*6));lh=font*11//10
    t=wrap(top,mx);b=wrap(bottom,mx)
    return {'font':font,'max':mx,'top':[{'s':s,'y':font+8+i*lh} for i,s in enumerate(t)],'bottom':[{'s':s,'y':h-8-(len(b)-1-i)*lh} for i,s in enumerate(b)]}
W=['hello world','one two three four five six seven eight nine ten','SUPERCALIFRAGILISTICEXPIALIDOCIOUS','a','','   ','when you   realize\tit is\nfriday','x'*50+' y','é ü ß','日本語 テスト 😀 ok','top text here','tiny']
L=[]
for _ in range(200):
    L.append([random.choice([16,17,50,100,200,640,1000,8192,333.7,200,640,8193,15]),random.choice([16,50,120,480,8192,120,480,50,8193,15]),random.choice(W),random.choice(W),None])
for c in L:c[4]=layout(*c[:4])
json.dump({'L':L},open('/tmp/pw/dev42-cases.json','w'));print(len(L),sum(c[4]=='ERR' for c in L))
