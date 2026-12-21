import json, math, os
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
import numpy as np
import pandas as pd
import yfinance as yf
import nqdaily


def hist(t, period):
    d = yf.download(t, period=period, interval="1d", auto_adjust=True, progress=False)
    if isinstance(d.columns, pd.MultiIndex):
        d.columns = d.columns.get_level_values(0)
    d = d.dropna(subset=["Close"])
    d.index = pd.to_datetime(d.index).tz_localize(None)
    return d


def clip(x, a=-100, b=100):
    return float(max(a, min(b, x)))


TODAY = datetime.now(ZoneInfo("America/New_York")).date()
nq = nqdaily.fix(hist("NQ=F", "2y"))
closed = nq[nq.index.date < TODAY]          # só barras já fechadas
spot = float(nq["Close"].iloc[-1])           # preço mais recente
prev = float(closed["Close"].iloc[-1])       # fecho de ontem
LEVELS = {}


def m_pct():
    vxn = float(hist("^VXN", "10d")["Close"].iloc[-1])
    sd = prev * vxn / 100 / math.sqrt(252)
    z = [-1.645, -0.674, 0, 0.674, 1.645]
    xs = [prev + k * sd for k in z]
    for name, v in zip(["p5", "p25", "p50", "p75", "p95"], xs):
        LEVELS[name] = round(v, 1)
    if spot <= xs[0]:
        pct = 2
    elif spot >= xs[-1]:
        pct = 98
    else:
        pct = float(np.interp(spot, xs, [5, 25, 50, 75, 95]))
    return (50 - pct) * 1.8, f"preço no percentil {pct:.0f} (VXN {vxn:.1f})"


def m_trend():
    c = closed["Close"]
    s20, s50 = c.rolling(20).mean().iloc[-1], c.rolling(50).mean().iloc[-1]
    pts = [spot > s20, spot > s50, s20 > s50, c.iloc[-1] > c.iloc[-6]]
    return sum(25 if p else -25 for p in pts), f"{sum(pts)}/4 condições de alta"


def m_candles():
    r, p = closed.iloc[-1], closed.iloc[-2]
    rng = r.High - r.Low
    pos = (r.Close - r.Low) / rng if rng > 0 else 0.5
    sc = (pos - 0.5) * 100 + (25 if r.Close > p.High else -25 if r.Close < p.Low else 0)
    return sc, f"fechou a {pos*100:.0f}% do range de ontem"


def m_vp():
    d = closed.tail(20)
    tp = ((d.High + d.Low + d.Close) / 3).values
    h, edges = np.histogram(tp, bins=30, weights=d.Volume.values)
    poc = (edges[:-1] + edges[1:])[h.argmax()] / 2
    idx, cum = [], 0
    for i in np.argsort(h)[::-1]:
        idx.append(i)
        cum += h[i]
        if cum >= 0.7 * h.sum():
            break
    vah, val = edges[max(idx) + 1], edges[min(idx)]
    sc = (50 if spot > vah else -50 if spot < val else 0) + (25 if spot > poc else -25)
    return sc, f"VAH {vah:.0f} / POC {poc:.0f} / VAL {val:.0f} (20 dias)"


def chg(t):
    c = hist(t, "1mo")["Close"]
    return (c.iloc[-1] / c.iloc[-6] - 1) * 100


def m_macro():
    tnx, dxy, vix = chg("^TNX"), chg("DX-Y.NYB"), chg("^VIX")
    sc = -clip(tnx * 3, -35, 35) - clip(dxy * 10, -30, 30) - clip(vix * 1.5, -35, 35)
    return sc, f"5d: yield10 {tnx:+.1f}%, dólar {dxy:+.1f}%, VIX {vix:+.1f}%"


def m_season():
    r = hist("^NDX", "10y")["Close"].pct_change().dropna()
    r = r[r.index.date < TODAY]
    x = r[r.index.dayofweek == TODAY.weekday()]
    t = x.mean() / (x.std() / math.sqrt(len(x)))
    return clip(t * 15, -30, 30), f"média deste dia da semana: {x.mean()*100:+.2f}%"


TODAY_UTC = datetime.now(timezone.utc).date()


