"""Testes do NQ Hub (dados e zonas). Correr: python3 testes_nq.py"""
import json, sys
from datetime import date, timedelta
import numpy as np
import pandas as pd
import hub, mexe, rails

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
    t = rails.text(ch, 41.5, dia, now, niv={"fixo": True, "ck": 680, "pk": 665, "zg": 27453})
    assert t.split("|")[0].endswith(";V;C:680;P:665;Z:27453") and "Z:" not in rails.curto(t)
    assert rails.text(ch, 41.5, dia, now, niv={"fixo": False, "ck": 680, "pk": 665, "zg": 27453}).split("|")[0].endswith(";V;Z:27453")
    volta = rails.destexto(t)
    assert len(volta) and set(volta.columns) == {"K", "exp", "c", "p", "iv"} and volta.iv.max() == .2
    s = velas([28012.0] * 6, "2026-12-21 10:00")
    x = rails.painel(volta, 41.5, s, dia)
    i, j = x["k"].index(675.0), x["k"].index(676.0)
    assert x["s0"][i][0] < 0 < x["s0"][j][0] and len(x["s0"][i]) == 6           # puts a cinzento, calls a violeta
    assert abs(x["s7"][j][0]) > abs(x["s0"][j][0])                              # até 7 dias conta mais vencimentos
    assert rails.painel(volta, 41.5, s.iloc[:0], dia) is None


def t_niveis_do_gamma():
    import tempfile
    import niveis
    dia, ab = date(2026, 12, 21), pd.Timestamp("2026-12-21 09:30", tz=NY)
    # 681 tem muitas calls e quase tantas puts; 684 tem menos, mas sobram calls: a wall é a 684
    n = {681: (9000, 8900), 684: (6000, 200), 671: (7800, 8000), 668: (100, 5000), 700: (90000, 0)}
    q = pd.DataFrame([{"exp": str(dia + timedelta(days=e)), "K": float(k), "oi": n.get(k, (50, 50))[0 if g > 0 else 1], "sgn": g, "iv": .2, "T": .01, "vol": 0, "vd": ""}
                      for e in (0, 1, 9) for k in range(640, 712) for g in (1., -1.)])
    assert niveis.walls(rails.chain(q, 676, dia), 676.0, ab) == (684.0, 668.0)
    i = [t for d in pd.date_range("2026-12-14", "2026-12-21", freq="B") for t in pd.date_range(f"{d.date()} 09:30", f"{d.date()} 15:55", freq="5min", tz=NY)]
    q5 = pd.DataFrame({"Open": 676., "High": 676.3, "Low": 675.7, "Close": 676.}, index=pd.DatetimeIndex(i))
    q5.loc["2026-12-21 11:00":"2026-12-21 11:20", "High"] = 684.2      # toca na call wall e volta
    with tempfile.TemporaryDirectory() as o:
        json.dump([], open(o + "/gamma_hist.json", "w"))
        f = lambda t, px, x=q5: niveis.run(q, 41.5, x, px, pd.Timestamp(t, tz=NY), pd.Timestamp(t).date(), 27800.4, o)
        a = f("2026-12-21 08:30", 28054, q5[q5.index < ab])
        b, c = f("2026-12-21 09:43", 28400), f("2026-12-21 13:43", 27500)
        assert not a["fixo"] and b["fixo"] and (b["cw"], b["pw"], b["zg"]) == (28386, 27722, 27800) and {**c, "h": 0} == {**b, "h": 0}      # o preço andou, os níveis não
        d = f("2026-12-22 08:30", 28054)
        assert d["test"]["dias"] == 1 and d["test"]["p"] is None and json.load(open(o + "/niveis_log.json"))[0]["rc"] is None       # sem dias de comparação não conta


def t_conversao_para_nq():
    import tempfile
    import niveis
    dia = date(2026, 12, 21)
    q = pd.DataFrame([{"exp": str(dia), "K": float(k), "oi": 9000 if (k, g) in ((684, 1.), (668, -1.)) else 50, "sgn": g, "iv": .2, "T": .01, "vol": 0, "vd": ""} for k in range(640, 712) for g in (1., -1.)])
    q5 = pd.DataFrame({"Open": 676., "High": 676.3, "Low": 675.7, "Close": 676.}, index=pd.date_range("2026-12-21 09:30", "2026-12-21 15:55", freq="5min", tz=NY))
    with tempfile.TemporaryDirectory() as o:
        r = lambda h, f, m: niveis.run(q, f, q5, 28054, pd.Timestamp("2026-12-21 " + h, tz=NY), dia, 27800, o, m)
        a, b, c = r("09:43", 41.55, False), r("10:13", 41.5, True), r("11:13", 41.51, True)
        assert (a["ck"], a["cw"]) == (684, 28420.25) and b["cw"] == c["cw"] == 28386 and b["zg"] == c["zg"] and c["f"] == 41.5       # muda quando há minutos de hoje, depois fecha


