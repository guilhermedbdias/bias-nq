import yfinance as yf, pandas as pd
from concurrent.futures import ThreadPoolExecutor
def g(a):
    s,p,i=a
    try:
        d=yf.download(s,period=p,interval=i,auto_adjust=True,progress=False)
        if isinstance(d.columns,pd.MultiIndex): d.columns=d.columns.get_level_values(0)
        if d.index.tz is not None: d.index=d.index.tz_convert("America/New_York")
        return a,d
    except Exception as e: return a,repr(e)
J=[(s,p,i) for s in("NQ=F","MNQ=F") for p,i in(("60d","5m"),("60d","15m"),("60d","30m"),("60d","60m"),("7d","1m"),("60d","1d"),("60d","1wk"))]
for a,d in ThreadPoolExecutor(2).map(g,J):
    if isinstance(d,str): print(a,d); continue
    if a[2] in("1d","1wk"): print(a,d.tail(9)[["Open","High","Low","Close"]].round(2).to_string()); continue
    x=d[(d.index>="2026-11-29")]; k=(x.index.tz_localize(None)+pd.Timedelta(hours=6)).normalize()
    f=x.groupby(k).apply(lambda q:pd.Series(dict(t=q.index[0].strftime("%a %H:%M"),o=q.Open.iloc[0],h=q.High.iloc[0],l=q.Low.iloc[0],c=q.Close.iloc[0],v=q.Volume.iloc[0]))); f=f[[i.weekday()==0 or i>=pd.Timestamp("2026-12-16") for i in f.index]]; print(a,"\n",f.round(2).to_string())
