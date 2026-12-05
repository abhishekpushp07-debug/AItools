import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *

GF_BODY=r"""
<p><a href="../index.html">&larr; All tools</a></p>
<h1>GIF Frames</h1>
<p class="mu">Extract every frame from an animated GIF as a PNG image, with per-frame delays. Runs in your browser; nothing is uploaded.</p>
<div class="row"><input id="f" type="file" accept="image/gif" aria-label="Choose a GIF file"></div>
<p id="st" class="mu" role="status" aria-live="polite"></p>
<dl id="res"></dl>
<div id="frames"></div>
<footer class="mu"><p>Related: <a href="gif-maker.html">GIF Maker</a> &middot; <a href="video-frames.html">Video Frames</a> &middot; <a href="../index.html">All tools</a></p></footer>
"""
GF_SCRIPT=r"""(function(){"use strict";const $=id=>document.getElementById(id);
const OUT=[["frames","Frames"],["dims","Size"],["loop","Loops"],["total","Total duration"]];
function lzwDecode(bytes,minCode){const clear=1<<minCode,eoi=clear+1;let dict,next,width,prev,out=[];
 const reset=()=>{dict=[];for(let i=0;i<clear;i++)dict[i]=[i];dict[clear]=[];dict[eoi]=[];next=eoi+1;width=minCode+1;prev=null};
 reset();let bit=0;
 const read=()=>{let v=0;for(let i=0;i<width;i++){const b=(bytes[bit>>3]>>(bit&7))&1;v|=b<<i;bit++}return v};
 while(bit+width<=bytes.length*8){const code=read();
  if(code===clear){reset();continue}
  if(code===eoi)break;
  if(prev===null){if(!dict[code])break;out.push(...dict[code]);prev=code;continue}
  let entry;if(code<next&&dict[code])entry=dict[code];else entry=dict[prev].concat(dict[prev][0]);
  out.push(...entry);dict[next++]=dict[prev].concat(entry[0]);prev=code;
  if(next===(1<<width)&&width<12)width++}
 return out}
function decodeGif(buf){const b=buf instanceof Uint8Array?buf:new Uint8Array(buf);
 if(b.length<13||b[0]!==71||b[1]!==73||b[2]!==70)throw new Error("That file is not a GIF");
 const w=b[6]|b[7]<<8,h=b[8]|b[9]<<8;if(!w||!h)throw new Error("Bad GIF dimensions");
 if(w>2000||h>2000)throw new Error("GIF must be at most 2000 x 2000");
 const packed=b[10],bg=b[11];let pos=13;
 let gct=null;if(packed&128){const n=3*(2<<(packed&7));gct=b.slice(pos,pos+n);pos+=n}
 let loop=null,gce={delay:0,disp:0,trans:-1};const frames=[];const delays=[],disps=[];
 const canvas=new Uint8Array(w*h*4);
 while(pos<b.length){const t=b[pos++];
  if(t===0x3B)break;
  if(t===0x21){const label=b[pos++];
   if(label===0xF9){if(b[pos]!==4)throw new Error("Bad GIF (graphics control)");
    const p=b[pos+1];gce={disp:(p>>2)&7,trans:p&1?b[pos+4]:-1,delay:b[pos+2]|b[pos+3]<<8};pos+=5;
    if(b[pos]!==0)throw new Error("Bad GIF (graphics control)");pos++}
   else{let sz;while(pos<b.length&&(sz=b[pos])!==0){const blk=b.slice(pos+1,pos+1+sz);
     if(label===0xFF&&sz>=11&&String.fromCharCode(...blk.slice(0,11))==="NETSCAPE2.0"){const sz2=b[pos+1+sz];if(sz2>=3)loop=b[pos+1+sz+2]|b[pos+1+sz+3]<<8}
     pos+=1+sz}pos++}
   continue}
  if(t!==0x2C)throw new Error("Bad GIF (unknown block)");
  const x=b[pos]|b[pos+1]<<8,y=b[pos+2]|b[pos+3]<<8,fw=b[pos+4]|b[pos+5]<<8,fh=b[pos+6]|b[pos+7]<<8,fp=b[pos+8];pos+=9;
  let pal=gct;if(fp&128){const n=3*(2<<(fp&7));pal=b.slice(pos,pos+n);pos+=n}
  if(!pal)throw new Error("Bad GIF (no palette)");
  const minCode=b[pos++];let chunks=[];let sz;
  while(pos<b.length&&(sz=b[pos])!==0){chunks.push(b.slice(pos+1,pos+1+sz));pos+=1+sz}pos++;
  const data=[];chunks.forEach(c=>{for(const v of c)data.push(v)});
  const idx=lzwDecode(data,Math.max(minCode,2));
  if(idx.length<fw*fh)throw new Error("Bad GIF (truncated image data)");
  const rows=new Array(fh);
  if(fp&64){const order=[];
   for(let s=0;s<fh;s+=8)order.push(s);for(let s=4;s<fh;s+=8)order.push(s);
   for(let s=2;s<fh;s+=4)order.push(s);for(let s=1;s<fh;s+=2)order.push(s);
   for(let i=0;i<fh;i++)rows[order[i]]=idx.slice(i*fw,(i+1)*fw)}
  else for(let i=0;i<fh;i++)rows[i]=idx.slice(i*fw,(i+1)*fw);
  let snap=null;if(gce.disp===3)snap=canvas.slice();
  for(let r=0;r<fh;r++)for(let c=0;c<fw;c++){const ix=rows[r][c];if(ix===gce.trans)continue;
   const p=((y+r)*w+(x+c))*4;canvas[p]=pal[ix*3];canvas[p+1]=pal[ix*3+1];canvas[p+2]=pal[ix*3+2];canvas[p+3]=255}
  frames.push(Array.from(canvas));delays.push(gce.delay*10);disps.push(gce.disp);
  if(gce.disp===2){const ti=gce.trans>=0?gce.trans:bg;const pr=pal&&ti*3+2<pal.length?pal[ti*3]:0,pg=pal&&ti*3+2<pal.length?pal[ti*3+1]:0,pb=pal&&ti*3+2<pal.length?pal[ti*3+2]:0,pa=gce.trans>=0?0:255;
   for(let r=0;r<fh;r++)for(let c=0;c<fw;c++){const p=((y+r)*w+(x+c))*4;canvas[p]=pr;canvas[p+1]=pg;canvas[p+2]=pb;canvas[p+3]=pa}}
  else if(gce.disp===3&&snap)canvas.set(snap);
  gce={delay:0,disp:0,trans:-1}}
 if(!frames.length)throw new Error("No frames found in GIF");
 return{w,h,bg,loop,delays,disps,frames}}
function decodeSafe(buf){try{return decodeGif(buf)}catch(e){return{error:e.message}}}
window.__gf={decode:decodeSafe};
function human(n){if(n<1024)return n+" B";const u=["KB","MB","GB"];let i=-1;do{n/=1024;i++}while(n>=1024&&i<u.length-1);return(Math.round(n*100)/100)+" "+u[i]}
$("f").addEventListener("change",async()=>{const file=$("f").files[0];$("frames").innerHTML="";$("res").innerHTML="";
 if(!file)return;
 if(file.size>50*1024*1024){$("st").textContent="GIF must be at most 50 MB";return}
 const r=decodeSafe(await file.arrayBuffer());
 if(r.error){$("st").textContent=r.error;return}
 $("st").textContent="";
 const total=r.delays.reduce((a,b)=>a+b,0);
 const o={frames:r.frames.length,dims:r.w+" \u00d7 "+r.h,loop:r.loop===null?"Once":(r.loop===0?"Forever":r.loop+" times"),total:total+" ms"};
 $("res").innerHTML=OUT.map(([k,l])=>"<dt>"+l+"</dt><dd data-k=\""+k+"\">"+o[k]+"</dd>").join("");
 const wrap=$("frames");
 r.frames.forEach((px,i)=>{const cv=document.createElement("canvas");cv.width=r.w;cv.height=r.h;cv.style.maxWidth="96px";cv.style.imageRendering="pixelated";
  cv.getContext("2d").putImageData(new ImageData(new Uint8ClampedArray(px),r.w,r.h),0,0);
  const d=document.createElement("div");d.className="card";
  const a=document.createElement("a");a.download="frame-"+(i+1)+".png";a.href=cv.toDataURL("image/png");a.textContent="Download PNG";
  d.appendChild(cv);d.appendChild(document.createElement("br"));
  d.appendChild(document.createTextNode("Frame "+(i+1)+" \u00b7 "+r.delays[i]+" ms \u00b7 "));
  d.appendChild(a);wrap.appendChild(d)})});
})();"""
h=head("GIF Frames","Extract every frame from an animated GIF as PNG images, with per-frame delays.","media/gif-frames.html","GIF Frames")
open(ROOT+'/media/gif-frames.html','w').write(h.split('<main>')[0]+'<main>'+GF_BODY+'</main>\n<script>'+GF_SCRIPT+'</script></body></html>')
register([["media/gif-frames.html","GIF Frames","Media","Extract every frame from an animated GIF as PNG images, with per-frame delays."]])
# alias stub: jellykit slug gif-maker-media -> our gif-maker
stub='<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Redirecting to gif-maker</title><meta name="robots" content="noindex"><link rel="canonical" href="https://abhishekpushp07-debug.github.io/AItools/media/gif-maker.html"><meta http-equiv="refresh" content="0; url=../media/gif-maker.html"><script>location.replace("../media/gif-maker.html")</script></head><body><p>This tool lives at <a href="../media/gif-maker.html">media/gif-maker</a>.</p></body></html>\n'
open(ROOT+'/a/gif-maker-media.html','w').write(stub)
print("written")
