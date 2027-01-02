/* Strikeboard · partes comuns a todas as páginas */
var MENU=[['Mercado',[['index','Hoje'],['vivo','Ao vivo'],['ib','Chop ou trend'],['escada','Opções'],['gamma','Gamma'],['zonas','Zonas'],['mercado','Mercado']]],['Preparar',[['plano','Plano'],['entrar','Antes de entrar'],['critica','Crítica'],['tda','TDA'],['quando','Quando mexe'],['highlow','Horas do high e low'],['risco','Risco']]],['Método',[['modelo','Modelo'],['allstrat','ALL STRAT'],['ciclos','Ciclos AMD'],['et','ET']]],['Registo',[['journal','Journal'],['recap','Semana']]],['Cripto',[['cripto','Preços e notícias'],['mesa','Mesa'],['robo','Robô']]],['Ajustes',[['indicadores','Indicadores'],['verificar','Verificar resultados'],['metodo','Como é feito']]]];
var ICON=['<path d="M6 4v3m0 7v3M14 3v3m0 6v3"/><rect x="4" y="7" width="4" height="7" rx="1"/><rect x="12" y="6" width="4" height="6" rx="1"/>','<rect x="4" y="3.5" width="12" height="14" rx="2"/><path d="M7.5 8.5l1.5 1.5 3.5-3.5M7.5 13.5h5"/>','<path d="M2.5 14.5l4-6 3.5 4L14 5l3.5 5"/><path d="M2.5 17.500h15"/>','<rect x="3" y="4.500" width="14" height="12.5" rx="2"/><path d="M3 8.500h14M7 2.800v3M13 2.800v3"/>','<circle cx="10" cy="10" r="7"/><path d="M8 6.800h3.200a1.600 1.600 0 010 3.200H8zm0 3.200h3.700a1.600 1.600 0 010 3.200H8zM9.800 5.300v1.500m0 6.400v1.500"/>','<path d="M3 6h8m4 0h2M3 14h2m4 0h8"/><circle cx="13" cy="6" r="2"/><circle cx="7" cy="14" r="2"/>'];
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
/* o que está guardado continua cima/baixo, Alta/Baixa e Long/Short; no ecrã é sempre bullish/bearish */
var LADO={cima:'bullish',baixo:'bearish',Alta:'Bullish',Baixa:'Bearish',Long:'Bullish',Short:'Bearish'};
function ld(x){return LADO[x]||x||''}
function cap(s){return s.charAt(0).toUpperCase()+s.slice(1)}
function short(k){var o=k.slice().sort(function(a,b){return WEIGHT.indexOf(a)-WEIGHT.indexOf(b)}).map(function(x){return SHORT[x]||x});return o.filter(function(x,i){return o.indexOf(x)===i})}

