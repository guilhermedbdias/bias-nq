"""Painel de bias: 11 fatores, cada um +1 / 0 / -1, mesmo peso.

Corre dentro do compute.py (panel.build(spot)). Se um fator falhar, fica a 0
com "sem dados" e os outros continuam. Nada aqui consegue partir o compute.py.

Dados manuais / plano B: docs/manual.json (podes editar no GitHub).
Todos os limiares estão no topo para ajustares sem mexer na lógica.
"""
import io, json, os, re, math
from datetime import datetime, date, timezone
import numpy as np
import pandas as pd
import yfinance as yf
import nqdaily

# ----------------------------- LIMIARES (editáveis) ---------------------------
VIX_FEAR = 28            # VIX >= isto => medo (-1)
VIX_SPIKE_5D = 0.20      # VIX sobe >=20% em 5 dias => -1
VIX_CALM_FROM_PEAK = 0.75  # VIX <= 75% do pico de 30d (e < 26) => volatilidade a normalizar (+1)
RATE_HIGH = 4.75         # 10Y >= isto => pressão (-1)
RATE_LOW = 4.00          # 10Y <= isto => alívio (+1)
RATE_MOVE_BP = 25        # variação 20d que anula/ativa o sinal
AAII_BEAR = 40.0         # bears >= 40% => contrarian bullish
AAII_BULL = 50.0         # bulls >= 50% => contrarian bearish
AAII_STALE_DAYS = 21     # dado AAII mais velho que isto => 0
FED_PRICED = 85          # >= 85% já está "priced in" => 0
FED_LEAN = 50            # entre 50 e 85 => direção
LABOR_EVENT_DAYS = 3     # NFP a <=3 dias => 0 (risco de evento)
COT_LOW, COT_HIGH = 25, 75  # percentil 3 anos dos fundos alavancados
VXN_VS_VIX_HIGH = 1.50   # VXN/VIX >= isto => medo específico de tech (-1)
VXN_VS_VIX_LOW = 1.25    # <= isto (e VXN a descer) => +1

MANUAL_PATH = "docs/manual.json"
HIST_PATH = "docs/panel_hist.json"
UA = {"User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/120 Safari/537.36"}


# ----------------------------- utilitários ------------------------------------
def _hist(t, period, interval="1d"):
    d = yf.download(t, period=period, interval=interval, auto_adjust=True, progress=False)
    if isinstance(d.columns, pd.MultiIndex):
        d.columns = d.columns.get_level_values(0)
    d = d.dropna(subset=["Close"])
    d.index = pd.to_datetime(d.index).tz_localize(None)
    return d["Close"].astype(float)


def _get(url, **kw):
    import requests
    r = requests.get(url, headers=UA, timeout=25, **kw)
    r.raise_for_status()
    return r


def _manual():
    try:
        with open(MANUAL_PATH) as fh:
            return json.load(fh)
    except Exception:
        return {}


def _days_since(iso):
    try:
        return (datetime.now(timezone.utc).date() - date.fromisoformat(iso[:10])).days
    except Exception:
        return None


def _pt(d):
    try:
        return date.fromisoformat(d[:10]).strftime("%d/%m")
    except Exception:
        return str(d)


def F(k, name, score, reason, src="auto", asof=None):
    return {"k": k, "name": name, "score": int(score), "reason": reason, "src": src, "asof": asof}


# ----------------------------- fatores ----------------------------------------
def f_vol(ctx):
    v = ctx["vix"]
    cur, mx = v.iloc[-1], v.iloc[-30:].max()
    c5 = cur / v.iloc[-6] - 1
    if cur >= VIX_FEAR or c5 >= VIX_SPIKE_5D:
        s, t = -1, "medo elevado ou a subir depressa"
    elif cur <= VIX_CALM_FROM_PEAK * mx and cur < 26:
        s, t = 1, "volatilidade a normalizar depois do pico"
    else:
        s, t = 0, "sem sinal claro"
    return F("vol", "Contexto de volatilidade", s,
             f"VIX {cur:.1f}, pico 30d {mx:.1f} ({cur / mx - 1:+.0%}), 5d {c5:+.0%}: {t}.", asof=str(v.index[-1].date()))


