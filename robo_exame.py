"""Exame das ideias do robô (a "Casino Checklist"). Grava docs/data/robo_exame.json.

Testa as regras do post e variações delas em velas de 1 minuto desde 2024. Aprende em 2024-25, salta 3 dias e
confirma em 2026. Todas as ideias ficam registadas, boas e más: quanto mais se testam, mais alta tem de ser a fasquia."""
import itertools, json, multiprocessing, os, urllib.request
from concurrent.futures import ProcessPoolExecutor
from datetime import date
import numpy as np
import pandas as pd
import robo

URL = "https://s3-ap-northeast-1.amazonaws.com/data.binance.vision/data/futures/um/monthly/klines/{s}USDT/1m/{f}"
OUT = "docs/data/robo_exame.json"
CORTE = int(pd.Timestamp("2026-01-01").timestamp() // 60)
FOLGA = 3 * 1440                 # tanto como a operação mais longa
SAIDAS = {"alvo 3%, 24h": robo.SAIDA, "alvo 6%, 3 dias": {"alvo": .06, "segue": None, "max": 4320},
          "só tempo, 2h": {"alvo": None, "segue": None, "max": 120}, "stop que segue, 24h": {"alvo": None, "segue": .015, "max": 1440}}
IDEIAS = list(itertools.product((15, 60, 240, 1440), (1, 2.5, 5), (True, False), (False, True)))
D = {}


def carrega(s):
    os.makedirs("cache", exist_ok=True)
    r = []
    for m in pd.period_range("2024-01", pd.Period(date.today(), "M") - 1, freq="M"):
        f = f"{s}USDT-1m-{m}.zip"
        if not os.path.exists(f"cache/{f}"):
            b = urllib.request.urlopen(URL.format(s=s, f=f), timeout=120).read()
            with open(f"cache/{f}", "wb") as fh:
                fh.write(b)
        with open(f"cache/{f}", "rb") as fh:
            r.append(robo.ler_zip(fh.read()))
    return pd.concat(r)


def medidas(ops, custo=2 * robo.CUSTO):
    """EV em dólares por cada 100 arriscados, taxa de acerto, acerto para empatar, t e 1/4 de Kelly."""
    y = (np.array([o["bruto"] for o in ops]) - custo) / robo.STOP
    g, p = y[y > 0], -y[y <= 0]
    w, pay = len(g) / len(y), float(g.mean() / p.mean())
    return {"n": len(y), "ev": round(100 * float(y.mean()), 2), "w": round(100 * w, 1), "empate": round(100 / (1 + pay), 1),
            "t": round(float(y.mean() / y.std() * len(y) ** .5), 2), "kelly4": round(100 * (w - (1 - w) / pay) / 4, 2)}


def ideia(a):
    T, X = robo.sinais(D, *a)
    r = []
    for nome, sd in SAIDAS.items():
        ops = robo.corre(T, X, robo.nova(1e9), {"alav": 1e-6, "dia": None}, sd)
        antes = [o for o in ops if o["t2"] < CORTE]
        depois = [o for o in ops if o["t"] >= CORTE + FOLGA]
        r.append({"janela": a[0], "vol": a[1], "btc": a[2], "inverte": a[3], "saida": nome, "aprende": medidas(antes), "teste": medidas(depois),
                  "caro": medidas(depois, 3 * robo.CUSTO)["ev"], "tudo": medidas(ops)})
    return r


def lista(i, total):
    """As sete perguntas do guia: [pergunta, o que tem de dar, o que deu, passa]."""
    t, a = i["teste"], i["tudo"]
    return [["Ganho médio depois dos custos", "acima de 0", t["ev"], t["ev"] > 0],
            ["Operações testadas", "1000 ou mais", a["n"], a["n"] >= 1000],
            [f"t-score, contando as {total} ideias", "acima de 3", a["t"], a["t"] > 3],
            ["Em dados não vistos, com custos 1,5 vezes maiores", "acima de 0", i["caro"], i["caro"] > 0],
            ["Tamanho da aposta: ¼ de Kelly", "acima de 0%", t["kelly4"], t["kelly4"] > 0],
            ["Operações parecidas", "contam como uma", "uma posição de cada vez", True],
            ["Quem envia as ordens", "código, nunca um modelo a pensar", "código (e só em simulação)", True]]


def main():
    for s in robo.MOEDAS + ("BTC",):
        D[s] = carrega(s)
    with ProcessPoolExecutor(mp_context=multiprocessing.get_context("fork")) as ex:      # os processos herdam D
        R = [x for r in ex.map(ideia, IDEIAS) for x in r]
    acha = lambda btc, saida: next(x for x in R if (x["janela"], x["vol"], x["btc"], x["inverte"], x["saida"]) == (15, 2.5, btc, False, saida))
    post, cand = acha(True, "alvo 3%, 24h"), acha(False, "alvo 6%, 3 dias")      # as mesmas de robo.CONTAS
    fim = pd.Timestamp(int(D["BTC"].index[-1]), unit="ms").date()
    passam = [x for x in R if all(q[3] for q in lista(x, len(R)))]
    J = {"fim": str(fim), "n": len(R), "post": dict(post, lista=lista(post, len(R))), "candidata": dict(cand, lista=lista(cand, len(R))), "passam": len(passam),
         "ganham_antes": sum(x["aprende"]["ev"] > 0 for x in R), "ganham_ambos": sum(x["aprende"]["ev"] > 0 and x["teste"]["ev"] > 0 for x in R),
         "ideias": sorted(R, key=lambda x: -x["aprende"]["t"])}
    txt = json.dumps(J, ensure_ascii=False, separators=(",", ":"))
    with open(OUT, "w") as fh:
        fh.write(txt)
    for n in ("post", "candidata"):
        x = J[n]
        print(n, {k: x[k] for k in ("janela", "vol", "btc", "inverte", "saida", "aprende", "teste", "caro", "tudo")})
        for q in x["lista"]:
            print("  ", "passa " if q[3] else "CHUMBA", q[0], "→", q[2])
    print(f'{J["n"]} ideias; ganham em 2024-25: {J["ganham_antes"]}; também em 2026: {J["ganham_ambos"]}; passam em tudo: {J["passam"]}')


if __name__ == "__main__":
    main()
