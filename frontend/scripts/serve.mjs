import {createServer} from "node:http";
import {readFile,stat} from "node:fs/promises";
import {resolve,extname,sep} from "node:path";
const root=resolve("out"),port=Number(process.env.PORT||3004);
const types={".html":"text/html; charset=utf-8",".css":"text/css; charset=utf-8",".js":"application/javascript; charset=utf-8",".json":"application/json",".txt":"text/plain; charset=utf-8",".svg":"image/svg+xml",".woff2":"font/woff2",".ico":"image/x-icon"};
createServer(async(req,res)=>{try{const url=new URL(req.url,"http://127.0.0.1");const path=resolve(root,"."+decodeURIComponent(url.pathname));if(path!==root&&!path.startsWith(root+sep)){res.writeHead(403).end();return}let target=path;try{if((await stat(target)).isDirectory())target=resolve(target,"index.html")}catch{}const data=await readFile(target);res.writeHead(200,{"content-type":types[extname(target)]||"application/octet-stream","x-content-type-options":"nosniff","x-robots-tag":"noindex, nofollow"}).end(req.method==="HEAD"?undefined:data)}catch{res.writeHead(404,{"content-type":"text/plain; charset=utf-8"}).end("Not found")}}).listen(port,"127.0.0.1",()=>console.log("Shopono preview: http://127.0.0.1:"+port));
