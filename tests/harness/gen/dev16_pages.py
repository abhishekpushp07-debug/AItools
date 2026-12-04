import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
geo=open('/tmp/pw/gen/dev16_geo.txt').read()
R=lambda n,l,mn,mx,d,st=1:'<label>%s <input class="opt" type="range" name="%s" min="%s" max="%s" step="%s" value="%s"> <span id="v_%s">%s</span></label>'%(l,n,mn,mx,st,d,n,d)
GT=[('color-blindness-simulator','Color Blindness Simulator','cbsim','See how an image looks with protanopia, deuteranopia, tritanopia or no color vision.','<label>Type <select class="opt" name="mode"><option value="protan">Protanopia (no red)</option><option value="deutan">Deuteranopia (no green)</option><option value="tritan">Tritanopia (no blue)</option><option value="achroma">Achromatopsia (no color)</option></select></label>'),
 ('vignette-effect','Vignette Effect','vignette','Darken the edges of a photo for a soft vignette look.',R('amount','Strength %',0,100,60)),
 ('film-grain','Film Grain','grain','Add repeatable film grain noise to a photo.',R('amount','Amount %',0,100,25)+R('seed','Seed',0,9999,1)),
 ('noise-texture-generator','Noise Texture Generator','noisetex','Make a random noise image in grey or color. The same seed gives the same image. Your own picture is not used.',R('w','Width px',8,512,64)+R('h','Height px',8,512,48)+R('seed','Seed',0,9999,1)+'<label>Mode <select class="opt" name="color"><option value="mono">Grey</option><option value="color">Color</option></select></label>')]
rows=[];meta=[]
for slug,name,kind,desc,ctl in GT:
    path='images/%s.html'%slug;h=head(name,desc,path,name)
    body='''<main>
<p><a href="../index.html">&larr; All tools</a></p>
<h1>%s</h1>
<p class="mu">%s Runs in your browser; your image is never uploaded. A sample is shown until you choose a file.</p>
<div class="row" style="flex-wrap:wrap;gap:12px"><input id="f" type="file" accept="image/*" aria-label="Choose an image">%s<button id="dl">Download PNG</button><span id="st" class="mu" role="status" aria-live="polite"></span></div>
<div style="display:flex;flex-wrap:wrap;gap:12px;margin-top:12px"><figure style="margin:0"><figcaption class="mu">Original</figcaption><canvas id="src" style="max-width:100%%;height:auto"></canvas></figure><figure style="margin:0"><figcaption class="mu">Result</figcaption><canvas id="out" style="max-width:100%%;height:auto"></canvas></figure></div>
<footer class="mu"><p>Related: <a href="sepia-filter.html">Sepia Filter</a> &middot; <a href="image-color-adjust.html">Image Color Adjust</a> &middot; <a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script></body></html>
'''%(html.escape(name),html.escape(desc),ctl,geo.replace('%KIND%',json.dumps(kind)))
    open(ROOT+'/'+path,'w').write(h+body);rows.append([path,name,'Images',desc]);meta.append(['geo',slug,kind])
json.dump(meta,open('/tmp/pw/dev16-pages.json','w'))
print(register(rows),'registered')
