---
name: nq-hub
description: Regras de trading de NQ/MNQ do dono do NQ Hub (AMD, IDM, BOS, DOL, order blocks, volume profile, zonas de gamma), o que já foi testado e como o site e os indicadores funcionam. Usar sempre que se fale de NQ, MNQ, bias, gamma, TDA, order blocks, do NQ Hub, dos indicadores do TradingView ou quando chegar um print de um gráfico.
---

# NQ Hub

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
| **AMD com high/low protegido** (`amd_ny.pine`): NY abre a mais de 15% do range médio do fecho das 16:00, para o lado do trade; a manipulação não tira o low (long) ou o high (short) das 05:00–09:30; 1.º BOS a 5m até às 11:30; stop atrás da manipulação, 2R ou 16:00 | futuros, 2012–2026, com comissões: 1445 trades, 46% ganhas, +0,15R (longs +0,19R, shorts +0,08R), pior queda 14R; com 1 ponto de derrapagem, +0,09R desde 2019. No índice, 2011–2026: 1401 trades, +0,13R nas duas metades, shorts perto de zero | o melhor filtro medido; vantagem pequena, encontrada entre muitos filtros; em 30 trades, 3 em cada 10 vezes acaba negativo |
| O mesmo BOS, mas com o pre market varrido | futuros: 1937 trades, 41%, −0,05R (2012–19 −0,10R; 2019–26 +0,01R) | não entrar só porque varreu |
| AMD em NY sem filtros (varre nível da noite + BOS 1m/3m/5m), 13 000 trades desde 2010 | −0,04R a −0,06R, igual ao acaso; não ajudam: nível varrido, IDM, 4H, deslocamento, dia da semana | a varridela sozinha não dá vantagem |
| Stop no AMD (pontos com range médio de 482) | com alvo de 2× o stop: 5 pts −0,69R, 10 −0,29R, 20 −0,16R, 40 −0,10R, atrás da manipulação −0,05R. Dos que chegaram a 2R, só 20% aguentavam um stop de 10 pts e 65% um de 40 | menos contratos, não stop mais curto |
| Break-even a 1R | a média não muda; as ganhas descem de 34% para 26% | não dá dinheiro, só troca ganhos por zeros |
| Esperar pelo OTE ou pelo OB depois do BOS | 3m: −0,17R e −0,19R, contra −0,04R a entrar no fecho do BOS; a ordem só enche em 4 a 6 de cada 10 | os melhores não voltam atrás |
| BOS entre as 10:00 e as 10:30; noites com range pequeno (menos de 45% do range médio) | −0,09R a −0,14R nas duas metades dos dados | cortar tamanho ou ficar de fora |
| Zonas de gamma, 5 mais fortes | viraram em 68% de 28 toques; níveis à mesma distância, 45% | promete, só 14 dias |
| Zonas de gamma, 6.ª à 10.ª | 58% de 31 toques, contra 44% | mais fracas, não inúteis |
| OB de 1H | 35% contra 34% ao acaso | igual ao acaso |
| OB de 4H | 37% contra 38% ao acaso | igual ao acaso |
| AMD + VP | 66 entradas, 9 no alvo, 54 no stop, média +0,24R | poucos ganhos grandes, muitas perdas seguidas |
| Primeira hora de NY (9:30–10:30), 711 dias do QQQ | 94% rompem primeiro só um lado; só 17% desses rompem depois o outro | útil para o contexto; fechar para lá é 51% |
| Linhas de extensão desde a abertura (20 sessões) | 51% dos dias chegam à 1.ª, 23% passam a 2.ª | servem para medir, não para apostar na viragem (47%) |
| Horas do high e do low, 2000 dias (out. 2018 a dez. 2026), hora de NY | dia inteiro: mais às 15h, 16h, 18h, 9h e 10h; às 11:00 já há um dos dois em 94% e os dois em 19%. Só NY: a primeira hora faz um dos extremos em 78%, a primeira meia hora em 62% | serve para o tempo, não para o lado; o princípio e o fim têm sempre mais, em qualquer mercado |
| Os mesmos 2000 dias contra o acaso (mesma volatilidade por meia hora) | primeira hora de NY 78% contra 73%; low primeiro e high depois das 14:00 63% contra 56%; high primeiro e low antes das 12:00 25% contra 15%; high entre as 15:00 e as 17:00 28% contra 21% | as horas são quase só volatilidade; o que é do NQ é subir devagar e cair depressa |
| Os dois lados da noite tirados depois das 09:00 | 28% dos dias; só um lado 68%; nenhum 4% | tirado um lado, o outro aguenta em 7 de cada 10 |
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
- `docs/risco.html` faz o tamanho, o ruído por hora, a simulação da conta e as estatísticas do Journal.
- Se já bateu no limite do dia, dizer para parar.
- Avisar quando há uma notícia forte por perto (`docs/data/calendar.json`, `imp` 3).

