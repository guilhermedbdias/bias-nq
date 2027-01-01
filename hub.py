"""Motor do NQ Hub: corre tudo de uma vez e grava docs/data/hub.json (mais tv_levels.txt e o registo).

Bias = que liquidez é tomada primeiro (cima ou baixo), com probabilidade. O modelo (model.json) foi treinado
com velas de 1 minuto de 2011 a 2026 e testado sempre em anos que não viu."""
import json, math, os, re, sys, time, traceback
from datetime import datetime, timedelta, timezone
import numpy as np
import pandas as pd

import mexe

NY = "America/New_York"
LX = "Europe/Lisbon"
OUT = "docs/data"
OPEN, CLOSE = 930, 1320          # minutos desde as 18:00 NY: 9:30 e 16:00
MODEL = json.load(open("model.json"))
Q = np.linspace(0, 1, 101)
MIN_DIST = 0.08                  # distância mínima (em amplitudes previstas) para um nível contar no bias
SIDE = 0.60                      # abaixo disto o bias fica "dividido"


# ------------------------------------------------------------------ dados
def yf_bars(t, period, interval, **k):
    import yfinance as yf
    for i in range(3):               # às vezes o Yahoo responde vazio a um pedido solto
        d = yf.download(t, period=period, interval=interval, auto_adjust=True, progress=False, **k)
        if isinstance(d.columns, pd.MultiIndex):
            d.columns = d.columns.get_level_values(0)
        if "Close" in d and d.Close.notna().any():
            break
        if i == 2:
            raise RuntimeError(f"o Yahoo não deu {t} {period} {interval}")
        time.sleep(3 + 5 * i)
    d = d.dropna(subset=["Close"])
    if interval[-1] in "mh":
        d.index = d.index.tz_convert(NY)
    else:
        d.index = pd.to_datetime(d.index).tz_localize(None)
    return d


def limpa(d, ref=None, lim=0.015):
    """Tira preços falsos do Yahoo: um pavio com mais de 1,5% que as velas ao lado não confirmam.
    Com a bolsa aberta, pergunta-se ao índice (ref). Se ele também lá foi, o pavio é verdadeiro e fica."""
    d = d.copy()
    o, h, l, c = (d[k].to_numpy(dtype=float, copy=True) for k in ("Open", "High", "Low", "Close"))
    r = None if ref is None else ref.reindex(d.index)
    fora = []
    for i in range(1, len(d) - 1):
        if (d.index[i] - d.index[i - 1]).total_seconds() > 4000:
            continue                                   # abertura de domingo: o salto é real
        abre = o[i]
        if abs(o[i] / c[i - 1] - 1) > lim and abs(c[i] / c[i - 1] - 1) < lim / 2:
            abre = c[i - 1]
        topo, chao = max(abre, c[i], c[i - 1], o[i + 1]), min(abre, c[i], c[i - 1], o[i + 1])
        cima, baixo = h[i] / topo - 1, 1 - l[i] / chao
        if max(cima, baixo) <= lim:
            continue
        if r is not None and r.High.iloc[i] == r.High.iloc[i]:
            x = r.iloc[i]
            if max(x.High / max(x.Open, x.Close) - 1, 1 - x.Low / min(x.Open, x.Close)) > lim / 2:
                continue
        fora.append((d.index[i], h[i] if cima > lim else l[i]))
        o[i] = abre
        if cima > lim:
            h[i] = topo
        if baixo > lim:
            l[i] = chao
    d["Open"], d["High"], d["Low"] = o, h, l
    return d, fora


