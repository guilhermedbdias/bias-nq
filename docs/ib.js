/* IB de 60 minutos do NQ: vai ser chop ou trend? Contas usadas nas páginas Chop ou trend, Hoje e Ao vivo.
   EST foi medido em 727 sessões inteiras, de janeiro de 2024 a dezembro de 2026, com velas de 15 minutos do NQ das 9:30 às 16:00 de Nova Iorque.
   Cada linha: minutos desde a abertura e, por estado (não partiu, fora do lado que partiu, partiu e voltou para dentro, partiu os dois):
   [dias, % fora do IB desse lado às 12:00, % que acaba por partir os dois lados com 0, 1, e 2 ou 3 sinais, % que fecha fora do IB desse lado]. */
var IBX=(function(){
  var EST=[[60,[[727,44,[42,21,12],57],[0],[0],[0]]],[75,[[380,30,[42,21,9],53],[184,66,[41,21,14],59],[163,44,[42,21,17],44],[0]]],[90,[[284,24,[38,18,7],49],[237,73,[32,15,13],62],[203,33,[54,28,21],39],[0]]],[105,[[217,14,[29,15,6],45],[277,78,[33,12,8],64],[225,26,[55,38,22],36],[0]]],[120,[[184,8,[8,12,4],43],[276,82,[30,9,11],65],[250,26,[51,38,17],37],[17,41,[100,100,100],59]]],[135,[[158,4,[8,9,4],42],[302,85,[29,11,8],65],[247,17,[50,37,19],37],[20,50,[100,100,100],60]]],[150,[[138,0,[7,8,3],40],[305,100,[24,6,8],69],[255,0,[51,36,17],34],[29,55,[100,100,100],52]]],[180,[[109,0,[6,8,4],36],[319,82,[20,3,6],72],[253,17,[50,33,15],31],[46,35,[100,100,100],63]]],[210,[[96,0,[6,10,4],34],[328,76,[13,2,3],76],[248,23,[51,35,16],25],[55,31,[100,100,100],67]]],[270,[[60,0,[3,3,2],22],[351,69,[4,0,0],79],[225,22,[45,23,14],23],[91,31,[100,100,100],63]]],[330,[[42,0,[0,0,0],12],[350,63,[4,0,1],85],[214,28,[24,10,4],15],[121,35,[100,100,100],60]]]];
  /* velas de 5 minutos: as do site e, a partir daí, as do preço ao vivo. M = [segundos, fecho, máx, mín, abertura] */
  function junta(Y,M){var B=Y.b.map(function(b){return b.slice()});(M||[]).forEach(function(m){if(m[0]<Y.ate||m[0]<Y.abre||m[0]>=Y.fecha)return;var g=Y.abre+Math.floor((m[0]-Y.abre)/300)*300,u=B[B.length-1];
    if(u&&u[0]===g){u[2]=Math.max(u[2],m[2]);u[3]=Math.min(u[3],m[3]);u[4]=m[1]}else B.push([g,m[4],m[2],m[3],m[1]])});return B}
  function lado(c,H,L){return c>H?1:c<L?-1:0}
  function le(Y,B,t){
    var e=(t-Y.abre)/60,fim=(Y.fecha-Y.abre)/60,o={e:e,fim:fim,curto:fim<390,B:B,Y:Y};
    if(e<0||!B.length){o.fase='antes';return o}
    var a=B.filter(function(b){return b[0]<Y.abre+3600}),q=a.filter(function(b){return b[0]<Y.abre+900}).pop();
    o.o=B[0][1];o.ab=o.o>Y.ph?1:o.o<Y.pl?-1:0;o.H=Math.max.apply(0,a.map(function(b){return b[2]}));o.L=Math.min.apply(0,a.map(function(b){return b[3]}));
    o.c15=q?(q[4]/o.o-1)*100:0;o.p=(o.H-o.L)/o.o*100;o.px=B[B.length-1][4];o.sg=[o.ab!==0,Math.abs(o.c15)>=.2,o.p>=.6];o.n=o.sg.filter(Boolean).length;
    o.f=0;B.forEach(function(b){if(b[0]<Y.abre+3600)return;var u=b[2]>o.H,d=b[3]<o.L;
      if(!o.f&&(u||d)){o.f=u&&d?(b[4]>(o.H+o.L)/2?1:-1):u?1:-1;o.t=b[0];if(u&&d)o.t2=b[0]}else if(o.f&&!o.t2&&(o.f>0?d:u))o.t2=b[0]});
    if(e<60){o.fase='ib';return o}
    o.pos=lado(o.px,o.H,o.L);o.s=o.t2?3:!o.f?0:o.pos===o.f?1:2;o.j=0;EST.forEach(function(x,i){if(x[0]<=e)o.j=i});if(!o.j&&o.s)o.j=1; /* partiu antes das 15:45: conta como às 15:45 */
    var r=EST[o.j][1][o.s];if(r[0]&&!o.curto){o.am=r[1];o.dois=r[2][Math.min(2,o.n)];o.fc=r[3]}
    if(e>=150){var m=B.filter(function(b){return b[0]<Y.abre+9000}).pop();o.am12=lado(m[4],o.H,o.L)}
    o.fase=e<150?'am':e<fim?'tarde':'fim';o.v=e>=150?(o.am12?'trend':'chop'):o.s===3?'chop':o.am==null?'':o.am>=60?'trend':o.am<=35?'chop':'meio';return o}
  function lim(f){return f>0?'máximo':'mínimo'}
  function cor(f,t){return '<span class="'+(f>0?'up':'dn')+'">'+t+'</span>'}
  function dir(f){return f>0?'bullish':'bearish'}
  /* título e frase, iguais em todas as páginas */
  function frase(o){var Y=o.Y,A=hm(Y.abre*1000),I=hm((Y.abre+3600)*1000),D=hm((Y.abre+9000)*1000),F=hm(Y.fecha*1000);
    if(o.fase==='antes')return ['Abre às '+A,'O IB forma-se até às '+I+'. Só a partir daí se sabe se o dia está mais para chop ou para trend.'];
    if(o.curto)return ['Dia curto','Nova Iorque fecha às '+F+'. As percentagens foram medidas em dias inteiros e hoje não servem.'];
    if(o.fase==='ib')return ['IB a formar','Fecha às '+I+'. Até agora vai de '+pt(o.L)+' a '+pt(o.H)+'.'];
    if(o.fase==='am'){
      if(o.s===3)return ['Chop','Partiu os dois lados do IB, o segundo na vela das '+hm(o.t2*1000)+'.'];
      if(o.s===0)return [{chop:'Mais para chop',meio:'Por decidir',trend:'Mais para trend'}[o.v],'Ainda não partiu nenhum lado do IB. Em dias iguais, só '+o.am+'% estavam fora dele às '+D+'.'];
      return [o.v==='trend'?'Mais para trend, '+cor(o.f,dir(o.f)):{chop:'Mais para chop',meio:'Por decidir'}[o.v],'Partiu o '+lim(o.f)+' do IB na vela das '+hm(o.t*1000)+(o.s===1?' e continua '+(o.f>0?'acima':'abaixo')+'. Em dias iguais, '+o.am+'% ainda lá estavam às '+D+'.':' mas voltou para dentro. Em dias iguais, só '+o.am+'% estavam '+(o.f>0?'acima':'abaixo')+' dele às '+D+'.')]}
    var t='NY AM foi '+(o.am12?'trend, '+cor(o.am12,dir(o.am12)):'chop'),d='Às '+D+' o preço estava '+(o.am12>0?'acima do IB.':o.am12<0?'abaixo do IB.':'dentro do IB.');
    if(o.fase==='fim')return [t,d+' No fecho estava '+(o.pos>0?'acima.':o.pos<0?'abaixo.':'dentro.')];
    return [t,d+(o.s===3?' O dia já partiu os dois lados.':o.s===0?' Ainda não partiu nenhum lado. Em dias iguais, '+o.fc+'% acabaram fora.':o.s===1?' Agora está '+(o.f>0?'acima':'abaixo')+', e em dias iguais '+o.fc+'% fecharam desse lado.':' Agora está dentro, e em dias iguais só '+o.fc+'% fecharam '+(o.f>0?'acima.':'abaixo.'))]}
  return {EST:EST,junta:junta,le:le,frase:frase,lim:lim,cor:cor,dir:dir}})();

