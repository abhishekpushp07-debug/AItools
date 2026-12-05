import json,random,re,yaml
random.seed(45)

def canon(v):
    if isinstance(v,dict): return {k:canon(v[k]) for k in sorted(v,key=str)}
    if isinstance(v,list): return [canon(x) for x in v]
    if isinstance(v,bool): return v
    if isinstance(v,float) and v.is_integer(): return int(v)
    return v
def cjson(v): return json.dumps(canon(v),ensure_ascii=False,separators=(',',':'),sort_keys=True)

# Independent emitter mirror (same spec, separate implementation)
BOOLISH=re.compile(r'^(yes|Yes|YES|no|No|NO|true|True|TRUE|false|False|FALSE|on|On|ON|off|Off|OFF|null|Null|NULL|~)$')
def plain_ok(s):
    if not s: return False
    if s!=s.strip(): return False
    if BOOLISH.match(s): return False
    if re.match(r'^[-+]?(0|[1-9][0-9]*)$',s): return False
    if re.match(r'^[-+]?(\.[0-9]+|[0-9]+\.[0-9]*)([eE][-+]?[0-9]+)?$',s): return False
    if re.match(r'^[-+]?[0-9]+[eE][-+]?[0-9]+$',s): return False
    if s[0] in '-?:,[]{}#&*!|>\'"%@`': return False
    if '\n' in s or '\t' in s: return False
    if ': ' in s or ' #' in s: return False
    if s.endswith(':'): return False
    if re.search(r'[\x00-\x08\x0b-\x1f]',s): return False
    return True
def str_out(s): return s if plain_ok(s) else json.dumps(s,ensure_ascii=False)
def inlineable(v):
    if isinstance(v,(dict,list)): return len(v)==0
    return True
def inline_out(v):
    if isinstance(v,list): return '[]'
    if isinstance(v,dict): return '{}'
    if v is None: return 'null'
    if v is True: return 'true'
    if v is False: return 'false'
    if isinstance(v,float): return str(int(v)) if v.is_integer() else repr(v)
    if isinstance(v,int): return str(v)
    return str_out(v)
def emit(v):
    if inlineable(v): return [inline_out(v)]
    if isinstance(v,list):
        out=[]
        for it in v:
            if inlineable(it): out.append('- '+inline_out(it))
            else:
                sub=emit(it); out.append('- '+sub[0]); out+=['  '+l for l in sub[1:]]
        return out
    out=[]
    for k in v:
        val=v[k]
        if inlineable(val): out.append(str_out(k)+': '+inline_out(val))
        else:
            out.append(str_out(k)+':'); out+=['  '+l for l in emit(val)]
    return out
def pdump(v): return '\n'.join(emit(v))+'\n'

WORDS=['alpha','beta','gamma','delta','server','config','item','value','name','id']
STRS=['hello','hello world','yes','no','on','off','null','~','true','123','1.5','caf\u00e9','\u0930\u093e\u092e',"it's",'say "hi"','a: b','x # y','- dash','trail ',' lead','','line\nbreak','tab\there','under_score','dot.name']
KEYS=['name','id','a','my key','caf\u00e9','x1','nested','key_two']
FLOATS=[0.5,1.5,-2.75,3.25,100.5,0.25]
def rscalar():
    r=random.random()
    if r<0.3: return random.randint(-1000,1000)
    if r<0.45: return random.choice(FLOATS)
    if r<0.55: return random.choice([True,False])
    if r<0.62: return None
    return random.choice(STRS)
def rstruct(d):
    r=random.random()
    if d<=0 or r<0.3: return rscalar()
    if r<0.65: return {random.choice(KEYS)+str(random.randint(0,3)): rstruct(d-1) for _ in range(random.randint(1,4))}
    return [rstruct(d-1) for _ in range(random.randint(1,4))]

cases=[]
seen=set()
while len(cases)<110:
    v=rstruct(3)
    yin=yaml.dump(v,allow_unicode=True,width=10**9,default_flow_style=False,sort_keys=True)
    if yin in seen: continue
    seen.add(yin)
    loaded=yaml.safe_load(yin)
    assert canon(loaded)==canon(v)
    exp=cjson(v)
    pd=pdump(loaded)
    assert canon(yaml.safe_load(pd))==canon(v), pd
    cases.append({'in':yin,'exp':exp,'dump':pd})

# hand-written realistic docs
HAND=["""name: deploy
trigger: push
jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: checkout
      - run: make test
""","""server:
  host: example.com
  port: 8080
  tls: true
tags:
  - web
  - api
""","""version: 3
services:
  app:
    image: myapp:1.2
    ports:
      - 8080
    env:
      debug: false
      replicas: 3
"""]
for yin in HAND:
    v=yaml.safe_load(yin)
    cases.append({'in':yin,'exp':cjson(v),'dump':pdump(v)})

# error candidates: keep only those PyYAML also rejects
ERRC=['a:\n\tb: 1','"unclosed',"'unclosed",'a: 1\n  b: 2','a: [1, 2','{',': bad','a: 1\nb: 2\nc','---','- a\n b: 1','a: "x" y','a: b: c','  - a\n- b','a: |\n  x','key:\n  - a\n - b','a: &anchor 1','%YAML 1.2','x: {a: 1}','- [1,2]','a: 1\n- b','k:\n v: 1\n  w: 2','\ta: 1','a: 1 # ok\nb: [','yes: maybe\n no: n','foo\nbar','a: 1\n\n  b: 2','a:\n b: 1\n  c: 2','- a\n- b\nc: 1','a: *ref','x: >\n  y','{a: 1}','a: !tag 1','a: `x`','"a" : 1\n b: 2','a: 1\na: ','- ','- \n- ']
errs=[]
for e in ERRC:
    try:
        yaml.safe_load(e)
    except Exception:
        errs.append(e)
while len(errs)>40: errs.pop()
ui=[{'in':cases[0]['in'],'fmt':cases[0]['dump'],'jcanon':cases[0]['exp']},{'in':cases[1]['in'],'fmt':cases[1]['dump'],'jcanon':cases[1]['exp']}]
json.dump({'cases':cases,'errs':errs,'ui':ui},open('/tmp/pw/dev45-cases.json','w'),ensure_ascii=False)
print('cases',len(cases),'errs',len(errs),'errpct',round(100*len(errs)/(len(cases)+len(errs))))
