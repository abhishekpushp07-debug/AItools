import json,random
import xml.etree.ElementTree as ET
random.seed(31415)

D=json.load(open('/tmp/pw/dev9-cases.json'))
ca=D['ca']
def add(k,v,e): ca.append([k,v,e])

# ---------- xmlfmt oracle (independent ElementTree-based implementation) ----------
XWS=lambda s: all(c in ' \t\r\n' for c in s)
def xtrim(s): return s.strip(' \t\r\n')
def escT(s): return s.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
def escA(s): return s.replace('&','&amp;').replace('<','&lt;').replace('"','&quot;')
def ser(el,d,unit,out):
    pad=unit*d
    tag='<'+el.tag
    for k,v in el.attrib.items(): tag+=' '+k+'="'+escA(v)+'"'
    items=[];buf=el.text
    for ch in el:
        if buf is not None: items.append(buf);buf=None
        items.append(ch);buf=ch.tail
    if buf is not None: items.append(buf)
    parts=[x for x in items if not (isinstance(x,str) and XWS(x))]
    if not parts: out.append(pad+tag+'/>');return
    if len(parts)==1 and isinstance(parts[0],str):
        out.append(pad+tag+'>'+escT(xtrim(parts[0]))+'</'+el.tag+'>');return
    out.append(pad+tag+'>')
    for x in parts:
        if isinstance(x,str): out.append(pad+unit+escT(xtrim(x)))
        else: ser(x,d+1,unit,out)
    out.append(pad+'</'+el.tag+'>')
def xml_oracle(v):
    t=v['xml']
    if not t.strip(): return 'ERR'
    try: root=ET.fromstring(t)
    except Exception: return 'ERR'
    unit={'tab':'\t','4':'    ','2':'  '}.get(v['indent'])
    if unit is None: return 'ERR'
    out=[]
    if v.get('decl')=='yes': out.append('<?xml version="1.0" encoding="UTF-8"?>')
    ser(root,0,unit,out)
    return {'xml':'\n'.join(out),'lines':len(out)}

# ---------- cssfmt oracle (separate Python implementation of the spec) ----------
def stripC(s):
    o=[];i=0;n=len(s);q=None
    while i<n:
        c=s[i]
        if q:
            o.append(c)
            if c=='\\' and i+1<n: o.append(s[i+1]);i+=2;continue
            if c==q: q=None
            i+=1;continue
        if c=='"' or c=="'": q=c;o.append(c);i+=1;continue
        if c=='/' and i+1<n and s[i+1]=='*':
            j=s.find('*/',i+2)
            if j<0: return None
            o.append(' ');i=j+2;continue
        o.append(c);i+=1
    return None if q else ''.join(o)
CW=' \t\r\n\f'
def cclean(seg,mn):
    o=[];ins=None;pd=0;sp=False;ns=False
    for c in seg:
        if ins:
            o.append(c)
            if c=='\\': pass
            elif c==ins: ins=None
            continue
    # placeholder (rewritten below with index loop)
    return None
def cclean(seg,mn):
    o=[];ins=None;pd=0;sp=False;ns=False;i=0;L=len(seg)
    while i<L:
        c=seg[i]
        if ins:
            o.append(c)
            if c=='\\' and i+1<L: o.append(seg[i+1]);i+=2;continue
            if c==ins: ins=None
            i+=1;continue
        if c in CW: sp=True;i+=1;continue
        if sp and o and not ns: o.append(' ')
        sp=False;ns=False
        if c=='"' or c=="'": ins=c;o.append(c)
        elif c=='(': pd+=1;o.append(c)
        elif c==')':
            if pd>0: pd-=1
            o.append(c)
        elif c==',' and pd==0:
            o.append(',' if mn else ', ');ns=True
        else: o.append(c)
        i+=1
    return ''.join(o).rstrip(' ')
def ccolon(s):
    ins=None;pd=0;i=0;L=len(s)
    while i<L:
        c=s[i]
        if ins:
            if c=='\\': i+=2;continue
            if c==ins: ins=None
            i+=1;continue
        if c=='"' or c=="'": ins=c
        elif c=='(': pd+=1
        elif c==')':
            if pd>0: pd-=1
        elif c==':' and pd==0: return i
        i+=1
    return -1
def cdecl(seg,mn):
    c=cclean(seg,mn)
    if c=='' or c[0]=='@': return c
    k=ccolon(c)
    if k<0: return c
    return c[:k].rstrip(' ')+(':' if mn else ': ')+c[k+1:].lstrip(' ')
