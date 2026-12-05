import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *

HELPERS=r"""const E=m=>({error:m});
const rh=(n,d)=>(2n*n+d)/(2n*d);
const grp=s=>s.replace(/\B(?=(\d{3})+(?!\d))/g,",");
const mon=(c,sym)=>{const neg=c<0n;const a=neg?-c:c;return (neg?"-":"")+sym+grp((a/100n).toString())+"."+(a%100n).toString().padStart(2,"0")};
const qdisp=q=>{const i=q/1000n,f=(q%1000n).toString().padStart(3,"0").replace(/0+$/,"");return i.toString()+(f?"."+f:"")};
"""

SKELE=r"""
const fmt=x=>x===null?"n/a":typeof x==="number"?String(Number(x.toPrecision(12))):String(x);
function vals(){const v={};document.querySelectorAll(".f").forEach(e=>{v[e.name]=e.value});return v}
window.__calc={compute:(k,v)=>compute(k,v),kind:KIND,vals};
function run(){const r=compute(KIND,vals());const o=$("res");
 if(r.error){o.innerHTML="";$("st").textContent=r.error;return}$("st").textContent="";
 o.innerHTML=OUT.map(([k,l])=>"<dt>"+l+"</dt><dd data-k=\""+k+"\">"+fmt(r[k]).replace(/&/g,"&amp;").replace(/</g,"&lt;")+"</dd>").join("")}
document.querySelectorAll(".f").forEach(e=>{e.addEventListener("input",run);e.addEventListener("change",run)});run()})();"""

EXP_FN=r"""function doc(v){const lines=String(v.exp).split("\n").map(x=>x.trim()).filter(x=>x!=="");if(!lines.length)throw new Error("Add at least one expense, one per line: description | category | amount");if(lines.length>100)throw new Error("Up to 100 expenses");
 const sym=String(v.cur);const cats=[];const sums={};let tot=0n;const out=[];
 lines.forEach((l,i)=>{const p=l.split("|");if(p.length!==3)throw new Error("Line "+(i+1)+": use description | category | amount");
  const d=p[0].trim();if(!d)throw new Error("Line "+(i+1)+": description is empty");
  const c=p[1].trim()||"General";
  const am=p[2].trim().match(/^(\d{1,7})(?:\.(\d{1,2}))?$/);if(!am)throw new Error("Line "+(i+1)+": amount must be a number like 19.99");
  const ac=BigInt(am[1])*100n+BigInt((am[2]||"").padEnd(2,"0")||"0");
  if(!(c in sums)){cats.push(c);sums[c]=0n}
  sums[c]+=ac;tot+=ac;
  out.push(d+" ("+c+"): "+mon(ac,sym))});
 const head=["EXPENSE REPORT"];const add=(l,x)=>{x=String(x).trim();if(x)head.push(l+": "+x)};add("Employee",v.emp);add("Report no",v.no);add("Date",v.date);
 let d=head.join("\n")+"\n\n"+out.join("\n")+"\n\nBy category:\n"+cats.map(c=>c+": "+mon(sums[c],sym)).join("\n")+"\n\nTotal: "+mon(tot,sym);const nt=String(v.notes).trim();if(nt)d+="\n\nNotes: "+nt;
 return{document:d,total:mon(tot,sym),count:lines.length,categories:cats.length}}
function compute(kind,v){if(kind!=="expense")return E("Unknown kind");try{return doc(v)}catch(e){return E(e.message)}}
"""

PACK_FN=r"""function doc(v){const lines=String(v.items).split("\n").map(x=>x.trim()).filter(x=>x!=="");if(!lines.length)throw new Error("Add at least one item, one per line: description | quantity");if(lines.length>200)throw new Error("Up to 200 items");
 let units=0n;const out=[];
 lines.forEach((l,i)=>{const p=l.split("|");if(p.length!==2)throw new Error("Line "+(i+1)+": use description | quantity");
  const d=p[0].trim();if(!d)throw new Error("Line "+(i+1)+": description is empty");
  const qm=p[1].trim().match(/^(\d{1,6})(?:\.(\d{1,3}))?$/);if(!qm)throw new Error("Line "+(i+1)+": quantity must be a number like 2 or 1.5");
  const q=BigInt(qm[1])*1000n+BigInt((qm[2]||"").padEnd(3,"0")||"0");units+=q;
  out.push(d+" | "+qdisp(q))});
 const head=["PACKING SLIP"];const add=(l,x)=>{x=String(x).trim();if(x)head.push(l+": "+x)};add("Slip no",v.no);add("Date",v.date);add("Order no",v.order);add("From",v.from);add("To",v.to);
 let d=head.join("\n")+"\n\n"+out.join("\n")+"\n\nTotal items: "+lines.length+"\nTotal units: "+qdisp(units);const nt=String(v.notes).trim();if(nt)d+="\n\nNotes: "+nt;
 return{document:d,count:lines.length,units:qdisp(units)}}
function compute(kind,v){if(kind!=="packing")return E("Unknown kind");try{return doc(v)}catch(e){return E(e.message)}}
"""

