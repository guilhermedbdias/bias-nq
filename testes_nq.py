"""Testes do NQ Hub (dados e zonas). Correr: python3 testes_nq.py"""
import json, sys
from datetime import date, timedelta
import pandas as pd
import hub, rails

NY = hub.NY


def velas(p, ini="2026-10-30 14:30", passo="5min"):
    i = pd.date_range(ini, periods=len(p), freq=passo, tz=NY)
    return pd.DataFrame({"Open": p, "High": [x + 10 for x in p], "Low": [x - 10 for x in p], "Close": [x + 2 for x in p]}, index=i, dtype=float)


def t_preco_falso_sai():
    d, r = velas([28300] * 8), velas([28100] * 8)
    d.iloc[4, [0, 1]] = 29562
    x, fora = hub.limpa(d, r)
    assert x.High.max() < 28400 and len(fora) == 1 and x.Open.iloc[4] < 28400


def t_queda_verdadeira_fica():
    d, r = velas([28300] * 8), velas([28100] * 8)
    d.iloc[4, 2], r.iloc[4, 2] = 27500, 27320          # o índice também lá foi
    x, fora = hub.limpa(d, r)
    assert x.Low.min() == 27500 and not fora


def t_domingo_fica():
    d = velas([28300] * 6)
    d.index = list(d.index[:3]) + [t + pd.Timedelta(days=2) for t in d.index[3:]]
    d.iloc[3:, :] -= 700
    x, fora = hub.limpa(d)
    assert x.equals(d) and not fora


def t_texto_do_gamma():
    dia, now = date(2026, 12, 21), pd.Timestamp("2026-12-21 11:13", tz=NY)
    L = [{"exp": str(dia + timedelta(days=e)), "K": float(k), "c": 9000 + k, "p": 8000 - k, "iv": .2, "T": .01, "vc": 700 if e < 9 else 5000, "vp": 40}
         for e in (0, 1, 2, 3, 4, 7, 8, 9, 10, 11) for k in range(640, 712)]
    ch = pd.DataFrame(L)
    try:
        t = rails.text(ch, 41.5, dia, now)
    except (KeyError, AttributeError) as e:
        sys.exit(f"a tabela de opções mudou de colunas: {e}")
    assert len(t) <= 3900 and t.startswith(f"NQHUB;{dia};") and ";V;" in t
    assert "V;" not in rails.curto(t).split("|")[0]     # nos dias anteriores o volume não se guarda
    v = rails.negociados(ch, dia, 3)
    assert len(v) == 3 and v[0][1] <= 7 * 700           # só conta vencimentos até 7 dias


def t_ficheiros_do_site():
    for f in ("hub", "rails", "mercado", "calendar", "horas", "escada"):
        json.load(open(f"docs/data/{f}.json"))


if __name__ == "__main__":
    n = 0
    for k, f in list(globals().items()):
        if k.startswith("t_"):
            f()
            n += 1
            print("passa", k[2:].replace("_", " "))
    print(n, "testes passaram")