def hist_h(t):
    d = yf.download(t, period="10d", interval="1h", auto_adjust=True, progress=False)
    if isinstance(d.columns, pd.MultiIndex):
        d.columns = d.columns.get_level_values(0)
    d = d.dropna(subset=["Close"])
    d.index = d.index.tz_convert("UTC")
    return d


def sess(d):
    x = d[d.index.date == TODAY_UTC]
    a = x[(x.index.hour >= 0) & (x.index.hour < 6)]      # Ásia (00-06 UTC)
    l = x[(x.index.hour >= 6) & (x.index.hour < 12)]     # Londres (06-12 UTC)
    return x, a, l


def m_amd():
    """Bias do teu plano (AMD / PO3 / DOL) com o que dá para calcular sozinho."""
    pts, notes = 0, []
    c = closed["Close"]
    s20, s50 = c.rolling(20).mean().iloc[-1], c.rolling(50).mean().iloc[-1]
    if spot > s50 and s20 > s50:
        pts += 25
        notes.append("HTF em alta")
    elif spot < s50 and s20 < s50:
        pts -= 25
        notes.append("HTF em baixa")
    else:
        notes.append("HTF misto")
    pdh, pdl = float(closed["High"].iloc[-1]), float(closed["Low"].iloc[-1])
    iso = closed.index.isocalendar()
    key = iso["year"].astype(int) * 100 + iso["week"].astype(int)
    ti = TODAY.isocalendar()
    cur = int(ti[0]) * 100 + int(ti[1])
    older = key[key < cur]
    pwh = pwl = None
    if len(older):
        pw = closed[key == older.iloc[-1]]
        pwh, pwl = float(pw["High"].max()), float(pw["Low"].min())
    cw = closed[key == cur]
    x = None
    try:
        x, a, l = sess(hist_h("NQ=F"))
        if len(a) < 3 or len(l) < 1:
            x = None
    except Exception:
        x = None
    px, dh, dl = spot, spot, spot
    if x is not None:
        px, dh, dl = float(x["Close"].iloc[-1]), float(x["High"].max()), float(x["Low"].min())
        ah, al = float(a["High"].max()), float(a["Low"].min())
        lh, ll = float(l["High"].max()), float(l["Low"].min())
        sh, sl = lh > ah, ll < al
        if sl and not sh:
            if px > al:
                pts += 25
                notes.append("Londres varreu mínimos da Ásia e recuperou (manipulação em baixa)")
            else:
                pts -= 15
                notes.append("Londres rompeu mínimos da Ásia e ficou abaixo")
        elif sh and not sl:
            if px < ah:
                pts -= 25
                notes.append("Londres varreu máximos da Ásia e recuou (manipulação em alta)")
            else:
                pts += 15
                notes.append("Londres rompeu máximos da Ásia e ficou acima")
        elif sh and sl:
            notes.append("Londres varreu os dois lados da Ásia")
        else:
            notes.append("Londres dentro da Ásia (acumulação em curso)")
        if dh > pdh and px < pdh:
            pts -= 25
            notes.append("varreu PDH e recuou")
        if dl < pdl and px > pdl:
            pts += 25
            notes.append("varreu PDL e recuperou")
        tp = (x["High"] + x["Low"] + x["Close"]) / 3
        if float(x["Volume"].sum()) > 0:
            vw = float((tp * x["Volume"]).sum() / x["Volume"].sum())
            pts += 10 if px > vw else -10
            notes.append(f"{'acima' if px > vw else 'abaixo'} do VWAP ({vw:.0f})")
        try:
            ex, ea, el = sess(hist_h("ES=F"))
            if sl and len(el) and float(el["Low"].min()) >= float(ea["Low"].min()):
                pts += 15
                notes.append("SMT em alta com o ES")
            if sh and len(el) and float(el["High"].max()) <= float(ea["High"].max()):
                pts -= 15
                notes.append("SMT em baixa com o ES")
        except Exception:
            pass
    else:
        notes.append("sem dados intradiários hoje")
    wk_hi = max(float(cw["High"].max()) if len(cw) else dh, dh)
    wk_lo = min(float(cw["Low"].min()) if len(cw) else dl, dl)
    up, dn = {}, {}
    for k, v, hi, lo in [("PDH", pdh, dh, dl), ("PDL", pdl, dh, dl), ("PWH", pwh, wk_hi, wk_lo), ("PWL", pwl, wk_hi, wk_lo)]:
        if v is None:
            continue
        if v > px and hi < v:
            up[k] = v
        if v < px and lo > v:
            dn[k] = v
    ka = min(up, key=lambda k: up[k] - px) if up else None
    kb = min(dn, key=lambda k: px - dn[k]) if dn else None
    if ka and kb:
        toward_up = (up[ka] - px) < (px - dn[kb])
    else:
        toward_up = bool(ka)
    if ka or kb:
        pts += 15 if toward_up else -15
        k = ka if toward_up else kb
        v = up[k] if toward_up else dn[k]
        notes.append(f"DOL mais próximo: {k} {v:.0f}")
    if pdh > pdl:
        pos = (px - pdl) / (pdh - pdl)
        if 0.35 <= pos <= 0.65:
            notes.append("preço no meio do range de ontem: zona de NO TRADE")
        elif pos < 0 or pos > 1:
            notes.append("preço fora do range de ontem")
    if TODAY.weekday() in (1, 2):
        notes.append("terça/quarta: janela típica de manipulação e do high/low da semana")
    return clip(pts), "; ".join(notes) + f". PDH {pdh:.0f} PDL {pdl:.0f}" + (f" PWH {pwh:.0f} PWL {pwl:.0f}" if pwh else "")