def t_texto_dos_dias_anteriores():
    t = "NQHUB;2026-12-24;41.5579;1798121580|E;1|K;680;1:2:180"
    z = {"d": "2026-12-24", "f": 41.5355, "fm": 1, "c": 680.0, "p": 674.0, "z": None}
    a = rails.com_niveis(t, z)
    assert a == "NQHUB;2026-12-24;41.5355;1798121580;V;C:680;P:674|E;1|K;680;1:2:180" and rails.com_niveis(a, z) == a and rails.com_niveis(t, None) == t
    assert rails.com_niveis(t.replace("80|E", "80;~|E"), {**z, "fm": None, "z": 27770}).startswith("NQHUB;2026-12-24;41.5579;1798121580;~;C:680;P:674;Z:27770|")


def t_atualizacao_ligada():
    from datetime import datetime, timezone
    import sessao
    u = lambda *a: datetime(2026, 12, *a, tzinfo=timezone.utc)
    h = {"day": "2026-12-28", "close_m": 1320}
    assert sessao.in_session(h, u(28, 3, 3), sessao.ESPERA) and not sessao.in_session(h, u(28, 3, 3))      # arranca de madrugada: fica à espera
    assert sessao.next_slot(u(28, 3, 3)) == u(28, 9, 43)
    assert sessao.next_slot(u(28, 15, 14)) == u(28, 15, 32) and sessao.next_slot(u(28, 15, 34)) == u(28, 15, 43)      # às 10:32 de Nova Iorque fecha o IB
    assert sessao.next_slot(u(28, 16, 14)) == u(28, 16, 43)
    assert sessao.falta_ligar(h, u(28, 12, 3), []) and not sessao.falta_ligar(h, u(28, 12, 3), [1])        # as notícias ligam-na se faltar
    assert sessao.falta_ligar({"day": "2026-12-24", "close_m": 1140}, u(28, 12, 3), [])                    # hub parado num dia antigo
    assert not sessao.falta_ligar({"day": "2026-12-28", "close_m": 1320}, u(25, 15, 0), [])                # feriado
    assert not sessao.falta_ligar(h, u(27, 15, 0), []) and not sessao.falta_ligar(h, u(28, 22, 0), [])     # domingo e depois do fecho


def t_tamanho_do_dia():
    M, D = hub.MODEL["mexe"], pd.bdate_range("2026-12-01", "2026-12-31")
    k = pd.Timestamp("2026-12-09")
    s = lambda v: pd.Series(float(v), index=D)
    f = pd.Series([28000.0 + 50 * (i % 2) for i in range(len(D))], index=D)
    sem = {"fomc": set(), "nfp": set(), "cpi": set()}
    x = mexe.extra(k, s(16), s(14), s(18), f, {**sem, "fomc": {"2026-12-09"}}, D, M)
    assert x[3:] == [1, 0, 0] and round(x[0], 3) == -.134
    assert mexe.extra(D[5], s(16), s(14), s(18), f, {**sem, "fomc": {"2026-12-09"}}, D, M)[4] == 1        # 8 de dezembro é a véspera
    assert mexe.extra(k, s(16), None, None, f, sem, D, M)[:2] == M["med"][:2]                              # sem VIX de 9 dias não rebenta
    a = lambda ev, v9=14: mexe.amplitude(925, 28000, 480, 400, 450, 16, 21, 28150, 27950, 2, mexe.extra(k, s(16), s(v9), s(18), f, {**sem, "fomc": ev}, D, M), M)
    calmo, fed, medo = a(set()), a({"2026-12-09"}), a(set(), 19)
    assert fed["exp"][2] > calmo["exp"][2] * 1.1 and medo["exp"][2] > calmo["exp"][2] * 1.1 and fed["pg"] > calmo["pg"] and medo["pp"] < calmo["pp"]
    assert calmo["exp"] == sorted(calmo["exp"]) and 0 <= calmo["pg"] + calmo["pp"] <= 100
    p = lambda ev: hub.predict(1200, 28000, 480, 400, 450, 16, 21, 28150, 27950, 2, mexe.ajusta(hub.MODEL["grid"], mexe.extra(k, s(16), s(14), s(18), f, {**sem, "fomc": ev}, D, M)))[0]
    assert 2 < p({"2026-12-09"}) / p(set()) < 2.6                                                          # às 14h de um dia da Fed ainda falta andar o dobro
    ev = mexe.eventos([{"t": "2027-01-27T19:00:00+00:00", "name": "Decisão da Fed"}, {"t": "2026-12-30T19:00:00+00:00", "name": "Atas da Fed"}], M)
    assert "2027-01-27" in ev["fomc"] and "2026-12-30" not in ev["fomc"]


