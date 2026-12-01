/* NQ Hub · sincronização entre aparelhos (Gist privado do GitHub) */
(function(){
  var ST=window.localStorage,SP=Storage.prototype,origSet=SP.setItem;
  function getI(k){try{return ST.getItem(k)}catch(e){return null}}
  function setRaw(k,v){origSet.call(ST,k,v)}
  function cfg(){try{return JSON.parse(getI('hubsync'))||{}}catch(e){return {}}}
  function saveCfg(c){setRaw('hubsync',JSON.stringify(c))}
  function parse(s){try{return JSON.parse(s)}catch(e){return null}}
  function isSynced(k){return k==='nqj'||String(k).indexOf('plano-')===0}
  function strip(o){var c=JSON.parse(JSON.stringify(o));delete c._u;return JSON.stringify(c)}
  function stamp(k,v){
    var nw=parse(v),old=parse(getI(k));if(!nw||typeof nw!=='object')return v;
    if(k==='nqj'){
      nw.days=nw.days||{};
      Object.keys(nw.days).forEach(function(d){
        var o=old&&old.days&&old.days[d],n=nw.days[d];
        if(!o||strip(o)!==strip(n))n._u=Date.now();else if(o._u)n._u=o._u})
    }else{
      if(!old||strip(old)!==strip(nw))nw._u=Date.now();else if(old._u)nw._u=old._u}
    return JSON.stringify(nw)}
  SP.setItem=function(k,v){
    if(this===ST&&isSynced(k))v=stamp(k,v);
    origSet.call(this,k,v);
    if(this===ST&&isSynced(k))later()};
  function snapshot(){
    var n=parse(getI('nqj'))||{},s={days:n.days||{},plans:{}};
    for(var i=0;i<ST.length;i++){var k=ST.key(i);if(k.indexOf('plano-')===0){var p=parse(getI(k));if(p)s.plans[k]=p}}
    return s}
  function pick(a,b){
    if(!a)return {v:b,from:'remote'};if(!b)return {v:a,from:'local'};
    if(strip(a)===strip(b))return {v:a,from:'same'};
    return (b._u||0)>(a._u||0)?{v:b,from:'remote'}:{v:a,from:'local'}}
  function merge(L,R){
    var out={days:{},plans:{}},toLocal=false,toRemote=false;
    [['days'],['plans']].forEach(function(x){var f=x[0],ks={};
      Object.keys(L[f]||{}).forEach(function(k){ks[k]=1});Object.keys(R[f]||{}).forEach(function(k){ks[k]=1});
      Object.keys(ks).forEach(function(k){var r=pick((L[f]||{})[k],(R[f]||{})[k]);out[f][k]=r.v;
        if(r.from==='remote')toLocal=true;if(r.from==='local')toRemote=true})});
    return {m:out,toLocal:toLocal,toRemote:toRemote}}
  function applyLocal(m){
    var n=parse(getI('nqj'))||{};n.days=m.days;setRaw('nqj',JSON.stringify(n));
    Object.keys(m.plans).forEach(function(k){setRaw(k,JSON.stringify(m.plans[k]))})}
  var pill;
  function say(t){if(!pill)return;pill.textContent=t}
  function ui(){
    pill=document.createElement('button');
    pill.style.cssText='position:fixed;left:12px;bottom:12px;z-index:60;font:600 12px system-ui;padding:6px 12px;border-radius:99px;border:1px solid #8b93a1;background:rgba(21,26,33,.92);color:#e8ebf0;cursor:pointer';
    pill.onclick=setup;document.body.appendChild(pill);
    say(cfg().token?'☁ ligado':'☁ ligar sincronização')}
  function setup(){
    var c=cfg();
    if(c.token){if(confirm('A sincronização está ligada. Queres desligá-la neste aparelho?')){delete c.token;saveCfg(c);say('☁ ligar sincronização')}return}
    alert('1) Vai a github.com/settings/tokens/new?scopes=gist&description=nq-hub\n2) Em Expiration escolhe "No expiration" e carrega em Generate token.\n3) Copia o token (começa por ghp_) e cola-o na próxima caixa.');
    var t=prompt('Cola aqui o token do GitHub:');
    if(t&&t.trim()){c.token=t.trim();delete c.gist;saveCfg(c);say('☁ a ligar…');run(true)}}
  function api(path,opt){
    var c=cfg();opt=opt||{};
    opt.headers={Authorization:'Bearer '+c.token,Accept:'application/vnd.github+json','Content-Type':'application/json'};
    return fetch('https://api.github.com'+path,opt).then(function(r){if(!r.ok)throw new Error('http '+r.status);return r.json()})}
  function ensureGist(){
    var c=cfg();if(c.gist)return Promise.resolve(c.gist);
    return api('/gists?per_page=100').then(function(l){
      var f=l.filter(function(x){return x.description==='nq-hub-sync'})[0];
      if(f)return f.id;
      return api('/gists',{method:'POST',body:JSON.stringify({description:'nq-hub-sync',public:false,files:{'hub.json':{content:'{}'}}})}).then(function(g){return g.id})
    }).then(function(id){var c2=cfg();c2.gist=id;saveCfg(c2);return id})}
  function readRemote(id){
    return api('/gists/'+id).then(function(g){
      var f=g.files&&g.files['hub.json'];if(!f)return {};
      if(f.truncated)return fetch(f.raw_url).then(function(r){return r.text()}).then(function(t){return parse(t)||{}});
      return parse(f.content)||{}})}
  var busy=false,again=false,timer=null;
  function later(){if(!cfg().token)return;clearTimeout(timer);timer=setTimeout(function(){run(false)},2000)}
  function typing(){var a=document.activeElement;return a&&/^(INPUT|TEXTAREA|SELECT)$/.test(a.tagName)}
  function run(manual){
    if(!cfg().token)return;if(busy){again=true;return}busy=true;say('☁ a sincronizar…');
    ensureGist().then(function(id){return readRemote(id).then(function(R){
      var r=merge(snapshot(),{days:R.days||{},plans:R.plans||{}});
      var p=Promise.resolve();
      if(r.toRemote||manual)p=api('/gists/'+id,{method:'PATCH',body:JSON.stringify({files:{'hub.json':{content:JSON.stringify(r.m)}}})});
      return p.then(function(){
        if(r.toLocal){applyLocal(r.m);
          var last=+sessionStorage.getItem('hubsync-r')||0;
          if(!typing()&&Date.now()-last>15000){sessionStorage.setItem('hubsync-r',Date.now());location.reload();return}
          say('☁ há dados novos: recarrega a página');return}
        say('☁ sincronizado ✓')})})
    }).catch(function(e){say('☁ erro ('+(e&&e.message||'?')+')')})
    .then(function(){busy=false;if(again){again=false;later()}})}
  function start(){ui();if(cfg().token)run(false)}
  if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',start);else start();
  document.addEventListener('visibilitychange',function(){if(!document.hidden&&cfg().token)run(false)});
})();
