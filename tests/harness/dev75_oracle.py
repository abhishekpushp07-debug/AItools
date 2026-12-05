#!/usr/bin/env python3
"""dev75 oracle: independent of lib/i18n-desc.js. Parses each tool page's HTML and the hand-written chunks (en*.txt, tr*.txt)."""
import json,re,html,sys,os
D=os.environ.get('DD','/tmp/pw/dd');ROOT=os.environ.get('SITE','/downloads/AItools')
L=['hi','es','fr','de','pt','ar']
keys=json.load(open(f'{D}/keys.json'))
en={};tr={}
for n in range(1,7):
    for l in open(f'{D}/en{n}.txt',encoding='utf8').read().strip().split('\n'):
        i,t=l.split(' | ',1);en[int(i)]=t
    for l in open(f'{D}/tr{n}.txt',encoding='utf8').read().strip().split('\n'):
        p=l.split(' | ');assert len(p)==7,p[0];tr[int(p[0])]=p[1:]
assert len(en)==len(tr)==len(keys)==567
cases={};probs=[]
for i,k in enumerate(keys):
    h=open(f'{ROOT}/{k}',encoding='utf8').read()
    mm=re.search(r'<meta name="description" content="([^"]*)"',h);meta=html.unescape(mm.group(1)) if mm else ''
    pm=re.search(r'<p class="mu"[^>]*>([^<]*)',h);mu0=html.unescape(pm.group(1)) if pm else ''
    e=en[i];t=dict(zip(L,tr[i]))
    for lg,x in t.items():
        if not x.strip() or '\u2014' in x or '\u2013' in x:probs.append((k,lg,'empty/dash'))
        if lg=='hi' and not re.search('[\u0900-\u097f]',x):probs.append((k,lg,'script'))
        if lg=='ar' and not re.search('[\u0600-\u06ff]',x):probs.append((k,lg,'script'))
        if lg in('es','fr','de','pt') and re.search('[\u0900-\u097f\u0600-\u06ff]',x):probs.append((k,lg,'script'))
    cases[k]=dict(en=e,tr=t,mu0=mu0,meta=meta,muStarts=mu0.startswith(e),metaStarts=meta.startswith(e))
json.dump(cases,open('/tmp/pw/dev75-cases.json','w'),ensure_ascii=False)
print('pages',len(cases),'muStarts',sum(c['muStarts'] for c in cases.values()),'metaStarts',sum(c['metaStarts'] for c in cases.values()),'problems',len(probs),probs[:5])
sys.exit(1 if probs else 0)
