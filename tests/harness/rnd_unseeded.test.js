const {chromium,firefox}=require('playwright-core');const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,c){n++;if(!c){f++;console.log('FAIL',m)}}
(async()=>{for(const [name,L] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']})],['firefox',()=>firefox.launch()]]){const b=await L();const pg=await b.newPage();
 const go=async(slug,v,k)=>{await pg.goto(BASE+'util/'+slug+'.html');await pg.waitForFunction('window.__calc');return pg.evaluate(([k,v])=>window.__calc.compute(k,v),[k,v])};
 // number: chi-square-ish uniformity over 1..6, 6000 draws
 let r=await go('random-number',{min:'1',max:'6',count:'1000',dec:'0',unique:'no',seed:''},'num');let cnt={};r.result.split('\n').forEach(x=>cnt[x]=(cnt[x]||0)+1);ck('num range',Object.keys(cnt).every(k=>+k>=1&&+k<=6)&&r.count===1000);const e=1000/6;const chi=[1,2,3,4,5,6].reduce((s,k)=>s+((cnt[k]||0)-e)**2/e,0);ck('num uniform chi '+chi.toFixed(1),chi<20.5);
 let a=await go('random-number',{min:'1',max:'1000000',count:'5',dec:'0',unique:'no',seed:''},'num'),c=await pg.evaluate(v=>window.__calc.compute('num',v),{min:'1',max:'1000000',count:'5',dec:'0',unique:'no',seed:''});ck('unseeded differs',a.result!==c.result);
 r=await go('random-number',{min:'1',max:'20',count:'20',dec:'0',unique:'yes',seed:''},'num');ck('unique perm',[...new Set(r.result.split('\n'))].length===20);
 r=await go('random-string-generator',{len:'30',count:'20',set:'hex',seed:''},'str');ck('hex strings',r.result.split('\n').every(s=>/^[0-9a-f]{30}$/.test(s)));
 r=await go('random-color-generator',{count:'30',fmt:'hex',seed:''},'color');ck('colors',r.result.split('\n').every(s=>/^#[0-9a-f]{6}$/.test(s)));
 r=await go('dice-roller',{expr:'50d6',seed:''},'dice');const rl=r.rolls.split(', ').map(Number);ck('dice',rl.length===50&&rl.every(x=>x>=1&&x<=6)&&rl.reduce((s,x)=>s+x,0)===r.sum);
 r=await go('random-picker',{items:'a\nb\nc\nd',count:'4',unique:'yes',seed:''},'pick');ck('picker perm',r.result.split('\n').sort().join('')==='abcd');
 await b.close();console.log(name,'done')}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
