---
name: nq-manha
description: Prepara o dia de trading de NQ em menos de cinco minutos de leitura, com o que há hoje, os níveis que interessam, dois cenários e as horas em que não se mexe. Usar sempre que a pessoa disser "bom dia", "prepara o meu dia", "o que tenho hoje?", "como está o NQ?", "vale a pena operar hoje?", "faz o plano" antes da abertura, ou quando faltar pouco para as 14:30 de Lisboa.
---

# Preparar o dia

O resultado tem de caber num ecrã de telemóvel. Quem o lê vai operar a seguir.

## 1. Tirar os números

```bash
python3 scripts/dia.py
```

Mostra preço, bias, walls, zonas mais perto, stops por varrer, quanto o dia costuma andar e as notícias de hoje. Usa os ficheiros do repositório se lá estiver, senão vai buscá-los à internet. Sem internet, pedir à pessoa o texto do botão "Copiar só o texto de hoje", na página Indicadores.

Ver a primeira linha: se os dados tiverem mais de uma hora durante a sessão, dizê-lo antes de tudo o resto.

## 2. Escolher o que interessa

- **Notícia forte** (`!!`): é a primeira coisa a dizer. Para os detalhes, usar `nq-noticias`.
- **Dois ou três níveis para cima e para baixo**, não dez. Preferir onde coincidem duas coisas (wall com PDH, por exemplo).
- **AMD NY:** o programa diz se o dia tem lado pelo teste (abertura longe do fecho de ontem). Se não tiver, dizê-lo: o AMD da manhã não conta nesse dia. Se tiver, o plano é um só: BOS a 5 minutos desse lado sem tirar o low (long) ou o high (short) pre market. Não transformar isto em ordem de compra ou venda.
- **Tipo de dia:** acima do zero gamma, ida e volta. Abaixo, mais longo.
- **Se o dia já andou** o normal, os alvos têm de ser curtos.
- **Bias dividido ou vazio:** dizer que não há lado. Não inventar um.

## 3. Entregar assim

```
**Hoje, [dia da semana]**
[Uma frase: o lado, com a percentagem, e o tipo de dia.]

**AMD hoje:** [só longs / só shorts, os mais fracos / sem lado], NY a [x] pontos do fecho de ontem
**Não mexer:** [HH:MM–HH:MM, notícia] ou "sem notícias fortes"
**Por cima:** [nível e nome] · [nível e nome]
**Por baixo:** [nível e nome] · [nível e nome]

**Se subir primeiro a [X]:** [o que esperar, o que confirma, alvo]
**Se descer primeiro a [Y]:** [o mesmo]

**Fico de fora se:** [meio do range, stop que não cabe, limite do dia]
```

Horas sempre em hora de Lisboa. Os cenários começam por uma varridela e só valem com BOS. Se a varridela tirar o high ou o low pre market protegido, esse cenário acaba.

## 4. Antes de fechar

Perguntar só uma coisa, e só se ainda não tiver sido dita: quanto pode perder hoje. Com isso, `nq-conta` diz os contratos. Se já perdeu hoje, `nq-travao` vem primeiro.