def t_yahoo_vazio_repete():
    import types
    V, n, w = velas([28300] * 4), [], []
    real, dorme = sys.modules.get("yfinance"), hub.time.sleep
    sys.modules["yfinance"] = types.SimpleNamespace(download=lambda *a, **k: (n.append(1), V if len(n) > 1 else V.iloc[:0])[1])
    hub.time.sleep = w.append
    try:
        assert len(hub.yf_bars("NQ=F", "5d", "5m")) == 4 and len(n) == 2 and w == [3]
        sys.modules["yfinance"] = types.SimpleNamespace(download=lambda *a, **k: V.iloc[:0])
        try:
            hub.yf_bars("NQ=F", "5d", "5m")
            assert False, "devia avisar"
        except RuntimeError as e:
            assert "NQ=F" in str(e)
    finally:
        hub.time.sleep = dorme
        sys.modules.pop("yfinance") if real is None else sys.modules.update(yfinance=real)


def t_quando_mexe():
    import copy
    import quando as q
    assert [q.meia(h) for h in ("18:00", "00:00", "08:30", "09:30", "14:00", "16:30")] == [0, 12, 29, 31, 40, 45]
    assert [q.num(x) for x in ("0,2%", "-6K", "−0,1%", "55.4", "", None)] == [.2, -6, -.1, 55.4, None, None]
    B = json.load(open("docs/data/quando_base.json"))
    B["dias"] = {d: v for d, v in B["dias"].items() if d < "2027-01"}          # o teste não depende do dia em que corre
    B["ev"], B["agenda"] = {k: [r for r in v if r["d"] < "2027-01"] for k, v in B["ev"].items()}, []
    n, u = len(B["dias"]), len(B["ev"]["NFP"])
    i = pd.date_range("2027-01-07 18:00", periods=276, freq="5min", tz=NY)     # a sessão de sexta, dia de NFP
    p = [28000 + (200 if k >= 174 else 0) for k in range(276)]                 # às 08:30 salta 200 pontos e fica
    d5 = pd.DataFrame({"Open": p, "High": [x + 5 for x in p], "Low": [x - 5 for x in p], "Close": [x + 1 for x in p]}, index=i, dtype=float)
    d5["Open"] = d5.Open.where(d5.index != i[174], 28000)
    d5["Low"] = d5.Low.where(d5.index != i[174], 27990)
    d5["day"], d5["m"] = pd.Timestamp("2027-01-08"), [5 * k for k in range(276)]
    q.agenda(B, [{"t": "2027-01-08T13:30:00+00:00", "name": "Emprego (NFP)", "imp": 3, "f": "67K", "prev": "-6K"}, {"t": "2027-01-08T13:30:00+00:00", "name": "Taxa de desemprego", "imp": 3, "f": "4,1%", "prev": "4,0%"}])
    assert len(B["agenda"]) == 1
    meio = copy.deepcopy(B)
    q.junta(meio, d5, pd.Timestamp("2027-01-08"))                              # a sessão ainda aberta não entra
    assert len(meio["dias"]) == n and len(meio["agenda"]) == 1
    q.junta(B, d5, pd.Timestamp("2027-01-11"))
    r = B["ev"]["NFP"][-1]
    assert len(B["dias"]) == n + 1 and len(B["ev"]["NFP"]) == u + 1 and not B["agenda"]
    assert (r["d"], r["h"], r["f"], r["a"], r["r1"], r["n1"]) == ("2027-01-08", "08:30", 67, None, 215, 201)
    q.junta(B, d5, pd.Timestamp("2027-01-12"))                                 # correr outra vez não repete
    assert len(B["dias"]) == n + 1
    q.agenda(B, [{"t": "2027-02-05T13:30:00+00:00", "name": "Emprego (NFP)", "imp": 3, "f": "", "prev": "81K"}])
    q.anterior(B)
    assert B["ev"]["NFP"][-1]["a"] == 81
    c = q.conta(B)
    assert len(c["cols"]) == 11 and all(len(x["v"]) == q.N for x in c["cols"]) and c["n"] == len(c["ext"]) == n + 1
    v = {x["k"]: x["v"] for x in c["cols"]}
    assert v["CPI"][29] > 2.5 and v["Fed"][41] > 2.5 and abs(v["Ter"][29] - 1) < .3
    falha = d5[(d5.m < 900) | (d5.m >= 930)]                                   # faltam velas: o dia não conta
    B["dias"].pop("2027-01-08")
    q.junta(B, falha, pd.Timestamp("2027-01-11"))
    assert len(B["dias"]) == n


