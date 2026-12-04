const {chromium}=require('playwright-core');const fs=require('fs');
(async()=>{const b=await chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']});const pg=await b.newPage();
await pg.goto('http://127.0.0.1:8077/');await pg.waitForFunction('window.__ix&&window.I18N');
const T=await pg.evaluate(()=>tools.map(t=>({id:t.id,name:t.name,cat:t.cat,desc:t.desc,href:t.href})));
fs.writeFileSync('/tmp/pw/tools.json',JSON.stringify(T));
fs.writeFileSync('/tmp/pw/i18n.json',JSON.stringify(await pg.evaluate(()=>window.I18N)));
if(!fs.existsSync('/tmp/pw/ixr.json')){const qs=['pdf','json','color','url encode','image','text','calculator','convert','case','hash','base64','date','csv','zip','video','audio','qr','font','css','regex','zzzz','compress','word','random','password'];fs.writeFileSync('/tmp/pw/ixr.json',JSON.stringify({qs}))}
console.log(T.length);await b.close()})();
