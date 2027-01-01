/* Antes de entrar: junta a estratégia, a conta e o mercado numa só resposta. Só contas, sem tocar na página, para se poder testar. */
var ENT={pct:8,custo:1.5};
/* contratos de MNQ que cabem numa conta: uma parte do que falta até ela acabar */
function eCont(falta,pct,st){var um=st*2+ENT.custo;return st>0&&falta>0?Math.floor(falta*pct/100/um+1e-9):0}
/* x: e,s,a (entrada, stop, alvo), idm,bos,ext, bias ('Alta'|'Baixa'|...), hoje (rHoje), not (notícia forte perto), ruido (% ao acaso em 30 min), contas [{nome,falta}], pct */
function eExame(x){
  if(!(x.e>0&&x.s>0)||x.e===x.s)return {v:'falta',m:[],c:[]};
  var up=x.s<x.e,st=Math.abs(x.e-x.s),temA=x.a>0,rr=temA?(x.a-x.e)*(up?1:-1)/st:null,nao=[],av=[];
  if(temA&&rr<=0)return {v:'falta',erro:'O alvo está do lado errado: com o stop '+(up?'abaixo':'acima')+' da entrada, tem de ficar '+(up?'acima':'abaixo')+'.',m:[],c:[]};
  if(x.hoje&&x.hoje.stop)nao.push('Já chegaste ao teu limite de hoje: '+x.hoje.m.join(', ')+'.');
  if(x.not)nao.push('Notícia forte perto: '+x.not+'. Espera que saia.');
  if(!x.idm)nao.push('Ainda não varreu liquidez (IDM).');
  if(!x.bos)nao.push('Ainda não há BOS com a vela fechada.');
  if(!x.ext)nao.push('Não estás numa extremidade. No meio do range não se entra.');
  var c=(x.contas||[]).filter(function(k){return k.falta>0}).map(function(k){return {nome:k.nome,fase:k.fase,falta:k.falta,cheio:eCont(k.falta,x.pct,st)}});
  if(c.length&&!c.some(function(k){return k.cheio>0}))nao.push('O stop é grande de mais para a conta: nem 1 MNQ cabe no teu risco. Não o apertes para caber.');
  if((x.bias==='Alta'&&!up)||(x.bias==='Baixa'&&up))av.push('É contra o bias que puseste no Plano.');
  if(x.hoje&&x.hoje.L>0&&!x.hoje.stop)av.push('Já perdeste hoje. Esta vai mais pequena.');
  if(x.ruido>=80)av.push('Stop apertado para esta hora: em 30 minutos é tocado em '+x.ruido+'% das entradas ao acaso.');
  if(temA&&rr<1)av.push('O alvo está mais perto do que o stop.');
  var v=nao.length?'nao':av.length?'metade':'sim';
  c.forEach(function(k){k.n=v==='nao'?0:v==='metade'&&k.cheio>1?Math.floor(k.cheio/2):k.cheio;k.risco=k.n*(st*2+ENT.custo)});
  return {v:v,lado:up?'Long':'Short',st:st,rr:rr,empate:temA?(1+ENT.custo/(st*2))/(1+rr):null,nao:nao,av:av,m:nao.concat(av),c:c}}
