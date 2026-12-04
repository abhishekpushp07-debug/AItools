import re,json,html
ROOT='/downloads/AItools'
BASE='https://abhishekpushp07-debug.github.io/AItools/'
def head(title,desc,path,h1):
    h=open(ROOT+'/text/lorem-ipsum.html').read().split('<main>')[0]
    h=h.replace('Lorem Ipsum Generator - Words, Sentences, Paragraphs',html.escape(title)+' | AItools',1)
    h=h.replace('text/lorem-ipsum.html',path).replace('Lorem Ipsum Generator',html.escape(h1))
    _d='<meta name="description" content="%s">'%html.escape(desc,quote=True);h=re.sub(r'<meta name="description" content="[^"]*">',lambda m:_d,h)
    h=h.replace('Generate lorem ipsum placeholder text.',html.escape(desc,quote=True))
    h=h.replace(html.escape(title)+' | AItools | AItools',html.escape(title)+' | AItools')
    return h
def register(rows):
    """rows: [path,name,cat,desc]; additive edits to index REG, static nav and sitemap."""
    s=open(ROOT+'/index.html').read()
    i=s.index('const REG=[');j=s.index('\n];',i)
    existing=set(re.findall(r'\["([a-z0-9/_-]+\.html)"',s[i:j]))
    rows=[r for r in rows if r[0] not in existing]
    if not rows:return 0
    add=''.join(',['+','.join(json.dumps(x,ensure_ascii=False) for x in r)+']' for r in rows)
    s=s[:j]+add+s[j:]
    for r in rows:
        link=' &middot; <a href="%s">%s</a>'%(r[0],html.escape(r[1]))
        m=s.find('<p><b>%s</b>:'%r[2])
        if m<0:
            k=s.index('</nav>',s.index('<nav class="all"'))
            s=s[:k]+'<p><b>%s</b>: <a href="%s">%s</a></p>'%(r[2],r[0],html.escape(r[1]))+s[k:]
        else:
            k=s.index('</p>',m);s=s[:k]+link+s[k:]
    open(ROOT+'/index.html','w').write(s)
    x=open(ROOT+'/sitemap.xml').read()
    x=x.replace('</urlset>',''.join('<url><loc>%s%s</loc></url>\n'%(BASE,r[0]) for r in rows)+'</urlset>')
    open(ROOT+'/sitemap.xml','w').write(x)
    return len(rows)
