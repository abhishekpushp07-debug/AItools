import json,re,base64,collections,sys
S=json.load(open('/tmp/pw/sec-samples.json'));W=set(json.load(open('/tmp/pw/sec-pages.json'))['words']);n=0;f=0
def ck(m,c):
    global n,f;n+=1
    if not c:
        f+=1
        if f<15:print('FAIL',m)
def chi(counts,exp):return sum((c-exp)**2/exp for c in counts)
for eng in ('chrome','mobile','firefox'):
    E=S[eng];assert len(E['phrase'])==7 and W==set(E['words'])
    for r in E['hex']:
        o=r['o'];L=o['len']
        if L in('0','4097','x'):ck('hexerr',r['err'] and not r['s']);continue
        L=int(L)
        for s in r['s']:
            ck('hex len',len(s)==L);ck('hex cs',re.fullmatch('[0-9A-F]*' if o.get('upper') else '[0-9a-f]*',s) is not None)
        ck('hex distinct',len(set(r['s']))>1 if L>=8 else True)
    cnt=collections.Counter(c for s in E['hex'][3]['s'] for c in s);ck('hex nibble chi',chi([cnt[c] for c in '0123456789abcdef'],sum(cnt.values())/16)<50)
    for r in E['b64']:
        o=r['o'];L=o['bytes']
        if L in('0','65537'):ck('b64err',r['err'] and not r['s']);continue
        L=int(L)
        for s in r['s']:
            if o.get('url'):
                ck('b64u cs',re.fullmatch(r'[A-Za-z0-9_-]*=*',s) is not None);ck('b64u pad',s.endswith('=')==bool(o.get('pad')) or L%3==0)
                d=base64.urlsafe_b64decode(s+'='*(-len(s)%4))
            else:
                ck('b64 cs',re.fullmatch(r'[A-Za-z0-9+/]*=*',s) is not None);d=base64.b64decode(s,validate=True)
            ck('b64 len',len(d)==L)
    for r in E['pin']:
        o=r['o'];L=int(o['len']);C=int(o['count'])
        if L<3 or C>100:ck('pinerr',r['err'] and not r['s']);continue
        for s in r['s']:
            ps=s.split('\n');ck('pin cnt',len(ps)==C);ck('pin fmt',all(re.fullmatch(r'\d{%d}'%L,p) for p in ps))
    for r in E['phrase']:
        o=r['o'];k=int(o['words'])
        if k<2 or k>20:ck('phrerr',r['err'] and not r['s']);continue
        sep={'dash':'-','space':' ','dot':'.','none':''}[o.get('sep','dash')]
        for s in r['s']:
            if sep:
                parts=s.split(sep)
                if o.get('num'):ck('num',re.fullmatch(r'\d{1,2}',parts[-1]) is not None);parts=parts[:-1]
                ck('wc',len(parts)==k);ck('words in list',all((p[0].lower()+p[1:] if o.get('cap') else p) in W and (not o.get('cap') or p[0].isupper()) for p in parts))
            else:
                t=re.sub(r'\d{1,2}$','',s) if o.get('num') else s;ok=False
                # greedy segmentation check via DP
                import functools
                @functools.lru_cache(None)
                def seg(i,c):
                    if i==len(t):return c==k
                    return any(t.startswith(w,i) and seg(i+len(w),c+1) for w in W)
                ck('none seg',seg(0,0))
    cnt=collections.Counter(c for s in S['uni'] for c in s if c.isdigit())
    tot=sum(cnt.values());ck('pin chi',chi([cnt[str(d)] for d in range(10)],tot/10)<40);ck('pin n',tot==300*100*32)
    wc=collections.Counter(w for s in S['uniw'] for w in s.split());ck('word chi',chi([wc[w] for w in W],sum(wc.values())/256)<400);ck('words all used',len(wc)==256)
    bc=collections.Counter(b for s in S['unib'] for b in base64.b64decode(s));ck('byte chi',chi([bc[i] for i in range(256)],sum(bc.values())/256)<400)
print('oracle checks',n,'fails',f);sys.exit(1 if f else 0)
