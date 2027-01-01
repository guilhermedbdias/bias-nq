/* Risco: contas usadas pela página Risco e pelo aviso de todas as páginas */
(function(){
var RK='plano-risco';      // o prefixo plano- faz com que sincronize entre aparelhos
var RDEF={risco:200,stop:40,alvo:3000,dd:2000,dia:1000,trail:1,win:40,rr:2,tpd:2,maxL:2,maxT:3,cons:0};
function rCfg(){var c={};try{c=JSON.parse(localStorage.getItem(RK))||{}}catch(e){}var o={};Object.keys(RDEF).forEach(function(k){o[k]=c[k]!=null&&isFinite(c[k])?+c[k]:RDEF[k]});o.on=!!c.on;return o}
function rSave(c){try{localStorage.setItem(RK,JSON.stringify(c))}catch(e){}}
function jDays(){try{return (JSON.parse(localStorage.getItem('nqj'))||{}).days||{}}catch(e){return {}}}
function dKey(d){d=d||new Date();return d.getFullYear()+'-'+('0'+(d.getMonth()+1)).slice(-2)+'-'+('0'+d.getDate()).slice(-2)}
function jPnl(t){var v=parseFloat(t.pnl);return isNaN(v)?null:v}
function jPts(t){var a=parseFloat(t.entry),b=parseFloat(t.exit);if(!isNaN(a)&&!isNaN(b))return t.dir==='Short'?a-b:b-a;var q=parseFloat(t.qty),p=jPnl(t);return q>0&&p?p/(q*(t.inst==='MNQ'?2:20)):null}
function jR(t){var p=jPts(t),s=parseFloat(t.sl);return p===null||!(s>0)?null:p/s}
/* trades de um dia por ordem de hora */
function jTrades(x){return (x&&x.trades||[]).slice().sort(function(a,b){return String(a.hora||'99').localeCompare(String(b.hora||'99'))})}
/* estado de hoje: perdas, trades e o pior resultado por conta */
function rHoje(c,days,key){
  var T=jTrades(days[key]),ac={},L=0;
  T.forEach(function(t){var p=jPnl(t)||0,a=(t.firm||'')+'|'+(t.phase||'');ac[a]=(ac[a]||0)+p;if(p<0)L++});
  var w=Object.keys(ac).map(function(k){return ac[k]}),pior=w.length?Math.min.apply(0,w):0,m=[];
  if(c.maxL>0&&L>=c.maxL)m.push(L+(L===1?' perda':' perdas'));
  if(c.maxT>0&&T.length>=c.maxT)m.push(T.length+(T.length===1?' trade':' trades'));
  if(c.dia>0&&pior<=-c.dia)m.push('−$'+Math.round(-pior)+' numa conta');
  return {n:T.length,L:L,pior:pior,stop:m.length>0,m:m,resta:c.dia>0?Math.max(0,c.dia+Math.min(0,pior)):null}}
function rng(a){return function(){a|=0;a=a+0x6D2B79F5|0;var t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return ((t^t>>>14)>>>0)/4294967296}}
/* simula a conta: passa se chegar ao alvo, rebenta se tocar na perda máxima */
function rSim(c,risco,N){
  var r=rng(7),pass=0,bust=0,dias=[],w=c.win/100;N=N||4000;
  for(var i=0;i<N;i++){var b=0,pk=0,fl=-c.dd,fim=0;
    for(var d=1;d<=250&&!fim;d++){var dp=0,L=0;
      for(var j=0;j<c.tpd;j++){var x=r()<w?risco*c.rr:-risco;b+=x;dp+=x;if(x<0)L++;
        if(b<=fl){fim=-1;break}if(b>=c.alvo){fim=1;break}
        if(c.dia>0&&dp<=-c.dia||c.maxL>0&&L>=c.maxL)break}
      if(!fim&&c.trail){pk=Math.max(pk,b);fl=Math.min(0,Math.max(fl,pk-c.dd))}}
    if(fim>0){pass++;dias.push(d-1)}else if(fim<0)bust++}
  dias.sort(function(a,b){return a-b});
  return {pass:pass/N,bust:bust/N,dias:dias.length?dias[dias.length>>1]:null}}
/* maior série de perdas que é normal apanhar em n trades */
function rSerie(win,n){var r=rng(3),o=[];for(var i=0;i<3000;i++){var m=0,k=0;for(var j=0;j<n;j++){if(r()<win/100)k=0;else if(++k>m)m=k}o.push(m)}o.sort(function(a,b){return a-b});return [o[1500],o[2700]]}
/* percentagem de entradas ao acaso em que um stop de s pontos é tocado em 30 minutos */
function rNoise(H,h,s){var S=H.stops,p=h.p;if(s<=S[0])return p[0];for(var i=1;i<S.length;i++)if(s<=S[i])return Math.round(p[i-1]+(p[i]-p[i-1])*(s-S[i-1])/(S[i]-S[i-1]));return p[p.length-1]}
if(/^(risco|verificar|entrar|vivo|plano|index)$/.test(PAGE))Object.assign(window,{rCfg:rCfg,rSave:rSave,jDays:jDays,dKey:dKey,jPnl:jPnl,jR:jR,jTrades:jTrades,rHoje:rHoje,rSim:rSim,rSerie:rSerie,rNoise:rNoise});
/* aviso no topo: limite do dia e notícias fortes */
  var ev=[],el,hb=null;
  /* na sessão os dados saem de 30 em 30 minutos: com mais de 50 minutos, pararam */
  function parado(){
    if(!hb)return false;var z={timeZone:'America/New_York'},n=new Date(new Date().toLocaleString('en-US',z)),m=n.getHours()*60+n.getMinutes(),d=new Date().toLocaleDateString('sv-SE',z);
    return n.getDay()%6>0&&hb.day<=d&&m>=300&&m<(hb.day===d?hb.close_m-360:960)&&Date.now()-new Date(hb.updated)>50*6e4}
  function hub(){if(!document.hidden)J('hub.json').then(function(x){hb=x;show()}).catch(function(){})}
  function show(){
    var m='',c=rCfg(),h=rHoje(c,jDays(),dKey()),now=Date.now();
    if(c.on&&h.stop)m='<div class="alerta pare"><b>Pára por hoje.</b> Chegaste ao teu limite: '+h.m.join(', ')+'.</div>';
    ev.forEach(function(e){var t=new Date(e.t)-now;if(e.imp>=3&&t<20*6e4&&t>-5*6e4)m+='<div class="alerta"><b>'+(t>0?'Notícia forte às '+hm(e.t):'Notícia forte agora')+':</b> '+esc(e.name)+'. Espera que saia antes de entrares.</div>'});
    if(!el){el=document.createElement('div');el.setAttribute('role','status');document.querySelector('.head').appendChild(el)}
    if(parado())m+='<div class="alerta"><b>Dados parados desde as '+hm(hb.updated)+(lx(hb.updated)!==lx(Date.now())?' de '+dday(lx(hb.updated),{day:'numeric',month:'long'}):'')+'.</b> A atualização automática falhou: o bias, o gamma e o VIX não são de agora.</div>';
    if(el.innerHTML!==m)el.innerHTML=m}
  window.rAviso=show;show();setInterval(show,30000);hub();setInterval(hub,120000);
  J('calendar.json').then(function(x){ev=x;show()}).catch(function(){})
})();