def swings(d, n=2):
    H, L = d["High"].values, d["Low"].values
    sh = [i for i in range(n, len(d) - n) if H[i] == max(H[i - n:i + n + 1])]
    sl = [i for i in range(n, len(d) - n) if L[i] == min(L[i - n:i + n + 1])]
    return sh, sl


def m_struct():
    """Manipulação / estrutura protegida (do teu documento), em dados diários."""
    d = closed.tail(45).reset_index(drop=True)
    sh, sl = swings(d)
    pl, ph, wl, wh = [], [], [], []   # protegidos / fracos (não protegidos)
    for i in sl:                       # lows: ainda não tirados
        lvl = float(d["Low"].iloc[i])
        if float(d["Low"].iloc[i + 1:].min()) < lvl:
            continue
        pr = [j for j in sh if j < i]
        bos = bool(pr) and bool((d["Close"].iloc[i + 1:] > float(d["High"].iloc[pr[-1]])).any())
        (pl if bos else wl).append(lvl)
    for i in sh:                       # highs: ainda não tirados
        lvl = float(d["High"].iloc[i])
        if float(d["High"].iloc[i + 1:].max()) > lvl:
            continue
        pr = [j for j in sl if j < i]
        bos = bool(pr) and bool((d["Close"].iloc[i + 1:] < float(d["Low"].iloc[pr[-1]])).any())
        (ph if bos else wh).append(lvl)
    pts, notes = 0, []
    plb = [x for x in pl if x < spot]
    pha = [x for x in ph if x > spot]
    if plb and not pha:
        pts += 25
        notes.append(f"low protegido (BOS feito) abaixo: {max(plb):.0f}")
    elif pha and not plb:
        pts -= 25
        notes.append(f"high protegido (BOS feito) acima: {min(pha):.0f}")
    elif plb and pha:
        notes.append("há lows e highs protegidos (range)")
    else:
        notes.append("sem estrutura protegida clara")
    wlb = [x for x in wl if x < spot]
    wha = [x for x in wh if x > spot]
    dl = spot - max(wlb) if wlb else None
    dh = min(wha) - spot if wha else None
    if dl is not None and (dh is None or dl < dh):
        notes.append(f"estrutura fraca mais perto abaixo ({max(wlb):.0f}): manipulação tende a ir para baixo")
    elif dh is not None:
        notes.append(f"estrutura fraca mais perto acima ({min(wha):.0f}): manipulação tende a ir para cima")
    # ciclos AMD múltiplos (últimos 5 dias): varreu e fechou de volta
    t = closed.tail(6)
    bull = bear = 0
    for k in range(1, len(t)):
        r, p = t.iloc[k], t.iloc[k - 1]
        if r.Low < p.Low and r.Close > p.Low:
            bull += 1
        if r.High > p.High and r.Close < p.High:
            bear += 1
    pts += clip((bull - bear) * 15, -30, 30)
    notes.append(f"últimos 5 dias: {bull} ciclos de alta, {bear} de baixa")
    # ontem: manipulação protegida ou não
    r, p = closed.iloc[-1], closed.iloc[-2]
    if r.Low < p.Low and r.Close > p.Low:
        pts += 20
        notes.append("ontem varreu o low e fechou acima (manipulação protegida)")
    elif r.High > p.High and r.Close < p.High:
        pts -= 20
        notes.append("ontem varreu o high e fechou abaixo (manipulação protegida)")
    elif r.Low < p.Low and r.Close < p.Low:
        pts -= 10
        notes.append("ontem fechou abaixo do low anterior (não protegido)")
    elif r.High > p.High and r.Close > p.High:
        pts += 10
        notes.append("ontem fechou acima do high anterior (não protegido)")
    # semana: OHLC semanal
    iso = closed.index.isocalendar()
    key = iso["year"].astype(int) * 100 + iso["week"].astype(int)
    ti = TODAY.isocalendar()
    cur = int(ti[0]) * 100 + int(ti[1])
    ks = sorted(set(key[key < cur]))
    if len(ks) >= 2:
        w1, w0 = closed[key == ks[-1]], closed[key == ks[-2]]
        l1, h1, c1 = float(w1["Low"].min()), float(w1["High"].max()), float(w1["Close"].iloc[-1])
        l0, h0 = float(w0["Low"].min()), float(w0["High"].max())
        if l1 < l0 and c1 > l0:
            pts += 20
            notes.append("semana passada varreu o low semanal e fechou acima")
        elif h1 > h0 and c1 < h0:
            pts -= 20
            notes.append("semana passada varreu o high semanal e fechou abaixo")
        else:
            notes.append("sem varrimento semanal")
    return clip(pts), "; ".join(notes)


