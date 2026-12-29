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


def t_painel_do_gamma():
    dia, now = date(2026, 12, 21), pd.Timestamp("2026-12-21 11:13", tz=NY)
    ch = pd.DataFrame([{"exp": str(dia + timedelta(days=e)), "K": float(k), "c": 100 * (k > 675), "p": 100 * (k <= 675), "iv": .2, "vc": 0, "vp": 0} for e in (0, 1, 9) for k in range(650, 700)])
    t = rails.text(ch, 41.5, dia, now, zero=27453)
    assert t.split("|")[0].endswith(";V;Z:27453") and "Z:" not in rails.curto(t)
    volta = rails.destexto(t)
    assert len(volta) and set(volta.columns) == {"K", "exp", "c", "p", "iv"} and volta.iv.max() == .2
    s = velas([28012.0] * 6, "2026-12-21 10:00")
    x = rails.painel(volta, 41.5, s, dia)
    i, j = x["k"].index(675.0), x["k"].index(676.0)
    assert x["s0"][i][0] < 0 < x["s0"][j][0] and len(x["s0"][i]) == 6           # puts a cinzento, calls a violeta
    assert abs(x["s7"][j][0]) > abs(x["s0"][j][0])                              # até 7 dias conta mais vencimentos
    assert rails.painel(volta, 41.5, s.iloc[:0], dia) is None


def t_atualizacao_ligada():
    from datetime import datetime, timezone
    import sessao
    u = lambda *a: datetime(2026, 12, *a, tzinfo=timezone.utc)
    h = {"day": "2026-12-28", "close_m": 1320}
    assert sessao.in_session(h, u(28, 3, 3), sessao.ESPERA) and not sessao.in_session(h, u(28, 3, 3))      # arranca de madrugada: fica à espera
    assert sessao.next_slot(u(28, 3, 3)) == u(28, 9, 43)
    assert sessao.next_slot(u(28, 15, 14)) == u(28, 15, 43)
    assert sessao.falta_ligar(h, u(28, 12, 3), []) and not sessao.falta_ligar(h, u(28, 12, 3), [1])        # as notícias ligam-na se faltar
    assert sessao.falta_ligar({"day": "2026-12-24", "close_m": 1140}, u(28, 12, 3), [])                    # hub parado num dia antigo
    assert not sessao.falta_ligar({"day": "2026-12-28", "close_m": 1320}, u(25, 15, 0), [])                # feriado
    assert not sessao.falta_ligar(h, u(27, 15, 0), []) and not sessao.falta_ligar(h, u(28, 22, 0), [])     # domingo e depois do fecho


def t_botoes_dos_indicadores():
    import re
    from pathlib import Path
    f = re.findall(r'data-f="(\w+)"', Path("docs/indicadores.html").read_text())
    assert "amd_ny" in f and all(Path(f"docs/tv/{x}.pine").read_text().startswith("//@version=6") for x in f)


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
