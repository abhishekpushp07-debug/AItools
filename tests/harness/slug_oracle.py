import json,random,unicodedata,re
random.seed(33)
M={'ß':'ss','æ':'ae','Æ':'AE','œ':'oe','Œ':'OE','ø':'o','Ø':'O','đ':'d','Đ':'D','ł':'l','Ł':'L','þ':'th','Þ':'TH','ð':'d','Ð':'D'}
def slug(s,sep,lower,mx):
    s=unicodedata.normalize('NFKD',s)
    s=''.join(c for c in s if unicodedata.category(c)!='Mn')
    s=''.join(M.get(c,c) for c in s)
    if lower:s=s.lower()
    out=[];run=False
    for c in s:
        if c.isascii() and c.isalnum():
            if run and out:out.append(sep)   # run separator only between kept chars
            out.append(c);run=False
        else:run=True
    r=''.join(out)
    if mx>0 and len(r)>mx:
        r=r[:mx]
        while r.endswith(sep):r=r[:-len(sep)]
    return r
alpha=list('abcXYZ019 ')+list(' -_.,!?\'"&/')+list('éèêëàâäçñüöÅåÉÇ')+list('ßæÆœøØđłÞð')+['ﬁ','Ａ','ｚ','１','日本','😀','İ','ǅ','²','™','…','\t','\u00a0']
cases=[]
for _ in range(600):
    s=''.join(random.choice(alpha) for _ in range(random.randint(0,40)))
    sep=random.choice('-_.');lc=random.random()<.7;mx=random.choice([0,0,5,10,1,20])
    cases.append([s,sep,lc,mx,slug(s,sep,lc,mx)])
fixed=['Hello, World! Café & Crème','  --Already-slugged--  ','Straße Œuvre Łódź Ørsted','ﬁne Ａ１ ™','日本語 only','','---','a','Ünïcödé 😀 test']
for s in fixed:
    for sep in '-_.':cases.append([s,sep,True,0,slug(s,sep,True,0)]);cases.append([s,sep,False,7,slug(s,sep,False,7)])
json.dump(cases,open('slug-cases.json','w'),ensure_ascii=False);print(len(cases))
