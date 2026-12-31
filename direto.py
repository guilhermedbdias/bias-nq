"""Preço do NQ até este minuto.

O Yahoo dá o NQ com atraso: 10 minutos, e desde 30 de dezembro de 2026 por blocos de uma hora. O que falta vem de um contrato
aberto a toda a gente que copia o Nasdaq-100 (Hyperliquid, o mesmo da página Ao vivo), acertado pelas velas verdadeiras das últimas horas.
Medido em dezembro de 2026: diferença típica de 2 pontos. Na atualização seguinte ficam as velas verdadeiras."""
import numpy as np
import pandas as pd

NY = "America/New_York"
COLS = ["Open", "High", "Low", "Close", "Volume"]


def hiper(iv, de, ate):
    import requests
    r = requests.post("https://api.hyperliquid.xyz/info", timeout=15, json={"type": "candleSnapshot", "req": {
        "coin": "xyz:XYZ100", "interval": f"{iv}m", "startTime": int(de.timestamp() * 1000), "endTime": int(ate.timestamp() * 1000)}})
    r.raise_for_status()
    k = r.json()
    i = pd.DatetimeIndex(pd.to_datetime([x["t"] for x in k], unit="ms", utc=True)).tz_convert(NY)
    return pd.DataFrame({n: [float(x[c]) for x in k] for n, c in zip(COLS, "ohlcv")}, index=i, dtype=float)


def feriados(fechos, now):
    """{dia: minuto em que o NQ fecha}, contado desde as 18:00 da véspera, só para os dias diferentes dos próximos 10 e do anterior.
    fechos = horas de fecho da bolsa. No Natal, no Ano Novo e na Sexta-feira Santa os futuros nem abrem; nos outros feriados param às 13:00."""
    o, d0 = {}, (now + pd.Timedelta(hours=6)).tz_localize(None).normalize()
    for d in pd.date_range(d0 - pd.Timedelta(days=1), periods=12):
        if d.dayofweek > 4:
            continue
        if d not in fechos.index:
            o[str(d.date())] = 0 if d.month == 12 or d.month in (3, 4) or (d.month == 1 and d.day < 3) else 1140
        elif fechos[d].hour < 16:
            o[str(d.date())] = 1155
    return o


def aberto(i, fer={}):
    """Horas em que o NQ negoceia: das 18:00 às 17:00 de Nova Iorque, de domingo a sexta, menos os feriados."""
    s = i.tz_localize(None) + pd.Timedelta(hours=6)
    fim = np.array([fer.get(str(d), 1380) for d in s.date], dtype=float)
    return np.asarray(s.dayofweek < 5) & (np.asarray(s.hour * 60 + s.minute) < fim)


def completa(d, iv, now, fer={}, fonte=hiper):
    """Junta às velas d (de iv minutos) as que faltam até agora. Devolve (velas, início da última vela verdadeira ou None se não juntou nada)."""
    fim = d.index[-1]
    if now - fim < pd.Timedelta(minutes=iv + 3) or not aberto(pd.DatetimeIndex([now]), fer)[0] or now - fim > pd.Timedelta(hours=12):
        return d, None
    p = fonte(iv, fim - pd.Timedelta(hours=6), now)
    p = p[~p.index.duplicated(keep="last") & aberto(p.index, fer)]
    d0 = d[d.index < fim]                     # a última vela do Yahoo pode vir a meio
    r = (d0.Close / p.Close.reindex(d0.index)).dropna().tail(180 // iv)
    novas = p[p.index >= fim].copy()
    if len(r) < 60 // iv or not len(novas) or now - novas.index[-1] > pd.Timedelta(minutes=2 * iv + 5):
        return d, None
    k = float(r.median())
    if float((r / k - 1).abs().median()) > .0008 or abs(novas.Close.iloc[0] * k / d0.Close.iloc[-1] - 1) > .02:
        return d, None                        # os dois não andam juntos: mais vale o preço atrasado do que um errado
    c = ["Open", "High", "Low", "Close"]
    novas[c] = np.round(novas[c] * k * 4) / 4
    if "Volume" in d:
        v = p.Volume.reindex(r.index).sum()
        novas["Volume"] *= float(d0.Volume.reindex(r.index).sum()) / v if v > 0 else 0.
    return pd.concat([d0, novas.reindex(columns=d.columns)]), d0.index[-1]


def bolsa(d, iv, real, q):
    """Com a bolsa aberta, o QQQ copia melhor os máximos e mínimos do NQ do que o contrato em direto: troca por ele as velas que vieram desse
    contrato (as que começam depois de real, a última vela verdadeira). q = QQQ ao minuto, com o fora de horas. Devolve (velas, quantas trocou)."""
    c = ["Open", "High", "Low", "Close"]
    hoje = d.index[-1].date()
    m = lambda i: i.hour * 60 + i.minute
    q = q[(q.index >= pd.Timestamp(hoje, tz=NY)) & (m(q.index) >= 480)]
    g = q.resample(f"{iv}min").agg({"Open": "first", "High": "max", "Low": "min", "Close": "last"}).dropna() if iv > 1 else q[c]
    v = d[(d.index <= real) & (d.index >= pd.Timestamp(hoje, tz=NY))]
    r = (v.Close / g.Close.reindex(v.index)).dropna().tail(60 // iv)
    if len(r) < 20 // iv or float((r / r.median() - 1).abs().median()) > .0004:
        return d, 0
    k = d.index[(d.index > real) & (m(d.index) >= 570) & (m(d.index) < 960)].intersection(g.index)
    if len(k) and k[-1] == d.index[-1]:
        k = k[:-1]                        # a que está a decorrer fica com o preço em direto
    d = d.copy()
    n = g.loc[k, c] * float(r.median())
    k = k[(n.Close / d.Close.reindex(k) - 1).abs() < .004]
    d.loc[k, c] = np.round(n.loc[k] * 4) / 4
    return d, len(k)


def razao(nq, qqq, now):
    """Quantos pontos de NQ vale um dólar de QQQ hoje: mediana dos últimos 40 minutos em que há os dois, mesmo antes da abertura.
    Muda de um dia para o outro (a 31 de dezembro de 2026 eram 17 pontos numa wall) e quase nada durante o dia. None se não der para medir."""
    j = nq[["Close"]].join(qqq[["Close"]].rename(columns={"Close": "q"}), how="inner")
    r = (j.Close / j.q)[[t.date() == now.date() for t in j.index]].dropna().tail(40)
    if len(r) < 10:
        return None
    m = float(r.median())
    return m if float((r / m - 1).abs().median()) < .0004 else None
