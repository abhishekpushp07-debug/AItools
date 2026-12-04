import json,random,re
random.seed(35);ca=[]
KW=set("SELECT FROM WHERE AND OR GROUP BY ORDER HAVING LIMIT OFFSET JOIN INNER LEFT RIGHT FULL OUTER CROSS ON AS INSERT INTO VALUES UPDATE SET DELETE UNION ALL DISTINCT NOT NULL IN IS LIKE BETWEEN ASC DESC CREATE TABLE".split())
W='[A-Za-z_\u0080-\U0010FFFF][A-Za-z0-9_\u0080-\U0010FFFF]*'
TOK=re.compile(r"'(?:[^']|'')*'|\"(?:[^\"]|\"\")*\"|--[^\n]*|/\*.*?\*/|[ \t\r\n]+|"+W+r"|[0-9]+(?:\.[0-9]+)?|.",re.S)
def sql(s):
    if s.strip(' \t\r\n\f\v')=='' :return 'ERR'
    toks=[]
    for m in TOK.finditer(s):
        t=m.group(0)
        if re.fullmatch(r'[ \t\r\n]+',t):continue
        if t.startswith('--') or t.startswith('/*'):return 'ERR'
        if t in ("'",'"'):return 'ERR'
        toks.append(t)
    up=lambda t:t.upper() if re.match(r'[A-Za-z_]',t) else ''
    out='';prev='';pu='';first=True
    for i,t in enumerate(toks):
        u=up(t)
        if u and u in KW:t=u
        nu=up(toks[i+1]) if i+1<len(toks) else ''
        brk=''
        if u in('SELECT','FROM','WHERE','HAVING','LIMIT','UNION') or (u in('GROUP','ORDER') and nu=='BY'):brk='\n'
        elif u in('AND','OR'):brk='\n  '
        elif u in('INNER','LEFT','RIGHT','FULL','CROSS'):brk='\n'
        elif u=='JOIN' and pu not in('INNER','LEFT','RIGHT','FULL','CROSS','OUTER'):brk='\n'
        if first:out+=t
        elif brk:out+=brk+t
        else:
            sp=' '
            if t in(',',')',';','.') or prev in('(','.'):sp=''
            elif t=='(' and pu!='' and pu not in KW:sp=''
            out+=sp+t
        first=False;prev=t;pu=u
    return {'sql':out,'lines':out.count('\n')+1}
Q=["select id, name from users u left join orders o on o.uid = u.id where u.age > 18 and o.total >= 10 order by name limit 5;",
"SELECT count(*), max(price) FROM items GROUP BY cat HAVING count(*) > 1 ORDER BY 1 DESC",
"select 'it''s a  from  where' as s, \"My Col\" from t1 cross join t2",
"select a from x union select b from y",
"insert into t (a,b) values (1, 'x'), (2,'y');",
"update t set a = 1.5, b = null where id in (1,2,3) or name like '%x%'",
"select * from café where naïve = 3",
"select a from t -- comment","select /* c */ 1","select 'open","select \"open","  ","",
"select a.b, c . d from t full outer join u on t.id=u.id inner join w using (id)",
"delete from t where x between 1 and 2 and not y is null",
"create table t (id int, name text);","select a,b ,c from t where (a=1 or b=2) and c<>3","select 😀 from t"]
for q in Q:ca.append(['sql',{'text':q},sql(q)])
for _ in range(150):
    q=random.choice(Q[:3]+Q);q=re.sub(r' ',lambda m:random.choice([' ','  ','\n',' \t ']),q) if random.random()<.5 else q
    if random.random()<.3:q=q.swapcase()
    ca.append(['sql',{'text':q},sql(q)])
json.dump({'ca':ca},open('/tmp/pw/dev35-cases.json','w'));print(len(ca),sum(c[2]=='ERR' for c in ca))
