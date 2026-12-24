/* NQ Hub · partes comuns a todas as páginas */
var MENU=[['NQ',[['index','Hoje'],['zonas','Zonas'],['gamma','Gamma'],['escada','Escada'],['mercado','Mercado']]],['Preparar',[['tda','TDA'],['modelo','Modelo'],['ciclos','Ciclos AMD'],['xos','Apostles + XOS'],['plano','Plano'],['risco','Risco']]],['Registo',[['journal','Journal'],['recap','Semana']]],['Cripto',[['cripto','Preços e notícias'],['mesa','Mesa'],['robo','Robô']]],['Ferramentas',[['indicadores','Indicadores'],['verificar','Verificar resultados'],['metodo','Método']]]];
var PAGE=document.body.dataset.p;
var SHORT={ONH:'ONH',ONL:'ONL',HOD:'Máx. hoje',LOD:'Mín. hoje',ASH:'Ásia máx.',ASL:'Ásia mín.',LOH:'Londres máx.',LOL:'Londres mín.',PDH:'PDH',PDL:'PDL',PDC:'Fecho',POC:'POC',VAH:'VAH',VAL:'VAL',PWH:'PWH',PWL:'PWL',H5:'Máx. 5d',L5:'Mín. 5d',H20:'Máx. 20d',L20:'Mín. 20d',WOPEN:'Ab. semana',DOPEN:'Abertura',MOPEN:'00h NY',CW:'Call wall',PW:'Put wall',ZG:'Zero gamma',GX:'Gamma'};
var LONG={ONH:'máximo overnight',ONL:'mínimo overnight',HOD:'máximo da sessão',LOD:'mínimo da sessão',PDH:'PDH',PDL:'PDL',PWH:'PWH',PWL:'PWL',ASH:'máximo da Ásia',ASL:'mínimo da Ásia',LOH:'máximo de Londres',LOL:'mínimo de Londres',H5:'máximo de 5 dias',L5:'mínimo de 5 dias',H20:'máximo de 20 dias',L20:'mínimo de 20 dias'};
var WEIGHT=['PDH','PDL','ONH','ONL','HOD','LOD','PWH','PWL','H20','L20','H5','L5','POC','CW','PW','ZG','VAH','VAL','GX','ASH','ASL','LOH','LOL','PDC','MOPEN','DOPEN','WOPEN'];
var LIQ=['ONH','ONL','HOD','LOD','PDH','PDL','PWH','PWL','H5','L5','H20','L20'];

