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
const r4=x=>String(+x.toFixed(4));
const hex=s=>{s=String(s).trim().toLowerCase();if(/^#[0-9a-f]{3}$/.test(s))s="#"+s[1]+s[1]+s[2]+s[2]+s[3]+s[3];return /^#[0-9a-f]{6}$/.test(s)?s:null};
const rgb=h=>[1,3,5].map(i=>parseInt(h.slice(i,i+2),16));
const toHex=a=>"#"+a.map(x=>x.toString(16).padStart(2,"0")).join("");
const rgba=(h,p)=>{const c=rgb(h);return "rgba("+c[0]+", "+c[1]+", "+c[2]+", "+r4(p/100)+")"};
const px=x=>r4(x)+"px";
const BAD=E("Check the numbers and use colors like #3366ff");
const CALC={
 boxshadow(v){const x=num(v.x),y=num(v.y),b=num(v.blur),s=num(v.spread),c=hex(v.color),o=num(v.opacity);if([x,y,b,s,o].some(isNaN)||b<0||o<0||o>100||!c)return BAD;
  return{css:"box-shadow: "+(v.inset==="yes"?"inset ":"")+px(x)+" "+px(y)+" "+px(b)+" "+px(s)+" "+rgba(c,o)+";"}},
 textshadow(v){const x=num(v.x),y=num(v.y),b=num(v.blur),c=hex(v.color),o=num(v.opacity);if([x,y,b,o].some(isNaN)||b<0||o<0||o>100||!c)return BAD;
  return{css:"text-shadow: "+px(x)+" "+px(y)+" "+px(b)+" "+rgba(c,o)+";"}},
 radius(v){const a=[v.tl,v.tr,v.br,v.bl].map(num);if(a.some(x=>isNaN(x)||x<0))return E("Enter four radii of 0 or more");const [tl,tr,br,bl]=a;let l;
  if(tl===tr&&tr===br&&br===bl)l=[tl];else if(tl===br&&tr===bl)l=[tl,tr];else if(tr===bl)l=[tl,tr,br];else l=[tl,tr,br,bl];
  return{css:"border-radius: "+l.map(px).join(" ")+";"}},
 gradient(v){const a=num(v.angle),p=num(v.s1),q=num(v.s2),c1=hex(v.c1),c2=hex(v.c2);if([a,p,q].some(isNaN)||!c1||!c2||p<0||q>100||p>q)return E("Use two colors, stops from 0 to 100 (first not above second) and an angle");
  const st=" "+c1+" "+r4(p)+"%, "+c2+" "+r4(q)+"%";return{css:"background: "+(v.type==="radial"?"radial-gradient(circle,"+st+")":"linear-gradient("+r4(a)+"deg,"+st+")")+";"}},
 glass(v){const b=num(v.blur),o=num(v.opacity),bo=num(v.border),r=num(v.radius),c=hex(v.color);if([b,o,bo,r].some(isNaN)||b<0||r<0||o<0||o>100||bo<0||bo>100||!c)return BAD;
  return{css:"background: "+rgba(c,o)+";\nbackdrop-filter: blur("+px(b)+");\n-webkit-backdrop-filter: blur("+px(b)+");\nborder: 1px solid "+rgba(c,bo)+";\nborder-radius: "+px(r)+";"}},
 neu(v){const c=hex(v.bg),d=num(v.dist),b=num(v.blur),k=num(v.int),r=num(v.radius);if(!c||[d,b,k,r].some(isNaN)||d<0||b<0||r<0||k<0||k>100)return BAD;
  const f=k/100,rg=rgb(c),lt=toHex(rg.map(x=>Math.min(255,Math.floor(x+(255-x)*f+0.5)))),dk=toHex(rg.map(x=>Math.max(0,Math.floor(x*(1-f)+0.5))));
  return{light:lt,dark:dk,css:"background: "+c+";\nborder-radius: "+px(r)+";\nbox-shadow: "+px(d)+" "+px(d)+" "+px(b)+" "+dk+", "+px(-d)+" "+px(-d)+" "+px(b)+" "+lt+";"}},
 brutal(v){const c=hex(v.bg),bc=hex(v.bcolor),w=num(v.width),o=num(v.offset),r=num(v.radius);if(!c||!bc||[w,o,r].some(isNaN)||w<0||r<0)return BAD;
  return{css:"background: "+c+";\nborder: "+px(w)+" solid "+bc+";\nborder-radius: "+px(r)+";\nbox-shadow: "+px(o)+" "+px(o)+" 0 "+bc+";"}},
 button(v){const c=hex(v.bg),t=hex(v.fg),r=num(v.radius),py=num(v.py),pxx=num(v.px),fs=num(v.size);if(!c||!t||[r,py,pxx,fs].some(isNaN)||r<0||py<0||pxx<0||!(fs>0))return BAD;
  return{css:"background: "+c+";\ncolor: "+t+";\nborder: none;\nborder-radius: "+px(r)+";\npadding: "+px(py)+" "+px(pxx)+";\nfont-size: "+px(fs)+";\ncursor: pointer;"}}
};
function compute(kind,v){return CALC[kind](v)}
'''
PV=r'''(function(){var b=document.getElementById("pvb");function pv(){var r=window.__calc.compute(window.__calc.kind,(function(){var v={};document.querySelectorAll(".f").forEach(function(e){v[e.name]=e.value});return v})());b.removeAttribute("style");b.style.display="inline-block";b.style.padding="24px 32px";b.style.background="#e8e8ee";b.style.color="#222";if(!r||r.error)return;r.css.split("\n").forEach(function(l){var m=/^([a-z-]+):\s*(.*);$/.exec(l);if(m)b.style.setProperty(m[1],m[2])})}
document.addEventListener("input",function(){setTimeout(pv,0)});document.addEventListener("change",function(){setTimeout(pv,0)});pv()})();'''

def S(n,l,opts,d):return inp(n,l,d,'select',opts)
CA=[
 ('css-shadow','CSS Box Shadow Generator','boxshadow','Build a box-shadow with a live preview and copy the CSS.',[inp('x','Offset X (px)','8'),inp('y','Offset Y (px)','12'),inp('blur','Blur (px)','24'),inp('spread','Spread (px)','0'),inp('color','Color','#1a2b6d'),inp('opacity','Opacity %','35'),S('inset','Inset',[('no','No'),('yes','Yes')],'no')],[('css','CSS')],'Design'),
 ('text-shadow-generator','Text Shadow Generator','textshadow','Build a text-shadow and copy the CSS.',[inp('x','Offset X (px)','2'),inp('y','Offset Y (px)','3'),inp('blur','Blur (px)','6'),inp('color','Color','#000000'),inp('opacity','Opacity %','40')],[('css','CSS')],'Design'),
 ('border-radius','Border Radius Generator','radius','Set each corner and get the shortest CSS border-radius.',[inp('tl','Top left (px)','24'),inp('tr','Top right (px)','24'),inp('br','Bottom right (px)','4'),inp('bl','Bottom left (px)','4')],[('css','CSS')],'Design'),
 ('gradient-generator','CSS Gradient Generator','gradient','Two-color linear or radial gradient with stops.',[S('type','Type',[('linear','Linear'),('radial','Radial')],'linear'),inp('angle','Angle (deg)','135'),inp('c1','Color 1','#7f7fd5'),inp('s1','Stop 1 %','0'),inp('c2','Color 2','#91eae4'),inp('s2','Stop 2 %','100')],[('css','CSS')],'Design'),
 ('glassmorphism-generator','Glassmorphism Generator','glass','Frosted-glass card CSS with backdrop blur.',[inp('color','Glass color','#ffffff'),inp('opacity','Fill opacity %','20'),inp('blur','Blur (px)','12'),inp('border','Border opacity %','30'),inp('radius','Radius (px)','16')],[('css','CSS')],'Design'),
 ('neumorphism-generator','Neumorphism Generator','neu','Soft-UI shadows computed from your background color.',[inp('bg','Background','#e0e5ec'),inp('dist','Distance (px)','9'),inp('blur','Blur (px)','18'),inp('int','Intensity %','12'),inp('radius','Radius (px)','20')],[('light','Light shadow'),('dark','Dark shadow'),('css','CSS')],'Design'),
 ('neo-brutalism-generator','Neo-Brutalism Generator','brutal','Thick border and hard offset shadow CSS.',[inp('bg','Background','#ffd166'),inp('bcolor','Border and shadow color','#111111'),inp('width','Border width (px)','3'),inp('offset','Shadow offset (px)','6'),inp('radius','Radius (px)','0')],[('css','CSS')],'Design'),
 ('css-button-generator','CSS Button Generator','button','Style a button and copy the CSS.',[inp('bg','Background','#3366ff'),inp('fg','Text color','#ffffff'),inp('radius','Radius (px)','8'),inp('py','Padding vertical (px)','12'),inp('px','Padding horizontal (px)','24'),inp('size','Font size (px)','16')],[('css','CSS')],'Design'),
]
rows=[];meta=[]
D={'Design':'design'}
for slug,name,kind,desc,fields,out,cat in CA:
    d=D[cat];path='%s/%s.html'%(d,slug);h=head(name,desc,path,name)
    body='''<main>
<p><a href="../index.html">&larr; All tools</a></p>
<h1>%s</h1>
<p class="mu">%s Runs in your browser; nothing is uploaded.</p>
<div class="row" style="flex-wrap:wrap;gap:12px">%s</div>
<p id="st" class="mu" role="status" aria-live="polite"></p>
<dl id="res"></dl>
<div id="pv" aria-label="Preview" style="margin:12px 0;padding:32px;border-radius:8px;background:linear-gradient(135deg,#7f7fd5,#86a8e7,#91eae4);text-align:center"><div id="pvb" style="display:inline-block;padding:24px 32px;background:#e8e8ee;color:#222">Preview</div></div>
<footer class="mu"><p>Related: <a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script>
<script>%s</script></body></html>
'''%(html.escape(name),html.escape(desc),''.join(fields),JSCALC.replace('%KIND%',json.dumps(kind)).replace('%OUT%',json.dumps(out)).replace('%LIB%',nums),PV)
    open(ROOT+'/'+path,'w').write(h+body);rows.append([path,name,cat,desc]);meta.append(['ca',d+'/'+slug,kind,[x.split('name="')[1].split('"')[0] for x in fields]])
json.dump(meta,open('/tmp/pw/css-pages.json','w'))
print(register(rows),'registered')
