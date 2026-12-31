/* Preço ao vivo. O preço em tempo real do NQ é pago: aqui usa-se um contrato aberto a toda a gente que copia o Nasdaq-100 (Hyperliquid) ou,
   se esse falhar, o do QQQ (Binance), acertado pelas velas do NQ que o site já tem. A página Ao vivo faz a sua própria ligação, com velas;
   as outras usam a de baixo, que mexe o preço lá em cima e avisa quem quiser com o evento "preco". */
var DIR=(function(){
  var D={fer:{}};
  /* ---- horas: 18:00 de Nova Iorque é o minuto 0 da sessão ---- */
  function fuso(tz){var f=new Intl.DateTimeFormat('en-US',{timeZone:tz,hourCycle:'h23',year:'numeric',month:'numeric',day:'numeric',hour:'numeric',minute:'numeric'}),C={};
    return function(t){var h=Math.floor(t/3600);if(C[h]==null){var p={};f.formatToParts(new Date(h*36e5)).forEach(function(x){p[x.type]=+x.value});C[h]=Date.UTC(p.year,p.month-1,p.day,p.hour,p.minute)/1000-h*3600}return C[h]}}
  var oNY=fuso('America/New_York'),oLX=fuso('Europe/Lisbon'),DC={};
  function ses(t){var n=t+oNY(t)+21600,d=Math.floor(n/86400);return {d:DC[d]||(DC[d]=new Date(d*864e5).toISOString().slice(0,10)),m:(n-d*86400)/60,w:(d+4)%7}}
  function aberto(t){var s=ses(t);var f=D.fer[s.d];return s.w>0&&s.w<6&&s.m<(f==null?1380:f)}
  function q4(v){return Math.round(v*4)/4}
  function mediana(a){a=a.slice().sort(function(x,y){return x-y});return a[a.length>>1]}

  /* ---- de onde vem o preço. Barras: [segundos, abre, máx, mín, fecha] ---- */
  function pede(u,o){var c=new AbortController(),x=setTimeout(function(){c.abort()},9000);o=o||{};o.signal=c.signal;return fetch(u,o).then(function(r){if(!r.ok)throw new Error(r.status);return r.json()}).finally(function(){clearTimeout(x)})}
  var FONTES=[
    {nome:'contrato do Nasdaq-100 na Hyperliquid',hist:function(iv,de,n,mo,ate){return pede('https://api.hyperliquid.xyz/info',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({type:'candleSnapshot',req:{coin:mo||'xyz:XYZ100',interval:iv+'m',startTime:de*1000,endTime:ate?ate*1000:Date.now()}})}).then(function(r){return r.map(function(k){return [k.t/1000,+k.o,+k.h,+k.l,+k.c]})})},
      ws:'wss://api.hyperliquid.xyz/ws',ola:[{method:'subscribe',subscription:{type:'candle',coin:'xyz:XYZ100',interval:'1m'}},{method:'subscribe',subscription:{type:'bbo',coin:'xyz:XYZ100'}}],
      /* o meio entre quem compra e quem vende mexe muito mais vezes do que os negócios */
      meio:function(m){var d=m.channel==='bbo'&&m.data,b=d&&d.bbo;return b&&b[0]&&b[1]?[d.time/1000,(+b[0].px+ +b[1].px)/2]:null},ping:{method:'ping'},le:function(m){var k=m.channel==='candle'&&m.data;return k&&k.i==='1m'?[k.t/1000,+k.o,+k.h,+k.l,+k.c]:null}},
    {nome:'contrato do QQQ na Binance',hist:function(iv,de,n){n=n||1500;var o=[],vai=function(a){return pede('https://fapi.binance.com/fapi/v1/klines?symbol=QQQUSDT&interval='+iv+'m&startTime='+a*1000+'&limit='+n).then(function(r){r.forEach(function(k){o.push([k[0]/1000,+k[1],+k[2],+k[3],+k[4]])});return n===1500&&r.length===n&&o.length<9000?vai(o[o.length-1][0]+iv*60):o})};return vai(de)},
      ws:'wss://fstream.binance.com/market/ws/qqqusdt@kline_1m',le:function(m){m=m.data||m;var k=m.k;return k&&k.i==='1m'?[k.t/1000,+k.o,+k.h,+k.l,+k.c]:null}}];
  D.ses=ses;D.aberto=aberto;D.oLX=oLX;D.q4=q4;D.mediana=mediana;D.FONTES=FONTES;
  return D})();

