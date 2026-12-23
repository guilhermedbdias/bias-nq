---
name: nq-projeto
description: Mantém e publica o NQ Hub (site, dados automáticos, indicadores e skills). Vê se está tudo a atualizar, descobre porque é que uma coisa parou, cria páginas novas no mesmo estilo e testa antes de publicar. Usar sempre que a pessoa disser "o site não atualiza", "isto está velho", "não funciona", "mete isto no site", "faz uma página", "muda o menu", "publica", ou quando se for mexer em ficheiros do repositório bias-nq.
---

# Tratar do NQ Hub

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
| preço absurdo numa vela | `hub.limpa` já tira os erros do Yahoo. Ver a lista `limpas` no `hub.json` |
| heatmap ao vivo sem ligar | a Binance pode estar bloqueada nessa rede |

## Mudar ou criar uma página

1. `git pull --rebase` primeiro. Outra conversa pode estar a trabalhar no mesmo repositório. `robo.*` e `mesa.*` são dela: não mexer sem ser pedido.
2. Copiar a estrutura de uma página pequena, como `docs/lit.html`: `<body data-p="nome">`, um `main`, e no fim `app.js` e `sync.js`. O menu está em `MENU`, no topo do `docs/app.js`.
3. Usar só o que já existe em `docs/app.css`: secções com linha por cima, `.two`, `.half`, `dl`, `table`, `.btns`. As cores são `--ink`, `--mut`, `--bull`, `--bear`, `--gam`. O estilo é o de um jornal: sem caixas, sombras, gradientes, emojis ou frases de marketing.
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
