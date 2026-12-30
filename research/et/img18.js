const {chromium}=require('playwright'),fs=require('fs'),D=__dirname+'/',v=JSON.parse(fs.readFileSync(D+'v2.json'));
const W=1125,H=615,L=8,R=250,T=14,B=30,n=v.length,k=(W-L-R)/n,y0=27466,y1=27770,X=i=>L+(i+.5)*k,Y=p=>T+(y1-p)/(y1-y0)*(H-T-B),at=m=>L+(m-v[0][0])/2*k,f=p=>p.toLocaleString('pt-PT',{minimumFractionDigits:2}).replace(/^(\d\d)(\d{3})/,'$1 $2').replace(/\./g,' ');
const cz='#4b5563',pt='#111827';let s='';
for(let p=27500;p<=27750;p+=50)s+=`<line x1="${L}" x2="${W-R}" y1="${Y(p)}" y2="${Y(p)}" stroke="#eef0f3"/>`;
const a=at(936),b=at(948);s+=`<rect x="${a}" width="${b-a}" y="${Y(27589)}" height="${Y(27564)-Y(27589)}" fill="#808080" opacity=".35"/><rect x="${a}" width="${b-a}" y="${Y(27639)}" height="${Y(27589)-Y(27639)}" fill="#7e6bc4" opacity=".35"/>`;
v.forEach(([m,o,h,l,c],i)=>{const w=k*.62,x=X(i);s+=`<line x1="${x}" x2="${x}" y1="${Y(h)}" y2="${Y(l)}" stroke="${cz}"/><rect x="${x-w/2}" y="${Y(Math.max(o,c))}" width="${w}" height="${Math.max(1,Math.abs(Y(o)-Y(c)))}" fill="${c>=o?'#fff':cz}" stroke="${cz}"/>`});
const li=(p,x,y,c,d)=>s+=`<line x1="${x}" x2="${y}" y1="${Y(p)}" y2="${Y(p)}" stroke="${c}" ${d||''}/>`,tx=(x,y,t,c,e)=>s+=`<text x="${x}" y="${y}" font-size="14" fill="${c}" ${e||''}>${t}</text>`;
li(27523.5,at(915),at(934),'#9ca3af');li(27589,at(934),b,pt);tx(b+6,Y(27589)+5,'et m2',pt,'font-weight="700" font-style="italic"');
const M=[[27639,'Alvo 2R, +50 pontos','#6b5ab0'],[27589,'Entrada às 9:36',pt],[27564,'Stop, 25 pontos',cz],[27523.5,'Low das 9:14, tirado às 9:34','#6b7280']];
for(const [p,t,c] of M){li(p,p===27523.5?at(938):b+(p===27589?56:0),W-R+4,'#d1d5db','stroke-dasharray="2 3"');tx(W-R+10,Y(p)+5,p===27523.5?'Low das 9:14':t,c);tx(W-6,Y(p)+5,f(p),c,'text-anchor="end"')}
for(const [m,t] of [[880,'8:40'],[900,'9:00'],[920,'9:20'],[940,'9:40'],[960,'10:00']])s+=`<text x="${at(m)+k/2}" y="${H-9}" font-size="13" fill="#6b7280" text-anchor="middle">${t}</text>`;
(async()=>{const br=await chromium.launch(),pg=await br.newPage({viewport:{width:W,height:H},deviceScaleFactor:2});await pg.setContent(`<body style="margin:0;background:#fff;font-family:Inter,Arial,sans-serif"><svg width="${W}" height="${H}" style="display:block">${s}</svg>`);await pg.screenshot({path:D+'et_nq.png'});await br.close()})();
