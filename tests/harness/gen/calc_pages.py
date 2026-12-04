import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
UNITS={
 'length':[('mm','Millimetre',0.001),('cm','Centimetre',0.01),('m','Metre',1),('km','Kilometre',1000),('in','Inch',0.0254),('ft','Foot',0.3048),('yd','Yard',0.9144),('mi','Mile',1609.344),('nmi','Nautical mile',1852)],
 'weight':[('mg','Milligram',1e-6),('g','Gram',0.001),('kg','Kilogram',1),('t','Tonne',1000),('oz','Ounce',0.028349523125),('lb','Pound',0.45359237),('st','Stone',6.35029318)],
 'speed':[('ms','Metres per second',1),('kmh','Kilometres per hour',1000/3600),('mph','Miles per hour',0.44704),('kn','Knots',1852/3600),('fts','Feet per second',0.3048)],
 'area':[('mm2','Square millimetre',1e-6),('cm2','Square centimetre',1e-4),('m2','Square metre',1),('km2','Square kilometre',1e6),('ha','Hectare',1e4),('in2','Square inch',0.00064516),('ft2','Square foot',0.09290304),('yd2','Square yard',0.83612736),('ac','Acre',4046.8564224),('mi2','Square mile',2589988.110336)],
 'volume':[('ml','Millilitre',0.001),('l','Litre',1),('m3','Cubic metre',1000),('tsp','Teaspoon (US)',0.00492892159375),('tbsp','Tablespoon (US)',0.01478676478125),('floz','Fluid ounce (US)',0.0295735295625),('cup','Cup (US)',0.2365882365),('pt','Pint (US)',0.473176473),('qt','Quart (US)',0.946352946),('gal','Gallon (US)',3.785411784)],
 'bytes':[('bit','Bit',0.125),('B','Byte',1),('KB','Kilobyte (1000)',1000),('MB','Megabyte',1e6),('GB','Gigabyte',1e9),('TB','Terabyte',1e12),('KiB','Kibibyte (1024)',1024),('MiB','Mebibyte',1048576),('GiB','Gibibyte',2**30),('TiB','Tebibyte',2**40)],
}
UNITS['temperature']=[('C','Celsius',0),('F','Fahrenheit',0),('K','Kelvin',0),('R','Rankine',0)]
json.dump(UNITS,open('/tmp/pw/units.json','w'))
JSLIB=r'''
const UNITS=%UNITS%;
const num=s=>{s=String(s).trim();if(s==="")return NaN;const n=Number(s);return Number.isFinite(n)?n:NaN};
const intStr=s=>/^-?\d+$/.test(String(s).trim())?BigInt(String(s).trim()):null;
const E=m=>({error:m});
const ONES=["zero","one","two","three","four","five","six","seven","eight","nine","ten","eleven","twelve","thirteen","fourteen","fifteen","sixteen","seventeen","eighteen","nineteen"];
const TENS=["","","twenty","thirty","forty","fifty","sixty","seventy","eighty","ninety"];
function below1000(n){let o=[];if(n>=100){o.push(ONES[Math.floor(n/100)]+" hundred");n%=100}
 if(n>=20){o.push(TENS[Math.floor(n/10)]+(n%10?"-"+ONES[n%10]:""))}else if(n>0||!o.length)o.push(ONES[n]);return o.join(" ")}
function words(b){if(b===0n)return"zero";let neg=b<0n;if(neg)b=-b;const S=["","thousand","million","billion","trillion"];const parts=[];let i=0;
 while(b>0n){const c=Number(b%1000n);if(c)parts.unshift(below1000(c)+(S[i]?" "+S[i]:""));b/=1000n;i++}return(neg?"minus ":"")+parts.join(" ")}
const ROM=[[1000,"M"],[900,"CM"],[500,"D"],[400,"CD"],[100,"C"],[90,"XC"],[50,"L"],[40,"XL"],[10,"X"],[9,"IX"],[5,"V"],[4,"IV"],[1,"I"]];
function conv(kind,v){const t=UNITS[kind],f=t.find(u=>u[0]===v.from),g=t.find(u=>u[0]===v.to);const x=num(v.value);if(isNaN(x)||!f||!g)return E("Enter a valid number");
 if(kind==="temperature"){let k;switch(v.from){case"C":k=x+273.15;break;case"F":k=(x-32)*5/9+273.15;break;case"K":k=x;break;default:k=x*5/9}
  let r;switch(v.to){case"C":r=k-273.15;break;case"F":r=(k-273.15)*9/5+32;break;case"K":r=k;break;default:r=k*9/5}return{result:r}}
 return{result:x*f[2]/g[2]}}
const CALC={
 percent(v){const x=num(v.x),y=num(v.y);if(isNaN(x)||isNaN(y))return E("Enter two numbers");return{of:x*y/100,is:y===0?null:x/y*100}},
 pchange(v){const a=num(v.a),b=num(v.b);if(isNaN(a)||isNaN(b))return E("Enter two numbers");return{change:a===0?null:(b-a)/Math.abs(a)*100,diff:b-a}},
 gcdlcm(v){let a=intStr(v.a),b=intStr(v.b);if(a===null||b===null)return E("Enter two whole numbers");a=a<0n?-a:a;b=b<0n?-b:b;let x=a,y=b;while(y){[x,y]=[y,x%y]}return{gcd:x.toString(),lcm:(a===0n||b===0n)?"0":(a/x*b).toString()}},
 factorial(v){const n=intStr(v.n);if(n===null||n<0n||n>1000n)return E("Enter a whole number from 0 to 1000");let r=1n;for(let i=2n;i<=n;i++)r*=i;const s=r.toString();return{result:s,digits:s.length}},
 prime(v){const s=String(v.n).trim();if(!/^\d+$/.test(s)||Number(s)>1e12)return E("Enter a whole number from 0 to 1,000,000,000,000");let n=Number(s);if(n<2)return{prime:"No",factors:"none"};const f=[];let m=n;for(let p=2;p*p<=m;p+=(p===2?1:2)){while(m%p===0){f.push(p);m/=p}}if(m>1)f.push(m);return{prime:f.length===1?"Yes":"No",factors:f.join(" x ")}},
 average(v){const p=String(v.list).split(/[\s,;]+/).filter(Boolean);if(!p.length)return E("Enter some numbers");const a=p.map(num);if(a.some(isNaN))return E("Only numbers, separated by commas, spaces or new lines");let sum=0;for(const x of a)sum+=x;const s=[...a].sort((x,y)=>x-y),h=s.length>>1;return{count:a.length,sum,mean:sum/a.length,median:s.length%2?s[h]:(s[h-1]+s[h])/2,min:s[0],max:s[s.length-1]}},
 discount(v){const p=num(v.price),d=num(v.pct);if(isNaN(p)||isNaN(d))return E("Enter price and discount");const saved=p*d/100;return{saved,final:p-saved}},
 tip(v){const b=num(v.bill),t=num(v.tip),n=num(v.people);if(isNaN(b)||isNaN(t)||!Number.isInteger(n)||n<1)return E("Enter bill, tip % and a whole number of people (1 or more)");const tip=b*t/100,total=b+tip;return{tip,total,per:total/n}},
 simple(v){const p=num(v.p),r=num(v.r),t=num(v.t);if(isNaN(p)||isNaN(r)||isNaN(t))return E("Enter principal, rate and years");const i=p*r*t/100;return{interest:i,total:p+i}},
 compound(v){const p=num(v.p),r=num(v.r),t=num(v.t),n=num(v.n);if(isNaN(p)||isNaN(r)||isNaN(t)||!Number.isInteger(n)||n<1)return E("Enter principal, rate, years and a whole number of compounding periods per year");const total=p*Math.pow(1+r/100/n,n*t);return{total,interest:total-p}},
 loan(v){const p=num(v.p),r=num(v.r),m=num(v.m);if(isNaN(p)||isNaN(r)||!Number.isInteger(m)||m<1)return E("Enter amount, yearly rate and whole months (1 or more)");const i=r/1200;const emi=i===0?p/m:p*i*Math.pow(1+i,m)/(Math.pow(1+i,m)-1);const total=emi*m;return{emi,total,interest:total-p}},
 cagr(v){const s=num(v.s),e=num(v.e),y=num(v.y);if(!(s>0)||!(e>0)||!(y>0))return E("Start value, end value and years must all be above 0");return{cagr:(Math.pow(e/s,1/y)-1)*100}},
 rule72(v){const r=num(v.r);if(!(r>0))return E("Enter a rate above 0");return{simple:72/r,exact:Math.LN2/Math.log(1+r/100)}},
 bmi(v){const w=num(v.kg),h=num(v.cm);if(!(w>0)||!(h>0))return E("Enter weight and height above 0");const b=w/((h/100)*(h/100));return{bmi:b,category:b<18.5?"Underweight":b<25?"Normal":b<30?"Overweight":"Obese"}},
 roman(v){const s=String(v.n).trim();if(v.dir==="dec"){const u=s.toUpperCase();if(!u||!/^M{0,3}(CM|CD|D?C{0,3})(XC|XL|L?X{0,3})(IX|IV|V?I{0,3})$/.test(u))return E("Not a valid Roman numeral (I to MMMCMXCIX)");let n=0,i=0;for(const [val,sym] of ROM){while(u.startsWith(sym,i)){n+=val;i+=sym.length}}return{result:n}}
  if(!/^\d+$/.test(s)||Number(s)<1||Number(s)>3999)return E("Enter a whole number from 1 to 3999");let n=Number(s),o="";for(const [val,sym] of ROM){while(n>=val){o+=sym;n-=val}}return{result:o}},
 words(v){const s=String(v.n).trim();if(!/^-?\d{1,15}$/.test(s))return E("Enter a whole number up to 15 digits");return{result:words(BigInt(s))}},
};
function compute(kind,v){return UNITS[kind]?conv(kind,v):CALC[kind](v)}
'''
JS=r'''(function(){"use strict";const KIND=%KIND%;const OUT=%OUT%;const $=id=>document.getElementById(id);
%LIB%
const fmt=x=>x===null?"n/a":typeof x==="number"?String(Number(x.toPrecision(12))):String(x);
function vals(){const v={};document.querySelectorAll(".f").forEach(e=>{v[e.name]=e.value});return v}
window.__calc={compute:(k,v)=>compute(k,v),kind:KIND,vals};
function run(){const r=compute(KIND,vals());const o=$("res");
 if(r.error){o.innerHTML="";$("st").textContent=r.error;return}$("st").textContent="";
 o.innerHTML=OUT.map(([k,l])=>"<dt>"+l+"</dt><dd data-k=\""+k+"\">"+fmt(r[k]).replace(/&/g,"&amp;").replace(/</g,"&lt;")+"</dd>").join("")}
document.querySelectorAll(".f").forEach(e=>{e.addEventListener("input",run);e.addEventListener("change",run)});run()})();'''
def inp(n,l,d,typ='text',opts=None):
    if typ=='select':
        return '<label>%s <select class="f" name="%s">%s</select></label>'%(l,n,''.join('<option value="%s"%s>%s</option>'%(v,' selected' if v==d else '',t) for v,t in opts))
    if typ=='area':return '<label>%s<br><textarea class="f" name="%s" rows="4" spellcheck="false">%s</textarea></label>'%(l,n,html.escape(d))
    return '<label>%s <input class="f" name="%s" value="%s" inputmode="decimal" autocomplete="off"></label>'%(l,n,html.escape(d))
