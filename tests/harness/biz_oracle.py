import json,random,re
random.seed(77);ca=[]
T={'invoice':('INVOICE','Invoice no'),'receipt':('RECEIPT','Receipt no'),'quote':('QUOTE','Quote no'),'po':('PURCHASE ORDER','PO no'),'proforma':('PROFORMA INVOICE','Proforma no'),'bill':('BILL','Bill no')}
class Bad(Exception):pass
def hu(n,d):return (2*n+d)//(2*d)
def mon(c,s):
    neg=c<0;a=-c if neg else c
    return ('-' if neg else '')+s+'{:,}'.format(a//100)+'.%02d'%(a%100)
def bp(x):
    x=x.strip()
    if x=='':return 0
    m=re.fullmatch(r'([0-9]{1,3})(?:\.([0-9]{1,2}))?',x)
    if not m:raise Bad()
    v=int(m[1])*100+int((m[2] or '').ljust(2,'0') or 0)
    if v>10000:raise Bad()
    return v
def pc(b):
    f=('%02d'%(b%100)).rstrip('0');return str(b//100)+('.'+f if f else '')
def doc(k,v):
    lines=[l.strip() for l in v['items'].split('\n') if l.strip()!='']
    if not lines or len(lines)>100:raise Bad()
    sym=v['cur'];sub=0;out=[]
    for l in lines:
        p=l.split('|')
        if len(p)!=3:raise Bad()
        d=p[0].strip()
        if not d:raise Bad()
        q=re.fullmatch(r'([0-9]{1,6})(?:\.([0-9]{1,3}))?',p[1].strip());r=re.fullmatch(r'([0-9]{1,7})(?:\.([0-9]{1,2}))?',p[2].strip())
        if not q or not r:raise Bad()
        qm=int(q[1])*1000+int((q[2] or '').ljust(3,'0') or 0);c=int(r[1])*100+int((r[2] or '').ljust(2,'0') or 0)
        lt=hu(qm*c,1000);sub+=lt
        qs=str(qm//1000)+(('.%03d'%(qm%1000)).rstrip('0') if qm%1000 else '')
        out.append('%s | %s x %s = %s'%(d,qs,mon(c,sym),mon(lt,sym)))
    db=bp(v['disc']);tb=bp(v['tax']);dc=hu(sub*db,10000);tx=hu((sub-dc)*tb,10000);tot=sub-dc+tx
    head=[T[k][0]]
    for lab,x in [(T[k][1],v['no']),('Date',v['date']),('From',v['from']),('To',v['to'])]:
        if x.strip():head.append('%s: %s'%(lab,x.strip()))
    d='\n'.join(head)+'\n\n'+'\n'.join(out)+'\n\nSubtotal: %s\nDiscount (%s%%): -%s\nTax (%s%%): %s\nTotal: %s'%(mon(sub,sym),pc(db),mon(dc,sym),pc(tb),mon(tx,sym),mon(tot,sym))
    if v['notes'].strip():d+='\n\nNotes: '+v['notes'].strip()
    return {'document':d,'subtotal':mon(sub,sym),'discount':'-'+mon(dc,sym),'tax':mon(tx,sym),'total':mon(tot,sym),'count':len(lines)}
def add(k,v):
    try:e=doc(k,v)
    except Bad:e='ERR'
    ca.append([k,v,e])
descs=['Design work','Hosting (monthly)','Caf\u00e9 \u2615','a|b' ,'Widget','Big item']
def item():
    d=random.choice(['Design work','Hosting','Caf\u00e9','Widget #1','x'])
    q=random.choice(['1','2','10','0','1.5','0.001','0.005','999999','123456.789','3.125','007'])
    p=random.choice(['0','9.99','19.99','0.01','0.05','45','1234567.89','9999999.99','12.5','0.005'.replace('0.005','7.07')])
    return '%s | %s | %s'%(d,q,p)
for _ in range(220):
    k=random.choice(list(T));n=random.randint(1,5)
    items='\n'.join(random.choice(['','  ','']) + item() + random.choice(['','  ']) for _ in range(n))
    v={'no':random.choice(['INV-1','','  X '] ),'date':random.choice(['2026-12-04','']),'from':random.choice(['','Acme Ltd']),'to':random.choice(['','Bob']),'items':items,'cur':random.choice(['$','\u20ac','\u00a3','\u20b9','\u00a5','']),'disc':random.choice(['0','','10','12.5','7.25','100','0.01','33.33']),'tax':random.choice(['0','','18','5','7.5','8.25','100','0.05','99.99']),'notes':random.choice(['','Thanks!','Pay in 30 days'])}
    add(k,v)
base={'no':'1','date':'d','from':'','to':'','items':'A | 1 | 1.00','cur':'$','disc':'0','tax':'0','notes':''}
for it in ['','  \n ','A | 1','A | 1 | 2 | 3',' | 1 | 1','A | x | 1','A | 1 | y','A | -1 | 1','A | 1 | -1','A | 1.2345 | 1','A | 1 | 1.234','A | 1,5 | 1','A | 1234567 | 1','A | 1 | 12345678','\n'.join(['A | 1 | 1']*101),'\n'.join(['A | 1 | 1']*100)]:
    add('invoice',dict(base,items=it))
for k,x in [('disc','101'),('disc','-5'),('disc','abc'),('disc','1.234'),('tax','100.01'),('tax','5%'),('tax',' 18 ')]:add('quote',dict(base,**{k:x}))
for k in T:add(k,base)
json.dump({'tx':[],'ca':ca},open('/tmp/pw/biz-cases.json','w'),ensure_ascii=False);print(len(ca),sum(1 for c in ca if c[2]=='ERR'))
