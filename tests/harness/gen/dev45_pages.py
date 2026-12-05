import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *

ENGINE=r"""(function(){"use strict";const $=id=>document.getElementById(id);
function Yerr(line,msg){const e=new Error(msg);e.line=line;return e}
function fold(inner){
 if(inner.indexOf("\n")<0)return inner;
 const L=inner.split("\n");let out=L[0].replace(/[ \t]+$/,"");let i=1;
 while(i<L.length){
  if(L[i].trim()===""){let j=i;while(j<L.length&&L[j].trim()==="")j++;out+="\n".repeat(j-i);i=j;if(i<L.length){out+=L[i].replace(/^[ \t]+/,"").replace(/[ \t]+$/,"");i++}}
  else{out+=" "+L[i].replace(/^[ \t]+/,"").replace(/[ \t]+$/,"");i++}}
 return out}
function stripComment(t){let q=null;for(let i=0;i<t.length;i++){const c=t[i];
 if(q==='"'){if(c==='\\'){i++;continue}if(c==='"')q=null;continue}
 if(q==="'"){if(c==="'"&&t[i+1]==="'"){i++;continue}if(c==="'")q=null;continue}
 if(c==='"'||c==="'"){q=c;continue}
 if(c==='#'&&(i===0||t[i-1]===' '||t[i-1]==='\t'))return t.slice(0,i)}return t}
function scalar(text,line){const c=text[0];
 if(c==='"'){let v;try{v=JSON.parse(text)}catch(e){throw Yerr(line,"Invalid double-quoted string")}if(typeof v!=="string")throw Yerr(line,"Invalid double-quoted string");return v}
 if(c==="'"){if(text.length<2||text[text.length-1]!=="'")throw Yerr(line,"Unterminated single-quoted string");const inner=fold(text.slice(1,-1));let out="",i=0;while(i<inner.length){if(inner[i]==="'"){if(inner[i+1]==="'"){out+="'";i+=2;continue}throw Yerr(line,"Invalid single-quoted string")}out+=inner[i];i++}return out}
 if(text==="[]")return [];if(text==="{}")return {};
 if(c==="["||c==="{")throw Yerr(line,"Flow style is not supported");
 if(/^(null|Null|NULL|~)$/.test(text))return null;
 if(/^(true|True|TRUE)$/.test(text))return true;
 if(/^(false|False|FALSE)$/.test(text))return false;
 if(/^[-+]?(0|[1-9][0-9]*)$/.test(text))return parseInt(text,10);
 if(/^[-+]?(\.[0-9]+|[0-9]+\.[0-9]*)([eE][-+]?[0-9]+)?$/.test(text))return Number(text);
 if(/^[-+]?[0-9]+[eE][-+]?[0-9]+$/.test(text))return Number(text);
 if(/^[&*!|>%@`]/.test(text))throw Yerr(line,"Unsupported YAML syntax");
 if(/: /.test(text))throw Yerr(line,"Unexpected ': ' in a plain value");
 return text}
function splitKey(text,line){let q=null;
 for(let i=0;i<text.length;i++){const c=text[i];
  if(q==='"'){if(c==='\\'){i++;continue}if(c==='"')q=null;continue}
  if(q==="'"){if(c==="'"&&text[i+1]==="'"){i++;continue}if(c==="'")q=null;continue}
  if(c==='"'||c==="'"){q=c;continue}
  if(c===':'&&(i===text.length-1||text[i+1]===' '||text[i+1]==='\t')){
   const k=text.slice(0,i);const rest=text.slice(i+1).replace(/^[ \t]+/,"");
   if(!k)throw Yerr(line,"Empty mapping key");
   const key=(k[0]==='"'||k[0]==="'")?scalar(k,line):k;
   if(typeof key!=="string")throw Yerr(line,"Mapping keys must be strings");
   return [key,rest===""?null:rest]}}
 return null}
function isSeq(t){return t==="-"||t.indexOf("- ")===0}
function block(lines,i,indent){
 if(i>=lines.length)throw Yerr(lines[lines.length-1].line,"Bad indentation");
 if(lines[i].indent<indent)throw Yerr(lines[i].line,"Bad indentation");
 if(lines[i].indent>indent)throw Yerr(lines[i].line,"Unexpected indentation");
 const t0=lines[i].text;
 if(isSeq(t0))return seq(lines,i,indent);
 if(splitKey(t0,lines[i].line))return map(lines,i,indent);
 if(i+1<lines.length&&lines[i+1].indent>=indent)throw Yerr(lines[i+1].line,"Unexpected content after a scalar value");
 return [scalar(t0,lines[i].line),i+1]}
function seq(lines,i,indent){const out=[];
 while(i<lines.length&&lines[i].indent===indent&&isSeq(lines[i].text)){
  const L=lines[i];
  if(L.text==="-"){
   if(i+1<lines.length&&lines[i+1].indent>indent){const r=block(lines,i+1,lines[i+1].indent);out.push(r[0]);i=r[1]}
   else{out.push(null);i++}}
  else{lines[i]={indent:indent+2,text:L.text.slice(2),line:L.line};const r=block(lines,i,indent+2);out.push(r[0]);i=r[1]}}
 return [out,i]}
function map(lines,i,indent){const out={};
 while(i<lines.length&&lines[i].indent===indent&&!isSeq(lines[i].text)){
  const L=lines[i];const kv=splitKey(L.text,L.line);
  if(!kv)break;
  if(kv[1]===null){
   if(i+1<lines.length&&(lines[i+1].indent>indent||(lines[i+1].indent===indent&&isSeq(lines[i+1].text)))){const r=block(lines,i+1,lines[i+1].indent);out[kv[0]]=r[0];i=r[1]}
   else{out[kv[0]]=null;i++}}
  else{out[kv[0]]=scalar(kv[1],L.line);i++}}
 return [out,i]}
function scanQuote(text,i){const q=text[i];i++;while(i<text.length){if(q==='"'&&text[i]==='\\'){i+=2;continue}if(text[i]===q){if(q==="'"&&text[i+1]==="'"){i+=2;continue}return{closed:true,end:i+1}}i++}return{closed:false,end:text.length}}
function openQuoteIdx(text){
 let i=0;const t0=text.replace(/^[ \t]+/,"");
 i=text.length-t0.length;
 if(t0.indexOf("- ")===0)i+=2;else if(t0==="-")return -1;
 if(i>=text.length)return -1;
 if(text[i]==='"'||text[i]==="'"){
  const r=scanQuote(text,i);
  if(!r.closed)return i;
  let j=r.end;
  if(text[j]===':'&&(j+1===text.length||text[j+1]===' ')){j++;while(text[j]===' ')j++;if(j<text.length&&(text[j]==='"'||text[j]==="'")){const r2=scanQuote(text,j);if(!r2.closed)return j}}
  return -1}
 for(let k=i;k<text.length;k++){if(text[k]===':'&&(k+1===text.length||text[k+1]===' ')){let j=k+1;while(text[j]===' ')j++;if(j<text.length&&(text[j]==='"'||text[j]==="'")){const r=scanQuote(text,j);if(!r.closed)return j}return -1}}
 return -1}
function mergeQuoted(raw){
 const out=[];
 for(let n=0;n<raw.length;n++){
  let line=raw[n];
  if(!line.trim()||line.trim().indexOf("#")===0){out.push(line);continue}
  let guard=0;
  while(openQuoteIdx(line)>=0&&n+1<raw.length&&guard<10000){n++;line+="\n"+raw[n];guard++}
  out.push(line)}
 return out}
function parse(src){
 if(typeof src!=="string")throw new Error("Input must be text");
 const raw=mergeQuoted(src.replace(/\r\n?/g,"\n").split("\n"));const lines=[];let endLine=0;
 for(let n=0;n<raw.length;n++){const t=raw[n];
  if(!t.trim())continue;
  const indent=t.length-t.trimStart().length;
  if(t.slice(0,indent).indexOf("\t")>=0)throw Yerr(n+1,"Tabs are not allowed for indentation");
  const text=stripComment(t.slice(indent)).replace(/[ \t]+$/,"");
  if(!text)continue;
  if(text==="---")throw Yerr(n+1,"Document markers are not supported");
  if(text==="..."){if(endLine>0)throw Yerr(n+1,"Content after document end");endLine=n+1;continue}
  if(endLine>0)throw Yerr(n+1,"Content after document end");
  lines.push({indent:indent,text:text,line:n+1})}
 if(!lines.length)throw Yerr(1,"Input is empty");
 const r=block(lines,0,lines[0].indent);
 if(r[1]<lines.length)throw Yerr(lines[r[1]].line,"Unexpected content");
 return r[0]}
const BOOLISH=/^(yes|Yes|YES|no|No|NO|true|True|TRUE|false|False|FALSE|on|On|ON|off|Off|OFF|null|Null|NULL|~)$/;
function plainOK(s){
 if(!s.length)return false;
 if(/^\s|\s$/.test(s))return false;
 if(BOOLISH.test(s))return false;
 if(/^[-+]?(0|[1-9][0-9]*)$/.test(s))return false;
 if(/^[-+]?(\.[0-9]+|[0-9]+\.[0-9]*)([eE][-+]?[0-9]+)?$/.test(s))return false;
 if(/^[-+]?[0-9]+[eE][-+]?[0-9]+$/.test(s))return false;
 if("-?:,[]{}#&*!|>'\"%@`".indexOf(s[0])>=0)return false;
 if(/[\n\t]/.test(s))return false;
 if(/: | #/.test(s))return false;
 if(s[s.length-1]===":")return false;
 if(/[\x00-\x08\x0b-\x1f]/.test(s))return false;
 return true}
function strOut(s){return plainOK(s)?s:JSON.stringify(s)}
function inlineable(v){if(v===null||typeof v!=="object")return true;if(Array.isArray(v))return v.length===0;return Object.keys(v).length===0}
function inlineOut(v){if(Array.isArray(v))return "[]";if(v&&typeof v==="object")return "{}";if(v===null)return "null";if(v===true)return "true";if(v===false)return "false";if(typeof v==="number")return String(v);return strOut(v)}
function emit(v){
 if(inlineable(v))return [inlineOut(v)];
 if(Array.isArray(v)){const out=[];
  for(const it of v){
   if(inlineable(it))out.push("- "+inlineOut(it));
   else{const sub=emit(it);out.push("- "+sub[0]);for(let k=1;k<sub.length;k++)out.push("  "+sub[k])}}
  return out}
 const out=[];
 for(const k of Object.keys(v)){const val=v[k];
  if(inlineable(val))out.push(strOut(k)+": "+inlineOut(val));
  else{out.push(strOut(k)+":");for(const l of emit(val))out.push("  "+l)}}
 return out}
function dump(v){return emit(v).join("\n")+"\n"}
window.__yaml={parse:parse,dump:dump};
function run(m){try{const v=parse($("in").value);$("out").value=m==="fmt"?dump(v):JSON.stringify(v,null,2);$("status").textContent="Valid YAML"}catch(e){$("out").value="";$("status").textContent="Error"+(e.line?" on line "+e.line:"")+": "+e.message}}
$("fmt").addEventListener("click",()=>run("fmt"));
$("jsn").addEventListener("click",()=>run("json"));
$("cp").addEventListener("click",()=>{const t=$("out").value;if(!t)return;try{navigator.clipboard.writeText(t)}catch(e){$("out").select();if(document.execCommand)document.execCommand("copy")}});
$("dl").addEventListener("click",()=>{const t=$("out").value;if(!t)return;const b=new Blob([t],{type:"text/plain"});const a=document.createElement("a");a.href=URL.createObjectURL(b);a.download="output.yaml";a.click();setTimeout(()=>URL.revokeObjectURL(a.href),1000)});
})();"""