(function(){
  if(PAGE==='vivo')return;
  /* P: nq e sp são os preços; ok quer dizer que está a chegar; m são as velas de 1 minuto [segundos, fecho, máx, mín, abertura] em NQ */
  var P=DIR.P={nq:null,sp:null,ok:false,fechado:false,m:[]},SP='xyz:SP500',opc=PAGE==='escada',ib=PAGE==='ib'||PAGE==='index',h=null,F=null,K=null,w=null,vez=0,tent=0,viu=0,fala=0,mt=0,cru=null,pedido=0;
  function agora(){return Date.now()/1000}
  function avisa(){window.dispatchEvent(new Event('preco'))}
  /* quantos pontos de NQ vale o contrato: mediana das últimas duas horas */
  function razao(f){var t=Date.parse(h.px_t)/1000;return f.hist(15,Math.floor(t/900)*900-14400).then(function(r){var m={};r.forEach(function(b){m[b[0]]=b[4]});var a=h.bars.slice(0,-1).slice(-12).map(function(b){return m[b[0]]?b[4]/m[b[0]]:0}).filter(Boolean).slice(-8);if(a.length<3)throw new Error('sem razão');return [DIR.mediana(a),r[r.length-1][4]]})}
  function cima(){var c=h.pdc?(P.nq/h.pdc-1)*100:null;$('tick').innerHTML='<b>'+nf(P.nq,2)+'</b>'+(c==null?'':'<span class="'+(c<0?'dn':'up')+'">'+(c<0?'−':'+')+nf(Math.abs(c),2)+'%</span>')+'<span class="mut">ao vivo</span>'}
  function chega(p,t){viu=agora();cru=p;if(!K)return;P.ok=true;P.fechado=!DIR.aberto(t);if(P.fechado)return avisa();P.nq=DIR.q4(p*K);
    if(opc||ib){var g=Math.floor(t/60)*60,u=P.m[P.m.length-1],x=P.nq;if(u&&u[0]===g){u[1]=x;u[2]=Math.max(u[2],x);u[3]=Math.min(u[3],x)}else if(!u||g>u[0])P.m.push([g,x,x,x,x]);if(P.m.length>800)P.m.splice(0,120)}
    if(!mt)mt=setTimeout(function(){mt=0;cima();avisa()},250)}
  function minutos(f){return !opc&&!ib?0:f.hist(1,Math.floor(agora()/60)*60-(ib?30000:5400),ib?505:95).then(function(r){P.m=r.filter(function(b){return DIR.aberto(b[0])}).map(function(b){return [b[0],DIR.q4(b[4]*K),DIR.q4(b[2]*K),DIR.q4(b[3]*K),DIR.q4(b[1]*K)]})})}
  function liga(){var eu=++vez;solta();
    var tenta=function(i){var f=DIR.FONTES[i];if(!f)return Promise.reject(new Error('sem fonte'));return razao(f).then(function(r){return [f,r]}).catch(function(){return tenta(i+1)})};
    tenta(0).then(function(x){if(eu!==vez)return;F=x[0];K=x[1][0];return Promise.resolve(minutos(F)).then(function(){if(eu!==vez)return;tent=0;chega(x[1][1],agora());fio(eu,5)})})
      .catch(function(){if(eu!==vez)return;F=null;P.ok=false;avisa();setTimeout(function(){if(eu===vez&&!document.hidden)liga()},Math.min(120,15*Math.pow(2,tent++))*1000)})}
  function fio(eu,q){var f=F,c;try{c=w=new WebSocket(f.ws)}catch(e){return}var pg=f.ping&&setInterval(function(){if(c.readyState===1)c.send(JSON.stringify(f.ping))},25000);
    c.onopen=function(){if(f.meio){c.send(JSON.stringify({method:'subscribe',subscription:{type:'bbo',coin:'xyz:XYZ100'}}));if(opc)c.send(JSON.stringify({method:'subscribe',subscription:{type:'bbo',coin:SP}}))}};
    c.onmessage=function(m){if(eu!==vez)return;try{m=JSON.parse(m.data)}catch(e){return}if(f.meio){var b=f.meio(m);if(!b)return;if(m.data.coin===SP){P.sp=b[1];return}fala=agora();chega(b[1],b[0])}else{var k=f.le(m);if(k){fala=agora();chega(k[4],k[0])}}};
    c.onclose=function(){clearInterval(pg);if(eu===vez)setTimeout(function(){if(eu===vez&&!document.hidden)fio(eu,Math.min(60,q*2))},q*1000)}}
  function solta(){if(w){w.onclose=null;try{w.close()}catch(e){}w=null}}
  /* ligação calada: pede o preço à mão; ao fim de um minuto sem nada, começa de novo */
  setInterval(function(){var t=agora();if(document.hidden||!F)return;if(t-viu>40&&P.ok){P.ok=false;avisa()}if(t-viu>60){viu=t;return liga()}if(t-fala<8||t-pedido<4)return;pedido=t;var eu=vez;F.hist(1,Math.floor(t/60)*60-120,3).then(function(r){if(eu===vez&&r.length)chega(r[r.length-1][4],agora())}).catch(function(){})},1000);
  function sitio(){return J('hub.json').then(function(n){if(h&&n.updated===h.updated)return;h=n;DIR.fer=h.fer||{};if(K&&F)razao(F).then(function(r){K=r[0]}).catch(function(){});else if(!F)liga()}).catch(function(){})}
  sitio();setInterval(function(){if(!document.hidden)sitio()},120000);
  var foi=0;document.addEventListener('visibilitychange',function(){if(document.hidden){foi=agora();solta()}else if(h&&agora()-foi>1){sitio();liga()}});
})();
