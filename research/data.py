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
    # O ficheiro diz "EST sem hora de verão", mas a abertura das 09:30 está sempre às 09:30 do ficheiro: já vem em hora de Nova Iorque.
    # Desde 2019 muda com o relógio de Londres (Londres menos 5 horas), por isso falha 3 semanas em março e 1 em outubro/novembro. Confirmado em horas.py.
    t=pd.DatetimeIndex(d.pop("t")); k=dict(ambiguous=True,nonexistent="shift_forward"); u=np.ones(len(t),bool)
    ny=t.tz_localize("America/New_York",**k); ln=(t+pd.Timedelta(hours=5)).tz_localize("Europe/London",**k).tz_convert("America/New_York")
    d.index=pd.DatetimeIndex(np.where(t.year>=2019,ln.tz_convert("UTC").tz_localize(None).values,ny.tz_convert("UTC").tz_localize(None).values)).tz_localize("UTC").tz_convert("America/New_York")
    return d[~d.index.duplicated()].sort_index()
def transicao(D):
    """semanas em que Nova Iorque e Londres não mudaram a hora ao mesmo tempo"""
    m=pd.DatetimeIndex(D)+pd.Timedelta(hours=12); f=lambda z:np.array([x.utcoffset().total_seconds() for x in m.tz_localize(z)]); return f("Europe/London")-f("America/New_York")!=5*3600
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
