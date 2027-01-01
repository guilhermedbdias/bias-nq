/* Treino: refaz os dados de um dia passado até à hora em que se parou o replay. O que veio depois vai à parte, em "depois" */
var TRE={S:5,W:4,P:.15};
function tHora(m){m=(m+1080)%1440;return ('0'+Math.floor(m/60)).slice(-2)+':'+('0'+m%60).slice(-2)}
function tMin(h){var p=String(h).split(':');return ((+p[0]*60+ +p[1])-1080+1440)%1440}
/* hora de Nova Iorque em Lisboa nesse dia */
function tLx(d,h){var x=new Date(d+'T12:00:00Z'),f=function(z){return +new Intl.DateTimeFormat('en-GB',{timeZone:z,hour:'2-digit',hourCycle:'h23'}).format(x)},q=(+h.slice(0,2)+f('Europe/Lisbon')-f('America/New_York')+24)%24;return ('0'+q).slice(-2)+h.slice(2)}
/* o contrato muda de três em três meses e o preço salta: os dias de antes do salto não se misturam com os de depois */
function tRolo(H){for(var i=H.length-1;i>0;i--){var m=+H[i].d.slice(5,7),d=+H[i].d.slice(8),a=H[i-1].v,s=H[i].v[0][1]/a[a.length-1][4]-1;if(m%3===0&&d>=9&&d<=20&&Math.abs(s)>.0075)return i}return 0}
function tVol(B,S){var lo=1e9,hi=-1e9,V={};B.forEach(function(b){if(!(b[5]>0))return;var a=Math.floor(b[3]/S),z=Math.floor(b[2]/S);lo=Math.min(lo,a);hi=Math.max(hi,z);for(var k=a;k<=z;k++)V[k]=(V[k]||0)+b[5]/(z-a+1)});var p=[];for(var k=lo;k<=hi;k++)p.push(V[k]||0);return {lo:lo,p:p}}
/* HVN: a mesma conta do vp.py */
function tNos(B){var x=tVol(B,TRE.S),p=x.p,n=p.length,q=[],r=[],w=TRE.W,g=[],s=0,i,j,mx=0;if(!n)return [];for(j=-3*w;j<=3*w;j++){g.push(Math.exp(-.5*j*j/w/w));s+=g[g.length-1]}
  for(i=0;i<n;i++){var v=0;for(j=-3*w;j<=3*w;j++)if(p[i+j])v+=p[i+j]*g[j+3*w]/s;q.push(v);mx=Math.max(mx,v)}q=q.map(function(v){return v/mx});
  for(i=1;i<n-1;i++)if(q[i]>=q[i-1]&&q[i]>q[i+1]){var a=9,b=9;for(j=i-1;j>=0&&q[j]<=q[i];j--)a=Math.min(a,q[j]);for(j=i+1;j<n&&q[j]<=q[i];j++)b=Math.min(b,q[j]);if(q[i]-Math.max(a,b)>=TRE.P)r.push([(x.lo+i+.5)*TRE.S,Math.round(q[i]*100)])}
  return r}
