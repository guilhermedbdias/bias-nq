"""Quem está a empurrar o Nasdaq: as maiores empresas, os outros mercados e quanto o dia já andou."""
import json, os
import numpy as np
import pandas as pd

NY = "America/New_York"
OPEN, CLOSE = 930, 1320
# só para o caso de o Yahoo não dar os pesos do QQQ
PESOS = [("AAPL", "Apple", .088), ("NVDA", "NVIDIA", .0626), ("MSFT", "Microsoft", .0616), ("AMZN", "Amazon", .0476), ("TSLA", "Tesla", .037), ("MU", "Micron", .0367), ("AMD", "AMD", .0329), ("META", "Meta", .0321), ("WMT", "Walmart", .0297), ("GOOGL", "Alphabet", .0295)]
CTX = [("ES=F", "S&P 500"), ("RTY=F", "Russell 2000"), ("^SOX", "Semicondutores"), ("^VIX", "VIX"), ("^TNX", "Juros a 10 anos"), ("DX-Y.NYB", "Dólar"), ("GC=F", "Ouro"), ("CL=F", "Petróleo"), ("BTC-USD", "Bitcoin")]
NOMES = {"AAPL": "Apple", "NVDA": "NVIDIA", "MSFT": "Microsoft", "AMZN": "Amazon", "TSLA": "Tesla", "MU": "Micron", "AMD": "AMD", "META": "Meta", "WMT": "Walmart", "GOOGL": "Alphabet A", "GOOG": "Alphabet C", "AVGO": "Broadcom", "NFLX": "Netflix", "COST": "Costco", "PLTR": "Palantir", "INTC": "Intel"}


def closes(tk, period, **k):
    import yfinance as yf
    d = yf.download(tk, period=period, interval="5m", auto_adjust=True, progress=False, **k)["Close"]
    d.index = d.index.tz_convert(NY)
    return d


def pesos():
    import yfinance as yf
    h = yf.Ticker("QQQ").funds_data.top_holdings.reset_index()
    return [(str(a), NOMES.get(str(a), str(b)), float(w)) for a, b, w in h.iloc[:, :3].values if float(w) > 0][:10]


def ref(s, prev):
    """Último preço até ao fecho das 16:00 da sessão anterior."""
    x = s.dropna()
    x = x[x.index < pd.Timestamp(prev).tz_localize(NY) + pd.Timedelta(hours=16)]
    return float(x.iloc[-1]) if len(x) else np.nan


def empresas(c, w, prev, pdc):
    out = []
    for k, n, p in w:
        if k not in c:
            continue
        a, b = ref(c[k], prev), c[k].dropna()
        if not len(b) or not np.isfinite(a):
            continue
        r = float(b.iloc[-1]) / a - 1
        out.append({"k": k, "name": n, "w": round(p * 100, 1), "chg": round(r * 100, 2), "pts": round(p * r * pdc, 1)})
    return sorted(out, key=lambda x: -x["pts"])


