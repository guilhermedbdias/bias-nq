/* Pressão por strike: gráfico do NQ com faixas finas, painel por strike, replay e últimas mudanças */
function pressao(root,r,h){
  var ny=function(s){return nyF.format(new Date(s*1000))},hj=r.p&&r.bars.length&&r.bars[r.bars.length-1][0]>=r.start,ses=[];
  var mk=function(o){return {day:o.day,f:o.f,B:o.bars.filter(function(q){return q[0]>=o.start}),p:o.p}};
  if(r.ant&&r.ant.p)ses.push(mk(r.ant));if(hj)ses.push(mk(r));if(!ses.length)return false;
  var S=ses[ses.length-1],A=ses.length>1?ses[0]:null,st={m:S.p.s0?'s0':'s7',tipo:'bolas',tam:1,fonte:'g',t:S.B.length-1},F=((r.fluxo||{})[S.day]||[]);
  var dia=dday(S.day,{weekday:'long',day:'numeric',month:'long'});
  root.innerHTML='<div class="pxt"><div class="btns seg" data-s="m"><button type="button" data-v="s0">Vence nesse dia</button><button type="button" data-v="s7">Até 7 dias</button></div><label class="pxr">Replay<input type="range" id="pxt" min="12" max="'+(S.B.length-1)+'" value="'+st.t+'"><output id="pxh"></output></label><label class="pxr pxg">Grossura<input type="range" id="pxz" min="40" max="250" value="100"></label></div>'+
    (hj?'':'<p class="note">A bolsa está fechada. Isto é a sessão de '+dia+'. A próxima aparece quando abrir.</p>')+
    '<div class="pxw"><div><div class="chart pxb" id="pxc"></div><p class="n" style="margin-top:8px">Violeta: pesam mais as calls. Cinzento: pesam mais as puts. Quanto mais grossa a faixa, mais gamma há nesse strike. Hora de Lisboa.</p></div>'+
    '<div><div class="pxk" id="pxk"></div><div class="pxp"><div class="pxh"><h3 id="pxn"></h3><div class="btns seg" data-s="tipo"><button type="button" data-v="bolas">Bolas</button><button type="button" data-v="barras">Barras</button></div></div>'+
    '<div class="pxh"><div class="btns seg" data-s="fonte"><button type="button" data-v="g">Gamma</button><button type="button" data-v="v">Negociados</button></div></div><div class="chart" id="pxs"></div><p class="n" id="pxd" style="margin:6px 0 0"></p></div></div></div>'+
    '<h3 style="margin:22px 0 6px">Últimas mudanças</h3><div class="scroll"><table class="pxq"><thead><tr><th>Strike</th><th class="r">NQ</th><th class="r">Pressão</th><th class="r">5 min</th><th class="r">15 min</th><th class="r">30 min</th><th class="r">1 hora</th></tr></thead><tbody id="pxl"></tbody></table></div><p class="n" style="margin-top:8px">Em milhões de dólares por 1% de movimento. Mais quer dizer que a faixa engrossou, menos que emagreceu.</p>';
  var val=function(s,i,j){var a=s.p[st.m]&&s.p[st.m][i];return a&&a.length?a[Math.min(j,a.length-1)]:0};
  var forca=function(s,n){return s.p.k.map(function(k,i){var a=(s.p[st.m]&&s.p[st.m][i]||[]).slice(0,s===S?st.t+1:1e9),m=0;a.forEach(function(v){m=Math.max(m,Math.abs(v))});return {k:k,i:i,m:m}}).filter(function(z){return z.m>0}).sort(function(a,b){return b.m-a.m}).slice(0,n)};
  var agora=function(){return S.p.k.map(function(k,i){return {k:k,i:i,v:val(S,i,st.t)}}).filter(function(z){return z.v})};
  var pico=function(s){return agora().filter(function(z){return z.v*s>0}).sort(function(a,b){return Math.abs(b.v)-Math.abs(a.v)})[0]};
  var mud=function(z,n){return st.t<n?null:Math.abs(z.v)-Math.abs(val(S,z.i,st.t-n))},M=function(v){return nf(Math.abs(v),Math.abs(v)<10?1:0)};

  function grafico(W){
    var el=$('pxc'),sm=W<560,H=sm?400:560,gut=sm?50:62,top=10,bot=26,xr=W-gut,B=S.B.slice(0,st.t+1),a0=[];
    if(A&&!sm)a0=A.B.filter(function(q,i){return ny(q[0])>='09:30'&&ny(q[0])<'17:00'});
    var cut=sm?Math.max(0,B.length-150):0,C=a0.concat(B.slice(cut)),n=C.length,na=a0.length,sx=xr/(n+(sm?10:Math.max(14,n*.1))),x=function(i){return (i+.5)*sx},px=C[n-1][4];
    var hi=Math.max.apply(0,C.map(function(q){return q[2]})),lo=Math.min.apply(0,C.map(function(q){return q[3]})),fo=forca(S,10),ex=(hi-lo)*.45;
    fo.forEach(function(z){var v=z.k*S.f;if(v<hi+ex&&v>lo-ex){hi=Math.max(hi,v);lo=Math.min(lo,v)}});var pd=(hi-lo)*.05;hi+=pd;lo-=pd;
    var y=function(v){return top+(hi-v)/(hi-lo)*(H-top-bot)},s='',lab=[],hr=[];
    var passo=[25,50,100,200,250,500].filter(function(q){return (hi-lo)/q<=(sm?9:13)})[0]||1000;
    for(var v=Math.ceil(lo/passo)*passo;v<hi;v+=passo)s+=T(W-2,y(v)+4,nf(v),'end');
    s+=Ln(xr,0,xr,H-bot+4,'var(--line)');
    /* faixas */
    var faixa=function(ss,x0,i1,j0){var mx=1;forca(ss,10).forEach(function(z){mx=Math.max(mx,z.m)});forca(ss,10).forEach(function(z){var Y=y(z.k*ss.f);if(Y<top||Y>H-bot)return;var run=[],c=0,fim=function(){if(run.length<2){run=[];return}s+='<path d="M'+run.map(function(q){return q[0].toFixed(1)+' '+(Y-q[1]).toFixed(2)}).join('L')+'L'+run.slice().reverse().map(function(q){return q[0].toFixed(1)+' '+(Y+q[1]).toFixed(2)}).join('L')+'Z" fill="'+(c>0?'var(--gam)':'var(--bear)')+'" opacity="'+(ss===S?.42:.24)+'"/>'};
      for(var i=0;i<i1;i++){var v=val(ss,z.i,j0+i),k=v<0?-1:1,w=Math.max(.25,Math.abs(v)/mx*(sm?2.1:2.7)*st.tam);var bu=ss.B[j0+i-1],vazio=i&&bu&&ss.B[j0+i][0]-bu[0]>900;if(c&&(k!==c||vazio)){fim();run=[]}c=k;run.push([x(x0+i)-sx/2,w])}if(run.length)run.push([x(x0+i1)-sx/2,run[run.length-1][1]]);fim();if(ss===S)hr.push([Y,z])})};
    if(na)faixa(A,0,na,A.B.indexOf(a0[0]));faixa(S,na,n-na,cut);
    if(na)s+=Ln(x(na)-sx/2,top,x(na)-sx/2,H-bot,'var(--line)');
    /* níveis */
    var x1=na?x(na)-sx/2:0,niv=function(v,t,c,d){if(!v||v>hi||v<lo)return;s+=Ln(x1,y(v),xr,y(v),c,.7,d?' stroke-dasharray="3 4" opacity=".6"':' opacity=".6"');lab.push({y:y(v),t:t+(sm?'':' · '+nf(v)),c:c})},g=h.gamma||{},vivo=hj&&st.t===S.B.length-1,mg=pico(1),rp=pico(-1);
    if(mg)niv(mg.k*S.f,'Magnet','var(--gam)');if(rp)niv(rp.k*S.f,'Repeller','var(--mut)');
    if(vivo&&g.all&&g.day&&h.day===S.day){niv(g.all.zero,'Zero gamma','var(--gam)',1);var ql=function(v){return Math.round(v/S.f)};if(g.day.call_wall)niv(g.day.call_wall,'Call wall · '+ql(g.day.call_wall),'var(--mut)',1);if(g.day.put_wall)niv(g.day.put_wall,'Put wall · '+ql(g.day.put_wall),'var(--mut)',1)}
    /* velas */
    var bw=Math.max(1,sx*.6);C.forEach(function(q,i){var u=q[4]>=q[1],c=u?'var(--v1)':'var(--v2)',a=y(Math.max(q[1],q[4])),d=y(Math.min(q[1],q[4]));s+=Ln(x(i).toFixed(1),y(q[2]).toFixed(1),x(i).toFixed(1),y(q[3]).toFixed(1),c,sx<2.4?.8:1)+(sx<2.4?'':'<rect x="'+(x(i)-bw/2).toFixed(1)+'" y="'+a.toFixed(1)+'" width="'+bw.toFixed(1)+'" height="'+Math.max(1,d-a).toFixed(1)+'" fill="'+c+'"/>')});
    var last=-99;C.forEach(function(q,i){var t=hm(q[0]*1000);if(/:00$/.test(t)&&x(i)-last>(sm?62:76)&&x(i)<xr-24&&x(i)>18){s+=T(x(i),H-5,t,'middle');last=x(i)}});
    lab.sort(function(a,b){return a.y-b.y});lab.forEach(function(l){l.q=l.y});for(var it=0;it<40;it++)for(var i=1;i<lab.length;i++){var ov=20-(lab[i].q-lab[i-1].q);if(ov>0){lab[i].q+=ov/2;lab[i-1].q-=ov/2}}
    lab.forEach(function(l){var w=l.t.length*5.7+14;s+='<rect x="'+(xr-w-6)+'" y="'+(l.q-9)+'" width="'+w+'" height="18" rx="3" fill="var(--wash)" stroke="var(--line)"/><text x="'+(xr-12)+'" y="'+(l.q+4)+'" text-anchor="end" style="font-size:11.5px;fill:'+l.c+'">'+l.t+'</text>'});
    var tag=function(Y,t,f){return '<rect x="'+(xr+1)+'" y="'+(Y-9)+'" width="'+(gut-1)+'" height="18" rx="2" fill="var(--ink)"/><text x="'+(W-4)+'" y="'+(Y+4)+'" text-anchor="end" style="font-size:11.5px;fill:var(--bg);font-weight:600">'+t+'</text>'};
    s+=tag(y(px),nf(px,sm?0:2));
    el.innerHTML='<svg height="'+H+'" viewBox="0 0 '+W+' '+H+'" role="img" aria-label="NQ a 5 minutos com faixas de gamma por strike">'+s+'<g></g></svg><div class="tip"></div>';
    var svg=el.firstChild,ch=svg.lastChild,tip=el.lastChild;
    svg.onpointermove=function(e){var b=svg.getBoundingClientRect(),X=e.clientX-b.left,Y=e.clientY-b.top;if(X>xr||Y>H-bot)return svg.onpointerleave();var j=Math.min(n-1,Math.max(0,Math.floor(X/sx))),q=C[j],z=hr.slice().sort(function(a,c){return Math.abs(a[0]-Y)-Math.abs(c[0]-Y)})[0],p=z&&Math.abs(z[0]-Y)<9&&j>=na?z[1]:null,t=hm(q[0]*1000),v=p?val(S,p.i,cut+j-na):0;
      ch.innerHTML=Ln(x(j),top,x(j),H-bot,'var(--mut)',1,' stroke-dasharray="3 3"')+Ln(0,Y,xr,Y,'var(--mut)',1,' stroke-dasharray="3 3"')+tag(Y,nf(hi-(Y-top)/(H-top-bot)*(hi-lo),0))+'<rect x="'+(x(j)-24)+'" y="'+(H-19)+'" width="48" height="18" rx="2" fill="var(--ink)"/><text x="'+x(j)+'" y="'+(H-6)+'" text-anchor="middle" style="font-size:11.5px;fill:var(--bg)">'+t+'</text>';
      if(p)tipAt(tip,el,X,Y,'<b>QQQ '+p.k+'</b> · NQ '+nf(p.k*S.f,2)+'<br>'+M(v)+' M$, pesam mais as '+(v<0?'puts':'calls'));else tip.style.display='none'};
    svg.onpointerleave=function(){tip.style.display='none';ch.innerHTML=''}}

  function painel(W){
    var el=$('pxs'),vol=st.fonte==='v',lin,cols,mx=1,t0=S.B[0][0],t1=S.B[st.t][0]+300,gut=44,xr=W-gut,s='';
    if(vol){var P=F.filter(function(q){return q[0]<=t1+900}),K={};cols=P.map(function(q,i){var o={};q[1].forEach(function(z){var b=i?P[i-1][1].filter(function(w){return w[0]===z[0]})[0]:[0,0,0];if(!b)return;var c=z[1]-b[1],p=z[2]-b[2];if(c+p<=0)return;o[z[0]]=[c,p];K[z[0]]=(K[z[0]]||0)+c+p;mx=Math.max(mx,c+p)});return [q[0],o]});
      lin=Object.keys(K).map(Number).sort(function(a,b){return K[b]-K[a]}).slice(0,11).sort(function(a,b){return b-a}).map(function(k){return {k:k}});if(cols.length)t0=cols[0][0]-2400}
    else{lin=forca(S,11).sort(function(a,b){return b.k-a.k});lin.forEach(function(z){mx=Math.max(mx,z.m)})}
    if(!lin.length){el.innerHTML='<p class="mut" style="padding:20px 0">Ainda não há contratos negociados nesta sessão. Aparecem uns minutos depois da abertura.</p>';return}
    var rh=26,H=lin.length*rh+34,ix=function(t){var a=S.B,j=0;while(j<st.t&&a[j+1][0]<=t)j++;return Math.min(st.t,j)},X=function(t){return 8+(ix(t)-i0)/Math.max(1,st.t-i0)*(xr-20)},i0=ix(t0),np=Math.min(st.t+1,Math.floor((xr-20)/(st.tipo==='bolas'?5:4))),R=rh*.32*st.tam;
    var marca=function(a,Y,w,c){w=Math.min(w,rh*.62);return st.tipo==='bolas'?'<circle cx="'+a.toFixed(1)+'" cy="'+Y+'" r="'+w.toFixed(1)+'" fill="'+c+'" opacity=".5"/>':'<rect x="'+(a-(vol?4:1.5)).toFixed(1)+'" y="'+(Y-w).toFixed(1)+'" width="'+(vol?8:3)+'" height="'+(2*w).toFixed(1)+'" fill="'+c+'" opacity=".75"/>'};
    lin.forEach(function(z,l){var Y=18+l*rh;s+=Ln(6,Y,xr-6,Y,'var(--line)')+T(W-4,Y+4,z.k,'end','k');
      if(vol)cols.forEach(function(q){var o=q[1][z.k];if(o)s+=marca(X(q[0]),Y,Math.max(1,Math.sqrt((o[0]+o[1])/mx)*R*1.25),o[0]>=o[1]?'var(--gam)':'var(--bear)')});
      else for(var i=0;i<np;i++){var j=Math.round(i*st.t/Math.max(1,np-1)),v=val(S,z.i,j),w=Math.abs(v)/mx*R;if(w>.25)s+=marca(X(S.B[j][0]),Y,w,v<0?'var(--bear)':'var(--gam)')}});
    [0,.25,.5,.75,1].forEach(function(f,i){s+=T(f===0?6:f===1?xr-8:8+f*(xr-20),H-4,hm((S.B[Math.round(i0+f*(st.t-i0))][0]+(f===1?300:0))*1000),i===0?'start':i===4?'end':'middle')});
    el.innerHTML='<svg height="'+H+'" viewBox="0 0 '+W+' '+H+'" role="img" aria-label="'+(vol?'Contratos negociados':'Gamma')+' por strike ao longo da sessão">'+s+'</svg><div class="tip"></div>';
    var svg=el.firstChild,tip=el.lastChild;svg.onpointermove=function(e){var b=svg.getBoundingClientRect(),x=e.clientX-b.left,Y=e.clientY-b.top,z=lin[Math.round((Y-18)/rh)];if(!z||x>xr)return svg.onpointerleave();var j=Math.max(i0,Math.min(st.t,Math.round(i0+(x-8)/(xr-20)*(st.t-i0)))),t=S.B[j][0],tx='';
      if(vol){var q=cols.slice().sort(function(a,c){return Math.abs(a[0]-t)-Math.abs(c[0]-t)})[0],o=q[1][z.k];tx='até às '+hm(q[0]*1000)+'<br>'+(o?nf(o[0])+' calls e '+nf(o[1])+' puts':'sem dados')}
      else{var v=val(S,z.i,j);tx=hm(S.B[j][0]*1000)+'<br>'+M(v)+' M$, mais '+(v<0?'puts':'calls')}
      tipAt(tip,el,x,Y,'<b>QQQ '+z.k+'</b> · NQ '+pt(z.k*S.f)+'<br>'+tx)};svg.onpointerleave=function(){tip.style.display='none'}}

  function resto(){
    var a=pico(1),b=pico(-1),L=agora().sort(function(x,y){return Math.abs(y.v)-Math.abs(x.v)}),n=Math.min(12,st.t),c=L.map(function(z){return [z,mud(z,n)]}).sort(function(x,y){return y[1]-x[1]})[0],zg=h.gamma&&h.gamma.all&&h.gamma.all.zero;
    var card=function(t,v,s,k){return '<div><span>'+t+'</span><b'+(k?' style="color:var(--gam)"':'')+'>'+v+'</b><small>'+s+'</small></div>'};
    $('pxk').innerHTML=card('Magnet',a?a.k:'não há',a?nf(a.k*S.f,2):'só puts',1)+card('Repeller',b?b.k:'não há',b?nf(b.k*S.f,2):'pesam mais as calls em todos')+card('Engrossou mais',c&&c[1]>0?c[0].k:'nenhum',c&&c[1]>0?'+'+M(c[1])+' M$ numa hora':'na última hora')+card('Zero gamma',zg?pt(zg):'sem dados',h.day===S.day&&hj?'agora':'para '+dday(h.day,{weekday:'long'}));
    $('pxl').innerHTML=L.slice(0,11).map(function(z){return '<tr><td><b>'+z.k+'</b></td><td class="r">'+nf(z.k*S.f,2)+'</td><td class="r '+(z.v>0?'gm':'mut')+'">'+M(z.v)+' '+(z.v>0?'calls':'puts')+'</td>'+[1,3,6,12].map(function(q){var d=mud(z,q);return '<td class="r">'+(d===null?'':Math.abs(d)<.05?'0':(d>0?'+':'−')+M(d))+'</td>'}).join('')+'</tr>'}).join('');
    $('pxh').textContent=hm((S.B[st.t][0]+300)*1000);$('pxn').textContent=st.fonte==='v'?'Negociados por strike':'Pressão por strike';
    $('pxd').textContent=st.fonte==='v'?'Cada bola são os contratos negociados desde a atualização anterior, de meia em meia hora. Violeta: mais calls. Cinzento: mais puts.':'Bola maior, mais gamma nesse strike a essa hora.';
    root.querySelectorAll('[data-s] button').forEach(function(q){var on=st[q.parentNode.dataset.s]===q.dataset.v;q.className=on?'sel':'';q.setAttribute('aria-pressed',on);if(q.dataset.v==='s0')q.hidden=!S.p.s0})}
  var tudo=function(){resto();grafico($('pxc').clientWidth);painel($('pxs').clientWidth)};
  root.addEventListener('click',function(e){var b=e.target.closest('[data-s] button');if(b){st[b.parentNode.dataset.s]=b.dataset.v;tudo()}});
  $('pxt').oninput=function(){st.t=+this.value;tudo()};$('pxz').oninput=function(){st.tam=this.value/100;grafico($('pxc').clientWidth);painel($('pxs').clientWidth)};
  resto();onSize($('pxc'),grafico);onSize($('pxs'),painel);return true}
