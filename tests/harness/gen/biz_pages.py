import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ns={};exec(open('/tmp/pw/gen/skel.txt').read(),{'html':html,'json':json},ns);JSCALC=ns['JS'];inp=ns['inp']
nums=r'''
const E=m=>({error:m});
const T={invoice:["INVOICE","Invoice no"],receipt:["RECEIPT","Receipt no"],quote:["QUOTE","Quote no"],po:["PURCHASE ORDER","PO no"],proforma:["PROFORMA INVOICE","Proforma no"],bill:["BILL","Bill no"]};
const rh=(n,d)=>(2n*n+d)/(2n*d);
const grp=s=>s.replace(/\B(?=(\d{3})+(?!\d))/g,",");
const mon=(c,sym)=>{const neg=c<0n;const a=neg?-c:c;return (neg?"-":"")+sym+grp((a/100n).toString())+"."+(a%100n).toString().padStart(2,"0")};
const pct=bp=>{const i=bp/100n,f=(bp%100n).toString().padStart(2,"0").replace(/0+$/,"");return i.toString()+(f?"."+f:"")};
function bps(x,nm){const s=String(x).trim();if(s==="")return 0n;const m=s.match(/^(\d{1,3})(?:\.(\d{1,2}))?$/);if(!m)throw new Error(nm+" must be a percentage like 18 or 7.5");const v=BigInt(m[1])*100n+BigInt((m[2]||"").padEnd(2,"0")||"0");if(v>10000n)throw new Error(nm+" can be at most 100");return v}
function doc(kind,v){const t=T[kind];const lines=String(v.items).split("\n").map(x=>x.trim()).filter(x=>x!=="");if(!lines.length)throw new Error("Add at least one item, one per line: description | quantity | price");if(lines.length>100)throw new Error("Up to 100 items");
 const sym=String(v.cur);let sub=0n;const out=[];
 lines.forEach((l,i)=>{const p=l.split("|");if(p.length!==3)throw new Error("Line "+(i+1)+": use description | quantity | price");const d=p[0].trim();if(!d)throw new Error("Line "+(i+1)+": description is empty");
  const qm=p[1].trim().match(/^(\d{1,6})(?:\.(\d{1,3}))?$/);if(!qm)throw new Error("Line "+(i+1)+": quantity must be a number like 2 or 1.5");const pm=p[2].trim().match(/^(\d{1,7})(?:\.(\d{1,2}))?$/);if(!pm)throw new Error("Line "+(i+1)+": price must be a number like 19.99");
  const qm_=BigInt(qm[1])*1000n+BigInt((qm[2]||"").padEnd(3,"0")||"0"),pc=BigInt(pm[1])*100n+BigInt((pm[2]||"").padEnd(2,"0")||"0");const lt=rh(qm_*pc,1000n);sub+=lt;
  const qd=(qm_/1000n).toString()+((qm_%1000n)?"."+(qm_%1000n).toString().padStart(3,"0").replace(/0+$/,""):"");out.push(d+" | "+qd+" x "+mon(pc,sym)+" = "+mon(lt,sym))});
 const db=bps(v.disc,"Discount"),tb=bps(v.tax,"Tax");const dc=rh(sub*db,10000n),tx=rh((sub-dc)*tb,10000n),tot=sub-dc+tx;
 const head=[t[0]];const add=(l,x)=>{x=String(x).trim();if(x)head.push(l+": "+x)};add(t[1],v.no);add("Date",v.date);add("From",v.from);add("To",v.to);
 let d=head.join("\n")+"\n\n"+out.join("\n")+"\n\nSubtotal: "+mon(sub,sym)+"\nDiscount ("+pct(db)+"%): -"+mon(dc,sym)+"\nTax ("+pct(tb)+"%): "+mon(tx,sym)+"\nTotal: "+mon(tot,sym);const nt=String(v.notes).trim();if(nt)d+="\n\nNotes: "+nt;
 return{document:d,subtotal:mon(sub,sym),discount:"-"+mon(dc,sym),tax:mon(tx,sym),total:mon(tot,sym),count:lines.length}}
const CALC={};for(const k of Object.keys(T))CALC[k]=v=>{try{return doc(k,v)}catch(e){return E(e.message)}};
function compute(kind,v){return CALC[kind](v)}
'''
def S(n,l,opts,d):return inp(n,l,d,'select',opts)
CUR=[('$','$ Dollar'),('\u20ac','\u20ac Euro'),('\u00a3','\u00a3 Pound'),('\u20b9','\u20b9 Rupee'),('\u00a5','\u00a5 Yen / Yuan'),('','No symbol')]
ITEMS='Design work | 10 | 45.00\nHosting (monthly) | 1 | 12.50\nDomain | 2 | 9.99'
def F(nolabel,no):
    return [inp('no',nolabel,no),inp('date','Date','2026-12-04'),inp('from','From',''),inp('to','To',''),inp('items','Items (description | quantity | price, one per line)',ITEMS,'area'),S('cur','Currency',CUR,'$'),inp('disc','Discount %','0'),inp('tax','Tax %','18'),inp('notes','Notes (optional)','','area')]
OUT=[('document','Document'),('subtotal','Subtotal'),('discount','Discount'),('tax','Tax'),('total','Total'),('count','Items')]
CA=[
 ('invoice-generator','Invoice Generator','invoice','Add up items, discount and tax, and get a plain-text invoice you can copy.',F('Invoice no','INV-001'),OUT,'Business'),
 ('receipt-generator','Receipt Generator','receipt','Make a plain-text receipt with line totals, discount and tax.',F('Receipt no','R-001'),OUT,'Business'),
 ('quote-generator','Quote Generator','quote','Write a price quote with line totals, discount and tax.',F('Quote no','Q-001'),OUT,'Business'),
 ('purchase-order-generator','Purchase Order Generator','po','Make a purchase order with line totals, discount and tax.',F('PO no','PO-001'),OUT,'Business'),
 ('proforma-invoice-generator','Proforma Invoice Generator','proforma','Make a proforma invoice before the sale is final.',F('Proforma no','PF-001'),OUT,'Business'),
 ('bill-generator','Bill Generator','bill','Make a simple bill with line totals, discount and tax.',F('Bill no','B-001'),OUT,'Business'),
]
rows=[];meta=[]
for slug,name,kind,desc,fields,out,cat in CA:
    path='business/%s.html'%slug;h=head(name,desc,path,name)
    body='''<main>
<p><a href="../index.html">&larr; All tools</a></p>
<h1>%s</h1>
<p class="mu">%s Runs in your browser; nothing is uploaded.</p>
<div class="row" style="flex-wrap:wrap;gap:12px">%s</div>
<p id="st" class="mu" role="status" aria-live="polite"></p>
<dl id="res"></dl>
<footer class="mu"><p>Related: <a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script></body></html>
'''%(html.escape(name),html.escape(desc),''.join(fields),JSCALC.replace('%KIND%',json.dumps(kind)).replace('%OUT%',json.dumps(out)).replace('%LIB%',nums))
    open(ROOT+'/'+path,'w').write(h+body);rows.append([path,name,cat,desc]);meta.append(['ca','business/'+slug,kind,[x.split('name="')[1].split('"')[0] for x in fields]])
json.dump(meta,open('/tmp/pw/biz-pages.json','w'))
print(register(rows),'registered')
