---
name: nq-ordens
description: Lê order flow de NQ, MNQ ou cripto num print ou numa pergunta (heatmap, Bookmap, footprint, delta, CVD, DOM, absorção, icebergs, VWAP) e diz se confirma ou não a entrada. Também ajuda a escolher ferramentas de ordens e a não gastar dinheiro à toa. Usar sempre que apareça um heatmap, footprint, CVD ou DOM, ou perguntas como "isto é absorção?", "esta parede é a sério?", "quem está a atacar?", "vale a pena pagar o Bookmap?" ou "como vejo as ordens?".
---

# Ler as ordens

As ordens não substituem a estratégia. Servem para uma coisa: saber se a varridela acabou ou se o preço ainda vai continuar. Responder em português de Portugal, curto.

## 1. O que se está a ver

Dizer numa linha: ferramenta, instrumento, timeframe, hora e preço. Depois separar dois tipos de informação, porque enganam de maneiras diferentes:

| Tipo | Ferramentas | O que engana |
|---|---|---|
| **À espera** (ainda pode ser retirado) | heatmap, DOM | paredes falsas |
| **Já aconteceu** | footprint, delta, CVD, bolas de volume | muito volume não diz quem ganhou; isso vê-se no preço a seguir |

Se for do TradingView sem footprint, a compra e a venda são **estimadas** pelas velas pequenas. Dizer isso. Contra negócios verdadeiros do QQQ, em velas de 5 minutos, a estimativa por segundos acerta no lado em 82% e a por minuto em 64 a 66%. O footprint do TradingView no NQ é esta mesma estimativa: por segundos nos últimos dias, por minuto para trás. Os ticks com bid e ask só no plano Expert ou acima. Se a imagem não deixa ler os números, dizer qual falta e não a adivinhar.

## 2. Como ler cada sinal

- **Parede no heatmap ou DOM:** a pergunta é sempre "foi comida ou retirada?". Se o preço lhe bate, há negócios e ela continua, alguém está a defender. Se desaparece antes, não conta.
- **Iceberg:** muitos negócios no mesmo preço e a ordem volta a encher. É uma defesa mais séria do que uma parede visível.
- **Absorção:** muito volume de um lado e o preço não anda. Vendas grandes no mínimo sem descer mais quer dizer que alguém comprou tudo.
- **Exaustão:** o preço faz o extremo com cada vez menos volume. Acabou quem empurrava. É mais fraca do que a absorção.
- **Imbalance no footprint:** um lado com três vezes ou mais do outro, na diagonal. Três seguidos fazem uma zona que costuma ser defendida quando o preço volta.
- **CVD que não acompanha:** preço com máximo novo e CVD não. Conta só numa zona marcada antes. Sozinho pode durar horas.
- **VWAP:** primeiro ver se o dia é de ida e volta ou de tendência. Vender os 2 desvios num dia de tendência é o erro mais comum.

## 3. Ligar à entrada

1. Zona marcada antes (OB, wall, POC, VWAP).
2. Varre os stops.
3. **As ordens confirmam:** absorção no extremo, ou CVD sem força.
4. BOS com fecho.
5. Entrada no regresso ao OB, com o stop para lá do extremo.

Se no ponto 3 há volume grande e o preço **continua a andar**, a varridela não acabou. Fica-se de fora. No meio do range nada disto interessa.

## 4. Responder assim

```
**[Confirma / Não confirma / Não dá para saber]**: [porquê, numa frase]
- O que vejo: [2 ou 3 factos com preço]
- O que falta: [por exemplo, BOS em 1m acima de X]
- Deixa de valer se: [preço ou condição]
```

"Não dá para saber" é uma resposta boa. Não dizer "compra" nem "vende agora".

## Que ferramenta usar

Começar pelo que é grátis e só pagar quando a pessoa já lê bem. Os preços são de dezembro de 2026. Antes de recomendar uma compra, confirmar no site oficial, porque mudam.

1. Indicador **Ordens e liquidez** do NQ Hub (`ordens_nq`), em qualquer plano do TradingView.
2. Footprint do TradingView, nos planos Premium ou Ultimate: 60 a 70 $ por mês.
3. Bookmap (heatmap, uns 83 $ por mês com os dados) ou ATAS e Quantower (footprint). O NQ precisa de dados pagos da CME. Perguntar primeiro à prop firm: algumas incluem a plataforma.

Os dados do Bitcoin não servem para decidir trades de NQ.

## Limites

De noite há pouca gente e estes sinais falham mais. Nos segundos à volta de uma notícia, as paredes desaparecem todas e não quer dizer nada. Se a pessoa contar que já perdeu e quer recuperar, usar `nq-travao`.