T=[]
for k,nm,a,b,dv in [('length','Length Converter','m','ft','10'),('weight','Weight Converter','kg','lb','10'),('temperature','Temperature Converter','C','F','25'),('speed','Speed Converter','kmh','mph','100'),('area','Area Converter','m2','ft2','10'),('volume','Volume Converter','l','gal','10'),('bytes','Bytes Converter','MB','MiB','100')]:
    o=[(u[0],u[1]) for u in UNITS[k]]
    T.append((k+'-converter',nm,k,'Convert between %s units.'%k if k!='bytes' else 'Convert between bits, bytes and decimal or binary multiples.',
      [inp('value','Value',dv),inp('from','From',a,'select',o),inp('to','To',b,'select',o)],[('result','Result')]))
T+=[
 ('percentage-calculator','Percentage Calculator','percent','Find X% of Y and what percent X is of Y.',[inp('x','X','20'),inp('y','Y','150')],[('of','X% of Y'),('is','X is what % of Y')]),
 ('percentage-change','Percentage Change Calculator','pchange','Percent increase or decrease from one value to another.',[inp('a','From','80'),inp('b','To','100')],[('change','Change (%)'),('diff','Difference')]),
 ('gcd-lcm','GCD and LCM Calculator','gcdlcm','Greatest common divisor and least common multiple of two whole numbers.',[inp('a','A','48'),inp('b','B','18')],[('gcd','GCD'),('lcm','LCM')]),
 ('factorial-calculator','Factorial Calculator','factorial','Exact n! for n up to 1000.',[inp('n','n','20')],[('result','n!'),('digits','Digits')]),
 ('prime-checker','Prime Number Checker','prime','Check if a number is prime and see its prime factors.',[inp('n','Number','97')],[('prime','Prime?'),('factors','Prime factors')]),
 ('average-calculator','Average Calculator','average','Mean, median, min, max, sum and count of a list of numbers.',[inp('list','Numbers (comma, space or new line separated)','4, 8, 15, 16, 23, 42','area')],[('count','Count'),('sum','Sum'),('mean','Mean'),('median','Median'),('min','Min'),('max','Max')]),
 ('discount-calculator','Discount Calculator','discount','Price after a percentage discount.',[inp('price','Price','2499'),inp('pct','Discount %','15')],[('saved','You save'),('final','Final price')]),
 ('tip-calculator','Tip Calculator','tip','Tip, total and per-person split.',[inp('bill','Bill','1850'),inp('tip','Tip %','10'),inp('people','People','4')],[('tip','Tip'),('total','Total'),('per','Per person')]),
 ('simple-interest','Simple Interest Calculator','simple','Simple interest: principal x rate x years.',[inp('p','Principal','100000'),inp('r','Rate % per year','7.5'),inp('t','Years','3')],[('interest','Interest'),('total','Total amount')]),
 ('compound-interest','Compound Interest Calculator','compound','Final amount with compounding n times per year.',[inp('p','Principal','100000'),inp('r','Rate % per year','7.5'),inp('t','Years','5'),inp('n','Times compounded per year','12')],[('total','Final amount'),('interest','Interest earned')]),
 ('emi-calculator','EMI Calculator','loan','Monthly instalment, total payment and interest for a loan.',[inp('p','Loan amount','1000000'),inp('r','Rate % per year','8.5'),inp('m','Months','120')],[('emi','Monthly EMI'),('total','Total payment'),('interest','Total interest')]),
 ('loan-calculator','Loan Calculator','loan','Monthly payment, total cost and interest for a fixed-rate loan.',[inp('p','Loan amount','250000'),inp('r','Rate % per year','6.5'),inp('m','Months','60')],[('emi','Monthly payment'),('total','Total payment'),('interest','Total interest')]),
 ('cagr-calculator','CAGR Calculator','cagr','Compound annual growth rate between two values.',[inp('s','Start value','10000'),inp('e','End value','25000'),inp('y','Years','5')],[('cagr','CAGR (%)')]),
 ('rule-of-72','Rule of 72 Calculator','rule72','Years to double your money at a given rate.',[inp('r','Rate % per year','8')],[('simple','Rule of 72 (years)'),('exact','Exact (years)')]),
 ('bmi-calculator','BMI Calculator','bmi','Body mass index from weight and height.',[inp('kg','Weight (kg)','70'),inp('cm','Height (cm)','175')],[('bmi','BMI'),('category','Category')]),
 ('roman-numerals','Roman Numeral Converter','roman','Convert numbers 1 to 3999 to Roman numerals and back.',[inp('dir','Direction','enc','select',[('enc','Number to Roman'),('dec','Roman to number')]),inp('n','Value','2026')],[('result','Result')]),
 ('number-to-words','Number to Words','words','Write a whole number in English words.',[inp('n','Number','1234567')],[('result','In words')]),
]
rows=[]
for slug,name,kind,desc,fields,out in T:
    path='util/%s.html'%slug;h=head(name,desc,path,name)
    body='''<main>
<p><a href="../index.html">&larr; All tools</a></p>
<h1>%s</h1>
<p class="mu">%s Runs in your browser; nothing is uploaded.</p>
<div class="row" style="flex-wrap:wrap;gap:12px">%s</div>
<p id="st" class="mu" role="status" aria-live="polite"></p>
<dl id="res"></dl>
<footer class="mu"><p>Related: <a href="unit-converter.html">Unit Converter</a> &middot; <a href="date-calculator.html">Date Calculator</a> &middot; <a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script></body></html>
'''%(html.escape(name),html.escape(desc),''.join(fields),JS.replace('%KIND%',json.dumps(kind)).replace('%OUT%',json.dumps(out)).replace('%LIB%',JSLIB.replace('%UNITS%',json.dumps(UNITS))))
    open(ROOT+'/'+path,'w').write(h+body);rows.append([path,name,'Utilities',desc])
json.dump([[r[0].split('/')[1][:-5],t[2],[f.split('name="')[1].split('"')[0] for f in t[4]]] for r,t in zip(rows,T)],open('/tmp/pw/calc-pages.json','w'))
print(register(rows),'registered')