def passeio(n=2600, semente=4):
    """Velas de 5 minutos inventadas, só com as horas em que o NQ negoceia."""
    import numpy as np
    i = pd.date_range("2026-11-30 18:00", periods=n * 2, freq="5min", tz=NY)
    i = i[(i.hour != 17) & ~((i.day_of_week == 5) | ((i.day_of_week == 4) & (i.hour >= 17)) | ((i.day_of_week == 6) & (i.hour < 18)))][:n]
    g = np.random.default_rng(semente)
    c = 27800 + g.normal(0, 9, len(i)).cumsum()
    a = np.r_[27800, c[:-1]]
    d = pd.DataFrame({"Open": a, "High": np.maximum(a, c) + 4, "Low": np.minimum(a, c) - 4, "Close": c, "Volume": 1000.0}, index=i)
    return hub.tag(d)


def t_estrutura():
    import estrutura as e
    h, l = [10, 12, 20, 14, 9, 11, 18, 25, 22], [8, 10, 17, 9, 5, 8, 14, 20, 15]
    P = e.swings(h, l, 6)
    assert [p[2] for p in P] == [1, -1, 1, -1][:len(P)] or [p[2] for p in P][:3] == [-1, 1, -1]      # alterna topo e fundo
    assert all(a[2] != b[2] for a, b in zip(P, P[1:])) and P[-1][3] is None
    import tempfile
    d = passeio()
    dia = pd.Timestamp(d.day.iloc[-1])
    px = float(d.Close.iloc[-1])
    with tempfile.TemporaryDirectory() as o:
        r = e.run(d, px, pd.Timestamp("2026-12-11 12:00", tz=NY), dia, o)
        assert json.load(open(o + "/estrutura.json"))["day"] == str(dia.date())
    for v in r["v"].values():
        lo, hi = v["lo"], v["hi"]
        assert lo < hi and 0 <= v["pos"] <= 100 and lo <= v["va"]["val"] <= v["va"]["poc"] <= v["va"]["vah"] <= hi
        if v["lado"]:                                                                  # o nível protegido fica do lado de trás do último fecho
            assert (px - v["prot"]) * v["lado"] >= 0
    assert r["liq"]
    for s, v, t in r["liq"]:                                                           # por tirar quer dizer que nenhuma vela lá voltou
        x = d[d.index >= pd.Timestamp(t, unit="s", tz="UTC").tz_convert(NY) + pd.Timedelta(minutes=15)]
        assert (x.High.max() <= v + .25) if s > 0 else (x.Low.min() >= v - .25)


def t_max_pain():
    import estrutura as e
    q = pd.DataFrame([{"exp": x, "K": float(k), "sgn": s, "oi": o} for x in ("2026-12-30", "2026-12-31") for k, s, o in ((670, -1, 500), (680, -1, 100), (680, 1, 100), (690, 1, 500), (700, 1, 0))])
    r = e.opcoes(q, 40.0, "2026-12-31")
    assert r["exp"] == "2026-12-31" and r["pk"] == 680 and r["pain"] == 27200 and r["pcr"] == 1.0
    assert e.opcoes(None, 40.0, "2026-12-31") is None and e.opcoes(q, None, "2026-12-31") is None and e.opcoes(q, 40.0, "2027-01-04") is None


