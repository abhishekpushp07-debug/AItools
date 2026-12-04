import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ns={};exec(open('/tmp/pw/gen/skel.txt').read(),{'html':html,'json':json},ns);JSCALC=ns['JS'];inp=ns['inp']
LIB=r'''
const E=m=>({error:m});
const wrap=fn=>v=>{try{return fn(v)}catch(e){return E(e.message)}};
const lines=t=>String(t).split("\n").map(x=>x.trim()).filter(x=>x!=="");
function robots(v){const ua=String(v.agent).trim();if(!/^[A-Za-z0-9*_.-]+$/.test(ua))throw new Error("User-agent can use letters, digits, * _ . -");
 const al=lines(v.allow),di=lines(v.disallow);for(const p of al.concat(di))if(!/^[/*]\S*$/.test(p))throw new Error("Paths must start with / or *, no spaces: "+p);
 const sm=String(v.sitemap).trim();if(sm&&!/^https?:\/\/\S+$/.test(sm))throw new Error("Sitemap must be a full http or https URL");
 const cd=String(v.delay).trim();if(cd&&(!/^\d+$/.test(cd)||Number(cd)>86400))throw new Error("Crawl delay must be a whole number of seconds, 0 to 86400");
 const o=["User-agent: "+ua];al.forEach(p=>o.push("Allow: "+p));di.forEach(p=>o.push("Disallow: "+p));if(!al.length&&!di.length)o.push("Disallow:");if(cd)o.push("Crawl-delay: "+Number(cd));
 let t=o.join("\n");if(sm)t+="\n\nSitemap: "+sm;return{text:t,rules:al.length+di.length}}
const W={dir:["row","row-reverse","column","column-reverse"],wrap:["nowrap","wrap","wrap-reverse"],just:["flex-start","flex-end","center","space-between","space-around","space-evenly"],al:["stretch","flex-start","flex-end","center","baseline"]};
function flex(v){const ck=(k,x,l)=>{if(!W[k].includes(x))throw new Error("Unknown "+l);return x};const g=String(v.gap).trim();if(!/^\d{1,3}$/.test(g))throw new Error("Gap must be a whole number of pixels, 0 to 999");
 const c=["display: flex;","flex-direction: "+ck("dir",v.dir,"direction")+";","flex-wrap: "+ck("wrap",v.wrap,"wrap")+";","justify-content: "+ck("just",v.just,"justify")+";","align-items: "+ck("al",v.al,"align")+";","gap: "+Number(g)+"px;"];return{css:c.join("\n"),lines:c.length}}
function tri(v){const h=String(v.half).trim(),t=String(v.height).trim();if(!/^\d{1,4}$/.test(h)||!/^\d{1,4}$/.test(t))throw new Error("Sizes must be whole pixels, 0 to 9999");const col=String(v.color).trim();if(!/^#[0-9a-fA-F]{6}$/.test(col))throw new Error("Color must look like #aabbcc");
 const H=Number(h)+"px",T=Number(t)+"px",tp="transparent",d=v.dir;let b;
 if(d==="up")b=["border-left: "+H+" solid "+tp+";","border-right: "+H+" solid "+tp+";","border-bottom: "+T+" solid "+col+";"];
 else if(d==="down")b=["border-left: "+H+" solid "+tp+";","border-right: "+H+" solid "+tp+";","border-top: "+T+" solid "+col+";"];
 else if(d==="left")b=["border-top: "+H+" solid "+tp+";","border-bottom: "+H+" solid "+tp+";","border-right: "+T+" solid "+col+";"];
 else if(d==="right")b=["border-top: "+H+" solid "+tp+";","border-bottom: "+H+" solid "+tp+";","border-left: "+T+" solid "+col+";"];else throw new Error("Unknown direction");
 return{css:["width: 0;","height: 0;"].concat(b).join("\n")}}
function htaccess(v){const L=lines(v.pairs);if(!L.length)throw new Error("Add at least one line like /old /new");const code=String(v.code);if(!["301","302"].includes(code))throw new Error("Unknown redirect type");
 const o=L.map(l=>{const p=l.split(/\s+/);if(p.length!==2)throw new Error("Each line needs exactly two parts: "+l);if(!/^\/\S*$/.test(p[0]))throw new Error("The old path must start with /: "+p[0]);if(!/^(\/|https?:\/\/)\S*$/.test(p[1]))throw new Error("The new place must start with / or http: "+p[1]);return"Redirect "+code+" "+p[0]+" "+p[1]});
 return{text:o.join("\n"),count:o.length}}
const CALC={robots:wrap(robots),flex:wrap(flex),tri:wrap(tri),ht:wrap(htaccess)};
function compute(kind,v){return CALC[kind](v)}
'''
S=lambda n,l,o,d:inp(n,l,d,'select',o)
O=lambda *a:[(x,x) for x in a]
CA=[
('robots-txt-generator','robots.txt Generator','robots','Build a robots.txt with allow and disallow rules, a crawl delay and a sitemap line.',[inp('agent','User-agent','*'),inp('allow','Allow paths (one per line)','/public/','area'),inp('disallow','Disallow paths (one per line)','/admin/\n/tmp/','area'),inp('delay','Crawl delay in seconds (optional)',''),inp('sitemap','Sitemap URL (optional)','https://example.com/sitemap.xml')],[('text','robots.txt'),('rules','Rules')],'Developer'),
('css-flexbox-generator','CSS Flexbox Generator','flex','Pick flexbox options and copy the CSS.',[S('dir','Direction',O('row','row-reverse','column','column-reverse'),'row'),S('wrap','Wrap',O('nowrap','wrap','wrap-reverse'),'nowrap'),S('just','Justify content',O('flex-start','flex-end','center','space-between','space-around','space-evenly'),'flex-start'),S('al','Align items',O('stretch','flex-start','flex-end','center','baseline'),'stretch'),inp('gap','Gap (px)','8')],[('css','CSS'),('lines','Lines')],'Design'),
('css-triangle-generator','CSS Triangle Generator','tri','Make a triangle with pure CSS borders.',[S('dir','Points',O('up','down','left','right'),'up'),inp('half','Half of the base (px)','50'),inp('height','Height (px)','80'),inp('color','Color','#336699')],[('css','CSS')],'Design'),
('htaccess-redirect-generator','.htaccess Redirect Generator','ht','Turn old and new paths into Apache Redirect lines.',[inp('pairs','One redirect per line: old new','/old-page /new-page\n/blog https://example.com/blog','area'),S('code','Type',[('301','301 permanent'),('302','302 temporary')],'301')],[('text','.htaccess'),('count','Redirects')],'Developer'),
]
rows=[];meta=[]
for slug,name,kind,desc,fields,out,cat in CA:
    path='util/%s.html'%slug;h=head(name,desc,path,name)
    body='''<main>
<p><a href="../index.html">&larr; All tools</a></p>
<h1>%s</h1>
<p class="mu">%s Runs in your browser; nothing is uploaded.</p>
<div class="row" style="flex-wrap:wrap;gap:12px">%s</div>
<p id="st" class="mu" role="status" aria-live="polite"></p>
<dl id="res" style="white-space:pre-wrap"></dl>
<footer class="mu"><p>Related: <a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script></body></html>
'''%(html.escape(name),html.escape(desc),''.join(fields),JSCALC.replace('%KIND%',json.dumps(kind)).replace('%OUT%',json.dumps(out)).replace('%LIB%',LIB))
    open(ROOT+'/'+path,'w').write(h+body);rows.append([path,name,cat,desc]);meta.append(['ca','util/'+slug,kind,[x.split('name="')[1].split('"')[0] for x in fields]])
json.dump(meta,open('/tmp/pw/dev22-pages.json','w'))
print(register(rows),'registered')
