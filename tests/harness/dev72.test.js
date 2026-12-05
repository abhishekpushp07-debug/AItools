const {chromium,firefox}=require('playwright-core');const fs=require('fs');const D=require('./dev72-cases.json');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';const LIVE=BASE.startsWith('https');const SRV=LIVE?'https://127.0.0.1:8100':'http://127.0.0.1:8099';let f=0,n=0;
function ck(m,a,b){n++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<12)console.log('FAIL',m,JSON.stringify(a).slice(0,200),JSON.stringify(b).slice(0,200))}}
const LOG='/tmp/pw/out/httplog.jsonl';
const lastLog=()=>fs.readFileSync(LOG,'utf8').split('\n').filter(Boolean).map(x=>JSON.parse(x));
(async()=>{for(const [name,L,o] of [['chrome',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--disable-features=BlockInsecurePrivateNetworkRequests,PrivateNetworkAccessSendPreflights,PrivateNetworkAccessRespectPreflightResults,LocalNetworkAccessChecks,LocalNetworkAccessChecksWebSockets']}),{}],['mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox','--disable-features=BlockInsecurePrivateNetworkRequests,PrivateNetworkAccessSendPreflights,PrivateNetworkAccessRespectPreflightResults,LocalNetworkAccessChecks,LocalNetworkAccessChecksWebSockets']}),{viewport:{width:375,height:700},isMobile:true}],['firefox',()=>firefox.launch({firefoxUserPrefs:{'network.lna.enabled':false,'network.lna.blocking':false,'network.lna.block_trackers':false,'network.lna.address_space.public.override':'','dom.security.https_first':false}}),{}]]){
 const b=await L();const ctx=await b.newContext(Object.assign({ignoreHTTPSErrors:true},o));const pe=[];
 const pg=await ctx.newPage();pg.on('pageerror',e=>pe.push(e.message));
 await pg.goto(BASE+'dev/http-client.html');await pg.waitForFunction('window.__http');
 for(const c of D.validate){const r=await pg.evaluate(c=>window.__http.validate(...c.a),c);ck('validate '+JSON.stringify(c.a),r,c.out)}
 const send=async(m,u,h,bd,pretty)=>{await pg.selectOption('#m',m);await pg.fill('#u',u);await pg.fill('#h',h);await pg.fill('#b',bd);await pg.setChecked('#pr',!!pretty);await pg.evaluate(()=>{document.getElementById('st').textContent=''});await pg.click('#go');
  await pg.waitForFunction(()=>/^(Done|The request|URL|That URL|GET and|The header|Line|Unknown)/.test(document.getElementById('st').textContent),null,{timeout:30000});
  return {st:await pg.textContent('#st'),rb:await pg.textContent('#rb'),rh:await pg.textContent('#rh'),dd:await pg.$$eval('#res dd',e=>e.map(x=>x.textContent))}};
 // echo requests: compare page display AND server-received log
 const cases=[['GET','/echo?x=1','X-Test: hello','' ],['POST','/echo','Content-Type: application/json\nX-Test: a:b','{"a":1,"\u00e9":"\u00fc"}'],['PUT','/echo','X-Test: p','put body'],['PATCH','/echo','Content-Type: text/plain\nX-Test: q','patch'],['DELETE','/echo','X-Test: d','']];
 for(const [m,p,h,bd] of cases){const before=lastLog().length;const r=await send(m,SRV+p,h,bd);ck(name+' '+m+' status',r.st,'Done');ck(name+' '+m+' code',r.dd[0],'200 OK');
  const exp={method:m,path:p,'x-test':(h.match(/X-Test: (.*)/)||[])[1]||null,'content-type':(h.match(/Content-Type: (.*)/)||[])[1]||(bd&&m!=='DELETE'?'text/plain;charset=UTF-8':null),body:bd};
  const shown=JSON.parse(r.rb);ck(name+' '+m+' shown',shown,exp);
  const logs=lastLog().slice(before).filter(x=>x.method===m);ck(name+' '+m+' server saw',logs.length>=1&&JSON.stringify(logs[logs.length-1]),JSON.stringify(exp));
  ck(name+' '+m+' x-echo header',/x-echo: /.test(r.rh)&&r.rh.includes('x-server: Test'),true)}
 let r=await send('HEAD',SRV+'/echo','','');ck(name+' HEAD',[r.st,r.dd[0],r.rb,/x-echo: HEAD/.test(r.rh)],['Done','200 OK','',true]);
 for(const [c,t] of [[404,'Not Found'],[500,'Internal Server Error'],[418,"I'm a Teapot"],[204,'No Content']]){r=await send('GET',SRV+'/status/'+c,'','');ck(name+' status '+c,[r.st,r.dd[0].split(' ')[0]],['Done',String(c)]);ck(name+' reason '+c,r.dd[0].toLowerCase(),(c+' '+t).toLowerCase())}
 r=await send('GET',SRV+'/nocors','','');ck(name+' nocors',r.st.includes('(CORS)'),true);
 r=await send('GET',SRV.replace(/:\d+$/,':1')+'/x','','');ck(name+' refused',r.st.includes('request failed'),true);
 r=await send('GET',SRV+'/big','','');ck(name+' big',[r.rb.length,r.dd[3]],[100000,'Showing first 100000 of 300000 characters']);
 r=await send('GET',SRV+'/json','','',false);ck(name+' raw json',r.rb,'{"b":[1,2],"a":{"c":null},"s":"x\u00e9"}');
 r=await send('GET',SRV+'/json','','',true);ck(name+' pretty',r.rb,JSON.stringify({b:[1,2],a:{c:null},s:'x\u00e9'},null,2).replace(/^\{[\s\S]*$/,m=>'{\n  "b": [\n    1,\n    2\n  ],\n  "a": {\n    "c": null\n  },\n  "s": "x\u00e9"\n}'));
 for(const [m,u,h,bd,msg] of [['GET','example.com','','','URL must start with http:// or https://'],['GET',SRV+'/echo','Cookie: a=b','','The header Cookie cannot be set by a browser'],['GET',SRV+'/echo','','x','GET and HEAD requests cannot have a body'],['POST',SRV+'/echo','nocolon','','Line 1 is not a header (use Name: value)']]){r=await send(m,u,h,bd);ck(name+' ui err '+msg,r.st,msg)}
 ck(name+' overflow',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);ck(name+' errors',pe,[]);await b.close();console.log(name,'done')}
 console.log('TOTAL',n,'FAIL',f)})();
