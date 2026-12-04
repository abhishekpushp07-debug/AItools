import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
JSLIB=r'''
const rnd=x=>Math.floor(x+0.5);
const cl=x=>x<0?0:x>255?255:x;
const gray=(r,g,b)=>rnd(0.299*r+0.587*g+0.114*b);
const hx=s=>[1,3,5].map(i=>parseInt(String(s).slice(i,i+2),16));
function rgb2hls(r,g,b){const mx=Math.max(r,g,b),mn=Math.min(r,g,b),sm=mx+mn,rg=mx-mn,l=sm/2;if(mn===mx)return[0,l,0];const s=l<=0.5?rg/sm:rg/(2-mx-mn);const rc=(mx-r)/rg,gc=(mx-g)/rg,bc=(mx-b)/rg;let h;if(r===mx)h=bc-gc;else if(g===mx)h=2+rc-bc;else h=4+gc-rc;h=h/6;h=((h%1)+1)%1;return[h,l,s]}
function v_(m1,m2,h){h=((h%1)+1)%1;if(h<1/6)return m1+(m2-m1)*h*6;if(h<0.5)return m2;if(h<2/3)return m1+(m2-m1)*(2/3-h)*6;return m1}
function hls2rgb(h,l,s){if(s===0)return[l,l,l];const m2=l<=0.5?l*(1+s):l+s-(l*s);const m1=2*l-m2;return[v_(m1,m2,h+1/3),v_(m1,m2,h),v_(m1,m2,h-1/3)]}
const KER={blur:[[1,1,1,1,1,1,1,1,1],9,0],sharpen:[[0,-1,0,-1,5,-1,0,-1,0],1,0],emboss:[[-2,-1,0,-1,1,1,0,1,2],1,128],edge:[[-1,-1,-1,-1,8,-1,-1,-1,-1],1,0]};
function conv(d,w,h,k){const [K,div,off]=KER[k];const o=new Uint8ClampedArray(d.length);for(let y=0;y<h;y++)for(let x=0;x<w;x++){const i=(y*w+x)*4;for(let c=0;c<3;c++){let s=0;for(let j=0;j<9;j++){const yy=Math.min(h-1,Math.max(0,y+Math.floor(j/3)-1)),xx=Math.min(w-1,Math.max(0,x+j%3-1));s+=K[j]*d[(yy*w+xx)*4+c]}o[i+c]=cl(rnd(s/div)+off)}o[i+3]=d[i+3]}return o}
function process(kind,d,w,h,o){o=o||{};const out=new Uint8ClampedArray(d.length);
 if(kind==="blur"||kind==="sharpen"||kind==="emboss"||kind==="edge")return conv(d,w,h,kind);
 if(kind==="pixelate"){const b=Math.max(1,Math.floor(o.size||8));for(let by=0;by<h;by+=b)for(let bx=0;bx<w;bx+=b){const ex=Math.min(w,bx+b),ey=Math.min(h,by+b),n=(ex-bx)*(ey-by);const s=[0,0,0,0];for(let y=by;y<ey;y++)for(let x=bx;x<ex;x++)for(let c=0;c<4;c++)s[c]+=d[(y*w+x)*4+c];for(let y=by;y<ey;y++)for(let x=bx;x<ex;x++)for(let c=0;c<4;c++)out[(y*w+x)*4+c]=rnd(s[c]/n)}return out}
 let lo,hi;if(kind==="duotone"){lo=hx(o.dark);hi=hx(o.light)}
 for(let i=0;i<d.length;i+=4){const r=d[i],g=d[i+1],b=d[i+2];let R=r,G=g,B=b;
  switch(kind){
   case"gray":R=G=B=gray(r,g,b);break;
   case"sepia":{const a=(o.amount===undefined?100:o.amount)/100;const t=[0.393*r+0.769*g+0.189*b,0.349*r+0.686*g+0.168*b,0.272*r+0.534*g+0.131*b];const s=t.map(v=>rnd(v>255?255:v));const f=(c,sv)=>rnd(c+(sv-c)*a);R=f(r,s[0]);G=f(g,s[1]);B=f(b,s[2]);break}
   case"invert":R=255-r;G=255-g;B=255-b;break;
   case"posterize":{const n=o.levels||4;const q=c=>rnd(Math.floor(c*n/256)*255/(n-1));R=q(r);G=q(g);B=q(b);break}
   case"threshold":R=G=B=gray(r,g,b)>=(o.t===undefined?128:o.t)?255:0;break;
   case"solarize":{const t=o.t===undefined?128:o.t;R=r<t?r:255-r;G=g<t?g:255-g;B=b<t?b:255-b;break}
   case"gamma":{const e=1/(o.g||1);const f=c=>rnd(255*Math.pow(c/255,e));R=f(r);G=f(g);B=f(b);break}
   case"hue":{const [h,l,s]=rgb2hls(r/255,g/255,b/255);const q=hls2rgb(((h+(o.deg||0)/360)%1+1)%1,l,s);R=rnd(q[0]*255);G=rnd(q[1]*255);B=rnd(q[2]*255);break}
   case"duotone":{const y=gray(r,g,b);R=rnd(lo[0]+(hi[0]-lo[0])*y/255);G=rnd(lo[1]+(hi[1]-lo[1])*y/255);B=rnd(lo[2]+(hi[2]-lo[2])*y/255);break}}
  out[i]=R;out[i+1]=G;out[i+2]=B;out[i+3]=d[i+3]}
 return out}
'''
JS=r'''(function(){"use strict";const KIND=%KIND%;const $=id=>document.getElementById(id);
%LIB%
function opts(){const o={};document.querySelectorAll(".opt").forEach(e=>{o[e.name]=e.type==="color"?e.value:Number(e.value);const l=document.getElementById("v_"+e.name);if(l)l.textContent=e.value});return o}
let img=null;
function sample(){const c=document.createElement("canvas");c.width=160;c.height=100;const x=c.getContext("2d");const g=x.createLinearGradient(0,0,160,0);g.addColorStop(0,"#e63946");g.addColorStop(0.5,"#f1fa8c");g.addColorStop(1,"#1d3557");x.fillStyle=g;x.fillRect(0,0,160,100);x.fillStyle="#fff";x.fillRect(20,20,40,40);x.fillStyle="#111";x.beginPath();x.arc(110,55,28,0,7);x.fill();return c}
function draw(){const s=$("src"),o=$("out");s.width=o.width=img.width;s.height=o.height=img.height;const sx=s.getContext("2d");sx.drawImage(img,0,0);const id=sx.getImageData(0,0,s.width,s.height);
 const r=process(KIND,id.data,s.width,s.height,opts());o.getContext("2d").putImageData(new ImageData(r,s.width,s.height),0,0);$("st").textContent=s.width+" x "+s.height+" px"}
window.__img={process,kind:KIND,opts,draw};
$("f").addEventListener("change",e=>{const f=e.target.files[0];if(!f)return;const u=URL.createObjectURL(f);const i=new Image();i.onload=()=>{img=i;draw();URL.revokeObjectURL(u)};i.onerror=()=>{$("st").textContent="Could not read that image"};i.src=u});
document.querySelectorAll(".opt").forEach(e=>e.addEventListener("input",()=>{if(img)draw()}));
$("dl").addEventListener("click",()=>{$("out").toBlob(b=>{const a=document.createElement("a");a.href=URL.createObjectURL(b);a.download=KIND+".png";a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)})});
img=sample();draw()})();'''
R=lambda n,l,mn,mx,d,st=1:'<label>%s <input class="opt" type="range" name="%s" min="%s" max="%s" step="%s" value="%s"> <span id="v_%s">%s</span></label>'%(l,n,mn,mx,st,d,n,d)
C=lambda n,l,d:'<label>%s <input class="opt" type="color" name="%s" value="%s"></label>'%(l,n,d)
T=[
 ('grayscale-image','Grayscale Image','gray','Turn a photo into black and white.',''),
 ('sepia-filter','Sepia Filter','sepia','Give a photo a warm sepia tone.',R('amount','Amount %',0,100,100)),
 ('invert-image','Invert Image Colors','invert','Make a negative of a photo.',''),
 ('posterize-image','Posterize Image','posterize','Reduce a photo to a few color levels.',R('levels','Levels',2,16,4)),
 ('threshold-image','Threshold Image','threshold','Black and white by brightness cutoff.',R('t','Threshold',0,255,128)),
 ('solarize-image','Solarize Image','solarize','Invert only the bright tones.',R('t','Threshold',0,255,128)),
 ('gamma-correction','Gamma Correction','gamma','Lighten or darken midtones with a gamma curve.',R('g','Gamma',0.1,5,1.5,0.1)),
 ('hue-shift','Hue Shift','hue','Rotate every color around the color wheel.',R('deg','Degrees',-180,180,90)),
 ('duotone-generator','Duotone Generator','duotone','Map a photo to two colors, dark and light.',C('dark','Dark','#1a1a40')+C('light','Light','#ffd27f')),
 ('image-pixelate','Pixelate Image','pixelate','Average the image in square blocks.',R('size','Block size',2,64,8)),
 ('blur-image','Blur Image','blur','Soften a photo with a 3x3 box blur.',''),
 ('sharpen-image','Sharpen Image','sharpen','Sharpen edges with a 3x3 kernel.',''),
 ('emboss-image','Emboss Image','emboss','Raised relief effect.',''),
 ('edge-detection','Edge Detection','edge','Highlight edges with a Laplacian filter.',''),
]
rows=[]
for slug,name,kind,desc,ctl in T:
    path='images/%s.html'%slug;h=head(name,desc,path,name)
    body='''<main>
<p><a href="../index.html">&larr; All tools</a></p>
<h1>%s</h1>
<p class="mu">%s Runs in your browser; your image is never uploaded. A sample is shown until you choose a file.</p>
<div class="row" style="flex-wrap:wrap;gap:12px"><input id="f" type="file" accept="image/*" aria-label="Choose an image">%s<button id="dl">Download PNG</button><span id="st" class="mu" role="status" aria-live="polite"></span></div>
<div style="display:flex;flex-wrap:wrap;gap:12px;margin-top:12px"><figure style="margin:0"><figcaption class="mu">Original</figcaption><canvas id="src" style="max-width:100%%;height:auto"></canvas></figure><figure style="margin:0"><figcaption class="mu">Result</figcaption><canvas id="out" style="max-width:100%%;height:auto"></canvas></figure></div>
<footer class="mu"><p>Related: <a href="image-color-adjust.html">Image Color Adjust</a> &middot; <a href="image-resize.html">Image Resize</a> &middot; <a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script></body></html>
'''%(html.escape(name),html.escape(desc),ctl,JS.replace('%KIND%',json.dumps(kind)).replace('%LIB%',JSLIB))
    open(ROOT+'/'+path,'w').write(h+body);rows.append([path,name,'Images',desc])
json.dump([[r[0][:-5],t[2]] for r,t in zip(rows,T)],open('/tmp/pw/img-pages.json','w'))
print(register(rows),'registered')
