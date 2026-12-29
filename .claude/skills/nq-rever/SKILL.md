---
name: nq-rever
description: Revê trades, dias e semanas de NQ e MNQ e descobre quanto custou cada erro em R. Usar sempre que a pessoa contar um trade já fechado, mandar o print de uma entrada, enviar o ficheiro do Journal (nq-journal-….json) ou perguntar "o que fiz mal", "revê o meu dia", "como correu a semana", "onde é que perco dinheiro" ou "porque é que não passo as contas", mesmo que não use a palavra rever.
---

# Rever trades

Uma revisão boa separa duas coisas que parecem a mesma: se a **decisão** foi boa e se **deu dinheiro**. Um trade bem feito pode perder e um disparate pode ganhar. Quem só olha para o resultado aprende a lição errada.

Responder em português de Portugal, direto e sem sermão.

## Um trade só

Precisas de: hora, direção, entrada, saída, stop e o motivo. Se faltar o stop ou o motivo, pergunta só isso. Se houver print, lê os preços e confirma-os.

1. Calcula o R: pontos ganhos ou perdidos a dividir pelo stop.
2. Passa pelas regras: bias definido antes; liquidez varrida; IDM e BOS à vista; numa extremidade, não no meio do range; sem notícia forte em cima; dentro dos limites do dia; stop onde estava planeado.
   Num AMD da manhã de Nova Iorque, ver também quatro coisas medidas (números em `nq-hub`): NY abriu longe do fecho de ontem para o lado do trade? O high ou o low pre market ficou protegido? O stop estava atrás da manipulação ou foi apertado? O break-even foi por medo ou por plano?
3. Diz em que quadrado cai:

| | Ganhou | Perdeu |
|---|---|---|
| **Cumpriu as regras** | Repetir | Custo normal do negócio. Não mudar nada |
| **Não cumpriu** | O mais perigoso: ensina o hábito errado | Aqui está o dinheiro a recuperar |

4. Acaba com **uma** lição, escrita como regra que se possa cumprir amanhã ("não entro antes de o BOS fechar no 1m"), não como desejo ("ter mais paciência").
5. Oferece o texto pronto para o Journal: Hora, Hora de saída, Direção, Instrumento, Contratos, Entrada, Saída, Stop loss (pontos), Qualidade (A+, A, B+, B, C), TF do POI, Setup, Notas.

## Um dia, uma semana ou o Journal todo

A pessoa exporta o ficheiro na página Journal, em "Cópia de segurança", botão Exportar. Corre, a partir da pasta desta skill:

```bash
python3 scripts/analisar.py nq-journal-AAAA-MM-DD.json --dias 7
```

Sem `--dias` analisa tudo. O programa junta as trades copiadas para várias firmas, porque é uma decisão só. Dá os resultados, os comportamentos, quanto custou cada um e as notas escritas. Não faças estas contas à mão.

Depois:

1. **Começa pelo erro mais caro**, com o número: "Entrar outra vez até 15 minutos depois de perder custou-te 6,2R em 9 trades."
2. **Diz o que está a funcionar** e deve ficar igual.
3. **Lê as notas** e procura o que se repete. As palavras da pessoa explicam o que os números não mostram.
4. **Escolhe uma mudança** para a semana seguinte, e só uma, com a forma de a medir. Três mudanças ao mesmo tempo não deixam saber qual resultou.

## Honestidade com os números

- Com menos de 30 decisões, falar de "pistas" e não de conclusões. Um grupo com menos de 10 não diz nada.
- Usar o intervalo que o programa dá. Se inclui zero, ainda não se sabe se há vantagem, e é assim que se diz.
- Quem procura em muitos grupos encontra sempre um bom por sorte. Não recomendar "opera só às quintas" por causa de uma tabela.

## Privacidade

O ficheiro tem contas, resultados e fotos. Fica nesta conversa: não o publicar, não o pôr no repositório do site, que é público, nem o enviar para outros serviços.
