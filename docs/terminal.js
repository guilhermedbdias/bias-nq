/* Terminal: opções por strike e vencimento e gráfico com o gamma ao longo do tempo */
var MET={g:['Gamma','por cada 1% que o preço ande','Azul trava o preço, cinzento acelera.'],v:['Vanna','por cada ponto que a volatilidade mude','Azul e cinzento puxam para lados contrários.'],d:['Delta','em ações equivalentes','Azul são as calls, cinzento as puts.']};
function cssv(n){return getComputedStyle(document.documentElement).getPropertyValue(n).trim()}
function rgb(n){var h=cssv(n).replace('#','');return [0,2,4].map(function(i){return parseInt(h.substr(i,2),16)})}
function Opcoes(E,h){
  var X=E.t,YR=31536000000,now=Date.now(),O={E:E,h:h,N:Object.keys(X),met:'g',sel:'*'};
  /* 16:00 de Nova Iorque do dia e, em ms */
  O.fecho=function(e){var t=Date.parse(e+'T20:00:00Z');return +nyF.format(new Date(t)).slice(0,2)===16?t:t+3600000};
  O.ex=X[O.N[0]].exps.filter(function(e){return O.fecho(e)>now});if(!O.ex.length)O.ex=X[O.N[0]].exps.slice(-1);
  O.t0=Math.min(Math.max(now,Date.parse(E.updated)),O.fecho(O.ex[0])-60000);
  function N1(x){var t=1/(1+.2316419*Math.abs(x)),p=.3989423*Math.exp(-x*x/2)*t*(.3193815+t*(-.3565638+t*(1.781478+t*(-1.821256+t*1.330274))));return x>0?1-p:p}
  /* exposição de um strike em dólares: g por 1% de movimento, v por ponto de volatilidade, d em delta. o = [calls, puts, volatilidade] */
  O.expo=function(S,K,o,fim,t,min,m){if(!o)return 0;var Y=Math.max(fim-t,min)/YR,s=o[2]/1000*Math.sqrt(Y);if(!(s>0))return 0;var d=(Math.log(S/K)+.034*Y)/s+s/2,f=Math.exp(-d*d/2)/2.5066283,n=o[0]-o[1];
    return m==='g'?n*f/s*S:m==='d'?(o[0]*N1(d)-o[1]*(1-N1(d)))*100*S:-n*100*f*(d-s)/(o[2]/1000)*S*.01};
  O.usa=function(n,sel){return X[n].exps.map(function(e,i){return [i,O.fecho(e),e]}).filter(function(q){return q[1]>O.t0&&((sel||O.sel)==='*'||q[2]===(sel||O.sel))})};
  O.linhas=function(n,sel,m){var x=X[n],U=O.usa(n,sel);return x.rows.map(function(r){return [r[0],U.reduce(function(a,u){return a+O.expo(x.spot,r[0],r[1][u[0]],u[1],O.t0,10800000,m||O.met)},0)/1e6]}).sort(function(a,b){return b[0]-a[0]})};
  O.tabela=function(n){var x=X[n],U=O.usa(n,'*');return {U:U,L:x.rows.map(function(r){return [r[0],U.map(function(u){return O.expo(x.spot,r[0],r[1][u[0]],u[1],O.t0,10800000,O.met)/1e6})]}).sort(function(a,b){return b[0]-a[0]})}};
  O.walls=function(n){var nv=h.gamma&&h.gamma.niveis,sp=X[n].spot,L=O.linhas(n,'*','g'),mx=Math.max.apply(0,L.map(function(r){return Math.abs(r[1])}))||1,c=null,p=null,z=null;
    L.forEach(function(r){if(r[0]>sp&&r[1]>.1*mx&&(!c||r[1]>c[1]))c=r;if(r[0]<sp&&r[1]<-.1*mx&&(!p||r[1]<p[1]))p=r});
    if(n==='QQQ'&&nv)return {c:nv.ck||null,p:nv.pk||null,z:nv.zg?nv.zg/E.f:null};   /* no QQQ, os mesmos níveis da página Gamma */
    var U=O.usa(n,'*'),T0=null,g=function(S){return X[n].rows.reduce(function(a,r){return a+U.reduce(function(b,u){return b+O.expo(S,r[0],r[1][u[0]],u[1],O.t0,10800000,'g')},0)},0)};
    for(var i=-30;i<=30;i++){var S=sp*(1+i/1000),v=g(S);if(T0&&T0[1]*v<0){var q=T0[0]+(S-T0[0])*T0[1]/(T0[1]-v);if(z===null||Math.abs(q-sp)<Math.abs(z-sp))z=q}T0=[S,v]}
    return {c:c&&c[0],p:p&&p[0],z:z}};
  /* quanto as opções contam que o preço ande em cada vencimento, só nesse dia: a variância até ele menos a do anterior */
  O.saltos=function(n){var x=X[n],u0=Date.parse(E.updated),w0=0,L=x.rows.slice().sort(function(a,b){return a[0]-b[0]});return x.exps.map(function(e,i){
    var a=null,b=null;L.forEach(function(r){if(r[1][i]&&r[1][i][2]){if(r[0]<=x.spot)a=r;else if(!b)b=r}});if(!a||!b||O.fecho(e)<=u0)return null;
    var v=(a[1][i][2]+(b[1][i][2]-a[1][i][2])*(x.spot-a[0])/(b[0]-a[0]))/1000,w=v*v*(O.fecho(e)-u0)/YR,d=w-w0;if(d<=0)return null;w0=w;return Math.sqrt(d)})};
  /* mapa preço × hora até ao fecho, em imagem com degraus */
  O.mapa=function(lo,hi,t1,w,H,m){var x=X.QQQ||X[O.N[0]],U=O.usa(O.N[0],'*'),nx=22,ny=64,V=[],mx=0,i,j;m=m==='d'?'g':m;
    for(i=0;i<=nx;i++){V.push([]);for(j=0;j<=ny;j++){var S=(hi-j*(hi-lo)/ny)/E.f,t=O.t0+(t1-O.t0)*i/nx,v=0;x.rows.forEach(function(r){U.forEach(function(u){v+=O.expo(S,r[0],r[1][u[0]],u[1],t,3600000,m)})});V[i].push(v/1e6);mx=Math.max(mx,Math.abs(v/1e6))}}
    var c=document.createElement('canvas'),W=Math.max(20,Math.round(w)),Q=Math.round(H),g,d,a=rgb('--gam'),b=rgb('--neg'),A=[0,.10,.19,.29,.40,.52],cl=document.documentElement.dataset.t==='claro'?1.15:1,Z=new Int8Array(W*Q);c.width=W;c.height=Q;g=c.getContext('2d');d=g.createImageData(W,Q);
    var em=function(px,py){var fx=px/(W-1)*nx,fy=py/(Q-1)*ny,ix=Math.min(nx-1,fx|0),iy=Math.min(ny-1,fy|0);fx-=ix;fy-=iy;return (V[ix][iy]*(1-fx)+V[ix+1][iy]*fx)*(1-fy)+(V[ix][iy+1]*(1-fx)+V[ix+1][iy+1]*fx)*fy};
    for(j=0;j<Q;j++)for(i=0;i<W;i++){var v=em(i,j),q=Math.pow(Math.abs(v)/(mx||1),.6);Z[j*W+i]=(q>.8?5:q>.62?4:q>.45?3:q>.29?2:q>.14?1:0)*(v<0?-1:1)}
    for(j=0;j<Q;j++)for(i=0;i<W;i++){var k=Z[j*W+i],e=i&&j&&(Z[j*W+i-1]!==k||Z[(j-1)*W+i]!==k),C=k<0?b:a,p=(j*W+i)*4;d.data[p]=C[0];d.data[p+1]=C[1];d.data[p+2]=C[2];d.data[p+3]=255*Math.min(1,(A[Math.abs(k)]+(e?.16:0))*cl)}
    g.putImageData(d,0,0);return {url:c.toDataURL(),em:em,W:W,H:Q}};
  return O}