def t_dias():
    import tempfile
    import dias as g
    x = pd.DataFrame({"High": [101., 100.6, 104.], "Low": [100., 100.4, 100.], "Close": [100.5, 100.5, 102.], "Volume": [10., 1000., 100.]})
    p, v = g.dinheiro(x)
    assert abs(p - 100.5) <= .3 and v > 100000                                         # onde a vela pequena pôs o dinheiro
    assert g.dinheiro(x.assign(Volume=0)) is None
    A = g.agenda([["2026-12-01T13:30:00Z", "PPI"], ["2027-01-08T13:30:00Z", "Emprego"]], [{"t": "2027-01-13T13:30:00+00:00", "name": "Inflação subjacente (Core CPI) m/m", "imp": 3}, {"t": "2027-01-12T13:30:00+00:00", "name": "Outra", "imp": 3}], "2027-01-01")
    assert [a[1] for a in A] == ["Emprego", "CPI", "ISM", "Emprego"] and A[2][0] == "2027-02-01T15:00:00Z"   # as duas últimas vêm das datas do ano
    cpi = lambda t: [{"t": "2027-02-08T15:00:00+00:00", "name": "Outra", "imp": 2}, {"t": t, "name": "Inflação subjacente (Core CPI) m/m", "imp": 3}, {"t": "2027-02-12T15:00:00+00:00", "name": "Outra", "imp": 2}]
    A = g.agenda([["2027-02-11T13:30:00Z", "CPI"]], cpi("2027-02-10T13:30:00+00:00"), "2027-02-08")       # o CPI mudou de dia: fica só o novo
    assert [a for a in A if a[1] == "CPI"] == [["2027-02-10T13:30:00Z", "CPI"], ["2027-03-10T13:30:00Z", "CPI"]]
    assert ["2027-03-05T13:30:00Z", "Emprego"] in A and A[-1][0] < "2027-03-16"                            # o resto vem das datas do ano, até 35 dias
    import quando as w
    assert ["2027-03-17T18:00:00+00:00"] == [pd.Timestamp(e["t"]).tz_convert("UTC").isoformat() for e in w.ano([], pd.Timestamp("2027-03-16", tz=w.NY)) if e["name"] == "Decisão da Fed"][:1]
    d = passeio()
    dia = d.index[-1].date()
    q5 = (d[["Open", "High", "Low", "Close"]] / 40).assign(Volume=1000.)
    q = pd.DataFrame([{"exp": str(dia), "K": k, "sgn": s, "oi": 100 + i, "iv": .2} for i, k in enumerate(np.round(d.Close.iloc[-1] / 40) + np.arange(-8., 9.)) for s in (1., -1.)])
    with tempfile.TemporaryDirectory() as o:
        for h in ("08:00", "09:40", "12:00"):
            r = g.run(d, q5, q, 40., float(d.Close.iloc[-1]), pd.Timestamp(f"{dia} {h}", tz=NY), dia, [], [[1, 1., 2]], o)
        assert json.load(open(o + "/dias.json"))["liq"] == [[1, 1., 2]]
    u = r["d"][-1]
    assert u["d"] == str(dia) and u["fixo"] == 1 and abs(u["f"] - 40) < .01 and len(u["c"]["k"]) == 17 and len(r["d"]) <= g.SESSOES + 1
    for z in r["d"]:
        assert all(0 <= b[0] < 78 and b[3] <= min(b[1], b[4]) and b[2] >= max(b[1], b[4]) for b in z["b"])


