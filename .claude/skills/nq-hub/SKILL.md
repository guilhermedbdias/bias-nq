---
name: nq-hub
description: Regras de trading de NQ/MNQ do dono do NQ Hub (AMD, IDM, BOS, DOL, order blocks, volume profile, zonas de gamma), o que já foi testado e como o site e os indicadores funcionam. Usar sempre que se fale de NQ, MNQ, bias, gamma, TDA, order blocks, do NQ Hub, dos indicadores do TradingView ou quando chegar um print de um gráfico.
---

# NQ Hub, agora Strikeboard

A 31 de dezembro de 2026 a pessoa mudou o nome do site para **Strikeboard** e escolheu a imagem da escada (`docs/icone.svg`). "NQ Hub" fica só como nome antigo, no repositório e nas skills. No que se vê, dizer sempre Strikeboard.

Responder em português de Portugal, curto e sem jargão técnico. A pessoa é trader e não programa. Se pedir uma coisa clara, fazer e publicar; não devolver código para ela montar.

Há skills próprias para cada tarefa. Se estiverem instaladas, usá-las:

| Quando | Skill |
|---|---|
| perdeu, quer recuperar (tem prioridade) | `nq-travao` |
| preparar o dia | `nq-manha` |
| notícias fortes | `nq-noticias` |
| chega um print | `nq-ler-grafico` |
| walls, gamma, opções | `nq-gamma` |
| heatmap, footprint, CVD, absorção | `nq-ordens` |
| LIT, inducement, trendlines, treino | `nq-lit` |
| contratos e prop firms | `nq-conta` |
| rever trades e Journal | `nq-rever` |
| "isto funciona?" | `nq-testar-ideia` |
| indicadores do TradingView | `nq-indicador` |
| site, dados, publicar | `nq-projeto` |
| "melhora", "mete mais coisas" | `nq-melhorar` |

O que esta pessoa quer: ver as coisas no gráfico, perceber para que servem e poder usá-las já. Estatísticas de velas e de pontos só quando perguntar se uma coisa funciona.

## A estratégia

- **AMD:** acumulação, manipulação, distribuição. O ciclo procura-se na Ásia, em Londres e em Nova Iorque.
- **IDM:** a liquidez que induz antes do movimento. **BOS:** quebra de estrutura que confirma. Sem IDM e BOS não há entrada.
- **DOL:** onde o preço vai buscar liquidez. É o alvo do dia (PDH/PDL, ONH/ONL, EQH/EQL, OB de 4H).
- **Order blocks de 1H e 4H:** do corpo ao pavio. O OB de entrada do AMD é de pavio a pavio.
- **Volume profile:** o POC segura? VAH e VAL rejeitam?
- **SMT:** divergência com o ES. Atenção ao IDM falso (só tirou o mínimo e enganou).
- **Nunca operar no meio do range**, sempre numa extremidade.
- Killzones em hora de Nova Iorque: Londres 02:00–05:00, NY AM 08:30–11:00, NY PM 13:30–16:00.
- A checklist completa está em `docs/plano.js`. As regras exatas do AMD estão em `docs/tv/vp_amd.pine`.

## O que os testes dizem (dezembro de 2026)

Dizer sempre a amostra. Não prometer mais do que isto. Os números de agora estão em `docs/data/`.

