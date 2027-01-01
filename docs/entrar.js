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
