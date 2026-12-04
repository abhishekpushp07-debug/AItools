import json,random,re,csv,io
import xml.etree.ElementTree as ET
random.seed(88);ca=[]
def add(k,v,e):ca.append([k,v,e])
# ---- sql
def parse(t):
    t=t.replace('\r\n','\n').replace('\r','\n')
    try:rows=[r for r in csv.reader(io.StringIO(t,newline=''),strict=True) if r!=[]]
    except csv.Error:return None
    return rows
def sql(t,tb,d,batch,nulls):
    rows=parse(t)
    if rows is None or len(rows)<2:return 'ERR'
    tb=tb.strip()
    if not tb or d not in('standard','mysql','postgres'):return 'ERR'
    hd=[x.strip() for x in rows[0]]
    if '' in hd or len(set(hd))!=len(hd):return 'ERR'
    if any(len(r)!=len(hd) for r in rows[1:]):return 'ERR'
    q=(lambda x:'`'+x.replace('`','``')+'`') if d=='mysql' else (lambda x:'"'+x.replace('"','""')+'"')
    def lit(v):
        if v=='' and nulls=='yes':return 'NULL'
        if re.fullmatch(r'-?(0|[1-9][0-9]*)(\.[0-9]+)?',v):return v
        if d=='mysql':v=v.replace('\\','\\\\')
        return "'"+v.replace("'","''")+"'"
    head='INSERT INTO %s (%s) VALUES'%(q(tb),', '.join(q(x) for x in hd))
    vals=['('+', '.join(lit(x) for x in r)+')' for r in rows[1:]]
    out=head+'\n  '+',\n  '.join(vals)+';' if batch=='single' else '\n'.join(head+' '+x+';' for x in vals)
    return {'sql':out,'rows':len(vals)}
csvs=['id,name,note\n1,Ada,"likes, commas"\n2,O\'Neil,\n','a,b\n1,2','a,b\r\n1,2\r\n3,4\r\n','a\n"x ""q"" y"\n"multi\nline"\n','a,b\n\n1,2\n\n','a,a\n1,2',' a , b \n1,2',',b\n1,2','a,b\n1','a,b\n1,2,3','a,b\n"1,2','a,b\n"1"x,2','a,b\n007,1.50\n-0,-1.\n1e5,.5\n0.5,-0.0','path\nC:\\dir\\f,\n','a','a,b','','x,y\n"",""\n,\n','n\n0\n00\n-7\n12345678901234567890\n3.14\n3.\n','name\n\u00e9\u4e2d\U0001F600\n`tick`\n"dq"\n']
for c in csvs:
    for tb in['people','my "tab`le"',' t ']:
        for d in['standard','mysql','postgres']:
            add('sqlins',{'csv':c,'table':tb,'dialect':d,'batch':random.choice(['single','each']),'nulls':random.choice(['yes','no'])},sql(c,tb,d,*[None,None][:0]) if False else None)
ca=[]
for c in csvs:
    for tb in['people','my "tab`le"',' t ']:
        for d in['standard','mysql','postgres']:
            for b in['single','each']:
                n=random.choice(['yes','no']);add('sqlins',{'csv':c,'table':tb,'dialect':d,'batch':b,'nulls':n},sql(c,tb,d,b,n))
add('sqlins',{'csv':'a\n1','table':'','dialect':'standard','batch':'single','nulls':'yes'},'ERR')
add('sqlins',{'csv':'a\n1','table':'t','dialect':'oracle','batch':'single','nulls':'yes'},'ERR')
# ---- json schema (independent: schemas as python dicts, canonical merging)
def typ(v):
    if v is None:return 'null'
    if isinstance(v,bool):return 'boolean'
    if isinstance(v,str):return 'string'
    if isinstance(v,(int,float)):return 'integer' if float(v).is_integer() else 'number'
    return 'array' if isinstance(v,list) else 'object'
def merge(items):
    # items: list of (kind,payload) members; returns merged list
    out=[];ob=None;ar=None
    for k,p in items:
        if k=='object':
            if ob is None:ob=['object',[]];out.append(ob)
            ob[1].append(p)
        elif k=='array':
            if ar is None:ar=['array',[]];out.append(ar)
            ar[1].append(p)
        elif all(o[0]!=k for o in out):out.append([k,None])
    res=[]
    for k,p in out:
        if k=='object':
            keys=[];
            for o in p:
                for kk in o[0]:
                    if kk not in keys:keys.append(kk)
            props={kk:merge([m for o in p if kk in o[0] for m in o[0][kk]]) for kk in keys}
            req=[kk for kk in keys if all(kk in o[1] for o in p)]
            res.append(('object',(props,req)))
        elif k=='array':
            res.append(('array',merge([m for it in p for m in it])))
        else:res.append((k,None))
    if any(k=='number' for k,_ in res):res=[r for r in res if r[0]!='integer']
    return res