| O quê | Resultado | Leitura |
|---|---|---|
| Zonas de gamma, 5 mais fortes | viraram em 68% de 28 toques; níveis à mesma distância, 45% | promete, só 14 dias |
| Zonas de gamma, 6.ª à 10.ª | 58% de 31 toques, contra 44% | mais fracas, não inúteis |
| OB de 1H | 35% contra 34% ao acaso | igual ao acaso |
| OB de 4H | 37% contra 38% ao acaso | igual ao acaso |
| High e low das 05:00 às 09:30 que não tiraram o extremo da noite são tirados em NY AM, os que tiraram ficam (546 dias, agosto de 2024 a dezembro de 2026, 1088 níveis) | não tirou 64% (63% pela distância), varreu e voltou 57% (55%), passou e ficou 82% (81%); a meio do range igual; com um lado de cada, vai primeiro ao que não tirou como a distância manda | igual ao acaso; o que conta é a distância a dividir pelo que NY AM costuma andar: até 10% 92%, 20% 80%, 35% 60%, 50% 47%, mais longe 33% |
| HVN dos 5 dias anteriores (volume verdadeiro do NQ, 230 sessões de fevereiro a dezembro de 2026, 105 toques, contra preços tocados no mesmo dia à mesma hora) | abranda: de setembro a dezembro fica a ±20 pontos em 50 a 55% da hora seguinte contra 39 a 40%, de fevereiro a setembro 53 a 54% contra 50 a 51%; barreira: não vira mais; DOL: sai antes do preço espelhado em 41 a 55%; bias: fecha para o lado do HVN mais forte em 39 a 48% | só dizer onde pode abrandar; não é barreira, nem DOL, nem bias. LVN também igual ao acaso |
| Varrer um nível + BOS em 1 minuto, mecânico (194 dias do QQQ até dezembro de 2026, 291 entradas a fechar o BOS) | com 8 saídas (1R a 5R, empate a 1R, metade a 1R), todas entre −0,01R e −0,17R, igual ou quase igual ao acaso; voltar a 50% da perna também não ganha. Londres deu +0,10R a 1R em 104, dentro do erro | o gatilho sozinho não é vantagem: medir o que a pessoa escolhe, pelo Journal |
| AMD + VP | 66 entradas, 9 no alvo, 54 no stop, média +0,24R | poucos ganhos grandes, muitas perdas seguidas |
| Primeira hora de NY (9:30–10:30), 711 dias do QQQ | 94% rompem primeiro só um lado; só 17% desses rompem depois o outro | útil para o contexto; fechar para lá é 51% |
| Linhas de extensão desde a abertura (20 sessões) | 51% dos dias chegam à 1.ª, 23% passam a 2.ª | servem para medir, não para apostar na viragem (47%) |
| Horas do high e do low, 2000 dias (out. 2018 a dez. 2026), hora de NY | dia inteiro: mais às 15h, 16h, 18h, 9h e 10h; às 11:00 já há um dos dois em 94% e os dois em 19%. Só NY: a primeira hora faz um dos extremos em 78%, a primeira meia hora em 62% | serve para o tempo, não para o lado; o princípio e o fim têm sempre mais, em qualquer mercado |
| Os mesmos 2000 dias contra o acaso (mesma volatilidade por meia hora) | primeira hora de NY 78% contra 73%; low primeiro e high depois das 14:00 63% contra 56%; high primeiro e low antes das 12:00 25% contra 15%; high entre as 15:00 e as 17:00 28% contra 21% | as horas são quase só volatilidade; o que é do NQ é subir devagar e cair depressa |
| Quando o NQ mexe, 823 dias em meias horas (ago. 2023 a dez. 2026) | às 08:30: CPI 3,6 vezes o normal, NFP 3,5, PPI 2,3, PCE 1,7, quinta sem notícia forte 1,4; ISM às 10:00 1,4; Fed 2,2 às 14:00 e 3,4 às 14:30 | serve para o tamanho do stop e para saber quando esperar |
| Direção da primeira meia hora depois de uma notícia | seguiu até às 16:00 em 20 de 40 (CPI), 14 de 36 (NFP), 14 de 27 (Fed), 39 de 74 (ISM) | cara ou coroa: não perseguir |
| NQ na primeira meia hora contra o esperado | CPI abaixo: subiu em 9 de 11; CPI acima: desceu em 6 de 10; PPI acima: desceu em 17 de 21; NFP não separa | pista, poucos casos |
| Os dois lados da noite tirados depois das 09:00 | 28% dos dias; só um lado 68%; nenhum 4% | tirado um lado, o outro aguenta em 7 de cada 10 |
| IB da abertura do dia, 23:00 às 00:00 (554 dias, agosto de 2024 a dezembro de 2026) | partem os dois lados em 79% dos dias, igual ao acaso (79%). O que serve é a distância ao IB a dividir pelo que falta andar: diz quantas vezes o preço não volta lá até às 17:00, e a conta de 2024 e 2025 acertou em 2026 | chop ou trend do dia |
| Tamanho desse IB | menos de 10% do que o dia costuma andar: dia parado (0,76 do normal). Mais de 20%: 1,25 do normal | contar com mais ou menos movimento |
| Ordens reais no IB da abertura (179 noites, QQQ na Binance) | acertam na primeira quebra em 54% e no dia em 56%. Também não ajudam a saber se o preço volta | só para ver |
| Estar em trend às 14:30 pelo IB da abertura | NY AM sai do seu IB em 45%, contra 44% | não serve para NY AM |
| IB de 60 minutos, NY AM (742 dias, 2024 a 2026; imagem da edgeful) | às 17:00 o preço está fora do IB em 44% dos dias. Ainda não partiu às 16:15: 14%. Partiu e ficou fora às 16:15: 78%. Partiu e voltou para dentro: 26% | dizer se é chop; não é entrada |
| Outro lado do IB aguenta depois de partir um | 79% (84% em 2026, 77% antes), mas 74% ao acaso, e só 50% fecham para lá do lado que partiu | não chamar trend a isto |
| Abertura fora do range, vela de 15m ≥ 0,2%, IB ≥ 0,6% | sem nenhum, 45% partem os dois lados; com dois ou três, 13%. Não mudam nada até às 17:00 | só para o dia inteiro |
| Low do dia feito na Ásia (18:00–02:00) | 37% das segundas, 23% nos outros dias; igual nas duas metades dos dados | contexto para segunda-feira |
| SMT com o ES numa varridela, 582 dias | vira em 44%, contra 46% quando o ES também varre | não decide nada sozinho |
| OB de 1H/4H com o IDM já varrido | 20 trades, 30% ganhas, +1,58R; sem IDM, 13 trades, +0,46R | promete, amostra muito pequena |
| Trendline de 3 toques, sozinha | reversão −0,17R em 201 casos; quebra +0,02R em 232 | igual ao acaso; só mostra onde estão os stops |
| Desvios −1 a −4 da perna de manipulação, 77 entradas | o preço chega lá tanto como a distância daria | servem de alvo, não de sinal |
| Strikes mais negociados no próprio dia | ainda sem teste; `volume_log.json` começou a gravar a 23 de dezembro | não prometer nada |
| BTC, ES, VIX, juros, dólar, ouro | nenhum antecipa a meia hora seguinte do NQ | explicam, não preveem |
| Stop de 20 pontos na abertura de NY | tocado em 30 minutos em 91% das entradas ao acaso | apertado demais para a volatilidade atual |

