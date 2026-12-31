/* Ao vivo: velas do NQ em direto e o gamma de cada strike refeito a cada segundo.
   O preço em tempo real do NQ é pago. Aqui usa-se um contrato aberto a toda a gente que copia o Nasdaq-100 (Hyperliquid) ou, se esse falhar, o QQQ (Binance),
   e acerta-se pelas velas verdadeiras do NQ que o site já tem. As velas de 5 e 15 minutos passam às verdadeiras a cada atualização do site. */
var VIVO=(function(){
  /* ---- horas: 18:00 de Nova Iorque é o minuto 0 da sessão ---- */
  function fuso(tz){var f=new Intl.DateTimeFormat('en-US',{timeZone:tz,hourCycle:'h23',year:'numeric',month:'numeric',day:'numeric',hour:'numeric',minute:'numeric'}),C={};
    return function(t){var h=Math.floor(t/3600);if(C[h]==null){var p={};f.formatToParts(new Date(h*36e5)).forEach(function(x){p[x.type]=+x.value});C[h]=Date.UTC(p.year,p.month-1,p.day,p.hour,p.minute)/1000-h*3600}return C[h]}}
  var oNY=fuso('America/New_York'),oLX=fuso('Europe/Lisbon'),DC={};
  function ses(t){var n=t+oNY(t)+21600,d=Math.floor(n/86400);return {d:DC[d]||(DC[d]=new Date(d*864e5).toISOString().slice(0,10)),m:(n-d*86400)/60,w:(d+4)%7}}
  function aberto(t){var s=ses(t);return s.w>0&&s.w<6&&s.m<1380}
  function q4(v){return Math.round(v*4)/4}
  function mediana(a){a=a.slice().sort(function(x,y){return x-y});return a[a.length>>1]}

  /* ---- de onde vem o preço. Barras: [segundos, abre, máx, mín, fecha] ---- */
  function pede(u,o){var c=new AbortController(),x=setTimeout(function(){c.abort()},9000);o=o||{};o.signal=c.signal;return fetch(u,o).then(function(r){if(!r.ok)throw new Error(r.status);return r.json()}).finally(function(){clearTimeout(x)})}
  var FONTES=[
    {nome:'contrato do Nasdaq-100 na Hyperliquid',hist:function(iv,de){return pede('https://api.hyperliquid.xyz/info',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({type:'candleSnapshot',req:{coin:'xyz:XYZ100',interval:iv+'m',startTime:de*1000,endTime:Date.now()}})}).then(function(r){return r.map(function(k){return [k.t/1000,+k.o,+k.h,+k.l,+k.c]})})},
      ws:'wss://api.hyperliquid.xyz/ws',ola:[{method:'subscribe',subscription:{type:'candle',coin:'xyz:XYZ100',interval:'1m'}},{method:'subscribe',subscription:{type:'bbo',coin:'xyz:XYZ100'}}],
      /* o meio entre quem compra e quem vende mexe muito mais vezes do que os negócios */
      meio:function(m){var d=m.channel==='bbo'&&m.data,b=d&&d.bbo;return b&&b[0]&&b[1]?[d.time/1000,(+b[0].px+ +b[1].px)/2]:null},ping:{method:'ping'},le:function(m){var k=m.channel==='candle'&&m.data;return k&&k.i==='1m'?[k.t/1000,+k.o,+k.h,+k.l,+k.c]:null}},
    {nome:'contrato do QQQ na Binance',hist:function(iv,de,n){n=n||1500;var o=[],vai=function(a){return pede('https://fapi.binance.com/fapi/v1/klines?symbol=QQQUSDT&interval='+iv+'m&startTime='+a*1000+'&limit='+n).then(function(r){r.forEach(function(k){o.push([k[0]/1000,+k[1],+k[2],+k[3],+k[4]])});return n===1500&&r.length===n&&o.length<9000?vai(o[o.length-1][0]+iv*60):o})};return vai(de)},
      ws:'wss://fstream.binance.com/market/ws/qqqusdt@kline_1m',le:function(m){m=m.data||m;var k=m.k;return k&&k.i==='1m'?[k.t/1000,+k.o,+k.h,+k.l,+k.c]:null}}];

  /* ---- o que o site sabe: velas verdadeiras do NQ, dias, contratos ---- */
  function site(R){var h=R.h,D=R.D,r=R.r,E=R.E,N=new Map(),lim=Date.parse(h.px_t)/1000-240,dias={},O=Opcoes(E,h),z4=(R.n||[]).reduce(function(a,x){a[x.d]=x.z;return a},{});
    (r.ant&&r.ant.bars||[]).concat(r.bars||[]).forEach(function(b){if(b[0]<=lim)N.set(b[0],b)});
    D.d.forEach(function(z){var a=O.fecho(z.d)/1000-23400;z.b.forEach(function(b){var t=a+b[0]*300;if(t<=lim)N.set(t,[t,b[1],b[2],b[3],b[4]])});
      dias[z.d]={d:z.d,f:z.f,fim:z.b.length&&z.d<h.day?a+(z.b[z.b.length-1][0]+1)*300:0,zg:z4[z.d]||null,k:z.c?z.c.k.map(function(k){return k[0]}):[],o:z.c?z.c.k.map(function(k){return k[1]}):[],u:z.c?z.c.e.map(function(e){return O.fecho(e)/1000}):[]}});
    /* no dia de hoje contam os contratos da tabela, até 7 dias, como nos níveis do site */
    var x=E.t.QQQ,q=dias[E.day],l7=new Date(Date.parse(E.day)+7*864e5).toISOString().slice(0,10),ix=x.exps.map(function(e,i){return i}).filter(function(i){return x.exps[i]<=l7}),g=h.gamma&&h.gamma.niveis;
    if(!q)q=dias[E.day]={d:E.day};q.f=E.f;q.fim=0;q.zg=g?g.zg:null;q.k=x.rows.map(function(l){return l[0]});q.o=x.rows.map(function(l){return ix.map(function(i){return l[1][i]})});q.u=ix.map(function(i){return O.fecho(x.exps[i])/1000});
    var L=Object.keys(dias).sort();return {h:h,E:E,O:O,D:D,N:N,dias:dias,L:L,hoje:E.day,ab:g&&g.fixo?{c:g.ck,p:g.pk}:null}}

  /* gamma de cada strike (milhões por 1%) com o QQQ em s, à hora t. Menos de 3 horas para o vencimento conta como 3, igual ao resto do site */
  function gammas(O,z,s,t){return z.k.map(function(K,i){var v=0,o=z.o[i];for(var j=0;j<z.u.length;j++)if(o[j]&&z.u[j]>t)v+=O.expo(s,K,o[j],z.u[j]*1000,t*1000,10800000,'g');return v/1e6})}
  /* call wall e put wall: a regra do niveis.py */
  function walls(z,G,s){var c=null,p=null,a=0,b=0;z.k.forEach(function(K,i){var d=K/s-1;if(d>.0005&&d<=.015&&G[i]>a){a=G[i];c=K}if(d<-.0005&&d>=-.015&&G[i]<b){b=G[i];p=K}});return [c,p]}

  /* quantos pontos de NQ vale o contrato em cada altura: mediana de uma hora das velas em que há os dois */
  function acerto(N,P5){var a=[];P5.forEach(function(b){var n=N.get(b[0]);if(n&&b[4])a.push([b[0],n[4]/b[4]])});if(!a.length)return null;var m=mediana(a.map(function(x){return x[1]}));a=a.filter(function(x){return Math.abs(x[1]/m-1)<.01});
    var T=a.map(function(x){return x[0]}),V=a.map(function(x,i){return mediana(a.slice(Math.max(0,i-6),i+7).map(function(y){return y[1]}))}),n=T.length,j=0,fim=mediana(a.slice(-12).map(function(x){return x[1]}));
    var f=function(t){if(t>=T[n-1])return fim;if(t<=T[0])return V[0];if(T[j]>t)j=0;while(T[j+1]<=t)j++;return V[j]+(V[j+1]-V[j])*(t-T[j])/(T[j+1]-T[j])};f.fim=fim;f.ate=T[n-1];f.n=n;return f}

  /* velas do gráfico: as do NQ quando existem, as do contrato acertadas quando não */
  function velas(S,P1,P5,k,iv,ny){var o=[],m=new Map(),de=S.L[0];
    if(iv<5)P1.forEach(function(b){m.set(b[0],k&&[b[0],b[1]*k(b[0]),b[2]*k(b[0]),b[3]*k(b[0]),b[4]*k(b[0])])});
    else{if(k)P5.forEach(function(b){var c=k(b[0]);m.set(b[0],[b[0],b[1]*c,b[2]*c,b[3]*c,b[4]*c])});S.N.forEach(function(b,t){m.set(t,b)})}
    Array.from(m.keys()).sort(function(a,b){return a-b}).forEach(function(t){var b=m.get(t),s=ses(t),z=S.dias[s.d];if(!b||s.w<1||s.w>5||s.m>=1380||s.d<de)return;if(ny&&(s.m<930||s.m>=1320))return;
      if(s.d<S.hoje&&(!z||z.fim&&s.m>=930&&t>=z.fim&&z.fim<S.O.fecho(s.d)/1000))return;      /* feriados e dias que fecharam mais cedo */
      var g=Math.floor(t/(iv*60))*iv*60,u=o[o.length-1];if(u&&u.t===g){u.high=Math.max(u.high,b[2]);u.low=Math.min(u.low,b[3]);u.close=b[4]}else o.push({t:g,time:g+oLX(g),open:b[1],high:b[2],low:b[3],close:b[4],d:s.d,m:s.m})});
    o.forEach(arruma);return o}
  function arruma(b){b.open=q4(b.open);b.high=q4(b.high);b.low=q4(b.low);b.close=q4(b.close)}
  return {ses:ses,aberto:aberto,q4:q4,FONTES:FONTES,site:site,gammas:gammas,walls:walls,acerto:acerto,velas:velas,oLX:oLX,mediana:mediana}})();

