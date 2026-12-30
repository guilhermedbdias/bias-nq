V='31'
def fig(k,alt,cap): return f'<figure><picture><source media="(max-width:760px)" srcset="strat/{k}_m.png?v={V}" width="1062" height="990"><img src="strat/{k}.png?v={V}" width="1360" height="840" alt="{alt}"'+('' if k=='dia' else ' loading="lazy"')+f'></picture><figcaption>{cap}</figcaption></figure>'
def ps(L): return '<ol class="ps">'+''.join(f'<li><span class="q">{i+1}</span><span><b>{a}</b><small>{b}</small></span></li>' for i,(a,b) in enumerate(L))+'</ol>'
def setup(i,t,lead,f,L,n): return f'<section id="{i}"><h2>{t}</h2><p class="sl">{lead}</p><div class="two"><div>{f}</div><div>{ps(L)}</div></div><div class="nt">{"".join(f"<p>{x}</p>" for x in n)}</div></section>\n'
def dl(L): return '<dl>'+''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a,b in L)+'</dl>'
S=[]
S.append(f'''<section id="dia"><h2>O dia, por horas</h2>
{fig('dia','NQ a 15 minutos no dia 25 de novembro: Londres passa o low da Ásia, a abertura faz o mínimo do dia às 09:45 e a tarde sobe até às 14:30','NQ, 25 de novembro, 15 minutos. Londres varreu a Ásia, mas o mínimo do dia só saiu na abertura.')}
<div class="scroll"><table class="hr"><thead><tr><th>Nova Iorque</th><th>Faz o high ou o low do dia</th><th>O que fazes</th></tr></thead><tbody>
<tr><td><b>Ásia</b><small>20:00 às 00:00</small></td><td>15% dos dias</td><td>Marca o high e o low. Não entres.</td></tr>
<tr><td><b>Londres</b><small>02:00 às 05:00</small></td><td>14%</td><td>Passa a Ásia em 92% dos dias, mas o extremo raramente aguenta. Marca-o como liquidez.</td></tr>
<tr><td><b>Pre market</b><small>05:00 às 09:30</small></td><td>21%</td><td>Marca o high e o low. É o que a abertura vem buscar.</td></tr>
<tr class="fo"><td><b>Abertura</b><small>09:30 às 11:00</small></td><td><b>34%</b></td><td>A janela principal. Espera a varridela, o RBOS e a volta.</td></tr>
<tr><td><b>Almoço</b><small>11:00 às 13:30</small></td><td>25%</td><td>Gere o que tens. Só entras se varrer outra vez.</td></tr>
<tr><td><b>Tarde</b><small>13:30 às 16:00</small></td><td>43%</td><td>Não assumas que o extremo da manhã aguenta.</td></tr></tbody></table></div>
<p class="n tn">Medido em 1773 dias do Nasdaq-100, desde outubro de 2018. O high e o low contam os dois, por isso a soma passa de 100%.</p>
<p class="note av"><b>No NQ, a abertura faz o papel de Londres.</b> Em 96% dos dias passa o high ou o low do pre market. Depois de varrer o primeiro lado, chega ao outro até às 16:00 em 47% das vezes. Se uma vela de 5 minutos fechar de volta para dentro nos primeiros 15 minutos, são 56%. Se não fechar, são 30%.</p></section>
''')
S.append(f'''<section id="antes"><h2>Antes de entrares</h2><div class="half"><div>{ps([
('Para onde vai o preço?','Marca o draw no M15 antes de tudo.'),
('Que estrutura foi varrida?','Um mínimo de 1 minuto não chega para virar um máximo do M15.'),
('O que vem primeiro, o SMT ou o POI?','Decide antes do trade. Depois, quase tudo encaixa.')])}</div><div>{ps([
('Quem está a ser stopado?','Se não vês ninguém a perder, podes ser tu.'),
('Entravas sem olhar para o relógio?','Se não, não há trade. A estrutura vem primeiro, a hora depois.'),
('Onde sais e onde deixa de valer?','Os dois ficam escritos antes de entrares.')]).replace('<ol class="ps">','<ol class="ps" start="4">').replace('<span class="q">1<','<span class="q">4<').replace('<span class="q">2<','<span class="q">5<').replace('<span class="q">3<','<span class="q">6<')}</div></div>
<div class="nt"><p>Escreve o trade num parágrafo. Se só te saem palavras como OB, SMT e FBOS, ainda não o percebeste. Salta-o.</p></div></section>
''')
S.append(setup('abertura','Abertura','O setup principal. Varre um lado do pre market, vira, e dá uma segunda oportunidade.',
 fig('abertura','NQ a 5 minutos no dia 25 de novembro: varre o low do pre market às 09:30, faz o mínimo às 09:45, RBOS às 09:55, volta à zona às 10:15 e chega ao high do pre market às 12:40','NQ, 25 de novembro, 5 minutos. O mesmo dia, visto de perto.'),
 [('Varre','Entre as 09:30 e as 11:00 passa o low do pre market. É o inducement. Neste dia foi 366 pontos abaixo.'),
  ('RBOS','Uma vela fecha acima do último máximo. É a quebra a sério. No M5 é mais segura do que no M1.'),
  ('Volta à zona','Regressa à última vela contrária antes da viragem. É aqui que se entra. Na varridela, só com muita experiência.'),
  ('Alvo','O outro lado do pre market. O stop fica atrás da varridela, sem o encolher.')],
 ['Aqui o preço ficou mais de hora e meia na zona antes de arrancar. O mínimo nunca foi passado.','Muitas vezes não volta: nos setups da abertura que testei, só voltou à zona em 37%. Se não voltar, não corras atrás.','Se a noite já varreu e virou, a abertura não tem de repetir.']))