def relacao(c, nq, day):
    """Correlação de meia em meia hora, na sessão de Nova Iorque, nas últimas 20 sessões; e com a meia hora seguinte do NQ."""
    def ret(s):
        s = s.dropna()
        s = s[(s.index.hour * 60 + s.index.minute >= 570) & (s.index.hour < 16)]
        h = s.groupby([s.index.date, (s.index.hour * 60 + s.index.minute - 570) // 30]).last()
        return np.log(h).groupby(level=0).diff()
    n = ret(nq)
    ds = [d for d in sorted(set(n.index.get_level_values(0))) if d < pd.Timestamp(day).date()][-20:]
    n = n[n.index.get_level_values(0).isin(ds)]
    nx = n.groupby(level=0).shift(-1)
    out = {}
    for k in c:
        j = pd.concat([n, ret(c[k]), nx], axis=1, keys="n x f".split()).replace([np.inf, -np.inf], np.nan)
        a, b = j[["n", "x"]].dropna(), j[["f", "x"]].dropna()
        if len(a) >= 80 and a.x.std() > 0:
            out[k] = (round(float(a.n.corr(a.x)), 2), round(float(b.f.corr(b.x)), 2) if len(b) >= 80 else None, len(a))
    return out


def dia(d5, day, m, real=None):
    """Amplitude e volume até agora, contra as últimas 20 sessões à mesma hora. O volume conta só até à última vela verdadeira (real)."""
    n = d5[(d5.m >= OPEN) & (d5.m < CLOSE)].groupby("day").size()
    full = [k for k in n.index if k < day and n[k] >= 76][-20:]
    x = d5[d5.day == day]
    if not len(x) or len(full) < 15 or m < 30:
        return None
    mv = m if real is None else int(x[x.index <= real].m.max()) if (x.index <= real).any() else 0
    A, V, T = [], [], []
    for k in full:
        g = d5[(d5.day == k) & (d5.m < CLOSE)]
        q = g[g.m < m]
        A.append(q.High.max() - q.Low.min()); V.append(q[q.m < mv].Volume.sum()); T.append(g.High.max() - g.Low.min())
    r, v = float(x.High.max() - x.Low.min()), float(x[x.m < mv].Volume.sum())
    return {"m": m, "amp": round(r), "amp_n": round(float(np.median(A))), "amp_d": round(float(np.median(T))), "maior": round(float((np.array(T) > r).mean()) * 100),
            "vol": round(v / float(np.median(V)), 2) if np.median(V) > 0 else None, "n": len(full)}


def abertura(d5, day, close_m):
    """Linhas de extensão desde a abertura das 9:30 e estado da primeira hora."""
    n = d5[(d5.m >= OPEN) & (d5.m < CLOSE)].groupby("day").size()
    full = [k for k in n.index if k < day and n[k] >= 76][-20:]
    U, D = [], []
    for k in full:
        g = d5[(d5.day == k) & (d5.m >= OPEN) & (d5.m < CLOSE)]
        o = g.Open.iloc[0]
        U.append(g.High.max() - o); D.append(o - g.Low.min())
    x = d5[(d5.day == day) & (d5.m >= OPEN) & (d5.m < close_m)]
    r = {"up": [round(float(np.percentile(U, q))) for q in (50, 80)], "dn": [round(float(np.percentile(D, q))) for q in (50, 80)]}
    if len(x) and x.m.iloc[0] == OPEN:
        r["o"] = float(x.Open.iloc[0])
        h = x[x.m < OPEN + 60]
        r["h"], r["l"] = float(h.High.max()), float(h.Low.min())
        r["feita"] = bool(x.m.max() >= OPEN + 55)
        y = x[x.m >= OPEN + 60]
        r["cima"], r["baixo"] = bool((y.High > r["h"]).any()), bool((y.Low < r["l"]).any())
    return r


def resultados(tk):
    import yfinance as yf
    out = {}
    for k in tk:
        try:
            c = yf.Ticker(k).calendar or {}
            d = c.get("Earnings Date") or []
            if d:
                out[k] = [str(d[0]), bool(c.get("Is Earnings Date Estimate", True))]
        except Exception as e:
            print("resultados:", k, repr(e)[:100])
    return out


def run(d5, day, prev, now, px, pdc, m, close_m, out, vix=None, real=None):
    f = os.path.join(out, "mercado.json")
    old = json.load(open(f)) if os.path.exists(f) else {}
    try:
        w = pesos()
        assert len(w) >= 8
    except Exception as e:
        print("pesos:", repr(e)[:120])
        w = [(x["k"], x["name"], x["w"] / 100) for x in old.get("top", [])] or PESOS
    top = empresas(closes([k for k, _, _ in w], "5d", prepost=True), w, prev, pdc)
    c = closes([k for k, _ in CTX], "1mo")
    nq = d5.Close
    rel, ctx = relacao(c, nq, day), []
    for k, n in CTX:
        if k not in c or not len(c[k].dropna()):
            continue
        s, a = c[k].dropna(), ref(c[k], prev)
        b = float(s.iloc[-1])
        ctx.append({"k": k, "name": n, "v": round(b, 2), "chg": round((b / a - 1) * 100, 2), "dif": round(b - a, 3), "cor": rel.get(k, (None,))[0], "lead": rel.get(k, (None, None))[1], "n": rel.get(k, (0, 0, 0))[2], "t": s.index[-1].tz_convert("UTC").isoformat()})
    for x in ctx:
        if x["k"] == "^VIX" and vix:              # o mesmo valor da página inicial, contra o fecho oficial
            f_ = vix["vix"] - vix["vix_d"]
            x.update(v=vix["vix"], dif=vix["vix_d"], chg=round(vix["vix_d"] / f_ * 100, 2), t=vix["t"])
    res = old.get("res") or {}
    if res.get("dia") != str(now.date()) or not res.get("v"):
        v = resultados([k for k, _, _ in w])
        res = {"dia": str(now.date()), "v": v} if v else res
    r = {"updated": now.tz_convert("UTC").isoformat(), "day": str(pd.Timestamp(day).date()), "prev": str(pd.Timestamp(prev).date()), "px": round(px * 4) / 4, "pdc": round(pdc * 4) / 4, "top": top, "ctx": ctx, "dia": dia(d5, day, m, real), "abre": abertura(d5, day, close_m), "res": res}
    r = json.loads(json.dumps(r, default=float).replace("NaN", "null"))
    with open(f, "w") as fh:
        json.dump(r, fh, ensure_ascii=False, separators=(",", ":"))
    return r
