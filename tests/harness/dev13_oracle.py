import json,random,datetime,io,csv
D=json.load(open('mock_data.json'))
M=0xFFFFFFFF
def mb(a):
    st=[a&M]
    def f():
        a=(st[0]+0x6D2B79F5)&M;st[0]=a
        t=((a^(a>>15))*(1|a))&M
        t=((t+(((t^(t>>7))*(61|t))&M))&M)^t
        return ((t^(t>>14))&M)/4294967296
    return f
KN="id first last name email age city date bool uuid price".split()
def gen(seed,n,fs,fmt):
    r=mb(seed)
    ri=lambda a,b:a+int(r()*(b-a+1))
    pick=lambda L:L[ri(0,len(L)-1)]
    rows=[]
    for i in range(n):
        o={}
        for f in fs:
            if f=='id':o[f]=i+1
            elif f=='first':o[f]=pick(D['first'])
            elif f=='last':o[f]=pick(D['last'])
            elif f=='name':
                a=pick(D['first']);o[f]=a+' '+pick(D['last'])
            elif f=='email':
                a=pick(D['first']).lower();b=pick(D['last']).lower();c=ri(1,99);o[f]=f"{a}.{b}{c}@{pick(D['dom'])}"
            elif f=='age':o[f]=ri(18,80)
            elif f=='city':o[f]=pick(D['city'])
            elif f=='date':o[f]=(datetime.date(2020,1,1)+datetime.timedelta(days=ri(0,2556))).isoformat()
            elif f=='bool':o[f]=r()<0.5
            elif f=='uuid':
                s=''
                for k in range(32):
                    d=ri(0,15)
                    if k==12:d=4
                    if k==16:d=(d&3)|8
                    s+='0123456789abcdef'[d]
                o[f]=f"{s[:8]}-{s[8:12]}-{s[12:16]}-{s[16:20]}-{s[20:]}"
            elif f=='price':
                c=ri(100,99999);o[f]=f"{c//100}.{c%100:02d}"
    # note: duplicate fields overwrite in dict; JS same
        rows.append(o)
    if fmt=='json':return json.dumps(rows,indent=2,ensure_ascii=False)
    if fmt=='ndjson':return '\n'.join(json.dumps(o,separators=(',',':'),ensure_ascii=False) for o in rows)
    def q(x):
        s=str(x).lower() if isinstance(x,bool) else str(x)
        return '"'+s.replace('"','""')+'"' if any(c in s for c in '",\n\r') else s
    keys=list(dict.fromkeys(fs))
    return '\n'.join([','.join(fs)]+[','.join(q(o[k]) for k in fs) for o in rows])
random.seed(13);ca=[]
sets=[['id','name','email','age','city','date','bool','uuid','price'],['id'],['uuid','price'],['city','bool','date'],['first','last','name','email'],['age','age']]
kinds=[('mockcsv','csv'),('mockjson','json'),('mockdata','csv'),('mockdata','json'),('mockdata','ndjson')]
for _ in range(40):
    seed=random.choice([0,1,42,12345,4294967295,random.randint(0,M)]);n=random.choice([1,2,5,10,50,random.randint(1,200)])
    fs=random.choice(sets)
    for k,f in kinds:
        v={'seed':str(seed),'rows':str(n),'fields':','.join(fs)}
        if k=='mockdata':v['format']=f
        ca.append([k,v,{'out':gen(seed,n,fs,f),'count':n,'fields':len(fs)}])
# whitespace/case in fields
ca.append(['mockcsv',{'seed':' 7 ','rows':' 3 ','fields':' ID , Name ,, EMAIL '},{'out':gen(7,3,['id','name','email'],'csv'),'count':3,'fields':3}])
for seed,rows,fl,fm in [('-1','3','id','csv'),('4294967296','3','id','csv'),('1.5','3','id','csv'),('x','3','id','csv'),('','3','id','csv'),('1','0','id','csv'),('1','1001','id','csv'),('1','','id','csv'),('1','a','id','csv'),('1','3','','csv'),('1','3',' , ','csv'),('1','3','id,nope','csv'),('1','3','id,id,id,id,id,id,id,id,id,id,id,id,id','csv')]:
    ca.append(['mockcsv',{'seed':seed,'rows':rows,'fields':fl},'ERR'])
ca.append(['mockdata',{'seed':'1','rows':'3','fields':'id','format':'xml'},'ERR'])
json.dump({'tx':[],'ca':ca},open('dev13-cases.json','w'));print(len(ca))
