import requests, json, lzma, struct, time, datetime as dt
H={"User-Agent":"Mozilla/5.0"}
def t(name,f):
    s=time.time()
    try: print("==",name,f(),f"{time.time()-s:.1f}s")
    except Exception as e: print("==",name,"ERRO",repr(e)[:200])
def cboe(s):
    r=requests.get(f"https://cdn.cboe.com/api/global/delayed_quotes/options/{s}.json",headers=H,timeout=60); r.raise_for_status()
    j=r.json(); d=j["data"]; o=d["options"]
    print({k:v for k,v in d.items() if k!="options"}, j.get("timestamp"))
    print(o[len(o)//2]); ex=sorted({x["option"][-15:-9] for x in o}); print(ex[:12],len(ex))
    return len(o), sum(x["open_interest"] for x in o), sum(1 for x in o if x["gamma"]), len(r.content)
for s in ("_NDX","QQQ","_VIX"): t("cboe "+s,lambda:cboe(s))
def duka(y,m,d,sym="USATECHIDXUSD"):
    r=requests.get(f"https://datafeed.dukascopy.com/datafeed/{sym}/{y}/{m-1:02d}/{d:02d}/BID_candles_min_1.bi5",headers=H,timeout=30)
    if r.status_code!=200 or not r.content: return r.status_code,len(r.content)
    b=lzma.decompress(r.content); n=len(b)//24
    return n,struct.unpack(">5if",b[:24]),struct.unpack(">5if",b[24*900:24*901])
for a in ((2012,3,6),(2014,3,6),(2018,3,6),(2024,3,6),(2026,12,18)): t(f"duka {a}",lambda:duka(*a))
import yfinance as yf
def y(tk,p,i,**k):
    d=yf.download(tk,period=p,interval=i,progress=False,auto_adjust=True,**k); return len(d),str(d.index[0]),str(d.index[-1])
for a in (("^NDX","max","1d"),("QQQ","max","1d"),("NQ=F","max","1d"),("NQ=F","730d","1h"),("NQ=F","60d","5m"),("NQ=F","7d","1m"),("QQQ","5d","1m"),("^VXN","max","1d"),("^VIX3M","max","1d"),("^VIX9D","max","1d"),("^VVIX","max","1d"),("ES=F","60d","5m"),("^NDX","5d","1m")): t("yf "+str(a),lambda:y(*a))
t("yf QQQ prepost",lambda:y("QQQ","5d","1m",prepost=True))
t("calendar",lambda:(lambda r:(r.status_code,r.text[:600]))(requests.get("https://nfs.faireconomy.media/ff_calendar_thisweek.json",headers=H,timeout=30)))
