/* AItools shared EXIF/metadata helpers (additive).
   readOrientation(arrayBuffer) -> 1..8 (default 1)
   swapsAxes(o) -> bool
   readAll(arrayBuffer) -> structured metadata report (JPEG EXIF/XMP/IPTC/ICC, PNG text/eXIf/iCCP/tIME/pHYs, WebP EXIF/XMP/ICCP, GIF comments)
   readAll uses window.pako (pako_inflate.min.js) for deflated PNG chunks when present. */
window.AITEXIF=(function(){
const TD=new TextDecoder('utf-8'),TL=new TextDecoder('latin1');
function readOrientation(buf){
 try{
  const v=new DataView(buf);
  if(v.byteLength<4||v.getUint16(0)!==0xFFD8)return 1;
  let off=2;
  while(off+4<=v.byteLength){
   if(v.getUint8(off)!==0xFF)return 1;
   const marker=v.getUint8(off+1);
   if(marker===0xD9||marker===0xDA)return 1;
   const len=v.getUint16(off+2);
   if(marker===0xE1&&len>=10){
    const s=off+4;
    if(v.getUint32(s)===0x45786966&&v.getUint16(s+4)===0){
     const t=s+6;const le=v.getUint16(t)===0x4949;
     const u16=o=>le?v.getUint16(t+o,true):v.getUint16(t+o);
     const u32=o=>le?v.getUint32(t+o,true):v.getUint32(t+o);
     if(u16(2)!==0x2A)return 1;
     const ifd=u32(4);const n=u16(ifd);
     for(let i=0;i<n;i++){const e=ifd+2+i*12;
      if(e+12>v.byteLength-t)return 1;
      if(u16(e)===0x0112){const val=u16(e+8);return val>=1&&val<=8?val:1}}
     return 1;
    }
   }
   off+=2+len;
  }
  return 1;
 }catch(e){return 1}
}
function swapsAxes(o){return o>=5&&o<=8}
/* ---- full reader ---- */
const TAGS0={0x010E:'Image description',0x010F:'Make',0x0110:'Model',0x0112:'Orientation',0x011A:'X resolution',0x011B:'Y resolution',0x0128:'Resolution unit',0x0131:'Software',0x0132:'Date modified',0x013B:'Artist',0x0213:'Y Cb Cr positioning',0x8298:'Copyright'};
const TAGSX={0x829A:'Exposure time',0x829D:'F-number',0x8822:'Exposure program',0x8827:'ISO speed',0x9000:'EXIF version',0x9003:'Taken on',0x9004:'Digitized on',0x9201:'Shutter speed',0x9202:'Aperture',0x9204:'Exposure bias',0x9207:'Metering mode',0x9209:'Flash',0x920A:'Focal length',0xA001:'Color space',0xA002:'Image width',0xA003:'Image height',0xA402:'Exposure mode',0xA403:'White balance',0xA405:'Focal length (35mm eq.)',0xA406:'Scene type'};
const TAGSG={0:'GPS version',1:'Latitude ref',2:'Latitude',3:'Longitude ref',4:'Longitude',5:'Altitude ref',6:'Altitude',7:'GPS time',12:'Speed ref',13:'Speed',16:'Direction ref',17:'Direction',29:'GPS date'};
const WORDS={Orientation:{1:'1 (normal)',2:'2 (flipped horizontal)',3:'3 (rotated 180)',4:'4 (flipped vertical)',5:'5 (transposed)',6:'6 (rotated 90 CW)',7:'7 (transversed)',8:'8 (rotated 270 CW)'},'Resolution unit':{1:'none',2:'inches',3:'cm'},'Color space':{1:'sRGB',0xFFFF:'uncalibrated'},'Metering mode':{0:'unknown',1:'average',2:'center-weighted',3:'spot',4:'multi-spot',5:'pattern',6:'partial',255:'other'},'Exposure program':{0:'not defined',1:'manual',2:'auto',3:'aperture priority',4:'shutter priority',5:'creative',6:'action',7:'portrait',8:'landscape'},'Exposure mode':{0:'auto',1:'manual',2:'auto bracket'},'White balance':{0:'auto',1:'manual'},'Scene type':{0:'standard',1:'landscape',2:'portrait',3:'night'},'Flash':{0:'did not fire',1:'fired',9:'fired, auto',16:'off, did not fire'},'Y Cb Cr positioning':{1:'centered',2:'co-sited'}};
const TSIZE=[0,1,1,2,4,8,1,1,2,4,8,4,8];
function parseTIFF(u8,t0){
 const v=new DataView(u8.buffer,u8.byteOffset,u8.byteLength);
 const le=v.getUint16(t0)===0x4949;
 const u16=o=>le?v.getUint16(t0+o,true):v.getUint16(t0+o);
 const u32=o=>le?v.getUint32(t0+o,true):v.getUint32(t0+o);
 if(u16(2)!==0x2A)return null;
 function val(typ,cnt,vo){
  const sz=(TSIZE[typ]||1)*cnt;
  const base=sz<=4?vo+ (le?0:4-sz)*0 : u32(vo); // inline values start at the value field
  const ro=sz<=4?vo:u32(vo);
  if(ro<0||ro+sz>u8.byteLength-t0&&sz>4)return {raw:true,text:'(offset out of range)'};
  const A=o=>le?v.getUint16(t0+ro+o,true):v.getUint16(t0+ro+o);
  const L=o=>le?v.getUint32(t0+ro+o,true):v.getUint32(t0+ro+o);
  if(typ===2)return TL.decode(u8.subarray(t0+ro,t0+ro+cnt)).replace(/\0+$/,'');
  if(typ===3)return cnt===1?A(0):Array.from({length:cnt},(_,i)=>A(i*2));
  if(typ===4)return cnt===1?L(0):Array.from({length:cnt},(_,i)=>L(i*4));
  if(typ===5){const r=Array.from({length:cnt},(_,i)=>[L(i*8),L(i*8+4)]);return cnt===1?r[0]:r}
  if(typ===10){const r=Array.from({length:cnt},(_,i)=>{const n=le?v.getInt32(t0+ro+i*8,true):v.getInt32(t0+ro+i*8);const d=le?v.getInt32(t0+ro+i*8+4,true):v.getInt32(t0+ro+i*8+4);return[n,d]});return cnt===1?r[0]:r}
  if(typ===1||typ===7)return u8.slice(t0+ro,t0+ro+Math.min(cnt,64));
  return '(type '+typ+')'}
 function fmt(name,val){
  if(typeof val==='string')return val;
  if(Array.isArray(val)&&typeof val[0]==='number'&&typeof val[1]==='number'){
   const[n,d]=val;if(d===0)return String(n);
   if(name==='Exposure time')return n<d?n+'/'+d+' s':(n/d)+' s';
   if(name==='F-number')return 'f/'+Math.round(n/d*10)/10;
   if(name==='Focal length'||name==='Focal length (35mm eq.)')return Math.round(n/d*10)/10+' mm';
   if(name==='Aperture')return 'f/'+Math.round(Math.pow(1.4142135623730951,n/d)*10)/10;
   if(name==='Shutter speed'){const s=Math.pow(2,n/d);return s>=1?Math.round(s*10)/10+' s':'1/'+Math.round(1/s)+' s'}
   if(name==='Altitude')return Math.round(n/d*10)/10+' m';
   if(name==='Exposure bias')return (n/d)+' EV';
   return d===1?String(n):n+'/'+d}
  if(Array.isArray(val))return val.map(x=>Array.isArray(x)?x.join('/'):x).join(', ');
  if(val instanceof Uint8Array)return val.length===64&&false?'':val.length+' bytes';
  if(WORDS[name]&&WORDS[name][val]!==undefined)return WORDS[name][val];
  return String(val)}
 function readIFD(off,table){
  if(off<=0||off+2>u8.byteLength-t0)return [];
  const n=u16(off);const rows=[];
  for(let i=0;i<n;i++){const e=off+2+i*12;
   if(e+12>u8.byteLength-t0)break;
   const tag=u16(e),typ=u16(e+2),cnt=u32(e+4);
   if(!TSIZE[typ])continue;
   const name=table[tag];
   if(!name)continue;
   const value=val(typ,cnt,e+8);
   rows.push([name,fmt(name,value)])}
  return rows}
 const ifd0Off=u32(4);
 const out={ifd0:readIFD(ifd0Off,TAGS0),exif:[],gps:[],gpsDec:null};
 let exifOff=0,gpsOff=0;
 {const n=u16(ifd0Off);
  for(let i=0;i<n;i++){const e=ifd0Off+2+i*12;
   if(e+12>u8.byteLength-t0)break;
   const tag=u16(e);
   if(tag===0x8769)exifOff=u32(e+8);
   if(tag===0x8825)gpsOff=u32(e+8)}}
 if(exifOff)out.exif=readIFD(exifOff,TAGSX);
 if(gpsOff){out.gps=readIFD(gpsOff,TAGSG);
  let lat,latR,lon,lonR;
  const n=u16(gpsOff);
  for(let i=0;i<n;i++){const e=gpsOff+2+i*12;
   if(e+12>u8.byteLength-t0)break;
   const tag=u16(e);
   if(tag===1)latR=val(2,cnt_(e),e+8);
   if(tag===3)lonR=val(2,cnt_(e),e+8);
   if(tag===2)lat=val(5,3,e+8);
   if(tag===4)lon=val(5,3,e+8)}
  function cnt_(e){return u32(e+4)}
  if(lat&&lon&&latR&&lonR){
   const d=c=>c[0][0]/c[0][1]+c[1][0]/c[1][1]/60+c[2][0]/c[2][1]/3600;
   out.gpsDec={lat:(latR==='S'?-1:1)*d(lat),lon:(lonR==='W'?-1:1)*d(lon)}}
 }
 return out}
function readAll(buf){
 const u8=new Uint8Array(buf);
 const out={format:null,groups:{},gps:null,xmp:null,iccBytes:0,hasExif:false,notes:[]};
 const put=(g,k,v)=>{(out.groups[g]=out.groups[g]||[]).push([k,v])};
 if(u8.length>3&&u8[0]===0xFF&&u8[1]===0xD8){out.format='JPEG';
  let off=2;
  while(off+4<=u8.length){
   if(u8[off]!==0xFF)break;
   const m=u8[off+1];if(m===0xD9||m===0xDA)break;
   const len=(u8[off+2]<<8)|u8[off+3];const s=off+4;
   if(m===0xE1&&len>10){
    if(u8[s]===0x45&&u8[s+1]===0x78&&u8[s+2]===0x69&&u8[s+3]===0x66){ // Exif
     const t=parseTIFF(u8,s+6);
     if(t){out.hasExif=true;
      t.ifd0.forEach(r=>put('Camera (EXIF)',r[0],r[1]));
      t.exif.forEach(r=>put('Photo settings (EXIF)',r[0],r[1]));
      t.gps.forEach(r=>put('GPS',r[0],r[1]));
      if(t.gpsDec){out.gps=t.gpsDec;
       put('GPS','Coordinates',Math.abs(t.gpsDec.lat).toFixed(5)+'\u00B0 '+(t.gpsDec.lat<0?'S':'N')+', '+Math.abs(t.gpsDec.lon).toFixed(5)+'\u00B0 '+(t.gpsDec.lon<0?'W':'E'))}}}
    else{const head=TL.decode(u8.subarray(s,Math.min(s+29,u8.length)));
     if(head.indexOf('http://ns.adobe.com/xap/1.0/')===0){out.xmp=TD.decode(u8.subarray(s+29,off+2+len))}}}
   if(m===0xE2&&len>16){const h=TL.decode(u8.subarray(s,s+12));
    if(h.indexOf('ICC_PROFILE')===0){out.iccBytes+=(len-2-14)}}
   if(m===0xED){const h=TL.decode(u8.subarray(s,s+14));
    if(h.indexOf('Photoshop 3.0')===0){let p=s+14;
     while(p+12<=off+2+len){
      if(TL.decode(u8.subarray(p,p+4))!=='8BIM')break;
      const rid=(u8[p+4]<<8)|u8[p+5];let nm=u8[p+6];let q=p+7+nm;if((1+nm)%2)q++;
      const dlen=(u8[q]<<24)|(u8[q+1]<<16)|(u8[q+2]<<8)|u8[q+3];const d0=q+4;
      if(rid===0x0404){let r=d0;const IPTCN={5:'Object name',25:'Keywords',55:'Date created',80:'Byline',85:'Byline title',90:'City',95:'State',101:'Country',105:'Headline',120:'Caption',122:'Writer'};
       while(r+5<=d0+dlen){
        if(u8[r]!==0x1C)break;
        const ds=u8[r+2],dl=(u8[r+3]<<8)|u8[r+4];
        const name=IPTCN[ds]||('IPTC 2:'+ds);
        const txt=TD.decode(u8.subarray(r+5,r+5+dl));
        if(ds===25){const ex=out.groups['IPTC']&&out.groups['IPTC'].find(x=>x[0]==='Keywords');
         if(ex)ex[1]=ex[1]+', '+txt;else put('IPTC','Keywords',txt)}
        else put('IPTC',name,txt);
        r+=5+dl}}
      p=d0+dlen+(dlen%2)}}}
   off+=2+len}
  return out}
 if(u8.length>8&&u8[0]===0x89&&u8[1]===0x50){out.format='PNG';
  let off=8;
  while(off+12<=u8.length){
   const v=new DataView(buf,off,8);const len=v.getUint32(0);
   const type=TL.decode(u8.subarray(off+4,off+8));const d0=off+8;
   if(type==='tEXt'){const z=u8.indexOf(0,d0);if(z>d0)put('Text',TL.decode(u8.subarray(d0,z)),TL.decode(u8.subarray(z+1,d0+len)))}
   else if(type==='zTXt'){const z=u8.indexOf(0,d0);
    if(z>d0&&window.pako){try{put('Text',TL.decode(u8.subarray(d0,z)),TL.decode(window.pako.inflate(u8.subarray(z+2,d0+len))))}catch(e){put('Text',TL.decode(u8.subarray(d0,z)),'(compressed, could not inflate)')}}}
   else if(type==='iTXt'){let p=d0;const z=u8.indexOf(0,p);const key=TL.decode(u8.subarray(p,z));const cf=u8[z+1];
    p=z+3;const z2=u8.indexOf(0,p);p=z2+1;const z3=u8.indexOf(0,p);p=z3+1;
    let txt='';
    try{txt=cf&&window.pako?TD.decode(window.pako.inflate(u8.subarray(p,d0+len))):TD.decode(u8.subarray(p,d0+len))}catch(e){txt='(could not decode)'}
    put('Text',key,txt)}
   else if(type==='eXIf'){const t=parseTIFF(u8,d0);
    if(t){out.hasExif=true;t.ifd0.forEach(r=>put('Camera (EXIF)',r[0],r[1]));t.exif.forEach(r=>put('Photo settings (EXIF)',r[0],r[1]));t.gps.forEach(r=>put('GPS',r[0],r[1]));
     if(t.gpsDec){out.gps=t.gpsDec;put('GPS','Coordinates',Math.abs(t.gpsDec.lat).toFixed(5)+'\u00B0 '+(t.gpsDec.lat<0?'S':'N')+', '+Math.abs(t.gpsDec.lon).toFixed(5)+'\u00B0 '+(t.gpsDec.lon<0?'W':'E'))}}}
   else if(type==='iCCP'){const z=u8.indexOf(0,d0);
    if(z>d0&&window.pako){try{out.iccBytes+=window.pako.inflate(u8.subarray(z+2,d0+len)).length}catch(e){}}
    put('ICC profile','Name',z>d0?TL.decode(u8.subarray(d0,z)):'(unnamed)')}
   else if(type==='tIME'){put('Text','Last modified',u8[d0+2]+'-'+String(u8[d0+3]).padStart(2,'0')+'-'+String(u8[d0+4]).padStart(2,'0')+' '+u8[d0+5]+':'+String(u8[d0+6]).padStart(2,'0')+':'+String(u8[d0+7]).padStart(2,'0')+' UTC')}
   else if(type==='pHYs'){const vv=new DataView(buf,d0,9);const ux=vv.getUint32(0),uy=vv.getUint32(4),un=u8[d0+8];
    put('File','Pixel density',ux+' x '+uy+(un===1?' px/m':' units'))}
   off+=12+len}
  return out}
 if(u8.length>12&&TL.decode(u8.subarray(0,4))==='RIFF'&&TL.decode(u8.subarray(8,12))==='WEBP'){out.format='WebP';
  let off=12;
  while(off+8<=u8.length){
   const type=TL.decode(u8.subarray(off,off+4));const len=new DataView(buf,off+4,4).getUint32(0,true);const d0=off+8;
   if(type==='EXIF'){const t=parseTIFF(u8,d0);
    if(t){out.hasExif=true;t.ifd0.forEach(r=>put('Camera (EXIF)',r[0],r[1]));t.exif.forEach(r=>put('Photo settings (EXIF)',r[0],r[1]));t.gps.forEach(r=>put('GPS',r[0],r[1]));
     if(t.gpsDec){out.gps=t.gpsDec;put('GPS','Coordinates',Math.abs(t.gpsDec.lat).toFixed(5)+'\u00B0 '+(t.gpsDec.lat<0?'S':'N')+', '+Math.abs(t.gpsDec.lon).toFixed(5)+'\u00B0 '+(t.gpsDec.lon<0?'W':'E'))}}}
   else if(type==='XMP ')out.xmp=TD.decode(u8.subarray(d0,d0+len));
   else if(type==='ICCP')out.iccBytes+=len;
   off+=8+len+(len%2)}
  return out}
 if(u8.length>6&&(TL.decode(u8.subarray(0,3))==='GIF')){out.format='GIF';
  const comments=[];let off=13;const w=u8[10]|(u8[11]<<8);const gct=u8[10]&0x80?3*(2**((u8[10]&7)+1)):0;
  off=13+gct;
  while(off<u8.length){
   if(u8[off]===0x21&&u8[off+1]===0xFE){let p=off+2,txt='';
    while(p<u8.length&&u8[p]){txt+=TD.decode(u8.subarray(p+1,p+1+u8[p]));p+=1+u8[p]}
    if(txt)comments.push(txt);off=p+1}
   else if(u8[off]===0x2C||u8[off]===0x21)break;else off++}
  comments.forEach((c,i)=>put('Text','Comment'+(comments.length>1?' '+(i+1):''),c));
  if(!comments.length)out.notes.push('GIF stores no standard EXIF/XMP metadata.');
  return out}
 if(u8.length>2&&u8[0]===0x42&&u8[1]===0x4D){out.format='BMP';out.notes.push('BMP stores no standard metadata.');
  return out}
 return out}
return {readOrientation,swapsAxes,readAll};
})();
/* Lossless metadata stripping (appended API; original exports unchanged). */
window.AITEXIF.strip=(function(){
const TL=new TextDecoder('latin1');
function buildTIFF(u8,t0,dropGPS){
 const v=new DataView(u8.buffer,u8.byteOffset,u8.byteLength);
 const le=v.getUint16(t0)===0x4949;
 const u16=o=>le?v.getUint16(t0+o,true):v.getUint16(t0+o);
 const u32=o=>le?v.getUint32(t0+o,true):v.getUint32(t0+o);
 const TS=[0,1,1,2,4,8,1,1,2,4,8,4,8];
 const pieces=[];let cursor=8;
 function planIFD(off,depth){
  const n=u16(off);const ents=[];
  for(let i=0;i<n;i++){const e=off+2+i*12;
   if(e+12>u8.byteLength-t0)break;
   const tag=u16(e),typ=u16(e+2),cnt=u32(e+4);
   if(dropGPS&&depth===0&&tag===0x8825)continue;
   if(!TS[typ])continue;
   const sz=TS[typ]*cnt;
   if((tag===0x8769||tag===0x8825||tag===0xA005)&&typ===4&&cnt===1&&depth<3)ents.push({tag,typ,cnt,sub:u32(e+8)});
   else if(sz<=4)ents.push({tag,typ,cnt,inline:u8.slice(t0+e+8,t0+e+8+4)});
   else ents.push({tag,typ,cnt,data:u8.slice(t0+u32(e+8),t0+u32(e+8)+sz)})}
  const head=new Uint8Array(2+12*ents.length+4);
  pieces.push({pos:cursor,bytes:head});cursor+=head.length;
  const dv=new DataView(head.buffer);
  dv.setUint16(0,ents.length,le);
  ents.forEach((en,i)=>{const b=2+i*12;
   dv.setUint16(b,en.tag,le);dv.setUint16(b+2,en.typ,le);dv.setUint32(b+4,en.cnt,le);
   if(en.inline)head.set(en.inline,b+8);
   else{dv.setUint32(b+8,cursor,le);
    if(en.sub!==undefined)planIFD(en.sub,depth+1);
    else{pieces.push({pos:cursor,bytes:en.data});cursor+=en.data.length;
     if(en.data.length%2){pieces.push({pos:cursor,bytes:new Uint8Array(1)});cursor+=1}}}});
  dv.setUint32(2+12*ents.length,0,le)}
 planIFD(u32(4),0);
 const res=new Uint8Array(cursor);
 const hd=new DataView(res.buffer);
 res[0]=le?0x49:0x4D;res[1]=le?0x49:0x4D;
 hd.setUint16(2,0x2A,le);hd.setUint32(4,8,le);
 for(const pc of pieces)res.set(pc.bytes,pc.pos);
 return res}
function strip(buf,sel){
 const u8=new Uint8Array(buf);
 if(u8[0]===0xFF&&u8[1]===0xD8){ /* JPEG */
  const parts=[u8.slice(0,2)];let off=2;
  while(off+4<=u8.length){
   if(u8[off]!==0xFF){parts.push(u8.slice(off));break}
   const m=u8[off+1];
   if(m===0xD9||m===0xDA){parts.push(u8.slice(off));break}
   const len=(u8[off+2]<<8)|u8[off+3];const s=off+4;const seg=u8.slice(off,off+2+len);
   let keep=true;
   if(m===0xE1){
    if(u8[s]===0x45&&u8[s+1]===0x78){
     if(sel.exif)keep=false;
     else if(sel.gps){const nt=buildTIFF(u8,s+6,true);
      const app=new Uint8Array(6+nt.length);app.set([0x45,0x78,0x69,0x66,0,0],0);app.set(nt,6);
      const hdr=new Uint8Array(4);hdr[0]=0xFF;hdr[1]=0xE1;const L=app.length+2;hdr[2]=L>>8;hdr[3]=L&255;
      parts.push(hdr,app);keep=false}}
    else if(sel.xmp&&TL.decode(u8.subarray(s,s+28)).indexOf('http://ns.adobe.com/xap/1.0/')===0)keep=false}
   else if(m===0xED&&sel.iptc&&TL.decode(u8.subarray(s,s+13)).indexOf('Photoshop 3.0')===0)keep=false;
   else if(m===0xE2&&sel.icc&&TL.decode(u8.subarray(s,s+12)).indexOf('ICC_PROFILE')===0)keep=false;
   else if(m===0xFE&&sel.exif)keep=false;
   if(keep)parts.push(seg);
   off+=2+len}
  let total=0;for(const p of parts)total+=p.length;
  const res=new Uint8Array(total);let p=0;for(const x of parts){res.set(x,p);p+=x.length}
  return res}
 if(u8[0]===0x89&&u8[1]===0x50){ /* PNG */
  const parts=[u8.slice(0,8)];let off=8;
  const drop={tEXt:'text',zTXt:'text',iTXt:'text',tIME:'text',eXIf:'exif',iCCP:'icc'};
  while(off+12<=u8.length){
   const len=new DataView(buf,off,4).getUint32(0);
   const type=TL.decode(u8.subarray(off+4,off+8));
   const cat=drop[type];
   if(!(cat&&sel[cat]))parts.push(u8.slice(off,off+12+len));
   off+=12+len}
  let total=0;for(const p of parts)total+=p.length;
  const res=new Uint8Array(total);let p=0;for(const x of parts){res.set(x,p);p+=x.length}
  return res}
 if(TL.decode(u8.subarray(0,4))==='RIFF'&&TL.decode(u8.subarray(8,12))==='WEBP'){ /* WebP */
  const parts=[];let off=12;
  while(off+8<=u8.length){
   const type=TL.decode(u8.subarray(off,off+4));const len=new DataView(buf,off+4,4).getUint32(0,true);
   const pad=len%2;const cat={EXIF:'exif','XMP ':'xmp',ICCP:'icc'}[type];
   if(type==='VP8X'&&(sel.exif||sel.xmp||sel.icc)){
    const c=u8.slice(off,off+8+len+pad);
    if(sel.icc)c[8]&=~0x20;if(sel.exif)c[8]&=~0x08;if(sel.xmp)c[8]&=~0x04;
    parts.push(c)}
   else if(!(cat&&sel[cat]))parts.push(u8.slice(off,off+8+len+pad));
   off+=8+len+pad}
  let total=12;for(const p of parts)total+=p.length;
  const res=new Uint8Array(total);res.set(u8.subarray(0,12),0);
  new DataView(res.buffer).setUint32(4,total-8,true);
  let p=12;for(const x of parts){res.set(x,p);p+=x.length}
  return res}
 return u8.slice()}
return strip})();
