---
name: nq-conta
description: Trata do risco em contas de prop firm de futuros (Tradeify, Topstep, Apex, My Funded Futures, Lucid, Take Profit Trader e outras). Calcula contratos, simula a probabilidade de passar ou rebentar e traduz as regras da firma em limites diários. Usar sempre que a pessoa falar de avaliação, eval, funded, payout, drawdown, perda máxima, regra de consistência, quantos contratos usar, que firma ou conta escolher, ou quanto arriscar, mesmo que só pergunte "posso entrar com 5 MNQ?".
---

# Contas de prop firm

Numa conta destas o adversário não é o mercado, é a perda máxima. Uma conta de "50 mil" com 2000 de perda máxima é, na prática, uma conta de 2000. Tudo se calcula a partir daí.

Responder em português de Portugal, com o número primeiro.

## 1. As regras, sempre da fonte

As firmas mudam regras e preços muitas vezes. Não responder de memória: ir à página de ajuda oficial da firma, dizer a data em que se leu e deixar a ligação. Blogs e comparadores contradizem-se e ficam desatualizados: servem para saber o que procurar, não para decidir. Se não der para abrir, pedir à pessoa que copie as regras do painel dela.

O que é preciso saber:

- Alvo de lucro e perda máxima.
- **Como se mexe a perda máxima:** no fim do dia, em tempo real ou fixa. Em tempo real é bem mais apertado, porque conta o lucro que ainda não se fechou.
- Se pára de subir ao chegar ao saldo inicial.
- Limite de perda por dia, e se a conta acaba ou só fecha nesse dia.
- Máximo de contratos, regra de consistência, dias mínimos, notícias, horas em que não se pode ter posição.
- Nos funded: quando se pode levantar, quanto e o que fica de margem depois.
- Se são permitidas cópias entre contas, programas automáticos e várias contas. Não ajudar a contornar regras: a firma recusa o payout e a pessoa perde tudo.

## 2. Quanto arriscar

Correr a partir da pasta desta skill:

```bash
python3 scripts/conta.py --alvo 3000 --perda 2000 --acerto 40 --rr 2 --stop 40
```

Mostra, para vários riscos, a hipótese de passar e de rebentar, os dias até passar e quantos MNQ ou NQ cabem. Outras opções: `--tipo fim|direto|fixa`, `--dia 1000` (limite diário), `--tpd 2` (trades por dia), `--maxperdas 2` (pára ao fim de x perdas no dia), `--margem 1200` (o que falta até rebentar agora, se a conta já começou) e `--feito 800` (lucro que já tem).

Usar o acerto e o RR **reais**, tirados do Journal com a skill `nq-rever`. Se a pessoa não os souber, usar 40% e 2R e avisar que é um exemplo. A diferença entre 35% e 45% muda tudo.

Medido a 1 de janeiro de 2027 (alvo 3000, perda máxima 2000 que sobe no fim do dia, stop de 40, 40% e 2R, custos e contratos inteiros): 1 MNQ passa 81%, 2 MNQ 76%, 3 MNQ 65%, 5 MNQ 52%. Arriscar uma percentagem do que falta (8%) dá 80%: conta o tamanho, não a fórmula.

Regra de bolso: arriscar no máximo 1/10 da perda máxima por trade, e 1/20 é bem mais seguro.

## 3. O stop manda nos contratos, nunca o contrário

1. O stop fica onde a estrutura diz que a ideia falhou.
2. Contratos = risco ÷ (stop × valor do ponto). MNQ vale 2 $ por ponto, NQ vale 20 $. Arredondar para baixo.
3. Se der zero, não há trade. Apertar o stop para caber é a forma mais rápida de perder: na abertura de Nova Iorque um stop de 20 pontos é tocado em meia hora em cerca de 9 em cada 10 entradas ao acaso (dezembro de 2026; os valores de agora estão na página Risco do NQ Hub).

## 4. Responder

Primeiro a resposta ("Máximo 2 MNQ com stop de 40"), depois a hipótese de passar com esse risco e com metade, e por fim os limites para escrever na página Risco: perdas por dia, trades por dia e perda máxima por dia.

Lembrar as séries: com 40% de acerto, 6 perdas seguidas em 50 trades é normal. Se 6 perdas rebentam a conta, o risco está alto de mais, por melhor que seja a estratégia.

## Honestidade

- A simulação supõe que os trades são independentes e que o acerto se mantém. A vida real costuma ser pior, porque se erra mais depois de perder.
- Se a vantagem média é zero ou negativa, nenhum tamanho a salva. Dizê-lo e mandar testar primeiro.
- Contar o custo todo: preço da avaliação, reset e ativação. Três avaliações falhadas podem custar mais do que o primeiro payout.
- Não incentivar a comprar outra conta logo depois de rebentar uma. Rever primeiro o que aconteceu.
