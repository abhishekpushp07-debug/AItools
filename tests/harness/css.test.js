const {chromium,firefox}=require('playwright-core');
const BASE=process.argv[2]||'http://127.0.0.1:8077/';const URL=BASE+'dev/css-minifier.html';
const CORPUS=[
`/* c */ .a { color : red ; margin : 0 auto ; }`,
`.a>.b , .c + .d ~ .e{color:#fff}`,
`.a   >   .b{color:blue}`,
`.a .b :hover{color:green}`,
`.a:hover , .a :not(.b) , a:not( .b ) { top : 1px }`,
`.w{width:calc( 100% - 20px );height:calc(1px + 2px);margin:calc(  (1px+2px)*3 )}`,
`.q::before{content:"a  b ; } /* x */";color:red}`,
`.q::after{content:'it\\'s  ok';quotes:"\\201C" "\\201D"}`,
`.u{background:url( "a b.png" ) no-repeat , url( x.png )}`,
`.u2{background:url(data:image/svg+xml;base64,AAAA==)  no-repeat}`,
`@media screen and (min-width : 100px) , print and (max-width:50px){ .a{color:red;} .b{color:blue ;} }`,
`@media (min-width:100px) and (max-width:200px){.a{margin:1px 2px 3px 4px}}`,
`@media (400px <= width <= 700px){.a{color:red}}`,
`@supports (display:grid) and (not (display:inline-grid)){.g{display:grid}}`,
`@font-face{font-family:"My Font";src:url(a.woff2) format("woff2") , url(a.woff) format("woff")}`,
`@keyframes k{0%{opacity:0}  50% {opacity:.5;}100%{opacity:1}}`,
`.i{color:red !important;margin:0!important}`,
`:root{--x : 10px ; --y:calc( var(--x) * 2 )}`,
`.v{width:var(--y);padding:var( --x , 1px )}`,
`.sel[data-a="x  y"], .sel[data-b~='k'] , a[href^=http]{color:red}`,
`.g{grid-template-areas:"a b" "c d";grid-template-columns:repeat( 2 , 1fr )}`,
`.t{transition:opacity .3s ease , transform .3s ease-in-out;font:12px/1.5 "A B", serif}`,
`.f{filter:drop-shadow( 0 0 2px rgba( 0 , 0 , 0 , .5 ) )}`,
`html,body{margin:0}\n\n\n\n.x{padding:0}\t.y{padding:1px}`,
`.n:nth-child( 2n + 1 ){color:red}.n:nth-of-type(odd){color:blue}`,
`.a{margin:-1px -2px;transform:translate( -50% , -50% ) rotate( 45deg )}`,
`.e{}.f{ }/* only */ .g{color:red;;}`,
`.m{background:linear-gradient( to right , #fff 0% , #000 100% )}`,
`@import url("a.css") screen;.a{color:red}`,
`.sp{font-family:Arial,Helvetica Neue,sans-serif;list-style:none}`,
];
// random corpus from fragments
function rnd(seed){let s=seed;return()=>((s=(s*1103515245+12345)&0x7fffffff)/0x7fffffff)}
const R=rnd(42);const pick=a=>a[Math.floor(R()*a.length)];
const sels=['.a','.b > .c','a:hover','.x + .y','ul li','.p ~ .q','[data-k="v w"]','.m :first-child','div  >  p','h1 , h2'];
const decls=['color : red','margin : 1px  2px','width : calc( 1px + 2px )','content : "x  y"','background : url( a.png )','padding:0 !important','font : 12px / 1.5 serif','border : 1px solid rgba( 0 , 0 , 0 , .2 )'];
for(let i=0;i<150;i++){let css='';const nr=1+Math.floor(R()*4);for(let r=0;r<nr;r++){const nd=1+Math.floor(R()*4);let d=[];for(let k=0;k<nd;k++)d.push(pick(decls));css+=pick(sels)+(R()<.5?' ':'\n')+'{'+(R()<.5?'\n  ':'')+d.join(R()<.5?' ;\n  ':';')+(R()<.5?';':'')+'}'+(R()<.3?'\n/* c */\n':'')}CORPUS.push(css)}
let f=0,c=0;function ck(n,a,b){c++;if(JSON.stringify(a)!==JSON.stringify(b)){f++;if(f<12)console.log('FAIL',n,JSON.stringify(a).slice(0,200),JSON.stringify(b).slice(0,200))}}
(async()=>{for(const [name,L,o] of [['chrome-desktop',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{}],['chrome-mobile',()=>chromium.launch({executablePath:'/usr/bin/google-chrome',args:['--no-sandbox']}),{viewport:{width:390,height:800},hasTouch:true,isMobile:true}],['firefox',()=>firefox.launch(),{}]]){
 const f0=f,c0=c;const b=await L();const pg=await (await b.newContext(o)).newPage();const errs=[];pg.on('pageerror',e=>errs.push(e.message));
 await pg.goto(URL);await pg.waitForFunction('window.__css');
 const r=await pg.evaluate(CORPUS=>{const M=window.__css.minify;
  const ser=t=>{try{const sh=new CSSStyleSheet();sh.replaceSync(t);return [...sh.cssRules].map(x=>x.cssText).join("\\n")}catch(e){return"ERR:"+e.message}};
  return CORPUS.map(css=>{const m=M(css);return{m,len:m.length,olen:css.length,same:ser(m)===ser(css),a:ser(css),idem:M(m)===m,rules:ser(css)!==""}})},CORPUS);
 r.forEach((x,i)=>{ck('cssom equal #'+i+' '+CORPUS[i].slice(0,50),x.same,true);ck('idempotent #'+i,x.idem,true);ck('not longer #'+i,x.len<=x.olen,true);ck('no error #'+i,x.a.startsWith('ERR'),false)});
 // computed style oracle on fixture
 const cs=await pg.evaluate(()=>{const M=window.__css.minify;const css=`/* t */ .box > .inner , .box+.sib{ color : rgb( 1 , 2 , 3 ) ; margin : 1px  2px ; width : calc( 100% - 20px ) ; } .box :first-child{padding : 3px ;} .box::before{content:"a  b";}`;
  const html='<div class="box"><span class="inner">x</span><i>y</i></div><p class="sib">z</p>';
  const grab=t=>{const h=document.createElement('div');h.innerHTML=html;const st=document.createElement('style');st.textContent=t;document.body.append(h,st);
   const out=[...h.querySelectorAll('*'),...h.querySelectorAll('.sib')].map(e=>{const s=getComputedStyle(e);return ['color','marginLeft','marginTop','width','paddingTop'].map(k=>s[k]).join('|')});h.remove();st.remove();return out};
  return [grab(css),grab(M(css))]});
 ck('computed styles equal',cs[0],cs[1]);
 await pg.fill('#in','a { color : red ; }');await pg.click('#go');ck('ui out',await pg.inputValue('#out'),'a{color:red}');ck('ui stat',/bytes/.test(await pg.innerText('#st')),true);
 ck('no errors',errs.length,0);ck('no hscroll',await pg.evaluate(()=>document.documentElement.scrollWidth<=innerWidth+1),true);
 console.log(name,'checks',c-c0,'fails',f-f0);await b.close()}
 console.log('TOTAL',c,'fails',f);process.exit(f?1:0)})();
