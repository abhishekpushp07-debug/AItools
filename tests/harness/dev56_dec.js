// GIF decoder: returns {w,h,loop,bg,delays,disp,frames:[rgba composited full-canvas]}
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
  if(next===(1<<width)+0&&width<12)width++}
 return out}
function decodeGif(buf){const b=buf instanceof Uint8Array?buf:new Uint8Array(buf);
 if(b.length<13||b[0]!==71||b[1]!==73||b[2]!==70)throw new Error("Not a GIF file");
 const w=b[6]|b[7]<<8,h=b[8]|b[9]<<8;if(!w||!h)throw new Error("Bad GIF dimensions");
 if(w>2000||h>2000)throw new Error("GIF must be at most 2000 x 2000");
 const packed=b[10],bg=b[11];let pos=13;
 let gct=null;if(packed&128){const n=3*(2<< (packed&7));gct=b.slice(pos,pos+n);pos+=n}
 let loop=null,gce={delay:0,disp:0,trans:-1};const frames=[];const delays=[],disps=[];
 const canvas=new Uint8Array(w*h*4); // composited, transparent black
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
  // deinterlace
  const rows=new Array(fh);const inter=fp&64;
  if(inter){const order=[];let r=0;
   for(let s=0;s<fh;s+=8)order.push(s);for(let s=4;s<fh;s+=8)order.push(s);
   for(let s=2;s<fh;s+=4)order.push(s);for(let s=1;s<fh;s+=2)order.push(s);
   for(let i=0;i<fh;i++)rows[order[i]]=idx.slice(i*fw,(i+1)*fw)}
  else for(let i=0;i<fh;i++)rows[i]=idx.slice(i*fw,(i+1)*fw);
  // disposal 3: snapshot before draw
  let snap=null;if(gce.disp===3)snap=canvas.slice();
  // dispose PREVIOUS frame before drawing this one (handled at end of previous iteration)
  for(let r=0;r<fh;r++)for(let c=0;c<fw;c++){const ix=rows[r][c];if(ix===gce.trans)continue;
   const p=((y+r)*w+(x+c))*4;canvas[p]=pal[ix*3];canvas[p+1]=pal[ix*3+1];canvas[p+2]=pal[ix*3+2];canvas[p+3]=255}
  frames.push(Array.from(canvas));delays.push(gce.delay*10);disps.push(gce.disp);
  // apply this frame's disposal for next frame
  if(gce.disp===2){const ti=gce.trans>=0?gce.trans:bg;const pr=pal&&ti*3+2<pal.length?pal[ti*3]:0,pg=pal&&ti*3+2<pal.length?pal[ti*3+1]:0,pb=pal&&ti*3+2<pal.length?pal[ti*3+2]:0,pa=gce.trans>=0?0:255;
   for(let r=0;r<fh;r++)for(let c=0;c<fw;c++){const p=((y+r)*w+(x+c))*4;canvas[p]=pr;canvas[p+1]=pg;canvas[p+2]=pb;canvas[p+3]=pa}}
  else if(gce.disp===3&&snap)canvas.set(snap);
  gce={delay:0,disp:0,trans:-1}}
 if(!frames.length)throw new Error("No frames found in GIF");
 return{w,h,bg,loop,delays,disps,frames}}
if(typeof module!=='undefined')module.exports={decodeGif,lzwDecode};
