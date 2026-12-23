// Corre um indicador e diz o que desenhou. Uso: node simula.mjs codigo.pine [timeframe em minutos] [velas.csv do TradingView]
import {run} from './motor.mjs';import fs from 'fs';
const [src,tf='5',csv]=process.argv.slice(2);let b=[];
if(csv){const [h,...l]=fs.readFileSync(csv,'utf8').trim().split(/\r?\n/).map(x=>x.split(',')),c=n=>h.findIndex(x=>x.trim().toLowerCase()===n);
  b=l.map(x=>{const q=x[c('time')],t=/^\d+$/.test(q)?+q*1000:Date.parse(q);return {openTime:t,open:+x[c('open')],high:+x[c('high')],low:+x[c('low')],close:+x[c('close')],volume:+x[c('volume')]||0}})}
else{let s=7,p=28000;const r=()=>(s=(s*16807)%2147483647)/2147483647,passo=tf==='1'?6e4:3e5,fim=Math.floor(Date.now()/36e5)*36e5;
  for(let t=fim-(passo===6e4?4:12)*864e5;t<fim;t+=passo){const d=new Date(t),w=d.getUTCDay(),u=d.getUTCHours();if(w===6||w===0&&u<23||w===5&&u>=22||u===22)continue;
    const k=(u>=14&&u<21?2.2:1)*(passo===6e4?.5:1),o=p,c=o+(r()-.5)*30*k,f=x=>Math.round(x*4)/4;b.push({openTime:t,open:f(o),high:f(Math.max(o,c)+r()*12*k),low:f(Math.min(o,c)-r()*12*k),close:f(c),volume:Math.round((400+r()*900)*k)});p=c}}
const base=Math.min(...b.slice(1).map((x,i)=>x.openTime-b[i].openTime))/1000;b.forEach(x=>x.closeTime=x.openTime+base*1000);
if(+tf*60<base){console.error('As velas são de '+base/60+' min. Usa um timeframe igual ou maior.');process.exit(1)}
// o indicador pode pedir velas de 1 minuto; sem elas usa a vela inteira
const S={NQ:{[base]:b},ES:{[base]:b},QQ:{[base]:b}};if(base>60)for(const k in S)S[k][60]=[];
const code=fs.readFileSync(src,'utf8').replaceAll('chart.fg_color','#131722').replaceAll('chart.bg_color','#ffffff');
const {r}=await run(S,code,'CME_MINI:NQ1!',tf,2000),D=k=>(r.plots[k]?.data[0]?.value||[]).filter(x=>!x._deleted);
console.log(`${b.length} velas${csv?'':' inventadas'}. Correu sem erros. Caixas ${D('__boxes__').length}, linhas ${D('__lines__').length}, etiquetas ${D('__labels__').length}, alertas ${(r.alerts||[]).length}`);
for(const k in r.plots)if(!k.startsWith('__'))console.log('linha "'+k+'":',r.plots[k].data.at(-1)?.value);
for(const l of D('__labels__').slice(-5))console.log('etiqueta:',String(l.text).replace(/\n/g,' / '));
for(const t of D('__tables__'))console.log((t.cells||[]).map(x=>x.map(c=>c?.text||'').join(' | ')).filter(x=>/[^ |]/.test(x)).join('\n'));
