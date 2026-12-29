"""Quanto é que o dia deve mexer: amplitude da sessão de Nova Iorque (9:30 às 16:00) e o que está por trás.

O modelo e as tabelas estão no model.json ("mexe"), medidos em sessões de 2011 a 2026. Cada ano foi testado só com o que se sabia antes.
As mesmas seis variáveis (`extra`) também entram no modelo principal do hub, através de `ajusta`."""
import math
import numpy as np
import pandas as pd

NY = "America/New_York"
OPEN, CLOSE, PRE = 930, 1320, 925       # minutos desde as 18:00 NY
Q = np.linspace(0, 1, 101)
NOTICIA = {"fomc": ("Decisão da Fed", "Comunicado da Fed", "Conferência da Fed"), "nfp": ("Emprego (NFP)",), "cpi": ("Inflação (CPI)",)}
LOG = "mexe_log.json"


def eventos(ev, M):
    """{fomc, nfp, cpi: dias em que saem}. O calendário só tem esta semana; os dias mais antigos estão no modelo."""
    o = {k: set(v) for k, v in M["ev"].items()}
    for e in ev:
        for k, n in NOTICIA.items():
            if e["name"].startswith(n):
                o[k].add(str(pd.Timestamp(e["t"]).tz_convert(NY).date()))
    return o


def seguinte(day, dias):
    """A sessão a seguir a `day`."""
    x = [d for d in dias if d > day]
    return str(min(x).date()) if x else None


def antes(s, day):
    x = s[s.index < day] if s is not None else []
    return float(x.iloc[-1]) if len(x) else None


def extra(day, vix, v9, v3, fechos, ev, dias, M):
    """As seis variáveis do dia, com o que se sabia antes dele. O que faltar fica no valor médio do treino, para não mexer na conta."""
    a, b, c = antes(vix, day), antes(v9, day), antes(v3, day)
    f = fechos[fechos.index < day]
    d, s = str(day.date()), seguinte(day, dias)
    x = [math.log(b / a) if a and b else None, math.log(a / c) if a and c else None, math.log(f.iloc[-1] / f.iloc[-2]) if len(f) > 1 else None,
         float(d in ev["fomc"]), float(s in ev["fomc"]), float(d in ev["nfp"])]
    return [m if v is None or not math.isfinite(v) else v for v, m in zip(x, M["med"])]


def ajusta(grid, x):
    """O mesmo modelo com a parte destas variáveis já somada: não dependem do preço nem da hora, e assim o site não precisa de as conhecer."""
    return {t: {**{k: v for k, v in g.items() if k != "e"}, "b0": g["b0"] + sum(a * b for a, b in zip(g["e"], x))} for t, g in grid.items()}


def amplitude(m, p, R, r1, r5, vix, vxn, hs, ls, wd, x, M):
    """Amplitude prevista da sessão e as probabilidades de um dia grande e de um dia parado."""
    g = M["rth"][str(max([k for k in map(int, M["rth"]) if k <= max(m, 180)] or [min(map(int, M["rth"]))]))]
    v = [math.log(R / p), math.log(r1 / p), math.log(r5 / p), math.log(vix / 100), math.log(vxn / 100), math.log(max(hs - ls, p * 5e-4) / p), wd == 0, wd == 4, *x]
    r = math.exp(g["b0"] + sum(a * float(b) for a, b in zip(g["b"], v))) * p
    f = lambda lim: float(np.interp(lim * R / r, g["qe"], Q))
    return {"exp": [round(r * float(np.interp(q, Q, g["qe"]))) for q in (.1, .25, .5, .75, .9)], "pg": round((1 - f(M["grande"])) * 100), "pp": round(f(M["parado"]) * 100)}


def linha(k, v, M, **o):
    t = M["sinais"][k]
    i = sum(v > z for z in t["lim"])
    n, med, g, p = t["t"][i]
    return {"k": k, "v": round(v, 2), "n": n, "med": med, "g": g, "p": p, **o}


