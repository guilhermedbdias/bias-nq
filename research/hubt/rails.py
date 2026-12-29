"""Zonas carregadas: gamma de cada strike do QQQ (vencimentos até 7 dias) ao longo da sessão, em preço do NQ.

A mesma ideia das plataformas pagas: grossura = gamma total ali (calls + puts, milhões por 1% de movimento), cor = sinal de calls − puts.
Os contratos em aberto só mudam uma vez por dia; o que muda de vela para vela é o preço e o tempo que falta."""
import json
import math
import os
from datetime import timedelta
import numpy as np
import pandas as pd

NY = "America/New_York"
DAYS = 7             # vencimentos até uma semana depois da sessão
TEXTO = 13           # o texto leva mais dias, para o indicador continuar a funcionar depois do fecho e nos dias seguintes
WIDTH = 0.03         # só strikes a menos de 3% do preço
TOP = 5              # as "carregadas"
SHOW = 10
FLOOR = 3 / 8760     # abaixo de 3 horas o gamma de hoje explode e deixa de dizer alguma coisa
CARRY = 0.034
PAINEL = 11          # strikes escolhidos por cada medida (hoje, até 7 dias) para o painel
MOVE = 0.003         # teste: vira 0,3% antes de passar 0,3%


def chain(q, spot, day, days=DAYS):
    """Linhas (strike, vencimento, calls − puts em aberto, volatilidade, calls e puts negociadas nesse dia)."""
    w = q[(q.exp <= str(day + timedelta(days=days))) & ((q.K / spot - 1).abs() <= WIDTH)]
    v = np.where(w.vd == str(day), w.vol, 0) if "vol" in w else np.zeros(len(w))
    w = w.assign(n=w.sgn * w.oi, c=np.where(w.sgn > 0, w.oi, 0), p=np.where(w.sgn < 0, w.oi, 0), vc=np.where(w.sgn > 0, v, 0), vp=np.where(w.sgn < 0, v, 0))
    g = w.groupby(["K", "exp"], as_index=False).agg(n=("n", "sum"), c=("c", "sum"), p=("p", "sum"), vc=("vc", "sum"), vp=("vp", "sum"), iv=("iv", "first"))
    return g[g.c + g.p + g.vc + g.vp > 0].reset_index(drop=True)


def gamma_at(ch, S, ts, col="n"):
    """Matriz [tempo, linha] em $ por 1%. S = preço do QQQ em cada instante."""
    S, ts = np.asarray(S, float)[:, None], pd.DatetimeIndex(ts)
    end = pd.DatetimeIndex([pd.Timestamp(e + " 16:00", tz=NY) for e in ch.exp])
    sec = lambda x: x.tz_convert("UTC").tz_localize(None).astype("datetime64[s]").astype("int64").values
    T = np.maximum((sec(end)[None, :] - sec(ts)[:, None]) / 31536000, FLOOR)
    K, iv = ch.K.values[None, :], ch.iv.values[None, :]
    s = iv * np.sqrt(T)
    d1 = (np.log(S / K) + CARRY * T) / s + s / 2
    return ch[col].values[None, :] * np.exp(-0.5 * d1 * d1) / math.sqrt(2 * math.pi) / s * S  # n·γ·100·S²·1%, com γ = φ/(S·s)


def by_strike(ch, m):
    ks = np.array(sorted(ch.K.unique()))
    return ks, np.column_stack([m[:, (ch.K == k).values].sum(1) for k in ks])


def negociados(ch, day, n):
    """Os n strikes com mais contratos negociados nesse dia, nos vencimentos até 7 dias: (strike, calls, puts)."""
    v = ch[ch.exp <= str(day + timedelta(days=DAYS))].groupby("K")[["vc", "vp"]].sum()
    v = v[v.vc + v.vp >= 500]
    v = v.loc[(v.vc + v.vp).sort_values(ascending=False).index[:n]]
    return [(float(k), int(c), int(p)) for k, c, p in zip(v.index, v.vc, v.vp)]


def marca(niv):
    """Os três níveis do dia no cabeçalho: C e P são strikes do QQQ, Z é preço do NQ. As walls só vão depois de fechadas na abertura;
    antes disso o indicador faz ele próprio a conta às 9h30."""
    niv = niv or {}
    return "".join(f";{a}:{niv[b]:.10g}" for a, b in (("C", "ck"), ("P", "pk"), ("Z", "zg")) if niv.get(b) and (a == "Z" or niv.get("fixo")))