def t_preco_em_direto_completa():
    import direto
    now = pd.Timestamp("2026-12-30 11:43", tz=NY)
    i = pd.date_range("2026-12-30 02:00", "2026-12-30 11:43", freq="1min", tz=NY)
    c = 27000 + np.cumsum(np.random.default_rng(3).normal(0, 3, len(i)))
    p = pd.DataFrame({"Open": c, "High": c + 2, "Low": c - 2, "Close": c, "Volume": 10.}, index=i)
    y = p[p.index <= now - pd.Timedelta(minutes=39)] * [1.01, 1.01, 1.01, 1.01, 5]          # o Yahoo parou às 11:04
    d, real = direto.completa(y, 1, now, {}, lambda iv, a, b: p[(p.index >= a) & (p.index <= b)])
    assert d.index[-1] == i[-1] and d.index.is_monotonic_increasing and not d.index.duplicated().any()
    assert abs(d.Close.iloc[-1] / c[-1] - 1.01) < 1e-4 and abs(d.Volume.iloc[-1] - 50) < 1 and real == y.index[-2] and list(d.columns) == list(y.columns)
    r = np.random.default_rng(4).normal(0, .01, len(i)) + 1
    assert direto.completa(y, 1, now, {}, lambda iv, a, b: p.mul(r, axis=0))[1] is None       # não andam juntos: fica como estava
    assert direto.completa(p, 1, now, {}, None)[1] is None                                       # está em dia: nem pergunta
    F = pd.Series(pd.to_datetime(["2026-12-29 16:00", "2026-12-30 16:00", "2026-12-31 16:00", "2027-01-04 16:00", "2027-01-05 16:00", "2027-01-06 16:00", "2027-01-07 16:00", "2027-01-08 16:00", "2027-01-11 16:00"]).tz_localize(NY),
                  index=pd.to_datetime(["2026-12-29", "2026-12-30", "2026-12-31", "2027-01-04", "2027-01-05", "2027-01-06", "2027-01-07", "2027-01-08", "2027-01-11"]))
    f = direto.feriados(F, now)
    assert f == {"2027-01-01": 0}
    a = lambda t: bool(direto.aberto(pd.DatetimeIndex([pd.Timestamp(t, tz=NY)]), f)[0])
    assert a("2026-12-31 16:30") and not a("2026-12-31 17:30") and not a("2026-12-31 19:00") and not a("2027-01-01 10:00") and a("2027-01-03 18:30")


def t_razao_do_dia():
    import direto
    i = pd.date_range("2026-12-31 04:00", "2026-12-31 08:43", freq="1min", tz=NY)
    q = pd.DataFrame({"Close": 666 + np.sin(np.arange(len(i)) / 30)}, index=i)
    n = q * 41.5
    now = i[-1]
    assert abs(direto.razao(n, q, now) - 41.5) < 1e-6
    assert direto.razao(n.iloc[:5], q, now) is None and direto.razao(n, q, now + pd.Timedelta(days=1)) is None
    assert direto.razao(n.mul(1 + np.random.default_rng(1).normal(0, .003, len(i)), axis=0), q, now) is None


def t_ib():
    import ib, tempfile
    i = pd.date_range("2026-12-30 09:30", "2026-12-30 15:55", freq="5min", tz=NY)
    c = np.r_[np.full(12, 100.), np.full(3, 100.5), np.full(15, 98.), np.full(48, 100.)]
    x = pd.DataFrame({"Open": c, "High": c + 1, "Low": c - 1, "Close": c, "m": 930 + 5 * np.arange(78)}, index=i)
    x.loc[i[1], ["High", "Low"]] = [102, 99]
    a = ib.mede(x)
    assert (a["h"], a["l"], a["f"], a["q"], a["dois"], a["am"], a["fim"]) == (102, 99, -1, 75, False, -1, 0) and a["p"] == 3
    x.loc[i[40], "High"] = 103
    assert ib.mede(x)["dois"] and ib.mede(x[x.m < 1000]) is None
    x["day"] = pd.Timestamp("2026-12-30")
    T = pd.DataFrame({"h": [101., 103.], "l": [97., 97.]}, index=pd.to_datetime(["2026-12-29", "2026-12-30"]))
    y = ib.run(x, T, pd.Timestamp("2026-12-30 12:00", tz=NY), pd.Timestamp("2026-12-30"), pd.Timestamp("2026-12-30 16:00", tz=NY), i[30], tempfile.mkdtemp())
    assert y["b"][0] == [y["abre"], 100, 101, 99, 100] and (y["ph"], y["pl"]) == (101, 97) and y["fecha"] - y["abre"] == 23400


def t_ib_da_abertura():
    import ib
    D = [pd.Timestamp(d) for d in ("2026-12-21", "2026-12-22", "2026-12-23", "2026-12-28", "2026-12-29", "2026-12-30", "2026-12-31")]
    V = []
    for d in D:
        i = pd.date_range(ib.abertura(d, NY), periods=276, freq="5min")
        c = np.r_[np.full(12, 100.), np.full(174, 120.), np.full(30, 95.), np.full(60, 130.)]        # sobe à noite, volta em NY AM, sobe à tarde
        V.append(pd.DataFrame({"Open": c, "High": c + 1, "Low": c - 1, "Close": c, "m": 5 * np.arange(276), "day": d}, index=i))
    x = pd.concat(V)
    a = ib.mede_dia(V[0])
    assert (a["h"], a["l"], a["s"], a["v"], a["r"]) == (101, 99, [1, -1, 1], True, 37) and ib.mede_dia(V[0].iloc[:200]) is None
    y = ib.dia(x, D, D[-1], NY, V[-1].index[100], 1380)
    assert y["abre"] == int(pd.Timestamp("2026-12-30 18:00", tz=NY).timestamp()) and y["fecha"] - y["abre"] == 23 * 3600 and y["adr"] == 37 and len(y["dias"]) == 6
    assert ib.abertura("2026-11-02", NY) == pd.Timestamp("2026-11-01 18:00", tz=NY)                   # mudança da hora