def cssfmt_o(src,mn,unit):
    s=stripC(src)
    if s is None: return None
    depth=0;pd=0;ins=None;buf='';out=[];mo='';i=0;L=len(s)
    while i<L:
        c=s[i]
        if ins:
            buf+=c
            if c=='\\' and i+1<L: buf+=s[i+1];i+=2;continue
            if c==ins: ins=None
            i+=1;continue
        if c=='"' or c=="'": ins=c;buf+=c;i+=1;continue
        if c=='(': pd+=1;buf+=c;i+=1;continue
        if c==')':
            if pd>0: pd-=1
            buf+=c;i+=1;continue
        if pd>0: buf+=c;i+=1;continue
        if c=='{':
            t=cclean(buf,mn)
            if mn: mo+=t+'{'
            else: out.append(unit*depth+t+' {')
            depth+=1;buf=''
        elif c==';':
            t=cdecl(buf,mn)
            if t!='':
                if mn: mo+=t+';'
                else: out.append(unit*depth+t+';')
            buf=''
        elif c=='}':
            t=cdecl(buf,mn)
            if depth==0: return None
            if t!='':
                if mn: mo+=t
                else: out.append(unit*depth+t+';')
            if mn:
                if t=='' and mo.endswith(';'): mo=mo[:-1]
                mo+='}'
            depth-=1
            if not mn: out.append(unit*depth+'}')
            buf=''
        else: buf+=c
        i+=1
    if depth!=0 or ins or cclean(buf,mn)!='': return None
    return mo if mn else '\n'.join(out)
def css_oracle(v):
    t=v['css']
    if not t.strip(): return 'ERR'
    unit={'tab':'\t','4':'    ','2':'  '}.get(v['indent'])
    if unit is None: return 'ERR'
    if v['mode'] not in ('beautify','minify'): return 'ERR'
    r=cssfmt_o(t,v['mode']=='minify',unit)
    if r is None: return 'ERR'
    if r=='': return 'ERR'
    return {'css':r,'length':len(r)}

# ---------- xml cases ----------
HAND_XML=[
 '<a>hello</a>',
 '<a><b>x</b><b>y</b></a>',
 '<a/>',
 '<a></a>',
 '<a>  spaced  </a>',
 '<a>x<b>y</b>z</a>',
 '<a><b><c>deep</c></b></a>',
 '<a b="1" c="two">t</a>',
 '<a b="&amp;&lt;&quot;">x</a>',
 '<a>5 &lt; 6 &amp; 7 &gt; 4</a>',
 '<a><![CDATA[raw <>&]]></a>',
 '<a>x<![CDATA[ y ]]>z</a>',
 '<a>x<!--c-->y</a>',
 '<a><!--only--></a>',
 '<a>\n  <b>x</b>\n</a>',
 '<a><b/><b/></a>',
 '<r><item>1</item><item>2</item><item>3</item></r>',
 '<a><?pi data?>x</a>',
 '<caf\u00e9>\u00fcn\u00efc\u00f6d\u00e9</caf\u00e9>',
 '<a b="x&#65;y">&#x42;</a>',
 '<a>one<b>two</b>three</a>',
 '<a><b>x</b>tail</a>',
 '<a>head<b>x</b></a>',
 '<a><b><c><d><e><f>deep6</f></e></d></c></b></a>',
 '<a >  </a>',
 '<a>\t\r\n</a>',
 '<a b="x\ny">t</a>',
 '<a>text with "quotes" and \'apos\'</a>',
 '<x><y z="1"><w/></y>mid<y/></x>',
 '<a><b>x</b></a>',
 '<?xml version="1.0"?><a>x</a>',
 '<a>&gt;&lt;&amp;</a>',
 '<a b="tab\there">x</a>',
 '<a>\u092e\u0928 \U0001F642</a>',
]
COMBOS=[('2','no'),('4','yes'),('tab','no'),('2','yes')]
for d in HAND_XML:
    for ind,dec in COMBOS:
        add('xmlfmt',{'xml':d,'indent':ind,'decl':dec},xml_oracle({'xml':d,'indent':ind,'decl':dec}))

TAGS=['a','b','c','item','n1','x-y']
WORDS=['one','two','three','héllo','मन','x','99','a &amp; b','&lt;tag&gt;','"q"',"'p'",'🙂 ok']
def rtx():
    return random.choice(WORDS)
def rattr():
    k=random.choice(['id','k','data-x','title'])
    v=random.choice(['1','a b','&amp;&lt;&quot;',"it's",'x\ny','ü'])
    return ' '+k+'="'+v+'"'
def rnode(depth):
    t=random.choice(TAGS)
    s='<'+t
    for _ in range(random.randint(0,2)): s+=rattr()
    r=random.random()
    if depth>3 or r<0.25:
        if random.random()<0.5: return s+'/>'
        return s+'>'+rtx()+'</'+t+'>'
    body=''
    for _ in range(random.randint(1,3)):
        u=random.random()
        if u<0.45: body+=rnode(depth+1)
        elif u<0.65: body+=rtx()
        elif u<0.8: body+='<!-- c -->'
        elif u<0.9: body+='<![CDATA['+random.choice(['raw <>&','c d'])+']]>'
        else: body+=random.choice(['\n  ',' ','\t'])
    if random.random()<0.3: body+=rtx()
    return s+'>'+body+'</'+t+'>'
