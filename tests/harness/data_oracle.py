import json,random,csv,io,math
from fractions import Fraction as F
from decimal import Decimal as D
random.seed(44)
cases=[]
def add(k,*a):cases.append([k]+list(a))
SP="abcXYZ é日本ñ0 \"'\\/\t\n&<>😀"
BMP="abcXYZ é日本ñ0 \"'\\/\t\n&<>"
def rstr(pool=SP,n=None):return ''.join(random.choice(pool) for _ in range(random.randint(0,6) if n is None else n))
def rkey(pool=BMP):return ''.join(random.choice(pool) for _ in range(random.randint(0,4)))
def rval(d=0,pool=SP,kp=BMP,digitkeys=True,letters_only=False):
    c=random.random()
    if d>=3 or c<0.5:
        t=random.randint(0,6)
        if t==0:return random.randint(-10**6,10**6)
        if t==1:return random.choice([0.5,1.0,-2.25,1e-05,1.5e+20,3.14159,100.0,0.001])
        if t==2:return random.choice([True,False,None])
        if t==3:return random.randint(0,99)
        return rstr(pool)
    if c<0.75:return [rval(d+1,pool,kp,digitkeys,letters_only) for _ in range(random.randint(0,4))]
    o={}
    for _ in range(random.randint(0,4)):
        k=rkey(kp) if not letters_only else random.choice(['a','b','item','x_y','Zed','k2','name','id'])
        if digitkeys and not letters_only and random.random()<.3:k=random.choice(['10','2','1','0','a1'])
        o[k]=rval(d+1,pool,kp,digitkeys,letters_only)
    return o
def src(o):
    return json.dumps(o,ensure_ascii=random.random()<.5,separators=random.choice([(',',':'),(', ',': ')]),indent=random.choice([None,None,1,3]))
def dump(o,ind=None,sk=False):return json.dumps(o,ensure_ascii=False,indent=ind,separators=(',',':') if ind is None else (',',': '),sort_keys=sk)
def flat(o,pre,out):
    items=o.items() if isinstance(o,dict) else enumerate(o)
    for k,v in items:
        p=str(k) if pre=='' else pre+'.'+str(k)
        if isinstance(v,(dict,list)) and len(v):flat(v,p,out)
        else:out[p]=v
IN={'2':2,'4':4,'tab':'\t'}
for _ in range(70):
    o=rval();s=src(o)
    add('jmin',s,{},dump(o))
    ik=random.choice(['2','4','tab']);add('jfmt',s,{'indent':ik},dump(o,IN[ik]))
    add('jfmt',s,{},dump(o,2))
    ik=random.choice(['2','4','tab']);add('jsort',s,{'indent':ik},dump(o,IN[ik],True))
    add('jvalid',s,{},'Valid JSON')
    m=random.choice(['del','trail','trunc','dupcomma','swap'])
    if len(s)>2:
        if m=='del':i=random.randrange(len(s));t=s[:i]+s[i+1:]
        elif m=='trail':t=s.rstrip()[:-1]+',' +s.rstrip()[-1] if s.rstrip()[-1] in ']}' else s+','
        elif m=='trunc':t=s[:random.randint(1,len(s)-1)]
        elif m=='dupcomma':t=s.replace(',',',,',1)
        else:i=random.randrange(len(s));t=s[:i]+random.choice('{}[]:,"x')+s[i+1:]
        try:json.loads(t);ok=True
        except Exception:ok=False
        add('jvalid',t,{},'Valid JSON' if ok else 'INVALID')
    t=rstr();add('jesc',t,{},json.dumps(t,ensure_ascii=False)[1:-1]);add('junesc',json.dumps(t,ensure_ascii=False)[1:-1],{},t)
    c=rval(letters_only=True,digitkeys=False)
    if isinstance(c,(dict,list)):
        f={};flat(c,'',f)
        if isinstance(c,list) and not c:f={}
        add('jflat',src(c),{},dump(f,2) if f else '{}')
        if isinstance(c,dict) and c:add('junflat',src(f),{},dump(c,2))
    # numbers raw
