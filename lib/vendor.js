// Loads vendored libraries (same origin, cached by the browser) with a CDN fallback.
(function(){
const BASE=new URL('../vendor/',document.currentScript.src).href;
const PARTS={'pdf-lib.min.js':3,'pdf.min.mjs':2,'pdf.worker.min.mjs':6,'jszip.min.js':1,'svgo.browser.mjs':8,'unrar-glue.min.js':1,'unrar.wasm.b64':3};
const CDN={'pdf-lib.min.js':'https://cdn.jsdelivr.net/npm/pdf-lib@1.17.1/dist/pdf-lib.min.js','pdf.min.mjs':'https://cdn.jsdelivr.net/npm/pdfjs-dist@4.7.76/build/pdf.min.mjs','pdf.worker.min.mjs':'https://cdn.jsdelivr.net/npm/pdfjs-dist@4.7.76/build/pdf.worker.min.mjs','jszip.min.js':'https://cdn.jsdelivr.net/npm/jszip@3.10.1/dist/jszip.min.js','svgo.browser.mjs':'https://cdn.jsdelivr.net/npm/svgo@4.1.0/dist/svgo.browser.js'};
const cache={};
async function text(name){if(cache[name])return cache[name];
 cache[name]=(async()=>{try{const ps=await Promise.all(Array.from({length:PARTS[name]},(_,i)=>fetch(BASE+name+'.p'+i).then(r=>{if(!r.ok)throw new Error('part '+i);return r.text()})));return ps.map((t,i)=>i<ps.length-1&&t.endsWith('\n')?t.slice(0,-1):t).join('')}
  catch(e){const r=await fetch(CDN[name]);if(!r.ok)throw new Error('Cannot load '+name);return r.text()}})();return cache[name]}
const blobUrl=async(name)=>URL.createObjectURL(new Blob([await text(name)],{type:'text/javascript'}));
window.AITV={
 async pdfLib(){if(window.PDFLib)return window.PDFLib;const t=await text('pdf-lib.min.js');const s=document.createElement('script');s.textContent=t;document.head.append(s);return window.PDFLib},
 async jszip(){if(window.JSZip)return window.JSZip;const t=await text('jszip.min.js');const s=document.createElement('script');s.textContent=t;document.head.append(s);return window.JSZip},
 async pdfjs(){if(window.__pdfjs)return window.__pdfjs;const m=await import(await blobUrl('pdf.min.mjs'));m.GlobalWorkerOptions.workerSrc=await blobUrl('pdf.worker.min.mjs');window.__pdfjs=m;return m},
 async svgo(){if(window.__svgo)return window.__svgo;const m=await import(await blobUrl('svgo.browser.mjs'));window.__svgo=m;return m},
 async unrar(){if(window.__unrarApi)return window.__unrarApi;
  const glue=await text('unrar-glue.min.js');const s=document.createElement('script');s.textContent=glue;document.head.append(s);
  const b64=await text('unrar.wasm.b64');const raw=atob(b64);const bin=new Uint8Array(raw.length);for(let i=0;i<raw.length;i++)bin[i]=raw.charCodeAt(i);
  window.__unrarApi={createExtractorFromData:o=>window.__unrarCreate({...o,wasmBinary:bin})};return window.__unrarApi}
};
})();
