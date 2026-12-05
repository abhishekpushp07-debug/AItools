import json,re,glob,html
from html.parser import HTMLParser
s=open('/downloads/AItools/lib/i18n.js',encoding='utf8').read()
I=json.loads(s[s.index('window.I18N=')+12:s.rindex('};')+1])
p=open('/downloads/AItools/lib/pagei18n.js',encoding='utf8').read()
P=json.loads(re.search(r'var P=(\{.*?\});\nvar cs',p,re.S).group(1))
L=['hi','es','fr','de','pt','ar']
class H(HTMLParser):
    def __init__(s):super().__init__();s.stack=[];s.h1='';s.title='';s.back='';s.foot=[];s.ins=None
    def handle_starttag(s,t,a):
        s.stack.append(t)
    def handle_endtag(s,t):
        if t in s.stack:
            while s.stack and s.stack.pop()!=t:pass
    def handle_data(s,d):
        if not s.stack:return
        t=s.stack[-1]
        if t=='title':s.title+=d
        if t=='h1' and not s.h1:s.h1=d.strip()
        if t=='a' and 'footer' in s.stack and 'p' in s.stack:s.foot.append(d.strip())
        if t=='a' and not s.back and 'footer' not in s.stack and 'All tools' in d:s.back=d.strip()
import html as _h
def nodes(src):
    src=re.sub(r'<script.*?</script>|<style.*?</style>|<head>.*?</head>|<textarea.*?</textarea>|<option.*?</option>','',src,flags=re.S)
    return [_h.unescape(t).strip() for t in re.findall(r'>([^<>]+)<',src) if t.strip()]
cases=[]
for f in sorted(glob.glob('/downloads/AItools/*/*.html')):
    d=f.split('/')[-2]
    if d in('a','tests','vendor','docs','lib','assets'):continue
    h=H();h.feed(open(f,encoding='utf8').read())
    rel=f.replace('/downloads/AItools/','')
    c={'p':rel,'h1':h.h1,'title':h.title.strip(),'back':h.back,'foot':h.foot}
    c['nodes']=[t for t in nodes(open(f,encoding='utf8').read()) if t in P['hi']]
    c['exp']={}
    for l in L:
        N=I['names'][l];C=P[l]
        tr=lambda x:C.get(x) or N.get(x) or x
        t=h.title.strip();m=re.match(r'^(.*) \| AItools$',t)
        c['exp'][l]={'h1':tr(h.h1),'title':(N[m.group(1)]+' | AItools') if m and m.group(1) in N else t,
         'back':('\u2190 '+C['All tools']) if h.back.endswith('All tools') else h.back,'foot':[tr(x) for x in h.foot],'nodes':[C[t] for t in c['nodes']]}
    cases.append(c)
json.dump(cases,open('/tmp/pw/dev74-cases.json','w'),ensure_ascii=False)
print(len(cases),sum(1 for c in cases if c['h1'] in I['names']['hi']),'h1 translatable hi', sum(1 for c in cases if c['back']),'back', sum(1 for c in cases if c['foot']),'foot')
