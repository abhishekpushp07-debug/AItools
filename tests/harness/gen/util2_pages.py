import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
JSE=open('/tmp/pw/gen/skel_enc.txt').read().replace('.addEventListener("change",run)','.addEventListener("input",run)')
JSC=open('/tmp/pw/gen/skel.txt').read()
exec(JSE.replace('JS=r','JSENC=r',1).replace("\nJS=","\nJSENC=")) if False else None
ns={};exec(JSE,{},ns);JSENC=ns['JS']
ns={};exec(JSC,{'html':html,'json':json},ns);JSCALC=ns['JS'];inp=ns['inp']
nums=r'''
const num=s=>{s=String(s).trim();if(s==="")return NaN;const n=Number(s);return Number.isFinite(n)?n:NaN};
const E=m=>({error:m});
const gcd=(a,b)=>b?gcd(b,a%b):a;
const INT=x=>Number.isInteger(x);
const p2=x=>String(x).padStart(2,"0");
const hmsf=t=>{const n=t<0,a=Math.abs(t),h=Math.floor(a/3600),m=Math.floor(a%3600/60),s=a%60;return (n?"-":"")+h+":"+p2(m)+":"+p2(s)};
const fr=(n,d)=>{const g=gcd(Math.abs(n),d);n/=g;d/=g;return[n,d]};
const CALC={
 ratio(v){const a=num(v.a),b=num(v.b);if(!(INT(a)&&a>0&&INT(b)&&b>0))return E("Enter two whole numbers above 0");const g=gcd(a,b);return{ratio:(a/g)+":"+(b/g),dec:a/b}},
 proportion(v){const a=num(v.a),b=num(v.b),c=num(v.c);if([a,b,c].some(isNaN))return E("Enter three numbers");if(v.mode==="inverse"){if(c===0)return E("The third number cannot be 0");return{x:a*b/c}}if(a===0)return E("The first number cannot be 0");return{x:b*c/a}},
 time(v){const x=["h1","m1","s1","h2","m2","s2"].map(k=>num(v[k]));if(x.some(y=>!(INT(y)&&y>=0)))return E("Enter whole numbers of 0 or more");const t1=3600*x[0]+60*x[1]+x[2],t2=3600*x[3]+60*x[4]+x[5];const t=v.op==="sub"?t1-t2:t1+t2;return{total:t,hms:hmsf(t),hours:t/3600}},
 duration(v){const f=s=>{const m=/^(\d{1,2}):(\d{2})$/.exec(String(s).trim());if(!m||+m[1]>23||+m[2]>59)return NaN;return +m[1]*60+ +m[2]};const a=f(v.start),b=f(v.end);if(isNaN(a)||isNaN(b))return E("Use times like 09:30 or 18:05");const m=((b-a)%1440+1440)%1440;return{minutes:m,hm:Math.floor(m/60)+"h "+(m%60)+"m",hours:m/60}},
 resolution(v){const w=num(v.w),h=num(v.h),s=num(v.scale);if(!(INT(w)&&w>0&&INT(h)&&h>0&&s>0))return E("Enter width, height and a scale above 0");const g=gcd(w,h);return{w2:Math.floor(w*s/100+0.5),h2:Math.floor(h*s/100+0.5),mp:w*h/1e6,ratio:(w/g)+":"+(h/g)}},
 sip(v){const P=num(v.p),r=num(v.rate),y=num(v.years);if(!(P>0)||!(r>=0)||!(y>0))return E("Enter a monthly amount, rate (0 or more) and years above 0");const m=Math.floor(y*12+0.5);if(m<1)return E("Enter at least one month");const i=r/1200;const fv=i===0?P*m:P*(Math.pow(1+i,m)-1)/i*(1+i);return{invested:P*m,fv:fv,gain:fv-P*m}},
 inflation(v){const a=num(v.amount),r=num(v.rate),y=num(v.years);if(isNaN(a)||!(r>-100)||!(y>=0))return E("Enter an amount, a rate above -100 and years of 0 or more");const f=Math.pow(1+r/100,y);return{future:a*f,power:a/f}},
 savings(v){const g=num(v.goal),c=num(v.current),d=num(v.dep),r=num(v.rate);if(!(g>0)||!(c>=0)||!(d>=0)||!(r>=0))return E("Enter a goal above 0 and amounts of 0 or more");let b=c,m=0;const i=r/1200;while(b<g&&m<1200){b=b*(1+i)+d;m++}if(b<g)return E("The goal is not reached within 100 years");return{months:m,final:b}},
 unitprice(v){const a=num(v.p1),b=num(v.q1),c=num(v.p2),d=num(v.q2);if(!(a>0&&b>0&&c>0&&d>0))return E("Enter prices and quantities above 0");const u1=a/b,u2=c/d;const l=a*d,r=c*b;return{u1:u1,u2:u2,cheaper:l<r?"A":r<l?"B":"same",saving:Math.abs(u1-u2)/Math.max(u1,u2)*100}},
 weighted(v){const x=String(v.values).split(/[\s,;]+/).filter(Boolean).map(num),w=String(v.weights).split(/[\s,;]+/).filter(Boolean).map(num);if(!x.length||x.length!==w.length||x.some(isNaN)||w.some(y=>isNaN(y)||y<0))return E("Enter the same number of values and weights (weights 0 or more)");let sw=0,sp=0;for(let i=0;i<x.length;i++){sw+=w[i];sp+=x[i]*w[i]}if(!(sw>0))return E("Weights must add up to more than 0");return{avg:sp/sw,wsum:sw}},
 exponent(v){const b=num(v.base),e=num(v.exp);if(isNaN(b)||isNaN(e))return E("Enter a base and an exponent");const r=Math.pow(b,e);if(!Number.isFinite(r))return E("The result is not a finite real number");return{result:r}},
 logarithm(v){const x=num(v.x),b=num(v.base);if(!(x>0)||!(b>0)||b===1)return E("Enter x above 0 and a base above 0 that is not 1");return{log:Math.log(x)/Math.log(b),ln:Math.log(x),log10:Math.log10(x),log2:Math.log2(x)}},
 modulo(v){const a=num(v.a),n=num(v.n);if(!(INT(a)&&INT(n))||n===0||Math.abs(a)>1e12||Math.abs(n)>1e12)return E("Enter two whole numbers (the divisor cannot be 0)");return{trunc:a%n,mod:((a%n)+n)%n,quot:Math.floor(a/n)}},
 quadratic(v){const a=num(v.a),b=num(v.b),c=num(v.c);if([a,b,c].some(isNaN)||a===0)return E("Enter a, b and c (a cannot be 0)");const d=b*b-4*a*c;if(d>0){const s=Math.sqrt(d);return{disc:d,type:"two real",x1:(-b-s)/(2*a),x2:(-b+s)/(2*a),re:null,im:null}}if(d===0)return{disc:d,type:"one real",x1:-b/(2*a),x2:-b/(2*a),re:null,im:null};return{disc:d,type:"complex",x1:null,x2:null,re:-b/(2*a),im:Math.sqrt(-d)/(2*Math.abs(a))}},
 fraction(v){const x=["n1","d1","n2","d2"].map(k=>num(v[k]));if(x.some(y=>!INT(y)||Math.abs(y)>1e7)||x[1]===0||x[3]===0)return E("Enter whole numbers (denominators cannot be 0)");let [n1,d1,n2,d2]=x;let n,d;
  if(v.op==="add"){n=n1*d2+n2*d1;d=d1*d2}else if(v.op==="sub"){n=n1*d2-n2*d1;d=d1*d2}else if(v.op==="mul"){n=n1*n2;d=d1*d2}else{if(n2===0)return E("Cannot divide by zero");n=n1*d2;d=d1*n2}
  if(d<0){n=-n;d=-d}const [a,b]=fr(n,d);const frac=b===1?String(a):a+"/"+b;let mixed=frac;if(b!==1&&Math.abs(a)>=b){const w=Math.floor(Math.abs(a)/b),r=Math.abs(a)%b;mixed=(a<0?"-":"")+w+(r?" "+r+"/"+b:"")}return{frac:frac,mixed:mixed,dec:a/b}},
 splitbill(v){const t=num(v.total),p=num(v.tip),n=num(v.people);if(!(t>=0)||!(p>=0)||!(INT(n)&&n>=1))return E("Enter a bill, a tip % and a whole number of people");const tip=t*p/100,g=t+tip;return{tip:tip,grand:g,per:g/n}},
 mortgage(v){const P=num(v.p),r=num(v.rate),y=num(v.years);if(!(P>0)||!(r>=0)||!(y>0))return E("Enter a loan amount, a rate (0 or more) and years above 0");const n=Math.floor(y*12+0.5);if(n<1)return E("Enter at least one month");const i=r/1200;const e=i===0?P/n:P*i*Math.pow(1+i,n)/(Math.pow(1+i,n)-1);return{emi:e,total:e*n,interest:e*n-P}},
 pace(v){const d=num(v.dist),h=num(v.h),m=num(v.m),s=num(v.s);if(!(d>0)||![h,m,s].every(y=>INT(y)&&y>=0))return E("Enter a distance and a time");const t=3600*h+60*m+s;if(!(t>0))return E("Time must be more than 0");const p=t/d,pr=Math.floor(p+0.5);return{pace:Math.floor(pr/60)+":"+p2(pr%60),secs:p,speed:d/(t/3600)}},
 calorie(v){const age=num(v.age),w=num(v.weight),h=num(v.height),a=num(v.act);if(!(age>0&&w>0&&h>0&&a>0))return E("Enter age, weight and height above 0");const bmr=10*w+6.25*h-5*age+(v.sex==="m"?5:-161);return{bmr:bmr,tdee:bmr*a}},
 fuel(v){const d=num(v.dist),e=num(v.eff),p=num(v.price);if(!(d>=0)||!(e>0)||!(p>=0))return E("Enter distance, efficiency above 0 and price");const l=d/e,c=l*p;return{liters:l,cost:c,perkm:d>0?c/d:null}},
 electricity(v){const w=num(v.watts),h=num(v.hours),d=num(v.days),r=num(v.rate);if(!(w>=0)||!(h>=0&&h<=24)||!(d>=0)||!(r>=0))return E("Enter watts, hours per day (0 to 24), days and a rate");const k=w*h/1000*d;return{kwh:k,cost:k*r}},
 salary(v){const a=num(v.annual),h=num(v.hpw),w=num(v.wpy),d=num(v.dpw);if(!(a>=0)||!(h>0)||!(w>0&&w<=52)||!(d>0&&d<=7))return E("Enter a salary, hours per week, weeks per year (up to 52) and days per week");const wk=a/w;return{monthly:a/12,weekly:wk,daily:wk/d,hourly:wk/h}},
 roi(v){const i=num(v.inv),r=num(v.ret),y=String(v.years).trim()===""?null:num(v.years);if(!(i>0)||!(r>=0)||(y!==null&&!(y>0)))return E("Enter an amount invested above 0 and a return of 0 or more");return{gain:r-i,roi:(r-i)/i*100,annual:y===null?null:(Math.pow(r/i,1/y)-1)*100}},
 freelance(v){const i=num(v.income),e=num(v.exp),h=num(v.hpw),w=num(v.weeks);if(!(i>=0)||!(e>=0)||!(h>0)||!(w>0&&w<=52))return E("Enter income, expenses, billable hours per week and weeks worked (up to 52)");return{hourly:(i+e)/(h*w),hours:h*w,daily8:(i+e)/(h*w)*8}}
};
function compute(kind,v){return CALC[kind](v)}
'''