def tag(d):
    """acrescenta sessão (dia CME) e minuto desde as 18:00 NY."""
    loc = d.index.tz_localize(None) + pd.Timedelta(hours=6)
    d = d.copy()
    d["day"] = loc.normalize()
    d["m"] = ((loc - pd.DatetimeIndex(d["day"])).total_seconds() // 60).astype(int)
    return d


def unroll(nq, ndx):
    """Junta contratos: quando a base NQ/NDX salta de um dia para o outro, ajusta as velas anteriores. Devolve (velas, base por dia)."""
    j = nq[["Close"]].join(ndx[["Close"]].rename(columns={"Close": "Closex"}), how="inner")
    j = j[(j.index.hour * 60 + j.index.minute).to_series(index=j.index).between(600, 950)]
    b = (j.Close / j.Closex).groupby(j.index.tz_localize(None).normalize()).median()
    d, rolls = nq.copy(), []
    for i in range(1, len(b)):
        k = b.iloc[i] / b.iloc[i - 1]
        if abs(k - 1) > 0.004:
            rolls.append({"d": str(b.index[i].date()), "pts": round(float((b.iloc[i] - b.iloc[i - 1]) * j.Closex.iloc[-1]))})
            m = d["day"] < b.index[i]
            for c in ("Open", "High", "Low", "Close"):
                d.loc[m, c] *= k
    return d, b, rolls


def aberturas(d5, dia):
    """O Yahoo às vezes falha as primeiras velas da sessão, sobretudo ao domingo, e a abertura sai errada.
    A vela diária traz a abertura certa. Só se usa se o máximo ou o mínimo do dia forem iguais nos dois lados (mesmo contrato).
    Quando faltam velas no início, o máximo e o mínimo também podem estar lá."""
    d5 = d5.copy()
    igual = lambda a, b: abs(a / b - 1) < 1e-4
    for k, x in d5.groupby("day"):
        if k not in dia.index:
            continue
        y, i = dia.loc[k], x.index[0]
        o, h, l = float(y.Open), float(x.High.iloc[0]), float(x.Low.iloc[0])
        if not (igual(x.High.max(), y.High) or igual(x.Low.min(), y.Low)) or abs(o / x.Open.iloc[0] - 1) > .015:
            continue
        h, l = max(o, h), min(o, l)
        if 0 < x.m.iloc[0] <= 30:                      # o extremo do dia não está em nenhuma vela: ficou nas que faltam
            if y.High > x.High.max() * 1.0001 and y.High < o * 1.01:
                h = max(h, float(y.High))
            if y.Low < x.Low.min() * .9999 and y.Low > o * .99:
                l = min(l, float(y.Low))
        d5.loc[i, ["Open", "High", "Low"]] = [o, h, l]
    return d5


def schedule(now):
    """Próxima sessão regular ainda não terminada e a anterior, com o fecho (há dias curtos)."""
    import pandas_market_calendars as mc
    s = mc.get_calendar("NYSE").schedule((now - timedelta(days=12)).date(), (now + timedelta(days=12)).date())
    s = s.tz_localize(None) if s.index.tz is not None else s
    close = s["market_close"].dt.tz_convert(NY)
    nxt = s[close > now].index[0]
    return nxt, close[nxt], s[s.index < nxt].index[-1], close


def vol_agora(fecho):
    """VIX, VXN e VIX a 3 meses deste momento e a diferença para o último fecho (o Yahoo dá-os com alguns minutos de atraso).
    É só para mostrar: o modelo foi treinado com o fecho da véspera e continua a usá-lo."""
    o = {}
    for k, s in (("vix", "^VIX"), ("vxn", "^VXN"), ("v3", "^VIX3M")):
        try:
            c = yf_bars(s, "5d", "5m", prepost=True)["Close"]
            o[k] = (float(c.iloc[-1]), c.index[-1])
        except Exception as e:
            print("volatilidade:", s, repr(e)[:120])
    if "vix" not in o:
        return None
    r = {"t": o["vix"][1].tz_convert("UTC").isoformat(), "vix": round(o["vix"][0], 2), "vix_d": round(o["vix"][0] - fecho["vix"], 2)}
    if "vxn" in o and o["vxn"][1].date() == o["vix"][1].date():
        r |= {"vxn": round(o["vxn"][0], 2), "vxn_d": round(o["vxn"][0] - fecho["vxn"], 2)}
    if "v3" in o and o["v3"][1].date() == o["vix"][1].date():
        r["term"] = round(o["vix"][0] / o["v3"][0], 2)
    return r


# ------------------------------------------------------------------ níveis e modelo
def tpo(h, l, nb=60):
    lo, hi = l.min(), h.max()
    st = (hi - lo) / nb
    v = np.zeros(nb + 1)
    for a, b in zip(((l - lo) / st).astype(int), ((h - lo) / st).astype(int)):
        v[a:b + 1] += 1
    v = v[:nb]
    p = a = b = int(v.argmax())
    acc, T = v[p], v.sum() * 0.7
    while acc < T:
        u = v[b + 1] if b + 1 < nb else -1
        w = v[a - 1] if a > 0 else -1
        if u < 0 and w < 0:
            break
        if u >= w:
            b += 1; acc += u
        else:
            a -= 1; acc += w
    return lo + (p + .5) * st, lo + (b + 1) * st, lo + a * st


def rth_table(d5):
    r = d5[(d5.m >= OPEN) & (d5.m < CLOSE)]
    g = r.groupby("day").agg(o=("Open", "first"), h=("High", "max"), l=("Low", "min"), c=("Close", "last"), n=("Close", "size"))
    return g[g.n >= 36]


def grid_t(m, close_m=CLOSE):
    """hora do modelo a usar; em dias curtos usa a hora com o mesmo tempo até ao fecho."""
    m = m + (CLOSE - close_m)
    ks = sorted(int(k) for k in MODEL["grid"])
    return max([k for k in ks if k <= max(m, ks[0])])


def predict(t, p, R, r1, r5, vix, vxn, hs, ls, wd, G):
    """G é o modelo já ajustado ao dia (mexe.ajusta)."""
    g = G[str(t)]
    x = [math.log(R / p), math.log(r1 / p), math.log(r5 / p), math.log(vix / 100), math.log(vxn / 100), math.log(max(hs - ls, p * 5e-4) / p), wd == 0, wd == 4]
    rh = math.exp(g["b0"] + sum(a * float(b) for a, b in zip(g["b"], x))) * p
    return rh, g


def p_touch(v, p, rh, g):
    z = (v - p) / rh
    q = g["qu"] if z > 0 else g["qd"]
    return float(1 - np.interp(abs(z), q, Q))


NAMES = {"ONH": "Máx. overnight", "ONL": "Mín. overnight", "HOD": "Máx. da sessão", "LOD": "Mín. da sessão", "ASH": "Máx. Ásia", "ASL": "Mín. Ásia", "LOH": "Máx. Londres", "LOL": "Mín. Londres",
         "PDH": "PDH", "PDL": "PDL", "PDC": "Fecho de ontem", "POC": "POC de ontem", "VAH": "VAH de ontem", "VAL": "VAL de ontem", "PWH": "PWH", "PWL": "PWL",
         "H5": "Máx. 5 dias", "L5": "Mín. 5 dias", "H20": "Máx. 20 dias", "L20": "Mín. 20 dias", "WOPEN": "Abertura da semana", "DOPEN": "Abertura do dia", "MOPEN": "Abertura 00h NY", "CW": "Call wall", "PW": "Put wall", "ZG": "Zero gamma", "GX": "Gamma alto"}
GROUP = {"PDH": "ontem", "PDL": "ontem", "PDC": "ontem", "POC": "perfil", "VAH": "perfil", "VAL": "perfil", "PWH": "semana", "PWL": "semana", "H5": "semana", "L5": "semana", "H20": "semana", "L20": "semana", "WOPEN": "semana", "CW": "gamma", "PW": "gamma", "ZG": "gamma", "GX": "gamma"}
LIQ = ("ONH", "ONL", "HOD", "LOD", "PDH", "PDL", "PWH", "PWL", "H5", "L5", "H20", "L20")


def levels_at(d5, d1, day, prev, m1=None):
    """Níveis conhecidos na sessão `day` até ao minuto m1 (exclusive). Devolve {código: (preço, minuto em que ficou definido)}."""
    s = d5[d5.day == day]
    if m1 is not None:
        s = s[s.m < m1]
    L = {}
    pr = d5[(d5.day == prev) & (d5.m >= OPEN) & (d5.m < CLOSE)]
    p1 = d1[(d1.day == prev) & (d1.m >= OPEN) & (d1.m < CLOSE)] if d1 is not None else pr
    if len(p1) < 200:
        p1 = pr
    L["PDH"], L["PDL"], L["PDC"] = (float(pr.High.max()), -1), (float(pr.Low.min()), -1), (float(pr.Close.iloc[-1]), -1)
    for k, v in zip(("POC", "VAH", "VAL"), tpo(p1.High.values, p1.Low.values)):
        L[k] = (float(v), -1)
    wk = d5["day"].dt.to_period("W")
    w = d5[wk == day.to_period("W") - 1]
    if len(w):
        L["PWH"], L["PWL"] = (float(w.High.max()), -1), (float(w.Low.min()), -1)
    w = d5[(wk == day.to_period("W")) & (d5.day <= day)]
    if len(w) and day.weekday() > 0:
        L["WOPEN"] = (float(w.Open.iloc[0]), -1)
    past = [k for k in sorted(d5["day"].unique()) if k < day and k <= prev]
    for n, hi, lo in ((5, "H5", "L5"), (20, "H20", "L20")):
        w = d5[d5["day"].isin(past[-n:])]
        a, b = float(w.High.max()), float(w.Low.min())
        if all(abs(a - v[0]) > 1 for v in L.values()):
            L[hi] = (a, -1)
        if all(abs(b - v[0]) > 1 for v in L.values()):
            L[lo] = (b, -1)
    if len(s):
        L["DOPEN"] = (float(s.Open.iloc[0]), 0)
        x = s[s.m >= 360]
        if len(x):
            L["MOPEN"] = (float(x.Open.iloc[0]), 360)
        last = int(s.m.max()) + 5
        for a, b, hi, lo in ((60, 480, "ASH", "ASL"), (480, 840, "LOH", "LOL"), (0, OPEN, "ONH", "ONL")):
            x = s[(s.m >= a) & (s.m < b)]
            if len(x) and last > a:
                e = min(b, last)
                L[hi], L[lo] = (float(x.High.max()), e), (float(x.Low.min()), e)
        if last > OPEN:
            L["HOD"], L["LOD"] = (float(s.High.max()), last), (float(s.Low.min()), last)
    return L


def pick(L, p, rh, g, early=False):
    """Par principal: extremos da sessão; se o preço estiver colado a um deles, PDH/PDL; senão a liquidez livre mais próxima
    de cada lado, desde que as duas estejam ao alcance hoje."""
    ok = lambda u, d: u in L and d in L and (L[u][0] - p) > MIN_DIST * rh and (p - L[d][0]) > MIN_DIST * rh
    pairs = [("HOD", "LOD")] if "HOD" in L else [("ONH", "ONL")]
    pairs.insert(0 if early else 1, ("PDH", "PDL"))   # antes das 7h de Lisboa a noite ainda mal tem extremos
    for u, d in pairs:
        if ok(u, d):
            return u, d
    ups = [k for k in LIQ if k in L and L[k][0] - p > MIN_DIST * rh]
    dns = [k for k in LIQ if k in L and p - L[k][0] > MIN_DIST * rh]
    if ups and dns:
        u, d = min(ups, key=lambda k: L[k][0]), max(dns, key=lambda k: L[k][0])
        if min(p_touch(L[u][0], p, rh, g), p_touch(L[d][0], p, rh, g)) >= .1:
            return u, d
    return None


def lado(a, b, rh, w):
    """Probabilidade de tomar o de cima (a pontos) antes do de baixo (b pontos). Conta a distância e o que ainda falta andar:
    a meio da sessão já não há tempo para o mais longe, e só a distância dava números baixos de mais."""
    x = min(max(b / (a + b), .004), .996)
    return 1 / (1 + math.exp(-(w[0] * math.log(x / (1 - x)) + w[1] * min(max((b - a) / rh, -4), 4))))


def side(L, u, d, p, rh, g):
    return lado(L[u][0] - p, p - L[d][0], rh, g["fs"])


def call(L, p, rh, g, early=False):
    """O bias, num dicionário."""
    k = pick(L, p, rh, g, early)
    if not k:
        return None
    u, d = k
    up = side(L, u, d, p, rh, g)
    if max(p_touch(L[u][0], p, rh, g), p_touch(L[d][0], p, rh, g)) < .3:      # perto do fecho já nenhum lado está ao alcance
        return None
    s = "cima" if up >= SIDE else "baixo" if up <= 1 - SIDE else "dividido"
    c = {"side": s, "p": round(max(up, 1 - up) * 100), "p_up": round(up * 100),
         "up": {"k": u, "name": NAMES[u], "v": L[u][0], "touch": round(p_touch(L[u][0], p, rh, g) * 100)},
         "dn": {"k": d, "name": NAMES[d], "v": L[d][0], "touch": round(p_touch(L[d][0], p, rh, g) * 100)}}
    if (u, d) != ("PDH", "PDL") and L["PDL"][0] < p < L["PDH"][0]:
        c["pd"] = round(side(L, "PDH", "PDL", p, rh, g) * 100)
        c["agree"] = None if s == "dividido" or 40 < c["pd"] < 60 else (c["pd"] > 50) == (s == "cima")
    return c


# ------------------------------------------------------------------ PO3 e OHLC da semana e do dia
def velas(d5, chave):
    """[início, abertura, máximo, mínimo, fecho, 1 se fez primeiro o low (OLHC)] por período."""
    o = []
    for k, x in d5.groupby(chave):
        h, l = x.High.values, x.Low.values
        o.append((k, [str(x["day"].iloc[0].date()), rounded(x.Open.iloc[0]), rounded(h.max()), rounded(l.min()), rounded(x.Close.iloc[-1]), int(l.argmin() < h.argmax())]))
    return o


def po3_conta(z, p, rh, g):
    """Probabilidades da semana e do dia para o preço p. A mesma conta está no app.js (po3Conta)."""
    P, R, o = MODEL["po3"], z["R"], {}
    sg = lambda x: 1 / (1 + math.exp(-min(max(x, -30), 30)))
    pc = lambda x: round(min(max(x, .01), .99) * 100)
    w, pw = z["w"], z["pw"]
    if w:
        hi, lo, op, t = max(w[2], p), min(w[3], p), w[1], z["m"]
        T = (1 + .35 * (930 - t) / 930 if t < 930 else max((1320 - t) / 390, .02)) + 1.35 * z["resta"]
        x = [1, math.log(T), math.log(T) ** 2, math.log(z["r5"] / R), math.log(p / R * z["vxn"] / 100 / 252 ** .5), math.log(max((hi - lo) / R, .05)), math.log(max(z["r1"] / R, .1))]
        rw = R * math.exp(sum(a * b for a, b in zip(P["b"], x)))
        toca = lambda d, q: 1. if d <= 0 else float(1 - np.interp(d / rw, P[q], Q))
        k = min(max((p - op) / rw, -3), 3)
        o["w"] = {"p": pc(sg(P["c"][0] + P["c"][1] * k + P["c"][2] * k ** 3 + P["c"][3] * min((hi - op) / rw, 4))), "h": pc(1 - toca(hi - p, "qu")), "l": pc(1 - toca(p - lo, "qd"))}
        if pw and hi < pw[2] and lo > pw[3]:
            o["w"] |= {"pw": pc(lado(pw[2] - p, p - pw[3], rw, P["pw"])), "th": pc(toca(pw[2] - p, "qu")), "tl": pc(toca(p - pw[3], "qd"))}
    d = z["d"]
    if d:
        hi, lo = max(d[2], p), min(d[3], p)
        f = lambda op, c: pc(sg(c[0] + c[1] * min(max((p - op) / rh, -3), 3) + c[2] * min(max((p - op) / rh, -3), 3) ** 3))
        o["d"] = {"p": f(d[1], P["c18"]), "h": pc(1 - p_touch(hi, p, rh, g) if hi > p else 0), "l": pc(1 - p_touch(lo, p, rh, g) if lo < p else 0)}
        if z["mo"]:
            o["d"]["p0"] = f(z["mo"], P["c00"])
    return o


def po3(d5, day, p, m, R, r1, r5, vxn, L, sessoes, rh, g):
    """O que a página precisa: velas da semana e do dia, semana passada e as contas."""
    sem = velas(d5, d5["day"].dt.to_period("W"))
    dia = velas(d5[d5["day"] <= day], "day")
    esta, falta = day.to_period("W"), [k for k in sessoes if k > day and k.to_period("W") == day.to_period("W")]
    ant = [v for k, v in sem if k < esta][1:]          # a primeira semana dos 60 dias vem cortada
    agora = [v for k, v in sem if k == esta]
    hoje = [v for k, v in dia if k == day]
    z = {"R": R, "r1": r1, "r5": r5, "vxn": vxn, "m": m, "resta": len(falta), "fim": str((falta[-1] if falta else day).date()), "w": agora[0] if agora else None, "pw": ant[-1] if ant else None,
         "d": hoje[0] if hoje else None, "mo": rounded(L["MOPEN"][0]) if "MOPEN" in L else None, "ws": ant[-8:], "ds": [v for k, v in dia if k < day][-8:]}
    return z | {"p": po3_conta(z, p, rh, g)}


def po3_registo(log, z, d5, day, m, px, fase):
    """Guarda o que disse antes da abertura e, com a semana e o dia fechados, o que aconteceu."""
    if fase == "pre" and 780 <= m < OPEN and z["p"].get("w") and z["p"].get("d"):
        log[str(day.date())] = {"px": rounded(px), "w": z["p"]["w"], "d": z["p"]["d"], "wo": z["w"][1], "wh": z["w"][2], "wl": z["w"][3], "do": z["d"][1], "resta": z["resta"]}
    for k, r in log.items():
        t = pd.Timestamp(k)
        x = d5[(d5.day == t) & (d5.m < CLOSE)]
        if "dc" not in r and t < day and len(x) and x.m.max() >= CLOSE - 10:
            r["dc"] = int(x.Close.iloc[-1] > r["do"])
        s = d5[(d5["day"].dt.to_period("W") == t.to_period("W")) & (d5["day"] >= t) & (d5.m < CLOSE)]
        if "wc" not in r and t.to_period("W") < day.to_period("W") and len(s):
            s = s[(s["day"] > t) | (s.m >= OPEN)]
            r |= {"wc": int(s.Close.iloc[-1] > r["wo"]), "hf": int(s.High.max() <= r["wh"]), "lf": int(s.Low.min() >= r["wl"])} if len(s) else {}
    return dict(sorted(log.items())[-260:])


def zone(lv, px, rh):
    """Junta níveis a menos de 6% da amplitude prevista uns dos outros."""
    out = []
    for z in lv:
        if out and out[-1]["lo"] - z["v"] <= .06 * rh and (out[-1]["lo"] > px) == (z["v"] > px) and out[-1]["hi"] - z["v"] <= .14 * rh:
            out[-1]["lo"] = z["v"]
            out[-1]["k"].append(z["k"])
            out[-1]["m"].append(z)
        else:
            out.append({"hi": z["v"], "lo": z["v"], "k": [z["k"]], "m": [z]})
    r = []
    for z in out:
        near = min(z["m"], key=lambda a: abs(a["v"] - px))
        r.append({"hi": z["hi"], "lo": z["lo"], "k": z["k"], "names": [a["name"] for a in z["m"]], "p": near["p"], "d": round(near["v"] - px), "taken": all(a["taken"] for a in z["m"]),
                  "gamma": any(a["g"] == "gamma" for a in z["m"]), "here": z["lo"] - .04 * rh <= px <= z["hi"] + .04 * rh})
    return r


# ------------------------------------------------------------------ registo (o que o hub disse e o que aconteceu)
def first_taken(x, u, d):
    a, b = np.flatnonzero(x.High.values >= u), np.flatnonzero(x.Low.values <= d)
    a, b = a[0] if len(a) else 10**6, b[0] if len(b) else 10**6
    return None if a == b == 10**6 else "ambos" if a == b else "cima" if a < b else "baixo"


def reaction(x, v, p, R):
    """1 = segurou (voltou 0,15 amplitudes antes de passar 0,15), 0 = rompeu, None = sem toque ou sem decisão."""
    up = v > p
    h, l = x.High.values, x.Low.values
    i = np.flatnonzero(h >= v if up else l <= v)
    if not len(i):
        return None, False
    h, l = h[i[0]:], l[i[0]:]
    bad = np.flatnonzero((h - v if up else v - l) >= .15 * R)
    fav = (v - l if up else h - v).copy()
    fav[0] = 0
    good = np.flatnonzero(fav >= .15 * R)
    a, b = bad[0] if len(bad) else 10**6, good[0] if len(good) else 10**6
    return (None if a == b else int(b < a)), True


def grade(c, d1):
    """Compara uma chamada guardada com o que o preço fez até às 16:00 NY."""
    day = pd.Timestamp(c["d"])
    x = d1[(d1.day == day) & (d1.m >= c["m"]) & (d1.m < CLOSE)]
    if len(x) < 30 or x.m.max() < CLOSE - 10:
        return None
    r = {"d": c["d"], "m": c["m"], "px": c["px"], "side": c["side"], "p": c["p"], "up": c["up"], "dn": c["dn"], "src": c.get("src", "direto"),
         "first": first_taken(x, c["up"][1], c["dn"][1]), "range": round(float(x.High.max() - x.Low.min())), "exp": c["exp"]}
    r["hit"] = None if c["side"] == "dividido" or r["first"] in (None, "ambos") else int(r["first"] == c["side"])
    r["lv"] = []
    for k, v, pt in c["lv"]:
        b, t = reaction(x, v, c["px"], c["R"])
        r["lv"].append([k, round(v), pt, int(t), b])
    return r


# ------------------------------------------------------------------ calendário
EV = {"CPI": "Inflação (CPI)", "Core CPI": "Inflação subjacente (Core CPI)", "PPI": "Preços no produtor (PPI)", "Core PPI": "PPI subjacente", "Non-Farm Employment Change": "Emprego (NFP)", "Unemployment Rate": "Taxa de desemprego",
      "Unemployment Claims": "Pedidos de subsídio de desemprego", "Federal Funds Rate": "Decisão da Fed", "FOMC Statement": "Comunicado da Fed", "FOMC Press Conference": "Conferência da Fed", "FOMC Meeting Minutes": "Atas da Fed",
      "Retail Sales": "Vendas a retalho", "Core Retail Sales": "Vendas a retalho (núcleo)", "Core PCE Price Index": "Inflação PCE subjacente", "Prelim GDP": "PIB (preliminar)", "Final GDP": "PIB (final)", "Advance GDP": "PIB (1.ª leitura)",
      "ISM Manufacturing PMI": "ISM indústria", "ISM Services PMI": "ISM serviços", "CB Consumer Confidence": "Confiança do consumidor (CB)", "JOLTS Job Openings": "Vagas de emprego (JOLTS)", "ADP Non-Farm Employment Change": "Emprego privado (ADP)",
      "Final GDP Price Index": "Deflator do PIB (final)", "Prelim GDP Price Index": "Deflator do PIB (preliminar)", "Advance GDP Price Index": "Deflator do PIB (1.ª leitura)", "Prelim UoM Consumer Sentiment": "Confiança do consumidor (Michigan)", "Revised UoM Consumer Sentiment": "Confiança do consumidor (Michigan, revista)", "Empire State Manufacturing Index": "Indústria de Nova Iorque", "Philly Fed Manufacturing Index": "Indústria de Filadélfia", "Flash Manufacturing PMI": "PMI indústria (1.ª leitura)", "Flash Services PMI": "PMI serviços (1.ª leitura)", "Average Hourly Earnings": "Salário médio por hora", "Employment Cost Index": "Custo do trabalho", "Bank Holiday": "Feriado nos EUA", "Pending Home Sales": "Venda de casas pendentes", "New Home Sales": "Venda de casas novas", "Existing Home Sales": "Venda de casas usadas", "Durable Goods Orders": "Bens duradouros", "Core Durable Goods Orders": "Bens duradouros (núcleo)"}


def calendar():
    import requests
    r = requests.get("https://nfs.faireconomy.media/ff_calendar_thisweek.json", timeout=25, headers={"User-Agent": "Mozilla/5.0"})
    r.raise_for_status()
    out = []
    for e in r.json():
        if e.get("country") != "USD" or e.get("impact") not in ("High", "Medium", "Holiday"):
            continue
        t = pd.Timestamp(e["date"]).tz_convert(LX)
        b = re.sub(r"\s+[mqy]/[mqy]$", "", e["title"])
        suf = e["title"][len(b):].strip()
        out.append({"t": t.isoformat(), "name": EV.get(b, b) + (f" {suf}" if suf else ""), "imp": {"High": 3, "Medium": 2, "Holiday": 0}[e["impact"]], "f": (e.get("forecast") or "").replace(".", ","), "prev": (e.get("previous") or "").replace(".", ",")})
    return sorted(out, key=lambda e: e["t"])


# ------------------------------------------------------------------ principal
def rd(f, d):
    try:
        return json.load(open(f"{OUT}/{f}"))
    except Exception:
        return d


def wr(f, o):
    with open(f"{OUT}/{f}", "w") as fh:
        json.dump(o, fh, ensure_ascii=False, separators=(",", ":"), allow_nan=False)


def cap(t):
    return t[:1].upper() + t[1:]


def rounded(x):
    return round(float(x) * 4) / 4


def main():
    os.makedirs(OUT, exist_ok=True)
    now = pd.Timestamp.now(tz=NY)
    day, close_at, prev, closes = schedule(now)
    warn = []
    n5, n1, q1 = yf_bars("^NDX", "60d", "5m"), yf_bars("^NDX", "5d", "1m"), yf_bars("QQQ", "5d", "1m")
    d5, fora = limpa(yf_bars("NQ=F", "60d", "5m"), n5)
    d1, fora1 = limpa(yf_bars("NQ=F", "7d", "1m"), n1)
    import direto
    real, real5, fer, qh = None, None, direto.feriados(closes, now), None
    try:                                # o que o Yahoo ainda não tem vem do preço em direto
        a, b = direto.completa(d1, 1, now, fer), direto.completa(d5, 5, now, fer)
        if a[1] is not None and b[1] is not None:
            (d1, real), (d5, real5) = a, b
    except Exception as e:
        print("preço em direto:", repr(e)[:160])
    try:
        qh = yf_bars("QQQ", "1d", "1m", prepost=True)
        if real is not None:
            (d1, k1), (d5, k5) = direto.bolsa(d1, 1, real, qh), direto.bolsa(d5, 5, real5, qh)
            print("velas acertadas pelo QQQ:", k1, k5)
    except Exception as e:
        print("QQQ fora de horas:", repr(e)[:160])
    d5, d1 = tag(d5), tag(d1)
    try:
        d5 = aberturas(d5, yf_bars("NQ=F", "60d", "1d"))
    except Exception:
        traceback.print_exc()
    try:                                # dias passados para treinar, com os preços tal como foram
        import treino
        treino.run(d5, day, OUT, n5)
    except Exception as e:
        print("treino:", repr(e)[:160])
    d5, base, rolls = unroll(d5, n5)
    if rolls:
        k = pd.Timestamp(rolls[-1]["d"])
        if (d1.day < k).any():      # as velas de 1 minuto recebem o mesmo ajuste
            f = base[base.index >= k].iloc[0] / base[base.index < k].iloc[-1]
            for c in ("Open", "High", "Low", "Close"):
                d1.loc[d1.day < k, c] *= f
    px = float(d1.Close.iloc[-1])
    px_t = d1.index[-1]
    T = rth_table(d5)
    done = T[T.index < day]
    prev = done.index[-1]
    R, r1, r5 = float((done.h - done.l).tail(20).mean()), float((done.h - done.l).iloc[-1]), float((done.h - done.l).tail(5).mean())
    vix, vxn, v3 = (yf_bars(s, "1y", "1d")["Close"] for s in ("^VIX", "^VXN", "^VIX3M"))
    try:
        v9 = yf_bars("^VIX9D", "1y", "1d")["Close"]
    except Exception as e:           # sem ele a conta usa o valor médio
        print("VIX de 9 dias:", repr(e)[:120])
        v9 = None
    ev = rd("calendar.json", [])
    try:
        ev = calendar()
        wr("calendar.json", ev)
    except Exception as e:
        print("calendário:", repr(e)[:120])
        if max((pd.Timestamp(x["t"]) for x in ev), default=pd.Timestamp(0, tz="UTC")) < pd.Timestamp.now(tz="UTC"):   # o que está guardado já acabou
            warn.append("Calendário económico não atualizado: " + str(e)[:80])
    saidas, sessoes = mexe.eventos(ev, MODEL["mexe"]), T.index.union(closes.index)
    vclose = lambda s: float(s[s.index < day].iloc[-1])
    vagora = vol_agora({"vix": vclose(vix), "vxn": vclose(vxn)})
    s = d5[d5.day == day]
    m_now = int(s.m.max()) + 5 if len(s) else 0
    phase = "sem sessão" if not len(s) else "pre" if m_now < OPEN else "rth"
    close_m = int((close_at.hour + 6) * 60 + close_at.minute)
    L = levels_at(d5, d1, day, prev)
    hs, ls = (float(s.High.max()), float(s.Low.min())) if len(s) else (px * 1.002, px * .998)
    t = grid_t(m_now, close_m)
    grid = mexe.ajusta(MODEL["grid"], mexe.extra(day, vix, v9, v3, T.c, saidas, sessoes, MODEL["mexe"]))
    rh, g = predict(t, px, R, r1, r5, vclose(vix), vclose(vxn), hs, ls, day.weekday(), grid)

    gam, keep, niv, q5 = None, {}, None, None
    try:
        import options
        j = n1[["Close"]].join(q1[["Close"]].rename(columns={"Close": "Closeq"}), how="inner").join(d1[["Close"]].rename(columns={"Close": "nq"}), how="inner").tail(30)
        jd = j[[t.date() == day.date() for t in j.index]]
        medida = len(jd) >= 5             # logo depois da abertura não se misturam minutos de ontem: a razão muda de um dia para o outro
        j = jd if medida else j
        b, qr = float((j.nq / j.Close).median()), float((j.Close / j.Closeq).median())
        try:                              # o QQQ negoceia desde as 4h de Nova Iorque: a razão de hoje mede-se logo de manhã
            r0 = direto.razao(d1, qh, now)
            if r0 and abs(r0 / (b * qr) - 1) < .01:
                b, medida = r0 / qr, True
        except Exception as e:
            print("razão do dia:", repr(e)[:120])
        last_rth = j.index[-1].date()
        gam = options.build(px, b, qr, {"ndx": float(n1.Close.iloc[-1]), "qqq": float(q1.Close.iloc[-1])}, now, last_rth, day.date(), keep)
        gam.update(basis=round(b, 5), ratio=round(b * qr, 4), updated=now.isoformat(), px=rounded(px))
        import niveis
        q5 = limpa(yf_bars("QQQ", "60d", "5m"), n5)[0]
        niv = gam["niveis"] = niveis.run(keep["q"], b * qr, q5, px, now, day.date(), gam["all"]["zero"], OUT, medida, d5)
    except Exception as e:
        traceback.print_exc()
        warn.append("Gamma indisponível nesta atualização: " + str(e)[:90])
        old = rd("hub.json", {}).get("gamma")
        if old:
            gam = {**old, "stale": True}
            niv = old.get("niveis") if (old.get("niveis") or {}).get("day") == str(day.date()) else None      # fechados na abertura: continuam a valer
    if niv:
        for s0 in ("day", "all"):         # um só conjunto para todas as páginas
            gam[s0].update(call_wall=niv["cw"], put_wall=niv["pw"], zero=niv["zg"])
        for k, v in (("CW", niv["cw"]), ("PW", niv["pw"]), ("ZG", niv["zg"])):
            if v:
                L[k] = (float(v), OPEN if niv["fixo"] else m_now)
    try:
        import rails
        if len(keep.get("q", ())):
            rails.run(keep["q"], (niv or {}).get("f") or b * qr, d5, px, now, day.date(), q5, OUT, niv)
    except Exception as e:
        traceback.print_exc()
        warn.append("Zonas carregadas indisponíveis nesta atualização: " + str(e)[:90])
    try:
        import escada
        if len(keep.get("q", ())):
            escada.run(keep["q"], px, (niv or {}).get("f") or b * qr, now, day.date(), last_rth, lambda y: yf_bars(y, "5d", "1m").Close.iloc[-1], OUT)
    except Exception as e:
        traceback.print_exc()
        warn.append("Escada de strikes indisponível nesta atualização: " + str(e)[:90])

    try:
        import horas
        horas.run(d5, day, OUT)
    except Exception as e:
        traceback.print_exc()
        warn.append("Ruído por hora indisponível nesta atualização: " + str(e)[:90])
    try:
        import ib
        ib.run(d5, T, now, day, close_at, px_t, OUT, fer.get(str(day.date()), 1380) or 1380)
    except Exception as e:
        traceback.print_exc()
        warn.append("IB indisponível nesta atualização: " + str(e)[:90])
    try:
        import ordens
        ordens.arquivo([str(d.date()) for d in T.index if d < day][-40:] + [str(day.date())], OUT)
    except Exception as e:               # é só informação: sem ela a página diz que não há
        print("ordens da abertura:", repr(e)[:160])
    try:
        import quando
        quando.run(d5, day, ev, OUT)
    except Exception as e:
        traceback.print_exc()
        warn.append("Mapa de quando mexe indisponível nesta atualização: " + str(e)[:90])
    try:
        import estrutura
        estrutura.run(d5, px, now, day, OUT, keep.get("q"), (niv or {}).get("f") or (gam or {}).get("ratio"))
    except Exception as e:
        traceback.print_exc()
        warn.append("Estrutura para a crítica indisponível nesta atualização: " + str(e)[:90])
    try:
        import dias
        if q5 is None:
            raise ValueError("sem o QQQ")
        dias.run(d5, q5, keep.get("q"), (niv or {}).get("f") or (gam or {}).get("ratio"), px, now, day.date(), ev, (rd("estrutura.json", {}) or {}).get("liq"), OUT)
    except Exception as e:
        traceback.print_exc()
        warn.append("Gráfico dos últimos dias indisponível nesta atualização: " + str(e)[:90])
    top = []
    try:
        import mercado
        top = [x["k"] for x in mercado.run(d5, day, prev, now, px, L["PDC"][0], m_now, close_m, OUT, vagora, real)["top"]]
    except Exception as e:
        traceback.print_exc()
        warn.append("Mercado indisponível nesta atualização: " + str(e)[:90])
    try:
        import noticias
        noticias.run(OUT, top)
    except Exception as e:
        traceback.print_exc()
        warn.append("Notícias indisponíveis nesta atualização: " + str(e)[:90])

    c = call(L, px, rh, g, m_now < 480)
    lv = []
    for k, (v, m) in L.items():
        n = "GX" if k.startswith("GX") else k
        if abs(v - px) > 2.2 * rh:
            continue
        after = s[s.m >= max(m, 0)] if m < m_now else s.iloc[:0]
        taken = bool(len(after) and after.High.max() >= v >= after.Low.min()) and n not in ("HOD", "LOD")
        st = MODEL["levels"].get({"HOD": "ONH", "LOD": "ONL"}.get(n, n))
        lv.append({"k": n, "name": NAMES[n], "v": rounded(v), "g": GROUP.get(n, "sessão"), "p": round(p_touch(v, px, rh, g) * 100), "taken": taken,
                   "hold": st["hold"] if st else None, "rnd": st["rnd"] if st else None, "z": st["z"] if st else None, "n": st["n"] if st else None})
    if "HOD" in L:      # durante a sessão os extremos do dia substituem o overnight se forem o mesmo preço
        for a, b in (("ONH", "HOD"), ("ONL", "LOD")):
            if a in L and L[a][0] == L[b][0]:
                lv = [z for z in lv if z["k"] != b]
    lv.sort(key=lambda z: -z["v"])

    zones = zone(lv, px, rh)
    tri = None
    try:
        tri = po3(d5, day, px, m_now, R, r1, r5, vclose(vxn), L, closes.index, rh, g)
        wr("po3_log.json", po3_registo(rd("po3_log.json", {}), tri, d5, day, m_now, px, phase))
    except Exception as e:
        traceback.print_exc()
        warn.append("PO3 da semana indisponível nesta atualização: " + str(e)[:90])
    mx = None
    try:
        curtos = set(T.index[T.n < 70])
        mx, mlog = mexe.run(d5, T, day, m_now, close_m, vix, vxn, v9, v3, saidas, sessoes, curtos, rd(mexe.LOG, []), MODEL["mexe"], MODEL["tests"])
        wr(mexe.LOG, mlog)
    except Exception as e:
        traceback.print_exc()
        warn.append("Estimativa do tamanho do dia indisponível nesta atualização: " + str(e)[:90])
    rng = [round(rh * q) for q in g["qr"]]
    q = lambda a, f: rounded(px + (1 if a == "qu" else -1) * rh * float(np.interp(f, Q, g[a])))
    sweep = None
    if "LOH" in L and m_now > 480:
        up, dn = L["LOH"][0] > L["ASH"][0], L["LOL"][0] < L["ASL"][0]
        inside = L["ASL"][0] <= px <= L["ASH"][0]
        sweep = ("Londres tomou os dois lados da Ásia." if up and dn else
                 f"Londres tomou o máximo da Ásia e o preço {'voltou para dentro' if px < L['ASH'][0] else 'continua acima'}." if up else
                 f"Londres tomou o mínimo da Ásia e o preço {'voltou para dentro' if px > L['ASL'][0] else 'continua abaixo'}." if dn else
                 "Londres ainda não tomou nenhum lado da Ásia.")

    ctx = []
    try:
        import panel
        P = panel.build(px)
        pt = lambda t: re.sub(r"(?<=\d)\.(?=\d)", ",", re.sub(r"(?<=\d),(?=\d{3}\b)", "\u00a0", t))
        ctx = [{"name": f["name"], "s": f["score"], "txt": cap(pt(f["reason"])), "asof": f["asof"], "src": f["src"]} for f in P["factors"] if f["src"] != "sem dados" and "velho" not in f["reason"]]
    except Exception as e:
        warn.append("Contexto macro indisponível: " + str(e)[:80])

    days = sorted(d5.day[d5.day <= day].unique())[-3:]
    b15 = d5[d5.day.isin(days)].resample("15min").agg({"Open": "first", "High": "max", "Low": "min", "Close": "last"}).dropna()
    bars = [[int(i.timestamp()), rounded(a), rounded(b), rounded(cc), rounded(dd)] for i, a, b, cc, dd in zip(b15.index, b15.Open, b15.High, b15.Low, b15.Close)]

    # registo: guarda a última chamada antes da abertura e avalia as que já fecharam
    calls, rec = rd("calls.json", {}), rd("record.json", [])
    if c and phase == "pre" and 780 <= m_now < OPEN and close_m == CLOSE:
        calls[str(day.date())] = {"d": str(day.date()), "m": m_now, "px": px, "side": c["side"], "p": c["p"], "up": [c["up"]["k"], c["up"]["v"]], "dn": [c["dn"]["k"], c["dn"]["v"]],
                                  "R": R, "exp": rng, "lv": [[z["k"], z["v"], z["p"]] for z in lv if not z["taken"]]}
    if not rec:
        rec = backfill(d5, T, vix, vxn, day, lambda k: mexe.ajusta(MODEL["grid"], mexe.extra(k, vix, v9, v3, T.c, saidas, sessoes, MODEL["mexe"])))
    have = {r["d"] for r in rec if r["src"] == "direto"}
    for k in list(calls):
        if k not in have:
            r = grade(calls[k], d1)
            if r:
                rec = [z for z in rec if z["d"] != k] + [r]
        if pd.Timestamp(k) < day - pd.Timedelta(days=6):
            del calls[k]
    rec.sort(key=lambda r: r["d"])
    wr("calls.json", calls)
    wr("record.json", rec)

    out = {"updated": now.tz_convert("UTC").isoformat(), "px": rounded(px), "px_t": px_t.tz_convert("UTC").isoformat(), "real": real and real.tz_convert("UTC").isoformat(), "fer": fer, "day": str(day.date()), "prev": str(prev.date()), "phase": phase,
           "open": pd.Timestamp(f"{day.date()} 09:30", tz=NY).tz_convert(LX).strftime("%H:%M"), "close": close_at.tz_convert(LX).strftime("%H:%M"), "short": close_m < CLOSE,
           "chg": round((px / L["PDC"][0] - 1) * 100, 2), "pdc": rounded(L["PDC"][0]), "bias": c, "range": {"exp": rng, "avg20": round(R), "so_far": round(hs - ls) if len(s) else None,
           "hi": [q("qu", .25), q("qu", .5), q("qu", .75)], "lo": [q("qd", .25), q("qd", .5), q("qd", .75)]},
           "vol": {"vix": round(vclose(vix), 1), "vxn": round(vclose(vxn), 1), "term": round(vclose(vix) / vclose(v3), 2), "dia": str(vix[vix.index < day].index[-1].date()), "agora": vagora}, "session": sweep, "levels": lv, "zones": zones, "rh": round(rh), "stop": round(.15 * R), "m": m_now, "close_m": close_m,
           "feat": [round(R, 1), round(r1, 1), round(r5, 1), vclose(vix), vclose(vxn), hs, ls, day.weekday()], "liq": {k: rounded(L[k][0]) for k in LIQ if k in L}, "po3": tri, "mexe": mx, "gamma": gam, "bars": bars, "ctx": ctx, "rolls": rolls[-1:], "limpas": [{"t": t.isoformat(), "p": round(float(p), 2)} for t, p in sorted(set(fora + fora1))[-5:]], "warn": warn, "tv": tv_dia(c, rng, ev, now, day, close_at)}
    wr("hub.json", out)
    wr("grid.json", grid)
    wr("po3.json", MODEL["po3"])
    wr("method.json", {k: MODEL[k] for k in ("treino", "sessoes", "cal", "levels", "tests")} | {"names": NAMES})
    try:
        tv(lv, gam, d5, yf_bars("NQ=F", "100d", "60m"), now, px)
    except Exception:                # fica o texto da atualização anterior; o resto do site não para por causa disto
        traceback.print_exc()
    print(day.date(), phase, m_now, "px", px, "rh", round(rh), c and (c["side"], c["p"], c["up"], c["dn"]), rng, warn)


def backfill(d5, T, vix, vxn, day, grid):
    """Reconstitui as sessões já fechadas com o que se sabia às 9:25 NY. Só depois do fim do treino do modelo."""
    out = []
    for i, k in enumerate(T.index):
        if i < 20 or k <= pd.Timestamp("2026-11-13") or k >= day:
            continue
        h = T.iloc[i - 20:i]
        s = d5[(d5.day == k) & (d5.m < 925)]
        if len(s) < 150:
            continue
        p = float(s.Close.iloc[-1])
        L = levels_at(d5, None, k, T.index[i - 1], 925)
        g_ = h.h - h.l
        v = lambda z: float(z[z.index < k].iloc[-1])
        rh, g = predict(925, p, float(g_.mean()), float(g_.iloc[-1]), float(g_.tail(5).mean()), v(vix), v(vxn), float(s.High.max()), float(s.Low.min()), k.weekday(), grid(k))
        c = call(L, p, rh, g)
        if not c:
            continue
        r = grade({"d": str(k.date()), "m": 925, "px": p, "side": c["side"], "p": c["p"], "up": [c["up"]["k"], c["up"]["v"]], "dn": [c["dn"]["k"], c["dn"]["v"]], "R": float(g_.mean()), "src": "reconstituído",
                   "exp": [round(rh * q) for q in g["qr"]], "lv": [[n, x[0], round(p_touch(x[0], p, rh, g) * 100)] for n, x in L.items()]}, d5)
        if r:
            out.append(r)
    return out


def tv_dia(c, rng, ev, now, day, close_at):
    """Texto para o indicador Painel do dia: bias, amplitude esperada e notícias fortes da semana."""
    lim = lambda t: re.sub(r"[;|~\"\\\\]", " ", str(t))[:40].strip()
    b = ";".join([{"cima": "c", "baixo": "b"}.get(c["side"], "d"), str(c["p"]), f'{c["up"]["v"]:g}', lim(c["up"]["name"]), f'{c["dn"]["v"]:g}', lim(c["dn"]["name"])]) if c and c.get("up") and c.get("dn") else ""
    N = {}
    for e in ev:
        if e["imp"] >= 3:
            N.setdefault(int(pd.Timestamp(e["t"]).timestamp()), []).append(lim(re.sub(r"\s+[mqy]/[mqy]$", "", e["name"])))
    return "|".join([f"D1;{int(now.timestamp())};{day.strftime('%Y%m%d')};{int(close_at.timestamp())}", b, ";".join(str(round(rng[i])) for i in (1, 2, 3)), "~".join(f"{t};{v[0]}" + (f" e mais {len(v) - 1}" if len(v) > 1 else "") for t, v in sorted(N.items()))])


def tv(lv, gam, d5, d1h, now, px):
    """Texto para o indicador "Níveis" do TradingView. Mantém o formato nome=preço e os nomes antigos."""
    from vp import profile, value_area
    L = [(z["name"], z["v"]) for z in lv if z["g"] != "gamma"]
    for d, n in ((d5[d5.index >= now - timedelta(days=30)], "VP30"), (d1h[d1h.index >= now - timedelta(days=90)], "VP90")):
        mi = d.index.hour * 60 + d.index.minute
        for x, tagn in ((d, "ETH"), (d[(mi >= 570) & (mi < 960)], "RTH")):
            va = value_area(profile(x)) if len(x) else None
            if va:
                L += [(f"{n} {tagn} VAH", va["vah"]), (f"{n} {tagn} POC", va["poc"]), (f"{n} {tagn} VAL", va["val"])]
    if gam:
        L += [(f"Gamma 1d {b}", gam["all"][a]) for a, b in (("call_wall", "Call Wall"), ("put_wall", "Put Wall"), ("zero", "Zero Gamma")) if gam["all"].get(a)]
    L = sorted(((n, round(float(p), 2)) for n, p in L), key=lambda z: -z[1])
    with open(f"{OUT}/tv_levels.txt", "w") as fh:
        fh.write("\n".join(f"{n}={p}" for n, p in L))


if __name__ == "__main__":
    main()