def infer(v):
    t=typ(v)
    if t=='object':return ('object',({k:infer_set(x) for k,x in v.items()},list(v.keys())))
    if t=='array':return ('array',merge([m for x in v for m in infer_set(x)]))
    return (t,None)
def infer_set(v):
    return [infer(v)]
def render(s,ind,req):
    if not s:return '{}'
    if len(s)==1:return rn(s[0],ind,req)
    return '{\n'+' '*(ind+2)+'"anyOf": [\n'+',\n'.join(' '*(ind+4)+rn(x,ind+4,req) for x in s)+'\n'+' '*(ind+2)+']\n'+' '*ind+'}'
def rn(n,ind,req):
    k,p=n;pad=' '*(ind+2)
    if k=='array':return '{\n'+pad+'"type": "array",\n'+pad+'"items": '+render(p,ind+2,req)+'\n'+' '*ind+'}'
    if k!='object':return '{\n'+pad+'"type": "%s"\n'%k+' '*ind+'}'
    props,rq=p;keys=sorted(props)
    s='{\n'+pad+'"type": "object",\n'+pad+'"properties": '
    s+='{}' if not keys else '{\n'+',\n'.join(' '*(ind+4)+json.dumps(x,ensure_ascii=False)+': '+render(props[x],ind+4,req) for x in keys)+'\n'+pad+'}'
    rq=sorted(rq)
    if req=='yes' and rq:s+=',\n'+pad+'"required": [\n'+',\n'.join(' '*(ind+4)+json.dumps(x,ensure_ascii=False) for x in rq)+'\n'+pad+']'
    return s+'\n'+' '*ind+'}'
def jschema(t,req):
    if not t.strip():return 'ERR'
    try:j=json.loads(t)
    except Exception:return 'ERR'
    s=merge(infer_set(j));body=render(s,0,req if req=='no' else 'yes').split('\n')
    body.insert(1,'  "$schema": "http://json-schema.org/draft-07/schema#",')
    return {'schema':'\n'.join(body)}
js=['{"id":1,"name":"Ada","tags":["a","b"],"address":{"city":"X","zip":null}}','[]','{}','[1,2,3]','[1,2.5]','[1,"a",null,true]','[{"a":1},{"a":2,"b":"x"},{"b":null}]','[[1],[2,"x"],[]]','{"k":[{"a":[1]},{"a":["s"],"c":{}}]}','"str"','1','null','true','1.5','{"b":1,"a":2,"10":3,"2":4}','[{"x":1},{"x":1.5},{"x":"s"}]','{"a":[[],[[]]]}','{"\u00e9":1,"z\u00e9":[{"q":false}]}','[{"a":{"b":1}},{"a":{"c":2}}]','[{"a":1},null]','[1.0,2]','{"a":1','','  ','[true,false,1,"x",null,{"a":1},[1]]','{"a":{"b":{"c":{"d":[{"e":1},{"e":null}]}}}}']
for j in js:
    for r in['yes','no']:add('jschema',{'json':j,'req':r},jschema(j,r))
# ---- xml
def xmlv(t):
    if not t.strip():return 'ERR'
    try:r=ET.fromstring(t)
    except ET.ParseError:return {'valid':'no'}
    def dep(e):return 1+max([dep(c) for c in e],default=0)
    return {'valid':'yes','root':r.tag,'elements':sum(1 for _ in r.iter()),'depth':dep(r),'problem':None}
xs=['<a/>','<a></a>','<a><b/><b><c/></b></a>','<?xml version="1.0"?>\n<root>\n  <item id="1">A</item>\n  <item id="2"/>\n</root>','<a>','<a></b>','<a><b></a></b>','<a x="1" x="2"/>','<a x=1/>','<a/><b/>','text','<a>&amp;&lt;</a>','<a>&bogus;</a>','<a><![CDATA[<x>]]></a>','<a><!-- c --></a>','<a>\u00e9\u4e2d</a>','<a b="\u00e9"/>','<a><b><c><d><e/></d></c></b></a>','<1a/>','<a b="x"c="y"/>','<a>< b/></a>','<a><b/>\n</a>\n','<a>x</a>trailing','<a-b_c.d/>','<a>]]></a>','<a>a & b</a>','<a b="<"/>']
for x in xs:add('xmlv',{'xml':x},xmlv(x))
add('xmlv',{'xml':''},'ERR')
json.dump({'tx':[],'ca':ca},open('/tmp/pw/dev8-cases.json','w'),ensure_ascii=False)
from collections import Counter
print(len(ca),Counter((c[0],c[2]=='ERR') for c in ca))
