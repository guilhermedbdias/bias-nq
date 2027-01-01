"""Quando é que o NQ mexe: pontos de cada meia hora por dia da semana e nos dias de notícias, e a que horas saem o high e o low.

A base (quando_base.json) veio do TradingView: NQ1! em velas de 30 minutos desde agosto de 2023 e o calendário económico dos EUA.
Daí para a frente cada sessão fechada entra sozinha, com as velas do hub. O calendário grátis não diz o que saiu: esse valor
aparece quando a notícia seguinte traz o "anterior"."""
import json, math, os, re
import numpy as np
import pandas as pd

NY = "America/New_York"
N = 46                                   # meias horas das 18:00 às 17:00 de Nova Iorque
A36 = "0123456789abcdefghijklmnopqrstuvwxyz"
ORDEM = ["CPI", "NFP", "PPI", "PCE", "ISM", "Fed"]
NOMES = [("Inflação subjacente (Core CPI) m/m", "CPI", ""), ("Emprego (NFP)", "NFP", ""), ("Preços no produtor (PPI) m/m", "PPI", ""),
         ("Inflação PCE subjacente m/m", "PCE", ""), ("ISM indústria", "ISM", "indústria"), ("ISM serviços", "ISM", "serviços"), ("Decisão da Fed", "Fed", "")]
FECHO = 44                               # meia hora que começa às 16:00
RECENTE = 20


def b36(v):
    v = min(max(int(round(v)), 0), 1295)
    return A36[v // 36] + A36[v % 36]


def ler(s):
    return [int(s[i:i + 2], 36) for i in range(0, len(s), 2)]


def meia(h):
    """Número da meia hora em que cai uma hora de Nova Iorque: 18:00 é 0, 08:30 é 29."""
    return ((int(h[:2]) * 60 + int(h[3:5]) - 1080) % 1440) // 30


def num(s):
    """'0,2%' -> 0.2, '-6K' -> -6. Vazio dá None."""
    m = re.match(r"\s*([-−]?\d+(?:[.,]\d+)?)", s or "")
    return float(m.group(1).replace("−", "-").replace(",", ".")) if m else None


def sessao(x):
    """Pontos, saldo e número de velas de cada meia hora de um dia de velas de 5 minutos, e onde ficaram o high e o low."""
    g = x[x.m < N * 30].groupby(x.m // 30)
    a = g.agg(o=("Open", "first"), h=("High", "max"), l=("Low", "min"), c=("Close", "last"), n=("Close", "size"))
    if not len(a):
        return None
    r, s, n = np.zeros(N), np.zeros(N), np.zeros(N, int)
    i = a.index.astype(int)
    r[i], s[i], n[i] = a.h - a.l, a.c - a.o, a.n
    return {"r": r, "s": s, "n": n, "hs": int(a.h.idxmax()), "ls": int(a.l.idxmin())}


def ano(ev, now):
    """Datas oficiais do resto do ano (agenda_ano.json, [dia, hora de Nova Iorque, nome]), para lá da semana que o calendário já cobre."""
    try:
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "agenda_ano.json"), encoding="utf8") as h:
            L = json.load(h)
    except (OSError, ValueError):
        return []
    fim = max([str(pd.Timestamp(e["t"]).tz_convert(NY).date()) for e in ev] + [str(now.date())])
    return [{"t": pd.Timestamp(f"{d} {h}", tz=NY).isoformat(), "name": n, "imp": 3, "f": "", "prev": ""} for d, h, n in L if d > fim]


def mudou(ev, d, k):
    """A notícia estava marcada para um dia desta semana e o calendário da semana já não a tem: mudou de data."""
    D = [(str(pd.Timestamp(e["t"]).tz_convert(NY).date()), next((c for n, c, _ in NOMES if e["name"].startswith(n)), None)) for e in ev]
    return bool(D) and min(D)[0] <= d <= max(D)[0] and (d, k) not in D


def agenda(B, ev):
    """Junta as notícias desta semana às que já se conhecem. Ficam guardadas até a sessão delas fechar."""
    A = {(a["d"], a["k"], a["s"]): a for a in B["agenda"]}
    for e in ev:
        k = next(((k, s) for n, k, s in NOMES if e["name"].startswith(n)), None)
        if not k:
            continue
        t = pd.Timestamp(e["t"]).tz_convert(NY)
        a = {"d": str(t.date()), "h": t.strftime("%H:%M"), "k": k[0], "s": k[1], "f": num(e.get("f")), "p": num(e.get("prev"))}
        v = A.get((a["d"], *k), {})
        A[(a["d"], *k)] = {**a, **{c: v.get(c) for c in ("f", "p") if a[c] is None}}
    B["agenda"] = sorted(A.values(), key=lambda a: (a["d"], a["h"], a["k"], a["s"]))