def f_price(ctx):
    c = ctx["nq"]
    cur, ma20 = c.iloc[-1], c.iloc[-20:].mean()
    r2, r5 = cur / c.iloc[-3] - 1, cur / c.iloc[-6] - 1
    above = cur > ma20
    if above and r5 > 0:
        s, t = 1, "acima da média de 20 dias e a subir"
    elif (not above) and r5 < 0:
        s, t = -1, "abaixo da média de 20 dias e a cair"
    else:
        s, t = 0, "sinais mistos (ressalto/recuo dentro de contexto contrário)"
    return F("price", "Preço NQ", s,
             f"2d {r2:+.1%}, 5d {r5:+.1%}, {'acima' if above else 'abaixo'} da média de 20d ({ma20:,.0f}): {t}.",
             asof=str(c.index[-1].date()))


def f_trend(ctx):
    c = ctx["nq"]
    cur = c.iloc[-1]
    ma50, ma200 = c.iloc[-50:].mean(), c.iloc[-200:].mean()
    last, prev = c.iloc[-20:], c.iloc[-40:-20]
    hh, hl = last.max() > prev.max(), last.min() > prev.min()
    struct = "máximos e mínimos mais altos" if (hh and hl) else "máximos e mínimos mais baixos" if (not hh and not hl) else "estrutura mista"
    if cur > ma50 and cur > ma200:
        s = 1
    elif cur < ma50 and cur < ma200:
        s = -1
    else:
        s = 0
    pos = "acima" if cur > ma50 and cur > ma200 else "abaixo" if cur < ma50 and cur < ma200 else "entre"
    return F("trend", "Tendência diária (HTF)", s,
             f"{struct} (20d vs 20d anteriores); preço {pos} das médias de 50 ({ma50:,.0f}) e 200 dias ({ma200:,.0f}).",
             asof=str(c.index[-1].date()))


def _aaii_fetch():
    t = _get("https://www.aaii.com/sentimentsurvey").text
    t = re.sub(r"<[^>]+>", " ", t)
    t = re.sub(r"\s+", " ", t)
    m = re.search(r"Week ending ([A-Za-z]+ \d{1,2}, \d{4}).{0,40}?Bullish ([\d.]+)%.{0,40}?Neutral ([\d.]+)%.{0,40}?Bearish ([\d.]+)%", t)
    if not m:
        raise ValueError("AAII: formato mudou")
    d = datetime.strptime(m.group(1), "%B %d, %Y").date().isoformat()
    return {"asof": d, "bull": float(m.group(2)), "neut": float(m.group(3)), "bear": float(m.group(4))}


def f_aaii(ctx):
    man = ctx["man"].get("aaii")
    src = "auto"
    try:
        a = _aaii_fetch()
    except Exception:
        a, src = man, "manual"
    if not a:
        return F("aaii", "Retalho (AAII)", 0, "sem dados (preenche docs/manual.json).", "sem dados")
    age = _days_since(a["asof"])
    if age is not None and age > AAII_STALE_DAYS:
        return F("aaii", "Retalho (AAII)", 0,
                 f"último dado de {_pt(a['asof'])} (bears {a['bear']:.1f}%) já é velho ({age} dias): atualiza docs/manual.json.",
                 "desatualizado", a["asof"])
    if a["bear"] >= AAII_BEAR and a["bear"] > a["bull"]:
        s, t = 1, "pessimismo do retalho alto: sinal contrarian bullish"
    elif a["bull"] >= AAII_BULL:
        s, t = -1, "otimismo do retalho extremo: sinal contrarian bearish"
    else:
        s, t = 0, "sentimento perto do normal"
    return F("aaii", "Retalho (AAII)", s,
             f"Bears {a['bear']:.1f}% vs média 31,5%; bulls {a['bull']:.1f}% (semana de {_pt(a['asof'])}): {t}.", src, a["asof"])