# ---------- HTF: Volume Profile de 200 candles e divergências RSI ----------
_CACHE = {}
STEP = 10  # pontos por nível de preço no perfil
HOR = 10   # candles depois do sinal para ver se a divergência foi respeitada


def intraday(interval, period):
    key = (interval, period)
    if key not in _CACHE:
        d = yf.download("NQ=F", period=period, interval=interval, auto_adjust=True, progress=False)
        if isinstance(d.columns, pd.MultiIndex):
            d.columns = d.columns.get_level_values(0)
        d = d.dropna(subset=["Close"])
        d.index = d.index.tz_convert("America/New_York")
        _CACHE[key] = d
    return _CACHE[key]


def tf_data(tf):
    """candles fechadas de 15m, 1h ou 4h (a última, ainda a formar-se, fica de fora)."""
    if tf == "15m":
        d = intraday("15m", "59d")
    else:
        d = intraday("1h", "180d")
        if tf == "4h":
            d = d.resample("4h", origin="start_day", offset="18h").agg(
                {"Open": "first", "High": "max", "Low": "min", "Close": "last", "Volume": "sum"}).dropna(subset=["Close"])
    return d.iloc[:-1]


def vprofile(d):
    vol = {}
    for h, l, v in zip(d["High"].values, d["Low"].values, d["Volume"].values):
        if not (v > 0) or np.isnan(h) or np.isnan(l):
            continue
        lo, hi = int(np.floor(l / STEP)), int(np.floor(h / STEP))
        n = hi - lo + 1
        for b in range(lo, hi + 1):
            vol[b] = vol.get(b, 0.0) + v / n
    return vol


def vp_levels(d):
    """devolve (poc, vah, val) do perfil de volume das candles em d (value area de 70%)."""
    vol = vprofile(d)
    if not vol:
        return None
    tot = sum(vol.values())
    poc = max(vol, key=vol.get)
    lo = hi = poc
    acc = vol[poc]
    for _ in range(2000):
        if acc >= 0.7 * tot:
            break
        ups = [k for k in vol if k > hi]
        dns = [k for k in vol if k < lo]
        if not ups and not dns:
            break
        nu = min(ups) if ups else None
        nd = max(dns) if dns else None
        if nd is None or (nu is not None and (vol[nu] >= vol[nd] if nu - hi == 1 and lo - nd == 1 else nu - hi <= lo - nd)):
            hi = nu
            acc += vol[nu]
        else:
            lo = nd
            acc += vol[nd]
    return poc * STEP + STEP / 2, hi * STEP + STEP, lo * STEP


