// motor de teste: dados próprios (NQ e ES) para o PineTS
import { PineTS } from 'pinets';
import fs from 'fs';
const TF={ '1':60,'5':300,'15':900,'30':1800,'60':3600,'240':14400,'1D':86400,'D':86400,'1W':604800,'W':604800};
const ny=new Intl.DateTimeFormat('en-US',{timeZone:'America/New_York',hourCycle:'h23',year:'numeric',month:'numeric',day:'numeric',hour:'numeric',minute:'numeric'});
const offc=new Map();
export function nyoff(t){const k=Math.floor(t/3600e3);if(offc.has(k))return offc.get(k);const p=Object.fromEntries(ny.formatToParts(new Date(k*3600e3)).map(x=>[x.type,+x.value]));const o=Date.UTC(p.year,p.month-1,p.day,p.hour,p.minute)-k*3600e3;offc.set(k,o);return o}
export function agg(b,sec){const m=new Map();for(const x of b){const o=nyoff(x.openTime),l=x.openTime+o+6*3600e3;let s;
  if(sec>=604800){const d=Math.floor(l/86400e3);const w=Math.floor((d+3)/7)*7-3;s=w*86400e3}else if(sec>=86400)s=Math.floor(l/86400e3)*86400e3;else{const d=Math.floor(l/86400e3)*86400e3;s=d+Math.floor((l-d)/(sec*1e3))*sec*1e3}
  const k=s-6*3600e3-o;let c=m.get(s);if(!c){c={openTime:k,open:x.open,high:x.high,low:x.low,close:x.close,volume:0,closeTime:k+sec*1e3};m.set(s,c)}
  c.high=Math.max(c.high,x.high);c.low=Math.min(c.low,x.low);c.close=x.close;c.volume+=x.volume}return [...m.values()]}
export class P{constructor(src){this.src=src;this.c=new Map();this.log=new Set()}
 configure(){}
 bars(sym,tf){const s=/QQQ/.test(sym)?'QQ':/ES/.test(sym)?'ES':'NQ';const key=s+tf;if(this.c.has(key))return this.c.get(key);const sec=TF[tf]??(()=>{throw new Error('tf '+tf)})();
  const S=this.src[s];const cand=Object.keys(S).map(Number).filter(x=>x<=sec&&sec%x===0).sort((a,b)=>b-a);
  let r=cand.length? (cand.includes(sec)?S[sec]:agg(S[sec>=3600&&S[3600]?3600:cand[0]],sec)):[];
  this.c.set(key,r);return r}
 async getMarketData(sym,tf,limit,s,e){this.log.add(sym+'|'+tf);let r=this.bars(sym,String(tf));if(s)r=r.filter(x=>x.closeTime>s);if(e)r=r.filter(x=>x.openTime<=e);if(limit&&!s)r=r.slice(-limit);return r.map(x=>({...x}))}
 async getSymbolInfo(t){return {ticker:/ES/.test(t)?'ES1!':'NQ1!',tickerid:/ES/.test(t)?'CME_MINI:ES1!':'CME_MINI:NQ1!',prefix:'CME_MINI',root:/ES/.test(t)?'ES':'NQ',type:'futures',currency:'USD',basecurrency:'',timezone:'America/New_York',session:'1800-1700',mintick:0.25,minmove:1,pricescale:4,pointvalue:20,volumetype:'base',description:'',country:'US'}}}
export function load(f){return JSON.parse(fs.readFileSync(f,'utf8'))}
export async function run(src,code,sym,tf,limit,s,e){const p=new P(src);const t=new PineTS(p,sym,tf,limit,s,e);t.setAlertMode?.('all');const r=await t.run(code);return {r,p}}
