---
name: nq-projeto
description: Mantém e publica o NQ Hub (site, dados automáticos, indicadores e skills). Vê se está tudo a atualizar, descobre porque é que uma coisa parou, cria páginas novas no mesmo estilo e testa antes de publicar. Usar sempre que a pessoa disser "o site não atualiza", "isto está velho", "não funciona", "mete isto no site", "faz uma página", "muda o menu", "publica", ou quando se for mexer em ficheiros do repositório bias-nq.
---

# Tratar do NQ Hub, agora Strikeboard

- O site chama-se **Strikeboard** desde 31 de dezembro de 2026. É também uma aplicação: `docs/app.webmanifest` (abre na Ao vivo), `docs/sw.js` e o botão de instalar no `app.js`.
- O `sw.js` pede sempre à rede e só usa o que guardou se ela falhar ou demorar mais de 4 segundos. As pastas `fonts` e `lib` ficam guardadas para sempre: um ficheiro novo aí tem de ter um nome novo.
- Os ícones `icone*.png` são feitos a partir do `icone.svg`. No iPhone o ícone e o nome ficam como estavam no dia da instalação. A aplicação instalada guarda trades e planos à parte do Safari: é preciso a sincronização.

A pessoa não programa. Fazer, testar, publicar e dizer numa frase o que mudou. Não dar comandos para ela correr.

## Está tudo a funcionar?

```bash
python3 scripts/saude.py
```

Diz a idade de cada ficheiro de dados, os avisos, se os indicadores têm botão e se as páginas estão todas na mesma versão. Funciona dentro e fora do repositório.

| Sintoma | Causa mais comum |
|---|---|
| dados velhos durante a sessão | ver as últimas execuções de "Atualizar o hub" (`gh run list`). O GitHub às vezes atrasa o arranque |
| gamma igual ao de ontem | os contratos em aberto só mudam uma vez por dia, de manhã. Não é avaria |
| indicador de gamma parado | o TradingView não vai buscar valores. É preciso colar os novos |
| página antiga no telemóvel | falta subir o `?v=` |
| preço do site parado há mais de 15 minutos | ver `px_t` e `real` no `hub.json`; se `real` estiver vazio, o contrato da Hyperliquid falhou ou deixou de andar com o NQ (`direto.py`) |
| preço absurdo numa vela | `hub.limpa` já tira os erros do Yahoo. Ver a lista `limpas` no `hub.json` |

## Mudar ou criar uma página

1. `git pull --rebase` primeiro. Outra conversa pode estar a trabalhar no mesmo repositório. `robo.*` e `mesa.*` são dela: não mexer sem ser pedido.
2. Copiar a estrutura de uma página pequena, como `docs/zonas.html`: `<body data-p="nome">`, um `main`, e no fim `app.js` e `sync.js`. O menu está em `MENU`, no topo do `docs/app.js`.
3. O estilo é o de um terminal de opções, pedido a 31 de dezembro de 2026 com imagens: fundo quase preto, painéis com linha fina, letra Manrope, azul para o que sobe ou trava, cinzento e branco para o resto, amarelo só para o maior de todos. Escuro para toda a gente; o claro só com o botão do cabeçalho (`html[data-t=claro]`). Usar o que já existe em `docs/app.css`: `section` (painel), `.two`, `.half`, `.sts` (números em fila), `.btns.seg` (escolhas), `.lad` (escada), `dl`, `table`. Cores: `--ink`, `--mut`, `--bull`, `--bear`, `--gam`, `--neg`, `--amb`, `--zona`. Sem sombras, gradientes, emojis ou frases de marketing. Uma página nova entra num dos grupos do `MENU`.
4. Textos em português de Portugal, frases curtas, com "o que é" e "o que fazes".
5. Dados que venham de fora entram sempre com `esc()`.
6. Subir o `?v=` em todos os `docs/*.html` e `docs/*.js`.

## Testar e publicar

- `python3 testes.py` e `python3 testes_nq.py`.
- Abrir no browser a 1280 e a 390 de largura, claro e escuro. Nenhum erro na consola e nada a sair para o lado.
- Olhar para a imagem da página. Um teste que passa não garante que se lê bem.
- Indicadores: verificar com a skill `nq-indicador`.
- Depois do push, confirmar que "pages build and deployment" acabou bem. Só então dizer que está no ar.

## Privacidade

O repositório é público. Nunca lá pôr nome, email, saldos, números de conta, trades ou prints. O Journal e o Plano ficam no aparelho da pessoa. Chaves e senhas nunca entram no código.

## Datas do ano

`agenda_ano.json` tem as datas oficiais de CPI, emprego, PPI, PCE e Fed de 2027. O hub junta-as sozinho e, na semana da notícia, o calendário da semana manda: se ela mudou de dia, a data velha sai. Em dezembro, pôr as de 2028 (bls.gov, bea.gov e federalreserve.gov). O PCE só está confirmado até junho: o resto entra pelo calendário da semana.