def touch(H, L, C, i, lvl):
    """None = não tocou; True = respeitou (fechou do mesmo lado de onde veio); False = rompeu."""
    pc = C[i - 1]
    if pc == lvl or not (L[i] <= lvl <= H[i]):
        return None
    return (pc > lvl and C[i] >= lvl) or (pc < lvl and C[i] <= lvl)


def vp_respect(d, n=200):
    """Nas últimas n candles, com o perfil das 200 anteriores a cada candle: quantas vezes cada nível foi respeitado."""
    H, L, C = d["High"].values, d["Low"].values, d["Close"].values
    res = {"POC": [0, 0], "VAH": [0, 0], "VAL": [0, 0]}
    for i in range(max(n, len(d) - n), len(d)):
        lv = vp_levels(d.iloc[i - n:i])
        if lv is None:
            continue
        for name, lvl in zip(("POC", "VAH", "VAL"), lv):
            t = touch(H, L, C, i, lvl)
            if t is not None:
                res[name][0] += 1
                res[name][1] += int(t)
    return res


def m_vp200():
    sc_all, notes = [], []
    for tf in ("1h", "4h"):
        d = tf_data(tf)
        if len(d) < 220:
            notes.append(f"{tf}: poucos dados")
            continue
        cur = vp_levels(d.tail(200))
        poc, vah, val = cur
        sc = (50 if spot > vah else -50 if spot < val else 0) + (25 if spot > poc else -25)
        sc_all.append(sc)
        pos = "acima da VA" if spot > vah else "abaixo da VA" if spot < val else "dentro da VA"
        st = vp_respect(d)
        rs = ", ".join(f"{k} {v[1] * 100 // v[0]}% (n={v[0]})" if v[0] else f"{k} sem toques" for k, v in st.items())
        H, L, C = d["High"].values, d["Low"].values, d["Close"].values
        last = []
        for name, lvl in zip(("POC", "VAH", "VAL"), cur):
            t = touch(H, L, C, len(d) - 1, lvl)
            if t is not None:
                last.append(f"{name} tocado na última candle e {'respeitado' if t else 'rompido'}")
        notes.append(f"{tf}: VAH {vah:.0f} / POC {poc:.0f} / VAL {val:.0f}, preço {pos}; respeitados nas últimas 200: {rs}" + (f"; {'; '.join(last)}" if last else ""))
    if not sc_all:
        raise ValueError("sem dados 1h/4h")
    return sum(sc_all) / len(sc_all), " | ".join(notes)


def rsi(c, n=14):
    dl = c.diff()
    au = dl.clip(lower=0).ewm(alpha=1 / n, adjust=False).mean()
    ad = (-dl.clip(upper=0)).ewm(alpha=1 / n, adjust=False).mean()
    return 100 - 100 / (1 + au / ad.replace(0, np.nan))


def divergences(d, n=3, look=200, gap=60):
    """divergências regulares preço vs RSI (como no CVD): máximo mais alto com RSI mais baixo = baixa; mínimo mais baixo com RSI mais alto = alta."""
    r = rsi(d["Close"]).values
    H, L = d["High"].values, d["Low"].values
    N = len(d)
    rng = range(max(n, N - look), N - n)
    ph = [i for i in rng if H[i] == max(H[i - n:i + n + 1]) and not np.isnan(r[i])]
    pl = [i for i in rng if L[i] == min(L[i - n:i + n + 1]) and not np.isnan(r[i])]
    out = []
    for a, b in zip(ph, ph[1:]):
        if b - a <= gap and H[b] > H[a] and r[b] < r[a]:
            out.append(("baixa", a, b, b + n))
    for a, b in zip(pl, pl[1:]):
        if b - a <= gap and L[b] < L[a] and r[b] > r[a]:
            out.append(("alta", a, b, b + n))
    return out, r


