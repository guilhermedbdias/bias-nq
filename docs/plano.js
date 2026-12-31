/* Plano e TDA: dados guardados no browser (chaves plano-* e plano-tda-*) e checklist */
var CHK=[
 ['TDA (top-down)',['HTF AMD definido (bullish ou bearish)','DOL principal identificada','LTF AMD identificado','OB de alta probabilidade (feito por manipulação, tira estrutura, boa reação)','Limit colocado; à espera do entry trigger / OB chain']],
 ['Checklist final',['Bias HTF claro e narrativa do dia definida','Estrutura AMD percebida; estrutura clara tirada','Protegido / não protegido marcado, sempre com AMD presente','BOS visto nos ciclos AMD e IDM','Liquidez identificada; IDM + BOS + POI alinhados','OTE marcado (onde o mercado rejeita)','Entry trigger definido (SMT, order block) e VWAP tocado ou não','SVP/PVP: VAH e VAL rejeitam? o POC segura o preço?','Há SMT com o ES?','Atenção a fake IDM (só tirou o low e enganou)','Nunca operar no meio do range, sempre numa extremidade']]];
var CHK_TOTAL=CHK.reduce(function(s,g){return s+g[1].length},0);
function todayKey(){var d=new Date();return 'plano-'+d.getFullYear()+'-'+(d.getMonth()+1)+'-'+d.getDate()}
function loadPlan(k){try{return JSON.parse(localStorage.getItem(k||todayKey()))||{c:{}}}catch(e){return {c:{}}}}
function savePlan(p,k){try{localStorage.setItem(k||todayKey(),JSON.stringify(p))}catch(e){}}
