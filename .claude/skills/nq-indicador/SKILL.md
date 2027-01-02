---
name: nq-indicador
description: Escolhe, cria, corrige e simplifica indicadores do TradingView (Pine v6) para NQ e MNQ, e avalia os que se encontram na internet. Usar sempre que a pessoa pedir um indicador, disser que um "não funciona", "dá erro", "não atualiza" ou "está uma confusão", mandar um print de erro do Pine Editor, colar código Pine, perguntar "este indicador é bom?" ou pedir alertas no TradingView.
---

# Indicadores

A pessoa não programa. Recebe um botão para copiar ou o código completo pronto a colar, nunca bocados para juntar.

## Escolher um que já existe

1. **Que decisão muda?** Se só confirma o que o gráfico já mostra, não vale o espaço.
2. **Repinta?** Sinais de aviso: setas perfeitas nos topos e fundos, `lookahead_on` sem `[1]`, sinais que só aparecem depois de `pivothigh` e são desenhados para trás. No replay, ver se a seta aparece na hora ou só mais tarde.
3. **Funciona no plano dela?** `request.footprint()` precisa de Premium ou Ultimate. Velas de segundos também não existem em todos os planos.
4. **É aberto?** Código fechado e pago não se consegue verificar. Dizer isso.
5. Já existe no NQ Hub? `bigtrades` (bolas de volume fora do normal, absorção, escada de compras e vendas por preço, perfil da sessão), `ordens_nq` (stops, varridelas, absorção, VWAP), `vp_amd` (AMD, IDM, BOS e volume profile), `ob_htf` (OB de 1H e 4H), `gamma_nq` (gamma), `painel_nq` (painel do dia), `premarket` (só o high e o low das 05:00 às 09:30), `ib_dia` (IB da abertura do dia, chop ou trend), `mapa_preco` (onde o preço passou mais tempo e a % de tocar em cada nível), `highs_lows` (highs e lows importantes de 4H e 1H por tirar), `cvd_varridelas` (CVD por velas de 1 segundo e marca de sem força ou com força nas varridelas desses highs e lows). Dois ou três no gráfico chegam.

Não copiar código de outros sem ver a licença. MIT dá, com o nome do autor. "Todos os direitos reservados" não dá.

## Criar ou mudar

Regras que evitaram problemas até aqui:

- Um sinal só se marca com a vela fechada (`barstate.isconfirmed`).
- Dados de outro timeframe: `request.security` com `[1]` e `lookahead_on`, ou o valor muda depois.
- Textos em português, por palavras e não por siglas. Cada etiqueta com `tooltip` a dizer o que é e o que se faz.
- Cores que funcionem em fundo claro e escuro: usar `chart.fg_color` e `chart.bg_color` para textos e quadros.
- Uma zona larga traçada com `plot()` esmaga o gráfico. Desenhá-la com `polyline` e deixar os valores em `display.data_window`.
- Apagar caixas e etiquetas antigas. O TradingView só deixa 500 de cada.
- O TradingView **não vai buscar dados à internet**. Valores de opções têm de ser colados num campo.
- Compra e venda sem footprint são estimativas. Escrever isso no código e na página.

## Verificar antes de entregar

```bash
bash scripts/preparar.sh /tmp/pine
node /tmp/pine/verifica.mjs ficheiro.pine
/tmp/pine/py/bin/python /tmp/pine/verifica.py ficheiro.pine
node /tmp/pine/simula.mjs ficheiro.pine 5
```

O primeiro instala as ferramentas numa pasta à parte. Os dois seguintes veem a escrita do código e o último corre-o com velas inventadas, ou com um CSV exportado do TradingView no fim do comando, e diz o que desenhou. O segundo demora mais de um minuto em ficheiros grandes, por isso só se corre nos que mudaram. `S1` e `S3` são avisos para confirmar, não erros. Os verificadores têm falhas dos dois lados: um aviso sobre `x.pop().delete()` resolve-se com `box.delete(x.pop())`.

Isto **não é o compilador do TradingView**. Se o conector do TradingView estiver ligado na conversa, a prova final faz-se lá, sem gravar nada:

- `run-pine-indicator` com o código, `CME_MINI:NQ1!`, `5m` e `return_bars` 2 compila e corre de uma vez, por isso não vale a pena gastar outra chamada a validar.
- Só devolve o que passa por `plot()`. Para confirmar linhas, bolas ou etiquetas, juntar no fim da cópia de teste uns `plot()` com o preço ou a contagem, nunca no ficheiro do site.
- As chamadas por dia são poucas (10, 20 ou 50, conforme o plano). Correr primeiro os verificadores daqui e só depois gastar uma.
- Gravar na conta (`create-pine-script`) só depois de a pessoa dizer que sim. Nunca atualizar um script que já lá estava sem o ler e perguntar.

Sem o conector, dizer sempre que não foi compilado lá, e que se aparecer uma linha vermelha basta mandar o print.

Já correram no TradingView sem erros: `bigtrades`, `gamma_nq` e `premarket` (25/12/2026), `ib_dia` e `mapa_preco` (01/01/2027) , `highs_lows` e `cvd_varridelas` (02/01/2027). Faltam `ob_htf`, `ordens_nq`, `painel_nq` e `vp_amd`.

## Quando chega um print de erro

Ler a linha e a mensagem, corrigir, procurar o mesmo erro no resto do código e entregar tudo outra vez. Os mais comuns:

| Mensagem | O que é |
|---|---|
| `Cannot call … with argument … series` | um valor que muda foi usado onde só cabe um fixo |
| `Undeclared identifier` | nome mal escrito ou criado dentro de um `if` |
| `Mismatched input` | espaços a mais ou a menos no início da linha |
| `loop takes too long` ou `Memory limits` | reduzir a quantidade de zonas ou de dias |
| `max_bars_back` | pôr `max_bars_back = 5000` no `indicator()` |
| não aparece nada | timeframe errado, valores por colar ou opção desligada |

## Entregar

No repositório: ficheiro em `docs/tv/`, secção com imagem e botão em `docs/indicadores.html`. Fora dele: o código completo num só bloco. Depois, três linhas: o que mostra, o que se faz com isso, o que não consegue saber.