def text(ch, f, day, now, limit=3900, niv=None):
    """Texto para o indicador do TradingView: data, razão, vencimentos e, por strike, calls:puts:volatilidade (‰).
    O cabeçalho leva ainda os strikes mais negociados nesse dia e os três níveis: V;strike:calls:puts;…;C:strike;P:strike;Z:preço"""
    exps = sorted(ch.exp.unique())
    vol = "".join(f";{k:g}:{int(c)}:{int(p)}" for k, c, p in negociados(ch, day, 14))
    vol += marca(niv)
    head = f"NQHUB;{day};{f:.4f};{int(now.timestamp())}" + (";V" + vol if vol else "") + "|E;" + ";".join(str(int(pd.Timestamp(e + ' 16:00', tz=NY).timestamp())) for e in exps)
    w = ch.assign(a=ch.c + ch.p).groupby("K").a.sum().sort_values(ascending=False)
    w = w[w > 0]
    rows, size = {}, len(head)
    for k in w.index:
        z = ch[ch.K == k].set_index("exp")
        r = f"|K;{k:g};" + ";".join(f"{int(z.c[e])}:{int(z.p[e])}:{round(z.iv[e] * 1000)}" if e in z.index else "0" for e in exps)
        if size + len(r) > limit:
            break
        rows[k] = r
        size += len(r)
    return head + "".join(rows[k] for k in sorted(rows))


def curto(t, limit=1600):
    """O mesmo texto só com os strikes com mais contratos, para guardar muitos dias dentro do indicador."""
    head, exps, *K = t.split("|")
    head = ";".join(head.split(";")[:4])        # o volume é só do próprio dia
    n = lambda r: sum(int(a) + int(b) for a, b, *_ in (x.split(":") for x in r.split(";")[2:] if ":" in x))
    size, keep = len(head) + len(exps) + 1, []
    for r in sorted(K, key=n, reverse=True):
        size += len(r) + 1
        if size > limit:
            break
        keep.append(r)
    return "|".join([head, exps] + sorted(keep, key=lambda r: float(r.split(";")[1])))


def com_niveis(t, z):
    """Junta ao texto guardado os níveis fechados nesse dia e a conversão certa para NQ."""
    head, r = t.split("|", 1)
    H = head.split(";")
    if not z:
        return t
    return ";".join(H[:2] + [f'{z["f"]:.4f}' if z.get("fm") else H[2], H[3], H[4] if len(H) > 4 else "V"]) + marca({"fixo": 1, "ck": z["c"], "pk": z["p"], "zg": z["z"]}) + "|" + r


def destexto(t):
    """O contrário de text(): volta a ter a tabela de opções a partir do texto guardado."""
    R = t.split("|")
    E = [pd.Timestamp(int(e), unit="s", tz="UTC").tz_convert(NY).strftime("%Y-%m-%d") for e in R[1].split(";")[1:]]
    L = []
    for r in R[2:]:
        k, *x = r.split(";")[1:]
        L += [(float(k), e, *map(int, a.split(":"))) for e, a in zip(E, x) if ":" in a]
    ch = pd.DataFrame(L, columns=["K", "exp", "c", "p", "iv"])
    return ch.assign(iv=ch.iv / 1000)


def painel(ch, f, s, day):
    """Pressão de cada strike em cada vela de 5 minutos: total (calls + puts), com o sinal do que pesa mais.
    s0 = só o que vence nesse dia; s7 = vencimentos até 7 dias."""
    S, t, M = s.Close.values / f, s.index + timedelta(minutes=5), {}
    for nome, c in (("s0", ch[ch.exp == str(day)]), ("s7", ch[ch.exp <= str(day + timedelta(days=DAYS))])):
        c = c.reset_index(drop=True)
        if not len(c) or not len(s):
            continue
        ks, C = by_strike(c, gamma_at(c, S, t, "c"))
        P = by_strike(c, gamma_at(c, S, t, "p"))[1]
        M[nome] = (ks, np.where(C >= P, 1, -1) * (C + P) / 1e6)
    if not M:
        return None
    K = sorted({float(k) for ks, m in M.values() for k in ks[np.argsort(-np.abs(m).max(0))[:PAINEL]]})
    n1 = lambda x: round(float(x)) if abs(x) >= 10 else round(float(x), 1)
    return {"k": K, **{nome: [[n1(x) for x in m[:, list(ks).index(k)]] if k in ks else [] for k in K] for nome, (ks, m) in M.items()}}


def sessao_de(d5, day):
    ini = pd.Timestamp(day, tz=NY) - timedelta(hours=6)     # 18:00 da véspera
    return d5[(d5.index >= ini) & (d5.index < ini + timedelta(hours=23))]


def velas(s):
    return [[int(i.timestamp())] + [round(float(x) * 4) / 4 for x in (a, b, c, d)] for i, a, b, c, d in zip(s.index, s.Open, s.High, s.Low, s.Close)]


