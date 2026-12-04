import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
JSE=open('/tmp/pw/gen/skel_enc.txt').read().replace('.addEventListener("change",run)','.addEventListener("input",run)')
JSC=open('/tmp/pw/gen/skel.txt').read()
exec(JSE.replace('JS=r','JSENC=r',1).replace("\nJS=","\nJSENC=")) if False else None
ns={};exec(JSE,{},ns);JSENC=ns['JS']
ns={};exec(JSC,{'html':html,'json':json},ns);JSCALC=ns['JS'];inp=ns['inp']
TXT=r'''
const E=m=>{throw new Error(m)};
const WORDS=s=>s.split(/[^\p{L}\p{N}_]+/u).filter(Boolean);
const FN={
 hashtag:(t,o)=>{const out=[],seen=new Set();for(const item of t.split(/[,\n]+/)){let ws=WORDS(item);if(!ws.length)continue;
   const tag="#"+(o.style==="lower"?ws.join("").toLowerCase():ws.map(w=>Array.from(w)[0].toUpperCase()+Array.from(w).slice(1).join("")).join(""));
   if(o.unique&&seen.has(tag.toLowerCase()))continue;seen.add(tag.toLowerCase());out.push(tag)}
  if(!out.length)E("Enter words or phrases separated by commas or new lines");return out.join(o.sep==="newline"?"\n":" ")},
 linebreak:(t,o)=>{const m=o.mode||"join";t=t.replace(/\r\n?/g,"\n");
  if(m==="join")return t.split("\n").map(x=>x.trim()).filter(Boolean).join(" ");
  if(m==="double")return t.split("\n").map(x=>x.trim()).filter(Boolean).join("\n\n");
  if(m==="collapse")return t.replace(/\n{3,}/g,"\n\n");
  return t.split("\n").map(x=>x.trim()).filter(Boolean).join("\n")},
 thread:(t,o)=>{const lim=parseInt(o.limit||"280",10);if(!(lim>=20))E("Limit must be at least 20");const ws=t.split(/\s+/).filter(Boolean);if(!ws.length)E("Enter some text");
  const all=ws.join(" ");if(Array.from(all).length<=lim)return all;
  const chunk=room=>{const res=[];let cur="";for(let w of ws){let a=Array.from(w);while(a.length>room){if(cur){res.push(cur);cur=""}res.push(a.slice(0,room).join(""));a=a.slice(room)}w=a.join("");
    if(!w)continue;if(!cur)cur=w;else if(Array.from(cur).length+1+a.length<=room)cur+=" "+w;else{res.push(cur);cur=w}}if(cur)res.push(cur);return res};
  for(let n=2;;n++){const room=lim-(2*String(n).length+2);const c=chunk(room);if(c.length<=n){return c.map((x,i)=>x+" "+(i+1)+"/"+c.length).join("\n\n")}}}
};
function convert(t,o){return FN[KIND](t,o||{})}
'''
nums=r'''
const num=s=>{s=String(s).trim();if(s==="")return NaN;const n=Number(s);return Number.isFinite(n)?n:NaN};
const E=m=>({error:m});
const r4=x=>String(+x.toFixed(4));
const gcd=(a,b)=>b?gcd(b,a%b):a;
const CALC={
 aspect(v){const w=num(v.w),h=num(v.h),nw=String(v.nw).trim()===""?null:num(v.nw);if(!(Number.isInteger(w)&&w>0&&Number.isInteger(h)&&h>0))return E("Enter width and height as whole numbers above 0");if(nw!==null&&!(nw>0))return E("New width must be above 0");
  const g=gcd(w,h);return{ratio:(w/g)+":"+(h/g),dec:w/h,nh:nw===null?null:nw*h/w}},
 typescale(v){const b=num(v.base),r=num(v.ratio);if(!(b>0)||!(r>1))return E("Enter a base size above 0 and a ratio above 1");const o={};[["m2",-2],["m1",-1],["s0",0],["p1",1],["p2",2],["p3",3],["p4",4],["p5",5],["p6",6]].forEach(([k,e])=>o[k]=b*Math.pow(r,e));return o},
 fluid(v){const a=num(v.minpx),b=num(v.maxpx),c=num(v.minvw),d=num(v.maxvw);if([a,b,c,d].some(isNaN)||!(a>0)||!(b>a)||!(c>0)||!(d>c))return E("Enter min size < max size and min width < max width, all above 0");
  const slope=(b-a)/(d-c),icp=a-slope*c;return{slope:slope*100,icp:icp,icprem:icp/16,minrem:a/16,maxrem:b/16,css:"clamp("+r4(a/16)+"rem, "+r4(icp/16)+"rem + "+r4(slope*100)+"vw, "+r4(b/16)+"rem)"}},
 dpi(v){const w=num(v.wpx),h=num(v.hpx),dg=num(v.diag),dp=num(v.dpi);if(!(w>0)||!(h>0)||!(dg>0)||!(dp>0))return E("Enter pixel size, screen diagonal in inches and a print DPI, all above 0");const ppi=Math.sqrt(w*w+h*h)/dg;return{ppi:ppi,pitch:25.4/ppi,win:w/dp,hin:h/dp,wcm:w/dp*2.54,hcm:h/dp*2.54}},
 spacing(v){const b=num(v.base),m=num(v.mult),r=num(v.root);if(isNaN(b)||isNaN(m)||!(r>0))return E("Enter a base, a multiplier and a root size above 0");const px=b*m;return{px:px,rem:px/r}},
 counter(v){const t=String(v.text);const a=Array.from(t);const n=a.length;const words=t.split(/\s+/).filter(Boolean).length;const lines=t===""?0:t.split("\n").length;
  return{chars:n,nospace:a.filter(c=>!/\s/.test(c)).length,words:words,lines:lines,tags:(t.match(/#[\p{L}\p{N}_]+/gu)||[]).length,mentions:(t.match(/@[\p{L}\p{N}_]+/gu)||[]).length,left_x:280-n,left_ig:2200-n,left_li:3000-n}}
};
function compute(kind,v){return CALC[kind](v)}
'''
DIRSEL=lambda n,l,opts,d=None:'<label>%s <select class="opt" name="%s">%s</select></label>'%(l,n,''.join('<option value="%s"%s>%s</option>'%(v,' selected' if v==d else '',t) for v,t in opts))
SEP=DIRSEL('sep','Separator',[('space','Space'),('newline','New line')])
STY=DIRSEL('style','Style',[('camel','CamelCase'),('lower','lowercase')])
UNQ='<label><input type="checkbox" class="opt" name="unique"> Remove duplicates</label>'
MODE=DIRSEL('mode','Mode',[('join','Join into one line'),('double','Blank line between lines'),('collapse','Limit blank lines to one'),('trim','Trim lines and drop empty ones')])
LIM='<label>Max length <input class="opt" name="limit" value="280" inputmode="numeric" style="width:6em"></label>'
TX=[
 ('hashtag-formatter','Hashtag Formatter','hashtag','Turn words and phrases (one per comma or line) into clean hashtags.',STY+SEP+UNQ,'summer vibes, good day\nTravel diaries, summer vibes','Social'),
 ('line-break-formatter','Line Break Formatter','linebreak','Fix line breaks in captions and posts: join, space out, collapse or trim.',MODE,'Line one\nLine two\n\n\n\nLine three','Social'),
 ('thread-splitter','Thread Splitter','thread','Split a long post into numbered parts that fit a character limit.',LIM,'Write a long post here. It will be split on word boundaries into numbered parts such as 1/3, 2/3 and 3/3 so that every part fits the limit you choose.','Social'),
]
def f(n,l,d):return inp(n,l,d)
CA=[
 ('aspect-ratio','Aspect Ratio Calculator','aspect','Simplify a size to its ratio and scale it to a new width.',[inp('w','Width','1920'),inp('h','Height','1080'),inp('nw','New width (optional)','1280')],[('ratio','Ratio'),('dec','Width / height'),('nh','New height')],'Design'),
 ('type-scale','Type Scale Calculator','typescale','A modular type scale from a base size and ratio.',[inp('base','Base size (px)','16'),inp('ratio','Ratio','1.25')],[('m2','-2'),('m1','-1'),('s0','Base'),('p1','+1'),('p2','+2'),('p3','+3'),('p4','+4'),('p5','+5'),('p6','+6')],'Design'),
 ('responsive-font-calculator','Responsive Font Calculator','fluid','Fluid font size: a CSS clamp() that scales between two viewport widths.',[inp('minpx','Min size (px)','16'),inp('maxpx','Max size (px)','24'),inp('minvw','Min viewport (px)','360'),inp('maxvw','Max viewport (px)','1280')],[('slope','Slope (vw)'),('icp','Intercept (px)'),('icprem','Intercept (rem)'),('minrem','Min (rem)'),('maxrem','Max (rem)'),('css','CSS')],'Design'),
 ('dpi-calculator','DPI / PPI Calculator','dpi','Screen pixel density and print size at a chosen DPI.',[inp('wpx','Width (px)','1920'),inp('hpx','Height (px)','1080'),inp('diag','Screen diagonal (in)','15.6'),inp('dpi','Print DPI','300')],[('ppi','Screen PPI'),('pitch','Pixel pitch (mm)'),('win','Print width (in)'),('hin','Print height (in)'),('wcm','Print width (cm)'),('hcm','Print height (cm)')],'Design'),
 ('spacing-calculator','Spacing Calculator','spacing','Spacing in px and rem from a base unit and multiplier.',[inp('base','Base unit (px)','4'),inp('mult','Multiplier','6'),inp('root','Root font size (px)','16')],[('px','Pixels'),('rem','rem')],'Design'),
 ('social-character-counter','Social Character Counter','counter','Count characters, words, hashtags and mentions, with room left on X, Instagram and LinkedIn.',[inp('text','Post text','Launch day! #startup @friends','area')],[('chars','Characters'),('nospace','Without spaces'),('words','Words'),('lines','Lines'),('tags','Hashtags'),('mentions','Mentions'),('left_x','Left on X (280)'),('left_ig','Left on Instagram (2200)'),('left_li','Left on LinkedIn (3000)')],'Social'),
]
rows=[];meta=[]
D={'Design':'design','Social':'social'}
for slug,name,kind,desc,ctl,sample,cat in TX:
    d=D[cat];path='%s/%s.html'%(d,slug);h=head(name,desc,path,name)
    body='''<main>
<p><a href="../index.html">&larr; All tools</a></p>
<h1>%s</h1>
<p class="mu">%s Runs in your browser; nothing is uploaded.</p>
<textarea id="in" aria-label="Input" spellcheck="false" placeholder="Paste here" style="min-height:140px">%s</textarea>
<div class="row" style="flex-wrap:wrap;gap:12px">%s <button id="cp">Copy result</button><span id="st" class="mu" role="status" aria-live="polite"></span></div>
<textarea id="out" aria-label="Result" readonly spellcheck="false" style="min-height:140px"></textarea>
<footer class="mu"><p>Related: <a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script></body></html>
'''%(html.escape(name),html.escape(desc),html.escape(sample),ctl,JSENC.replace('%KIND%',json.dumps(kind)).replace('%LIB%',TXT))
    open(ROOT+'/'+path,'w').write(h+body);rows.append([path,name,cat,desc]);meta.append(['tx',d+'/'+slug,kind])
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
json.dump(meta,open('/tmp/pw/design-pages.json','w'))
print(register(rows),'registered')