/* número de um strike: cheio quando pesa, apagado quando não */
function celv(v){var a=Math.abs(v);return a<.05?'':(v<0?'−':'')+nf(a,a<10?1:0)}
function cel(v,mx,top){var a=Math.pow(Math.abs(v)/(mx||1),.7),c=v<0?'--neg':'--gam';if(top)return 'background:var(--amb);color:#17130a;font-weight:750';
  if(a<.2)return 'color:var(--mut)';var f=Math.round(14+a*86);return 'background:color-mix(in srgb,var('+c+') '+f+'%,var(--p1));color:'+(f>58?'var(--p1);font-weight:700':'var(--ink)')}
/* troca o conteúdo e acende por um instante os números que mudaram; novo = foi a pessoa que mudou a vista, não acende nada */
function troca(el,html,novo){var a={};if(!novo)[].forEach.call(el.querySelectorAll('[data-k]'),function(e){a[e.dataset.k]=e.textContent});el.innerHTML=html;if(!novo)[].forEach.call(el.querySelectorAll('[data-k]'),function(e){var v=a[e.dataset.k];if(v!=null&&v!==e.textContent)e.classList.add('mu')})}
/* linhas {t: segundos, s: QQQ, c: {g: gamma total, k: strike mais pesado, v: o seu gamma}, j: ainda a decorrer} */
function tabMin(L){return '<table class="tm1"><thead><tr><th>Minuto</th><th>QQQ</th><th>Mexeu</th><th>Gamma total</th><th>O maior</th></tr></thead><tbody>'+L.slice(1).map(function(l,i){var d=l.s-L[i].s,k='m'+l.t;return '<tr'+(l.j?' class="j"':'')+'><td>'+hm(l.t*1000)+'</td><td><b data-k="'+k+'s">'+nf(l.s,2)+'</b></td><td class="'+(d>.004?'up':d<-.004?'dn':'mut')+'">'+(d<0?'−':'+')+nf(Math.abs(d),2)+'</td><td data-k="'+k+'g">'+(l.c.g<0?'−':'+')+nf(Math.abs(l.c.g))+' M$</td><td data-k="'+k+'k">'+nf(l.c.k)+'</td></tr>'}).reverse().join('')+'</tbody></table>'}
function segB(id,A,v){return '<div class="btns seg" id="'+id+'">'+A.map(function(a){return '<button type="button" data-v="'+a[0]+'" aria-pressed="'+(a[0]===v)+'"'+(a[0]===v?' class="sel"':'')+'>'+a[1]+'</button>'}).join('')+'</div>'}
function segOn(el,f){el.addEventListener('click',function(e){var b=e.target.closest('button[data-v]');if(!b||b.classList.contains('sel'))return;[].forEach.call(b.parentNode.children,function(x){x.classList.toggle('sel',x===b);x.setAttribute('aria-pressed',x===b)});f(b.parentNode.id,b.dataset.v)})}
function ddc(e){return dday(e,{day:'numeric',month:'numeric'})}
/* escada QQQ | SPY | SPX: a soma dos vencimentos escolhidos por strike */
function escada(O,n){var viz=n||13;return '<div class="lad">'+O.N.map(function(s){var x=O.E.t[s],L=O.linhas(s),w=O.walls(s),i0=L.findIndex(function(r){return r[0]<x.spot});if(i0<0)i0=L.length;
  var a=Math.max(0,Math.min(i0-viz,L.length-2*viz)),V=L.slice(a,a+2*viz),mx=Math.max.apply(0,V.map(function(r){return Math.abs(r[1])})),feito=false,b='',tt=L.reduce(function(q,r){return q+r[1]},0);
  var agora='<tr class="now"><td colspan="2"><span>'+nf(x.spot,2)+'</span></td></tr>';
  V.forEach(function(r){if(!feito&&r[0]<x.spot){b+=agora;feito=true}var t=r[0]===w.c?' class="w c" title="Call wall"':r[0]===w.p?' class="w p" title="Put wall"':'';b+='<tr'+t+'><td>'+nf(r[0])+'</td><td><i style="'+cel(r[1],mx,Math.abs(r[1])===mx)+'">'+celv(r[1])+'</i></td></tr>'});
  return '<div><p><b>'+s+'</b><span class="'+(tt<0?'':'up')+'">'+(tt<0?'−':'+')+nf(Math.abs(tt))+'</span></p><table><tbody>'+b+(feito?'':agora)+'</tbody></table></div>'}).join('')+'</div>'}

