import json,random,re
random.seed(33);ca=[]
WS=' \t\n'
def sp(s):return re.sub(r'[ \t\n]+',' ',s)
def hmin(t):
    if t.strip(WS)=='':return 'ERR'
    if re.search(r'<(pre|textarea|script|style)[\s>]',t,re.I):return 'ERR'
    o=sp(re.sub(r'<!--.*?-->','',t,flags=re.S)).replace('> <','><').strip(' ')
    b=len(t.encode());a=len(o.encode())
    return {'html':o,'before':b,'after':a,'saved':b-a}
def inl(t):
    t=t.replace('&','&amp;').replace('<','&lt;').replace('>','&gt;')
    keep=[]
    def k(m):
        keep.append('<code>'+m.group(1)+'</code>');return '\x00%d\x01'%(len(keep)-1)
    t=re.sub(r'`([^`\n]+)`',k,t)
    t=re.sub(r'\[([^\]]+)\]\((https?://[^\s)]+)\)',r'<a href="\2">\1</a>',t)
    t=re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',t)
    t=re.sub(r'\*([^*\s](?:[^*]*[^*\s])?)\*',r'<em>\1</em>',t)
    return re.sub('\x00(\\d+)\x01',lambda m:keep[int(m.group(1))],t)
def md(s):
    if s.strip(WS)=='':return 'ERR'
    out=[];para=[];lst=[]
    def fp():
        nonlocal para
        if para:out.append('<p>'+inl(' '.join(para))+'</p>');para=[]
    def fl():
        nonlocal lst
        if lst:out.append('<ul>'+''.join('<li>'+inl(x)+'</li>' for x in lst)+'</ul>');lst=[]
    for raw in s.split('\n'):
        l=raw.rstrip(' \t')
        h=re.match(r'^(#{1,6}) +(.+)$',l);u=re.match(r'^[-*] +(.+)$',l)
        if l.strip(WS)=='':fp();fl()
        elif h:fp();fl();n=len(h.group(1));out.append('<h%d>%s</h%d>'%(n,inl(h.group(2)),n))
        elif u:fp();lst.append(u.group(1))
        else:fl();para.append(l.strip(' \t'))
    fp();fl();return {'html':'\n'.join(out),'blocks':len(out)}
LN=['# Title','## Sub *it*','####### seven','Plain **bold** and *ital* and `co*de*`','- a','* b **x**','-no space','A [link](https://x.com/a?b=1) here','a < b & c > d','','','   ','**unclosed','* star list','text  ','`a` `b`','***both***','2 * 3 * 4','[bad](ftp://x)','#nospace','### h3 `c`','日本語 *テスト*']
H=['<div>\n  <!-- c -->\n  <p>Hi   there</p>\n</div>','<a>  x  </a>   <b> y </b>','<!-- only -->','   ','<pre> x </pre>','<SCRIPT>a</SCRIPT>','<p>é 😀</p>\n\n<p>  z</p>','a <!-- x\ny --> b','<ul>\t<li>1</li>\t<li>2</li> </ul>','<styled>ok</styled>','<style>x</style>']
for _ in range(250):
    ca.append(['md',{'text':'\n'.join(random.choice(LN) for _ in range(random.randint(1,8)))},None])
    ca.append(['hmin',{'text':random.choice(H)+random.choice(['','\n','  '])},None])
for c in ca:c[2]=(md if c[0]=='md' else hmin)(c[1]['text'])
json.dump({'ca':ca},open('/tmp/pw/dev33-cases.json','w'));print(len(ca),sum(c[2]=='ERR' for c in ca))
