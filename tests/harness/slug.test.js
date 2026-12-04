const {chromium,firefox}=require('playwright-core');const C=require('./slug-cases.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<12)console.log('FAIL',m,JSON.stringify(a).slice(0,200),JSON.stringify(b).slice(0,200))}}
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const b=await L();const pg=await (await b.newContext(o)).newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto(BASE+'text/slug-generator.html');await pg.waitForFunction('window.__slug');
 const r=await pg.evaluate(cs=>cs.map(c=>window.__slug.slug(c[0],c[1],c[2],c[3])),C);
 C.forEach((c,i)=>ck('slug '+JSON.stringify(c.slice(0,4)),r[i],c[4]));
 // UI: multi-line, options
 await pg.fill('#in','Hello, World!\nCaf\u00e9 au lait\n\nTh\u00e9 vert');await pg.selectOption('#sep','_');
 ck('ui multi',await pg.inputValue('#out'),'hello_world\ncafe_au_lait\n\nthe_vert');
 await pg.setChecked('#lc',false);await pg.fill('#max','7');ck('ui opts',await pg.inputValue('#out'),'Hello_W\nCafe_au\n\nThe_ver');
 await pg.fill('#max','');ck('ui blank max',await pg.inputValue('#out'),'Hello_World\nCafe_au_lait\n\nThe_vert');
 ck('no overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);ck('errors',errs,[]);
 console.log(name,'done');await b.close()}
 console.log('TOTAL',n,'FAIL',f);process.exit(f?1:0)})();