## Quando chega um print

1. Ler o eixo do preço, a hora (o gráfico está em hora de Nova Iorque) e o texto do indicador. Confirmar se o texto de gamma é de hoje e de depois da abertura.
2. Comparar com `docs/data/hub.json` e `docs/data/rails.json`.
3. Dizer o que está certo, o que mudar e o que falta. Uma zona abaixo do preço é suporte, uma acima é resistência.
4. No indicador, "call wall" é onde há mais calls a mais acima do preço e "put wall" onde há mais puts a mais abaixo, nas opções até 7 dias. Não puxam o preço de longe. No código antigo chamavam-se "íman" e "repulsor".
5. Dar níveis, probabilidades e condições. Não dizer "compra" nem "vende agora". A entrada é o IDM e o BOS dentro da zona.

## Risco vem primeiro

- Em contas de prop firm, a perda máxima manda mais do que o acerto. Antes de falar de alvos, falar de quanto se arrisca.
- `docs/entrar.html` (menu: Antes de entrar) examina a trade pelas regras da pessoa (IDM, BOS, extremidade), limite do dia, notícia e bias do Plano, e dá os MNQ por conta. Guarda no Journal com `ex`, e a Risco compara as que cumpriam com as que não cumpriam. As contas estão em `docs/entrar.js`, testadas em `testes_nq.py`; os saldos ficam só no browser (`plano-contas`).
- `docs/trade.js` (Ao vivo) desenha a trade e os avisos da pessoa no gráfico, arrastados com o dedo; `nqtrade` guarda a trade marcada e é a mesma em Antes de entrar. "Entrei" abre-a no Journal e "Fechar" escreve a saída e o PnL. `cenarios()` em `docs/plano.js` faz os dois cenários do Plano a partir da liquidez por tirar. A Hoje começa por "O teu dia" (`meuDia`). Uma conta com o mesmo nome da firma do Journal desconta sozinha as perdas (`eFalta`).
- `docs/risco.html` faz o tamanho, o ruído por hora, a simulação da conta e as estatísticas do Journal.
- Se já bateu no limite do dia, dizer para parar.
- Avisar quando há uma notícia forte por perto (`docs/data/calendar.json`, `imp` 3).