/* níveis entre a entrada e o alvo, do mais perto para o mais longe */
function eCaminho(L,e,a){return (L||[]).filter(function(l){return l.v>Math.min(e,a)&&l.v<Math.max(e,a)}).sort(function(p,q){return Math.abs(p.v-e)-Math.abs(q.v-e)})}
/* ---- o que as páginas Antes de entrar e Ao vivo partilham ---- */
function eContas(){var o={};try{o=JSON.parse(localStorage.getItem('plano-contas'))||{}}catch(e){}return {pct:o.pct>0?+o.pct:ENT.pct,l:Array.isArray(o.l)?o.l:[]}}
/* o que falta até a conta acabar, menos as perdas do Journal depois de o número ter sido escrito. Os ganhos não contam, porque em muitas firmas o limite sobe com eles */
function eFalta(c,dias){var p=0;if(!(c.falta>0)||!c.nome)return {v:c.falta||0,p:0};Object.keys(dias||{}).forEach(function(k){if(c.d&&k<c.d)return;((dias[k]||{}).trades||[]).forEach(function(t){var v=parseFloat(t.pnl);if((t.firm||'')!==c.nome||!(v<0)||k===c.d&&c.h&&String(t.hora2||t.hora||'')<c.h)return;p-=v})});return {v:Math.max(0,c.falta-p),p:p}}
function eHora(){var d=new Date();return ('0'+d.getHours()).slice(-2)+':'+('0'+d.getMinutes()).slice(-2)}
function eNoticia(ev){var now=Date.now(),e=(ev||[]).filter(function(e){var t=new Date(e.t)-now;return e.imp>=3&&t<20*6e4&&t>-5*6e4})[0];return e?e.name+' às '+hm(e.t):''}
function eTudo(x,ev,ho){var K=eContas(),D=jDays(),st=Math.abs(x.e-x.s),n=nyMin(new Date()).m,b=ho&&st?ho.horas.filter(function(h){return h.m<=n&&n<h.m+30})[0]:null;
  return eExame({e:x.e,s:x.s,a:x.a,idm:x.idm,bos:x.bos,ext:x.ext,bias:loadPlan(todayKey()).bias,hoje:rHoje(rCfg(),D,dKey()),not:eNoticia(ev),ruido:b?rNoise(ho,b,st):null,contas:K.l.map(function(c){return {nome:c.nome,fase:c.fase,falta:eFalta(c,D).v}}),pct:K.pct})}
/* a trade que está marcada, igual nas duas páginas */
function eLe(){try{var t=JSON.parse(localStorage.getItem('nqtrade'));return t&&t.e>0&&t.s>0?t:null}catch(e){return null}}
function eGuarda(t){try{if(t)localStorage.setItem('nqtrade',JSON.stringify(t));else localStorage.removeItem('nqtrade')}catch(e){}}
function eDias(f){var D={days:{}};try{D=JSON.parse(localStorage.getItem('nqj'))||D}catch(e){}D.days=D.days||{};var r=f(D);localStorage.setItem('nqj',JSON.stringify(D));return r}
/* abre a trade no Journal e devolve [dia, id, contratos] */
function eRegista(x,r){var c=r.c.filter(function(c){return c.n>0}),c0=c[0]||r.c[0]||{},k=dKey(),id='e'+Date.now().toString(36);
  eDias(function(D){var d=D.days[k]=D.days[k]||{trades:[]};d.trades=d.trades||[];d.trades.push({id:id,hora:eHora(),hora2:'',sl:String(r.st),dir:r.lado,inst:'MNQ',qty:c0.n?String(c0.n):'',entry:String(x.e),exit:'',pnl:'',firm:c0.nome||'',phase:c0.fase||'',mult:Math.max(1,c.filter(function(z){return z.n===c0.n}).length),grade:'',tf:'',setup:'',notes:'',photos:[],ex:{v:r.v,idm:x.idm?1:0,bos:x.bos?1:0,ext:x.ext?1:0,contra:r.av.some(function(a){return /contra o bias/.test(a)})?1:0}})});
  return [k,id,c0.n||0]}
/* fecha-a com o preço de saída. Sem contratos escritos não inventa o resultado */
function eFecha(j,px){return eDias(function(D){var t=(((D.days[j[0]]||{}).trades)||[]).filter(function(t){return t.id===j[1]})[0];if(!t)return null;var q=parseFloat(t.qty),p=(px-parseFloat(t.entry))*(t.dir==='Short'?-1:1);t.exit=String(px);t.hora2=eHora();if(q>0)t.pnl=String(Math.round(p*q*(t.inst==='NQ'?20:2)*100)/100);return {p:p,pnl:q>0?+t.pnl:null}})}