function $(id){return document.getElementById(id)}
function esc(s){return String(s==null?'':s).replace(/[&<>"]/g,function(c){return {'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c]})}
function nf(v,d){return Number(v).toLocaleString('pt-PT',{minimumFractionDigits:d||0,maximumFractionDigits:d||0})}
function pt(v){return nf(Math.round(v))}
function sgn(v){v=Math.round(v);return (v>0?'+':v<0?'−':'')+nf(Math.abs(v))}
function hm(t){return new Date(t).toLocaleTimeString('pt-PT',{hour:'2-digit',minute:'2-digit',timeZone:'Europe/Lisbon'})}
function dday(s,o){return new Date(s+'T12:00:00').toLocaleDateString('pt-PT',o||{weekday:'long',day:'numeric',month:'long'})}
function lx(t){return new Date(t).toLocaleDateString('sv-SE',{timeZone:'Europe/Lisbon'})}
function J(f){return fetch('data/'+f+'?'+Math.floor(Date.now()/60000)).then(function(r){if(!r.ok)throw new Error(f);return r.json()})}
function cap(s){return s.charAt(0).toUpperCase()+s.slice(1)}
function short(k){var o=k.slice().sort(function(a,b){return WEIGHT.indexOf(a)-WEIGHT.indexOf(b)}).map(function(x){return SHORT[x]||x});return o.filter(function(x,i){return o.indexOf(x)===i})}

/* menu à esquerda, cabeçalho e rodapé */
(function(){
  var R=document.documentElement,wide=matchMedia('(min-width:1000px)'),K='nqmenu',get=function(){try{return localStorage.getItem(K)}catch(e){return null}};
  var ic='<svg viewBox="0 0 20 20" aria-hidden="true"><rect x="2.5" y="3.5" width="15" height="13" rx="2" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M7.5 3.5v13" stroke="currentColor" stroke-width="1.5"/></svg>';
  var hd=document.createElement('div');hd.className='head';
  hd.innerHTML='<header class="bar"><button class="mb" id="mb" type="button" aria-controls="side" aria-label="Menu">'+ic+'</button><a class="logo" href="index.html?v=21">NQ Hub</a><span class="tick" id="tick"></span></header>';
  document.body.insertBefore(hd,document.body.firstChild);
  var sd=document.createElement('aside');sd.className='side';sd.id='side';
  sd.innerHTML='<div class="sh"><a class="logo" href="index.html?v=21">NQ Hub</a><button class="mb" id="mx" type="button" aria-label="Fechar o menu">'+ic+'</button></div><nav aria-label="Páginas">'+MENU.map(function(g){return '<div class="sg"><p>'+g[0]+'</p>'+g[1].map(function(p){return '<a href="'+p[0]+'.html?v=21"'+(p[0]===PAGE?' class="on" aria-current="page"':'')+'>'+p[1]+'</a>'}).join('')+'</div>'}).join('')+'</nav>';
  document.body.insertBefore(sd,document.body.firstChild);
  var sc=document.createElement('div');sc.className='scrim';document.body.appendChild(sc);
  var ft=document.createElement('footer');
  ft.innerHTML='<p>Probabilidades medidas no passado. Não são garantias nem aconselhamento financeiro.</p><button class="txt" id="sync" type="button" hidden></button>';
  document.body.appendChild(ft);
  var mb=$('mb'),open=function(){return R.classList.contains('menu')};
  function set(v,user){R.classList.toggle('menu',v);sd.inert=!v;mb.setAttribute('aria-expanded',v);sc.hidden=wide.matches;if(user&&wide.matches)try{localStorage.setItem(K,v?'1':'0')}catch(e){}
    if(user){if(v)(sd.querySelector('.on')||sd.querySelector('a')).focus({preventScroll:true});else mb.focus({preventScroll:true})}}
  mb.onclick=function(){set(!open(),true)};$('mx').onclick=sc.onclick=function(){set(false,true)};
  document.addEventListener('keydown',function(e){if(e.key==='Escape'&&open()&&!wide.matches)set(false,true)});
  var ini=function(){set(wide.matches&&get()!=='0')};wide.addEventListener('change',ini);ini();
  requestAnimationFrame(function(){requestAnimationFrame(function(){R.classList.add('mov')})});
})();
/* aviso de limites e notícias em todas as páginas; Gamma e Zonas recarregam quando há dados novos */
(function(){
  if(PAGE!=='risco'&&PAGE!=='verificar'){var sc=document.createElement('script');sc.src='risco.js?v=21';document.body.appendChild(sc)}
  if(['gamma','zonas','escada'].indexOf(PAGE)<0)return;
  var u=null,ver=function(){if(document.hidden)return;J('hub.json').then(function(h){if(u===null)u=h.updated;else if(h.updated!==u)location.reload()}).catch(function(){})};
  ver();setInterval(ver,120000);document.addEventListener('visibilitychange',ver);
})();
function tick(h){$('tick').innerHTML='<b>'+nf(h.px,2)+'</b> <span class="mut">às '+hm(h.px_t)+'</span>'}
function fail(){$('app').innerHTML='<h1>Sem dados</h1><p class="lead">Não consegui ler os dados agora. Recarrega a página daqui a um minuto.</p>'}

/* ---- modelo no browser: igual ao hub.py, para recalcular com o preço em direto ---- */
function interp(x,xs,ys){if(x<=xs[0])return ys[0];for(var i=1;i<xs.length;i++)if(x<=xs[i]){var d=xs[i]-xs[i-1];return d?ys[i-1]+(ys[i]-ys[i-1])*(x-xs[i-1])/d:ys[i]}return ys[ys.length-1]}
var Q101=[];for(var _i=0;_i<101;_i++)Q101.push(_i/100);
function nyMin(at){var p={};new Intl.DateTimeFormat('en-US',{timeZone:'America/New_York',hourCycle:'h23',year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit'}).formatToParts(at).forEach(function(x){p[x.type]=+x.value});
  var d=new Date(Date.UTC(p.year,p.month-1,p.day,p.hour+6,p.minute));return {day:d.toISOString().slice(0,10),m:d.getUTCHours()*60+d.getUTCMinutes()}}
function touchP(v,p,rh,g){var z=(v-p)/rh;return Math.round((1-interp(Math.abs(z),z>0?g.qu:g.qd,Q101))*100)}
function recalc(h,G,p,at){
  var n=nyMin(at||new Date()),m=n.day===h.day&&n.m>=h.m&&n.m<h.close_m?n.m:h.m,f=h.feat,ks=Object.keys(G).map(Number).sort(function(a,b){return a-b});
  var mm=Math.max(m+1320-h.close_m,ks[0]),t=ks.filter(function(k){return k<=mm}).pop(),g=G[t],hs=Math.max(f[5],p),ls=Math.min(f[6],p);
  var x=[Math.log(f[0]/p),Math.log(f[1]/p),Math.log(f[2]/p),Math.log(f[3]/100),Math.log(f[4]/100),Math.log(Math.max(hs-ls,p*5e-4)/p),f[7]===0?1:0,f[7]===4?1:0];
  var rh=Math.exp(x.reduce(function(s,v,i){return s+v*g.b[i]},g.b0))*p,L=h.liq,md=.08*rh,o=JSON.parse(JSON.stringify(h));
  var ok=function(u,d){return u in L&&d in L&&L[u]-p>md&&p-L[d]>md},pr=['HOD' in L?['HOD','LOD']:['ONH','ONL']];
  if(m<480)pr.unshift(['PDH','PDL']);else pr.push(['PDH','PDL']);
  var k=pr.filter(function(a){return ok(a[0],a[1])})[0];
  if(!k){var up=LIQ.filter(function(q){return q in L&&L[q]-p>md}).sort(function(a,b){return L[a]-L[b]}),dn=LIQ.filter(function(q){return q in L&&p-L[q]>md}).sort(function(a,b){return L[b]-L[a]});k=up.length&&dn.length&&Math.min(1-interp((L[up[0]]-p)/rh,g.qu,Q101),1-interp((p-L[dn[0]])/rh,g.qd,Q101))>=.1?[up[0],dn[0]]:null}
  var sd=function(u,d){return (p-L[d])/(L[u]-L[d])},c=null;
  if(k&&Math.max(1-interp((L[k[0]]-p)/rh,g.qu,Q101),1-interp((p-L[k[1]])/rh,g.qd,Q101))<.3)k=null;
  if(k){var s=sd(k[0],k[1]);c={side:s>=.6?'cima':s<=.4?'baixo':'dividido',p:Math.round(Math.max(s,1-s)*100),p_up:Math.round(s*100),
    up:{k:k[0],v:L[k[0]],touch:touchP(L[k[0]],p,rh,g)},dn:{k:k[1],v:L[k[1]],touch:touchP(L[k[1]],p,rh,g)}};
    if(k[0]!=='PDH'&&L.PDL<p&&p<L.PDH){c.pd=Math.round(sd('PDH','PDL')*100);c.agree=c.side==='dividido'||(c.pd>40&&c.pd<60)?null:(c.pd>50)===(c.side==='cima')}}
  o.bias=c;o.px=p;o.rh=Math.round(rh);o.live=true;
  o.levels.forEach(function(z){z.p=touchP(z.v,p,rh,g)});
  o.zones.forEach(function(z){var v=p>z.hi?z.hi:p<z.lo?z.lo:p;z.p=touchP(v,p,rh,g);z.d=Math.round(v-p);z.here=z.lo-.04*rh<=p&&p<=z.hi+.04*rh});
  var q=function(a,fr,sg){return p+sg*rh*interp(fr,Q101,a)};
  o.range.exp=g.qr.map(function(v){return Math.round(rh*v)});
  o.range.hi=[.25,.5,.75].map(function(v){return q(g.qu,v,1)});o.range.lo=[.25,.5,.75].map(function(v){return q(g.qd,v,-1)});
  return o}

/* comportamento medido de uma zona */
function behave(z,L){
  var has=function(k){return z.k.indexOf(k)>=0},f=function(k){return L.filter(function(x){return x.k===k})[0]},x;
  if(has('POC')&&(x=f('POC')))return ['Segura um pouco mais','voltou para trás em '+nf(x.hold)+'% dos toques; um preço ao acaso, '+nf(x.rnd)+'%'];
  var b=has('PWL')?'PWL':has('PDL')?'PDL':null;
  if(b&&(x=f(b)))return ['Rompe um pouco mais','só segurou em '+nf(x.hold)+'% dos toques; um preço ao acaso, '+nf(x.rnd)+'%'];
  if(z.k.every(function(k){return ['CW','PW','ZG','GX'].indexOf(k)>=0}))return ['Por testar','ainda não há histórico de gamma suficiente'];
  return ['Igual ao acaso','']}
function zoneTable(h,Z,full){
  var px='<tr class="px"><td class="r">'+nf(h.px,2)+'</td><td>Preço'+(h.live?' que escreveste':' às '+hm(h.px_t))+'</td><td></td><td></td>'+(full?'<td class="offm"></td>':'')+'</tr>',done=false,b=h.bias,tb='';
  Z.forEach(function(z){
    if(!done&&(z.hi+z.lo)/2<h.px){tb+=px;done=true}
    var key=b&&(z.k.indexOf(b.up.k)>=0||z.k.indexOf(b.dn.k)>=0),be=full?behave(z,h.levels):null;
    tb+='<tr class="'+(key?'pair ':'')+(z.taken?'off':'')+'"><td class="r">'+(Math.round(z.hi)===Math.round(z.lo)?pt(z.hi):pt(z.hi)+'<br>'+pt(z.lo))+'</td><td>'+z.names.map(function(x,i){return [WEIGHT.indexOf(z.k[i]),x]}).sort(function(a,b){return a[0]-b[0]}).map(function(x){return x[1]}).filter(function(x,i,a){return a.indexOf(x)===i}).map(esc).join(', ')+(z.taken?' <span class="n">já tocado hoje</span>':'')+(full&&be[1]?'<span class="n onm">'+be[0]+'. '+cap(be[1])+'</span>':'')+'</td><td class="r">'+(z.d?sgn(z.d):'0')+'</td><td>'+(z.here?'<span class="n">o preço está aqui</span>':'<span class="pb"><span class="num">'+z.p+'%</span><u class="hm"><i style="width:'+z.p+'%"></i></u></span>')+'</td>'+(full?'<td class="offm">'+be[0]+(be[1]?'<br><span class="n">'+cap(be[1])+'</span>':'')+'</td>':'')+'</tr>'});
  if(!done)tb+=px;
  return '<div class="scroll"><table class="zt"><thead><tr><th class="r">Preço</th><th>Zona</th><th class="r">Pontos</th><th>Toque até às '+h.close+'</th>'+(full?'<th class="offm">O que fez no passado</th>':'')+'</tr></thead><tbody>'+tb+'</tbody></table></div>'}

/* ---- gráficos ---- */
function onSize(el,draw){var w=0;new ResizeObserver(function(){if(el.clientWidth>150&&el.clientWidth!==w){w=el.clientWidth;draw(w)}}).observe(el)}
function T(x,y,s,a,c){return '<text x="'+x+'" y="'+y+'"'+(a?' text-anchor="'+a+'"':'')+(c?' class="'+c+'"':'')+'>'+esc(s)+'</text>'}
function Ln(x1,y1,x2,y2,c,w,x){return '<line x1="'+x1+'" y1="'+y1+'" x2="'+x2+'" y2="'+y2+'" stroke="'+c+'" stroke-width="'+(w||1)+'"'+(x||'')+'/>'}
function tipAt(tip,el,x,y,html){tip.innerHTML=html;tip.style.display='block';var w=tip.offsetWidth;tip.style.left=Math.max(0,Math.min(x+14+w>el.clientWidth?x-w-14:x+14,el.clientWidth-w))+'px';tip.style.top=Math.max(0,y-tip.offsetHeight-10)+'px'}
var nyF=new Intl.DateTimeFormat('en-US',{timeZone:'America/New_York',hourCycle:'h23',hour:'2-digit',minute:'2-digit'});
function priceChart(el,get){
  function draw(W){
    var h=get(),sm=W<620,H=sm?390:500,gut=sm?112:168,fut=sm?44:112,top=24,bot=8,B=h.bars.slice(sm?-58:-164),n=B.length,pw=W-gut-fut,st=pw/n,b=h.bias,R=h.range;
    var lo=Math.min.apply(0,B.map(function(x){return x[3]}).concat([R.lo[2],h.px])),hi=Math.max.apply(0,B.map(function(x){return x[2]}).concat([R.hi[2],h.px]));
    if(b){lo=Math.min(lo,b.dn.v);hi=Math.max(hi,b.up.v)}
    var pad=(hi-lo)*.03;lo-=pad;hi+=pad;
    var y=function(v){return top+(hi-v)/(hi-lo)*(H-top-bot)},x=function(i){return (i+.5)*st},xr=W-gut,x0=pw,s='',yp=y(h.px);
    [[2,.07],[1,.10]].forEach(function(q){s+='<path d="M'+x0+' '+yp+'L'+xr+' '+y(R.hi[q[0]])+'V'+y(R.lo[q[0]])+'Z" fill="var(--ink)" opacity="'+q[1]+'"/>'});
    var last=-99;B.forEach(function(q,i){var t=nyF.format(new Date(q[0]*1000)),nm={'19:00':'Ásia','02:00':'Londres','09:30':'NY'}[t];if(nm){s+=Ln(x(i)-st/2,top-6,x(i)-st/2,H-bot,'var(--line)');if(x(i)-last>46){s+=T(x(i)-st/2+4,12,nm);last=x(i)}}});
    var Z=h.zones.filter(function(z){return z.lo<hi&&z.hi>lo}),lab=[];
    Z.forEach(function(z){var up=b&&z.k.indexOf(b.up.k)>=0,dn=b&&z.k.indexOf(b.dn.k)>=0,gm=z.gamma&&z.k.every(function(k){return ['CW','PW','ZG','GX'].indexOf(k)>=0}),c=up?'var(--bull)':dn?'var(--bear)':gm?'var(--gam)':'var(--mut)';
      var a=y(z.hi),d=y(z.lo);if(d-a>2)s+='<rect x="0" y="'+a+'" width="'+xr+'" height="'+(d-a)+'" fill="'+c+'" opacity=".13"/>';
      if(up||dn){var vv=up?b.up.v:b.dn.v;s+=Ln(0,y(vv),xr,y(vv),c,2)}else s+=Ln(0,(a+d)/2,xr,(a+d)/2,c,1,d-a>2?' opacity="0"':' opacity=".6"');
      var nm=short(z.k),mx=sm||nm.slice(0,2).join(', ').length>17?1:2;lab.push({y:up?y(b.up.v):dn?y(b.dn.v):(a+d)/2,t:pt(up?b.up.v:dn?b.dn.v:(z.hi+z.lo)/2),n:nm.slice(0,mx).join(', ')+(nm.length>mx?' +'+(nm.length-mx):''),b:up||dn,c:c})});
    var bw=Math.max(1.5,st*.62);
    B.forEach(function(q,i){var u=q[4]>=q[1],c=u?'var(--bull)':'var(--bear)',a=y(Math.max(q[1],q[4])),d=y(Math.min(q[1],q[4]));s+=Ln(x(i),y(q[2]),x(i),y(q[3]),c)+'<rect x="'+(x(i)-bw/2)+'" y="'+a+'" width="'+bw+'" height="'+Math.max(1,d-a)+'" fill="'+c+'"/>'});
    s+=Ln(0,yp,xr,yp,'var(--ink)',1,' stroke-dasharray="2 3"');
    lab.push({y:yp,px:1,t:nf(h.px,sm?0:2)});lab.sort(function(a,c){return a.y-c.y});
    var g=17,i;for(i=0;i<lab.length;i++)lab[i].q=lab[i].y;
    for(var it=0;it<60;it++)for(i=1;i<lab.length;i++){var ov=g-(lab[i].q-lab[i-1].q);if(ov>0){lab[i].q+=ov/2;lab[i-1].q-=ov/2}}
    for(i=0;i<lab.length;i++)lab[i].q=Math.max(lab[i].q,top+i*g-6);for(i=lab.length-1;i>=0;i--)lab[i].q=Math.min(lab[i].q,H-6-(lab.length-1-i)*g);
    lab.forEach(function(l){var X=xr+12;s+='<path d="M'+xr+' '+l.y+'L'+(X-3)+' '+l.q+'" stroke="'+(l.c||'var(--ink)')+'" fill="none"/>';
      if(l.px)s+='<rect x="'+(X-3)+'" y="'+(l.q-8.5)+'" width="'+(sm?50:68)+'" height="17" fill="var(--ink)"/><text x="'+(X+2)+'" y="'+(l.q+4.5)+'" style="fill:var(--bg);font-weight:650">'+l.t+'</text>';
      else s+=T(X,l.q+4.5,l.t,'','k'+(l.b?' b':''))+T(X+(sm?43:46),l.q+4.5,l.n,'',l.b?'k b':'')});
    s+='<g id="ch"></g>';
    el.innerHTML='<svg height="'+H+'" viewBox="0 0 '+W+' '+H+'" role="img" aria-label="Velas de 15 minutos do NQ com as zonas do dia">'+s+'</svg><div class="tip"></div>';
    var svg=el.firstChild,tip=el.lastChild,ch=svg.querySelector('#ch');
    svg.onpointermove=function(e){var r=svg.getBoundingClientRect(),mx=e.clientX-r.left,my=e.clientY-r.top;if(mx>xr){svg.onpointerleave();return}
      var j=Math.min(n-1,Math.max(0,Math.floor(mx/st))),q=B[j],v=hi-(my-top)/(H-top-bot)*(hi-lo);
      ch.innerHTML=(mx<pw?Ln(x(j),top,x(j),H-bot,'var(--mut)'):'')+Ln(0,my,xr,my,'var(--mut)');
      tipAt(tip,el,mx,my,'<b>'+pt(v)+'</b> ('+sgn(v-h.px)+' pts)'+(mx<pw?'<br>'+new Date(q[0]*1000).toLocaleDateString('pt-PT',{day:'numeric',month:'short',timeZone:'Europe/Lisbon'})+', '+hm(q[0]*1000)+'<br>Máx. '+pt(q[2])+' · Mín. '+pt(q[3])+'<br>Abriu '+pt(q[1])+' · Fechou '+pt(q[4]):''))};
    svg.onpointerleave=function(){tip.style.display='none';ch.innerHTML=''}}
  onSize(el,draw);return function(){draw(el.clientWidth)}}
function railChart(el,get){
  function draw(W){
    if(!get().bars.length){el.innerHTML='<p class="mut">O gráfico aparece quando abrir a próxima sessão.</p>';return}
    var r=get(),sm=W<620,H=sm?420:540,gut=sm?96:190,top=22,bot=24,cut=sm?r.bars.findIndex(function(q){return q[0]>=r.start}):0,B=r.bars.slice(Math.max(0,Math.min(cut,r.bars.length-60))),n=B.length,xr=W-gut,st=xr/n,i0=B.findIndex(function(q){return q[0]>=r.start});if(i0<0)i0=n;
    var px=B[n-1][4],Z=r.zones,near=Z.filter(function(z){return Math.abs(z.nq/px-1)<.014}),hi=Math.max.apply(0,B.map(function(q){return q[2]}).concat(near.map(function(z){return z.nq}))),lo=Math.min.apply(0,B.map(function(q){return q[3]}).concat(near.map(function(z){return z.nq}))),pad=(hi-lo)*.05;hi+=pad;lo-=pad;
    var y=function(v){return top+(hi-v)/(hi-lo)*(H-top-bot)},x=function(i){return (i+.5)*st},s='',mx=Math.max.apply(0,Z.map(function(z){return Math.max.apply(0,z.s.map(Math.abs).concat([z.tot]))})),lab=[],off=n-(Z[0]?Z[0].s.length:0);
    Z=Z.filter(function(z){return z.nq<hi&&z.nq>lo});
    Z.forEach(function(z){var Y=y(z.nq),run=[],c=0,op=z.top?.55:.2,col=function(k){return k>0?'var(--gam)':'var(--bear)'},end=function(){if(run.length)s+='<path d="M'+run.map(function(q){return q[0].toFixed(1)+' '+(Y-q[1]).toFixed(1)}).join('L')+'L'+run.slice().reverse().map(function(q){return q[0].toFixed(1)+' '+(Y+q[1]).toFixed(1)}).join('L')+'Z" fill="'+col(c)+'" opacity="'+op+'"/>'};
      z.s.forEach(function(v,i){var k=v<0?-1:1,X=x(off+i)-st/2,h=Math.max(.6,Math.abs(v)/mx*(sm?9:12));if(c&&k!==c){run.push([X,h]);end();run=[]}c=k;run.push([X,h])});
      if(z.s.length)run.push([xr,Math.max(.6,Math.abs(z.s[z.s.length-1])/mx*(sm?9:12))]);end();
      lab.push({y:Y,t:pt(z.nq),n:'QQQ '+z.k+' · '+nf(z.tot)+' M$',b:z.top,c:col(z.net)})});
    var last=-99;B.forEach(function(q,i){var t=hm(q[0]*1000),X=x(i)-st/2;if(/:00$/.test(t)&&X-last>(sm?64:78)&&X<xr-30&&X>18){s+=T(X,H-6,t,'middle');last=X}});
    if(i0>0&&i0<n)s+=Ln(x(i0)-st/2,top-8,x(i0)-st/2,H-bot,'var(--line)')+T(x(i0)-st/2+4,12,'Sessão de hoje');
    var bw=Math.max(1.2,st*.6);B.forEach(function(q,i){var u=q[4]>=q[1],a=y(Math.max(q[1],q[4])),d=y(Math.min(q[1],q[4]));s+=Ln(x(i),y(q[2]),x(i),y(q[3]),'var(--ink)')+'<rect x="'+(x(i)-bw/2)+'" y="'+a+'" width="'+bw+'" height="'+Math.max(1,d-a)+'" fill="'+(u?'var(--bg)':'var(--ink)')+'" stroke="var(--ink)" stroke-width=".7"/>'});
    lab.push({y:y(px),px:1,t:nf(px,0)});lab.sort(function(a,c){return a.y-c.y});var g=17,i;for(i=0;i<lab.length;i++)lab[i].q=lab[i].y;
    for(var it=0;it<60;it++)for(i=1;i<lab.length;i++){var ov=g-(lab[i].q-lab[i-1].q);if(ov>0){lab[i].q+=ov/2;lab[i-1].q-=ov/2}}
    lab.forEach(function(l){var X=xr+12;s+='<path d="M'+xr+' '+l.y+'L'+(X-3)+' '+l.q+'" stroke="'+(l.c||'var(--ink)')+'" fill="none"/>';
      if(l.px)s+='<rect x="'+(X-3)+'" y="'+(l.q-8.5)+'" width="50" height="17" fill="var(--ink)"/><text x="'+(X+2)+'" y="'+(l.q+4.5)+'" style="fill:var(--bg);font-weight:650">'+l.t+'</text>';
      else s+=T(X,l.q+4.5,l.t,'',l.b?'k b':'')+(sm?'':T(X+48,l.q+4.5,l.n,'',l.b?'k':''))});
    el.innerHTML='<svg height="'+H+'" viewBox="0 0 '+W+' '+H+'" role="img" aria-label="NQ a 5 minutos com as zonas de gamma: quanto mais grossa a faixa, mais carregada">'+s+'<g id="rc"></g></svg><div class="tip"></div>';
    var svg=el.firstChild,tip=el.lastChild,ch=svg.querySelector('#rc');
    svg.onpointermove=function(e){var b=svg.getBoundingClientRect(),X=e.clientX-b.left,Y=e.clientY-b.top;if(X>xr)return svg.onpointerleave();var j=Math.min(n-1,Math.max(0,Math.floor(X/st))),q=B[j],z=Z.map(function(a){return [Math.abs(y(a.nq)-Y),a]}).sort(function(a,c){return a[0]-c[0]})[0],k=j-off,v=z&&z[0]<14&&k>=0?z[1].s[k]:null;
      ch.innerHTML=Ln(x(j),top,x(j),H-bot,'var(--mut)');tipAt(tip,el,X,Y,'<b>'+hm(q[0]*1000)+'</b> · fechou '+pt(q[4])+(v!=null?'<br>Zona '+pt(z[1].nq)+' (QQQ '+z[1].k+')<br><b>'+nf(Math.abs(v))+' M$</b>, mais '+(v<0?'puts':'calls'):''))};
    svg.onpointerleave=function(){tip.style.display='none';ch.innerHTML=''}}
  onSize(el,draw);return function(){draw(el.clientWidth)}}
/* copiar texto com aviso ao lado */
/* gamma do dia para o indicador Apostles + XOS: data; zero; call wall; put wall */
function xosTxt(h){var g=h.gamma;if(!g||!g.all||!g.all.zero||!g.day)return '';return ['XOS',h.day,g.all.zero,g.day.call_wall||g.all.call_wall,g.day.put_wall||g.all.put_wall].join(';')}
function copyTo(t,ok,msg){var velho=function(){var a=document.createElement('textarea');a.value=t;a.style.cssText='position:fixed;opacity:0';document.body.appendChild(a);a.select();var r=document.execCommand('copy');a.remove();if(!r)throw 0};
  (navigator.clipboard?navigator.clipboard.writeText(t).catch(velho):new Promise(function(r){velho();r()})).then(function(){ok.textContent=msg}).catch(function(){ok.textContent='O browser não deixou copiar. Tenta noutro browser.'})}
function strikeChart(el,get){
  function draw(W){
    var o=get(),D=o.rows,rh=15,H=D.length*rh+30,L=58,R=8,mx=Math.max.apply(0,D.map(function(d){return Math.max(d[1],-d[2])}).concat([.01])),c=L+(W-L-R)*.42,k=Math.min((c-L)/mx,(W-R-c)/mx),s='',y=function(i){return 24+i*rh};
    s+=T(c-8,12,'Puts','end')+T(c+8,12,'Calls');
    D.forEach(function(d,i){if(d[0]%100===0)s+=T(L-10,y(i)+rh/2+4,pt(d[0]),'end');
      s+='<rect x="'+(c+1)+'" y="'+(y(i)+2)+'" width="'+Math.max(0,d[1]*k)+'" height="'+(rh-4)+'" fill="var(--gam)"/><rect x="'+(c-1+d[2]*k)+'" y="'+(y(i)+2)+'" width="'+(-d[2]*k)+'" height="'+(rh-4)+'" fill="var(--bear)"/>'});
    s+=Ln(c,18,c,H-6,'var(--ink)');
    var top=D[0][0]+25,yy=function(v){return 24+(top-v)/50*rh};
    [[o.px,'Preço '+pt(o.px),1]].concat(o.marks).forEach(function(m){if(m[0]==null||m[0]>top||m[0]<top-D.length*50)return;s+=Ln(L,yy(m[0]),W,yy(m[0]),'var(--ink)',m[2]?1.5:1,m[2]?'':' stroke-dasharray="6 4"')+'<text x="'+W+'" y="'+(yy(m[0])-4)+'" text-anchor="end" class="k'+(m[2]?' b':'')+'" style="paint-order:stroke;stroke:var(--bg);stroke-width:4px">'+esc(m[1])+'</text>'});
    el.innerHTML='<svg height="'+H+'" viewBox="0 0 '+W+' '+H+'" role="img" aria-label="Gamma por preço">'+s+'</svg><div class="tip"></div>';
    var svg=el.firstChild,tip=el.lastChild;
    svg.onpointermove=function(e){var r=svg.getBoundingClientRect(),i=Math.floor((e.clientY-r.top-24)/rh),d=D[i];if(!d)return svg.onpointerleave();tipAt(tip,el,e.clientX-r.left,e.clientY-r.top,'<b>'+pt(d[0]-25)+' a '+pt(d[0]+25)+'</b><br>Calls +'+nf(d[1],1)+' M$<br>Puts −'+nf(-d[2],1)+' M$')};
    svg.onpointerleave=function(){tip.style.display='none'}}
  onSize(el,draw);return function(){draw(el.clientWidth)}}
function lineChart(el,get){
  function draw(W){
    var o=get(),P=o.pts,H=o.h||260,L=56,R=14,top=20,bot=26,xs=P.map(function(p){return p[0]}),ys=P.map(function(p){return p[1]}),x0=xs[0],x1=xs[xs.length-1],y0=Math.min.apply(0,ys.concat([0])),y1=Math.max.apply(0,ys.concat([0]));
    var x=function(v){return L+(v-x0)/(x1-x0)*(W-L-R)},y=function(v){return top+(y1-v)/((y1-y0)||1)*(H-top-bot)},s='',stp=o.xstep*Math.max(1,Math.ceil(76/((W-L-R)/((x1-x0)/o.xstep))));
    var ystp=niceStep((y1-y0)/4);for(var v=Math.ceil(y0/ystp)*ystp;v<=y1;v+=ystp)s+=Ln(L,y(v),W-R,y(v),v===0?'var(--ink)':'var(--line)')+T(L-8,y(v)+4,o.fy(v),'end');
    for(v=Math.ceil(x0/stp)*stp;v<=x1;v+=stp)s+=T(x(v),H-6,pt(v),'middle');
    (o.marks||[]).forEach(function(m){if(m[0]==null||m[0]<x0||m[0]>x1)return;var e=x(m[0])>W-110;s+=Ln(x(m[0]),top,x(m[0]),H-bot,'var(--ink)',1,m[2]?'':' stroke-dasharray="6 4"')+T(x(m[0]),12,m[1],e?'end':'middle','k'+(m[2]?' b':''))});
    s+='<path d="'+P.map(function(p,i){return (i?'L':'M')+x(p[0]).toFixed(1)+' '+y(p[1]).toFixed(1)}).join('')+'" fill="none" stroke="var(--gam)" stroke-width="2" stroke-linejoin="round"/><g id="ch"></g>';
    el.innerHTML='<svg height="'+H+'" viewBox="0 0 '+W+' '+H+'" role="img" aria-label="'+esc(o.label)+'">'+s+'</svg><div class="tip"></div>';
    var svg=el.firstChild,tip=el.lastChild,ch=svg.querySelector('#ch');
    svg.onpointermove=function(e){var r=svg.getBoundingClientRect(),mx=e.clientX-r.left,b=null;P.forEach(function(p){if(!b||Math.abs(x(p[0])-mx)<Math.abs(x(b[0])-mx))b=p});ch.innerHTML=Ln(x(b[0]),top,x(b[0]),H-bot,'var(--mut)')+'<circle cx="'+x(b[0])+'" cy="'+y(b[1])+'" r="4.5" fill="var(--gam)" stroke="var(--bg)" stroke-width="2"/>';tipAt(tip,el,x(b[0]),y(b[1]),o.tip(b))};
    svg.onpointerleave=function(){tip.style.display='none';ch.innerHTML=''}}
  onSize(el,draw);return function(){draw(el.clientWidth)}}
function niceStep(v){var p=Math.pow(10,Math.floor(Math.log10(v||1))),f=v/p;return (f<1.5?1:f<3?2:f<7?5:10)*p}