S.append(setup('trap','NY Trap','A abertura quebra uma estrutura pequena, atrai gente para o lado errado e segue a direção da noite.',
 fig('trap','NQ a 5 minutos no dia 24 de novembro: a abertura passa o máximo das 07:00 às 10:00, falha e cai até às 11:10','NQ, 24 de novembro, 5 minutos. A noite já vinha a descer.'),
 [('Um máximo pequeno','A noite desce e o preço recua para cima, até um máximo à vista de todos.'),
  ('Passa e falha','Quem comprou a quebra ficou preso. Entra no POI de 15 minutos, não no primeiro SMT.'),
  ('Draw ainda aberto','É a condição. Aqui era o low do pre market. Se já foi tocado, isto não é uma NY Trap.'),
  ('Saída','No draw, ou quando chegam as 11:00. A partir daí conta com uma viragem.')],
 ['<b>Viragem ou armadilha?</b> Vê o draw. Se o lado para onde a noite ia ainda está por tocar, a varridela do outro lado pode ser só armadilha.','O erro mais comum é gastar o risco na primeira varridela sem importância e ter medo da que interessa.']))
S.append(setup('tarde','Almoço e tarde','A manhã já chegou ao draw e o preço abranda. É um trade pequeno, com alvo perto.',
 fig('tarde','NQ a 5 minutos no dia 22 de dezembro: varre os mínimos às 12:30, faz RBOS às 12:45 e passa a estrutura seguinte às 13:35','NQ, 22 de dezembro, 5 minutos.'),
 [('Último mínimo','A manhã já chegou onde tinha de chegar.'),
  ('Varre','Entre as 11:00 e as 13:30, com inducement, mitigação ou os dois.'),
  ('RBOS','Sem quebra não há viragem.'),
  ('Alvo','Só a estrutura seguinte. 5R chega.')],
 ['Nas notas isto é o fecho de Londres, que em Nova Iorque é às 11:30.']))