def t_ordens_da_abertura():
    import ordens
    u = lambda s: pd.Timestamp(s, tz=NY)
    assert ordens.soma([100, 399, 400, 3699, 3700, 99], [1e6, 0, 2e6, 0, 9e6, 9e6], [0, 5e5, 0, 3e6, 0, 0], 100)[:2] == [[1000, 500], [2000, 0]]
    assert ordens.soma([3699], [0], [3e6], 100)[11] == [0, 3000]
    assert ordens.alvo(u("2026-12-30 15:30"), {})[0] == "2026-12-31" and ordens.alvo(u("2026-12-30 18:02"), {})[1] == u("2026-12-30 18:00")
    assert ordens.alvo(u("2026-12-30 18:10"), {})[0] is None and ordens.alvo(u("2026-12-30 12:00"), {})[0] is None                    # tarde de mais; cedo de mais
    assert ordens.alvo(u("2026-12-31 17:00"), {"2027-01-01": 0})[0] is None and ordens.alvo(u("2027-01-01 17:00"), {})[0] is None      # feriado; sexta à noite
    assert ordens.alvo(u("2027-01-03 17:00"), {})[0] == "2027-01-04"
    k = "open_time,o\n" and "\n".join(",".join(map(str, [int(u("2026-12-30 18:00").timestamp() + 60 * i) * 1000, 1, 1, 1, 1, 5, 0, 3000, 9, 3, 2000, 0])) for i in range(-5, 65))
    assert ordens.da_binance(k, u("2026-12-30 18:00").timestamp()) == [[10, 5]] * 12


def t_maximos_pelo_qqq():
    import direto
    i = pd.date_range("2026-12-31 08:00", "2026-12-31 10:40", freq="1min", tz=NY)
    q = pd.DataFrame({"Open": 660., "High": 660.2, "Low": 659.8, "Close": 660 + np.sin(np.arange(len(i)) / 9) / 9}, index=i)
    d = pd.DataFrame({k: q[k] * 41.5 for k in ("Open", "High", "Low", "Close")})
    real = pd.Timestamp("2026-12-31 09:03", tz=NY)
    e = d.copy()
    e.loc[e.index > real] -= 20                                   # o contrato em direto anda 20 pontos ao lado
    a, k = direto.bolsa(e, 1, real, q)
    j = (a.index >= pd.Timestamp("2026-12-31 09:30", tz=NY)) & (a.index < a.index[-1])
    assert k == j.sum() and float((a.High - d.High)[j].abs().max()) <= .3 and a.loc[:real].equals(e.loc[:real])
    assert direto.bolsa(e, 1, real, q * np.linspace(1, 1.02, len(q))[:, None])[1] == 0      # não andam juntos: não mexe


def t_treino():
    import shutil, subprocess, tempfile
    import treino
    from vp import nos
    d = passeio()
    if "Volume" not in d:
        d["Volume"] = 100.0
    x = d[d.day == sorted(d.day.unique())[3]]
    n, t, y = x[["Close"]] / 1.002, x.index[(x.index.hour == 11) & (x.index.minute == 30)][0], x.copy()
    assert treino.contrato(x, n) is x                                                       # sem troca não mexe
    y.loc[y.index > t, ["Open", "High", "Low", "Close"]] *= 1.0104
    y.loc[t, ["High", "Close"]] *= 1.0104
    assert float((treino.contrato(y, n)[["Open", "High", "Low", "Close"]] - x[["Open", "High", "Low", "Close"]]).abs().max().max()) < 3
    D = sorted(d.day.unique())
    with tempfile.TemporaryDirectory() as o:
        L = treino.run(d, pd.Timestamp(D[-1]), o)
        assert L and L == sorted(L) and str(pd.Timestamp(D[-1]).date()) not in L            # a sessão aberta nunca entra
        if len(L) < 2 or not shutil.which("node"):
            return
        js = open("docs/treino.js", encoding="utf8").read() + """;var J=d=>JSON.parse(require('fs').readFileSync('%s/treino/'+d+'.json')),L=%s,H=L.map(J),D=H.pop(),o=tPacote(H,D,tMin('09:15'),{},'x');
        var A=D.v.filter(b=>b[0]+5<=915);console.log(JSON.stringify([o.preco===A[A.length-1][4],o.velas_15m_ny.length+o.depois.length,o.velas_15m_ny.at(-1)[0],o.depois[0][0],tNos(H[H.length-1].v),tPacote(H,D,5,{},''),tLx('2026-12-18','09:15'),tLx('2026-10-28','09:15')]))""" % (o, json.dumps(L))
        r = json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)
    assert r[0] and r[2] < "09:15" <= r[3] and r[5] is None and r[6:] == ["14:15", "13:15"], r   # nada de depois da hora em que se parou
    assert r[4] == nos(d[d.day == pd.Timestamp(L[-2])]), "HVN do site e do Python diferentes"


