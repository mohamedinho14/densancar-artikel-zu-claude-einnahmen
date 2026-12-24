const http=require('http'),fs=require('fs'),path=require('path');const R=path.join(__dirname,'..'),N=__dirname+'/node_modules/three/';
const M={'.html':'text/html','.js':'text/javascript','.css':'text/css','.json':'application/json','.png':'image/png'};
http.createServer((q,s)=>{let u=decodeURIComponent(q.url.split('?')[0]);let f=u.startsWith('/three/')?N+u.slice(7):u.startsWith('/dev/')?__dirname+u:R+(u==='/'?'/index.html':u);
fs.readFile(f,(e,d)=>{if(e){s.writeHead(404);return s.end()}s.writeHead(200,{'content-type':M[path.extname(f)]||'text/plain','cache-control':'no-store'});s.end(d)})}).listen(8123);
