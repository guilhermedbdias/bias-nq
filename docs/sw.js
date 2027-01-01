/* Strikeboard · guarda o último que se viu, para a aplicação abrir mesmo com rede fraca ou sem rede.
   Primeiro pede sempre à rede. Só usa o que está guardado se a rede falhar ou demorar mais de 4 segundos. */
var C='strikeboard-7',FIXO=/\/(fonts|lib)\//;
self.addEventListener('install',function(){self.skipWaiting()});
self.addEventListener('activate',function(e){e.waitUntil(caches.keys().then(function(k){return Promise.all(k.filter(function(n){return n!==C}).map(function(n){return caches.delete(n)}))}).then(function(){return self.clients.claim()}))});
self.addEventListener('fetch',function(e){
  var r=e.request,u=new URL(r.url);if(r.method!=='GET'||u.origin!==self.location.origin||r.headers.has('range'))return;
  var chave=/\.(js|css|png|svg|webmanifest)$/.test(u.pathname)?r.url:u.origin+(u.pathname.slice(-1)==='/'?u.pathname+'index.html':u.pathname);
  e.respondWith(caches.open(C).then(function(c){
    var rede=function(){return fetch(r).then(function(x){if(x.ok&&x.type==='basic')c.put(chave,x.clone());return x})};
    return c.match(chave).then(function(g){
      if(!g)return rede();if(FIXO.test(u.pathname))return g;
      return new Promise(function(ok){var t=setTimeout(function(){ok(g)},4000);rede().then(function(x){clearTimeout(t);ok(x.ok?x:g)},function(){clearTimeout(t);ok(g)})})})}))});
