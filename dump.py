import pickle, hub, requests, pandas as pd, yfinance as yf  # guarda cadeias de opções para testes
D = {"agora": pd.Timestamp.now(tz="America/New_York").isoformat()}
for a in (("NQ=F", "7d", "1m"), ("^NDX", "5d", "1m"), ("QQQ", "5d", "1m"), ("QQQ", "60d", "5m"), ("^NDX", "60d", "5m"), ("NQ=F", "60d", "5m"), ("QQQ", "720d", "60m"), ("NQ=F", "720d", "60m")):
    try: D[a] = hub.yf_bars(*a)
    except Exception as e: print(a, e)
try:
    D[("QQQ", "pre")] = yf.Ticker("QQQ").history(period="5d", interval="1m", prepost=True)
except Exception as e: print("pre", e)
D = {k: (v.reset_index().to_dict("list"), v.index.name, str(v.index.tz) if v.index.tz is not None else None) if hasattr(v, "index") and not isinstance(v, str) else v for k, v in D.items()}
C = {}
for s in ("QQQ", "^NDX"):
    t = yf.Ticker(s)
    for e in t.options[:14]:
        try:
            c = t.option_chain(e)
            o = pd.concat([c.calls.assign(call=True), c.puts.assign(call=False)])
            C[(s, e)] = o[["strike", "call", "bid", "ask", "lastPrice", "openInterest", "volume", "impliedVolatility", "lastTradeDate"]].astype({"lastTradeDate": str}).to_dict("list")
        except Exception as x: print(s, e, x)
D["cadeias"] = C
for s in ("QQQ", "_NDX"):
    try:
        r = requests.get(f"https://cdn.cboe.com/api/global/delayed_quotes/options/{s}.json", timeout=30, headers={"User-Agent": "Mozilla/5.0"})
        print("cboe", s, r.status_code, len(r.content))
        if r.ok:
            j = r.json(); d = j["data"]; print(j.get("timestamp"), {k: v for k, v in d.items() if k != "options"}, len(d["options"]), d["options"][:2]); D["cboe" + s] = j
    except Exception as x: print("cboe", s, x)
pickle.dump(D, open("dump.pkl", "wb"))