/* junta velas de 5 minutos */
function junta(B,k){if(k<2)return B;var o=[],i,j;for(i=0;i<B.length;i+=k){var g=B.slice(i,i+k),b=[g[0][0],g[0][1],-1e9,1e9,g[g.length-1][4]];for(j=0;j<g.length;j++){b[2]=Math.max(b[2],g[j][2]);b[3]=Math.min(b[3],g[j][3])}o.push(b)}return o}
function separa(L,g,a,b){var i,it;L.sort(function(p,q){return p.y-q.y});L.forEach(function(l){l.q=l.y});for(it=0;it<80;it++)for(i=1;i<L.length;i++){var ov=g-(L[i].q-L[i-1].q);if(ov>0){L[i].q+=ov/2;L[i-1].q-=ov/2}}
  for(i=0;i<L.length;i++)L[i].q=Math.max(L[i].q,a+i*g);for(i=L.length-1;i>=0;i--)L[i].q=Math.min(L[i].q,b-(L.length-1-i)*g)}
var pilula=function(x,y,t,bg,fg,w){return '<rect x="'+(x-w)+'" y="'+(y-8.5)+'" width="'+w+'" height="17" rx="4" fill="'+bg+'"/><text x="'+(x-w/2)+'" y="'+(y+4)+'" text-anchor="middle" style="fill:'+fg+';font-weight:700;font-size:11px">'+esc(t)+'</text>'};

