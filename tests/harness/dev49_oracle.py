import json,random,re
random.seed(49)
def rh(n,d): return (2*n+d)//(2*d)
def grp(s): return re.sub(r'\B(?=(\d{3})+(?!\d))',',',s)
def mon(c,sym):
    neg=c<0;a=-c if neg else c
    return ('-' if neg else '')+sym+grp(str(a//100))+'.'+str(a%100).zfill(2)
def qdisp(q):
    i,f=q//1000,str(q%1000).zfill(3).rstrip('0')
    return str(i)+('.'+f if f else '')

def exp_doc(v):
    lines=[x.strip() for x in v['exp'].split('\n') if x.strip()]
    if not lines: raise ValueError('Add at least one expense, one per line: description | category | amount')
    if len(lines)>100: raise ValueError('Up to 100 expenses')
    sym=v['cur'];cats=[];sums={};tot=0;out=[]
    for i,l in enumerate(lines):
        p=l.split('|')
        if len(p)!=3: raise ValueError('Line %d: use description | category | amount'%(i+1))
        d=p[0].strip()
        if not d: raise ValueError('Line %d: description is empty'%(i+1))
        c=p[1].strip() or 'General'
        m=re.match(r'^(\d{1,7})(?:\.(\d{1,2}))?$',p[2].strip())
        if not m: raise ValueError('Line %d: amount must be a number like 19.99'%(i+1))
        ac=int(m.group(1))*100+int((m.group(2) or '').ljust(2,'0') or '0')
        if c not in sums: cats.append(c);sums[c]=0
        sums[c]+=ac;tot+=ac
        out.append('%s (%s): %s'%(d,c,mon(ac,sym)))
    head=['EXPENSE REPORT']
    for lbl,key in [('Employee','emp'),('Report no','no'),('Date','date')]:
        x=v[key].strip()
        if x: head.append('%s: %s'%(lbl,x))
    doc='\n'.join(head)+'\n\n'+'\n'.join(out)+'\n\nBy category:\n'+'\n'.join('%s: %s'%(c,mon(sums[c],sym)) for c in cats)+'\n\nTotal: '+mon(tot,sym)
    if v['notes'].strip(): doc+='\n\nNotes: '+v['notes'].strip()
    return {'document':doc,'total':mon(tot,sym),'count':len(lines),'categories':len(cats)}

def pack_doc(v):
    lines=[x.strip() for x in v['items'].split('\n') if x.strip()]
    if not lines: raise ValueError('Add at least one item, one per line: description | quantity')
    if len(lines)>200: raise ValueError('Up to 200 items')
    units=0;out=[]
    for i,l in enumerate(lines):
        p=l.split('|')
        if len(p)!=2: raise ValueError('Line %d: use description | quantity'%(i+1))
        d=p[0].strip()
        if not d: raise ValueError('Line %d: description is empty'%(i+1))
        m=re.match(r'^(\d{1,6})(?:\.(\d{1,3}))?$',p[1].strip())
        if not m: raise ValueError('Line %d: quantity must be a number like 2 or 1.5'%(i+1))
        q=int(m.group(1))*1000+int((m.group(2) or '').ljust(3,'0') or '0')
        units+=q
        out.append('%s | %s'%(d,qdisp(q)))
    head=['PACKING SLIP']
    for lbl,key in [('Slip no','no'),('Date','date'),('Order no','order'),('From','from'),('To','to')]:
        x=v[key].strip()
        if x: head.append('%s: %s'%(lbl,x))
    doc='\n'.join(head)+'\n\n'+'\n'.join(out)+'\n\nTotal items: %d\nTotal units: %s'%(len(lines),qdisp(units))
    if v['notes'].strip(): doc+='\n\nNotes: '+v['notes'].strip()
    return {'document':doc,'count':len(lines),'units':qdisp(units)}

DESCS=['Taxi','Hotel stay','Lunch','Flight','Coffee','Supplies','Parking','Train ticket','Dinner','Mileage']
CATS=['Travel','Meals','Lodging','Supplies','General','']
SYMS=['$','\u20ac','\u00a3','\u20b9','\u00a5','']
exp_cases=[];err_cases=[]
for _ in range(30):
    items=[]
    for _ in range(random.randint(1,8)):
        amt='%d.%02d'%(random.randint(0,9999),random.randint(0,99))
        items.append('%s | %s | %s'%(random.choice(DESCS),random.choice(CATS),amt))
    v={'emp':random.choice(['','Ravi','A. Singh']),'no':random.choice(['','EXP-9']),'date':random.choice(['','2026-12-05']),'exp':'\n'.join(items),'cur':random.choice(SYMS),'notes':random.choice(['','Trip to Pune','  '])}
    exp_cases.append({'kind':'expense','vals':v,'exp':exp_doc(v)})
for bad in ['', '\n \n', 'taxi only', 'a | b', 'a | b | 1 | c', '| Travel | 5', 'taxi | Travel | x', 'taxi | Travel | 1.999', 'taxi | Travel | -5']:
    err_cases.append({'kind':'expense','vals':{'emp':'','no':'','date':'','exp':bad,'cur':'$','notes':''}})
err_cases.append({'kind':'expense','vals':{'emp':'','no':'','date':'','exp':'\n'.join('a | b | 1' for _ in range(101)),'cur':'$','notes':''}})

ITEMS=['Blue t-shirt (M)','Gift box','Cable 2m','Notebook','Bottle 500ml','Sticker pack']
pack_cases=[]
for _ in range(30):
    items=[]
    for _ in range(random.randint(1,10)):
        q=random.choice([str(random.randint(1,500)),'%d.%d'%(random.randint(0,99),random.randint(1,999))])
        items.append('%s | %s'%(random.choice(ITEMS),q))
    v={'no':random.choice(['','PKS-2']),'date':random.choice(['','2026-12-05']),'order':random.choice(['','SO-100']),'from':random.choice(['','WH-1']),'to':random.choice(['','Customer X']),'items':'\n'.join(items),'notes':random.choice(['','Handle with care'])}
    pack_cases.append({'kind':'packing','vals':v,'exp':pack_doc(v)})
for bad in ['','a','a | b | 1','| 3','box | x','box | -1','box | 1.0001']:
    err_cases.append({'kind':'packing','vals':{'no':'','date':'','order':'','from':'','to':'','items':bad,'notes':''}})
err_cases.append({'kind':'packing','vals':{'no':'','date':'','order':'','from':'','to':'','items':'\n'.join('a | 1' for _ in range(201)),'notes':''}})

# expected error messages computed by raising
for e in err_cases:
    try:
        (exp_doc if e['kind']=='expense' else pack_doc)(e['vals'])
        raise AssertionError('should have failed: '+repr(e['vals'])[:80])
    except ValueError as ex:
        e['errmsg']=str(ex)

json.dump({'cases':exp_cases+pack_cases,'errs':err_cases},open('/tmp/pw/dev49-cases.json','w'),ensure_ascii=False)
print('valid',len(exp_cases)+len(pack_cases),'errs',len(err_cases))
