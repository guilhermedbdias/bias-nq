/* Strikeboard · lista de notícias com filtros */
function news(id,L,upd,o){
  o=o||{};L=(L||[]).slice();var tag='',lang='',max=20,box=$(id),K='nqnews';try{lang=localStorage.getItem(K)||''}catch(e){}
  function ok(u){return /^https:\/\/[^\s"'<>]+$/.test(u)}
  function quando(t){var m=Math.round((Date.now()-new Date(t))/60000),d=lx(t);return m<1?'agora':m<60?'há '+m+' min':d===lx(Date.now())?hm(t):d===lx(Date.now()-864e5)?'ontem, '+hm(t):new Date(t).toLocaleDateString('pt-PT',{day:'numeric',month:'short',timeZone:'Europe/Lisbon'})+', '+hm(t)}
  function draw(){
    var tags=(o.tags||[]).filter(function(k){return L.some(function(x){return x.k.indexOf(k)>=0})}),nm=o.names||{};
    var V=L.filter(function(x){return (!tag||x.k.indexOf(tag)>=0)&&(!lang||x.l===lang)&&ok(x.u)});
    var ch=function(v,cur,t,a){return '<button type="button" class="sm'+(v===cur?' sel':'')+'" aria-pressed="'+(v===cur)+'" data-'+a+'="'+esc(v)+'">'+esc(t)+'</button>'};
    box.innerHTML='<div class="btns" style="margin-bottom:8px">'+ch('',tag,'Todas','t')+tags.map(function(k){return ch(k,tag,nm[k]||k,'t')}).join('')+'</div><div class="btns" style="margin-bottom:14px">'+ch('',lang,'Português e inglês','l')+ch('pt',lang,'Só português','l')+'</div>'+
      (V.length?'<ul class="news">'+V.slice(0,max).map(function(x){return '<li><a href="'+esc(x.u)+'" target="_blank" rel="noopener noreferrer"'+(x.l==='en'?' lang="en"':'')+'>'+esc(x.h)+'</a><p>'+quando(x.t)+' · '+esc(x.s)+(x.n>1?' · <b>em '+x.n+' sites</b>':'')+(x.k.length?' · '+x.k.map(function(k){return esc(nm[k]||k)}).join(', '):'')+'</p></li>'}).join('')+'</ul>':'<p class="mut">Sem notícias com este filtro.</p>')+
      (V.length>max?'<button type="button" class="sm" data-m="1">Ver mais</button>':'')+(upd?'<p class="n" style="margin-top:12px">Lidas às '+hm(upd)+(lx(upd)!==lx(Date.now())?' de '+dday(lx(upd),{day:'numeric',month:'long'}):'')+'. Cada título abre no site que o escreveu.</p>':'');
  }
  box.onclick=function(e){var b=e.target.closest('button');if(!b)return;var s=b.dataset.t!=null?'[data-t="'+b.dataset.t+'"]':b.dataset.l!=null?'[data-l="'+b.dataset.l+'"]':null;if(b.dataset.t!=null){tag=b.dataset.t;max=20}else if(b.dataset.l!=null){lang=b.dataset.l;max=20;try{localStorage.setItem(K,lang)}catch(e){}}else max+=20;draw();var n=s&&box.querySelector(s);if(n)n.focus()};
  draw();
  /* se os dados do site estiverem velhos, junta as últimas de uma fonte que o browser pode ler */
  if(o.live&&(!upd||Date.now()-new Date(upd)>50*60000))fetch(o.live).then(function(r){if(!r.ok)throw 0;return r.text()}).then(function(t){
    var d=new DOMParser().parseFromString(t,'text/xml'),have={},add=0;L.forEach(function(x){have[x.u]=1});
    d.querySelectorAll('item').forEach(function(i){var g=function(k){var e=i.querySelector(k);return e?e.textContent.trim():''},u=g('link'),h=g('title'),q=new Date(g('pubDate'));if(!h||!ok(u)||have[u]||isNaN(q)||Date.now()-q>3*864e5||/patrocinad|comunicado de imprensa/i.test(i.textContent.slice(0,1500)))return;
      var k=[];if(/\bbitcoin\b|\bbtc\b/i.test(h))k.push('BTC');if(/\bethereum\b|\bETH\b/i.test(h))k.push('ETH');if(/\bsolana\b/i.test(h))k.push('SOL');if(/\bXRP\b|\bRipple\b/.test(h))k.push('XRP');L.push({t:q.toISOString(),h:h.slice(0,220),u:u,s:o.liveName,l:'pt',n:1,k:k});add++});
    if(add){L.sort(function(a,b){return a.t<b.t?1:-1});draw()}}).catch(function(){});
}