## Como o site funciona

- GitHub Pages a partir de `main`/`docs`. Dados em `docs/data`, feitos por `hub.py` (bias e zonas), `options.py` (gamma), `rails.py` (zonas carregadas) `horas.py` (ruído por hora), `mercado.py` (quem empurra o NQ, outros mercados, primeira hora) e `noticias.py` (notícias e preços de cripto; também corre sozinho de hora a hora em `noticias.yml`).
- `docs/highlow.html` lê `docs/data/highlow.json`: 3 letras por dia (dia da semana, hora do high, hora do low). Foi feito uma vez, com o conector do TradingView: gráfico diário do NQ1!, `request.security_lower_tf` a 60 minutos e os contratos antigos para 2018–2020. Não se atualiza sozinho.
- A pessoa pediu horas de Nova Iorque nesta página.
- `docs/quando.html` (mapa de meia em meia hora, relógio do high e do low, reação às notícias) lê `quando.json`, feito pelo `quando.py` a partir de `quando_base.json`. A base veio do conector do TradingView: gráfico diário, `request.security_lower_tf` a 30 minutos, e o calendário económico por categoria. As sessões e as notícias novas entram sozinhas pelo `hub.py`. O que saiu numa notícia nova só se sabe pelo "anterior" da seguinte: com o conector ligado, dá para o preencher logo em `ev`.
- `estrutura.json`, feito pelo `estrutura.py` dentro do `hub.py`, tem o range, o último BOS, o nível protegido, a zona de valor e a liquidez por tirar. Serve só para a Crítica. Os gráficos com a análise desenhada (linha, curvas, zonas, quadro de estrutura) que a pessoa mandou a 31 de dezembro de 2026 são exemplos do que ela vai enviar para ser criticado: mandou tirá-los do site. Não os voltar a pôr lá.
- `docs/vivo.html` com `docs/vivo.js` (menu: Ao vivo) é a plataforma própria pedida a 31 de dezembro de 2026, **no lugar do TradingView**: gráfico de 1, 3, 5 e 15 minutos com o gamma por strike em cada vela, a escada à direita, walls a mexer, níveis, sessões e avisos com som. A pessoa disse que não quer usar o TradingView: melhorias ao gráfico e ao gamma fazem-se aqui, não em Pine.
- O preço ao vivo vem do contrato do Nasdaq-100 na Hyperliquid (`xyz:XYZ100`) e, se falhar, do QQQ na Binance, os dois abertos e sem chave. É acertado para NQ pela razão medida nas velas verdadeiras do site. Medido a 31 de dezembro contra o NQ da CME, 103 minutos: 2,2 pontos de diferença típica, 6,8 no pior. Nunca dizer que é o preço da CME: esse, em tempo real, é pago. A Binance recusa servidores nos Estados Unidos (erro 451), por isso a segunda fonte só se testa com respostas simuladas.
- Ao vivo mexem o preço e a conta do gamma. Os contratos em aberto mudam uma vez por dia e a volatilidade chega com os dados do site, de meia em meia hora.
- A tabela "QQQ, preço a preço" troca entre gamma, vanna, delta e contratos. Os contratos em aberto vêm do `escada.json` e os negociados do `fluxo` do `rails.json` (só os 14 strikes mais negociados, última sessão). A pessoa chama-lhes "ordens": explicar que não são ordens à espera no livro.
- O gráfico usa a biblioteca Lightweight Charts (Apache 2.0, em `docs/lib`): o logótipo e o crédito têm de ficar.
- `docs/escada.html` (menu: Opções) e a página Hoje usam `docs/terminal.js`: gamma, vanna e delta por strike e vencimento, gamma ao longo do tempo e o mapa até ao fecho, tudo a partir de `escada.json` e `rails.json`.
- No site e na Crítica o lado diz-se sempre **bullish** ou **bearish** (pedido a 31 de dezembro de 2026). O que está guardado continua `cima/baixo`, `Alta/Baixa` e `Long/Short`: só se traduz ao mostrar, com `ld()` do `app.js`, para não perder planos nem trades antigos.
- `dias.json`, feito pelo `dias.py`, tem as últimas 6 sessões de Nova Iorque com os contratos em aberto de cada manhã, o preço do QQQ onde se negociou mais dinheiro por dia (`vol`), os highs e lows por tirar (`liq`) e as notícias fortes que aí vêm (`agenda`). Serve o gráfico "5 dias" da Hoje e das Opções (`diasChart`) e a tabela "O que as opções esperam de cada dia" (`saltos`: variância de um vencimento menos a do anterior).
- `agenda` recebe sozinha as notícias da semana. As do mês entram à mão, pelo calendário económico do conector do TradingView; o `saude.py` avisa quando estão a acabar.
- O dark pool por preço é pago. O que se mostra é volume do QQQ, e diz-se que é volume. Não lhe chamar dark pool.
- `docs/critica.html` (menu: Crítica): a pessoa escreve a análise antes de NY AM, o site copia-a com os dados do hub num só texto (`NQHUB1|{…}`) e ela cola-o na página privada dela no Claude, que critica ponto por ponto e lê até três prints. O código dessa página está em `critica/index.html`; depois de o mudar é preciso atualizar o artefacto. Lá vai também o `exemplo.jpg`, o gráfico-modelo que acompanha todas as críticas: existe só no artefacto, por ser um print, e não se pode apagar ao atualizar. A página é privada e as críticas ficam só na conta da pessoa. Nunca pôr uma chave da API no site.
- **Treino na Crítica (1 de janeiro de 2027):** a pessoa treina em replay e a crítica julgava pela sessão seguinte. Agora há Hoje e Treino nas duas páginas. `treino.py` guarda cada sessão fechada em `docs/data/treino/AAAA-MM-DD.json` (velas de 5 minutos do Yahoo, sem ajuste de rollover, para baterem com o gráfico dela) e `dias.json`; `docs/treino.js` refaz níveis, HVN e velas só até à hora em que o replay parou. O que veio depois vai em `depois`, que a página privada nunca manda ao Claude e só mostra depois da crítica. Em treino o pedido não leva data real, dados do hub nem erros de análises que não sejam de treino. `vp.nos` e `tNos` fazem a mesma conta de HVN: mudar os dois. A crítica dá também uma **ideia** (pedido a 1 de janeiro de 2027): esperar pela zona, esperar pela confirmação ou ficar de fora, sempre com condição e nunca "entra já". A página refaz as contas (R, lado do stop, ruído) e no treino mostra se a ideia ia ao stop ou ao alvo. As velas do TradingView são do plano dela: servem para medir, não para pôr no repositório.
- `docs/gamma.html#para` explica as walls com os números do dia.
- As páginas LIT, Ordens e Heatmap ao vivo foram retiradas a pedido, a 23 de dezembro de 2026. Não as voltar a criar sem ser pedido. Só ficaram os endereços a encaminhar para outra página.
- O menu lateral está em `docs/app.js` (`MENU`). As listas de notícias usam `docs/news.js`: só título, hora e ligação.
- `.github/workflows/hub.yml` corre o `hub.py` e `sessao.py` mantém-no de 30 em 30 minutos até ao fecho. O GitHub falha muitos arranques (a 28/12/2026 esteve parado das 03:03 às 15:12): por isso uma execução que arranque de madrugada fica à espera da sessão, as notícias correm `sessao.py vigia` e ligam uma se não houver nenhuma, e o site avisa em todas as páginas quando os dados têm mais de 50 minutos (`docs/risco.js`).
- `hub.json` > `vol`: `vix`, `vxn` e `term` são o fecho da véspera, que o modelo usa; o que se mostra é `vol.agora` (valor do momento, hora em `t` e diferença para o fecho). Não trocar um pelo outro.
- O Journal e o Plano vivem no browser da pessoa (`nqj`, `plano-*`), nunca no repositório.
- `robo.*` e `mesa.*` são projetos à parte, de cripto. Não mexer sem ser pedido.
- Quando mudar JS, CSS ou HTML, subir o `?v=` em todos os `docs/*.html` e `docs/*.js`.
- Testar no browser a 1280 e a 390 de largura, claro e escuro, antes de publicar.
- Indicadores em `docs/tv/*.pine` (Pine v6): `bigtrades` (bolas, absorção, escada de ordens), `ordens_nq` (stops, varridelas, absorção, VWAP), `painel_nq`, `vp_amd`, `ob_htf`, `gamma_nq`, `premarket` (high e low das 05:00 às 09:30), `ib_dia` (IB das 23:00, zona de chop e marca de trend; as tabelas são as do `IBD` em `docs/ib.js`: mudar num é mudar no outro; tem cerca de 50 definições e, no IB das 14:30, uma correção própria, `KX` e `KY`), `mapa_preco` (tempo por preço: casas, vale, limites, topos e fundos, e a % de tocar em cada nível), `highs_lows` (highs e lows importantes de 4H e 1H por tirar; a pessoa quer só "4H" e "1H" escrito no gráfico, sem preços nem buy e sell). O painel lê o campo `tv` do `hub.json`. Provar no conector do TradingView, se estiver ligado (ver `nq-indicador`); sem ele, dizer que não foi compilado lá.