add('jfmt','{"b":1,"2":2,"1":3,"a":1.0,"c":1E5}',{},'{\n  "b": 1,\n  "2": 2,\n  "1": 3,\n  "a": 1.0,\n  "c": 1E5\n}')
add('jmin','{"n":12345678901234567890,"x":[ ]}',{},'{"n":12345678901234567890,"x":[]}')
for t in ['','{','[1,]','{"a":1,}','{a:1}',"{'a':1}",'[01]','nul','"abc','[1 2]','{"a" 1}','[\n"a\tb"]']:add('jmin',t,{},None);add('jfmt',t,{},None)
add('jflat','5',{},None);add('junflat','[1]',{},None);add('junflat','{"a":1,"a.b":2}',{},None);add('junflat','{"a.1":1}',{},None);add('junflat','{"a.0":1,"a.2":2}',{},None);add('junesc','a"b',{},None)
DLM={'comma':',','semicolon':';','tab':'\t','pipe':'|'}
CELL=['a','b c','x,y','q"r','','multi\nline','é日本',' pad ','1','2.5','O\'Brien','semi;colon','pi|pe','tab\tx','-3','007','1e3','😀']
def table(w,h,hdr=True):
    t=[]
    if hdr:t.append(random.sample(['id','name','city','age','x','y z','é','a"b','k,l','Q'],w))
    for _ in range(h):t.append([random.choice(CELL) for _ in range(w)])
    return t
def wr(rows,d,lt='\n'):
    b=io.StringIO();csv.writer(b,delimiter=d,lineterminator=lt).writerows(rows);return b.getvalue()
def rd(text,d):return [r for r in csv.reader(io.StringIO(text,newline=''),delimiter=d) if r!=[]]
def wr_out(rows,d):
    s=wr(rows,d);return s[:-1] if s.endswith('\n') else s
RAW=['a,b\n1,2\n\n3,4\n','a,b\r\n"x""y",2\r\n','a,b\n1','a,b\nab"c,d\n','a,b\n"q"x,z\n','a,b\r1,2\r3,4','\n\na,b\n1,2,3\n4\n',' a , b \n 1 ,"2"\n',',\n,\n']
for _ in range(60):
    w,h=random.randint(2,4),random.randint(0,5);d=random.choice(list(DLM));t=table(w,h);txt=wr(t,DLM[d],random.choice(['\n','\r\n']))
    if random.random()<.3:txt=txt.rstrip('\r\n')
    rows=rd(txt,DLM[d]);hdr=rows[0]
    add('csv2json',txt,{'delim':d},dump([{k:(r[i] if i<len(r) else '') for i,k in enumerate(hdr)} for r in rows[1:]],2))
    objs=[{k:random.choice([random.randint(0,99),'s,t','é',None,True,1.5,[1,'a'],{'z':1},'']) for k in random.sample(['id','name','city','n'],random.randint(1,4))} for _ in range(random.randint(1,4))]
    keys=[];[keys.append(k) for o in objs for k in o if k not in keys]
    if len(keys)>=2:
        def cell(v):
            if v is None:return ''
            if isinstance(v,str):return v
            if isinstance(v,bool):return 'true' if v else 'false'
            if isinstance(v,(int,float)):return json.dumps(v)
            return json.dumps(v,separators=(',',':'),ensure_ascii=False)
        d2=random.choice(list(DLM));add('json2csv',src(objs),{'delim':d2},wr_out([keys]+[[cell(o[k]) if k in o else '' for k in keys] for o in objs],DLM[d2]))
    d3,d4=random.choice(list(DLM)),random.choice(list(DLM));t3=table(w,h,True);txt3=wr(t3,DLM[d3])
    add('csvdelim',txt3,{'from':d3,'to':d4},wr_out(rd(txt3,DLM[d3]),DLM[d4]))
    add('tsv2csv',wr(t,'\t'),{},wr_out(rd(wr(t,'\t'),'\t'),','))
    add('csv2tsv',wr(t,','),{},wr_out(rd(wr(t,','),','),'\t'))
    tt=table(w,h);tt+= [random.choice(tt)] if len(tt)>1 else [];random.shuffle(tt[1:]) if False else None
    txt5=wr(tt,DLM[d]);rr=rd(txt5,DLM[d]);seen=[];[seen.append(r) for r in rr if r not in seen]
    add('csvdup',txt5,{'delim':d},wr_out(seen,DLM[d]))
    import re
    def ident(x):return x if re.fullmatch(r'[A-Za-z_][A-Za-z0-9_]*',x) else '"'+x.replace('"','""')+'"'
    tn=random.choice(['people','','my table','T1']);rows6=rd(wr(t,DLM[d]),DLM[d])
    if len(rows6)>=2:
        tb=ident(tn.strip() or 'my_table');h6=', '.join(ident(x) for x in rows6[0])
        def v(x):return 'NULL' if x=='' else x if re.fullmatch(r'-?\d+(\.\d+)?',x) else "'"+x.replace("'","''")+"'"
        add('csv2sql',wr(t,DLM[d]),{'delim':d,'table':tn},'\n'.join('INSERT INTO %s (%s) VALUES (%s);'%(tb,h6,', '.join(v(r[i]) if i<len(r) else 'NULL' for i in range(len(rows6[0])))) for r in rows6[1:]))