S.append(setup('noite','Quando a noite já fez o trabalho','Normalmente a noite dá a liquidez e a abertura vai buscá-la. Às vezes a Ásia faz tudo sozinha.',
 fig('noite','NQ a 5 minutos na noite de 15 para 16 de dezembro: a Ásia varre o mínimo às 20:40, sobe até às 00:25 e Londres fica parada','NQ, noite de 15 para 16 de dezembro, 5 minutos.'),
 [('Mínimo','Forma-se logo no início da noite.'),
  ('Inducement','Varre-o e sai com força. Se mexeu a partir de um inducement, esse ponto conta como protegido.'),
  ('Já foi feito','O movimento que esperavas na abertura aconteceu na Ásia.'),
  ('Londres','Ficou parada. Não entres contra a noite só porque são 09:30.')],
 ['Pergunta sempre porque é que a noite mexeu. Se não vês razão, o extremo dela ainda deve ser varrido.','Depois de um inducement a sério o preço não hesita. Se fica a serrar ao pé do mínimo que varreu, deve voltar lá.','O que a abertura fez neste dia está em <a class="lnk" href="#reac">Re-acumulação</a>.']))
S.append(setup('poi','SMT ou POI','Aqui SMT é <b>Smart Money Trap</b>, uma zona que parece boa e serve de armadilha. Não é a divergência com o ES.',
 fig('poi','NQ a 15 minutos no dia 10 de dezembro: toca no SMT às 08:30, reage, passa-o na abertura e só vira no POI às 09:45','NQ, 10 de dezembro, 15 minutos.'),
 [('SMT','A origem da queda forte. Quem segue a receita vende aqui, às 08:30. Reagiu 360 pontos e mesmo assim era a armadilha.'),
  ('POI','A zona mais acima, de onde saiu o movimento depois de varrer estrutura.'),
  ('Entrada','A abertura stopou quem vendeu no SMT e só às 09:45 virou no POI.')],
 ['<b>Armadilha primeiro:</b> pode levar o preço ao POI. <b>POI primeiro:</b> a armadilha já só é liquidez, não a uses para entrar.','Uma reação forte não transforma um SMT em POI.','Se o alvo foi tocado sem te apanhar a ordem, apaga-a. Essa zona está gasta.']))
S.append(setup('cont','Continuação','Para quem perdeu a viragem. Entra-se na direção que já está feita.',
 fig('cont','NQ a 5 minutos no dia 18 de dezembro: inducement às 08:50, SMT quebrado às 09:40, volta ao POI de continuação às 10:05 e sobe','NQ, 18 de dezembro, 5 minutos.'),
 [('Inducement','A viragem já aconteceu, às 08:50.'),
  ('SMT que quebra','O preço reage nele e depois passa-o.'),
  ('POI de continuação','O último mínimo antes da quebra. Ordem limite aí, de preferência no M5.'),
  ('Saída','No início do próximo SMT. Aqui, o máximo das 09:50.')],
 ['O mínimo original devia aguentar até ao alvo. A reentrada não está protegida: leva stop próprio.']))
S.append(setup('semana','A semana','Cada semana tem um só máximo e um só mínimo. Se reconheces um deles, tens o bias do resto.',
 fig('semana','NQ a 1 hora na semana de 19 de outubro: máximo de segunda varrido na quarta, queda na quinta até passar o mínimo de terça e sexta de lado','NQ, semana de 19 de outubro, 1 hora.'),
 [('Estrutura','Segunda deixa um máximo. Marca as últimas duas ou três semanas no M15.'),
  ('Inducement da semana','Varre um ponto externo do M15 e reage. Confirma no M15, nunca só no 1 minuto.'),
  ('Alvo','O ponto oposto do M15. Entra-se no 3 ou no 5 minutos, com stop atrás do extremo.'),
  ('Sexta','Aqui ficou de lado. No NQ é o dia que mais vezes faz o máximo da semana.')],
 ['<b>No NQ a terça não é especial.</b> Nas notas é o dia ideal para o inducement. Em 759 semanas de NQ, a terça fez o mínimo em 16% e o máximo em 14%. A segunda fez o mínimo em 35% e a sexta o máximo em 38,5%.','Depois do máximo da semana, desconfia dos longs que aparecem a meio até o alvo ser tocado.']))
