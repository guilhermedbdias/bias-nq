/* Ao vivo: a trade e as tuas linhas desenhadas no gráfico. Arrastam-se com o dedo ou com o rato */
function Trade(G,o){
  var t=eLe(),L=[],P={},LP=[],EV=[],HO=null,pega=null,msg='',q4=VIVO.q4,el=$('ch'),pn=$('tr'),base=function(){return o.cheio()};
  try{L=(JSON.parse(localStorage.getItem('nqlinhas'))||[]).filter(function(v){return v>0})}catch(e){}
  J('calendar.json').then(function(x){EV=x}).catch(function(){});J('horas.json').then(function(x){HO=x;pinta()}).catch(function(){});
  function guardaL(){try{localStorage.setItem('nqlinhas',JSON.stringify(L))}catch(e){}}
  function up(){return t.s<t.e}
  function risca(){
    var c=cssv,des=function(p,v,cor,n,st){var op={price:v,color:c(cor),lineWidth:2,lineStyle:st,axisLabelVisible:true,title:n};if(p){p.applyOptions(op);return p}return G.serie.createPriceLine(op)};
    if(t){var st=Math.abs(t.e-t.s);P.e=des(P.e,t.e,'--ink',t.j?'Entraste':'Entrada',0);P.s=des(P.s,t.s,'--bear','Stop −'+nf(st),0);P.a=des(P.a,t.a,'--bull','Alvo '+nf(Math.abs(t.a-t.e)/st,1)+'R',0)}
    else ['e','s','a'].forEach(function(k){if(P[k])G.serie.removePriceLine(P[k]);P[k]=null});
    L.forEach(function(v,i){LP[i]=des(LP[i],v,'--amb','Aviso',2)});while(LP.length>L.length)G.serie.removePriceLine(LP.pop())}
  /* arrastar a entrada leva tudo atrás; o stop e o alvo ficam sempre do seu lado */
  function move(k,v){v=q4(v);if(k.charAt(0)==='l'){L[+k.slice(1)]=v;return}
    if(k==='e'){var d=v-t.e;t.e=v;t.s=q4(t.s+d);t.a=q4(t.a+d)}else{var s=(up()?1:-1)*(k==='s'?-1:1);t[k]=s>0?Math.max(t.e+1,v):Math.min(t.e-1,v)}}
  function perto(y,tol){var b=null,m=tol;[].concat(t?(t.j?['s','a']:['s','a','e']).map(function(k){return [k,t[k]]}):[],L.map(function(v,i){return ['l'+i,v]})).forEach(function(q){var c=G.serie.priceToCoordinate(q[1]);if(c!=null&&Math.abs(c-y)<m){m=Math.abs(c-y);b=q[0]}});return b}
  el.addEventListener('pointerdown',function(e){var y=e.clientY-el.getBoundingClientRect().top;pega=perto(y,e.pointerType==='mouse'?7:20);if(pega){G.chart.applyOptions({handleScroll:false,handleScale:false});e.preventDefault()}},true);
  el.addEventListener('touchstart',function(e){if(pega)e.preventDefault()},{capture:true,passive:false});
  window.addEventListener('pointermove',function(e){if(!pega){if(e.pointerType==='mouse'&&el.contains(e.target))el.style.cursor=perto(e.clientY-el.getBoundingClientRect().top,7)?'ns-resize':'';return}var v=G.serie.coordinateToPrice(e.clientY-el.getBoundingClientRect().top);if(v>0){move(pega,v);msg='';risca();pinta()}});
  ['pointerup','pointercancel'].forEach(function(n){window.addEventListener(n,function(){if(!pega)return;pega=null;G.chart.applyOptions({handleScroll:{mouseWheel:true,pressedMouseMove:true,horzTouchDrag:true,vertTouchDrag:base()},handleScale:true});eGuarda(t);guardaL();pinta()})});
  function usd(v){return (v<0?'−':'+')+'$'+nf(Math.abs(Math.round(v)))}
  function chip(k,n){return '<button type="button" class="c" data-q="'+k+'" aria-pressed="'+!!t[k]+'">'+n+'</button>'}
  function pinta(){
    $('vv').classList.toggle('tr',!!t||L.length>0);$('tb1').setAttribute('aria-pressed',!!t);var h='';
    if(t){var r=eTudo(t,EV,HO),st=r.st,ok=r.c.filter(function(c){return c.n>0});
      if(t.j){var p=(G.px-t.e)*(up()?1:-1);h='<div class="tl1"><b class="'+(p<0?'dn':'up')+'">'+(p<0?'−':'+')+nf(Math.abs(p)/st,1)+'R</b><span>'+sgn(p)+' pontos'+(t.j[2]?' · '+usd(p*t.j[2]*2)+' com '+t.j[2]+' MNQ':'')+'</span></div><p class="n">'+ld(up()?'Long':'Short')+' desde '+nf(t.e,2)+'. Confirma o preço na tua plataforma.</p><div class="tb2"><button type="button" data-f>Fechar a '+nf(G.px,2)+'</button><button type="button" class="c" data-x>Tirar do gráfico</button></div>'}
      else h='<div class="tl1"><b>'+(r.v==='nao'?'Não cumpre':r.v==='metade'?'Cumpre, mais pequena':'Cumpre as regras')+'</b><span>'+ld(r.lado)+' · stop '+nf(st,st%1?2:0)+' · '+nf(r.rr,1)+'R'+(ok.length?' · '+ok.map(function(c){return esc(c.nome||'Conta')+': '+c.n+' MNQ'}).join(', '):r.c.length?'':' · <a class="lnk" href="entrar.html?v=51">põe a tua conta</a>')+'</span></div>'+
        '<div class="tb2">'+chip('idm','Varreu (IDM)')+chip('bos','BOS fechado')+chip('ext','Extremidade')+'</div>'+(r.m.length?'<p class="n">'+esc(r.m.filter(function(m){return !/IDM|BOS|extremidade/.test(m)}).join(' ')||'Marca em cima o que já aconteceu.')+'</p>':'')+
        '<div class="tb2"><button type="button" data-r>'+(r.v==='nao'?'Entrei na mesma':'Entrei')+'</button><button type="button" class="c" data-i>Inverter</button><button type="button" class="c" data-x>Tirar</button></div>'}
    if(msg)h+='<p class="n" role="status">'+msg+'</p>';
    if(L.length)h+='<div class="tb2"><span class="n">Avisos:</span>'+L.map(function(v,i){return '<button type="button" class="c" data-l="'+i+'" aria-label="Tirar o aviso em '+pt(v)+'">'+pt(v)+' ×</button>'}).join('')+'</div>';
    if(pn.dataset.h!==h){pn.dataset.h=h;pn.innerHTML=h}pn.hidden=!h}
  pn.addEventListener('click',function(e){var b=e.target.closest('button');if(!b)return;var d=b.dataset;
    if(d.q)t[d.q]=t[d.q]?0:1;else if('l' in d){L.splice(+d.l,1);guardaL()}
    else if('i' in d){var a=Math.abs(t.a-t.e),s=Math.abs(t.s-t.e),n=up()?-1:1;t.a=q4(t.e+n*a);t.s=q4(t.e-n*s)}
    else if('x' in d){t=null;msg=''}
    else if('r' in d){try{t.j=eRegista(t,eTudo(t,EV,HO));msg='Aberta no Journal.'}catch(x){msg='Sem espaço para guardar.'}if(window.rAviso)rAviso()}
    else if('f' in d){var f=null;try{f=eFecha(t.j,q4(G.px))}catch(x){}msg=f?'Fechada com '+sgn(f.p)+' pontos'+(f.pnl!=null?' ('+usd(f.pnl)+')':'. Põe os contratos')+' no <a class="lnk" href="journal.html?v=51#hoje">Journal</a>.'+' Corrige lá a saída se a tua foi outra.':'Já não encontro esta trade no Journal.';t=null;if(window.rAviso)rAviso()}
    eGuarda(t);risca();pinta()});
  $('tb1').onclick=function(){if(t){if(t.j)return pn.scrollIntoView({block:'nearest'});t=null}else{var b=loadPlan(todayKey()).bias,n=b==='Baixa'?-1:b==='Alta'?1:(G.S.h.bias||{}).side==='baixo'?-1:1,s=Math.max(20,Math.round(G.S.h.stop||40)),p=q4(G.px);t={e:p,s:p-n*s,a:p+n*2*s,idm:0,bos:0,ext:0};o.som()}msg='';eGuarda(t);risca();pinta()};
  $('tb2').onclick=function(){L.push(q4(G.px+Math.max(10,(G.S.h.stop||40)/3)));guardaL();o.som();risca();pinta()};
  /* para o gráfico mostrar sempre a trade inteira */
  this.limites=function(){return t?[Math.min(t.s,t.a),Math.max(t.s,t.a)]:null};
  this.avisos=function(){return L.map(function(v){return [v,'Chegou ao teu aviso','m'+v]}).concat(t?t.j?[[t.s,'Chegou ao stop','ts'+t.j[1]],[t.a,'Chegou ao alvo','ta'+t.j[1]]]:[[t.e,'Chegou à tua entrada','te'+t.e]]:[])};
  this.pinta=pinta;this.risca=risca;window.addEventListener('tema',risca);risca();pinta()}