def f_season(ctx):
    c = _hist("^NDX", "max")
    m = c.groupby(c.index.to_period("M")).last()
    r = m.pct_change().dropna()
    r = r[r.index.year >= datetime.now().year - 25]
    mon = datetime.now().month
    sub = r[r.index.month == mon]
    avg, hit, n = sub.mean() * 100, (sub > 0).mean() * 100, len(sub)
    if avg >= 0.8 and hit >= 60:
        s, t = 1, "mês historicamente forte"
    elif avg <= 0 or hit < 45:
        s, t = -1, "mês historicamente fraco"
    else:
        s, t = 0, "mês sem vantagem clara"
    nome = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho", "agosto", "setembro", "outubro", "novembro", "dezembro"][mon - 1]
    return F("season", "Sazonalidade", s,
             f"Nasdaq-100 em {nome}: média {avg:+.1f}%, positivo {hit:.0f}% das vezes ({n} anos): {t}.")


def f_rates(ctx):
    y = ctx["tnx"]
    if y.iloc[-1] > 20:
        y = y / 10
    cur = y.iloc[-1]
    ch = (cur - y.iloc[-21]) * 100
    s = -1 if cur >= RATE_HIGH else 1 if cur <= RATE_LOW else 0
    if s == -1 and ch <= -RATE_MOVE_BP:
        s = 0
    if s == 0 and ch >= RATE_MOVE_BP:
        s = -1
    if s == 0 and ch <= -RATE_MOVE_BP:
        s = 1
    t = {-1: "yield alta pesa em tecnologia", 0: "sem pressão clara", 1: "yield baixa/a aliviar ajuda"}[s]
    return F("rates", "Taxas (10Y)", s, f"10Y em {cur:.2f}% ({ch:+.0f} pb em 20 dias): {t}.", asof=str(y.index[-1].date()))


def _fred(sid):
    t = _get(f"https://fred.stlouisfed.org/graph/fredgraph.csv?id={sid}").text
    df = pd.read_csv(io.StringIO(t))
    df.columns = ["d", "v"]
    df["v"] = pd.to_numeric(df["v"], errors="coerce")
    df = df.dropna()
    df["d"] = pd.to_datetime(df["d"])
    return df.set_index("d")["v"]


def f_cpi(ctx):
    src, asof = "auto", None
    try:
        s = _fred("CPILFESL")
        mom = (s.pct_change() * 100).dropna().iloc[-3:].round(1).tolist()
        asof = str(s.index[-1].date())
    except Exception:
        man = ctx["man"].get("cpi")
        if not man:
            return F("cpi", "Inflação (Core CPI)", 0, "sem dados (preenche docs/manual.json).", "sem dados")
        mom, asof, src = man["mom"], man["asof"], "manual"
    if all(x >= 0.3 for x in mom):
        s_, t = -1, "inflação core teimosa"
    elif all(x <= 0.2 for x in mom):
        s_, t = 1, "inflação core a arrefecer"
    else:
        s_, t = 0, "leituras mistas"
    lst = ", ".join(f"{x:+.1f}%" for x in mom)
    return F("cpi", "Inflação (Core CPI)", s_, f"Core CPI m/m nos últimos 3 meses: {lst}: {t}.", src, asof)


def _kalshi_fed():
    j = _get("https://api.elections.kalshi.com/trade-api/v2/markets",
             params={"series_ticker": "KXFEDDECISION", "status": "open", "limit": 200}).json()
    ms = j.get("markets", [])
    if not ms:
        raise ValueError("sem mercados")
    ev = min({m["event_ticker"]: m.get("close_time") or m.get("expiration_time") or "" for m in ms}.items(), key=lambda x: x[1])[0]
    hike = hold = cut = 0.0
    for m in ms:
        if m["event_ticker"] != ev:
            continue
        p = m.get("last_price") or m.get("yes_bid") or 0
        lab = (m.get("yes_sub_title") or m.get("subtitle") or m.get("title") or "").lower()
        if "hike" in lab or "raise" in lab or "increase" in lab:
            hike += p
        elif "cut" in lab or "lower" in lab or "decrease" in lab:
            cut += p
        else:
            hold += p
    tot = hike + hold + cut
    if tot <= 0:
        raise ValueError("preços vazios")
    return {"hike": hike / tot * 100, "hold": hold / tot * 100, "cut": cut / tot * 100,
            "asof": datetime.now(timezone.utc).date().isoformat(), "meeting": ev}