def S(n,l,opts,d):return inp(n,l,d,'select',opts)
CA=[
 ('ratio-calculator','Ratio Calculator','ratio','Simplify a ratio of two whole numbers.',[inp('a','First','1920'),inp('b','Second','1080')],[('ratio','Simplest ratio'),('dec','First / second')],'Utilities'),
 ('proportion-calculator','Proportion Calculator','proportion','Solve a : b = c : x (direct) or the inverse proportion.',[inp('a','a','4'),inp('b','b','10'),inp('c','c','14'),S('mode','Type',[('direct','Direct'),('inverse','Inverse')],'direct')],[('x','x')],'Utilities'),
 ('time-calculator','Time Calculator','time','Add or subtract two durations in hours, minutes and seconds.',[inp('h1','Hours','2'),inp('m1','Minutes','45'),inp('s1','Seconds','30'),S('op','Operation',[('add','Add'),('sub','Subtract')],'add'),inp('h2','Hours','1'),inp('m2','Minutes','30'),inp('s2','Seconds','45')],[('total','Total seconds'),('hms','H:MM:SS'),('hours','Hours')],'Utilities'),
 ('duration-calculator','Duration Calculator','duration','Time between two clock times, across midnight if needed.',[inp('start','Start (HH:MM)','22:15'),inp('end','End (HH:MM)','06:40')],[('minutes','Minutes'),('hm','Hours and minutes'),('hours','Hours')],'Utilities'),
 ('resolution-calculator','Resolution Calculator','resolution','Scale a screen or image size and see the megapixels.',[inp('w','Width (px)','1920'),inp('h','Height (px)','1080'),inp('scale','Scale %','150')],[('w2','New width'),('h2','New height'),('mp','Megapixels'),('ratio','Aspect ratio')],'Utilities'),
 ('sip-calculator','SIP Calculator','sip','Future value of a monthly investment with compound returns.',[inp('p','Monthly amount','5000'),inp('rate','Expected return % per year','12'),inp('years','Years','10')],[('invested','Total invested'),('fv','Future value'),('gain','Gain')],'Utilities'),
 ('inflation-calculator','Inflation Calculator','inflation','What a price becomes after years of inflation, and what money is worth.',[inp('amount','Amount','1000'),inp('rate','Inflation % per year','6'),inp('years','Years','10')],[('future','Future cost'),('power','Purchasing power today')],'Utilities'),
 ('savings-goal','Savings Goal Calculator','savings','Months needed to reach a savings goal with monthly deposits.',[inp('goal','Goal','500000'),inp('current','Saved so far','50000'),inp('dep','Monthly deposit','10000'),inp('rate','Interest % per year','6')],[('months','Months'),('final','Balance at the end')],'Utilities'),
 ('unit-price','Unit Price Calculator','unitprice','Compare two products by price per unit.',[inp('p1','Price A','120'),inp('q1','Quantity A','500'),inp('p2','Price B','210'),inp('q2','Quantity B','1000')],[('u1','Unit price A'),('u2','Unit price B'),('cheaper','Cheaper'),('saving','Saving (%)')],'Utilities'),
 ('weighted-average','Weighted Average Calculator','weighted','Weighted average from values and weights.',[inp('values','Values','80, 90, 70','area'),inp('weights','Weights','30, 50, 20','area')],[('avg','Weighted average'),('wsum','Sum of weights')],'Utilities'),
 ('exponent-calculator','Exponent Calculator','exponent','Raise a number to any power.',[inp('base','Base','2'),inp('exp','Exponent','10')],[('result','Result')],'Utilities'),
 ('logarithm-calculator','Logarithm Calculator','logarithm','Log of x in any base, plus ln, log10 and log2.',[inp('x','x','1000'),inp('base','Base','10')],[('log','Log (chosen base)'),('ln','ln'),('log10','log10'),('log2','log2')],'Utilities'),
 ('modulo-calculator','Modulo Calculator','modulo','Remainder and floor quotient of two whole numbers.',[inp('a','Dividend','-17'),inp('n','Divisor','5')],[('trunc','Remainder (sign of dividend)'),('mod','Modulo (sign of divisor)'),('quot','Floor quotient')],'Utilities'),
 ('quadratic-solver','Quadratic Equation Solver','quadratic','Solve ax² + bx + c = 0, including complex roots.',[inp('a','a','1'),inp('b','b','-3'),inp('c','c','2')],[('disc','Discriminant'),('type','Roots'),('x1','x1'),('x2','x2'),('re','Real part'),('im','Imaginary part (±)')],'Utilities'),
 ('fraction-calculator','Fraction Calculator','fraction','Add, subtract, multiply or divide two fractions.',[inp('n1','Numerator 1','1'),inp('d1','Denominator 1','2'),S('op','Operation',[('add','+'),('sub','-'),('mul','×'),('div','÷')],'add'),inp('n2','Numerator 2','3'),inp('d2','Denominator 2','4')],[('frac','Result'),('mixed','Mixed number'),('dec','Decimal')],'Utilities'),
 ('split-bill','Split Bill Calculator','splitbill','Add a tip and split the bill between people.',[inp('total','Bill','2450'),inp('tip','Tip %','10'),inp('people','People','4')],[('tip','Tip'),('grand','Total'),('per','Per person')],'Utilities'),
 ('mortgage-calculator','Mortgage / EMI Calculator','mortgage','Monthly payment, total paid and interest for a loan.',[inp('p','Loan amount','2500000'),inp('rate','Interest % per year','8.5'),inp('years','Years','20')],[('emi','Monthly payment'),('total','Total paid'),('interest','Total interest')],'Utilities'),
 ('pace-calculator','Pace Calculator','pace','Running pace and speed from distance and time.',[inp('dist','Distance (km)','10'),inp('h','Hours','0'),inp('m','Minutes','52'),inp('s','Seconds','30')],[('pace','Pace per km'),('secs','Seconds per km'),('speed','Speed (km/h)')],'Utilities'),
 ('calorie-calculator','Calorie Calculator','calorie','Daily calories from the Mifflin-St Jeor equation.',[S('sex','Sex',[('m','Male'),('f','Female')],'m'),inp('age','Age','30'),inp('weight','Weight (kg)','72'),inp('height','Height (cm)','175'),S('act','Activity',[('1.2','Sedentary'),('1.375','Light'),('1.55','Moderate'),('1.725','Active'),('1.9','Very active')],'1.55')],[('bmr','BMR (kcal/day)'),('tdee','Maintenance (kcal/day)')],'Utilities'),
 ('fuel-cost-calculator','Fuel Cost Calculator','fuel','Fuel needed and trip cost.',[inp('dist','Distance (km)','420'),inp('eff','Efficiency (km per litre)','16'),inp('price','Price per litre','104')],[('liters','Litres'),('cost','Cost'),('perkm','Cost per km')],'Utilities'),
 ('electricity-cost-calculator','Electricity Cost Calculator','electricity','Energy use and cost of an appliance.',[inp('watts','Power (W)','1500'),inp('hours','Hours per day','3'),inp('days','Days','30'),inp('rate','Rate per kWh','7.5')],[('kwh','Energy (kWh)'),('cost','Cost')],'Utilities'),
 ('salary-calculator','Salary Calculator','salary','Convert an annual salary to monthly, weekly, daily and hourly.',[inp('annual','Annual salary','1200000'),inp('hpw','Hours per week','40'),inp('wpy','Weeks per year','52'),inp('dpw','Days per week','5')],[('monthly','Monthly'),('weekly','Weekly'),('daily','Daily'),('hourly','Hourly')],'Utilities'),
 ('roi-calculator','ROI Calculator','roi','Return on investment and optional annualized return.',[inp('inv','Amount invested','100000'),inp('ret','Final value','158000'),inp('years','Years (optional)','3')],[('gain','Gain'),('roi','ROI (%)'),('annual','Annualized (%)')],'Utilities'),
 ('freelance-rate-calculator','Freelance Rate Calculator','freelance','Hourly rate needed to hit an income target.',[inp('income','Target annual income','1200000'),inp('exp','Annual expenses','200000'),inp('hpw','Billable hours per week','25'),inp('weeks','Weeks worked per year','46')],[('hourly','Hourly rate'),('hours','Billable hours per year'),('daily8','8-hour day rate')],'Utilities'),
]
rows=[];meta=[]
D={'Utilities':'util'}
for slug,name,kind,desc,fields,out,cat in CA:
    d=D[cat];path='%s/%s.html'%(d,slug);h=head(name,desc,path,name)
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
    open(ROOT+'/'+path,'w').write(h+body);rows.append([path,name,cat,desc]);meta.append(['ca',d+'/'+slug,kind,[x.split('name="')[1].split('"')[0] for x in fields]])
json.dump(meta,open('/tmp/pw/util2-pages.json','w'))
print(register(rows),'registered')
