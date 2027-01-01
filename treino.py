"""Dias passados para treinar na Crítica: um ficheiro por sessão fechada, com as velas de 5 minutos do NQ tal como foram (sem o ajuste do rollover)."""
import json
import os
import re
import numpy as np


def contrato(x, ndx):
    """O Yahoo às vezes passa para o contrato novo a meio da sessão. Vê-se contra o índice: a diferença salta. Põe o resto do dia no contrato com que abriu."""
    if ndx is None:
        return x
    b = (x.Close / ndx.Close.reindex(x.index)).dropna()
    b = b[(b.index.hour * 60 + b.index.minute >= 570) & (b.index.hour < 16)]
    if len(b) < 30:
        return x
    v = b.to_numpy()
    k = max(range(6, len(v) - 5), key=lambda i: abs(np.median(v[i:i + 6]) / np.median(v[i - 6:i]) - 1) + abs(v[i] / v[i - 1] - 1))
    r = float(np.median(v[k:]) / np.median(v[:k]))
    if abs(r - 1) < .004:
        return x
    x, t, lado = x.copy(), b.index[k], "High" if r > 1 else "Low"
    x.loc[x.index > t, ["Open", "High", "Low", "Close"]] /= r
    x.loc[t, [lado, "Close"]] /= r                     # a vela onde muda abre num contrato e fecha no outro
    x.loc[t, "High"] = max(x.loc[t, ["Open", "High", "Close"]])
    x.loc[t, "Low"] = min(x.loc[t, ["Open", "Low", "Close"]])
    return x


def run(d5, day, out, ndx=None):
    p = os.path.join(out, "treino")
    os.makedirs(p, exist_ok=True)
    z = lambda x: round(float(x) * 4) / 4
    for d, x in d5[d5.day < day].groupby("day"):
        f = os.path.join(p, f"{d.date()}.json")
        x = x.dropna(subset=["Open", "High", "Low", "Close"])
        if len(x) < 150:                               # a primeira sessão vem cortada
            continue
        if os.path.exists(f):                          # as que já cá estão só mudam se agora vierem mais completas
            with open(f) as h:
                if len(json.load(h)["v"]) >= len(x):
                    continue
        x = contrato(x, ndx)
        v = [[int(m), z(o), z(h), z(l), z(c), int(q) if q == q else 0] for m, o, h, l, c, q in zip(x.m, x.Open, x.High, x.Low, x.Close, x.Volume)]
        with open(f, "w") as h:
            json.dump({"d": str(d.date()), "v": v}, h, separators=(",", ":"), allow_nan=False)
    L = sorted(n[:10] for n in os.listdir(p) if re.fullmatch(r"\d{4}-\d\d-\d\d\.json", n))
    with open(os.path.join(p, "dias.json"), "w") as h:
        json.dump(L, h, separators=(",", ":"))
    return L