def sinais(p, R, r1, hs, ls, vix, vxn, v9, v3, ret, day, ev, dias, M):
    d, s = str(day.date()), seguinte(day, dias)
    L = [linha("noite", (hs - ls) / R, M, pts=round(hs - ls)), linha("vxn", p * vxn / 100 / 252 ** .5 / R, M, pts=round(p * vxn / 100 / 252 ** .5), idx=round(vxn, 1))]
    if v9:
        L.append(linha("v9", v9 / vix, M, idx=round(v9, 1), vix=round(vix, 1)))
    if v3:
        L.append(linha("v3", vix / v3, M, idx=round(v3, 1), vix=round(vix, 1)))
    L += [linha("ontem", r1 / R, M, pts=round(r1)), linha("fecho", (math.exp(ret) - 1) * 100, M)]
    q = "fomc" if d in ev["fomc"] else "nfp" if d in ev["nfp"] else "cpi" if d in ev["cpi"] else "fomc1" if s in ev["fomc"] else "nada"
    n, med, g, pp = M["sinais"]["noticia"][q]
    return L + [{"k": "noticia", "q": q, "n": n, "med": med, "g": g, "p": pp}]


def estimativa(d5, T, k, m, vix, vxn, v9, v3, ev, dias, M):
    """O que se sabia no dia k ao minuto m, sempre antes da abertura."""
    h = T[T.index < k].tail(20)
    s = d5[(d5.day == k) & (d5.m < min(m, PRE))]
    if len(h) < 20 or len(s) < 6:
        return None
    a = h.h - h.l
    p, hs, ls = float(s.Close.iloc[-1]), float(s.High.max()), float(s.Low.min())
    R, r1, r5 = float(a.mean()), float(a.iloc[-1]), float(a.tail(5).mean())
    x = extra(k, vix, v9, v3, T.c, ev, dias, M)
    e = amplitude(min(m, PRE), p, R, r1, r5, antes(vix, k), antes(vxn, k), hs, ls, k.weekday(), x, M)
    return {"R": round(R), **e, "sin": sinais(p, R, r1, hs, ls, antes(vix, k), antes(vxn, k), antes(v9, k), antes(v3, k), x[2], k, ev, dias, M)}


def veredito(e):
    return "mexido" if e["pg"] >= 35 else "parado" if e["pp"] >= 35 else "normal"


def registo(log, d5, T, day, vix, vxn, v9, v3, ev, dias, curtos, M):
    """Uma linha por sessão fechada depois do treino: o que se previa às 9:25 e o que andou."""
    tem = {r["d"] for r in log}
    for k in T.index:
        d = str(k.date())
        if d in tem or k <= pd.Timestamp("2026-11-13") or k >= day or k in curtos:
            continue
        e = estimativa(d5, T, k, PRE, vix, vxn, v9, v3, ev, dias, M)
        if e:
            log.append({"d": d, "v": veredito(e), "exp": e["exp"], "pg": e["pg"], "pp": e["pp"], "R": e["R"], "real": round(float(T.h[k] - T.l[k]))})
    return sorted(log, key=lambda r: r["d"])


def run(d5, T, day, m, close_m, vix, vxn, v9, v3, ev, dias, curtos, log, M, testes):
    """Dados da secção "Vai mexer muito?". Depois da abertura fica a estimativa das 9:25: o dia já não a muda."""
    e = estimativa(d5, T, day, m, vix, vxn, v9, v3, ev, dias, M)
    if not e:
        return None, log
    log = registo(log, d5, T, day, vix, vxn, v9, v3, ev, dias, curtos, M)
    s = d5[(d5.day == day) & (d5.m >= OPEN) & (d5.m < close_m)]
    h = T[T.index < day].tail(20)
    u = log[-30:]
    return {**e, "v": veredito(e), "curto": close_m < CLOSE, "fixo": m >= OPEN, "real": round(float(s.High.max() - s.Low.min())) if len(s) else None, "fim": m >= close_m - 5,
            "grande": round(M["grande"] * e["R"]), "parado": round(M["parado"] * e["R"]), "base": M["base"], "dias": [[str(i.date()), round(float(a - b))] for i, a, b in zip(h.index, h.h, h.l)],
            "reg": {"n": len(u), "de": u[0]["d"], "dentro": sum(r["exp"][0] <= r["real"] <= r["exp"][4] for r in u)} if len(u) >= 10 else None,
            "vix": M["sinais"]["vix"]["t"], "test": testes["mexe"]}, log
