"""IB de 60 minutos para a página Chop ou trend: o da abertura do dia (23:00 às 00:00 de Lisboa) e o de Nova Iorque (14:30 às 15:30).

Escreve as velas de hoje e como acabaram os últimos dias. As contas de hoje fazem-se na página, ao vivo; as percentagens estão em
docs/ib.js e foram medidas em 554 sessões (abertura do dia, agosto de 2024 a dezembro de 2026) e em 727 (Nova Iorque, desde janeiro de 2024)."""
import json, os

ABRE = 930        # minutos desde as 18:00 da véspera
IB, NOON, FIM = ABRE + 60, ABRE + 150, ABRE + 390


def mede(x):
    """x = velas de 5 minutos de uma sessão inteira, com a coluna m. Sem o fecho das 15:30 ou das 17:00 não há medida."""
    x = x[(x.m >= ABRE) & (x.m < FIM)]
    a, b, am = x[x.m < IB], x[x.m >= IB], x[x.m < NOON]
    if len(a) < 11 or not len(b) or am.m.iloc[-1] < NOON - 10:
        return None
    H, L = float(a.High.max()), float(a.Low.min())
    f, q, dois = 0, None, False
    for m, h, l, c in zip(b.m, b.High, b.Low, b.Close):
        u, d = h > H, l < L
        if not f and (u or d):
            f, q, dois = (1 if c > (H + L) / 2 else -1) if u and d else 1 if u else -1, int(m) - ABRE, bool(u and d)
        elif f and (d if f > 0 else u):
            dois = True
    lado = lambda c: 1 if c > H else -1 if c < L else 0
    o = float(a.Open.iloc[0])
    return {"o": round(o, 2), "h": round(H, 2), "l": round(L, 2), "p": round((H - L) / o * 100, 2), "c15": round((float(x[x.m < ABRE + 15].Close.iloc[-1]) / o - 1) * 100, 2),
            "f": f, "q": q, "dois": dois, "am": lado(float(am.Close.iloc[-1])), "fim": lado(float(x.Close.iloc[-1]))}


def velas(x):
    return [[int(t.timestamp()), *(round(float(v), 2) for v in r)] for t, r in zip(x.index, x[["Open", "High", "Low", "Close"]].to_numpy())]


def abertura(day, tz):
    """A sessão abre às 18:00 de Nova Iorque da véspera."""
    import pandas as pd
    return pd.Timestamp(str(day)[:10], tz=tz) - pd.Timedelta(hours=6)


def mede_dia(x):
    """x = velas de 5 minutos de uma sessão inteira. s = lado do preço às 14:30, às 17:00 e no fecho; v = NY AM voltou ao IB."""
    x = x[x.m < 1380]
    a = x[x.m < 60]
    if len(a) < 11 or len(x) < 250 or x.m.iloc[-1] < 1365:          # dias curtos e dias com buracos ficam de fora
        return None
    H, L = float(a.High.max()), float(a.Low.min())
    c = lambda m: float(x[x.m < m].Close.iloc[-1])
    lado = lambda v: 1 if v > H else -1 if v < L else 0
    ny, s = x[(x.m >= ABRE) & (x.m < NOON)], [lado(c(ABRE)), lado(c(NOON)), lado(c(1380))]
    v = None if not s[0] else bool(ny.Low.min() <= H if s[0] > 0 else ny.High.max() >= L)
    return {"o": round(float(a.Open.iloc[0]), 2), "c": round(c(60), 2), "h": round(H, 2), "l": round(L, 2), "s": s, "v": v,
            "r": round(float(x.High.max() - x.Low.min()), 2)}


def dia(d5, sessoes, day, tz, px_t, fecha=1380):
    """O IB da abertura do dia. adr = quanto anda um dia inteiro, em média, nos últimos 14."""
    dias = []
    for d in sessoes:
        r = mede_dia(d5[d5.day == d]) if d < day else None
        if r:
            dias.append({"d": str(d.date()), **r})
    if len(dias) < 5:
        return None
    x, a = d5[(d5.day == day) & (d5.m < fecha)], abertura(day, tz)
    return {"abre": int(a.timestamp()), "fecha": int(a.timestamp()) + fecha * 60, "ate": max(int(px_t.timestamp()) + 60, int(a.timestamp())),
            "adr": round(sum(z["r"] for z in dias[-14:]) / len(dias[-14:]), 1), "b": velas(x), "dias": dias[-40:]}


def run(d5, T, now, day, close_at, px_t, out, fecha=1380):
    import pandas as pd
    dias, ds = [], [d for d in T.index if d < day]
    for a, d in zip([None] + ds, ds):
        x = d5[d5.day == d]
        if not len(x) or a is None or x.m.max() < FIM - 10:       # dias curtos ficam de fora
            continue
        r = mede(x)
        if r:
            r["ab"] = 1 if r["o"] > T.h[a] else -1 if r["o"] < T.l[a] else 0
            dias.append({"d": str(d.date()), **r})
    x = d5[(d5.day == day) & (d5.m >= ABRE) & (d5.m < FIM)]
    abre = pd.Timestamp(f"{day.date()} 09:30", tz=now.tz)
    y = {"day": str(day.date()), "updated": now.isoformat(), "abre": int(abre.timestamp()), "fecha": int(close_at.timestamp()),
         "ate": int(px_t.timestamp()) + 60, "ph": float(T.h[ds[-1]]), "pl": float(T.l[ds[-1]]),
         "b": velas(x), "dias": dias[-40:], "dia": dia(d5, T.index, day, now.tz, px_t, fecha)}
    json.dump(y, open(os.path.join(out, "ib.json"), "w"), separators=(",", ":"))
    return y