made=0
while made<40:
    d=rnode(0)
    try: ET.fromstring(d)
    except Exception: continue
    for ind,dec in random.sample(COMBOS,3):
        add('xmlfmt',{'xml':d,'indent':ind,'decl':dec},xml_oracle({'xml':d,'indent':ind,'decl':dec}))
    made+=1
ERR_XML=['<a>','</a>','<a><b></a></b>','<a>&</a>','<a>&nbsp;</a>','<a>x</a><b/>','plain text','<a b=c>x</a>','<a><!-- unterminated','<a><![CDATA[unterminated</a>','<>','<a>text','','   ','<a b="1" b="2"/>','< a>x</ a>']
for d in ERR_XML:
    add('xmlfmt',{'xml':d,'indent':'2','decl':'no'},xml_oracle({'xml':d,'indent':'2','decl':'no'}))

# ---------- css cases ----------
HAND_CSS=[
 'a{color:red}',
 'a{color:red;background:blue}',
 'a, b { margin: 0 }',
 '@media (max-width:600px){a{b:c}}',
 '@import url("x.css");',
 'a{background:url(data:image/svg+xml;base64,AAA==)}',
 'a{content:"{;}"}',
 "a{content:'it\\\\'s'}",
 'a/*c*/{/*c*/color/*c*/:/*c*/red}',
 'a{font-family:"A", B, c}',
 'a{color:rgba(0, 0, 0, 0.5)}',
 '@media x{a{b:c}d{e:f}}',
 'a{}',
 'a{b:c;;d:e}',
 'a{b:c;}',
 'a\n{\n b : c \n}',
 'a{b:c}d{e:f}',
 'a{b:c};',
 '@charset "utf-8";a{b:c}',
 'a:hover{c:d}',
 'a{b:url("x;y")}',
 'a{b:"\\\\"}',
 'a{b:c !important}',
 'div>span{x:y}',
 '@supports (display:grid){a{b:c}}',
 '.x #y > z { width: calc(100% - 10px); height: 4px }',
]
CCOMB=[('beautify','2'),('beautify','tab'),('beautify','4'),('minify','2')]
for d in HAND_CSS:
    for mo,ind in CCOMB:
        add('cssfmt',{'css':d,'mode':mo,'indent':ind},css_oracle({'css':d,'mode':mo,'indent':ind}))
SELS=['a','.x','#id','div p','a,b','a:hover','ul > li']
VALS=['red','rgba(0,0,0,.5)','url("i;o.png")','"a string"','calc(100% - 2em)','0 auto','A, B, c','c !important']
def rrule():
    s=random.choice(SELS)
    if random.random()<0.3: s+='/*n*/'
    body=''
    for _ in range(random.randint(1,4)):
        body+=random.choice(['',' ','\n '])+random.choice(['color','margin','x-y','width'])+random.choice([':', ' : '])+random.choice(VALS)+';'
    if random.random()<0.2: body=body[:-1]
    return s+'{'+body+'}'
made=0
while made<35:
    n=random.randint(1,3)
    parts=[rrule() for _ in range(n)]
    if random.random()<0.35:
        parts=['@media ('+random.choice(['max-width:600px','min-width:1em'])+'){'+''.join(parts)+'}']
    d=random.choice(['','\n',' /* gap */ ']).join(parts)
    if random.random()<0.3: d='/* lead */'+d
    for mo,ind in [('beautify',random.choice(['2','4','tab'])),('minify',random.choice(['2','tab']))]:
        add('cssfmt',{'css':d,'mode':mo,'indent':ind},css_oracle({'css':d,'mode':mo,'indent':ind}))
    made+=1
ERR_CSS=['a{b:c','a{b:c}}','}a{b:c}','a{b:"c}','a/*x','a{b:c} trailing','b:c','','   ','/*only*/','a{b:c;d:e','a{b:c}}{','a{{b:c}}']
for d in ERR_CSS:
    for mo in ('beautify','minify'):
        add('cssfmt',{'css':d,'mode':mo,'indent':'2'},css_oracle({'css':d,'mode':mo,'indent':'2'}))

json.dump({'tx':D['tx'],'ca':ca},open('/tmp/pw/dev9-cases.json','w'),ensure_ascii=False)
from collections import Counter
print(len(ca),Counter(c[0] for c in ca),sum(1 for c in ca if c[2]=='ERR'))
