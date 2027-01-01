"""Dias passados para treinar na Crítica: um ficheiro por sessão fechada, com as velas de 5 minutos do NQ tal como foram (sem o ajuste do rollover)."""
import json
import os
import re


def run(d5, day, out):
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
        v = [[int(m), z(o), z(h), z(l), z(c), int(q) if q == q else 0] for m, o, h, l, c, q in zip(x.m, x.Open, x.High, x.Low, x.Close, x.Volume)]
        with open(f, "w") as h:
            json.dump({"d": str(d.date()), "v": v}, h, separators=(",", ":"), allow_nan=False)
    L = sorted(n[:10] for n in os.listdir(p) if re.fullmatch(r"\d{4}-\d\d-\d\d\.json", n))
    with open(os.path.join(p, "dias.json"), "w") as h:
        json.dump(L, h, separators=(",", ":"))
    return L
