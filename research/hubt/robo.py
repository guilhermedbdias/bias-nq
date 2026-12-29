"""Robô de simulação das 4 regras do "Grok Bot" em AVAX, LINK e SUI. Grava docs/data/robo.json.

Nunca envia ordens nem usa chaves de corretora: lê as velas de 1 minuto que a Binance publica todos os dias
e faz as contas como se tivesse negociado. Regras de entrada (as do post):
  1. a vela fecha acima do máximo (ou abaixo do mínimo) dos 15 minutos anteriores;
  2. o volume é pelo menos 2,5 vezes a média dos 30 minutos anteriores;
  3. o BTC não está a ir contra (mais de 0,05% em 5 minutos);
  4. stop a 1,5% da entrada.
O post não diz como sai. Aqui sai no alvo de 3%, no stop ou ao fim de 24 horas. Só usa o que se sabia em cada minuto.
Corre três contas ao mesmo tempo (ver CONTAS). O robo_exame.py diz se alguma merece dinheiro.
O funding só entra no exame: a Binance publica-o no fim de cada mês."""
import io, json, os, urllib.error, urllib.request, zipfile
import numpy as np
import pandas as pd

URL = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision/data/futures/um/daily/klines/{s}USDT/1m/{s}USDT-1m-{d}.zip"
OUT = "docs/data/robo.json"
MOEDAS = ("AVAX", "LINK", "SUI")
DESDE = "2026-12-10T10:58"       # a mesma hora em que começa o vídeo (UTC)
CAPITAL = 42.18
STOP = 0.015
CUSTO = 0.0005                   # por lado: 0,04% de comissão (a do vídeo) + 0,01% de deslize
SAIDA = {"alvo": 0.03, "segue": None, "max": 1440}
MINIMO = 5                       # valor mínimo de uma ordem na Binance, em dólares
RISCO = 0.005 / STOP             # cada stop custa 0,5% da conta
CONTAS = {"video": {"nome": "Regras do post, tudo a 20x", "alav": 20, "dia": None, "sinais": {}, "saida": SAIDA},
          "risco": {"nome": "Regras do post, 0,5% por operação", "alav": RISCO, "dia": 0.02, "sinais": {}, "saida": SAIDA},      # pára com −2% no dia
          # a ideia com melhor t em 2024-25 no robo_exame.py: sem o filtro do BTC, alvo de 6% e até 3 dias
          "candidata": {"nome": "Candidata, 0,5% por operação", "alav": RISCO, "dia": 0.02, "sinais": {"btc": False}, "saida": {"alvo": 0.06, "segue": None, "max": 4320}}}


# ------------------------------------------------------------------ dados e sinais
def ler_zip(b):
    z = zipfile.ZipFile(io.BytesIO(b))
    x = z.read(z.namelist()[0])
    d = pd.read_csv(io.BytesIO(x), header=0 if x[:9] == b"open_time" else None, usecols=range(6))
    d.columns = list("tohlcv")
    return d.set_index("t").astype(float)


def dia(d):
    """Velas de um dia para as três moedas e o BTC; None se a Binance ainda não publicou o dia."""
    r = {}
    for s in MOEDAS + ("BTC",):
        try:
            r[s] = ler_zip(urllib.request.urlopen(URL.format(s=s, d=d), timeout=60).read())
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None
            raise
    return r


