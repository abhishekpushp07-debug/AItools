import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ROWS=[]
def emit(folder,slug,title,desc,cat,body,script,regdesc):
    h=head(title,desc,f"{folder}/{slug}.html",title)
    open(ROOT+f'/{folder}/{slug}.html','w').write(h.split('<main>')[0]+'<main>'+body+'</main>\n<script>'+script+'</script></body></html>')
    ROWS.append([f"{folder}/{slug}.html",title,cat,regdesc])
FOOT='<footer class="mu"><p>Related: %s &middot; <a href="../index.html">All tools</a></p></footer>'
SHELL=r"""
let cur=null,url=null;
function show(r){const cv=$("cv");cv.width=r.w;cv.height=r.h;cv.getContext("2d").putImageData(new ImageData(r.out,r.w,r.h),0,0);$("card").style.display="";
 $("res").innerHTML="<dt>Output size</dt><dd data-k=\"0\">"+r.w+" x "+r.h+"</dd>";
 cv.toBlob(b=>{if(url)URL.revokeObjectURL(url);url=URL.createObjectURL(b);$("dl").href=url;$("dlp").style.display=""},"image/png")}
function render(){$("res").innerHTML="";$("dlp").style.display="none";$("card").style.display="none";if(!cur)return;
 let r;try{r=RUN(cur.w,cur.h,cur.px,vals())}catch(e){$("st").textContent=e.message;return}$("st").textContent="";show(r)}
document.querySelectorAll(".f").forEach(e=>{e.addEventListener("input",render);e.addEventListener("change",render)});
$("f").addEventListener("change",async()=>{const file=$("f").files[0];cur=null;render();if(!file)return;
 if(file.size>50*1024*1024){$("st").textContent="Image file must be at most 50 MB";return}
 $("st").textContent="Decoding...";let bm;try{bm=await createImageBitmap(file)}catch(e){$("st").textContent="Could not read that image";return}
 if(bm.width*bm.height>40000000){$("st").textContent="Image is too large (max 40 megapixels)";return}
 const c=document.createElement("canvas");c.width=bm.width;c.height=bm.height;const g=c.getContext("2d",{willReadFrequently:true});g.drawImage(bm,0,0);
 cur={w:bm.width,h:bm.height,px:g.getImageData(0,0,bm.width,bm.height).data};render()});
"""
COMMON_BODY="""<div class="row"><input id="f" type="file" accept="image/*" aria-label="Choose an image"></div>
<div class="row">%s</div>
<p id="st" class="mu" role="status" aria-live="polite"></p>
<dl id="res"></dl>
<div class="card" id="card" style="display:none"><canvas id="cv" style="max-width:100%%;height:auto"></canvas></div>
<p id="dlp" style="display:none"><a id="dl" download="%s.png">Download PNG</a></p>"""
CHK=r"""function chkImg(w,h,px){if(!(Number.isInteger(w)&&Number.isInteger(h)&&w>=1&&h>=1))throw new Error("Image is empty");
 if(w*h>40000000)throw new Error("Image is too large (max 40 megapixels)");if(!px||px.length!==w*h*4)throw new Error("Image data does not match its size")}
function int(v,lo,hi,msg){const s=String(v==null?"":v).trim();if(!/^-?\d{1,4}$/.test(s)||Number(s)<lo||Number(s)>hi)throw new Error(msg);return Number(s)}
"""
# ---- screenshot studio
emit('images','screenshot-studio','Screenshot Studio','Add padding, a background and a border around a screenshot.','Images',
"""<p><a href="../index.html">&larr; All tools</a></p>
<h1>Screenshot Studio</h1>
<p class="mu">Place a screenshot on a colored or gradient background with padding and an optional border, and download a PNG. Runs in your browser; nothing is uploaded.</p>
"""+COMMON_BODY%("""<label>Padding px (0 to 200) <input class="f" name="pad" value="40" inputmode="decimal" autocomplete="off"></label>
<label>Background <input class="f" name="bg" value="#4f46e5" autocomplete="off"></label>
<label>Gradient to (optional) <input class="f" name="bg2" value="#ec4899" autocomplete="off"></label>
<label>Border px <input class="f" name="bw" value="0" inputmode="decimal" autocomplete="off"></label>
<label>Border color <input class="f" name="bc" value="#ffffff" autocomplete="off"></label>""","screenshot-studio")+FOOT%'<a href="image-border.html">Image Border</a> &middot; <a href="image-crop.html">Image Crop</a>',
r"""(function(){"use strict";const $=id=>document.getElementById(id);
"""+CHK+r"""function hex(s,optional){s=String(s==null?"":s).trim();if(optional&&s==="")return null;
 const m=/^#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$/.exec(s);if(!m)throw new Error("Color must be a hex value like #1a2b3c");let h=m[1];if(h.length===3)h=h[0]+h[0]+h[1]+h[1]+h[2]+h[2];
 return[parseInt(h.slice(0,2),16),parseInt(h.slice(2,4),16),parseInt(h.slice(4,6),16)]}
function studio(w,h,px,o){chkImg(w,h,px);
 const pad=int(o.pad,0,200,"Padding must be a whole number from 0 to 200"),bw=int(o.bw,0,200,"Border must be a whole number from 0 to the padding");
 if(bw>pad)throw new Error("Border must be a whole number from 0 to the padding");
 const c1=hex(o.bg,false),c2=hex(o.bg2,true),bc=hex(o.bc,false);
 const W=w+2*pad,H=h+2*pad;if(W*H>40000000)throw new Error("Image is too large (max 40 megapixels)");
 const out=new Uint8ClampedArray(W*H*4);
 for(let y=0;y<H;y++){let r=c1[0],g=c1[1],b=c1[2];
  if(c2&&H>1){const t=y/(H-1);r=Math.floor(c1[0]+(c2[0]-c1[0])*t+0.5);g=Math.floor(c1[1]+(c2[1]-c1[1])*t+0.5);b=Math.floor(c1[2]+(c2[2]-c1[2])*t+0.5)}
  for(let x=0;x<W;x++){const i=(y*W+x)*4;out[i]=r;out[i+1]=g;out[i+2]=b;out[i+3]=255}}
 for(let y=pad-bw;y<pad+h+bw;y++)for(let x=pad-bw;x<pad+w+bw;x++){if(x>=pad&&x<pad+w&&y>=pad&&y<pad+h)continue;const i=(y*W+x)*4;out[i]=bc[0];out[i+1]=bc[1];out[i+2]=bc[2]}
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){const s=(y*w+x)*4,d=((y+pad)*W+x+pad)*4,a=px[s+3];
  for(let k=0;k<3;k++)out[d+k]=Math.floor((px[s+k]*a+out[d+k]*(255-a))/255+0.5);out[d+3]=255}
 return{w:W,h:H,out}}
const RUN=studio;
function vals(){const q=n=>document.querySelector("[name="+n+"]").value;return{pad:q("pad"),bg:q("bg"),bg2:q("bg2"),bw:q("bw"),bc:q("bc")}}
window.__ss={run:(w,h,px,o)=>{try{const r=studio(w,h,px,o);return{w:r.w,h:r.h,out:Array.from(r.out)}}catch(e){return{error:e.message}}}};
"""+SHELL+"})();","Place a screenshot on a background with padding and a border.")
# ---- photo editor
emit('images','photo-editor','Photo Editor','Adjust brightness, contrast and saturation, then rotate or flip a photo.','Images',
"""<p><a href="../index.html">&larr; All tools</a></p>
<h1>Photo Editor</h1>
<p class="mu">Adjust brightness, contrast and saturation, convert to grayscale, flip or rotate, and download a PNG. Runs in your browser; nothing is uploaded.</p>
"""+COMMON_BODY%("""<label>Brightness (-100 to 100) <input class="f" name="br" value="0" inputmode="decimal" autocomplete="off"></label>
<label>Contrast (-100 to 100) <input class="f" name="ct" value="0" inputmode="decimal" autocomplete="off"></label>
<label>Saturation (-100 to 100) <input class="f" name="sa" value="0" inputmode="decimal" autocomplete="off"></label>
<label><input class="f" type="checkbox" name="gs"> Grayscale</label>
<label><input class="f" type="checkbox" name="fh"> Flip horizontal</label>
<label><input class="f" type="checkbox" name="fv"> Flip vertical</label>
<label>Rotate <select class="f" name="rot"><option>0</option><option>90</option><option>180</option><option>270</option></select></label>""","photo-editor")+FOOT%'<a href="image-color-adjust.html">Image Color Adjust</a> &middot; <a href="image-crop.html">Image Crop</a>',
r"""(function(){"use strict";const $=id=>document.getElementById(id);
"""+CHK+r"""function cl(v){return v<0?0:v>255?255:v}
function edit(w,h,px,o){chkImg(w,h,px);
 const br=int(o.br,-100,100,"Brightness must be a whole number from -100 to 100"),ct=int(o.ct,-100,100,"Contrast must be a whole number from -100 to 100"),sa=int(o.sa,-100,100,"Saturation must be a whole number from -100 to 100");
 const rot=String(o.rot);if(!["0","90","180","270"].includes(rot))throw new Error("Rotation must be 0, 90, 180 or 270");
 const add=Math.floor(br*2.55+0.5),C=ct*2.55,f=259*(C+255)/(255*(259-C)),sf=1+sa/100;
 const t=new Uint8ClampedArray(px.length);
 for(let i=0;i<px.length;i+=4){let c=[px[i],px[i+1],px[i+2]];
  c=c.map(v=>cl(v+add));c=c.map(v=>cl(Math.floor(f*(v-128)+128+0.5)));
  const gray=c[0]*0.299+c[1]*0.587+c[2]*0.114;c=c.map(v=>cl(Math.floor(gray+(v-gray)*sf+0.5)));
  if(o.gs){const g2=Math.floor(c[0]*0.299+c[1]*0.587+c[2]*0.114+0.5);c=[g2,g2,g2]}
  t[i]=c[0];t[i+1]=c[1];t[i+2]=c[2];t[i+3]=px[i+3]}
 const fh=!!o.fh,fv=!!o.fv;const g=new Uint8ClampedArray(px.length);
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){const sx=fh?w-1-x:x,sy=fv?h-1-y:y,s=(sy*w+sx)*4,d=(y*w+x)*4;g[d]=t[s];g[d+1]=t[s+1];g[d+2]=t[s+2];g[d+3]=t[s+3]}
 if(rot==="0")return{w,h,out:g};
 const W=rot==="180"?w:h,H=rot==="180"?h:w,out=new Uint8ClampedArray(px.length);
 for(let y=0;y<h;y++)for(let x=0;x<w;x++){let nx,ny;
  if(rot==="90"){nx=h-1-y;ny=x}else if(rot==="180"){nx=w-1-x;ny=h-1-y}else{nx=y;ny=w-1-x}
  const s=(y*w+x)*4,d=(ny*W+nx)*4;out[d]=g[s];out[d+1]=g[s+1];out[d+2]=g[s+2];out[d+3]=g[s+3]}
 return{w:W,h:H,out}}
const RUN=edit;
function vals(){const q=n=>document.querySelector("[name="+n+"]");return{br:q("br").value,ct:q("ct").value,sa:q("sa").value,gs:q("gs").checked,fh:q("fh").checked,fv:q("fv").checked,rot:q("rot").value}}
window.__pe={run:(w,h,px,o)=>{try{const r=edit(w,h,px,o);return{w:r.w,h:r.h,out:Array.from(r.out)}}catch(e){return{error:e.message}}}};
"""+SHELL+"})();","Adjust, flip and rotate a photo and download a PNG.")
register(ROWS);print("written",len(ROWS))