def m_rsi():
    W = {"15m": 20, "1h": 30, "4h": 40}
    total, notes = 0, []
    for tf in ("15m", "1h", "4h"):
        d = tf_data(tf)
        if len(d) < 60:
            notes.append(f"{tf}: poucos dados")
            continue
        divs, r = divergences(d)
        H, L, C = d["High"].values, d["Low"].values, d["Close"].values
        N = len(d)
        n_ok = n_tot = 0
        for kind, a, b, s in divs:
            if s + HOR < N:
                n_tot += 1
                n_ok += int(C[s + HOR] > C[s] if kind == "alta" else C[s + HOR] < C[s])
        rate = n_ok / n_tot if n_tot else None
        act = []
        for kind, a, b, s in divs:
            if s >= N - 13:
                dead = (L[s:].min() < L[b]) if kind == "alta" else (H[s:].max() > H[b])
                if not dead:
                    act.append((kind, b, s))
        hist = f"histórico: {n_ok * 100 // n_tot}% respeitadas (n={n_tot}, {HOR} candles depois)" if n_tot else "histórico: sem casos"
        if act:
            kind, b, s = act[-1]
            f = 0.5 if (rate is not None and n_tot >= 5 and rate < 0.5) else 1
            total += (W[tf] if kind == "alta" else -W[tf]) * f
            notes.append(f"{tf}: divergência de {kind} ativa (há {N - 1 - s} candles; preço {'novo mínimo' if kind == 'alta' else 'novo máximo'}, RSI {'mais alto' if kind == 'alta' else 'mais baixo'}), RSI {r[-1]:.0f}; {hist}")
        else:
            notes.append(f"{tf}: sem divergência ativa, RSI {r[-1]:.0f}; {hist}")
    return clip(total), " | ".join(notes)


# ---------- LVNs (zonas de pouco volume) como targets ----------
LVN_OUT = {}
REACT_H = 5   # candles depois do primeiro toque para ver se atravessou ou rejeitou