def sinais(D, janela=15, mult=2.5, btc=True, inverte=False):
    """Devolve (minutos desde 1970, {moeda: velas e sinal}). O sinal de uma vela só usa essa vela e as anteriores.
    Sem argumentos são as regras do post; os argumentos servem para o robo_exame.py testar outras ideias."""
    ix = D["BTC"].index
    for s in MOEDAS:
        ix = ix.intersection(D[s].index)
    ix = ix.sort_values()
    b = D["BTC"].c.reindex(ix)
    rb = (b / b.shift(max(5, janela // 3)) - 1).values
    X = {}
    for s in MOEDAS:
        k = D[s].reindex(ix)
        vol = (k.v / k.v.shift(1).rolling(30).mean()).fillna(0).values
        cima = (k.c > k.h.shift(1).rolling(janela).max()).values & (vol >= mult) & ((rb >= -0.0005) | (not btc))
        baixo = (k.c < k.l.shift(1).rolling(janela).min()).values & (vol >= mult) & ((rb <= 0.0005) | (not btc))
        X[s] = {"o": k.o.values, "h": k.h.values, "l": k.l.values, "c": k.c.values, "vol": vol, "sinal": (cima.astype(int) - baixo.astype(int)) * (-1 if inverte else 1)}
    return np.asarray(ix) // 60000, X


# ------------------------------------------------------------------ motor
def nova(cap=CAPITAL):
    return {"cap": cap, "pos": None, "prox": None, "dia": None, "cap_dia": cap, "n": 0, "ganhas": 0, "r": 0.0, "custos": 0.0, "pior": 0.0, "topo": cap}


def corre(T, X, c, cfg, saida=SAIDA, custo=CUSTO, fim=None):
    """Avança a conta `c` minuto a minuto e devolve as operações fechadas. Pode parar e continuar noutro dia: tudo o que precisa está em `c`."""
    n = len(T) if fim is None else fim
    i = 0 if c["prox"] is None else int(np.searchsorted(T, c["prox"]))
    ha = np.flatnonzero(np.any([X[s]["sinal"] != 0 for s in MOEDAS], axis=0))
    feitas = []
    while i < n:
        p = c["pos"]
        if p is None:
            k = np.searchsorted(ha, i)
            if c["cap"] * cfg["alav"] < MINIMO or k >= len(ha) or ha[k] >= n:
                i = n
                break
            i = int(ha[k])
            if i + 1 >= n:           # falta a vela seguinte, onde se entra: fica para a próxima corrida
                break
            d = int(T[i + 1] // 1440)
            if d != c["dia"]:
                c["dia"], c["cap_dia"] = d, c["cap"]
            if cfg["dia"] and c["cap"] <= c["cap_dia"] * (1 - cfg["dia"]):
                i += 1
                continue
            s = max((m for m in MOEDAS if X[m]["sinal"][i]), key=lambda m: X[m]["vol"][i])
            g, e = int(X[s]["sinal"][i]), float(X[s]["o"][i + 1])
            c["pos"] = {"m": s, "lado": g, "t": int(T[i + 1]), "ent": e, "stop": e * (1 - g * STOP), "topo": e, "val": c["cap"] * cfg["alav"], "vol": round(float(X[s]["vol"][i]), 1)}
            i += 1
            continue
        x, g = X[p["m"]], p["lado"]
        o, h, l, f = (float(x[k][i]) for k in "ohlc")
        alvo = p["ent"] * (1 + g * saida["alvo"]) if saida["alvo"] else None
        fora = None
        if (l <= p["stop"]) if g > 0 else (h >= p["stop"]):          # na dúvida dentro da mesma vela, conta o stop
            fora, pq = (min(o, p["stop"]) if g > 0 else max(o, p["stop"])), "stop"
        elif alvo and ((h >= alvo) if g > 0 else (l <= alvo)):
            fora, pq = alvo, "alvo"
        elif T[i] - p["t"] + 1 >= saida["max"]:
            fora, pq = f, "tempo"
        elif saida["segue"]:
            p["topo"] = max(p["topo"], h) if g > 0 else min(p["topo"], l)
            t = p["topo"] * (1 - g * saida["segue"])
            p["stop"] = max(p["stop"], t) if g > 0 else min(p["stop"], t)
        if fora is not None:
            bruto = g * (fora / p["ent"] - 1)
            cst = p["val"] * custo * (1 + fora / p["ent"])
            lucro = max(p["val"] * bruto - cst, -c["cap"])
            c["cap"] += lucro
            c["n"] += 1
            c["ganhas"] += lucro > 0
            c["r"] += (bruto - custo * (1 + fora / p["ent"])) / STOP      # resultado em múltiplos do que se arriscou
            c["custos"] += cst
            c["topo"] = max(c["topo"], c["cap"])
            c["pior"] = min(c["pior"], c["cap"] / c["topo"] - 1)
            feitas.append({"t": p["t"], "t2": int(T[i]), "m": p["m"], "lado": g, "ent": p["ent"], "sai": fora, "pq": pq, "vol": p["vol"], "bruto": bruto, "lucro": lucro, "cap": c["cap"]})
            c["pos"] = None
        i += 1
    c["prox"] = int(T[i]) if i < len(T) else int(T[-1]) + 1
    return feitas


# ------------------------------------------------------------------ corrida diária
def main():
    ini = int(pd.Timestamp(DESDE).timestamp() // 60)
    if os.path.exists(OUT):
        E = json.load(open(OUT))
    else:
        E = {"desde": ini, "ate": None, "contas": {k: {"nome": v["nome"], "estado": dict(nova(), prox=ini), "dias": [], "ops": []} for k, v in CONTAS.items()}}
    d = pd.Timestamp((E["ate"] or ini) * 60, unit="s").normalize() + pd.Timedelta(days=1 if E["ate"] else 0)
    antes, novos = dia((d - pd.Timedelta(days=1)).date()), 0
    if antes is None:
        raise SystemExit("falta o dia anterior na Binance")
    while d < pd.Timestamp.now("UTC").tz_localize(None).normalize():
        hoje = dia(d.date())
        if hoje is None:
            break
        D = {s: pd.concat([antes[s], hoje[s]]) for s in hoje}
        for k, c in E["contas"].items():
            T, X = sinais(D, **CONTAS[k]["sinais"])
            c["ops"] = (c["ops"] + corre(T, X, c["estado"], CONTAS[k], CONTAS[k]["saida"]))[-100:]
            c["dias"].append([str(d.date()), round(c["estado"]["cap"], 2)])
        E["ate"] = int(T[-1])
        antes, d, novos = hoje, d + pd.Timedelta(days=1), novos + 1
    if novos:
        txt = json.dumps(E, ensure_ascii=False, separators=(",", ":"))
        with open(OUT, "w") as fh:
            fh.write(txt)
    for c in E["contas"].values():
        e = c["estado"]
        print(f'{c["nome"]}: {e["cap"]:.2f} dólares, {e["n"]} operações, {e["ganhas"]} ganhas' + (f', aberta em {e["pos"]["m"]}' if e["pos"] else ""))
    print(f"{novos} dias novos")


if __name__ == "__main__":
    main()
