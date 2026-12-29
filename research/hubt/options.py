"""Gamma do Nasdaq-100 a partir das opções do QQQ e do NDX (Yahoo).

Diferenças face à versão antiga:
- junta NDX e QQQ (o NDX pesa mais do que o QQQ em valor nocional);
- converte cada strike para NQ com preços da mesma hora (antes misturava o fecho do QQQ com o NQ em direto);
- não usa a volatilidade implícita do Yahoo, que vem estragada fora de horas: calcula-a a partir dos preços
  das opções fora do dinheiro e ajusta uma curva por vencimento.
Convenção habitual: market makers comprados em calls e vendidos em puts. É uma hipótese, não um dado."""
import math
from datetime import datetime, timedelta
import numpy as np
import pandas as pd
from scipy.special import ndtr

CARRY = 0.034        # juro menos dividendo
MAX_DAYS = 45
BUCKET = 50          # pontos NQ


def _price(F, K, T, iv, call):
    s = iv * np.sqrt(T)
    d1 = np.log(F / K) / s + s / 2
    d2 = d1 - s
    return np.where(call, F * ndtr(d1) - K * ndtr(d2), K * ndtr(-d2) - F * ndtr(-d1))


def implied(px, F, K, T, call):
    lo, hi = np.full(len(px), 0.01), np.full(len(px), 3.0)
    for _ in range(45):
        m = (lo + hi) / 2
        up = _price(F, K, T, m, call) < px
        lo, hi = np.where(up, m, lo), np.where(up, hi, m)
    v = (lo + hi) / 2
    return np.where((v > 0.03) & (v < 2.5), v, np.nan)


def smile(o, F, T):
    """Curva iv = a + b·k + c·k² com k = ln(K/F)/√T, só com opções fora do dinheiro."""
    call = o.call.values
    otm = np.where(call, o.strike > F, o.strike <= F)
    mid = (o.bid + o.ask) / 2
    good = (o.bid > 0) & (o.ask > 0) & ((o.ask - o.bid) < 0.6 * mid)
    px = np.where(good, mid, np.where(o.fresh, o.lastPrice, np.nan))
    ok = otm & (px > 0.04)
    if ok.sum() < 8:
        return None
    K = o.strike.values[ok].astype(float)
    iv = implied(px[ok], F, K, T, call[ok])
    k = np.log(K / F) / math.sqrt(T)
    m = ~np.isnan(iv) & (np.abs(k) < 1.2)
    if m.sum() < 8:
        return None
    k, iv = k[m], iv[m]
    w = np.exp(-0.5 * (k / max(np.median(iv), 0.05)) ** 2) + 0.05
    A = np.column_stack([np.ones(len(k)), k, k * k])
    keep = np.ones(len(k), bool)
    for _ in range(4):
        W = np.sqrt(w[keep])
        co = np.linalg.lstsq(A[keep] * W[:, None], iv[keep] * W, rcond=None)[0]
        r = np.abs(iv - A @ co)
        n = r <= max(3 * np.median(r[keep]), 0.01)
        if n.sum() < 8:
            break
        keep = n
    lo, hi = np.quantile(k[keep], [0.02, 0.98])
    return co, lo, hi, int(keep.sum()), int(good.values[ok].sum())


def plana(o, F, T):
    """Perto do fecho sobram poucas opções com preço: usa a mediana das que há, igual para todos os strikes."""
    mid = (o.bid + o.ask) / 2
    good = (o.bid > 0) & (o.ask > 0) & ((o.ask - o.bid) < 0.6 * mid)
    ok = (np.where(o.call, o.strike > F, o.strike <= F) & good & (mid > 0.02)).values
    if ok.sum() < 3:
        return None
    iv = implied(mid.values[ok], F, o.strike.values[ok].astype(float), T, o.call.values[ok])
    return None if np.isnan(iv).all() else (np.array([float(np.nanmedian(iv)), 0.0, 0.0]), -9.0, 9.0, int(ok.sum()), int(good.sum()))


def iv_at(sm, K, F, T):
    co, lo, hi = sm[:3]
    k = np.clip(np.log(K / F) / math.sqrt(T), lo, hi)
    return np.clip(co[0] + co[1] * k + co[2] * k * k, 0.04, 2.0)


def load(sym, ref, now, last_rth, days=MAX_DAYS, recurso=False):
    """Cadeias do símbolo até days dias. ref = preço do subjacente à hora das cotações."""
    import yfinance as yf
    t = yf.Ticker(sym)
    out, info = [], []
    for e in t.options:
        exp = pd.Timestamp(e + " 16:00", tz="America/New_York")
        T = (exp - now).total_seconds() / 31536000
        if T <= 0 or T > days / 365:
            continue
        try:
            c = t.option_chain(e)
        except Exception as err:
            print("sem cadeia", sym, e, err)
            continue
        o = pd.concat([c.calls.assign(call=True), c.puts.assign(call=False)], ignore_index=True)
        for x in ("bid", "ask", "lastPrice", "openInterest", "volume"):
            o[x] = pd.to_numeric(o[x], errors="coerce").fillna(0.0)
        o["fresh"] = pd.to_datetime(o.lastTradeDate, utc=True).dt.tz_convert("America/New_York").dt.date >= last_rth
        Tq = max((exp - min(now, pd.Timestamp(datetime.combine(last_rth, datetime.min.time()), tz="America/New_York") + timedelta(hours=16))).total_seconds() / 31536000, 1 / 8760)
        F = ref * math.exp(CARRY * Tq)
        sm = smile(o, F, Tq)
        rec = sm is None
        sm = sm or (plana(o, F, Tq) if recurso else None)
        info.append({"sym": sym, "exp": e, "oi": int(o.openInterest.sum()), "ok": sm is not None, "n": sm[3] if sm else 0,
                     "atm": round(float(iv_at(sm, np.array([F]), F, Tq)[0]), 4) if sm else None})
        if sm is None:
            continue
        o = o[(o.openInterest > 0) | (o.volume > 0)]
        out.append(pd.DataFrame({"sym": sym, "vol": o.volume, "vd": pd.to_datetime(o.lastTradeDate, utc=True).dt.tz_convert("America/New_York").dt.strftime("%Y-%m-%d"), "exp": e, "T": max(T, 3 / 8760), "K": o.strike.astype(float), "oi": o.openInterest,
                                 "sgn": np.where(o.call, 1.0, -1.0), "iv": iv_at(sm, o.strike.values.astype(float), F, Tq), "rec": rec}))
    return (pd.concat(out, ignore_index=True) if out else pd.DataFrame()), info


