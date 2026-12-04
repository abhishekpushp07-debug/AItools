import json,random,re
random.seed(37);ca=[]
VOID=set("br hr img input meta link area base col embed source track wbr".split())
def hfmt(s):
    if s.strip(' \t\r\n\f\v')=='' :return 'ERR'
    if re.search(r'<(pre|textarea|script|style)[\s>]',s,re.I):return 'ERR'
    n=0;lines=[];d=0
    for m in re.finditer(r'<!--.*?-->|</?[A-Za-z][^>]*>|[^<]+',s,re.S):
        t=m.group(0);n+=len(t)
        if t.startswith('<!--'):lines.append('  '*d+t);continue
        if t[0]!='<':
            x=re.sub(r'[ \t\r\n]+',' ',t).strip(' ')
            if x!='':lines.append('  '*d+x)
            continue
        if t.startswith('</'):d=max(0,d-1);lines.append('  '*d+t);continue
        nm=re.match(r'<([A-Za-z][A-Za-z0-9-]*)',t).group(1).lower();lines.append('  '*d+t)
        if nm not in VOID and not t.endswith('/>'):d+=1
    if n!=len(s):return 'ERR'
    return {'html':'\n'.join(lines),'lines':len(lines)}
P=['<div><p>Hello <b>world</b></p><img src="a.png"><ul><li>one</li><li>two</li></ul></div>','<p>a</p>\n\n<p>  b   c </p>','<!-- c --><br><br/><hr>','<a href="x">link</a>','</div></div><p>x</p>','<div>','<p>a < b</p>','<p>é 😀</p>','<input type="text" disabled/><span>x</span>','<DIV><P>Up</P></DIV>','<pre>x</pre>','<script>a</script>','   ','','<p>a</p><!-- multi\nline --><p>b</p>','<img alt="a>b">','<table><tr><td>1</td><td>2</td></tr></table>','x y   z','<a-b>custom</a-b>','<p>x</p ><br >']
for p in P:ca.append(['hfmt',{'text':p},hfmt(p)])
for _ in range(200):
    t=''.join(random.choice(P[:12]+P)+random.choice(['','\n',' ']) for _ in range(random.randint(1,4)))
    ca.append(['hfmt',{'text':t},hfmt(t)])
json.dump({'ca':ca},open('/tmp/pw/dev37-cases.json','w'));print(len(ca),sum(c[2]=='ERR' for c in ca))