/* tema, grupos, páginas do grupo, preço em cima e rodapé */
(function(){
  var R=document.documentElement,B=document.body,first=B.firstChild,add=function(t,c,h){var e=document.createElement(t);e.className=c;e.innerHTML=h;B.insertBefore(e,first);return e},ico=function(d){return '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">'+d+'</svg>'},url=function(p){return p+'.html?v=53'};
  var cor=function(){var m=document.querySelector('meta[name=theme-color]');if(m)m.content=R.dataset.t==='claro'?'#e9e9e7':'#09090a'};
  try{if(localStorage.getItem('nqtema')==='claro')R.dataset.t='claro'}catch(e){}cor();
  var gi=0;MENU.forEach(function(g,i){if(g[1].some(function(p){return p[0]===PAGE}))gi=i});
  add('nav','rail',MENU.map(function(g,i){return '<a href="'+url(g[1][0][0])+'"'+(i===gi?' class="on"':'')+'>'+ico(ICON[i])+g[0]+'</a>'}).join('')).setAttribute('aria-label','Grupos');
  add('div','head','<header class="bar"><a class="logo" href="'+url('index')+'" aria-label="Strikeboard, página Hoje"><svg viewBox="70 72 372 368" aria-hidden="true"><rect x="247" y="80" width="18" height="352" rx="9" style="fill:currentColor"/><rect x="286" y="110" width="120" height="40" rx="9" style="fill:var(--s1)"/><rect x="286" y="174" width="60" height="40" rx="9" style="fill:var(--s1)"/><rect x="286" y="238" width="150" height="40" rx="9" style="fill:var(--s2)"/><rect x="136" y="302" width="90" height="40" rx="9" style="fill:var(--s3)"/><rect x="76" y="366" width="150" height="40" rx="9" style="fill:var(--s3)"/></svg><b>Strike<span>board</span></b></a><span class="tick" id="tick"></span><span class="hs" id="hs"></span><button class="tm" id="tema" type="button" aria-label="Mudar entre escuro e claro">'+ico('<circle cx="10" cy="10" r="6.500"/><path d="M10 3.5a6.500 6.500 0 010 13z" fill="currentColor"/>')+'</button></header>');
  var tb=add('nav','tabs',MENU[gi][1].map(function(p){return '<a href="'+url(p[0])+'"'+(p[0]===PAGE?' class="on" aria-current="page"':'')+'>'+p[1]+'</a>'}).join(''));tb.setAttribute('aria-label','Páginas de '+MENU[gi][0]);
  var on=tb.querySelector('.on');if(on)tb.scrollLeft=on.offsetLeft-(tb.clientWidth-on.offsetWidth)/2;
  $('tema').onclick=function(){var c=R.dataset.t!=='claro';if(c)R.dataset.t='claro';else delete R.dataset.t;try{localStorage.setItem('nqtema',c?'claro':'')}catch(e){}cor();window.dispatchEvent(new Event('tema'))};
  var ft=document.createElement('footer');ft.innerHTML='<p>Probabilidades medidas no passado. Não são garantias nem aconselhamento financeiro.</p><button class="txt" id="sync" type="button" hidden></button>';B.appendChild(ft);
  J('hub.json').then(function(h){if(!$('tick').innerHTML)tick(h)}).catch(function(){});
})();
/* aviso de limites e notícias em todas as páginas; Gamma e Zonas recarregam quando há dados novos */
(function(){
  if(PAGE!=='vivo'&&PAGE!=='escada'){var pr=document.createElement('script');pr.src='direto.js?v=53';document.body.appendChild(pr)}
  if(!/^(risco|verificar|entrar|vivo|plano|index)$/.test(PAGE)){var sc=document.createElement('script');sc.src='risco.js?v=53';document.body.appendChild(sc)}
  if(['gamma','zonas'].indexOf(PAGE)<0)return;
  var u=null,ver=function(){if(document.hidden)return;J('hub.json').then(function(h){if(u===null)u=h.updated;else if(h.updated!==u)location.reload()}).catch(function(){})};
  ver();setInterval(ver,120000);document.addEventListener('visibilitychange',ver);
})();
/* aplicação: abre sem rede com o último que viu e instala-se no ecrã principal */
(function(){
  if('serviceWorker' in navigator)window.addEventListener('load',function(){navigator.serviceWorker.register('sw.js').catch(function(){})});
  if(navigator.standalone||matchMedia('(display-mode:standalone)').matches)return;
  var ios=/iPhone|iPad|iPod/.test(navigator.userAgent)||/Mac/.test(navigator.userAgent)&&navigator.maxTouchPoints>1,pede=null,ft=document.querySelector('footer'),b=document.createElement('button'),fx=null,visto=false;
  try{visto=localStorage.getItem('nqapp')==='0'}catch(e){}
  b.type='button';b.className='txt';b.textContent='Instalar a aplicação';b.hidden=true;ft.appendChild(b);
  var passos=function(){var d=document.createElement('dialog');d.className='inst';d.innerHTML='<h2>Pôr o Strikeboard no ecrã principal</h2><ol><li>Abre esta página no Safari.</li><li>Carrega em Partilhar, o quadrado com a seta para cima. Se não o vires, está dentro dos três pontos.</li><li>Escolhe "Adicionar ao ecrã principal" e confirma.</li></ol><p class="mut">A aplicação guarda as coisas à parte do Safari. Se já tens trades ou planos escritos aqui, liga primeiro a sincronização no fundo da página.</p><button type="button">Percebi</button>';document.body.appendChild(d);d.querySelector('button').onclick=function(){d.close();d.remove()};d.showModal()};
  var vai=function(){if(pede){pede.prompt();pede=null}else passos()},some=function(){if(fx){fx.remove();fx=null}try{localStorage.setItem('nqapp','0')}catch(e){}};
  var mostra=function(){b.hidden=false;if(PAGE!=='index'||visto||fx)return;fx=document.createElement('div');fx.className='faixa';fx.innerHTML='<span>Usa o Strikeboard como aplicação, em ecrã inteiro.</span><button type="button">Instalar</button><button type="button" class="x" aria-label="Fechar">×</button>';document.querySelector('main').before(fx);var q=fx.querySelectorAll('button');q[0].onclick=vai;q[1].onclick=some};
  b.onclick=vai;if(ios)mostra();window.addEventListener('beforeinstallprompt',function(e){e.preventDefault();pede=e;mostra()});window.addEventListener('appinstalled',function(){some();b.hidden=true});
})();
function tick(h){var b=h.bias,g=h.gamma,n=g&&g.niveis||{},c=h.pdc?(h.px/h.pdc-1)*100:null,z=n.zg||g&&g.all.zero;
  $('tick').innerHTML='<b>'+nf(h.px,2)+'</b>'+(c==null?'':'<span class="'+(c<0?'dn':'up')+'">'+(c<0?'−':'+')+nf(Math.abs(c),2)+'%</span>')+'<span class="mut">'+hm(h.px_t)+'</span>';
  $('hs').innerHTML=[['Bias',!b?'Sem lado':b.side==='dividido'?'Dividido':cap(ld(b.side))+' '+b.p+'%',b&&b.side==='cima'?'up':b&&b.side==='baixo'?'dn':''],['Gamma',z?h.px>z?'Positivo':'Negativo':'',z&&h.px>z?'up':'']].concat([['Call wall',n.cw],['Zero gamma',n.zg],['Put wall',n.pw]].map(function(x){return [x[0],x[1]?pt(x[1]):'',''] })).filter(function(x){return x[1]}).map(function(x){return '<span>'+x[0]+'<b class="'+x[2]+'">'+x[1]+'</b></span>'}).join('')}