S.append(setup('reac','Re-acumulação','O preço para a meio do caminho, junta liquidez outra vez e continua.',
 fig('reac','NQ a 15 minutos a 16 de dezembro: inducement às 20:40, range até à abertura, varridela às 11:00 e quebra às 13:45','NQ, 16 de dezembro, 15 minutos. O dia a seguir à noite de cima.'),
 [('Inducement','A viragem principal, com um movimento limpo a seguir.'),
  ('Range','Anda de lado e deixa stops por baixo.'),
  ('Varre o range','Na direção contrária ao movimento. Aqui, às 11:00.'),
  ('Quebra','Às 13:45. Entra na mitigação, se vier, e sai no ponto de estrutura seguinte.')],
 ['Neste dia a mitigação não veio. O mercado não te deve uma.']))
S.append(f'''<section id="risco"><h2>Risco e saídas</h2><div class="half">{dl([
('Por trade','0,5% da conta'),('Por dia','No máximo dois ou três trades'),('Perda máxima','1% de manhã, 1,5% no dia inteiro'),('Ganhaste de manhã','Acabou o dia'),('Notícias','Com NFP ou CPI às 08:30 o esquema não vale')])}{dl([
('Trade principal','Aguenta a reação no SMT. Não feches por medo.'),('Reentrada','Sai no início do próximo SMT'),('Bias pouco claro','Sai no próximo SMT ou OB, em vez de deixar 15R voltar a zero'),('Entrada tardia','Quanto mais tarde entras, mais perto fica o alvo'),('Mais um R','Não esperes horas por ele')])}</div>
<div class="nt"><p>É a saída que paga, não a entrada. Se os limites da tua conta forem mais apertados do que estes, <a class="lnk" href="risco.html?v={V}">mandam os da conta</a>.</p></div></section>
<section id="erros"><h2>Erros que se repetem</h2><div class="half"><ul class="er"><li>Entrar só porque varreu às 09:30.</li><li>Comprar logo a seguir a uma vela de alta.</li><li>Entrar a meio de uma trendline, ou num OB encostado a ela.</li><li>Achar que cada recuo é o fim da tendência.</li><li>Querer uma mitigação perfeita.</li></ul><ul class="er"><li>Achar que break-even é seguro.</li><li>Deixar ordens antigas no mercado.</li><li>Forçar um trade porque esperaste pela abertura.</li><li>Mudar de timeframe a toda a hora.</li><li>Muitos mercados e pouca prática no NQ.</li></ul></div></section>
<section id="treino"><h2>Para treinar</h2>{dl([
('Aberturas','10 de cada lado, com a varridela e a entrada marcadas'),('AMD','20 exemplos, 10 deles com um SMT válido. Em 1, 3, 5 e 15 minutos, não em 4H'),('Zonas','10 POI de viragem, 5 de continuação e 15 SMT'),('Semanas','15 semanas com o dia, a hora e a razão do máximo e do mínimo')])}
<div class="nt"><p>Só situações que ias mesmo operar. Primeiro em demo.</p></div></section>
<section id="palavras"><h2>Palavras</h2>{dl([
('Inducement','A varridela que atrai gente para o lado errado antes da viragem'),('Draw','A liquidez para onde o preço vai. É o teu DOL.'),('FBOS','Quebra falsa: passa o nível e volta'),('RBOS','Quebra a sério, contra a manipulação'),('Mitigação','O preço volta ao OB de onde saiu'),('POI','Um OB que se formou depois de varrer estrutura. É um bom preço, não uma promessa.'),('Interno e externo','Externo é o extremo que segura o movimento todo. Interno é o que fica pelo meio. Os internos fazem o preço andar, o externo pode virá-lo.')])}</section>
<section id="provar"><h2>O que está por provar</h2>{dl([
('Londres faz o inducement do dia em 60%','Dito para EURUSD, sem dados. No NQ, Londres faz o high ou o low do dia em 14%.'),
('O setup, sozinho','Testei varre, RBOS e volta à zona desde 2011, com alvo de 2R. Na abertura acertou 32% e são precisos 33% só para empatar. Nas outras horas também não há lucro claro. Precisa do teu contexto.'),
('70% dos ganhos são continuações','Sem fonte'),
('10 TP numa semana, 15R, 24R','Exemplos escolhidos depois de se saber o resultado'),
('O dólar confirma','Isso é para pares com dólar. No NQ testei-o e não ajudou a acertar no lado.'),
('Stop','As notas não dão uma regra geral. Usa a tua.')])}
<div class="nt"><p>Os gráficos desta página também foram escolhidos por se ver tudo bem. Mostram como é o setup, não quantas vezes ganha.</p>
<p class="n">Resumo de notas dos vídeos do STRAFE, com as horas e os exemplos adaptados ao NQ. As ideias são do autor e o NQ Hub não tem ligação a ele. Os gráficos são do NQ, com preços reais.</p></div></section>''')
IDX=[('dia','Horas'),('antes','Antes de entrares'),('abertura','Abertura'),('trap','NY Trap'),('tarde','Almoço e tarde'),('noite','Noite'),('poi','SMT ou POI'),('cont','Continuação'),('semana','Semana'),('reac','Re-acumulação'),('risco','Risco e saídas'),('provar','O que está por provar')]
H=f'''<!DOCTYPE html>
<html lang="pt-PT"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>ALL STRAT · NQ Hub</title><link rel="stylesheet" href="app.css?v={V}"><style>
.ps{{list-style:none;margin:0;padding:0}}.ps li{{display:grid;grid-template-columns:24px 1fr;gap:8px;padding:10px 0;border-top:1px solid var(--line)}}.ps li:last-child{{border-bottom:1px solid var(--line)}}.ps b{{display:block}}.ps .q{{font-weight:650;color:var(--gam);font-variant-numeric:tabular-nums}}.ps small{{color:var(--mut);font-size:14.5px;display:block}}
figure{{margin:0 0 14px}}figure img{{display:block;width:100%;height:auto;border:1px solid var(--line);background:#fff}}figcaption{{color:var(--mut);font-size:13.5px;margin-top:6px}}#dia figure{{max-width:860px}}
.sl{{max-width:70ch;margin-bottom:16px}}.nt{{max-width:75ch;margin-top:14px}}.nt p{{margin:0 0 8px}}.two{{grid-template-columns:8fr 5fr;gap:36px}}
.hr{{max-width:900px}}.hr td:first-child{{white-space:nowrap}}.hr small{{display:block;color:var(--mut);font-size:13.5px}}.hr .fo td{{background:var(--wash)}}.tn{{margin:8px 0 0}}.hz{{margin:-6px 0 14px}}.av{{margin:20px 0 0}}
.ix{{display:flex;flex-wrap:wrap;gap:4px 18px;margin:0 0 30px;font-size:14.5px}}.ix a{{text-underline-offset:3px;padding:3px 0}}
.er{{margin:0;padding:0;list-style:none}}.er li{{padding:9px 0;border-top:1px solid var(--line)}}.er li:last-child{{border-bottom:1px solid var(--line)}}
#provar dl>div,#palavras dl>div,#treino dl>div{{grid-template-columns:minmax(120px,260px) 1fr}}
@media(max-width:900px){{.two{{grid-template-columns:minmax(0,1fr);gap:0}}}}
@media(max-width:520px){{#provar dl>div{{grid-template-columns:1fr;gap:2px}}#treino dl>div,#palavras dl>div{{grid-template-columns:96px 1fr}}.hr th:nth-child(2){{width:84px}}.hr small{{font-size:12.5px}}}}</style></head><body data-p="allstrat">
<main><h1>ALL STRAT</h1><p class="lead">O preço varre um lado, volta à zona de onde saiu e corre até à liquidez do outro. No NQ, a janela principal é a abertura.</p>
<p class="n hz">Horas de Nova Iorque. Em Lisboa são mais 5.</p>
<nav class="ix" aria-label="Nesta página">{''.join(f'<a href="#{a}">{b}</a>' for a,b in IDX)}</nav>
{''.join(S)}</main>
<script src="app.js?v={V}"></script><script src="sync.js?v={V}"></script>
<script>J('hub.json').then(function(h){{tick(h)}}).catch(function(){{}})</script></body></html>
'''
open('/home/user/bias-nq/docs/allstrat.html','w').write(H)
