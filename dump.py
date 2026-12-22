import pickle, hub  # guarda preços para testes
D = {}
for a in (("NQ=F", "60d", "5m"), ("NQ=F", "7d", "1m"), ("^NDX", "60d", "5m"), ("^NDX", "5d", "1m"), ("QQQ", "5d", "1m"), ("^VIX", "1y", "1d"), ("^VXN", "1y", "1d"), ("^VIX3M", "1y", "1d"), ("NQ=F", "720d", "60m"), ("ES=F", "60d", "5m"), ("ES=F", "7d", "1m"), ("ES=F", "720d", "60m"), ("NQ=F", "2y", "1d")):
    try: D[a] = hub.yf_bars(*a)
    except Exception as e: print(a, e)
pickle.dump({k: (v.reset_index().to_dict("list"), v.index.name, str(v.index.tz) if v.index.tz is not None else None) for k, v in D.items()}, open("dump.pkl", "wb"))