def w(slug,name,desc,kind,out,fn,body,rel):
    path='business/%s.html'%slug;h=head(name,desc,path,name)
    js='(function(){"use strict";const KIND="%s";const OUT=%s;const $=id=>document.getElementById(id);\n%s%s%s'%(kind,out,HELPERS,fn,SKELE)
    page=h+'''<main>
<p><a href="../index.html">&larr; All tools</a></p>
<h1>%s</h1>
<p class="mu">%s Runs in your browser; nothing is uploaded.</p>
%s
<p id="st" class="mu" role="status" aria-live="polite"></p>
<dl id="res"></dl>
<footer class="mu"><p>Related: %s<a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script></body></html>
'''%(html.escape(name),html.escape(desc),body,rel,js)
    open(ROOT+'/'+path,'w').write(page);return [path,name,'Business',desc]

CUR='<option value="$" selected>$ Dollar</option><option value="\u20ac">\u20ac Euro</option><option value="\u00a3">\u00a3 Pound</option><option value="\u20b9">\u20b9 Rupee</option><option value="\u00a5">\u00a5 Yen / Yuan</option><option value="">No symbol</option>'
rows=[]
rows.append(w('expense-report','Expense Report','Add expenses by category and get a plain-text expense report with category subtotals.','expense','[["document", "Document"], ["total", "Total"], ["count", "Expenses"], ["categories", "Categories"]]',EXP_FN,
 '<div class="row" style="flex-wrap:wrap;gap:12px"><label>Employee <input class="f" name="emp" value="" autocomplete="off"></label><label>Report no <input class="f" name="no" value="EXP-001" autocomplete="off"></label><label>Date <input class="f" name="date" value="2026-12-05" autocomplete="off"></label><label>Expenses (description | category | amount, one per line)<br><textarea class="f" name="exp" rows="4" spellcheck="false">Taxi to airport | Travel | 32.50\nHotel (2 nights) | Lodging | 240.00\nTeam lunch | Meals | 58.75</textarea></label><label>Currency <select class="f" name="cur">'+CUR+'</select></label><label>Notes (optional)<br><textarea class="f" name="notes" rows="4" spellcheck="false"></textarea></label></div>',
 '<a href="invoice-generator.html">Invoice Generator</a> &middot; '))
rows.append(w('packing-slip','Packing Slip','List shipped items and quantities, and get a plain-text packing slip.','packing','[["document", "Document"], ["count", "Items"], ["units", "Total units"]]',PACK_FN,
 '<div class="row" style="flex-wrap:wrap;gap:12px"><label>Slip no <input class="f" name="no" value="PKS-001" autocomplete="off"></label><label>Date <input class="f" name="date" value="2026-12-05" autocomplete="off"></label><label>Order no <input class="f" name="order" value="" autocomplete="off"></label><label>From <input class="f" name="from" value="" autocomplete="off"></label><label>To <input class="f" name="to" value="" autocomplete="off"></label><label>Items (description | quantity, one per line)<br><textarea class="f" name="items" rows="4" spellcheck="false">Blue t-shirt (M) | 4\nBlue t-shirt (L) | 2\nGift box | 1</textarea></label><label>Notes (optional)<br><textarea class="f" name="notes" rows="4" spellcheck="false"></textarea></label></div>',
 '<a href="purchase-order-generator.html">Purchase Order Generator</a> &middot; '))
print(register(rows),'registered')

# alias stubs for truncated/missing jellykit slugs
import os,json
M={'proforma-invoic':'business/proforma-invoice-generator','purchase-order':'business/purchase-order-generator','invoice-hours':'business/invoice-generator'}
os.makedirs(ROOT+'/a',exist_ok=True);made=[]
for slug,t in M.items():
    assert os.path.exists('%s/%s.html'%(ROOT,t)),t
    if os.path.exists('%s/a/%s.html'%(ROOT,slug)):continue
    u='../%s.html'%t
    open('%s/a/%s.html'%(ROOT,slug),'w').write('<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Redirecting to %s</title><meta name="robots" content="noindex"><link rel="canonical" href="https://abhishekpushp07-debug.github.io/AItools/%s.html"><meta http-equiv="refresh" content="0; url=%s"><script>location.replace(%s)</script></head><body><p>This tool lives at <a href="%s">%s</a>.</p></body></html>\n'%(html.escape(slug),t,u,json.dumps(u),u,html.escape(t)))
    made.append(slug)
print('stubs',made)
