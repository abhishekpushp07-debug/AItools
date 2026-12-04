import json,random,re
random.seed(36);ca=[]
def h2m(s):
    if s.strip(' \t\n\r')=='' :return 'ERR'
    s=re.sub(r'<!--.*?-->','',s,flags=re.S)
    s=re.sub(r'<h([1-6])[^>]*>(.*?)</h\1>',lambda m:'\n\n'+'#'*int(m.group(1))+' '+m.group(2).strip()+'\n\n',s,flags=re.S|re.I)
    s=re.sub(r'<a\s[^>]*?href="([^"]*)"[^>]*>(.*?)</a>',lambda m:'['+m.group(2)+']('+m.group(1)+')',s,flags=re.S|re.I)
    s=re.sub(r'<(strong|b)>(.*?)</\1>',lambda m:'**'+m.group(2)+'**',s,flags=re.S|re.I)
    s=re.sub(r'<(em|i)>(.*?)</\1>',lambda m:'*'+m.group(2)+'*',s,flags=re.S|re.I)
    s=re.sub(r'<code>(.*?)</code>',lambda m:'`'+m.group(1)+'`',s,flags=re.S|re.I)
    s=re.sub(r'<li[^>]*>(.*?)</li>',lambda m:'\n- '+m.group(1).strip(),s,flags=re.S|re.I)
    s=re.sub(r'<br\s*/?>','\n',s,flags=re.I);s=re.sub(r'</p>','\n\n',s,flags=re.I)
    s=re.sub(r'<[^>]+>','',s,flags=re.S)
    for a,b in [('&lt;','<'),('&gt;','>'),('&quot;','"'),('&#39;',"'"),('&nbsp;',' '),('&amp;','&')]:s=s.replace(a,b)
    s='\n'.join(l.strip(' \t\r') for l in s.split('\n'))
    s=re.sub(r'\n{3,}','\n\n',s).strip(' \t\r\n')
    return {'markdown':s,'lines':0 if s=='' else s.count('\n')+1}
P=['<h1>Title</h1>','<h2 class="x"> Sub </h2>','<p>Some <strong>bold</strong> and <em>italic</em> text</p>','<p>A <a href="https://x.com/a?b=1&amp;c=2" target="_blank">link</a> here</p>','<ul><li>one</li><li> two <b>b</b> </li></ul>','line<br>break<br/>again','<!-- hidden --><p>shown</p>','<p>a &lt; b &amp;&amp; c &gt; d &quot;q&quot; it&#39;s&nbsp;ok</p>','<div><span>plain</span></div>','<code>x = 1</code>','<I>caps</I> <B>CAPS</B>','<a name="n">no href</a>','<h3><b>nested</b></h3>','é 😀 <p>unicode</p>','<p>&amp;lt; double</p>','   ','','<h7>not heading</h7>','<ol><li>first</li></ol>','\n\n<p>x</p>\n\n\n\n<p>y</p>']
for p in P:ca.append(['h2m',{'text':p},h2m(p)])
for _ in range(200):
    t=''.join(random.choice(P[:15]+P)+random.choice(['','\n','\n\n',' ']) for _ in range(random.randint(1,5)))
    ca.append(['h2m',{'text':t},h2m(t)])
json.dump({'ca':ca},open('/tmp/pw/dev36-cases.json','w'));print(len(ca),sum(c[2]=='ERR' for c in ca))
