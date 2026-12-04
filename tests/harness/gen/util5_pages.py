import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ns={};exec(open('/tmp/pw/gen/skel.txt').read(),{'html':html,'json':json},ns);JSCALC=ns['JS'];inp=ns['inp']
nums=r'''
const E=m=>({error:m});
const hx=(n,w)=>n.toString(16).toUpperCase().padStart(w,"0");
function parse6(s){s=String(s).trim().toLowerCase();if(!/^[0-9a-f:]+$/.test(s)||/:::/.test(s))return null;const p=s.split("::");if(p.length>2)return null;
 const h=p[0]?p[0].split(":"):[],t=p.length===2&&p[1]?p[1].split(":"):[];const ok=g=>/^[0-9a-f]{1,4}$/.test(g);if(!h.every(ok)||!t.every(ok))return null;
 let g;if(p.length===1){if(h.length!==8)return null;g=h}else{if(h.length+t.length>7)return null;g=h.concat(Array(8-h.length-t.length).fill("0"),t)}
 let x=0n;for(const q of g)x=(x<<16n)|BigInt(parseInt(q,16));return x}
const groups=x=>{const o=[];for(let i=7;i>=0;i--)o.push(Number((x>>BigInt(16*i))&0xffffn));return o};
function comp(x){const g=groups(x);let bs=-1,bl=1,i=0;while(i<8){if(g[i]===0){let j=i;while(j<8&&g[j]===0)j++;if(j-i>bl){bs=i;bl=j-i}i=j}else i++}
 const f=a=>a.map(n=>n.toString(16)).join(":");if(bs<0)return f(g);return f(g.slice(0,bs))+"::"+f(g.slice(bs+bl))}
const exp6=x=>groups(x).map(n=>n.toString(16).padStart(4,"0")).join(":");
const inNet=(x,pfx,len)=>(x>>BigInt(128-len))===(pfx>>BigInt(128-len));
function kind6(x){if(x===0n)return "unspecified";if(x===1n)return "loopback";const P=(h,l)=>inNet(x,parse6(h),l);if(P("ff00::",8))return "multicast";if(P("fe80::",10))return "link-local";if(P("fc00::",7))return "unique local";if(P("2001:db8::",32))return "documentation";if(P("::ffff:0:0",96))return "IPv4-mapped";if(P("2000::",3))return "global unicast";return "reserved"}
const WS={" ":"\u00b7","\t":"\u2192","\n":"\u00b6\n","\u00a0":"\u00b0","\r":"\u240d"};
const WSN={"\u200b":"[ZWSP]","\u3000":"[IDEOGRAPHIC SPACE]"};
const PU=",();";
function sqlmin(s){let o="",pend=false,i=0;const n=s.length;const put=c=>{if(pend&&o&&!PU.includes(o[o.length-1])&&!PU.includes(c[0]))o+=" ";pend=false;o+=c};
 while(i<n){const c=s[i];
  if(c==="'"||c==="\""){let j=i+1;for(;;){if(j>=n)return null;if(s[j]===c){if(s[j+1]===c){j+=2;continue}break}j++}put(s.slice(i,j+1));i=j+1;continue}
  if(c==="-"&&s[i+1]==="-"){while(i<n&&s[i]!=="\n")i++;pend=true;continue}
  if(c==="/"&&s[i+1]==="*"){const j=s.indexOf("*/",i+2);if(j<0)return null;i=j+2;pend=true;continue}
  if(/\s/.test(c)){pend=true;i++;continue}
  put(c);i++}
 return o}
const CALC={
 ipv6(v){const m=String(v.addr).trim().match(/^([^\/]+)(?:\/(\d{1,3}))?$/);if(!m)return E("Enter an IPv6 address like 2001:db8::1/64");const x=parse6(m[1]);if(x===null)return E("That is not a valid IPv6 address");const p=m[2]===undefined?64:+m[2];if(p>128)return E("Prefix must be 0 to 128");
  const host=(1n<<BigInt(128-p))-1n;const net=x&~host&((1n<<128n)-1n);const last=net|host;return{expanded:exp6(x),compressed:comp(x),network:comp(net)+"/"+p,first:comp(net),last:comp(last),count:(host+1n).toString(),kind:kind6(x)}},
 unicode(v){const t=String(v.text);if(!t)return E("Enter some text");if(t.length>2000)return E("Up to 2000 characters");const cps=[...t].map(c=>c.codePointAt(0));const u8=[...new TextEncoder().encode(t)];const u16=[];for(let i=0;i<t.length;i++)u16.push(t.charCodeAt(i));
  return{chars:cps.length,points:cps.map(c=>"U+"+hx(c,4)).join(" "),utf8len:u8.length,utf8:u8.map(b=>hx(b,2)).join(" "),utf16len:u16.length,utf16:u16.map(b=>hx(b,4)).join(" ")}},
 ws(v){const t=String(v.text);if(!t)return E("Enter some text");let o="",sp=0,tb=0,nl=0,nb=0,ot=0;for(const c of t){if(c in WS||c in WSN){o+=WS[c]||WSN[c];if(c===" ")sp++;else if(c==="\t")tb++;else if(c==="\n")nl++;else if(c==="\u00a0")nb++;else ot++}else o+=c}
  return{view:o,spaces:sp,tabs:tb,lines:nl,nbsp:nb,other:ot}},
 sqlmin(v){const t=String(v.sql);if(!t.trim())return E("Paste some SQL");const o=sqlmin(t);if(o===null)return E("Unterminated string or comment");return{sql:o,saved:t.length-o.length,length:o.length}},
 gh(v){const m=String(v.url).trim().match(/^https?:\/\/(?:www\.)?github\.com\/(.+)$/i);if(!m)return E("Enter a github.com URL");let r=m[1].split(/[?#]/)[0].replace(/\/+$/,"");const s=r.split("/");if(s.length<2)return E("The URL needs an owner and a repository");
  const owner=s[0];const repo=s[1].replace(/\.git$/,"");if(!/^[A-Za-z0-9_.-]+$/.test(owner)||!/^[A-Za-z0-9_.-]+$/.test(repo))return E("Invalid owner or repository name");const rest=s.slice(2);let kind="repository",ref="",path="",raw="";
  if(rest.length){const k=rest[0];
   if((k==="tree"||k==="blob")&&rest.length>=2){kind=k;ref=rest[1];path=rest.slice(2).join("/");if(k==="blob"&&path)raw="https://raw.githubusercontent.com/"+owner+"/"+repo+"/"+ref+"/"+path}
   else if((k==="issues"||k==="pull")&&/^\d+$/.test(rest[1]||"")){kind=k==="issues"?"issue":"pull request";ref=rest[1];path=rest.slice(2).join("/")}
   else if(k==="commit"&&/^[0-9a-f]{7,40}$/i.test(rest[1]||"")){kind="commit";ref=rest[1];path=rest.slice(2).join("/")}
   else if(k==="releases"&&rest[1]==="tag"&&rest[2]){kind="release";ref=rest[2];path=rest.slice(3).join("/")}
   else{kind="other";path=rest.join("/")}}
  return{owner,repo,kind,ref,path,clone:"https://github.com/"+owner+"/"+repo+".git",raw}}
};
function compute(kind,v){return CALC[kind](v)}
'''
def S(n,l,opts,d):return inp(n,l,d,'select',opts)
CA=[
 ('ipv6-calculator','IPv6 Calculator','ipv6','Expand and compress an IPv6 address, find its network range, address count and type.',[inp('addr','Address / prefix','2001:db8::1/64')],[('expanded','Expanded'),('compressed','Compressed'),('network','Network'),('first','First address'),('last','Last address'),('count','Addresses in range'),('kind','Type')],'Developer'),
 ('unicode-inspector','Unicode Inspector','unicode','See the code points, UTF-8 bytes and UTF-16 units of any text.',[inp('text','Text','Hi \u00e9 \U0001F600','area')],[('chars','Characters'),('points','Code points'),('utf8len','UTF-8 bytes'),('utf8','UTF-8'),('utf16len','UTF-16 units'),('utf16','UTF-16')],'Developer'),
 ('whitespace-visualizer','Whitespace Visualizer','ws','Show spaces, tabs, line breaks and hidden spaces as visible symbols.',[inp('text','Text','a b\tc  d\ne','area')],[('view','Visible'),('spaces','Spaces'),('tabs','Tabs'),('lines','Line breaks'),('nbsp','Non-breaking spaces'),('other','Other special')],'Text'),
 ('sql-minifier','SQL Minifier','sqlmin','Remove comments and extra whitespace from SQL. Quoted strings stay untouched.',[inp('sql','SQL','SELECT  a , b\n  FROM t -- note\n WHERE x = \'a  b\' ;','area')],[('sql','Minified SQL'),('saved','Characters saved'),('length','Length')],'Developer'),
 ('github-url-parser','GitHub URL Parser','gh','Split a GitHub link into owner, repo, branch or number, path, clone URL and raw URL.',[inp('url','GitHub URL','https://github.com/octocat/hello-world/blob/main/src/app.js')],[('owner','Owner'),('repo','Repository'),('kind','Kind'),('ref','Branch, tag, commit or number'),('path','Path'),('clone','Clone URL'),('raw','Raw file URL')],'Developer'),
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
<dl id="res"></dl>
<footer class="mu"><p>Related: <a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script></body></html>
'''%(html.escape(name),html.escape(desc),''.join(fields),JSCALC.replace('%KIND%',json.dumps(kind)).replace('%OUT%',json.dumps(out)).replace('%LIB%',nums))
    open(ROOT+'/'+path,'w').write(h+body);rows.append([path,name,cat,desc]);meta.append(['ca','util/'+slug,kind,[x.split('name="')[1].split('"')[0] for x in fields]])
json.dump(meta,open('/tmp/pw/util5-pages.json','w'))
print(register(rows),'registered')