function fail(){$('app').innerHTML='<h1>Sem dados</h1><p class="lead">Não consegui ler os dados agora. Recarrega a página daqui a um minuto.</p>'}

/* ---- modelo no browser: igual ao hub.py, para recalcular com o preço em direto ---- */
function interp(x,xs,ys){if(x<=xs[0])return ys[0];for(var i=1;i<xs.length;i++)if(x<=xs[i]){var d=xs[i]-xs[i-1];return d?ys[i-1]+(ys[i]-ys[i-1])*(x-xs[i-1])/d:ys[i]}return ys[ys.length-1]}
var Q101=[];for(var _i=0;_i<101;_i++)Q101.push(_i/100);
function nyMin(at){var p={};new Intl.DateTimeFormat('en-US',{timeZone:'America/New_York',hourCycle:'h23',year:'numeric',month:'2-digit',day:'2-digit',hour:'2-digit',minute:'2-digit'}).formatToParts(at).forEach(function(x){p[x.type]=+x.value});
  var d=new Date(Date.UTC(p.year,p.month-1,p.day,p.hour+6,p.minute));return {day:d.toISOString().slice(0,10),m:d.getUTCHours()*60+d.getUTCMinutes()}}
function touchP(v,p,rh,g){var z=(v-p)/rh;return Math.round((1-interp(Math.abs(z),z>0?g.qu:g.qd,Q101))*100)}
function lado(a,b,rh,w){var x=Math.min(Math.max(b/(a+b),.004),.996);return 1/(1+Math.exp(-(w[0]*Math.log(x/(1-x))+w[1]*Math.min(Math.max((b-a)/rh,-4),4))))}
/* semana e dia: igual ao po3_conta do hub.py */
function po3Conta(z,P,p,rh,g,m){
  var R=z.R,o={},cl=function(v,a,b){return Math.min(Math.max(v,a),b)},sg=function(x){return 1/(1+Math.exp(-cl(x,-30,30)))},pc=function(x){return Math.round(cl(x,.01,.99)*100)},w=z.w,pw=z.pw;
  if(w){var hi=Math.max(w[2],p),lo=Math.min(w[3],p),T=(m<930?1+.35*(930-m)/930:Math.max((1320-m)/390,.02))+1.35*z.resta,lT=Math.log(T);
    var x=[1,lT,lT*lT,Math.log(z.r5/R),Math.log(p/R*z.vxn/100/Math.sqrt(252)),Math.log(Math.max((hi-lo)/R,.05)),Math.log(Math.max(z.r1/R,.1))],rw=R*Math.exp(x.reduce(function(s,v,i){return s+v*P.b[i]},0));
    var toca=function(d,q){return d<=0?1:1-interp(d/rw,P[q],Q101)},k=cl((p-w[1])/rw,-3,3);
    o.w={p:pc(sg(P.c[0]+P.c[1]*k+P.c[2]*k*k*k+P.c[3]*Math.min((hi-w[1])/rw,4))),h:pc(1-toca(hi-p,'qu')),l:pc(1-toca(p-lo,'qd'))};
    if(pw&&hi<pw[2]&&lo>pw[3]){o.w.pw=pc(lado(pw[2]-p,p-pw[3],rw,P.pw));o.w.th=pc(toca(pw[2]-p,'qu'));o.w.tl=pc(toca(p-pw[3],'qd'))}}
  if(z.d){var h1=Math.max(z.d[2],p),l1=Math.min(z.d[3],p),f=function(op,c){var k=cl((p-op)/rh,-3,3);return pc(sg(c[0]+c[1]*k+c[2]*k*k*k))},tq=function(d,q){return d<=0?0:interp(d/rh,q,Q101)};
    o.d={p:f(z.d[1],P.c18),h:pc(tq(h1-p,g.qu)),l:pc(tq(p-l1,g.qd))};if(z.mo)o.d.p0=f(z.mo,P.c00)}
  return o}
