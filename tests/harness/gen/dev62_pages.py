import sys,json;sys.path.insert(0,'/tmp/pw/gen')
from common import *
P=[["Playfair Display","serif","Source Sans 3","sans","elegant"],["Merriweather","serif","Open Sans","sans","classic"],["Montserrat","sans","Merriweather","serif","modern"],["Lora","serif","Roboto","sans","classic"],["Oswald","sans","Quattrocento","serif","bold"],["Raleway","sans","Lato","sans","modern"],["Abril Fatface","display","Poppins","sans","bold"],["Cormorant Garamond","serif","Proza Libre","sans","elegant"],["Space Grotesk","sans","Inter","sans","technical"],["Fira Code","mono","Fira Sans","sans","technical"],["Pacifico","display","Quicksand","sans","playful"],["Bebas Neue","display","Roboto","sans","bold"],["DM Serif Display","serif","DM Sans","sans","modern"],["Libre Baskerville","serif","Libre Franklin","sans","classic"],["Poppins","sans","Inter","sans","modern"],["Fredoka","display","Nunito","sans","playful"],["IBM Plex Serif","serif","IBM Plex Sans","sans","technical"],["Archivo Black","display","Archivo","sans","bold"],["Josefin Sans","sans","Lora","serif","elegant"],["JetBrains Mono","mono","Inter","sans","technical"],["Comfortaa","display","Open Sans","sans","playful"],["Crimson Text","serif","Work Sans","sans","classic"],["Spectral","serif","Karla","sans","elegant"],["Lobster","display","Cabin","sans","playful"]]
json.dump(P,open('/tmp/pw/dev62-pairs.json','w'))
BODY="""
<p><a href="../index.html">&larr; All tools</a></p>
<h1>Font Pairing</h1>
<p class="mu">Find heading and body font pairs that work together, with the Google Fonts link and CSS to copy. Previews use your system fonts; nothing is loaded from outside.</p>
<div class="row"><label>Style <select class="f" name="style"><option value="">Any</option><option>serif+sans</option><option>sans+sans</option><option>sans+serif</option><option>display+sans</option><option>mono+sans</option></select></label>
<label>Mood <select class="f" name="mood"><option value="">Any</option><option>elegant</option><option>classic</option><option>modern</option><option>bold</option><option>technical</option><option>playful</option></select></label>
<label>Search <input class="f" name="q" value="" autocomplete="off" aria-label="Search fonts"></label></div>
<p id="st" class="mu" role="status" aria-live="polite"></p>
<div id="list"></div>
<footer class="mu"><p>Related: <a href="../design/color-converter.html">Color Converter</a> &middot; <a href="../index.html">All tools</a></p></footer>
"""
SCRIPT=r"""(function(){"use strict";const $=id=>document.getElementById(id);
const P=%s;
const STY=["","serif+sans","sans+sans","sans+serif","display+sans","mono+sans"],MOOD=["","elegant","classic","modern","bold","technical","playful"];
const GEN={serif:"serif",sans:"sans-serif",display:"cursive",mono:"monospace"};
function find(v){const s=String(v.style==null?"":v.style),m=String(v.mood==null?"":v.mood),q=String(v.q==null?"":v.q).trim().toLowerCase();
 if(!STY.includes(s))return{error:"Unknown style"};if(!MOOD.includes(m))return{error:"Unknown mood"};
 if(q.length>40)return{error:"Search is too long"};
 const out=[];P.forEach((p,i)=>{if(s&&p[1]+"+"+p[3]!==s)return;if(m&&p[4]!==m)return;
  if(q&&!(p[0]+" "+p[2]).toLowerCase().includes(q))return;out.push(i)});return{ids:out}}
const fam=n=>n.replace(/ /g,"+");
function css(i){const p=P[i];if(!p)return{error:"Unknown pair"};
 const url="https://fonts.googleapis.com/css2?family="+fam(p[0])+":wght@700&family="+fam(p[2])+":wght@400;700&display=swap";
 const rules="h1, h2, h3 { font-family: '"+p[0]+"', "+GEN[p[1]]+"; font-weight: 700; }\nbody { font-family: '"+p[2]+"', "+GEN[p[3]]+"; font-weight: 400; }";
 return{url,rules,title:p[0]+" + "+p[2]}}
window.__fp={find,css,count:P.length};
function render(){const r=find({style:document.querySelector("[name=style]").value,mood:document.querySelector("[name=mood]").value,q:document.querySelector("[name=q]").value});
 const L=$("list");L.textContent="";if(r.error){$("st").textContent=r.error;return}
 $("st").textContent=r.ids.length?r.ids.length+" pairs":"No pairs match";
 for(const i of r.ids){const c=css(i),p=P[i],d=document.createElement("div");d.className="card";d.dataset.id=i;
  const h=document.createElement("h3");h.textContent=c.title;h.style.fontFamily=GEN[p[1]];
  const b=document.createElement("p");b.textContent="The quick brown fox jumps over the lazy dog. "+p[4]+" mood.";b.style.fontFamily=GEN[p[3]];
  const pre=document.createElement("pre");pre.textContent='<link rel="stylesheet" href="'+c.url+'">\n'+c.rules;pre.style.whiteSpace="pre-wrap";
  const btn=document.createElement("button");btn.type="button";btn.textContent="Copy CSS";btn.addEventListener("click",()=>{const t='<link rel="stylesheet" href="'+c.url+'">\n'+c.rules;if(navigator.clipboard)navigator.clipboard.writeText(t).then(()=>{btn.textContent="Copied"},()=>{btn.textContent="Copy failed"})});
  d.append(h,b,pre,btn);L.append(d)}}
document.querySelectorAll(".f").forEach(e=>{e.addEventListener("input",render);e.addEventListener("change",render)});
render();
})();""" % json.dumps(P)
h=head("Font Pairing","Find heading and body font pairs with ready-to-copy Google Fonts CSS.","design/font-pairing.html","Font Pairing")
open(ROOT+'/design/font-pairing.html','w').write(h.split('<main>')[0]+'<main>'+BODY+'</main>\n<script>'+SCRIPT+'</script></body></html>')
register([["design/font-pairing.html","Font Pairing","Design","Find heading and body font pairs with copy-ready Google Fonts CSS."]])
print("written")