def gex(o, x):
    """$ de delta que os market makers têm de cobrir por 1% de movimento. x = preço do NQ."""
    S = x / o.f.values
    s = o.iv.values * np.sqrt(o["T"].values)
    d1 = (np.log(S / o.K.values) + CARRY * o["T"].values) / s + s / 2
    g = np.exp(-0.5 * d1 * d1) / math.sqrt(2 * math.pi) / (S * s)
    return o.sgn.values * g * o.oi.values * 100 * S * S * 0.01


def summary(o, px):
    o = o.copy()
    o["g"] = gex(o, px)
    o["b"] = (o.nq / BUCKET).round() * BUCKET
    near = o[(o.nq > px * 0.94) & (o.nq < px * 1.06)]
    b = near.groupby("b").apply(lambda z: pd.Series({
        "c": z.g[z.g > 0].sum(), "u": z.g[z.g < 0].sum(), "nq": np.average(z.nq, weights=np.abs(z.g) + 1e-9)}), include_groups=False)
    grid = np.arange(math.floor(px * 0.94 / 25) * 25, px * 1.06, 25)
    prof = np.array([gex(o, v).sum() for v in grid])
    zero = None
    sg = np.sign(prof)
    for i in range(3, len(grid) - 3):
        if sg[i] < 0 < sg[i + 1] and (sg[i - 3:i + 1] == sg[i]).all() and (sg[i + 1:i + 4] == sg[i + 1]).all():
            v = grid[i] + 25 * prof[i] / (prof[i] - prof[i + 1])
            if zero is None or abs(v - px) < abs(zero - px):
                zero = float(v)
    up, dn = b[(b.nq > px) & (b.nq < px * 1.045)], b[(b.nq < px) & (b.nq > px * 0.955)]
    cw = up.loc[up.c.idxmax()] if len(up) else None
    pw = dn.loc[dn.u.idxmin()] if len(dn) else None
    tot = b.c - b.u
    top = b.assign(t=tot).sort_values("t", ascending=False).head(6)
    r = lambda v: None if v is None else round(float(v))
    return {"net": round(float(gex(o, px).sum()) / 1e6, 1), "zero": r(zero),
            "call_wall": r(cw.nq) if cw is not None else None, "put_wall": r(pw.nq) if pw is not None else None,
            "top": [{"p": r(z.nq), "t": round(z.t / 1e6, 1), "net": round((z.c + z.u) / 1e6, 1)} for z in top.itertuples()],
            "strikes": [[int(i), round(z.c / 1e6, 2), round(z.u / 1e6, 2)] for i, z in zip(b.index, b.itertuples()) if abs(i / px - 1) < 0.045],
            "profile": [[int(a), round(float(v) / 1e6, 1)] for a, v in zip(grid, prof)]}


def build(px, basis, qratio, refs, now, last_rth, session, keep=None):
    """px = NQ agora; basis = NQ/NDX; qratio = NDX/QQQ, ambos com preços da mesma hora."""
    a, ia = load("^NDX", refs["ndx"], now, last_rth)
    q, iq = load("QQQ", refs["qqq"], now, last_rth, recurso=True)
    for d, f in ((a, basis), (q, basis * qratio)):
        if len(d):
            d["f"] = f
            d["nq"] = d.K * f
    if keep is not None:
        keep["q"] = q          # com o vencimento de hoje até ao fim: perto do fecho há poucos preços e a curva falha
    if len(q):
        q = q[~q.rec]
    o = pd.concat([x for x in (a, q) if len(x)], ignore_index=True)
    if not len(o):
        raise ValueError("sem opções com cotações válidas")
    exps = sorted(o.exp.unique())
    first = str(session) if str(session) in exps else exps[0]
    out = {"exp": first, "until": exps[-1], "n_exp": len(exps), "day": summary(o[o.exp == first], px), "all": summary(o, px),
           "oi": {"ndx": int(a.oi.sum()) if len(a) else 0, "qqq": int(q.oi.sum()) if len(q) else 0}, "quality": ia + iq}
    share = np.abs(gex(o, px))
    out["ndx_share"] = round(float(share[(o.sym == "^NDX").values].sum() / share.sum()) * 100)
    atm = [i["atm"] for i in ia + iq if i["exp"] == first and i["atm"]]
    if atm:
        T = max((pd.Timestamp(first + " 16:00", tz="America/New_York") - now).total_seconds() / 31536000, 0)
        out["atm"] = round(float(np.median(atm)) * 100, 1)
        out["move"] = round(0.8 * float(np.median(atm)) * math.sqrt(T) * px)
    return out
