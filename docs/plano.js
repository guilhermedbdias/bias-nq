/* Plano e TDA: dados guardados no browser (chaves plano-* e plano-tda-*) e checklist */
var CHK=[
 ['TDA (top-down)',['HTF AMD definido (bullish ou bearish)','DOL principal identificada','LTF AMD identificado','OB de alta probabilidade (feito por manipulação, tira estrutura, boa reação)','Limit colocado; à espera do entry trigger / OB chain']],
 ['Checklist final',['Bias HTF claro e narrativa do dia definida','Estrutura AMD percebida; estrutura clara tirada','Protegido / não protegido marcado, sempre com AMD presente','BOS visto nos ciclos AMD e IDM','Liquidez identificada; IDM + BOS + POI alinhados','OTE marcado (onde o mercado rejeita)','Entry trigger definido (SMT, order block) e VWAP tocado ou não','SVP/PVP: VAH e VAL rejeitam? o POC segura o preço?','Há SMT com o ES?','Atenção a fake IDM (só tirou o low e enganou)','Nunca operar no meio do range, sempre numa extremidade']]];
var CHK_TOTAL=CHK.reduce(function(s,g){return s+g[1].length},0);
function todayKey(){var d=new Date();return 'plano-'+d.getFullYear()+'-'+(d.getMonth()+1)+'-'+d.getDate()}
function loadPlan(k){try{return JSON.parse(localStorage.getItem(k||todayKey()))||{c:{}}}catch(e){return {c:{}}}}
function savePlan(p,k){try{localStorage.setItem(k||todayKey(),JSON.stringify(p))}catch(e){}}
/* dois cenários a partir da liquidez que falta tirar: de que lado varre, onde é o alvo e quando deixa de valer */
function cenarios(h){
  var px=h.px,G=[],mn=(h.stop||40)*1.5;(h.levels||[]).forEach(function(l){if(LIQ.indexOf(l.k)<0||l.taken||l.v===px)return;var g=G.filter(function(q){return Math.abs(q.v-l.v)<2})[0];if(g)g.n.push(l.name);else G.push({v:l.v,p:l.p,n:[l.name]})});
  var lado=function(s){return G.filter(function(g){return (g.v-px)*s>0}).sort(function(a,b){return (a.v-b.v)*s})};
  return [1,-1].map(function(s){var v=lado(-s)[0],a=lado(s).filter(function(g){return (g.v-px)*s>=mn})[0];if(!v||!a)return null;var n=function(g){return g.n.join(' e ')+' '+pt(g.v)};
    return {bias:s>0?'Alta':'Baixa',v:v,a:a,dol:n(a),que:'Varrer '+n(v)+', BOS para '+(s>0?'cima':'baixo')+' com a vela fechada e ir buscar '+n(a)+'.',nao:'Não vale se fechar e aguentar '+(s>0?'abaixo':'acima')+' de '+pt(v.v)+'.'}}).filter(Boolean)}