def anterior(B):
    """O 'anterior' de uma notícia é o que saiu na de antes."""
    for a in B["agenda"]:
        v = [r for r in B["ev"][a["k"]] if r["s"] == a["s"] and r["d"] < a["d"]]
        if v and a["p"] is not None and v[-1]["a"] is None:
            v[-1]["a"] = a["p"]


def junta(B, d5, day):
    """Acrescenta à base as sessões já fechadas e completas. Feriados e dias curtos ficam de fora."""
    ult = max(B["dias"])
    for k in sorted(d5.day.unique()):
        d = str(pd.Timestamp(k).date())
        if d <= ult or k >= day:
            continue
        x = sessao(d5[d5.day == k])
        if x is None or x["n"].min() < 3:
            continue
        B["dias"][d] = ["".join(b36(v) for v in x["r"]), x["hs"], x["ls"]]
        for a in [a for a in B["agenda"] if a["d"] == d]:
            i = meia(a["h"])
            B["ev"][a["k"]].append({**{c: a[c] for c in ("d", "h", "s", "f", "p")}, "a": None, "n1": round(float(x["s"][i])), "r1": round(float(x["r"][i])), "fim": round(float(x["s"][i:FECHO].sum()))})
            B["agenda"].remove(a)
    lim = str((pd.Timestamp(day) - pd.Timedelta(days=10)).date())
    B["agenda"] = [a for a in B["agenda"] if a["d"] >= lim]


def marcas(B):
    """{dia: [notícias]}. Um PCE adiado para outra hora não conta na coluna do PCE, mas o dia deixa de ser normal."""
    M, fora = {}, set()
    for k in ORDEM:
        for r in B["ev"][k]:
            if k == "PCE" and r["h"] != "08:30":
                fora.add(r["d"])
            elif k not in M.setdefault(r["d"], []):
                M[r["d"]].append(k)
    return M, fora


def conta(B):
    """Cada meia hora a dividir pelo que o NQ andava nos 20 dias antes: assim 2023 e 2026 comparam-se. A mediana evita que um dia louco mande."""
    D = sorted(B["dias"])
    X = np.array([ler(B["dias"][d][0]) for d in D], float)
    T = X.sum(1)
    P = np.array([T[max(0, i - RECENTE):i].mean() if i >= 10 else np.nan for i in range(len(D))])
    Z = X / P[:, None]
    M, fora = marcas(B)
    wd = np.array([pd.Timestamp(d).weekday() for d in D])
    ha = ~np.isnan(P)
    sem = ha & np.array([d not in M and d not in fora for d in D])
    base = np.median(Z[sem], 0)
    cols = [(n, sem & (wd == i)) for i, n in enumerate(("Seg", "Ter", "Qua", "Qui", "Sex"))] + [(k, ha & np.array([k in M.get(d, ()) for d in D])) for k in ORDEM]
    hoje = T[-RECENTE:].mean()
    return {"de": D[0], "ate": D[-1], "n": len(D), "sem": int(sem.sum()), "base": [round(float(v * hoje), 1) for v in base],
            "cols": [{"k": k, "n": int(q.sum()), "v": [round(float(a / b), 2) for a, b in zip(np.median(Z[q], 0), base)]} for k, q in cols],
            "ext": [[int(w), B["dias"][d][1], B["dias"][d][2], sum(1 << ORDEM.index(k) for k in M.get(d, ()))] for d, w in zip(D, wd)]}


def run(d5, day, ev, out):
    f = os.path.join(out, "quando_base.json")
    with open(f) as h:
        B = json.load(h)
    B["agenda"] = [a for a in B["agenda"] if not mudou(ev, a["d"], a["k"])]
    agenda(B, ev + ano(ev, pd.Timestamp.now(tz=NY)))
    junta(B, d5, day)
    anterior(B)
    r = conta(B)
    x = sessao(d5[d5.day == day]) if (d5.day == day).any() else None
    m = int(d5[d5.day == day].m.max()) + 5 if x else 0
    r["hoje"] = {"d": str(pd.Timestamp(day).date()), "v": [round(float(x["r"][i])) if x["n"][i] and (i + 1) * 30 <= m else None for i in range(N)] if x else []}
    r["ev"] = {k: B["ev"][k] for k in ORDEM}
    r["agenda"] = B["agenda"]
    for nome, o in ((f, B), (os.path.join(out, "quando.json"), r)):
        with open(nome, "w") as h:
            json.dump(o, h, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
    return r