## Como o site funciona

- GitHub Pages a partir de `main`/`docs`. Dados em `docs/data`, feitos por `hub.py` (bias e zonas), `options.py` (gamma), `rails.py` (zonas carregadas) `horas.py` (ruído por hora), `mercado.py` (quem empurra o NQ, outros mercados, primeira hora) e `noticias.py` (notícias e preços de cripto; também corre sozinho de hora a hora em `noticias.yml`).
- `docs/highlow.html` lê `docs/data/highlow.json`: 3 letras por dia (dia da semana, hora do high, hora do low). Foi feito uma vez, com o conector do TradingView: gráfico diário do NQ1!, `request.security_lower_tf` a 60 minutos e os contratos antigos para 2018–2020. Não se atualiza sozinho.
- A pessoa pediu horas de Nova Iorque nesta página.
- `docs/gamma.html#para` explica as walls com os números do dia.
- As páginas LIT, Ordens e Heatmap ao vivo foram retiradas a pedido, a 23 de dezembro de 2026. Não as voltar a criar sem ser pedido. Só ficaram os endereços a encaminhar para outra página.
- O menu lateral está em `docs/app.js` (`MENU`). As listas de notícias usam `docs/news.js`: só título, hora e ligação.
- `.github/workflows/hub.yml` corre o `hub.py` e `sessao.py` mantém-no de 30 em 30 minutos até ao fecho. O GitHub falha muitos arranques (a 28/12/2026 esteve parado das 03:03 às 15:12): por isso uma execução que arranque de madrugada fica à espera da sessão, as notícias correm `sessao.py vigia` e ligam uma se não houver nenhuma, e o site avisa em todas as páginas quando os dados têm mais de 50 minutos (`docs/risco.js`).
- `hub.json` > `vol`: `vix`, `vxn` e `term` são o fecho da véspera, que o modelo usa; o que se mostra é `vol.agora` (valor do momento, hora em `t` e diferença para o fecho). Não trocar um pelo outro.
- O Journal e o Plano vivem no browser da pessoa (`nqj`, `plano-*`), nunca no repositório.
- `robo.*` e `mesa.*` são projetos à parte, de cripto. Não mexer sem ser pedido.
- Quando mudar JS, CSS ou HTML, subir o `?v=` em todos os `docs/*.html` e `docs/*.js`.
- Testar no browser a 1280 e a 390 de largura, claro e escuro, antes de publicar.
- Indicadores em `docs/tv/*.pine` (Pine v6): `bigtrades` (bolas, absorção, escada de ordens), `ordens_nq` (stops, varridelas, absorção, VWAP), `painel_nq`, `vp_amd`, `ob_htf`, `gamma_nq`, `premarket` (high e low das 05:00 às 09:30), `amd_ny` (lado do dia às 09:30 e BOS com high/low protegido; compilado e corrido no TradingView pelo conector a 29/12/2026, com os mesmos sinais do teste). O painel lê o campo `tv` do `hub.json`. Os outros não foram compilados no TradingView: com o conector ligado, validá-los lá; sem ele, dizê-lo e pedir print de algum erro.

## Armadilhas já conhecidas

- O contrato contínuo do Yahoo salta no rollover (14 de dezembro de 2026, cerca de 280 pontos). Usar `hub.unroll`.
- O CBOE bloqueia o GitHub. As opções vêm do Yahoo.
- No indicador de gamma só se colam os valores (botão "Copiar valores" na página Gamma), no campo Valores das definições. O código só se copia quando muda ou para juntar dias ao replay. De 30 em 30 minutos muda o volume negociado e a volatilidade.
- Os contratos em aberto só mudam uma vez por dia, de manhã. O texto de gamma feito de madrugada fica velho para a abertura.
- O gamma cresce sempre que o preço se aproxima. Só conta o que já estava carregado antes.
- Comparar sempre com o acaso, à mesma distância e à mesma hora. Sem isso, qualquer nível parece funcionar.

## Privacidade

O repositório é público. Nunca lá pôr nomes, saldos, números de conta, trades ou prints da pessoa.