/* IB da abertura do dia: máximo e mínimo da primeira hora da sessão (18:00 às 19:00 de Nova Iorque, 23:00 às 00:00 de Lisboa).
   Chop é o preço voltar a ele, trend é afastar-se e não voltar. O que decide é a distância ao IB comparada com o que falta andar:
   z = distância / (adr * SD * raiz da parte do dia que falta). FICA diz em que percentagem dos casos com esse z o preço não voltou a tocar no IB
   até às 17:00 (am) ou até ao fecho (dia). Medido em 554 sessões do NQ, de agosto de 2024 a dezembro de 2026; a tabela feita só com 2024 e 2025
   acertou em 2026 (dizia 27, 48, 68, 88 e 98%, aconteceram 30, 58, 77, 93 e 100%). */
var IBD=(function(){
  var PESO=[2.4,.7,1.2,1,1.6,1.1,1.2,1.1,.5,.5,.3,.5,.5,.4,.6,.9,.9,.7,1.6,.9,1.6,1,1,.7,.9,.9,1.9,1.3,1.6,3.2,2,13.5,8.1,5.3,4.5,3.7,2.9,2.2,3.4,3.2,3,3,3.5,5.3,2.8,.8],SD=.686,NOON=1080,
    FICA={am:[[0,0],[.05,5],[.15,19],[.27,27],[.42,35],[.61,49],[.86,65],[1.11,73],[1.37,82],[1.73,91],[2.24,98],[3,99]],dia:[[0,0],[.05,6],[.15,17],[.27,28],[.42,42],[.61,55],[.87,70],[1.12,82],[1.37,88],[1.73,96],[2.24,98],[3,99]]};
  function entre(T,x,a,b){for(var i=1;i<T.length;i++)if(x<=T[i][a])return T[i-1][b]+(T[i][b]-T[i-1][b])*(x-T[i-1][a])/(T[i][a]-T[i-1][a]);return T[T.length-1][b]}
  /* quanto costuma andar (desvio) entre dois minutos da sessão */
  function anda(D,a,b){var s=0;for(var i=0;i<46;i++){var x=Math.max(a,i*30),y=Math.min(b,i*30+30);if(y>x)s+=PESO[i]*(y-x)/30}return D.adr*SD*Math.sqrt(s/100)}
  function fica(D,m,alvo,dist){if(dist<=0)return 0;var s=anda(D,m,alvo);return Math.round(entre(FICA[alvo===NOON?'am':'dia'],s?dist/s:9,0,1))}
  /* a que distância do IB se chega a p% */
  function longe(D,m,alvo,p){return entre(FICA[alvo===NOON?'am':'dia'],p,1,0)*anda(D,m,alvo)}
  function le(D,M,t){
    var B=IBX.junta(D,M),o={D:D,B:B,e:(t-D.abre)/60,fim:(D.fecha-D.abre)/60};
    if(o.e<0||!B.length){o.fase='antes';return o}
    var a=B.filter(function(b){return b[0]<D.abre+3600});if(!a.length){o.fase='antes';return o}
    o.H=Math.max.apply(0,a.map(function(b){return b[2]}));o.L=Math.min.apply(0,a.map(function(b){return b[3]}));o.o=a[0][1];o.c=a[a.length-1][4];o.px=B[B.length-1][4];
    if(o.e<60){o.fase='ib';return o}
    o.pos=o.px>o.H?1:o.px<o.L?-1:0;o.ds=o.pos>0?o.px-o.H:o.pos<0?o.L-o.px:0;
    var l=0;o.troca=0;B.forEach(function(b){if(b[0]<D.abre+3600)return;var u=b[2]>o.H,d=b[3]<o.L;if(u&&d)return;var n=u?1:d?-1:0;if(n&&l&&n!==l)o.troca++;if(n)l=n});
    if(o.e>=o.fim){o.fase='fim';return o}
    o.fase='dia';o.alvo=o.e<NOON&&o.fim>=NOON?NOON:o.fim;o.p=fica(D,o.e,o.alvo,o.ds);o.pd=fica(D,o.e,o.fim,o.ds);
    var x=longe(D,o.e,o.alvo,60);o.u=o.H+x;o.d=o.L-x;o.v=!o.pos?'chop':o.p>=60?'trend':o.p<40?'chop':'meio';return o}
  function hora(D,m){return hm((D.abre+m*60)*1000)}
  function pc(p){return p>=98?'mais de 98%':p+'%'}
  /* título e frase, iguais em todas as páginas */
  function frase(o){var D=o.D,A=hora(D,0),I=hora(D,60),w=o.pos>0?'acima':'abaixo';
    if(o.fase==='antes'){var q=new Date(D.abre*1000),h=new Date().toDateString()===q.toDateString();return ['Abre '+(h?'':q.toLocaleDateString('pt-PT',{weekday:'long',timeZone:'Europe/Lisbon'})+' ')+'às '+A,'O IB da abertura do dia forma-se entre as '+A+' e as '+I+'.']}
    if(o.fase==='ib')return ['IB a formar','Fecha às '+I+'. Até agora vai de '+pt(o.L)+' a '+pt(o.H)+'.'];
    if(o.fase==='fim')return [o.pos?'Fechou '+w+' do IB':'Fechou dentro do IB',o.pos?'Acabou a '+pt(o.ds)+' pontos do IB da abertura do dia.':'O dia acabou onde começou.'];
    var F=hora(D,o.alvo),P=' Passa a trend acima de '+pt(o.u)+' ou abaixo de '+pt(o.d)+'.';
    if(!o.pos)return ['Chop','O preço está dentro do IB da abertura do dia, '+pt(o.L)+' a '+pt(o.H)+'.'+P];
    var s='Está '+pt(o.ds)+' pontos '+w+' do IB da abertura do dia. Em casos iguais, ';
    if(o.v==='trend')return [(o.p>=80?'Trend, ':'Mais para trend, ')+IBX.cor(o.pos,IBX.dir(o.pos)),s+pc(o.p)+' não voltaram lá até às '+F+'.'];
    return [o.v==='chop'?'Mais para chop':'Por decidir',s+(100-o.p)+'% voltaram lá até às '+F+'. Passa a trend '+(o.pos>0?'acima de '+pt(o.u):'abaixo de '+pt(o.d))+'.']}
  return {NOON:NOON,le:le,frase:frase,fica:fica,longe:longe,anda:anda,hora:hora,pc:pc}})();