function recalc(h,G,p,at){
  var n=nyMin(at||new Date()),m=n.day===h.day&&n.m>=h.m&&n.m<h.close_m?n.m:h.m,f=h.feat,ks=Object.keys(G).filter(function(k){return +k}).map(Number).sort(function(a,b){return a-b});
  var mm=Math.max(m+1320-h.close_m,ks[0]),t=ks.filter(function(k){return k<=mm}).pop(),g=G[t],hs=Math.max(f[5],p),ls=Math.min(f[6],p);
  var x=[Math.log(f[0]/p),Math.log(f[1]/p),Math.log(f[2]/p),Math.log(f[3]/100),Math.log(f[4]/100),Math.log(Math.max(hs-ls,p*5e-4)/p),f[7]===0?1:0,f[7]===4?1:0];
  var rh=Math.exp(x.reduce(function(s,v,i){return s+v*g.b[i]},g.b0))*p,L=h.liq,md=.08*rh,o=JSON.parse(JSON.stringify(h));
  var ok=function(u,d){return u in L&&d in L&&L[u]-p>md&&p-L[d]>md},pr=['HOD' in L?['HOD','LOD']:['ONH','ONL']];
  if(m<480)pr.unshift(['PDH','PDL']);else pr.push(['PDH','PDL']);
  var k=pr.filter(function(a){return ok(a[0],a[1])})[0];
  if(!k){var up=LIQ.filter(function(q){return q in L&&L[q]-p>md}).sort(function(a,b){return L[a]-L[b]}),dn=LIQ.filter(function(q){return q in L&&p-L[q]>md}).sort(function(a,b){return L[b]-L[a]});k=up.length&&dn.length&&Math.min(1-interp((L[up[0]]-p)/rh,g.qu,Q101),1-interp((p-L[dn[0]])/rh,g.qd,Q101))>=.1?[up[0],dn[0]]:null}
  var sd=function(u,d){return lado(L[u]-p,p-L[d],rh,g.fs||[1,0])},c=null;
  if(k&&Math.max(1-interp((L[k[0]]-p)/rh,g.qu,Q101),1-interp((p-L[k[1]])/rh,g.qd,Q101))<.3)k=null;
  if(k){var s=sd(k[0],k[1]);c={side:s>=.6?'cima':s<=.4?'baixo':'dividido',p:Math.round(Math.max(s,1-s)*100),p_up:Math.round(s*100),
    up:{k:k[0],v:L[k[0]],touch:touchP(L[k[0]],p,rh,g)},dn:{k:k[1],v:L[k[1]],touch:touchP(L[k[1]],p,rh,g)}};
    if(k[0]!=='PDH'&&L.PDL<p&&p<L.PDH){c.pd=Math.round(sd('PDH','PDL')*100);c.agree=c.side==='dividido'||(c.pd>40&&c.pd<60)?null:(c.pd>50)===(c.side==='cima')}}
  if(o.po3&&G.po3)o.po3.p=po3Conta(o.po3,G.po3,p,rh,g,m);
  o.bias=c;o.px=p;o.rh=Math.round(rh);o.live=true;
  o.levels.forEach(function(z){z.p=touchP(z.v,p,rh,g)});
  o.zones.forEach(function(z){var v=p>z.hi?z.hi:p<z.lo?z.lo:p;z.p=touchP(v,p,rh,g);z.d=Math.round(v-p);z.here=z.lo-.04*rh<=p&&p<=z.hi+.04*rh});
  var q=function(a,fr,sg){return p+sg*rh*interp(fr,Q101,a)};
  o.range.exp=g.qr.map(function(v){return Math.round(rh*v)});
  o.range.hi=[.25,.5,.75].map(function(v){return q(g.qu,v,1)});o.range.lo=[.25,.5,.75].map(function(v){return q(g.qd,v,-1)});
  return o}