/* ---- desenho por cima das velas: faixas por strike, sessões, níveis e a escada à direita ---- */
function camadas(G){
  var cs=function(){G.cor={};['--p1','--ink','--mut','--line','--on','--of','--wl','--amb','--wash','--bull','--bear'].forEach(function(n){G.cor[n]=cssv(n)})};cs();
  function X(ts){var a=ts.logicalToCoordinate(0),b=ts.logicalToCoordinate(100);return a==null?null:{a:a,s:(b-a)/100}}
  function fundo(c,W,H,q){
    var ts=G.chart.timeScale(),x=X(ts),B=G.B,Y=function(v){return G.serie.priceToCoordinate(v)},C=G.cor;if(!x||!B.length)return;var R=ts.getVisibleLogicalRange(),i0=Math.max(0,Math.floor(R.from)-1),i1=Math.min(B.length-1,Math.ceil(R.to)+1),sn=function(v){return Math.round(v*q)/q};
    /* dias e sessões */
    if(G.op.s)G.cx.forEach(function(b){if(b.j<i0||b.i>i1)return;var l=x.a+(b.i-.5)*x.s,r=x.a+(b.j+.5)*x.s,a=Y(b.h)-4,e=Y(b.l)+4;c.globalAlpha=.035;c.fillStyle=C['--ink'];c.fillRect(l,a,r-l,e-a);c.globalAlpha=.2;c.strokeStyle=C['--ink'];c.lineWidth=1;c.strokeRect(sn(l)+.5/q,sn(a)+.5/q,r-l,e-a);
      if(r-Math.max(l,0)>44&&(a>46||l>150)){c.globalAlpha=.75;c.fillStyle=C['--mut'];c.font='600 10.5px Manrope,Arial';c.textAlign='left';c.fillText(b.n,Math.max(l,0)+4,a-5)}});
    c.globalAlpha=1;c.fillStyle=C['--line'];G.dd.forEach(function(i){if(i>=i0&&i<=i1)c.fillRect(sn(x.a+(i-.5)*x.s),0,1,H)});
    /* gamma: uma conta por vela em cada strike. Acende quando pesa; roxo quando é a wall dessa altura */
    if(G.op.g){var w=Math.max(1/q,x.s>=3.4?sn(x.s*.64):x.s+1/q),yc={};
      for(var i=i0;i<=i1;i++){var b=B[i],r=b.g,z=G.S.dias[b.d];if(!r||!z)continue;var ys=yc[b.d]||(yc[b.d]=z.k.map(function(K){return Y(K*z.f)})),mx=G.mx[b.d]||1,vs=G.ks[b.d]||[],xl=sn(x.a+i*x.s-w/2);
        for(var j=0;j<ys.length;j++){var y=ys[j],p=Math.abs(r[j])/mx,wl=z.k[j]===b.c||z.k[j]===b.p;if(y<-6||y>H+6||(!wl&&(vs[j]||0)<.2*mx))continue;var h=wl?4.5+p*2.5:2.5+p*2.5;c.fillStyle=C[wl?'--wl':r[j]<0?'--of':'--on'];
          if(p>.45){c.globalAlpha=(p-.45)*.34;c.fillRect(xl,y-h*1.6,w,h*3.2)}
          c.globalAlpha=Math.min(1,wl?.42+p*.6:.2+Math.pow(p,1.25)*.9);c.fillRect(xl,sn(y-h/2),w,sn(h))}
        if(z.zg&&(i%Math.ceil(5/x.s)===0)){y=Y(z.zg);c.globalAlpha=.62;c.fillStyle=C['--ink'];c.fillRect(sn(xl+w/2-1),sn(y-1),2,2)}}}
    c.globalAlpha=1}
  function frente(c,W,H,q){
    var ts=G.chart.timeScale(),x=X(ts),B=G.B,C=G.cor,Y=function(v){return G.serie.priceToCoordinate(v)},sm=W<520;if(!x||!B.length)return;var xr=W-G.LW;
    /* liquidez por tirar: a linha aqui, o nome no eixo dos preços */
    if(G.op.n)G.lq.forEach(function(l){var y=Y(l.v),x0=l.i==null?0:Math.max(0,x.a+l.i*x.s);if(y<4||y>H-2||x0>xr)return;c.globalAlpha=l.n?.6:.34;c.fillStyle=C['--ink'];c.fillRect(x0,Math.round(y*q)/q,xr-x0,1/q*(q>1?1.5:1));if(l.i!=null&&x0>0){c.beginPath();c.arc(x0,y,2,0,7);c.fill()}});
    if(!G.op.e||!G.L)return;
    /* escada: o que cada strike pesa agora. Para a direita trava, para a esquerda acelera */
    var L=G.L,f=G.S.E.f,lw=G.LW,nx=xr+(sm?34:lw*.36),a1=nx+(sm?14:17),mD=W-a1-4,mE=nx-(sm?14:17)-xr-(sm?0:14),dy=Math.abs(Y(f*600)-Y(f*601)),ps=dy>=13?1:dy>=6.5?2:dy>=2.7?5:10,al=Math.max(2,Math.min(sm?5:7,dy*.45));
    c.globalAlpha=.86;c.fillStyle=C['--p1'];c.fillRect(xr,0,lw,H);c.globalAlpha=1;c.textBaseline='middle';
    var fora={},c0=6,c1=H-6;[[L.c,'C'],[L.p,'P']].forEach(function(w){var y=w[0]&&Y(w[0]*f);if(w[0]&&(y<6||y>H-6)){fora[w[1]]=[w[0],y];if(y<6)c0=22;else c1=H-22}});
    L.k.forEach(function(K,i){var y=Y(K*f),v=L.g[i],p=Math.abs(v)/L.mx,tg=K===L.c?'C':K===L.p?'P':'',m=K===L.m;if(y<c0||y>c1||al<2.4&&p<.05)return;
      c.globalAlpha=.16+.84*Math.pow(p,.75);c.fillStyle=C[tg?'--wl':v<0?'--of':'--on'];var n=Math.max(2,p*(v<0?mE:mD));c.fillRect(v<0?nx-(sm?14:17)-n:a1,Math.round((y-al/2)*q)/q,n,al);
      if(K%ps===0||tg||m){c.globalAlpha=1;c.textAlign='center';c.font=(tg||m||p>.5?'750 ':'550 ')+(sm?'10.5px':'11.5px')+' Manrope,Arial';c.fillStyle=C[tg?'--wl':p>.35||m?'--ink':'--mut'];c.fillText(nf(K),nx,y+.5)}
      if(tg||m){c.globalAlpha=1;c.font='800 '+(sm?'9.5px':'11px')+' Manrope,Arial';c.textAlign='left';c.fillStyle=C[tg?'--wl':'--amb'];c.fillText(tg+(m?'M':''),v>=0?xr+(sm?3:8):a1+2,y+.5)}});
    c.font='750 '+(sm?'10px':'11.5px')+' Manrope,Arial';c.fillStyle=C['--wl'];c.textAlign='center';c.globalAlpha=1;['C','P'].forEach(function(t){var o=fora[t];if(o)c.fillText((o[1]<6?'↑ ':'↓ ')+t+' '+nf(o[0]),nx,o[1]<6?10:H-10)});c.textBaseline='alphabetic'}
  var vista=function(z,fn){return {zOrder:function(){return z},renderer:function(){return {draw:function(t){t.useMediaCoordinateSpace(function(s){var c=s.context;c.save();fn(c,s.mediaSize.width,s.mediaSize.height,window.devicePixelRatio||1);c.restore()})}}}}},V=[vista('bottom',fundo),vista('top',frente)],
    eixo=function(y,t,cor,bg){return {coordinate:function(){return y},text:function(){return t},textColor:function(){return cor},backColor:function(){return bg},tickVisible:function(){return false}}},
    /* no eixo: quanto falta para a vela fechar, por baixo do preço, e o nome de cada nível onde couber */
    eixos=function(){var b=G.B[G.B.length-1],o=[],oc=[],C=G.cor;if(!b)return o;var y=G.serie.priceToCoordinate(b.close);oc.push(y);if(G.falta){o.push(eixo(y+19,G.falta+'\u2003\u2003',C['--mut'],C['--p1']));oc.push(y+19)}
      if(G.op.n)G.lq.slice().sort(function(a,b){return a.o-b.o}).forEach(function(l){if(!l.n)return;var v=G.serie.priceToCoordinate(l.v);if(v<8||v>G.H-8||oc.some(function(k){return Math.abs(k-v)<18}))return;oc.push(v);o.push(eixo(v,G.W<520?l.n+(l.n.length<6?'\u2003\u2003':''):l.n+' '+pt(l.v),C['--ink'],C['--wash']))});return o};
  return {cores:cs,attached:function(p){G.pinta=p.requestUpdate},paneViews:function(){return V},priceAxisViews:eixos}}
