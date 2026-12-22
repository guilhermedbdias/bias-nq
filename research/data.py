import io, os, re, time, zipfile, requests, numpy as np, pandas as pd
from concurrent.futures import ThreadPoolExecutor
H={"User-Agent":"Mozilla/5.0"}
def hd(y,m=None):
    f=f"cache/{y}{m or ''}.pkl"
    if os.path.exists(f): return pd.read_pickle(f)
    u=f"https://www.histdata.com/download-free-forex-historical-data/?/ascii/1-minute-bar-quotes/nsxusd/{y}"+(f"/{m}" if m else "")
    for a in range(3):
        try:
            r=requests.get(u,headers=H,timeout=40); tk=re.search(r'id="tk" value="([^"]+)"',r.text)
            p=requests.post("https://www.histdata.com/get.php",headers={**H,"Referer":u},data={"tk":tk[1],"date":str(y),"datemonth":f"{y}{m:02d}" if m else str(y),"platform":"ASCII","timeframe":"M1","fxpair":"NSXUSD"},timeout=180)
            z=zipfile.ZipFile(io.BytesIO(p.content)); n=[x for x in z.namelist() if x.endswith(".csv")][0]
            d=pd.read_csv(z.open(n),sep=";",header=None,names=["t","o","h","l","c","v"])
            d["t"]=pd.to_datetime(d["t"],format="%Y%m%d %H%M%S"); d=d.drop(columns="v"); os.makedirs("cache",exist_ok=True)
            if not m or m<12: d.to_pickle(f)
            return d
        except Exception as e: err=e; time.sleep(2)
    print("falhou",y,m,repr(err)[:100]); return None
def minutes():
    J=[(y,None) for y in range(2010,2026)]+[(2026,m) for m in range(1,13)]
    with ThreadPoolExecutor(3) as ex: L=[x for x in ex.map(lambda a:hd(*a),J) if x is not None]
    d=pd.concat(L).drop_duplicates("t").sort_values("t")
    d.index=pd.DatetimeIndex(d.pop("t")).tz_localize("Etc/GMT+5").tz_convert("America/New_York")
    return d
def days(d):
    """dict dia -> array [min desde 18:00, o,h,l,c]"""
    loc=d.index.tz_localize(None); s=(loc+pd.Timedelta(hours=6)); day=s.normalize()
    mi=((s-day).total_seconds()//60).astype(int).values
    A=np.column_stack([mi,d.o.values,d.h.values,d.l.values,d.c.values]); k=day.values
    cut=np.flatnonzero(k[1:]!=k[:-1])+1; out={}
    for a,b in zip(np.r_[0,cut],np.r_[cut,len(k)]):
        out[pd.Timestamp(k[a])]=A[a:b]
    return out
OPEN=930; CLOSE=1320  # 9:30 e 16:00 em minutos desde as 18:00
