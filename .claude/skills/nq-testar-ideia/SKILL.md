---
name: nq-testar-ideia
description: Testa a sério uma ideia, setup ou indicador de trading antes de lhe pôr dinheiro, comparando com o acaso e dizendo se aguenta, se só promete ou se não presta. Usar sempre que a pessoa perguntar "isto funciona?", "vale a pena usar X?", "esta estratégia é boa?", mostrar um vídeo ou um indicador com resultados fantásticos, mandar uma lista de trades ou um CSV do Strategy Tester do TradingView, ou quiser criar um setup novo.
---

# Testar uma ideia

Quase todas as ideias parecem boas num gráfico escolhido a dedo. O trabalho aqui é tentar **deitar a ideia abaixo**. Se ela aguentar, vale dinheiro. Se cair, poupou-se uma conta. As duas respostas são boas notícias.

Responder em português de Portugal, com a conclusão primeiro.

## 1. Escrever a regra sem margem para dúvidas

Uma ideia só se testa quando duas pessoas a marcariam igual. Fechar com a pessoa: em que horas; o que tem de acontecer; onde entra; onde fica o stop; onde sai; quando já não vale. Preencher o que falta com a escolha mais simples e dizer qual foi.

Se a regra depende de "vê-se logo", ainda não é uma regra. Dizê-lo e propor uma versão que se possa medir.

## 2. Arranjar os dados

- Resultados que a pessoa já tem: CSV do Strategy Tester (Lista de trades, exportar) ou uma lista com uma coluna `r`.
- Sem resultados: é preciso simular vela a vela. No repositório do NQ Hub já há dados e funções (ver a skill `nq-hub`). Sem acesso a dados, dar o código Pine como `strategy` para a pessoa correr no TradingView e trazer o CSV.

Erros que inventam lucros, e que têm de ser verificados:

- Usar informação que só se soube depois: máximos do dia, uma vela por fechar, um pivô que só se confirma três velas mais tarde.
- Stop e alvo na mesma vela: contar sempre como perda.
- Esquecer comissões e derrapagem.
- O salto do contrato no rollover, que cria movimentos que não existiram.

## 3. Comparar com o acaso

É o passo que quase toda a gente salta. "Virou em 65% das vezes" não diz nada sem saber quantas vezes vira num nível qualquer **à mesma distância e à mesma hora**. Fazer um grupo de controlo: as mesmas regras de saída, com entradas ao acaso ou o nível deslocado. A vantagem é a diferença entre os dois.

## 4. Fazer as contas

A partir da pasta desta skill:

```bash
python3 scripts/avaliar.py trades.csv --custo 4.5
python3 scripts/avaliar.py trades.csv --controlo acaso.csv
```

Aceita o CSV do TradingView ou um ficheiro com a coluna `r` (e `data`, se houver). Dá a média com intervalo, as duas metades do período em separado, quanto sobra sem as 3 melhores trades, a pior série de perdas e um veredicto. `--custo` é por trade, na unidade do ficheiro ($ ou R).

Os critérios do veredicto, decididos antes de ver os resultados para não os ajustar depois:

- **Aguenta-se:** pelo menos 100 trades, intervalo todo acima de zero, positivo nas duas metades e ainda positivo sem as 3 melhores.
- **Promete:** ganha, com menos de 20% de hipótese de ser só sorte, mas falha algum dos critérios. Serve para continuar a registar, com o risco mínimo ou em simulação.
- **Não mostra vantagem:** não ganha em média, ganha tão pouco que pode ser sorte, ou perde para o controlo.

## 5. Responder

```
**[Aguenta-se / Promete / Não mostra vantagem].** [Uma frase com o número principal.]

- Testei: [regra], [período], [n] trades
- Resultado: [média em R], entre [a] e [b]. Ao acaso: [controlo]
- Ponto fraco: [o que mais me preocupa]
- Próximo passo: [um só]
```

Mesmo assim, cerca de uma em cada 25 ideias sem vantagem nenhuma passa neste teste por sorte (medido com 120 listas inventadas). Contar quantas versões se experimentaram. Quem testa vinte variações encontra uma boa por sorte, e a melhor de vinte precisa de prova nova em dados que ainda não viu.

## O que já foi testado no NQ

Não repetir sem uma razão nova: OB de 1H e 4H iguais ao acaso; SMT com o ES numa varridela, 44% contra 46%; SOX, ES, VIX, dólar, juros e BTC não antecipam a meia hora seguinte; as 5 zonas de gamma mais fortes viraram em 68% de 28 toques contra 45%, promete mas são poucos dias; IB de 60 minutos, o de Nova Iorque e o da abertura do dia: dizem se está em chop, mas partir um lado não dá vantagem para entrar, e as ordens da primeira hora acertam no lado em 54% (tabela na `nq-hub`); tempo por preço (`mapa_preco`): o preço onde passou mais tempo não puxa (49,7%), e os limites (42%) e os topos e fundos por passar (43%) viram tanto como um nível ao acaso (44%). O que acerta é a hipótese de tocar num nível, pela distância, hora e velocidade. CVD nas varridelas de highs e lows importantes de 1H e 4H (2/1/2027, negócios verdadeiros do contrato do QQQ na Binance, 195 sessões, velas de 5 minutos, alvo 2R, com custos): o CVD como gatilho perde, −0,17R em 139; como filtro promete, sem força +0,11R em 162 contra −0,10R em 193 com força, 17% de hipótese de ser sorte; com BOS do preço e CVD sem força, −0,21R em 49. No NQ, com o CVD estimado por velas de 1 minuto, deu ao contrário, mas são só 67 casos.
