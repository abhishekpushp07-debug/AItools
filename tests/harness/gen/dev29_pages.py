import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ns={};exec(open('/tmp/pw/gen/skel.txt').read(),{'html':html,'json':json},ns);JSCALC=ns['JS'];inp=ns['inp']
LIB=r'''
const E=m=>({error:m});
const wrap=fn=>v=>{try{return fn(v)}catch(e){return E(e.message)}};
const HEX=/^#[0-9a-fA-F]{6}$/;
const hx=(t,l)=>{const s=String(t).trim();if(!HEX.test(s))throw new Error(l+" must look like #aabbcc");return s.toLowerCase()};
function pat(v){const c1=hx(v.c1,"Color 1"),c2=hx(v.c2,"Color 2");const s=String(v.size).trim();if(!/^\d{1,3}$/.test(s)||Number(s)<4||Number(s)>200)throw new Error("Size must be 4 to 200");const n=Number(s),h=Math.floor(n/2);let c;
 if(v.kind==="stripes")c=["background-color: "+c1+";","background-image: repeating-linear-gradient(45deg, "+c2+" 0, "+c2+" "+h+"px, transparent "+h+"px, transparent "+n+"px);"];
 else if(v.kind==="checker"){const g="linear-gradient(45deg, "+c2+" 25%, transparent 25%, transparent 75%, "+c2+" 75%)";c=["background-color: "+c1+";","background-image: "+g+", "+g+";","background-size: "+n+"px "+n+"px;","background-position: 0 0, "+h+"px "+h+"px;"]}
 else if(v.kind==="dots"){const r=Math.max(1,Math.floor(n/5));c=["background-color: "+c1+";","background-image: radial-gradient("+c2+" "+r+"px, transparent "+r+"px);","background-size: "+n+"px "+n+"px;"]}
 else if(v.kind==="grid")c=["background-color: "+c1+";","background-image: linear-gradient("+c2+" 1px, transparent 1px), linear-gradient(90deg, "+c2+" 1px, transparent 1px);","background-size: "+n+"px "+n+"px;"];
 else throw new Error("Unknown pattern");return{css:c.join("\n"),lines:c.length}}
function blob(v){const k=["a","b","c","d","e","f","g","h"];const p=k.map(x=>{const s=String(v[x]).trim();if(!/^\d{2}$/.test(s)||Number(s)<20||Number(s)>80)throw new Error("Every radius must be 20 to 80");return Number(s)});
 const w=String(v.w).trim(),h=String(v.ht).trim();if(!/^\d{2,4}$/.test(w)||!/^\d{2,4}$/.test(h))throw new Error("Width and height must be 10 to 9999");const col=hx(v.color,"Color");
 return{css:["width: "+Number(w)+"px;","height: "+Number(h)+"px;","border-radius: "+p.slice(0,4).map(x=>x+"%").join(" ")+" / "+p.slice(4).map(x=>x+"%").join(" ")+";","background: "+col+";"].join("\n")}}
const POS=["0% 0%","100% 0%","100% 100%","0% 100%","50% 50%","25% 75%"];
function mesh(v){const cs=String(v.colors).split("\n").map(x=>x.trim()).filter(x=>x!=="");if(cs.length<2||cs.length>6)throw new Error("Give 2 to 6 colors, one per line");const c=cs.map((x,i)=>hx(x,"Color "+(i+1)));
 const L=c.map((x,i)=>"  radial-gradient(at "+POS[i]+", "+x+" 0, transparent 50%)");return{css:"background-color: "+c[0]+";\nbackground-image:\n"+L.join(",\n")+";",layers:c.length}}
const CALC={pat:wrap(pat),blob:wrap(blob),mesh:wrap(mesh)};
function compute(kind,v){return CALC[kind](v)}
'''
S=lambda n,l,o,d:inp(n,l,d,'select',o)
CA=[
('css-pattern-generator','CSS Pattern Generator','pat','Make stripes, checkerboard, dots or grid backgrounds with pure CSS.',[S('kind','Pattern',[('stripes','Stripes'),('checker','Checkerboard'),('dots','Dots'),('grid','Grid')],'checker'),inp('c1','Color 1','#ffffff'),inp('c2','Color 2','#dddddd'),inp('size','Tile size (px)','40')],[('css','CSS'),('lines','Lines')],'Design'),
('css-blob-generator','CSS Blob Generator','blob','Shape an organic blob with the 8-value border-radius trick.',[inp('a','Top left, horizontal (%)','60'),inp('b','Top right, horizontal (%)','40'),inp('c','Bottom right, horizontal (%)','70'),inp('d','Bottom left, horizontal (%)','30'),inp('e','Top left, vertical (%)','30'),inp('f','Top right, vertical (%)','60'),inp('g','Bottom right, vertical (%)','40'),inp('h','Bottom left, vertical (%)','70'),inp('w','Width (px)','240'),inp('ht','Height (px)','240'),inp('color','Color','#6a5acd')],[('css','CSS')],'Design'),
('css-mesh-gradient-generator','CSS Mesh Gradient Generator','mesh','Blend 2 to 6 colors into a soft mesh style background.',[inp('colors','Colors (one per line)','#ff6b6b\n#feca57\n#48dbfb\n#5f27cd','area')],[('css','CSS'),('layers','Layers')],'Design'),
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
json.dump(meta,open('/tmp/pw/dev29-pages.json','w'))
print(register(rows),'registered')