## Armadilhas já conhecidas

- O contrato contínuo do Yahoo salta no rollover (14 de dezembro de 2026, cerca de 280 pontos). Usar `hub.unroll`.
- O CBOE bloqueia o GitHub. As opções vêm do Yahoo.
- Desde 30 de dezembro de 2026 o Yahoo só entrega o NQ de hora a hora (o QQQ continua ao minuto). `direto.completa` junta o que falta com o contrato da Hyperliquid acertado, e o `hub.json` diz em `real` onde acaba a última vela verdadeira.
- A razão NQ/QQQ muda de um dia para o outro (41,526 a 30 de dezembro, 41,500 a 31) e quase nada durante o dia. Antes da abertura já é a do dia: `direto.razao` mede-a com o QQQ fora de horas.
- **Quando a pessoa diz IB, quer o da abertura do dia** (primeira hora da sessão, 23:00 às 00:00 de Lisboa), com as ordens e chop ou não. Foi ela que corrigiu, a 31 de dezembro de 2026. O das 9:30 de Nova Iorque ficou como segundo separador.
- `docs/ib.html` (menu: Chop ou trend) é o IB da abertura do dia; `docs/ibny.html` é o de Nova Iorque. As contas estão em `docs/ib.js` (`IBD` e `IBX`, a primeira também na Hoje e na Ao vivo) e os dados em `ib.py` (`docs/data/ib.json`, com o dia em `dia`).
- As ordens dessa hora são reais mas de contratos que copiam o Nasdaq: `ordens.yml` corre `ordens.py` todas as noites à escuta da Hyperliquid (`ordens_hl.json`), e o hub vai buscar as do QQQ ao arquivo da Binance na manhã seguinte (`ordens.json`). Pôr o `ordens.yml` a correr à mão só experimenta a ligação. Estimar compras e vendas pelas velas acerta no lado em 60% das vezes: não usar.
- `sessao.py` corre às 10:32 de Nova Iorque para o IB de Nova Iorque ficar logo certo; o hub da 01:41 UTC acerta o da abertura.
- Com a bolsa aberta, os máximos e mínimos que o Yahoo ainda não tem vêm do QQQ (`direto.bolsa`): a 31 de dezembro de 2026 deu o IB certo ao tick, e o contrato da Hyperliquid falhava 12 a 23 pontos.
- A pessoa quer ver o QQQ sempre a mexer e os valores minuto a minuto. `docs/direto.js` liga o preço ao vivo em todas as páginas e avisa com o evento `preco`; as Opções e a Ao vivo refazem os valores a cada segundo. Só os contratos em aberto (uma vez por dia) e a volatilidade (meia em meia hora) é que não mexem ao minuto: dizer sempre isto.
- No indicador de gamma só se colam os valores (botão "Copiar valores" na página Gamma), no campo Valores das definições. O código só se copia quando muda ou para juntar dias ao replay. De 30 em 30 minutos muda o volume negociado e a volatilidade.
- Os contratos em aberto só mudam uma vez por dia, de manhã. O texto de gamma feito de madrugada fica velho para a abertura.
- O gamma cresce sempre que o preço se aproxima. Só conta o que já estava carregado antes.
- Comparar sempre com o acaso, à mesma distância e à mesma hora. Sem isso, qualquer nível parece funcionar.

## Privacidade

O repositório é público. Nunca lá pôr nomes, saldos, números de conta, trades ou prints da pessoa.