/* POC e zona com 70% do volume */
function tVA(B){var x=tVol(B,10),p=x.p,t=p.reduce(function(a,b){return a+b},0);if(!t)return null;var c=p.indexOf(Math.max.apply(0,p)),a=c,b=c,s=p[c];while(s<.7*t&&(a>0||b<p.length-1)){var u=b<p.length-1?p[b+1]:-1,d=a>0?p[a-1]:-1;if(u>=d)s+=p[++b];else s+=p[--a]}return {poc:(x.lo+c)*10+5,vah:(x.lo+b)*10+10,val:(x.lo+a)*10}}
function tHL(B){return B.length?[Math.max.apply(0,B.map(function(b){return b[2]})),Math.min.apply(0,B.map(function(b){return b[3]}))]:null}
function tJunta(B,n){var o=[],u=null;B.forEach(function(b){var k=Math.floor(b[0]/n)*n;if(!u||u[0]!==k){u=[k,b[1],b[2],b[3],b[4]];o.push(u)}else{u[2]=Math.max(u[2],b[2]);u[3]=Math.min(u[3],b[3]);u[4]=b[4]}});return o.map(function(b){return [tHora(b[0])].concat(b.slice(1))})}
function tSem(d){var x=new Date(d+'T12:00:00Z');x.setUTCDate(x.getUTCDate()-(x.getUTCDay()+6)%7);return x.toISOString().slice(0,10)}
/* H: sessões anteriores, da mais velha para a mais nova; D: o dia; T: minuto da sessão em que se parou; x: {ev,niv} */
function tPacote(H,D,T,x,txt){
  var A=D.v.filter(function(b){return b[0]+5<=T}),Z=D.v.filter(function(b){return b[0]+5>T&&b[0]<1380});if(A.length<3||!H.length)return null;
  var px=A[A.length-1][4],on=H[H.length-1],hl=tHL(on.v),L=[],toc=function(v,de){return A.some(function(b){return b[0]>=de&&b[2]>=v&&b[3]<=v})},poe=function(n,v,de,sem){if(v!=null)L.push([n,v,toc(v,de||0)||(sem||[]).some(function(b){return b[2]>=v&&b[3]<=v})?'já tocado':'por tocar'])};
  poe('PDH',hl[0]);poe('PDL',hl[1]);poe('Fecho de ontem',on.v[on.v.length-1][4]);var s=tSem(D.d),W=[].concat.apply([],H.filter(function(h){var q=new Date(s+'T12:00:00Z');q.setUTCDate(q.getUTCDate()-7);return tSem(h.d)===q.toISOString().slice(0,10)}).map(function(h){return h.v}));if(W.length>700){var w=tHL(W),ja=[].concat.apply([],H.filter(function(h){return tSem(h.d)===s}).map(function(h){return h.v}));poe('PWH',w[0],0,ja);poe('PWL',w[1],0,ja)}
  [['da Ásia',60,480],['de Londres',480,840],['overnight',0,930]].forEach(function(j){if(T<j[2])return;var q=tHL(A.filter(function(b){return b[0]>=j[1]&&b[0]<j[2]}));if(q){poe('Máximo '+j[0],q[0],j[2]);poe('Mínimo '+j[0],q[1],j[2])}});poe('Abertura da sessão',A[0][1]);var mn=A.filter(function(b){return b[0]===360})[0];if(mn)poe('Meia-noite de NY',mn[1],365);
  var va=tVA(on.v);if(va){poe('POC de ontem',va.poc);poe('VAH de ontem',va.vah);poe('VAL de ontem',va.val)}
  var u=H.slice(-10).map(function(h){var q=tHL(h.v);return q[0]-q[1]}),R=u.reduce(function(a,b){return a+b},0)/u.length,ro=tRolo(H.concat([D])),h5=[].concat.apply([],(ro<H.length?H.slice(Math.max(ro,H.length-5)):[]).map(function(h){return h.v})),r5=tHL(h5.concat(A)),f=tHL(A);
  L.sort(function(a,b){return b[1]-a[1]});
  var o={analise:txt,treino:{dia:D.d,hora_ny:tHora(T)},atualizado:new Date().toISOString(),preco:px,niveis:L,hvn_5_dias:h5.length?tNos(h5):[],range_5_dias:[r5[1],r5[0]],posicao_no_range_pct:Math.round((px-r5[1])/(r5[0]-r5[1])*100),hoje_ate_agora:{maximo:f[0],minimo:f[1],andou:f[0]-f[1]},dia_normal_anda:Math.round(R),stop_ruido:Math.round(.15*R)},
    ev=(x&&x.ev||[]).filter(function(e){return e.d===D.d});o.noticias_ny=ev.length?ev.map(function(e){return [e.h,(e.k+' '+(e.s||'')).trim(),'forte']}):'nenhuma das fortes (CPI, emprego, PPI, PCE, ISM, Fed)';
  var n=(x&&x.niv||[]).filter(function(q){return q.d===D.d})[0];o.gamma=n&&n.f?{call_wall:n.c&&Math.round(n.c*n.f),put_wall:n.p&&Math.round(n.p*n.f),zero_gamma:n.z||null}:'sem dados de gamma desse dia';
  if(ro&&ro>=H.length-5)o.aviso=ro===H.length?'Nesse dia o contrato mudou e o preço saltou: os níveis de ontem são do contrato antigo.':'O contrato mudou nessa semana: os HVN só contam os dias do contrato novo.';
  o.velas_15m_ny=tJunta(A,15);o.velas_1h_dias_anteriores=H.slice(-3).map(function(h){return {dia:h.d,velas:tJunta(h.v,60)}});o.depois=tJunta(Z,15);
  return o}