def fluxo(p, ch, day, now, aberto):
    """Contratos negociados por strike em cada atualização (acumulado do dia), dos últimos dias."""
    F = json.load(open(p)) if os.path.exists(p) else {}
    v = negociados(ch, day, 14) if aberto else []
    if v:
        F.setdefault(str(day), []).append([int(now.timestamp()), [list(x) for x in v]])
    F = {d: F[d] for d in sorted(F)[-3:]}
    json.dump(F, open(p, "w"), separators=(",", ":"))
    return F


def snapshot(q, f, d5, px, now, day, niv=None):
    """q = opções do QQQ (options.load); f = NQ por QQQ; d5 = velas de 5 minutos do NQ."""
    ini = pd.Timestamp(day, tz=NY) - timedelta(hours=6)     # 18:00 da véspera
    s, ant = d5[d5.index >= ini], d5[d5.index >= ini - timedelta(hours=9)]
    spot = px / f
    ch = chain(q, spot, day)
    if len(ch) < 20:
        raise ValueError("poucas opções do QQQ")
    today = (ch.exp == str(day)).values
    ks, C = by_strike(ch, gamma_at(ch, [spot], [now], "c"))
    P = by_strike(ch, gamma_at(ch, [spot], [now], "p"))[1]
    tot, net = (C + P)[0], (C - P)[0]
    day_m = np.where(today, gamma_at(ch, [spot], [now], "c") + gamma_at(ch, [spot], [now], "p"), 0)
    dtot = by_strike(ch, day_m)[1][0]
    if len(s):
        t, S = s.index + timedelta(minutes=5), s.Close.values / f
        sc, sp = by_strike(ch, gamma_at(ch, S, t, "c"))[1], by_strike(ch, gamma_at(ch, S, t, "p"))[1]
        ser = np.where(sc >= sp, 1, -1) * (sc + sp)
    else:
        ser = np.zeros((0, len(ks)))
    zones, hoje = [], {k: [c, p] for k, c, p in negociados(ch, day, 99)}
    m = lambda x: round(float(x) / 1e6, 1)
    for r, i in enumerate(np.argsort(-tot)[:SHOW]):
        v = ks[i] * f
        w = (s.High.values >= v) & (s.Low.values <= v)
        zones.append({"k": float(ks[i]), "nq": round(v * 4) / 4, "tot": m(tot[i]), "net": m(net[i]), "day": m(dtot[i]), "vol": hoje.get(float(ks[i]), [0, 0]), "top": r < TOP,
                      "hit": int(s.index[int(np.argmax(w))].timestamp()) if len(w) and w.any() else None, "s": [m(x) for x in ser[:, i]]})
    return {"updated": now.isoformat(), "day": str(day), "f": round(f, 4), "until": max(ch.exp), "zones": zones,
            "vol": [{"k": k, "nq": round(k * f * 4) / 4, "c": c, "p": p} for k, c, p in negociados(ch, day, 5)],
            "bars": velas(ant), "p": painel(ch, f, s, day), "start": int(ini.timestamp()),
            "text": text(chain(q, spot, day, TEXTO), f, day, now, niv=niv), "dia": text(ch, f, day, now)}


# ---- registo: as 5 zonas gravadas de manhã seguram mais do que níveis à mesma distância noutros dias? ----
def react(h, l, v, up):
    """1 = virou MOVE antes de passar MOVE para lá; 0 = passou; None = não tocou ou ficou a meio."""
    hit = np.flatnonzero(h >= v if up else l <= v)
    if not len(hit):
        return None
    i = hit[0]
    lose = np.flatnonzero(h[i:] >= v * (1 + MOVE) if up else l[i:] <= v * (1 - MOVE))
    win = np.flatnonzero(l[i + 1:] <= v * (1 - MOVE) if up else h[i + 1:] >= v * (1 + MOVE))
    a, b = (lose[0] if len(lose) else 10 ** 9), (win[0] + 1 if len(win) else 10 ** 9)
    return None if a == b == 10 ** 9 else int(b < a)


