const vm=require('vm');
const cases=require('./dev64-jscode.json');
function f(a){if(typeof a==='string')return a;if(a===undefined)return 'undefined';if(typeof a==='function')return String(a);
 if(a!==null&&typeof a==='object'){try{const j=JSON.stringify(a);if(j!==undefined)return j}catch(e){}}return String(a)}
let CUR=null;process.on('unhandledRejection',er=>{if(CUR)CUR.push(['error','Unhandled rejection: '+(er&&er.message?er.message:f(er))])});
(async()=>{const out=[];
for(const code of cases){const L=[];CUR=L;const mk=lv=>(...a)=>L.push([lv,a.map(f).join(' ')]);
 const sb={console:{log:mk('log'),info:mk('log'),warn:mk('warn'),error:mk('error')},setTimeout};
 const ctx=vm.createContext(sb);
 try{vm.runInContext(code,ctx,{timeout:2000})}catch(e){L.push(['error',(e&&e.name?e.name+': '+e.message:String(e))])}
 await new Promise(r=>setTimeout(r,120));
 out.push({code,lines:L})}
require('fs').writeFileSync('/tmp/pw/dev64-jsout.json',JSON.stringify(out))})();
