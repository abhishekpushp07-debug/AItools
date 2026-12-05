import json,subprocess,re,html.parser
JS=['console.log("Hello", 1 + 2);','console.log(1,"a",null,undefined,true,[1,2,{a:3}],{x:{y:[]}});','console.warn("w");console.error("e");console.info("i");',
'for(let i=0;i<3;i++)console.log("n"+i);','const o={};o.o=o;console.log(o);','console.log(function f(a){return a});','console.log();','console.log("");',
'setTimeout(()=>console.log("later"),10);console.log("now");','Promise.resolve(7).then(v=>console.log("p",v));console.log("sync");',
'console.log(0.1+0.2,-0,1/3,2**53,NaN,Infinity);','console.log([1,[2,[3]]],"x".repeat(3));','console.log(JSON.stringify({a:[1,2]}),String(Symbol("s")));',
'throw new Error("boom");','null.x;','undefinedVar;','console.log("before");throw new TypeError("t");','function(){','let a=;',
'console.log("a");undefinedFn();console.log("never")','Promise.reject(new Error("rej"));','console.log("</script>");','console.log(typeof document, typeof localStorage, typeof window);','console.log("é☃中",[ "é" ]);',
'var s=0;for(var i=0;i<1e5;i++)s+=i;console.log(s);','console.log(new Date(0).toISOString());','console.log([undefined,null,NaN]);','console.log({u:undefined,f(){},n:null});',
'console.log("multi\\nline");','console.error("x",{a:1});']
json.dump(JS,open('/tmp/pw/dev64-jscode.json','w'))
subprocess.run(['node','/tmp/pw/dev64_js_oracle.js'],check=True)
jsout=json.load(open('/tmp/pw/dev64-jsout.json'))
jsbad=['while(true){}','for(;;);']
class T(html.parser.HTMLParser):
    def __init__(s):super().__init__();s.t=[];s.skip=0
    def handle_starttag(s,tag,a):
        if tag in('script','style','title'):s.skip+=1
    def handle_endtag(s,tag):
        if tag in('script','style','title') and s.skip:s.skip-=1
    def handle_data(s,d):
        if not s.skip:s.t.append(d)
def text(h):
    p=T();p.feed(h);return ' '.join(''.join(p.t).split())
HT=['<h1>Hello</h1><p>Edit me.</p>','<p>a<b>b</b>c</p>','<ul><li>one<li>two</ul>','<div>  spaced   out </div>','<p>x &amp; y &lt; z</p>','<script>document.write("no")</script><p>ok</p>',
 '<style>p{color:red}</style><p>styled</p>','<table><tr><td>1</td><td>2</td></tr></table>','plain text only','<p>unclosed <i>italic','<img src="x"><p>after</p>','<h2>Ünïcödé ☃</h2>']
htmlcases=[{'h':h,'text':text(h)} for h in HT]
# css computed-style cases: (html, css, selector, prop, expected)
NAMED={'red':(255,0,0),'tomato':(255,99,71),'navy':(0,0,128),'gold':(255,215,0),'teal':(0,128,128),'white':(255,255,255)}
def rgb(c):
    if c in NAMED:r=NAMED[c]
    else:
        c=c.lstrip('#')
        if len(c)==3:c=''.join(x*2 for x in c)
        r=tuple(int(c[i:i+2],16) for i in (0,2,4))
    return 'rgb(%d, %d, %d)'%r
cc=[]
for col in ['red','tomato','navy','gold','teal','#0f0','#123456','#ABCDEF','white']:
    cc.append(('<p id="t">x</p>','#t{color:%s}'%col,'#t','color',rgb(col)))
    cc.append(('<p id="t">x</p>','#t{background-color:%s}'%col,'#t','background-color',rgb(col)))
for px in [10,12,16,24,33]:
    cc.append(('<p id="t">x</p>','#t{font-size:%dpx}'%px,'#t','font-size','%dpx'%px))
for w in [50,120,300]:
    cc.append(('<div id="t"></div>','#t{width:%dpx;height:%dpx}'%(w,w//2),'#t','width','%dpx'%w))
    cc.append(('<div id="t"></div>','#t{width:%dpx;height:%dpx}'%(w,w//2),'#t','height','%dpx'%(w//2)))
    cc.append(('<div id="t"></div>','#t{width:%dpx;padding:5px;box-sizing:border-box}'%w,'#t','width','%dpx'%w))
for d in ['block','inline','flex','none','grid','inline-block']:
    cc.append(('<span id="t">x</span>','#t{display:%s}'%d,'#t','display',d))
cc.append(('<p id="t">x</p>','#t{margin:1px 2px 3px 4px}','#t','margin-left','4px'))
cc.append(('<p id="t">x</p>','#t{margin:1px 2px 3px 4px}','#t','margin-top','1px'))
cc.append(('<div class="a b" id="t"></div>','.a.b{font-weight:700}','#t','font-weight','700'))
cc.append(('<p id="t">x</p><style>#t{color:red}</style>','#t{color:navy}','#t','color',rgb('red')))
cc.append(('<div><p id="t">x</p></div>','div p{text-transform:uppercase}','#t','text-transform','uppercase'))
cc.append(('<p id="t">x</p>','#t{position:absolute;top:7px}','#t','top','7px'))
cc.append(('<p id="t">x</p>','#t{opacity:.5}','#t','opacity','0.5'))
csscases=[{'h':a,'c':b,'sel':s,'prop':p,'exp':e} for a,b,s,p,e in cc]
errs=[{'h':'<p></p>','c':'a{}</style><script>x</script>','err':'CSS cannot contain a closing style tag'},{'h':'<p></p>','c':'a{}</STYLE>','err':'CSS cannot contain a closing style tag'}]
json.dump({'js':jsout,'jsbad':jsbad,'html':htmlcases,'css':csscases,'cerr':errs},open('/tmp/pw/dev64-cases.json','w'))
print(len(jsout),len(htmlcases),len(csscases))
