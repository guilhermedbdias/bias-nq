"""Estudos de acontecimentos em cripto: "quando acontece X, o que costuma vir a seguir?". Grava docs/data/estudos.json.

40 moedas, velas de 1 hora desde 2023. As moedas são as de maior volume em dezembro de 2022, para não escolher à
posteriori as que correram bem. Entra na abertura da hora seguinte e sai 4, 12 ou 24 horas depois, com comissões e funding.
Aprende em 2023-25 e confirma em 2026. Todos os estudos ficam registados."""
import json
from datetime import date
import numpy as np
import pandas as pd
import binance as B

OUT = "docs/data/estudos.json"
INICIO, CORTE = "2023-01", pd.Timestamp("2026-01-01")
N, CUSTO = 40, 0.001             # 0,05% por lado
HORAS = (4, 12, 24)
FORA = {"BTCDOMUSDT", "DEFIUSDT", "USDCUSDT", "BUSDUSDT", "FOOTBALLUSDT", "BLUEBIRDUSDT"}


def carrega():
    vol = B.varios(lambda s: (s, B.ficheiro(f"monthly/klines/{s}/1d/{s}-1d-2022-12.zip", True)), [s for s in B.moedas() if s not in FORA])
    S = sorted(((B.velas(x).v.sum(), s) for s, x in vol if x), reverse=True)[:N]
    S = [s for _, s in S]
    M = [str(m) for m in pd.period_range(INICIO, pd.Period(date.today(), "M") - 1, freq="M")]
    P = [(s, m) for s in S for m in M]
    k = B.varios(lambda a: B.ficheiro(f"monthly/klines/{a[0]}/1h/{a[0]}-1h-{a[1]}.zip", True), P)
    f = B.varios(lambda a: B.ficheiro(f"monthly/fundingRate/{a[0]}/{a[0]}-fundingRate-{a[1]}.zip", True), P)
    K = {s: pd.concat([B.velas(x) for (q, _), x in zip(P, k) if q == s and x]) for s in S if any(x for (q, _), x in zip(P, k) if q == s)}
    F = {}
    for s in K:
        z = [pd.read_csv(pd.io.common.BytesIO(x)) for (q, _), x in zip(P, f) if q == s and x]
        F[s] = pd.concat(z) if z else None
    ix = pd.date_range(INICIO, pd.Period(M[-1]).end_time, freq="h")
    t = ix.values.astype("datetime64[ms]").astype("int64")
    D = {c: pd.DataFrame({s: K[s][~K[s].index.duplicated()][c].reindex(t) for s in K}).set_axis(ix) for c in "ohlcv"}
    D["f"], D["f8"] = (pd.DataFrame(0.0, ix, list(K)) for _ in "ab")
    for s, x in F.items():
        if x is not None:
            h = pd.to_datetime((x.calc_time // 3600000) * 3600000, unit="ms")
            y = pd.DataFrame({"r": x.last_funding_rate.values, "r8": (x.last_funding_rate * 8 / x.funding_interval_hours).values}, h)
            y = y[~y.index.duplicated()].reindex(ix)
            D["f"][s], D["f8"][s] = y.r.fillna(0), y.r8
    return D


def estudo(D, ev, lado, h, moedas=None):
    """ev: matriz de verdadeiro/falso, conhecida no fecho da hora. Resultado por operação, em %, já com custos."""
    ent, sai = D["o"].shift(-1), D["c"].shift(-h)
    fund = D["f"].cumsum()
    r = lado * (sai / ent - 1) - CUSTO - lado * (fund.shift(-h) - fund)      # quem está comprado paga o funding positivo
    linhas = []
    for s in (moedas or D["c"].columns):
        livre = -1
        for i in np.flatnonzero(ev[s].values):
            if i >= livre and np.isfinite(r[s].values[i]):
                linhas.append((D["c"].index[i], r[s].values[i]))
                livre = i + 24           # o mesmo acontecimento não conta duas vezes
    x = pd.DataFrame(linhas, columns=["t", "r"])
    return x


def mede(x):
    """Acontecimentos no mesmo dia contam como um só: o t é calculado sobre a média de cada dia."""
    if len(x) < 5:
        return {"n": len(x), "dias": 0, "med": None, "w": None, "t": None}
    g = x.groupby(x.t.dt.normalize()).r.mean()
    return {"n": len(x), "dias": len(g), "med": round(100 * float(g.mean()), 3), "w": round(100 * float((x.r > 0).mean()), 1),
            "t": round(float(g.mean() / g.std() * len(g) ** .5), 2) if len(g) > 2 and g.std() > 0 else None}


def main():
    D = carrega()
    c = D["c"]
    ret = c / c.shift(1) - 1
    vol = D["v"] / D["v"].rolling(720, min_periods=360).median().shift(1)
    m50 = (c > c.rolling(1200, min_periods=600).mean())
    b = ["BTCUSDT"]
    E = [("BTC cai mais de 3% numa hora", "compra", ret < -.03, 1, b),
         ("BTC cai mais de 3% numa hora, acima da média de 50 dias", "compra", (ret < -.03) & m50, 1, b),
         ("BTC cai mais de 3% numa hora, abaixo da média de 50 dias", "compra", (ret < -.03) & ~m50, 1, b),
         ("BTC sobe mais de 3% numa hora", "compra", ret > .03, 1, b),
         ("Volume 5x o normal e sobe mais de 3% numa hora", "compra", (vol > 5) & (ret > .03), 1, None),
         ("Volume 5x o normal e cai mais de 3% numa hora", "venda", (vol > 5) & (ret < -.03), -1, None),
         # o contrário da linha de cima: surgiu depois de ver que vender perdia, por isso leva também as variações vizinhas
         ("Volume 5x o normal e cai mais de 3% numa hora", "compra", (vol > 5) & (ret < -.03), 1, None),
         ("Volume 3x o normal e cai mais de 3% numa hora", "compra", (vol > 3) & (ret < -.03), 1, None),
         ("Volume 10x o normal e cai mais de 3% numa hora", "compra", (vol > 10) & (ret < -.03), 1, None),
         ("Volume 5x o normal e cai mais de 5% numa hora", "compra", (vol > 5) & (ret < -.05), 1, None),
         ("Funding muito alto (0,05% ou mais por 8 horas)", "venda", D["f8"] >= .0005, -1, None),
         ("Funding muito negativo (−0,05% ou menos por 8 horas)", "compra", D["f8"] <= -.0005, 1, None)]
    R = []
    for nome, op, ev, lado, ms in E:
        for h in HORAS:
            x = estudo(D, ev, lado, h, ms)
            R.append({"nome": nome, "op": op, "h": h, "aprende": mede(x[x.t < CORTE - pd.Timedelta(days=1)]), "teste": mede(x[x.t >= CORTE]), "tudo": mede(x)})
    # a pergunta do artigo: depois da queda, o preço volta a tocar no valor de onde caiu?
    q, H = np.flatnonzero((ret["BTCUSDT"] < -.03).values), D["h"]["BTCUSDT"].values
    rec, livre, ant = {h: [] for h in HORAS}, -1, c["BTCUSDT"].shift(1).values
    for i in q:
        if i >= livre and i + 24 < len(H):
            livre = i + 24
            for h in HORAS:
                rec[h].append(bool(np.nanmax(H[i + 1:i + 1 + h]) >= ant[i]))
    passa = [x for x in R if (x["tudo"]["t"] or 0) > 3 and (x["aprende"]["med"] or 0) > 0 and (x["teste"]["med"] or 0) > 0]
    J = {"fim": str(c.index[-1].date()), "moedas": len(c.columns), "lista": list(c.columns), "n": len(R), "passam": len(passa), "estudos": R,
         "btc": {"n": len(rec[4]), "volta": {str(h): round(100 * float(np.mean(rec[h]))) for h in HORAS}}}
    txt = json.dumps(J, ensure_ascii=False, separators=(",", ":"))
    with open(OUT, "w") as fh:
        fh.write(txt)
    print(J["moedas"], "moedas até", J["fim"], "| BTC recupera a queda toda:", J["btc"])
    for x in R:
        print(f'{x["nome"][:58]:58} {x["op"]:6} {x["h"]:2}h', *(f'| {k[:4]} n={x[k]["n"]:5} med={x[k]["med"]} t={x[k]["t"]}' for k in ("aprende", "teste", "tudo")))
    print(len(passa), "de", len(R), "passam")


if __name__ == "__main__":
    main()
