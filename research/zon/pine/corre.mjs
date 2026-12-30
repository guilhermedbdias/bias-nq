import {run,load} from '/tmp/pine/motor.mjs';import fs from 'fs';
const [src,tf,lim,out]=process.argv.slice(2);let code=fs.readFileSync(src,'utf8').replaceAll('chart.fg_color','#131722').replaceAll('chart.bg_color','#ffffff');
const t=Date.now(),{r}=await run(load('vel.json'),code,'CME_MINI:NQ1!',tf,+lim),D=k=>(r.plots[k]?.data[0]?.value||[]).filter(x=>!x._deleted);
const g=k=>D(k).map(x=>{const o={};for(const q in x)if(typeof x[q]!=='object'&&typeof x[q]!=='function')o[q]=x[q];if(x.points)o.points=x.points;return o});
fs.writeFileSync(out,JSON.stringify({l:g('__lines__'),b:g('__boxes__'),e:g('__labels__'),p:g('__polylines__'),t:D('__tables__').map(t=>(t.cells||[]).map(x=>x.map(c=>c?.text||'')))}));
console.log(src,tf,((Date.now()-t)/1000).toFixed(1)+'s','caixas',D('__boxes__').length,'linhas',D('__lines__').length,'etiquetas',D('__labels__').length,'perfis',D('__polylines__').length,'alertas',(r.alerts||[]).length,Object.keys(r.plots).join(','));
for(const l of D('__labels__').slice(-9))console.log(' etiqueta',l.y,String(l.text).replace(/\n/g,' / '));
for(const t of D('__tables__'))console.log((t.cells||[]).map(x=>x.map(c=>c?.text||'').join(' | ')).filter(x=>/[^ |]/.test(x)).join('\n'));
