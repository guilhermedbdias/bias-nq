V='30'
def fig(k,alt,cap): return f'<figure><picture><source media="(max-width:760px)" srcset="strat/{k}_m.png?v={V}" width="1062" height="990"><img src="strat/{k}.png?v={V}" width="1360" height="840" alt="{alt}"'+('' if k=='dia' else ' loading="lazy"')+f'></picture><figcaption>{cap}</figcaption></figure>'
def ps(L): return '<ol class="ps">'+''.join(f'<li><span class="q">{i+1}</span><span><b>{a}</b><small>{b}</small></span></li>' for i,(a,b) in enumerate(L))+'</ol>'
def setup(i,t,lead,f,L,n): return f'<section id="{i}"><h2>{t}</h2><p class="sl">{lead}</p><div class="two"><div>{f}</div><div>{ps(L)}</div></div><div class="nt">{"".join(f"<p>{x}</p>" for x in n)}</div></section>\n'
def dl(L): return '<dl>'+''.join(f'<div><dt>{a}</dt><dd>{b}</dd></div>' for a,b in L)+'</dl>'
S=[]
S.append(f'''<section id="dia"><h2>O dia, por horas</h2>
{fig('dia','NQ a 15 minutos no dia 11 de dezembro: Londres varre o mínimo da Ásia às 8:25, Nova Iorque faz a armadilha antes das 15:00 e o máximo do dia sai às 16:30','NQ, 11 de dezembro, 15 minutos. O ciclo inteiro num dia só.')}
<div class="scroll"><table class="hr"><thead><tr><th>Lisboa</th><th>O que costuma acontecer</th><th>O que fazes</th></tr></thead><tbody>
<tr><td>0 às 7</td><td><b>Ásia.</b> Junta liquidez dos dois lados.</td><td>Marca o máximo, o mínimo e os teus POI. Não entres.</td></tr>
<tr><td>7 às 9</td><td><b>Frankfurt e Londres.</b> O inducement principal. Esse extremo devia aguentar o dia.</td><td>Procura a varridela num ponto que já tinhas marcado.</td></tr>
<tr><td>13 às 15</td><td><b>Nova Iorque.</b> Se o draw ainda está aberto, continua ou recua.</td><td>Segue a direção da manhã. Só há viragem num ponto externo.</td></tr>
<tr><td>16 às 18</td><td><b>Fecho de Londres.</b> Muitas vezes um movimento pequeno ao contrário.</td><td>Sai. Se entrares, o alvo é só a estrutura seguinte.</td></tr></tbody></table></div>
<p class="note av"><b>No NQ as horas são outras.</b> Estas foram pensadas para EURUSD. Em 2000 dias de NQ, o máximo ou o mínimo do dia saiu entre as 7 e as 9 em só 10% deles, menos do que ao acaso (17%). Entre as 14 e as 16 foram 36%. Usa a ordem dos passos e deixa as horas para <a class="lnk" href="highlow.html?v={V}">as do NQ</a>.</p></section>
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
S.append(setup('londres','Londres','O setup principal. Varre um lado da Ásia, vira, e dá uma segunda oportunidade.',
 fig('londres','NQ a 5 minutos no dia 11 de dezembro: inducement às 8:25, RBOS, mitigação às 9:10 e alvo no máximo da Ásia','NQ, 11 de dezembro, 5 minutos. O mesmo dia, visto de perto.'),
 [('Inducement','Entre as 7 e as 9 passa o mínimo da Ásia e volta para dentro. É o FBOS, a quebra falsa.'),
  ('RBOS','Uma vela fecha acima do último máximo. É a quebra a sério. No M5 é mais segura do que no M1.'),
  ('Mitigação','Volta às últimas uma ou duas velas contrárias. É aqui que se entra. Na varridela, só com muita experiência.'),
  ('Alvo','O outro lado da Ásia. Depois, a estrutura seguinte. O stop fica atrás da varridela, sem o encolher.')],
 ['Se Frankfurt já varreu às 7, Londres não tem de repetir.','A mitigação pode não vir e o movimento é bom na mesma. Se perdeste as duas, acabou o dia.']))
S.append(setup('trap','NY Trap','Nova Iorque quebra uma estrutura pequena, atrai gente para o lado errado e segue a direção da manhã.',
 fig('trap','NQ a 5 minutos no dia 24 de novembro: Nova Iorque passa o máximo das 12:00 às 15:00, falha e cai até às 16:10','NQ, 24 de novembro, 5 minutos. O dia já vinha a descer.'),
 [('Um máximo pequeno','O dia desce e o preço recua para cima, até um máximo à vista de todos.'),
  ('Passa e falha','Quem comprou a quebra ficou preso. Entra no POI de 15 minutos, não no primeiro SMT.'),
  ('Draw ainda aberto','É a condição. Se já foi tocado, isto não é uma NY Trap.'),
  ('Saída','No draw, ou quando chegam as 16. A partir daí conta com uma viragem.')],
 ['O erro mais comum é gastar o risco na primeira varridela sem importância e ter medo da que interessa.']))
S.append(setup('fecho','Fecho de Londres','O draw já foi feito e o preço respira. É um trade pequeno, com alvo perto.',
 fig('fecho','NQ a 5 minutos no dia 22 de dezembro: varre os mínimos às 17:30, faz RBOS e sobe até à estrutura seguinte','NQ, 22 de dezembro, 5 minutos.'),
 [('Último mínimo','O dia já chegou onde tinha de chegar.'),
  ('Varre','Entre as 16 e as 18, com inducement, mitigação ou os dois.'),
  ('RBOS','Sem quebra não há viragem.'),
  ('Alvo','Só a estrutura seguinte. 5R chega.')],
 ['As notas contradizem-se aqui: noutro vídeo não há entradas depois das 15. O mais seguro é usar esta janela para sair do trade da tarde.']))
S.append(setup('asia','Quando a Ásia já fez o trabalho','Normalmente a Ásia dá a liquidez e Londres vai buscá-la. Às vezes a Ásia faz tudo sozinha.',
 fig('asia','NQ a 5 minutos no dia 16 de dezembro: a Ásia varre o mínimo à 1:40, sobe até às 5:25 e Londres fica parada','NQ, 16 de dezembro, 5 minutos.'),
 [('Mínimo','Forma-se logo no início da noite.'),
  ('Inducement','Varre-o e sai com força. Se mexeu a partir de um inducement, esse ponto conta como protegido.'),
  ('Já foi feito','O movimento que seria de Londres aconteceu na Ásia.'),
  ('Londres','Pode ficar parada ou só continuar. Não entres contra a Ásia só porque são 7 horas.')],
 ['Pergunta sempre porque é que a Ásia mexeu. Se não vês razão, o extremo dela ainda deve ser varrido.','Depois de um inducement a sério o preço não hesita. Se fica a serrar ao pé do mínimo que varreu, deve voltar lá.']))
S.append(setup('poi','SMT ou POI','Aqui SMT é <b>Smart Money Trap</b>, uma zona que parece boa e serve de armadilha. Não é a divergência com o ES.',
 fig('poi','NQ a 15 minutos no dia 10 de dezembro: toca primeiro no SMT, reage, passa-o e só vira no POI às 14:45','NQ, 10 de dezembro, 15 minutos.'),
 [('SMT','A origem da queda forte. Quem segue a receita vende aqui. Reagiu 360 pontos e mesmo assim era a armadilha.'),
  ('POI','A zona mais acima, de onde saiu o movimento depois de varrer estrutura.'),
  ('Entrada','O preço stopou quem vendeu no SMT e só então chegou ao POI.')],
 ['<b>Armadilha primeiro:</b> pode levar o preço ao POI. <b>POI primeiro:</b> a armadilha já só é liquidez, não a uses para entrar.','Uma reação forte não transforma um SMT em POI.','Se o alvo foi tocado sem te apanhar a ordem, apaga-a. Essa zona está gasta.']))
S.append(setup('cont','Continuação','Para quem perdeu a viragem. Entra-se na direção que já está feita.',
 fig('cont','NQ a 5 minutos no dia 3 de novembro: inducement às 7:20, SMT quebrado às 9:05, volta ao POI de continuação às 12:00 e sobe','NQ, 3 de novembro, 5 minutos.'),
 [('Inducement','A viragem principal já aconteceu.'),
  ('SMT que quebra','O preço reage nele e depois passa-o.'),
  ('POI de continuação','O último mínimo antes da quebra. Ordem limite aí, de preferência no M5.'),
  ('Saída','No início do próximo SMT.')],
 ['O mínimo original devia aguentar até ao alvo. A reentrada não está protegida: leva stop próprio.']))
S.append(setup('semana','A semana','Cada semana tem um só máximo e um só mínimo. Se reconheces um deles, tens o bias do resto.',
 fig('semana','NQ a 1 hora na semana de 19 de outubro: máximo de segunda varrido na quarta, queda na quinta até passar o mínimo de terça e sexta de lado','NQ, semana de 19 de outubro, 1 hora.'),
 [('Estrutura','Segunda deixa um máximo. Marca as últimas duas ou três semanas no M15.'),
  ('Inducement da semana','Varre um ponto externo do M15 e reage. Confirma no M15, nunca só no 1 minuto.'),
  ('Alvo','O ponto oposto do M15. Entra-se no 3 ou no 5 minutos, com stop atrás do extremo.'),
  ('Sexta','Costuma andar de lado.')],
 ['A semana ideal é segunda a acumular, terça com o inducement, quarta e quinta a andar. Neste exemplo foi na quarta: o dia da semana nunca é sinal.','Depois do máximo da semana, desconfia dos longs que aparecem a meio até o alvo ser tocado.','No NQ, em 742 semanas, o mínimo das semanas de alta ficou feito até terça em 72% delas.']))
S.append(setup('reac','Re-acumulação','O preço para a meio do caminho, junta liquidez outra vez e continua.',
 fig('reac','NQ a 15 minutos a 16 de dezembro: inducement à 1:30, range até às 14:30, varridela às 16:00 e quebra às 18:45','NQ, 16 de dezembro, 15 minutos.'),
 [('Inducement','A viragem principal, com um movimento limpo a seguir.'),
  ('Range','Anda de lado e deixa stops por baixo.'),
  ('Varre o range','Na direção contrária ao movimento.'),
  ('Quebra','Entra na mitigação, se vier. Sai no ponto de estrutura seguinte.')],
 ['Neste dia a mitigação não veio. O mercado não te deve uma.']))
S.append(f'''<section id="risco"><h2>Risco e saídas</h2><div class="half">{dl([
('Por trade','0,5% da conta'),('Por dia','No máximo dois ou três trades'),('Perda máxima','1% em Londres, 1,5% no dia inteiro'),('Ganhaste de manhã','Acabou o dia'),('Notícias','Em NFP e notícias grandes o esquema não vale')])}{dl([
('Trade principal','Aguenta a reação no SMT. Não feches por medo.'),('Reentrada','Sai no início do próximo SMT'),('Bias pouco claro','Sai no próximo SMT ou OB, em vez de deixar 15R voltar a zero'),('Entrada tardia','Quanto mais tarde entras, mais perto fica o alvo'),('Mais um R','Não esperes horas por ele')])}</div>
<div class="nt"><p>É a saída que paga, não a entrada. Se os limites da tua conta forem mais apertados do que estes, <a class="lnk" href="risco.html?v={V}">mandam os da conta</a>.</p></div></section>
<section id="erros"><h2>Erros que se repetem</h2><div class="half"><ul class="er"><li>Vender só porque varreu às 7:30.</li><li>Comprar logo a seguir a uma vela de alta.</li><li>Entrar a meio de uma trendline, ou num OB encostado a ela.</li><li>Achar que cada recuo é o fim da tendência.</li><li>Querer uma mitigação perfeita.</li></ul><ul class="er"><li>Achar que break-even é seguro.</li><li>Deixar ordens antigas no mercado.</li><li>Forçar um trade porque te levantaste cedo.</li><li>Mudar de timeframe a toda a hora.</li><li>Muitos pares e pouca prática em cada um.</li></ul></div></section>
<section id="treino"><h2>Para treinar</h2>{dl([
('Janelas','10 exemplos de cada, com a entrada e o inducement marcados'),('AMD','20 exemplos, 10 deles com um SMT válido. Em 1, 3, 5 e 15 minutos, não em 4H'),('Zonas','10 POI de viragem, 5 de continuação e 15 SMT'),('Semanas','15 semanas com o dia, a hora e a razão do máximo e do mínimo')])}
<div class="nt"><p>Usa o NQ e só situações que ias mesmo operar. Primeiro em demo.</p></div></section>
<section id="palavras"><h2>Palavras</h2>{dl([
('Inducement','A varridela que atrai gente para o lado errado antes da viragem'),('Draw','A liquidez para onde o preço vai. É o teu DOL.'),('FBOS','Quebra falsa: passa o nível e volta'),('RBOS','Quebra a sério, contra a manipulação'),('Mitigação','O preço volta ao OB de onde saiu'),('POI','Um OB que se formou depois de varrer estrutura. É um bom preço, não uma promessa.'),('Interno e externo','Externo é o extremo que segura o movimento todo. Interno é o que fica pelo meio. Os internos fazem o preço andar, o externo pode virá-lo.')])}</section>
<section id="provar"><h2>O que está por provar</h2>{dl([
('Inducement das 7 às 9 em 60% dos dias','Dito para EURUSD, sem dados. No NQ o extremo do dia sai nessa janela em 10%.'),
('70% dos ganhos são continuações','Sem fonte'),
('10 TP numa semana, 15R, 24R','Exemplos escolhidos depois de se saber o resultado'),
('O dólar confirma','Só faz sentido em pares com dólar. No NQ testei-o e não ajudou a acertar no lado.'),
('Stop','As notas não dão uma regra geral. Usa a tua.')])}
<div class="nt"><p>Os gráficos desta página também foram escolhidos por se ver tudo bem. Mostram como é o setup, não quantas vezes ganha.</p>
<p class="n">Resumo de notas dos vídeos do STRAFE. As ideias são do autor e o NQ Hub não tem ligação a ele. Os gráficos são do NQ, com preços reais.</p></div></section>''')
IDX=[('dia','Horas'),('antes','Antes de entrares'),('londres','Londres'),('trap','NY Trap'),('fecho','Fecho de Londres'),('asia','Ásia'),('poi','SMT ou POI'),('cont','Continuação'),('semana','Semana'),('reac','Re-acumulação'),('risco','Risco e saídas'),('provar','O que está por provar')]
H=f'''<!DOCTYPE html>
<html lang="pt-PT"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>ALL STRAT · NQ Hub</title><link rel="stylesheet" href="app.css?v={V}"><style>
.ps{{list-style:none;margin:0;padding:0}}.ps li{{display:grid;grid-template-columns:24px 1fr;gap:8px;padding:10px 0;border-top:1px solid var(--line)}}.ps li:last-child{{border-bottom:1px solid var(--line)}}.ps b{{display:block}}.ps .q{{font-weight:650;color:var(--gam);font-variant-numeric:tabular-nums}}.ps small{{color:var(--mut);font-size:14.5px;display:block}}
figure{{margin:0 0 14px}}figure img{{display:block;width:100%;height:auto;border:1px solid var(--line);background:#fff}}figcaption{{color:var(--mut);font-size:13.5px;margin-top:6px}}#dia figure{{max-width:860px}}
.sl{{max-width:70ch;margin-bottom:16px}}.nt{{max-width:75ch;margin-top:14px}}.nt p{{margin:0 0 8px}}.two{{grid-template-columns:8fr 5fr;gap:36px}}
.hr{{max-width:900px}}.hr td:first-child{{white-space:nowrap}}.av{{margin:20px 0 0}}
.ix{{display:flex;flex-wrap:wrap;gap:4px 18px;margin:0 0 30px;font-size:14.5px}}.ix a{{text-underline-offset:3px;padding:3px 0}}
.er{{margin:0;padding:0;list-style:none}}.er li{{padding:9px 0;border-top:1px solid var(--line)}}.er li:last-child{{border-bottom:1px solid var(--line)}}
#provar dl>div,#palavras dl>div,#treino dl>div{{grid-template-columns:minmax(120px,260px) 1fr}}
@media(max-width:900px){{.two{{grid-template-columns:minmax(0,1fr);gap:0}}}}
@media(max-width:520px){{#provar dl>div{{grid-template-columns:1fr;gap:2px}}#treino dl>div,#palavras dl>div{{grid-template-columns:96px 1fr}}.hr td:first-child{{white-space:normal;width:52px}}}}</style></head><body data-p="allstrat">
<main><h1>ALL STRAT</h1><p class="lead">O preço varre um lado, volta à zona de onde saiu e corre até à liquidez do outro. Primeiro a estrutura, depois a hora.</p>
<nav class="ix" aria-label="Nesta página">{''.join(f'<a href="#{a}">{b}</a>' for a,b in IDX)}</nav>
{''.join(S)}</main>
<script src="app.js?v={V}"></script><script src="sync.js?v={V}"></script>
<script>J('hub.json').then(function(h){{tick(h)}}).catch(function(){{}})</script></body></html>
'''
open('/home/user/bias-nq/docs/allstrat.html','w').write(H)