/* velas do NQ com o gamma de cada strike ao longo do tempo e o mapa até ao fecho */
function gammaChart(el,O,r,get){
  var S=[],mk=function(o,cur){return {f:o.f,B:o.bars.filter(function(q){return q[0]>=o.start}),p:o.p,cur:cur}};
  if(r.ant&&r.ant.p)S.push(mk(r.ant));if(r.p&&r.bars.length&&r.bars[r.bars.length-1][0]>=r.start)S.push(mk(r,1));
  function draw(W){
    var h=get(),sm=W<620,H=innerWidth<1000?430:640,gut=sm?46:58,xr=W-gut,fw=Math.round(xr*(sm?.27:.25)),pw=xr-fw,top=8,bot=24,s='',px=h.px,G=h.gamma&&h.gamma.niveis||{},b=h.bias;
    var ny=function(q){return nyF.format(new Date(q[0]*1000))},C=[];S.forEach(function(z,i){var a=0;if(sm&&i<S.length-1){a=z.B.findIndex(function(q){return ny(q)>='09:30'&&ny(q)<'17:00'});a=Math.max(0,a)}z.a=a;z.x0=C.length;C=C.concat(z.B.slice(a))});
    var n=C.length,st=pw/n,k=[1,2,3,6].filter(function(k){return st*k>=(sm?3:3.6)})[0]||6,x=function(i){return i*st},hi=Math.max.apply(0,C.map(function(q){return q[2]}).concat(px)),lo=Math.min.apply(0,C.map(function(q){return q[3]}).concat(px)),R=hi-lo,h0=hi,l0=lo;
    var LV=[[G.cw,'Call wall','var(--gam)','var(--p1)'],[G.pw,'Put wall','var(--neg)','var(--p1)'],[G.zg,'Zero gamma','var(--ink)','var(--p1)']];if(b)LV.push([b.up.v,SHORT[b.up.k],0],[b.dn.v,SHORT[b.dn.k],0]);
    LV=LV.filter(function(l){return l[0]&&l[0]<h0+R*.75&&l[0]>l0-R*.75});LV.forEach(function(l){hi=Math.max(hi,l[0]);lo=Math.min(lo,l[0])});var pd=(hi-lo)*.05;hi+=pd;lo-=pd;
    var y=function(v){return top+(hi-v)/(hi-lo)*(H-top-bot)},t1=O.fecho(O.ex[0]),M=t1-O.t0>1500000?O.mapa(lo,hi,t1,fw,H-top-bot,O.met):null;
    var ps=[25,50,100,200,250,500].filter(function(q){return (hi-lo)/q<=(sm?9:13)})[0]||1000;for(var v=Math.ceil(lo/ps)*ps;v<hi;v+=ps)s+=Ln(0,y(v),xr,y(v),'var(--line)',1,' opacity=".55"')+T(W,y(v)+4,nf(v),'end');
    if(M)s+='<image href="'+M.url+'" x="'+pw+'" y="'+top+'" width="'+fw+'" height="'+(H-top-bot)+'" preserveAspectRatio="none"/>';
    s+=Ln(pw,top,pw,H-bot,'var(--line)');
    /* gamma de cada strike ao longo de cada sessão: mais grosso quer dizer mais gamma */
    S.forEach(function(z){if(z.x0)s+=Ln(x(z.x0),top,x(z.x0),H-bot,'var(--line)');var P=z.p.s7,mx=1;P.forEach(function(a){a.forEach(function(v){mx=Math.max(mx,Math.abs(v))})});
      z.p.k.forEach(function(K,i){var Y=y(K*z.f),a=P[i];if(!a||a.length<4||Y<top+2||Y>H-bot-2)return;var run=[],c=0,fim=function(){if(run.length>1)s+='<path d="M'+run.map(function(q){return q[0].toFixed(1)+' '+(Y-q[1]).toFixed(1)}).join('L')+'L'+run.slice().reverse().map(function(q){return q[0].toFixed(1)+' '+(Y+q[1]).toFixed(1)}).join('L')+'Z" fill="var('+(c>0?'--gam':'--neg')+')" opacity=".5"/>'};
        for(var j=z.a;j<Math.min(a.length,z.B.length);j+=k){var v=a[j],g=v<0?-1:1,w=Math.max(.3,Math.pow(Math.abs(v)/mx,.8)*(sm?3.4:4.6));if(c&&g!==c){run.push([x(z.x0+j-z.a),.3]);fim();run=[]}c=g;run.push([x(z.x0+j-z.a),w])}fim()})});
    /* níveis */
    var lab=[];LV.forEach(function(l){var Y=y(l[0]);s+=Ln(l[2]?0:pw*.55,Y,xr,Y,l[2]||(l[0]>px?'var(--bull)':'var(--bear)'),l[2]?1:1.5,l[2]?' stroke-dasharray="1.5 4"':'');lab.push({y:Y,t:l[1]+' '+pt(l[0]),bg:l[2]||'var(--wash)',fg:l[3]||'var(--ink)',b:!l[2]})});
    /* velas */
    var D=[];S.forEach(function(z){junta(z.B.slice(z.a),k).forEach(function(q,i){D.push([z.x0+i*k,q])})});var bw=Math.max(1,st*k*.62),A={u:'',d:'',ru:'',rd:''};
    D.forEach(function(d){var q=d[1],X=x(d[0])+st*k/2,u=q[4]>=q[1],a=y(Math.max(q[1],q[4])),e=Math.max(y(Math.min(q[1],q[4])),a+1);A[u?'u':'d']+='M'+X.toFixed(1)+' '+y(q[2]).toFixed(1)+'V'+y(q[3]).toFixed(1);A[u?'ru':'rd']+='M'+(X-bw/2).toFixed(1)+' '+a.toFixed(1)+'h'+bw.toFixed(1)+'V'+e.toFixed(1)+'h-'+bw.toFixed(1)+'Z'});
    s+='<path d="'+A.d+'" stroke="var(--ink)" opacity=".85"/><path d="'+A.rd+'" fill="var(--ink)" opacity=".85"/><path d="'+A.u+'" stroke="var(--gam)"/><path d="'+A.ru+'" fill="var(--gam)"/>';
    /* peso de cada strike agora, encostado à direita */
    var LQ=O.linhas(O.N[0],'*',O.met),mq=Math.max.apply(0,LQ.map(function(q){return Math.abs(q[1])}))||1;LQ.forEach(function(q){var Y=y(q[0]*O.E.f),w=Math.abs(q[1])/mq*fw*.42;if(Y>top+2&&Y<H-bot-2&&w>1)s+='<rect x="'+(xr-w)+'" y="'+(Y-1.75)+'" width="'+w+'" height="3.5" rx="1.75" fill="var('+(q[1]<0?'--neg':'--gam')+')" opacity=".9"/>'});
    s+=Ln(0,y(px),xr,y(px),'var(--ink)',1,' stroke-dasharray="2 3"');
    separa(lab,19,top+9,H-bot-9);lab.forEach(function(l){s+=pilula(xr-3,l.q,l.t,l.bg,l.fg,l.t.length*6.1+12)});
    s+='<rect x="'+(xr+1)+'" y="'+(y(px)-9)+'" width="'+(gut-1)+'" height="18" rx="4" fill="var(--ink)"/><text x="'+W+'" dx="-4" y="'+(y(px)+4)+'" text-anchor="end" style="fill:var(--p1);font-weight:750;font-size:11.5px">'+nf(px)+'</text>';
    var ul=-99;C.forEach(function(q,i){var t=hm(q[0]*1000);if(/:00$/.test(t)&&+t.slice(0,2)%(sm?4:3)===0&&x(i)-ul>(sm?46:58)&&x(i)>16&&x(i)<pw-24){s+=T(x(i),H-6,t,'middle');ul=x(i)}});s+=T(pw+4,H-6,sm?'até '+hm(t1):'modelo até às '+hm(t1));
    el.innerHTML='<svg height="'+H+'" viewBox="0 0 '+W+' '+H+'" role="img" aria-label="NQ com o gamma de cada strike ao longo do tempo e o mapa até ao fecho">'+s+'<g></g></svg><div class="tip"></div>';
    var svg=el.firstChild,cr=svg.lastChild,tip=el.lastChild;svg.onpointermove=function(e){var q=svg.getBoundingClientRect(),mx=e.clientX-q.left,my=e.clientY-q.top;if(mx>xr||my<top||my>H-bot)return svg.onpointerleave();var p=hi-(my-top)/(H-top-bot)*(hi-lo),t='<b>'+pt(p)+'</b> ('+sgn(p-px)+' pts)<br>QQQ '+nf(p/O.E.f,2);cr.innerHTML=Ln(0,my,xr,my,'var(--mut)')+Ln(mx,top,mx,H-bot,'var(--mut)');
      if(mx<pw){var c=C[Math.min(n-1,Math.floor(mx/st))];t+='<br>'+hm(c[0]*1000)+' · '+pt(c[4])}else if(M){var u=M.em((mx-pw)/fw*(M.W-1),(my-top)/(H-top-bot)*(M.H-1));t+='<br>Às '+hm(O.t0+(mx-pw)/fw*(t1-O.t0))+': '+(u<0?'−':'+')+nf(Math.abs(u))+' M$'}tipAt(tip,el,mx,my,t)};
    svg.onpointerleave=function(){tip.style.display='none';cr.innerHTML=''}}
  onSize(el,draw);return function(){if(el.clientWidth>150)draw(el.clientWidth)}}

