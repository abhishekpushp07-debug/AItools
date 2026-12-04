import json,random,unicodedata
random.seed(44)
def isw(c):return unicodedata.category(c)[0] in 'LNM'
def words(s):
    out=[];i=0;n=len(s)
    while i<n:
        if isw(s[i]):
            j=i+1
            while j<n:
                if isw(s[j]):j+=1
                elif s[j] in "'\u2019" and j+1<n and isw(s[j+1]):j+=2
                else:break
            out.append(s[i:j]);i=j
        else:i+=1
    return out
def count(t,lower,mn):
    c={};total=0
    for w in words(t):
        if lower:w=w.lower()
        if len(w)<mn:continue
        total+=1;c[w]=c.get(w,0)+1
    rows=sorted(c.items(),key=lambda kv:(-kv[1],kv[0]))
    return total,len(rows),rows
vocab=['the','The','THE','cat','Cat','don\'t','Don\u2019t','café','Café','naïve','straße','日本語','हिन्दी','العربية','x','a1','42','3.14','über','l\'été','rock\'n\'roll','ABC']
seps=[' ',', ','. ','\n','\t','--','!','?',' (',') ','"',"'",'_','/']
cases=[]
for _ in range(300):
    t=''.join(random.choice(vocab)+random.choice(seps) for _ in range(random.randint(0,60)))
    lc=random.random()<.6;mn=random.choice([1,1,2,3,5]);top=random.choice([0,5,50])
    tot,u,rows=count(t,lc,mn);rows=rows[:top] if top>0 else rows
    cases.append([t,lc,mn,top,tot,u,rows])
fixed=["It's a dog's life, isn't it?","'quoted' words 'here' ''x''","A a A b B","","!!!","  ","one"]
for t in fixed:
    for lc in (True,False):
        tot,u,rows=count(t,lc,1);cases.append([t,lc,1,0,tot,u,rows])
json.dump(cases,open('wf-cases.json','w'),ensure_ascii=False);print(len(cases))
