"""Quanto mexe o NQ a cada meia hora: com que frequência um stop é apanhado só pelo ruído, e quando se fazem os extremos do dia."""
import json, os
import numpy as np
import pandas as pd

STOPS = [10, 15, 20, 25, 30, 40, 50, 60, 80, 100, 130, 160]
AHEAD = 6          # velas de 5 minutos: 30 minutos
RECENT = 20        # sessões, para seguir a volatilidade de agora
OPEN, CLOSE = 930, 1320       # minutos desde as 18:00 de Nova Iorque


def adverse(d5, days):
    """Entrada ao fecho de cada vela, long e short: quanto o preço foi contra nos 30 minutos seguintes."""
    out = []
    for k in days:
        x = d5[d5.day == k]
        h, l, c, m = x.High.values, x.Low.values, x.Close.values, x.m.values
        for i in range(len(x) - AHEAD):
            if m[i + AHEAD] - m[i] != 5 * AHEAD:      # falhas nos dados
                continue
            a, b = h[i + 1:i + 1 + AHEAD].max(), l[i + 1:i + 1 + AHEAD].min()
            out.append((m[i] + 5, max(c[i] - b, 0), max(a - c[i], 0)))
    return np.array(out, float)


def build(d5, day):
    n = d5[(d5.m >= OPEN) & (d5.m < CLOSE)].groupby("day").size()
    full = [k for k in n.index if k < day and n[k] >= 76]        # só sessões completas
    A = adverse(d5, full[-RECENT:])
    lx = lambda m: (pd.Timestamp(day).tz_localize("America/New_York") - pd.Timedelta(hours=6) + pd.Timedelta(minutes=int(m))).tz_convert("Europe/Lisbon").strftime("%H:%M")
    H = []
    for m in range(0, CLOSE, 30):
        x = A[(A[:, 0] >= m) & (A[:, 0] < m + 30)]
        if len(x) < 60:
            continue
        v = np.concatenate([x[:, 1], x[:, 2]])
        H.append({"t": lx(m), "m": m, "p": [round(float((v >= s).mean()) * 100) for s in STOPS], "med": round(float(np.median(v)))})
    E = []
    for k in full:
        x = d5[(d5.day == k) & (d5.m >= OPEN) & (d5.m < CLOSE)]
        E.append(sorted((x.m.values[x.High.values.argmax()], x.m.values[x.Low.values.argmin()])))
    E = np.array(E)
    X = [{"t": lx(m), "um": round(float((E[:, 0] < m).mean()) * 100), "dois": round(float((E[:, 1] < m).mean()) * 100)} for m in range(OPEN + 30, CLOSE, 30)]
    return {"day": str(pd.Timestamp(day).date()), "stops": STOPS, "horas": H, "extremos": X, "n": min(RECENT, len(full)), "n_ext": len(full)}


def run(d5, day, out):
    r = build(d5, day)
    with open(os.path.join(out, "horas.json"), "w") as f:
        json.dump(r, f, ensure_ascii=False, separators=(",", ":"))
    return r
