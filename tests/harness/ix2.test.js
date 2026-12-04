const {chromium,firefox}=require('playwright-core');const D=require('./ixr.json');const TJ=require('./tools.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';
let f=0,c=0;function ck(n,a,b){c++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<12)console.log('FAIL',n,JSON.stringify(a).slice(0,200),JSON.stringify(b).slice(0,200))}}
function lum(rgb){const m=rgb.match(/[\d.]+/g).map(Number).slice(0,3).map(v=>{v/=255;return v<=0.03928?v/12.92:Math.pow((v+0.055)/1.055,2.4)});return .2126*m[0]+.7152*m[1]+.0722*m[2]}
function contrast(a,b){const x=lum(a),y=lum(b);return(Math.max(x,y)+.05)/(Math.min(x,y)+.05)}
(async()=>{for(const [name,L,o] of [['chrome-desktop',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['chrome-mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:390,height:800},hasTouch:true}],['firefox',()=>firefox.launch(),{}]]){
 const f0=f,c0=c;const b=await L();const ctx=await b.newContext(o);const pg=await ctx.newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto(BASE);await pg.waitForFunction('window.__ix');
 // ranking vs python oracle (function and DOM)
 const r=await pg.evaluate(qs=>qs.map(q=>window.__ix.rank(q)),D.qs);D.qs.forEach((q,i)=>ck('rank "'+q+'"',r[i],D.exp[q]));
 const mod=name==='firefox'?'Control':'Control';
 for(const q of ['pdf','json','color','zzzz','url encode']){await pg.keyboard.press(mod+'+k');ck('palette opens',await pg.evaluate(()=>document.getElementById('pal').classList.contains('on')),true);
  await pg.fill('#pali',q);const ids=await pg.evaluate(()=>[...document.querySelectorAll('#pall li[data-i]')].map(li=>li.querySelector('span').textContent));
  ck('dom list '+q,ids,D.exp[q].map(id=>TJ.find(t=>t.id===id).name));ck('dom count '+q,ids.length,D.exp[q].length);await pg.keyboard.press('Escape');ck('palette closes',await pg.evaluate(()=>document.getElementById('pal').classList.contains('on')),false)}
 await pg.keyboard.press('Meta+k');ck('meta+k opens',await pg.evaluate(()=>document.getElementById('pal').classList.contains('on')),true);await pg.keyboard.press('Escape');
 // palette keyboard + navigation
 await pg.keyboard.press('Control+k');await pg.fill('#pali','number base');await pg.keyboard.press('Enter');await pg.waitForURL(/base-converter/);ck('palette navigates',pg.url().endsWith('util/base-converter.html'),true);
 await pg.goto(BASE);await pg.waitForFunction('window.__ix');
 ck('recent saved after nav',await pg.evaluate(()=>window.__ix.getRecent()),['util/base-converter.html']);
 // favorites toggle & persistence
 const first=await pg.evaluate(()=>document.querySelector('#grid .card').dataset.id);
 await pg.click('#grid .card .fav');ck('fav added',await pg.evaluate(()=>window.__ix.getFav()),[first]);
 ck('still on index (no navigation)',pg.url(),BASE);
 await pg.reload();await pg.waitForFunction('window.__ix');ck('fav persisted',await pg.evaluate(()=>window.__ix.getFav()),[first]);
 ck('chip rendered',await pg.locator('#sc .chips >> text=Favorites').count(),1);
 ck('star on',await pg.locator('#grid .card .fav.on').count(),1);
 await pg.locator('#grid .card .fav').first().focus();await pg.keyboard.press('Enter');ck('fav removed by keyboard',await pg.evaluate(()=>window.__ix.getFav()),[]);
 // recents: dedupe, order, cap 8
 const ids=await pg.evaluate(()=>tools.filter(t=>t.href).slice(0,12).map(t=>t.id));
 await pg.evaluate(ids=>{localStorage.setItem('aitools.recent',JSON.stringify([]))},ids);
 await pg.reload();await pg.waitForFunction('window.__ix');
 for(const id of ids.slice(0,10)){await pg.evaluate(id=>{const a=document.querySelector('#grid .card[data-id="'+id+'"]');if(a){a.addEventListener('click',e=>e.preventDefault(),{once:true});a.click()}},id)}
 await pg.evaluate(id=>{const a=document.querySelector('#grid .card[data-id="'+id+'"]');if(a){a.addEventListener('click',e=>e.preventDefault(),{once:true});a.click()}},ids[3]);
 const rc=await pg.evaluate(()=>window.__ix.getRecent());
 const expect=[];[...ids.slice(0,10),ids[3]].forEach(id=>{const i=expect.indexOf(id);if(i>=0)expect.splice(i,1);expect.unshift(id)});
 ck('recent order dedupe cap',rc,expect.slice(0,8));
 // theme
 const dark=await pg.evaluate(()=>[getComputedStyle(document.body).color,getComputedStyle(document.body).backgroundColor,getComputedStyle(document.querySelector('.card')).backgroundColor,getComputedStyle(document.querySelector('.card small')).color]);
 await pg.click('#themebtn');ck('theme attr',await pg.evaluate(()=>document.documentElement.dataset.theme),'light');
 const lt=await pg.evaluate(()=>[getComputedStyle(document.body).color,getComputedStyle(document.body).backgroundColor,getComputedStyle(document.querySelector('.card')).backgroundColor,getComputedStyle(document.querySelector('.card small')).color,getComputedStyle(document.querySelector('input.q')).backgroundColor,getComputedStyle(document.querySelector('input.q')).color]);
 ck('light body contrast >=7',contrast(lt[0],lt[1])>=7,true);ck('light card text contrast >=4.5',contrast(lt[3],lt[2])>=4.5,true);ck('light input contrast >=7',contrast(lt[5],lt[4])>=7,true);
 ck('dark card text contrast >=4.5',contrast(dark[3],dark[2])>=4.5,true);
 await pg.reload();ck('theme persisted',await pg.evaluate(()=>document.documentElement.dataset.theme),'light');
 await pg.click('#themebtn');ck('back to dark',await pg.evaluate(()=>document.documentElement.dataset.theme),'dark');
 // search and category still work, counts intact
 await pg.fill('#q','pdf');ck('search count',/ of \d+ tools/.test(await pg.innerText('#count')),true);
 ck('stars on each card',await pg.locator('#grid .card').count(),await pg.locator('#grid .card .fav').count());
 await pg.fill('#q','');
 // inline tool still opens and back works
 await pg.evaluate(()=>open('clean'));ck('inline tool opens',await pg.locator('#tool').isVisible(),true);await pg.click('#back');ck('back restores grid',await pg.locator('#grid').isVisible(),true);
 ck('no errors',errs.length,0);ck('no hscroll',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);
 console.log(name,'checks',c-c0,'fails',f-f0);await b.close()}
 console.log('TOTAL',c,'fails',f);process.exit(f?1:0)})();