def f_fed(ctx):
    src = "auto"
    try:
        f = _kalshi_fed()
    except Exception:
        f, src = ctx["man"].get("fed"), "manual"
    if not f:
        return F("fed", "Fed (mercados de previsão)", 0, "sem dados (preenche docs/manual.json).", "sem dados")
    h, c = f["hike"], f["cut"]
    age = _days_since(f["asof"])
    old = " (dado velho: atualiza docs/manual.json)" if (src == "manual" and age is not None and age > 7) else ""
    if h >= FED_PRICED or c >= FED_PRICED:
        s, t = 0, "decisão já está nos preços, pouco espaço para surpresa"
    elif FED_LEAN <= h:
        s, t = -1, "subida provável mas não garantida: risco hawkish"
    elif FED_LEAN <= c:
        s, t = 1, "corte provável mas não garantido: viés dovish"
    else:
        s, t = 0, "mercado dividido"
    main = f"subida {h:.0f}%" if h >= c else f"corte {c:.0f}%"
    return F("fed", "Fed (mercados de previsão)", s,
             f"Próxima reunião: {main}, manter {f['hold']:.0f}%: {t}{old}.", src, f["asof"])


def f_labor(ctx):
    man = ctx["man"]
    rel = man.get("labor_release")
    left = None
    if rel:
        try:
            left = (date.fromisoformat(rel) - datetime.now(timezone.utc).date()).days
        except Exception:
            left = None
    try:
        pay = _fred("PAYEMS").diff().dropna().iloc[-3:]
        un = _fred("UNRATE")
        avg, du = pay.mean(), un.iloc[-1] - un.iloc[-4]
        txt = f"emprego +{avg:.0f}k/mês (média 3m), desemprego {un.iloc[-1]:.1f}% ({du:+.1f} pp em 3m)"
        asof, src = str(un.index[-1].date()), "auto"
        if left is not None and 0 <= left <= LABOR_EVENT_DAYS:
            return F("labor", "Emprego (NFP)", 0, f"Relatório em {left} dia(s) ({_pt(rel)}): risco de evento; {txt}.", src, asof)
        if avg >= 100 and du <= 0:
            s, t = 1, "mercado de trabalho firme"
        elif avg < 50 or du >= 0.3:
            s, t = -1, "mercado de trabalho a enfraquecer"
        else:
            s, t = 0, "leitura neutra"
        return F("labor", "Emprego (NFP)", s, f"{txt}: {t}.", src, asof)
    except Exception:
        if left is not None and 0 <= left <= LABOR_EVENT_DAYS:
            return F("labor", "Emprego (NFP)", 0, f"Relatório em {left} dia(s) ({_pt(rel)}): risco de evento.", "manual", rel)
        return F("labor", "Emprego (NFP)", 0, "sem dados.", "sem dados")


def f_cot(ctx):
    src = "auto"
    try:
        j = _get("https://publicreporting.cftc.gov/resource/gpe5-46if.json",
                 params={"cftc_contract_market_code": "209742", "$order": "report_date_as_yyyy_mm_dd DESC", "$limit": 160}).json()
        net = [int(float(x["lev_money_positions_long"])) - int(float(x["lev_money_positions_short"])) for x in j]
        cur = net[0]
        pct = float((np.array(net) <= cur).mean() * 100)
        asof = j[0]["report_date_as_yyyy_mm_dd"][:10]
    except Exception:
        m = ctx["man"].get("cot")
        if not m:
            return F("cot", "COT NQ (fundos alavancados)", 0, "sem dados (preenche docs/manual.json).", "sem dados")
        cur, pct, asof, src = m["net"], m["pct"], m["asof"], "manual"
    if pct <= COT_LOW:
        s, t = 1, "fundos muito vendidos: combustível para short squeeze (contrarian)"
    elif pct >= COT_HIGH:
        s, t = -1, "fundos muito comprados: posicionamento crowded (contrarian)"
    else:
        s, t = 0, "posicionamento a meio da gama"
    lado = "vendidos" if cur < 0 else "comprados"
    return F("cot", "COT NQ (fundos alavancados)", s,
             f"Fundos alavancados {lado} {abs(cur):,} contratos (percentil {pct:.0f}% em 3 anos, dados de {_pt(asof)}): {t}.", src, asof)


