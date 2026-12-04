import sys;sys.path.insert(0,'/tmp/pw/gen')
from common import *
ns={};exec(open('/tmp/pw/gen/skel.txt').read(),{'html':html,'json':json},ns);JSCALC=ns['JS'];inp=ns['inp']
nums=r'''
const E=m=>({error:m});
const HS=[[100,"Continue","The server got the request headers and the client can send the body."],[101,"Switching Protocols","The server agrees to switch protocols, for example to WebSocket."],[102,"Processing","The server has the request and is still working on it (WebDAV)."],[103,"Early Hints","Headers sent early so the browser can start loading resources."],
[200,"OK","The request worked."],[201,"Created","The request worked and a new resource was created."],[202,"Accepted","The request was accepted but is not finished yet."],[203,"Non-Authoritative Information","The response was changed by a proxy."],[204,"No Content","The request worked and there is nothing to send back."],[205,"Reset Content","The request worked; the client should reset its form or view."],[206,"Partial Content","Only the requested byte range is sent."],[207,"Multi-Status","Several results in one response (WebDAV)."],[208,"Already Reported","Members were already listed earlier in the response (WebDAV)."],[226,"IM Used","The response is the result of one or more instance manipulations."],
[300,"Multiple Choices","There is more than one possible response."],[301,"Moved Permanently","The resource has a new permanent URL."],[302,"Found","The resource is temporarily at another URL."],[303,"See Other","Get the result from another URL using GET."],[304,"Not Modified","The cached copy is still good."],[305,"Use Proxy","The resource must be reached through a proxy. Deprecated."],[307,"Temporary Redirect","Temporary redirect that keeps the request method."],[308,"Permanent Redirect","Permanent redirect that keeps the request method."],
[400,"Bad Request","The server could not understand the request."],[401,"Unauthorized","The request needs valid authentication."],[402,"Payment Required","Reserved for payment systems."],[403,"Forbidden","The server understood the request but refuses it."],[404,"Not Found","The resource does not exist at this URL."],[405,"Method Not Allowed","The HTTP method is not allowed for this resource."],[406,"Not Acceptable","The server cannot produce a response the client accepts."],[407,"Proxy Authentication Required","The proxy needs authentication first."],[408,"Request Timeout","The server timed out waiting for the request."],[409,"Conflict","The request clashes with the current state of the resource."],[410,"Gone","The resource was removed and will not come back."],[411,"Length Required","The request needs a Content-Length header."],[412,"Precondition Failed","A condition in the request headers was not met."],[413,"Content Too Large","The request body is larger than the server accepts."],[414,"URI Too Long","The URL is longer than the server accepts."],[415,"Unsupported Media Type","The request body format is not supported."],[416,"Range Not Satisfiable","The requested byte range is outside the resource."],[417,"Expectation Failed","The Expect header could not be met."],[421,"Misdirected Request","The request was sent to a server that cannot answer it."],[422,"Unprocessable Content","The request is well formed but has invalid content."],[423,"Locked","The resource is locked (WebDAV)."],[424,"Failed Dependency","The request failed because an earlier one failed (WebDAV)."],[425,"Too Early","The server will not risk replaying the request."],[426,"Upgrade Required","The client must switch to another protocol."],[428,"Precondition Required","The request must be conditional."],[429,"Too Many Requests","Rate limit reached. Slow down and retry later."],[431,"Request Header Fields Too Large","The request headers are too large."],[451,"Unavailable For Legal Reasons","Blocked for legal reasons."],
[500,"Internal Server Error","The server hit an unexpected error."],[501,"Not Implemented","The server does not support this request method."],[502,"Bad Gateway","A gateway got an invalid response from the upstream server."],[503,"Service Unavailable","The server is overloaded or down for maintenance."],[504,"Gateway Timeout","A gateway timed out waiting for the upstream server."],[505,"HTTP Version Not Supported","The HTTP version is not supported."],[506,"Variant Also Negotiates","A content negotiation setup error."],[507,"Insufficient Storage","The server cannot store what the request needs (WebDAV)."],[508,"Loop Detected","The server found an infinite loop (WebDAV)."],[511,"Network Authentication Required","The client must sign in to the network first."]];
const CL={1:"Informational",2:"Success",3:"Redirection",4:"Client error",5:"Server error"};
const CALC={
 http(v){const q=String(v.q).trim();if(!q)return E("Enter a status code or a word from its name");let h;
  if(/^\d{3}$/.test(q)){h=HS.find(x=>x[0]===Number(q));if(!h)return E("No status code "+q+" in the IANA registry")}
  else{if(q.length<2)return E("Type at least two letters");const s=q.toLowerCase();h=HS.find(x=>x[1].toLowerCase().includes(s));if(!h)return E("No status name contains that text")}
  return{code:h[0],name:h[1],cls:CL[Math.floor(h[0]/100)],meaning:h[2]}}
};
function compute(kind,v){return CALC[kind](v)}
'''
CA=[
 ('http-status','HTTP Status Codes','http','Look up an HTTP status code by number or by a word from its name. Names follow the IANA registry.',[inp('q','Code or name','404')],[('code','Code'),('name','Name'),('cls','Class'),('meaning','Meaning')],'Developer'),
]
rows=[];meta=[]
for slug,name,kind,desc,fields,out,cat in CA:
    path='util/%s.html'%slug;h=head(name,desc,path,name)
    body='''<main>
<p><a href="../index.html">&larr; All tools</a></p>
<h1>%s</h1>
<p class="mu">%s Runs in your browser; nothing is uploaded.</p>
<div class="row" style="flex-wrap:wrap;gap:12px">%s</div>
<p id="st" class="mu" role="status" aria-live="polite"></p>
<dl id="res"></dl>
<footer class="mu"><p>Related: <a href="../index.html">All tools</a></p></footer>
</main>
<script>%s</script></body></html>
'''%(html.escape(name),html.escape(desc),''.join(fields),JSCALC.replace('%KIND%',json.dumps(kind)).replace('%OUT%',json.dumps(out)).replace('%LIB%',nums))
    open(ROOT+'/'+path,'w').write(h+body);rows.append([path,name,cat,desc]);meta.append(['ca','util/'+slug,kind,[x.split('name="')[1].split('"')[0] for x in fields]])
for _f in ('util/http-status.html',):
    _t=open(ROOT+'/'+_f).read().replace(' inputmode="decimal"','');open(ROOT+'/'+_f,'w').write(_t)
json.dump(meta,open('/tmp/pw/dev9-pages.json','w'))
print(register(rows),'registered')