for t in RAW:
    rows=rd(t,',')
    if rows:
        hdr=rows[0]
        if len(set(hdr))==len(hdr):add('csv2json',t,{'delim':'comma'},dump([{k:(r[i] if i<len(r) else '') for i,k in enumerate(hdr)} for r in rows[1:]],2))
    add('csvdelim',t,{'from':'comma','to':'semicolon'},wr_out(rd(t,','),';')) if rows and all(len(r)>=2 for r in rows) else None
add('csv2json','x,y\n"unterminated',{},None);add('csv2json','',{},None);add('csv2sql','a,b',{},None);add('json2csv','5',{},None);add('json2csv','[1]',{},None);add('json2csv','[{}]',{},None)
def fm(x):return '%.12g'%x
calc=[]
def addc(k,v,e):calc.append([k,v,e])
for _ in range(80):
    n=random.randint(1,12);L=[random.choice([random.randint(-50,200),round(random.uniform(-20,100),1),random.randint(0,6)]) for _ in range(n)]
    s=random.choice([', ','\n',' ',';']).join(str(x) for x in L);Fs=[F(str(x)) for x in L];mean=sum(Fs)/n;ss=sum((x-mean)**2 for x in Fs);sl=sorted(Fs);h=n//2
    med=sl[h] if n%2 else (sl[h-1]+sl[h])/2
    from collections import Counter
    c=Counter(Fs);mx=max(c.values());modes='none' if mx==1 else ', '.join(fm(float(x)) for x in sorted(k for k,v in c.items() if v==mx))
    f=float;sq=lambda x:math.sqrt(x)
    addc('stats',{'list':s},{'count':n,'sum':f(sum(Fs)),'mean':f(mean),'median':f(med),'mode':modes,'min':f(sl[0]),'max':f(sl[-1]),'range':f(sl[-1]-sl[0]),'varp':f(ss/n),'sdp':sq(f(ss/n)),'vars':f(ss/(n-1)) if n>1 else None,'sds':sq(f(ss/(n-1))) if n>1 else None})
    addc('sd',{'list':s},{'count':n,'mean':f(mean),'varp':f(ss/n),'sdp':sq(f(ss/n)),'vars':f(ss/(n-1)) if n>1 else None,'sds':sq(f(ss/(n-1))) if n>1 else None})
    p=random.choice([0,100,50,25,90,random.randint(0,100),round(random.uniform(0,100),1)]);rank=F(n-1)*F(str(p))/100;lo=math.floor(rank);hi=math.ceil(rank)
    addc('pct',{'list':s,'p':str(p)},{'value':f(sl[lo]+(sl[hi]-sl[lo])*(rank-lo)),'rank':f(rank+1)})
    A=lambda:str(round(random.uniform(0,5000),2))
    cst,rev=A(),A();c_,r_=F(cst),F(rev);p_=r_-c_
    addc('margin',{'cost':cst,'rev':rev},{'profit':f(p_),'margin':f(p_/r_*100) if r_ else None,'markup':f(p_/c_*100) if c_ else None})
    mk=str(round(random.uniform(0,300),1));pr=c_*(1+F(mk)/100)
    addc('markup',{'cost':cst,'pct':mk},{'price':f(pr),'profit':f(pr-c_),'margin':f((pr-c_)/pr*100) if pr else None})
    fx=str(random.randint(0,100000));pr2=str(random.randint(10,500));vc=str(random.randint(0,600));cm=F(pr2)-F(vc)
    if cm>0:
        u=math.ceil(F(fx)/cm);addc('breakeven',{'fixed':fx,'price':pr2,'vc':vc},{'units':u,'revenue':f(u*F(pr2)),'cm':f(cm)})
    else:addc('breakeven',{'fixed':fx,'price':pr2,'vc':vc},'ERR')
    sa,rt=A(),str(round(random.uniform(0,30),2));cm_=F(sa)*F(rt)/100
    addc('commission',{'sales':sa,'rate':rt},{'commission':f(cm_),'net':f(F(sa)-cm_)})
    sp=A()
    if F(sp)>0:addc('roas',{'rev':rev,'spend':sp},{'roas':f(F(rev)/F(sp)),'roi':f((F(rev)-F(sp))/F(sp)*100)})
    cv,vs=str(random.randint(0,500)),str(random.randint(1,50000))
    addc('convrate',{'conv':cv,'visitors':vs},{'rate':f(F(cv)/F(vs)*100),'per':f(F(vs)/F(cv)) if int(cv) else None})
    addc('ctr',{'clicks':cv,'impr':vs},{'ctr':f(F(cv)/F(vs)*100)})
    addc('cpm',{'cost':cst,'impr':vs},{'cpm':f(F(cst)/F(vs)*1000)})
    if int(cv):addc('cpc',{'cost':cst,'clicks':cv},{'cpc':f(F(cst)/F(cv))})
    un,pc,ds=str(random.randint(0,1000)),A(),str(round(random.uniform(0,50),1));g=F(un)*F(pc)
    addc('revenue',{'units':un,'price':pc,'disc':ds},{'gross':f(g),'disc':f(g*F(ds)/100),'revenue':f(g-g*F(ds)/100)})
    am,vr=A(),random.choice(['5','12','18','20','7.5'])
    addc('vat',{'amount':am,'rate':vr,'mode':'add'},{'net':f(F(am)),'vat':f(F(am)*F(vr)/100),'gross':f(F(am)+F(am)*F(vr)/100)})
    net=F(am)/(1+F(vr)/100);addc('vat',{'amount':am,'rate':vr,'mode':'remove'},{'net':f(net),'vat':f(F(am)-net),'gross':f(F(am))})
for k,v in [('stats',{'list':''}),('stats',{'list':'1, x'}),('pct',{'list':'1,2','p':'101'}),('margin',{'cost':'','rev':'1'}),('breakeven',{'fixed':'1','price':'5','vc':'5'}),('roas',{'rev':'1','spend':'0'}),('convrate',{'conv':'1','visitors':'0'}),('ctr',{'clicks':'1','impr':'0'}),('cpm',{'cost':'1','impr':'0'}),('cpc',{'cost':'1','clicks':'0'}),('vat',{'amount':'x','rate':'1','mode':'add'})]:addc(k,v,'ERR')
json.dump({'tx':cases,'ca':calc},open('/tmp/pw/data-cases.json','w'),ensure_ascii=False)
print(len(cases),len(calc))