/* comportamento medido de uma zona */
function behave(z,L,G){
  var has=function(k){return z.k.indexOf(k)>=0},f=function(k){return L.filter(function(x){return x.k===k})[0]},x;
  if(has('POC')&&(x=f('POC')))return ['Segura um pouco mais','voltou para trás em '+nf(x.hold)+'% dos toques; um preço ao acaso, '+nf(x.rnd)+'%'];
  var b=has('PWL')?'PWL':has('PDL')?'PDL':null;
  if(b&&(x=f(b)))return ['Rompe um pouco mais','só segurou em '+nf(x.hold)+'% dos toques; um preço ao acaso, '+nf(x.rnd)+'%'];
  if(z.k.length===1&&(x=G&&(has('CW')?G.c:has('PW')?G.p:null)))return ['Virou em '+x.sim+' de '+x.n+' toques','ao acaso, seriam '+nf(x.base*100)+'%. Ainda são poucos dias'];
  if(z.k.every(function(k){return ['CW','PW','ZG','GX'].indexOf(k)>=0}))return ['Por testar','ainda não há histórico de gamma suficiente'];
  return ['Igual ao acaso','']}
function zoneTable(h,Z,full){
  var px='<tr class="px"><td class="r">'+nf(h.px,2)+'</td><td>Preço'+(h.live?' que escreveste':' às '+hm(h.px_t))+'</td><td></td><td></td>'+(full?'<td class="offm"></td>':'')+'</tr>',done=false,b=h.bias,tb='';
  Z.forEach(function(z){
    if(!done&&(z.hi+z.lo)/2<h.px){tb+=px;done=true}
    var key=b&&(z.k.indexOf(b.up.k)>=0||z.k.indexOf(b.dn.k)>=0),be=full?behave(z,h.levels,h.gamma&&h.gamma.niveis&&h.gamma.niveis.test):null;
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
    B.forEach(function(q,i){var u=q[4]>=q[1],c=u?'var(--gam)':'var(--ink)',a=y(Math.max(q[1],q[4])),d=y(Math.min(q[1],q[4]));s+=Ln(x(i),y(q[2]),x(i),y(q[3]),c)+'<rect x="'+(x(i)-bw/2)+'" y="'+a+'" width="'+bw+'" height="'+Math.max(1,d-a)+'" fill="'+c+'"/>'});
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
/* copiar texto com aviso ao lado */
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
    (o.marks||[]).forEach(function(m){if(m[0]==null||m[0]<x0||m[0]>x1)return;var e=x(m[0])>W-110,v=o.marks.filter(function(q){return q!==m&&q[0]!=null&&Math.abs(x(q[0])-x(m[0]))<70})[0];if(v&&!e)e=m[0]<v[0]?1:2;s+=Ln(x(m[0]),top,x(m[0]),H-bot,'var(--ink)',1,m[2]?'':' stroke-dasharray="6 4"')+T(x(m[0])+(e===1?-4:e===2?4:0),12,m[1],e===2?'start':e?'end':'middle','k'+(m[2]?' b':''))});
    s+='<path d="'+P.map(function(p,i){return (i?'L':'M')+x(p[0]).toFixed(1)+' '+y(p[1]).toFixed(1)}).join('')+'" fill="none" stroke="var(--gam)" stroke-width="2" stroke-linejoin="round"/><g id="ch"></g>';
    el.innerHTML='<svg height="'+H+'" viewBox="0 0 '+W+' '+H+'" role="img" aria-label="'+esc(o.label)+'">'+s+'</svg><div class="tip"></div>';
    var svg=el.firstChild,tip=el.lastChild,ch=svg.querySelector('#ch');
    svg.onpointermove=function(e){var r=svg.getBoundingClientRect(),mx=e.clientX-r.left,b=null;P.forEach(function(p){if(!b||Math.abs(x(p[0])-mx)<Math.abs(x(b[0])-mx))b=p});ch.innerHTML=Ln(x(b[0]),top,x(b[0]),H-bot,'var(--mut)')+'<circle cx="'+x(b[0])+'" cy="'+y(b[1])+'" r="4.5" fill="var(--gam)" stroke="var(--bg)" stroke-width="2"/>';tipAt(tip,el,x(b[0]),y(b[1]),o.tip(b))};
    svg.onpointerleave=function(){tip.style.display='none';ch.innerHTML=''}}
  onSize(el,draw);return function(){draw(el.clientWidth)}}
function niceStep(v){var p=Math.pow(10,Math.floor(Math.log10(v||1))),f=v/p;return (f<1.5?1:f<3?2:f<7?5:10)*p}