def score(log, q5):
    """log = [{d, m, k:[...]}], m = minuto de NY da fotografia. q5 = QQQ 5 minutos, 60 dias."""
    D = {str(d): x for d, x in q5.groupby(q5.index.date)}
    mins = {d: (x.index.hour * 60 + x.index.minute).values for d, x in D.items()}
    for z in log:
        x = D.get(z["d"])
        if z.get("r") is not None or x is None or mins[z["d"]][-1] < 770:
            continue
        o = x[mins[z["d"]] >= z["m"]]
        if len(o) < 20:
            continue
        s0, R, C = float(o.Open.iloc[0]), [], []
        for k in z["k"]:
            dist = k / s0 - 1
            if abs(dist) < 0.0015:
                continue
            r = react(o.High.values, o.Low.values, k, dist > 0)
            if r is None:
                continue
            c = []
            for e, y in D.items():
                if e == z["d"]:
                    continue
                y = y[mins[e] >= z["m"]]
                if len(y) < 20:
                    continue
                y0 = float(y.Open.iloc[0])
                for sg in (1, -1):
                    w = react(y.High.values, y.Low.values, y0 * (1 + sg * abs(dist)), sg > 0)
                    if w is not None:
                        c.append(w)
            R.append(r)
            C.append(round(float(np.mean(c)), 3))
        z["r"], z["c"] = R, C
    r = [a for z in log for a in z.get("r") or []]
    c = [a for z in log for a in z.get("c") or []]
    if not r:
        return None
    G = [(np.array(z["r"]) - np.array(z["c"])) for z in log if z.get("r")]
    rng = np.random.default_rng(1)
    b = [np.concatenate([G[i] for i in rng.integers(0, len(G), len(G))]).mean() for _ in range(3000)]
    return {"n": len(r), "days": len(G), "hit": round(float(np.mean(r)), 3), "base": round(float(np.mean(c)), 3),
            "lo": round(float(np.quantile(b, .05)), 3), "hi": round(float(np.quantile(b, .95)), 3), "from": min(z["d"] for z in log), "to": max(z["d"] for z in log if z.get("r"))}


def run(q, f, d5, px, now, day, q5, out, niv=None):
    snap = snapshot(q, f, d5, px, now, day, niv)
    snap["niveis"] = niv
    p = os.path.join(out, "zonas_log.json")
    log = json.load(open(p)) if os.path.exists(p) else []
    m = now.hour * 60 + now.minute
    # uma fotografia por dia, já com os contratos em aberto dessa manhã e antes ou logo depois da abertura
    manha = now.date() == day and 535 <= m <= 660
    ph = os.path.join(out, "gamma_hist.json")            # um texto por dia, para o replay do TradingView
    hist = json.load(open(ph)) if os.path.exists(ph) else []
    if manha and not any(t.split(";")[1] == str(day) for t in hist):
        hist.append(curto(snap["dia"]))
    pl = os.path.join(out, "niveis_log.json")
    fixos = {z["d"]: z for z in (json.load(open(pl)) if os.path.exists(pl) else []) if z.get("ok")}
    hist = [com_niveis(t, fixos.get(t.split(";")[1])) for t in sorted(hist, key=lambda t: t.split(";")[1])[-30:]]
    json.dump(hist, open(ph, "w"), separators=(",", ":"))
    if manha and not any(z["d"] == str(day) for z in log):
        log.append({"d": str(day), "m": int(math.ceil(max(m, 570) / 5) * 5), "k": [z["k"] for z in snap["zones"] if z["top"]]})
    del snap["dia"]
    # a sessão anterior, com os contratos dessa manhã, para o gráfico não ficar vazio antes da abertura
    antes = [t for t in hist if t.split(";")[1] < str(day)]
    if antes:
        x = max(antes, key=lambda t: t.split(";")[1])
        d, fa = pd.Timestamp(x.split(";")[1]).date(), float(x.split(";")[2])
        s = sessao_de(d5, d)
        if len(s):
            y = fixos.get(str(d), {})
            snap["ant"] = {"day": str(d), "f": fa, "niveis": {"ck": y.get("c"), "pk": y.get("p"), "zg": y.get("z")}, "start": int(s.index[0].timestamp()), "bars": velas(s), "p": painel(destexto(x), fa, s, d)}
    snap["fluxo"] = fluxo(os.path.join(out, "fluxo.json"), chain(q, px / f, day), day, now, now.date() == day and m >= 570)
    # os 3 strikes mais negociados uma hora depois da abertura, para saber daqui a uns meses se também seguram
    pv = os.path.join(out, "volume_log.json")
    logv = json.load(open(pv)) if os.path.exists(pv) else []
    if now.date() == day and 630 <= m <= 700 and len(snap["vol"]) >= 3 and not any(z["d"] == str(day) for z in logv):
        logv.append({"d": str(day), "m": int(math.ceil(m / 5) * 5), "k": [z["k"] for z in snap["vol"][:3]]})
    snap["testv"] = score(logv, q5)
    json.dump(logv, open(pv, "w"), separators=(",", ":"))
    snap["test"] = score(log, q5)
    json.dump(log, open(p, "w"), separators=(",", ":"))
    json.dump(snap, open(os.path.join(out, "rails.json"), "w"), ensure_ascii=False, separators=(",", ":"))
    return snap
