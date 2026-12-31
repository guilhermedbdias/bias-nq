"""IB de 60 minutos (14:30 às 15:30 de Lisboa) para a página Chop ou trend.

Escreve as velas de hoje, os extremos de ontem e como acabaram os últimos dias. As contas de hoje fazem-se na página, ao vivo;
as percentagens estão em docs/ib.js e foram medidas em 727 sessões (janeiro de 2024 a dezembro de 2026)."""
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


def run(d5, T, now, day, close_at, px_t, out):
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
         "b": [[int(t.timestamp()), *(float(v) for v in r)] for t, r in zip(x.index, x[["Open", "High", "Low", "Close"]].to_numpy())], "dias": dias[-40:]}
    json.dump(y, open(os.path.join(out, "ib.json"), "w"), separators=(",", ":"))
    return y