/* notícias fortes que caem em cada vencimento: o primeiro que ainda está vivo à hora da notícia */
function comNoticia(O,D,exps){var R={};(D&&D.agenda||[]).forEach(function(a){var t=Date.parse(a[0]);if(t<Date.now()-36e5)return;var e=exps.filter(function(e){return O.fecho(e)>t})[0];if(e)(R[e]=R[e]||[]).push([a[1],t])});return R}
function milM(v){v=Math.abs(v);return v>=1000?nf(v/1000,1)+' mil M$':nf(v)+' M$'}
/* os últimos dias lado a lado: velas, o gamma que cada strike tinha em cada dia, NY AM e PM, highs e lows por tirar e o preço com mais dinheiro */
function diasChart(el,O,D,get){
  var AM=[0,18],PM=[48,78],dia=function(z){return O.fecho(z.d)-234e5};
  /* gamma de cada strike de 10 em 10 minutos, com os contratos dessa manhã; depois da última vela o preço fica parado e só anda o relógio */
  function rails(z){if(!z.c||z.r)return;var a=dia(z),U=z.c.e.map(function(e){return O.fecho(e)}),P=[],j=0,S=z.b.length?z.b[0][1]:D.px,mx=0;for(var i=0;i<78;i+=2){while(j<z.b.length&&z.b[j][0]<=i+1)S=z.b[j++][4];P.push(S/z.f)}
    z.r=z.c.k.map(function(k){return [k[0],P.map(function(s,i){var t=a+i*6e5,v=0;k[1].forEach(function(o,m){if(o&&U[m]>t)v+=O.expo(s,k[0],o,U[m],t,3600000,'g')});v/=1e6;mx=Math.max(mx,Math.abs(v));return v})]});z.mx=mx||1}
  function draw(W){
    var h=get(),sm=W<620,A=D.d.slice(sm?-5:-6),H=innerWidth<1000?430:600,gl=sm?0:44,gut=sm?46:58,xe=W-gut,xr=xe-(sm?0:138),top=8,bot=24,px=h.px,G=h.gamma&&h.gamma.niveis||{},s='',cor={},claro=document.documentElement.dataset.t==='claro';['--gam','--neg'].forEach(function(n){cor[n]=rgb(n).join(',')});
    A.forEach(rails);var hoje=A[A.length-1],LEN=A.map(function(z){return z!==hoje&&z.b.length&&z.b[z.b.length-1][0]<50?42:78}),gap=sm?3:8,st=(xr-gl-gap*(A.length-1))/LEN.reduce(function(a,b){return a+b},0),X0=[],c=gl;A.forEach(function(z,i){X0.push(c);c+=LEN[i]*st+gap});
    var V=[];A.forEach(function(z){z.b.forEach(function(q){V.push(q[2],q[3])})});var hi=Math.max.apply(0,V.concat(px)),lo=Math.min.apply(0,V.concat(px)),R=hi-lo,LV=[[G.cw,'Call wall','var(--gam)'],[G.pw,'Put wall','var(--neg)'],[G.zg,'Zero gamma','var(--ink)']].filter(function(l){return l[0]&&l[0]<hi+R*.25&&l[0]>lo-R*.25});
    LV.forEach(function(l){hi=Math.max(hi,l[0]);lo=Math.min(lo,l[0])});hi+=R*.05;lo-=R*.05;var y=function(v){return top+(hi-v)/(hi-lo)*(H-top-bot)},k=[1,2,3,6].filter(function(k){return st*k>=(sm?3.4:3)})[0]||6;
    /* o brilho: só os strikes que pesam acendem */
    var cv=document.createElement('canvas'),q=Math.min(3,window.devicePixelRatio||1),g;cv.width=W*q;cv.height=H*q;g=cv.getContext('2d');g.scale(q,q);g.globalCompositeOperation=claro?'source-over':'lighter';
    A.forEach(function(z,i){if(!z.r)return;z.r.forEach(function(r){var Y=y(r[0]*z.f);if(Y<top+2||Y>H-bot-2)return;for(var j=0;j*2<LEN[i];j++){var v=r[1][j],p=Math.abs(v)/z.mx,a=Math.min(1,Math.pow(p,.95)*1.15);if(a<.03)continue;var x=Math.round((X0[i]+j*2*st)*q)/q,w=Math.round((X0[i]+Math.min(LEN[i],j*2+2)*st)*q)/q-x,C=cor[v<0?'--neg':'--gam'],e=1+p*(sm?1.8:2.6);
      [[e*5,.12],[e*2.4,.26],[e,1]].forEach(function(l){g.fillStyle='rgba('+C+','+Math.min(1,a*l[1]).toFixed(3)+')';g.fillRect(x,Y-l[0]/2,w,l[0])})}})});
    var ps=[25,50,100,200,250,500].filter(function(q){return (hi-lo)/q<=(sm?9:13)})[0]||1000,ocupa=[px].concat(sm?LV.map(function(l){return l[0]}):[]);for(var v=Math.ceil(lo/ps)*ps;v<hi;v+=ps)if(ocupa.every(function(o){return Math.abs(y(v)-y(o))>15}))s+=T(W,y(v)+4,nf(v),'end');
    if(gl){var qs=[1,2,5,10].filter(function(q){return (hi-lo)/hoje.f/q<=16})[0]||20;for(v=Math.ceil(lo/hoje.f/qs)*qs;v*hoje.f<hi;v+=qs)s+=T(0,y(v*hoje.f)+4,nf(v))}
    /* dias e sessões */
    A.forEach(function(z,i){var x=X0[i],w=LEN[i]*st;if(i)s+=Ln(x-gap/2,top,x-gap/2,H-bot,'var(--line)');var d=dday(z.d,sm?{day:'numeric',month:'numeric'}:{weekday:'short',day:'numeric',month:'numeric'}).replace('.','');s+=T(x+w/2,H-6,z===hoje?'Hoje':d,'middle',z===hoje?'k b':'k');
      [[AM,'ny-am'],[PM,'ny-pm']].forEach(function(e){var B=z.b.filter(function(q){return q[0]>=e[0][0]&&q[0]<e[0][1]});if(B.length<3||e[0][0]>=LEN[i])return;var a=y(Math.max.apply(0,B.map(function(q){return q[2]})))-3,b=y(Math.min.apply(0,B.map(function(q){return q[3]})))+3,X=x+e[0][0]*st,L=(Math.min(e[0][1],LEN[i])-e[0][0])*st;
        s+='<rect x="'+X+'" y="'+a+'" width="'+L+'" height="'+(b-a)+'" rx="2" fill="var(--gam)" fill-opacity=".07" stroke="var(--gam)" stroke-opacity=".4"/>';if(!sm)s+='<text x="'+(X+4)+'" y="'+(a-5)+'" style="font-size:11px;fill:var(--mut)">'+e[1]+'</text>'})});
    /* highs e lows que ninguém voltou a tirar */
    var xt=function(t){for(var i=A.length-1;i>=0;i--){var a=dia(A[i]);if(t*1000>=a)return X0[i]+Math.min(LEN[i],(t*1000-a)/3e5)*st}return gl};
    (D.liq||[]).forEach(function(l){var Y=y(l[1]);if(Y<top+4||Y>H-bot-4)return;var x=xt(l[2]);s+=Ln(x,Y,xr,Y,'var(--ink)',1,' opacity=".55"')+'<circle cx="'+x+'" cy="'+Y+'" r="2" fill="var(--ink)"/>'});
    /* o preço onde se negociou mais dinheiro em cada dia */
    var lab=[];(D.vol||[]).forEach(function(l){var i=A.findIndex(function(z){return z.d===l[0]}),Y=y(l[1]);if(i<0||Y<top+4||Y>H-bot-4)return;s+=Ln(X0[i],Y,xr,Y,'var(--amb)',1.2,' stroke-dasharray="5 4" opacity=".85"');lab.push({y:Y,t:ddc(l[0])+' · '+milM(l[3]),c:'var(--amb)'})});
    /* velas */
    var P={u:'',d:'',ru:'',rd:''},bw=Math.max(1,st*k*.64);A.forEach(function(z,i){junta(z.b,k).forEach(function(q){var X=X0[i]+(q[0]+k/2)*st,u=q[4]>=q[1],a=y(Math.max(q[1],q[4])),e=Math.max(y(Math.min(q[1],q[4])),a+1);P[u?'u':'d']+='M'+X.toFixed(1)+' '+y(q[2]).toFixed(1)+'V'+y(q[3]).toFixed(1);P[u?'ru':'rd']+='M'+(X-bw/2).toFixed(1)+' '+a.toFixed(1)+'h'+bw.toFixed(1)+'V'+e.toFixed(1)+'h-'+bw.toFixed(1)+'Z'})});
    s+='<path d="'+P.d+'" stroke="var(--ink)"/><path d="'+P.rd+'" fill="var(--ink)"/><path d="'+P.u+'" stroke="var(--gam)"/><path d="'+P.ru+'" fill="var(--gam)"/>';
    LV.forEach(function(l){var Y=y(l[0]);s+=Ln(X0[A.length-1],Y,xr,Y,l[2],1,' stroke-dasharray="1.5 4"');lab.push({y:Y,t:l[1]+' '+pt(l[0]),n:l[0],bg:l[2],m:l[1]})});
    /* no computador as etiquetas têm uma coluna só delas; no telemóvel fica o número no eixo e o nome por cima da linha, para não tapar o dia de hoje */
    if(sm){lab=lab.filter(function(l){return l.bg});lab.push({y:y(px),px:1});separa(lab,19,top+9,H-bot-9);lab.forEach(function(l){if(l.px)return;s+='<text x="'+(xr-2)+'" y="'+(l.y-4)+'" text-anchor="end" style="font-size:10.5px;font-weight:650;fill:var(--ink);paint-order:stroke;stroke:var(--p1);stroke-width:3px">'+l.m+'</text>'+pilula(W,l.q,nf(l.n),l.bg,'var(--p1)',gut-1)})}
    else{separa(lab,19,top+9,H-bot-9);lab.forEach(function(l){s+='<path d="M'+xr+' '+l.y+'L'+(xr+8)+' '+l.q+'" stroke="'+(l.c||l.bg)+'" fill="none"/>'+(l.bg?pilula(xe-2,l.q,l.t,l.bg,'var(--p1)',128):T(xr+12,l.q+4,l.t,'','k'))})}
    var qp=(lab.filter(function(l){return l.px})[0]||{q:y(px)}).q;
    s+=Ln(gl,y(px),xe,y(px),'var(--ink)',1,' stroke-dasharray="2 3" opacity=".7"')+'<rect x="'+(xe+1)+'" y="'+(qp-9)+'" width="'+(gut-1)+'" height="18" rx="4" fill="var(--ink)"/><text x="'+W+'" dx="-4" y="'+(qp+4)+'" text-anchor="end" style="fill:var(--p1);font-weight:750;font-size:11.5px">'+nf(px)+'</text>';
    el.innerHTML='<svg height="'+H+'" viewBox="0 0 '+W+' '+H+'" role="img" aria-label="NQ nos últimos dias, na sessão de Nova Iorque, com o gamma que cada strike tinha em cada dia"><image href="'+cv.toDataURL()+'" width="'+W+'" height="'+H+'"/>'+s+'<g></g></svg><div class="tip"></div>';
    var svg=el.firstChild,cr=svg.lastChild,tip=el.lastChild;svg.onpointermove=function(e){var r=svg.getBoundingClientRect(),mx=e.clientX-r.left,my=e.clientY-r.top,i=-1;X0.forEach(function(x,j){if(mx>=x&&mx<=x+LEN[j]*st)i=j});if(i<0||my<top||my>H-bot)return svg.onpointerleave();
      var z=A[i],p=hi-(my-top)/(H-top-bot)*(hi-lo),m=Math.min(77,Math.floor((mx-X0[i])/st)),b=z.b.filter(function(q){return q[0]<=m}).pop(),t='<b>'+pt(p)+'</b> · QQQ '+nf(p/z.f,2)+'<br>'+cap(dday(z.d,{weekday:'short',day:'numeric',month:'short'}))+', '+hm(dia(z)+m*3e5)+(b&&(z.b[z.b.length-1][0]>=m)?' · '+pt(b[4]):'');
      if(z.r){var n=z.r.reduce(function(a,q){return Math.abs(q[0]*z.f-p)<Math.abs(a[0]*z.f-p)?q:a}),g=n[1][Math.min(38,m>>1)];if(Math.abs(n[0]*z.f-p)<z.f*.6)t+='<br>Strike '+nf(n[0])+': '+(g<0?'−':'+')+milM(g)}
      cr.innerHTML=Ln(gl,my,xr,my,'var(--mut)')+Ln(mx,top,mx,H-bot,'var(--mut)');tipAt(tip,el,mx,my,t)};svg.onpointerleave=function(){tip.style.display='none';cr.innerHTML=''}}
  onSize(el,draw);return function(){if(el.clientWidth>150)draw(el.clientWidth)}}