def t_ficheiros_do_site():
    for f in ("hub", "rails", "mercado", "calendar", "horas", "escada", "quando", "quando_base", "estrutura", "dias"):
        json.load(open(f"docs/data/{f}.json"))


def t_entrar():
    import shutil, subprocess
    if not shutil.which("node"):
        return
    c = "{e:27400,s:27360,a:27480,idm:1,bos:1,ext:1,bias:'Alta',hoje:{stop:false,L:0,m:[]},not:'',ruido:50,contas:[{nome:'A',falta:2000},{nome:'B',falta:900}],pct:20}"
    js = open("docs/entrar.js", encoding="utf8").read() + f";var x=o=>{{var r=eExame(Object.assign({c},o));return [r.v,r.c.map(k=>k.n).join('/')].join(' ')}};console.log(JSON.stringify([x({{}}),x({{bias:'Baixa'}}),x({{idm:0}}),x({{bos:0}}),x({{ext:0}}),x({{not:'CPI'}}),x({{hoje:{{stop:true,L:2,m:['2 perdas']}}}}),x({{s:27100}}),x({{a:27300}}),x({{pct:8}})]))"
    r = json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)
    assert r == ["sim 4/2", "metade 2/1"] + ["nao 0/0"] * 6 + ["falta ", "sim 1/0"], r
    L = [{"k": k, "name": k, "v": v, "p": p, "taken": False} for k, v, p in (("PDH", 27787.5, 23), ("PDL", 27267., 45), ("PWL", 27267., 45), ("ONH", 27500., 90), ("CW", 27600., 50))]
    js = "var W={},localStorage={getItem:k=>W[k]||null,setItem:(k,v)=>W[k]=v,removeItem:k=>delete W[k]},LIQ=['ONH','PDH','PDL','PWL'],pt=v=>String(Math.round(v)),dKey=()=>'2027-01-04';" + open("docs/plano.js", encoding="utf8").read() + ";" + open("docs/entrar.js", encoding="utf8").read() + """
;var c=cenarios({px:27471,stop:73,levels:%s}),x={e:27400,s:27440,a:27280,idm:1,bos:1,ext:1},j=eRegista(x,{c:[{nome:'A',n:3}],st:40,lado:'Short',v:'sim',av:[]}),f=eFecha(j,27441),D=JSON.parse(W.nqj).days;
console.log(JSON.stringify([c.map(q=>[q.bias,q.v.v,q.a.v]),c[0].v.n,f,eFalta({nome:'A',falta:2000,d:'2027-01-04',h:'00:00'},D),eFalta({nome:'B',falta:2000,d:'2027-01-04'},D).v,eFalta({nome:'A',falta:2000,d:'2027-01-05'},D).v,eFecha(['x','y'],1)]))""" % json.dumps(L)
    r = json.loads(subprocess.run(["node", "-e", js], capture_output=True, text=True, check=True).stdout)
    assert r == [[["Alta", 27267, 27787.5], ["Baixa", 27500, 27267]], ["PDL", "PWL"], {"p": -41, "pnl": -246}, {"v": 1754, "p": 246}, 2000, 2000, None], r


if __name__ == "__main__":
    n = 0
    for k, f in list(globals().items()):
        if k.startswith("t_"):
            f()
            n += 1
            print("passa", k[2:].replace("_", " "))
    print(n, "testes passaram")