rows=[]
slug='yaml-formatter';name='YAML Formatter'
desc='Validate, format and convert block-style YAML to JSON, with the exact line of each error.'
path='dev/%s.html'%slug
h=head(name,desc,path,name)
body='''<textarea id="in" spellcheck="false" aria-label="YAML input" placeholder="key: value"></textarea>
<div class="row">
<button id="fmt">Format</button><button id="jsn">YAML to JSON</button><button id="cp">Copy output</button><button id="dl">Download</button>
</div>
<div id="status" class="card" role="status" aria-live="polite">Paste YAML to begin.</div>
<h3>Output</h3>
<textarea id="out" readonly aria-label="Output"></textarea>'''
page=h+'''<main>
<p><a href="../index.html">&larr; All tools</a></p>
<h1>%s</h1>
<p class="mu">%s Runs in your browser; nothing is uploaded.</p>
%s
<footer class="mu"><p>Related: <a href="json-studio.html">JSON Studio</a> &middot; <a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script></body></html>
'''%(html.escape(name),html.escape(desc),body,ENGINE)
open(ROOT+'/'+path,'w').write(page)
rows.append([path,name,'Developer',desc])
print(register(rows),'registered')

# alias stub: jellykit yaml-json -> our yaml formatter (has YAML to JSON mode)
import os,json
os.makedirs(ROOT+'/a',exist_ok=True)
t='dev/yaml-formatter';u='../%s.html'%t
assert os.path.exists('%s/%s.html'%(ROOT,t))
STUB_NEW=not os.path.exists(ROOT+'/a/yaml-json.html')
open(ROOT+'/a/yaml-json.html','w').write('<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Redirecting to yaml-json</title><meta name="robots" content="noindex"><link rel="canonical" href="https://abhishekpushp07-debug.github.io/AItools/%s.html"><meta http-equiv="refresh" content="0; url=%s"><script>location.replace(%s)</script></head><body><p>This tool lives at <a href="%s">%s</a>.</p></body></html>\n'%(t,u,json.dumps(u),u,html.escape(t)))
print('alias stub written, new:',STUB_NEW)
