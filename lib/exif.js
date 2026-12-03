/* AItools shared EXIF helpers (additive). readOrientation(arrayBuffer) -> 1..8 (default 1). */
window.AITEXIF=(function(){
function readOrientation(buf){
 try{
  const v=new DataView(buf);
  if(v.byteLength<4||v.getUint16(0)!==0xFFD8)return 1; // not JPEG
  let off=2;
  while(off+4<=v.byteLength){
   if(v.getUint8(off)!==0xFF)return 1;
   const marker=v.getUint8(off+1);
   if(marker===0xD9||marker===0xDA)return 1; // EOI/SOS
   const len=v.getUint16(off+2);
   if(marker===0xE1&&len>=10){
    const s=off+4;
    if(v.getUint32(s)===0x45786966&&v.getUint16(s+4)===0){ // "Exif\0\0"
     const t=s+6;
     const le=v.getUint16(t)===0x4949;
     const u16=o=>le?v.getUint16(t+o,true):v.getUint16(t+o);
     const u32=o=>le?v.getUint32(t+o,true):v.getUint32(t+o);
     if(u16(2)!==0x2A)return 1;
     const ifd=u32(4);
     if(ifd+2>len-8)return 1;
     const n=u16(ifd);
     for(let i=0;i<n;i++){
      const e=ifd+2+i*12;
      if(e+12>v.byteLength-t)return 1;
      if(u16(e)===0x0112){const val=u16(e+8);return val>=1&&val<=8?val:1}
     }
     return 1;
    }
   }
   off+=2+len;
  }
  return 1;
 }catch(e){return 1}
}
/* 5-8 swap width/height */
function swapsAxes(o){return o>=5&&o<=8}
return {readOrientation,swapsAxes};
})();