def f_vxn(ctx):
    vx, vi = ctx["vxn"], ctx["vix"]
    r = vx.iloc[-1] / vi.iloc[-1]
    c5 = vx.iloc[-1] / vx.iloc[-6] - 1
    if r >= VXN_VS_VIX_HIGH:
        s, t = -1, "medo especificamente em tecnologia"
    elif r <= VXN_VS_VIX_LOW and c5 <= 0:
        s, t = 1, "sem prémio de medo extra em tech"
    else:
        s, t = 0, "prémio de medo tech normal/elevado, sem extremo"
    return F("vxn", "Medo do Nasdaq (VXN)", s, f"VXN {vx.iloc[-1]:.1f} vs VIX {vi.iloc[-1]:.1f} (rácio {r:.2f}), VXN 5d {c5:+.0%}: {t}.",
             asof=str(vx.index[-1].date()))


ORDER = [("vol", "Contexto de volatilidade", f_vol), ("price", "Preço NQ", f_price), ("trend", "Tendência diária (HTF)", f_trend),
         ("aaii", "Retalho (AAII)", f_aaii), ("season", "Sazonalidade", f_season), ("rates", "Taxas (10Y)", f_rates),
         ("cpi", "Inflação (Core CPI)", f_cpi), ("fed", "Fed (mercados de previsão)", f_fed), ("labor", "Emprego (NFP)", f_labor),
         ("cot", "COT NQ (fundos alavancados)", f_cot), ("vxn", "Medo do Nasdaq (VXN)", f_vxn)]


def label(total):
    a = abs(total)
    if a == 0:
        return "Neutro"
    side = "bullish" if total > 0 else "bearish"
    return ("Ligeiramente " if a <= 2 else "Muito " if a >= 6 else "") + side


def _loaders():
    return {"nq": lambda: nqdaily.fix(_hist("NQ=F", "2y").to_frame("Close"))["Close"], "vix": lambda: _hist("^VIX", "6mo"),
            "vxn": lambda: _hist("^VXN", "6mo"), "tnx": lambda: _hist("^TNX", "6mo")}


def build(spot=None, ctx=None):
    man = _manual()
    if ctx is None:
        ctx = {}
        for k, fn in _loaders().items():
            try:
                ctx[k] = fn()
            except Exception:
                ctx[k] = None
    ctx["man"] = man
    ov = man.get("override", {})
    fs = []
    for k, name, fn in ORDER:
        if k in ov and "score" in ov[k]:
            fs.append(F(k, name, max(-1, min(1, int(ov[k]["score"]))), ov[k].get("reason", "definido à mão"), "manual", ov[k].get("asof")))
            continue
        try:
            fs.append(fn(ctx))
        except Exception as e:
            fs.append(F(k, name, 0, "sem dados (" + type(e).__name__ + ").", "sem dados"))
    total = sum(f["score"] for f in fs)
    out = {"score": total, "n": len(fs), "label": label(total),
           "bull": sum(1 for f in fs if f["score"] > 0), "bear": sum(1 for f in fs if f["score"] < 0),
           "neutral": sum(1 for f in fs if f["score"] == 0),
           "sem_dados": sum(1 for f in fs if f["src"] in ("sem dados", "desatualizado")),
           "factors": fs, "updated": datetime.now(timezone.utc).isoformat()}
    _log(out, spot)
    return out


def _log(out, spot):
    """Diário do painel: serve para medir, mais tarde, se isto acerta ou não."""
    try:
        h = []
        if os.path.exists(HIST_PATH):
            with open(HIST_PATH) as fh:
                h = json.load(fh)
        d = datetime.now(timezone.utc).date().isoformat()
        h = [x for x in h if x.get("d") != d]
        h.append({"d": d, "score": out["score"], "spot": None if spot is None else round(float(spot), 1),
                  "f": {f["k"]: f["score"] for f in out["factors"]}})
        os.makedirs("docs", exist_ok=True)
        with open(HIST_PATH, "w") as fh:
            json.dump(h[-500:], fh, ensure_ascii=False)
    except Exception:
        pass