def lvn_zones(d, rows=100, w=4, depth=0.55, pmin=2.0, top=4):
    """LVNs do perfil de volume das candles em d: vales entre blocos de volume. Devolve [(lo, hi, qualidade)]."""
    hs, ls, vs = d["High"].values, d["Low"].values, d["Volume"].values
    hi, lo = float(np.nanmax(hs)), float(np.nanmin(ls))
    step = (hi - lo) / rows
    if not step > 0:
        return []
    vol = np.zeros(rows)
    for h, l, v in zip(hs, ls, vs):
        if np.isnan(h) or np.isnan(l) or not v > 0:
            continue
        b0 = min(rows - 1, max(0, int((l - lo) // step)))
        b1 = min(rows - 1, max(0, int((h - lo) // step)))
        vol[b0:b1 + 1] += v / (b1 - b0 + 1)
    sm = np.array([(vol[max(i - 1, 0)] + 2 * vol[i] + vol[min(i + 1, rows - 1)]) / 4 for i in range(rows)])
    avg = sm.mean()
    pw = max(w * 3, int(rows / 6))
    cand = []
    for i in range(1, rows - 1):
        v = sm[i]
        if v > avg * depth:
            continue
        if any(sm[j] < v for j in range(max(0, i - w), min(rows - 1, i + w) + 1)):
            continue
        lp = sm[max(0, i - pw):i].max()
        rp = sm[i + 1:min(rows - 1, i + pw) + 1].max()
        prom = min(lp, rp) / max(v, avg * 0.02)
        if prom < pmin:
            continue
        thr = v + 0.5 * (avg * depth - v)
        z0 = i
        for j in range(i - 1, max(0, i - w) - 1, -1):
            if sm[j] <= thr:
                z0 = j
            else:
                break
        z1 = i
        for j in range(i + 1, min(rows - 1, i + w) + 1):
            if sm[j] <= thr:
                z1 = j
            else:
                break
        cand.append([lo + z0 * step, lo + (z1 + 1) * step, prom, i])
    out = []
    for _ in range(top):
        b = max(cand, key=lambda x: x[2], default=None)
        if not b or b[2] <= 0:
            break
        out.append((b[0], b[1], b[2]))
        pi = b[3]
        for x in cand:
            if abs(x[3] - pi) <= 2 * w:
                x[2] = 0
    return out


def lvn_react(d, n=200):
    """Reação às LVNs anteriores: com as LVNs das 200 candles anteriores a cada candle, vê o que o preço fez depois do primeiro toque."""
    H, L, C = d["High"].values, d["Low"].values, d["Close"].values
    N = len(d)
    thr_n = through = reject = 0
    last = {}
    for i in range(max(n, N - n), N - REACT_H):
        for z0, z1, q in lvn_zones(d.iloc[i - n:i]):
            if not (L[i] <= z1 and H[i] >= z0):
                continue
            pc = C[i - 1]
            if z0 <= pc <= z1:
                continue
            key = round((z0 + z1) / 2 / 10)
            if i - last.get(key, -99) <= REACT_H:
                last[key] = i
                continue
            last[key] = i
            side = 1 if pc > z1 else -1
            fc = C[i + REACT_H]
            if side == 1:
                if fc < z0:
                    through += 1
                elif fc > z1:
                    reject += 1
            else:
                if fc > z1:
                    through += 1
                elif fc < z0:
                    reject += 1
            thr_n += 1
    dec = through + reject
    return {"n": int(thr_n), "through": int(through * 100 // dec) if dec else None,
            "reject": int(reject * 100 // dec) if dec else None}


def m_lvn():
    W = {"15m": 15, "1h": 25, "4h": 35}
    total, notes = 0.0, []
    for tf in ("15m", "1h", "4h"):
        d = tf_data(tf)
        if len(d) < 220:
            notes.append(f"{tf}: poucos dados")
            continue
        zs = lvn_zones(d.tail(200))
        ups, dns = [], []
        for lo, hi, q in zs:
            mid = (lo + hi) / 2
            item = {"mid": round(mid, 1), "lo": round(lo, 1), "hi": round(hi, 1), "dist": round(abs(mid - spot), 1), "q": round(float(q), 1)}
            (ups if mid > spot else dns).append(item)
        up = min(ups, key=lambda x: x["dist"]) if ups else None
        dn = min(dns, key=lambda x: x["dist"]) if dns else None
        re = lvn_react(d)
        LVN_OUT[tf] = {"up": up, "dn": dn, "react": re}
        tgt = None
        if up and dn:
            tgt = up if up["dist"] < dn["dist"] else dn
        else:
            tgt = up or dn
        if tgt:
            f = 0.5 if (re["n"] >= 5 and re["through"] is not None and re["through"] < 40) else 1
            total += (W[tf] if tgt is up else -W[tf]) * f
        txt = f"{tf}: " + (f"▲ {up['mid']:.0f} (+{up['dist']:.0f})" if up else "sem LVN acima") + " / " + (f"▼ {dn['mid']:.0f} (−{dn['dist']:.0f})" if dn else "sem LVN abaixo")
        if re["n"]:
            txt += f"; no passado, ao tocar numa LVN: atravessou {re['through']}% / rejeitou {re['reject']}% (n={re['n']})" if re["through"] is not None else f"; {re['n']} toques sem desfecho claro"
        notes.append(txt)
    return clip(total), " | ".join(notes)



# ---------- Daily Open: manipulação abaixo/acima do open do dia ----------
DOPEN_TOL = 5   # pontos de tolerância para contar como varrido


def m_dopen():
    """Open do dia = abertura da sessão CME (18:00 NY). Regra do teu plano: o primeiro lado em que o preço sai do open é a
    manipulação; se depois volta e passa para o outro lado, a manipulação está feita e o mercado tende a ir nesse sentido."""
    d = intraday("15m", "59d")
    day = (d.index - pd.Timedelta(hours=18)).normalize()
    x = d[day == day[-1]]
    if len(x) < 4:
        raise ValueError("sem sessão de hoje")
    op = float(x["Open"].iloc[0])
    H, L, C = x["High"].values, x["Low"].values, x["Close"].values
    lo, hi, px = float(L.min()), float(H.max()), float(C[-1])
    side = 0
    for h, l, c in zip(H, L, C):
        dn_, up_ = l < op - DOPEN_TOL, h > op + DOPEN_TOL
        if dn_ and up_:
            side = -1 if c < op else 1
            break
        if dn_:
            side = -1
            break
        if up_:
            side = 1
            break
    pos = "acima" if px > op else "abaixo"
    if side == 0:
        sc, t = 0, "ainda não saiu do open"
    elif side == -1:
        if px > op + DOPEN_TOL:
            sc, t = 70, "varreu primeiro abaixo do open e passou para cima: manipulação em baixa feita, tende a subir"
        elif px < op - DOPEN_TOL:
            sc, t = -30, "saiu para baixo do open e continua abaixo: ainda sem manipulação feita"
        else:
            sc, t = 0, "voltou ao open depois de sair para baixo: a decidir"
    else:
        if px < op - DOPEN_TOL:
            sc, t = -70, "varreu primeiro acima do open e passou para baixo: manipulação em alta feita, tende a descer"
        elif px > op + DOPEN_TOL:
            sc, t = 30, "saiu para cima do open e continua acima: ainda sem manipulação feita"
        else:
            sc, t = 0, "voltou ao open depois de sair para cima: a decidir"
    return sc, f"open do dia {op:.0f}: {t}. Mínimo {lo:.0f} ({lo - op:+.0f}), máximo {hi:.0f} ({hi - op:+.0f}); preço {px:.0f} {pos} do open ({px - op:+.0f})"


MODS = [("amd", "AMD / DOL (plano)", 15, m_amd), ("struct", "Manipulação / estrutura", 15, m_struct),
        ("vp", "Volume Profile", 8, m_vp), ("candles", "Daily Candles", 10, m_candles),
        ("pat", "Known Patterns", 4, None), ("pct", "Percentis", 20, m_pct),
        ("trend", "Trends", 15, m_trend), ("bet", "Betting Markets", 8, None),
        ("macro", "Macro Economics", 15, m_macro), ("season", "Seasonality", 10, m_season),
        ("vp200", "Volume Profile 200c (1h e 4h)", 8, m_vp200), ("rsi", "RSI divergências (15m, 1h, 4h)", 8, m_rsi),
        ("lvn", "LVN targets (15m, 1h, 4h)", 10, m_lvn),
        ("dopen", "Daily Open (manipulação do dia)", 12, m_dopen)]

mods, total = [], 0
for k, name, w, f in MODS:
    if f is None:
        sc, note = 0, "sem fonte automática"
    else:
        try:
            sc, note = f()
        except Exception as e:
            sc, note = 0, "erro: " + str(e)[:80]
    sc = round(clip(sc))
    c = round(sc / 100 * w)
    total += c
    mods.append({"k": k, "name": name, "weight": w, "score": sc, "contrib": c, "note": note})

total = round(total * 100 / sum(w for _, _, w, _ in MODS))
up = round(clip(50 + total * 0.72, 5, 95))
label = ("Muito bearish" if total <= -40 else "Bearish" if total <= -10 else
         "Muito bullish" if total >= 40 else "Bullish" if total >= 10 else "Neutro")
try:
    import panel
    PANEL = panel.build(spot)
except Exception as e:
    PANEL = {"error": str(e)[:120]}
out = {"updated": datetime.now(timezone.utc).isoformat(), "spot": round(spot, 1),
       "prev": round(prev, 1), "price_src": nqdaily.STATUS["src"], "total": total, "label": label, "up": up,
       "levels": LEVELS, "lvn": LVN_OUT, "panel": PANEL, "modules": mods}
os.makedirs("docs", exist_ok=True)
with open("docs/data.json", "w") as fh:
    def _j(o):
        try:
            import numpy as _n
            if isinstance(o, _n.integer): return int(o)
            if isinstance(o, _n.floating): return None if _n.isnan(o) else float(o)
            if isinstance(o, _n.bool_): return bool(o)
            if isinstance(o, _n.ndarray): return o.tolist()
        except Exception: pass
        return str(o)
    json.dump(out, fh, ensure_ascii=False, indent=1, default=_j)
print(label, total)
