import time, io, zipfile, re, requests, numpy as np, pandas as pd, yfinance as yf
H={"User-Agent":"Mozilla/5.0"}
def t(name,f):
    s=time.time()
    try: print("==",name,f(),f"{time.time()-s:.1f}s",flush=True)
    except Exception as e: print("==",name,"ERRO",repr(e)[:250],flush=True)
def hd(y,m=None):
    u=f"https://www.histdata.com/download-free-forex-historical-data/?/ascii/1-minute-bar-quotes/nsxusd/{y}"+(f"/{m}" if m else "")
    r=requests.get(u,headers=H,timeout=30); print(r.status_code,len(r.text))
    tk=re.search(r'id="tk" value="([^"]+)"',r.text)
    if not tk: return "sem token"
    p=requests.post("https://www.histdata.com/get.php",headers={**H,"Referer":u},data={"tk":tk[1],"date":str(y),"datemonth":f"{y}{m:02d}" if m else str(y),"platform":"ASCII","timeframe":"M1","fxpair":"NSXUSD"},timeout=120)
    z=zipfile.ZipFile(io.BytesIO(p.content)); n=[x for x in z.namelist() if x.endswith(".csv")][0]
    L=z.read(n).decode().splitlines(); return len(L),L[0],L[len(L)//2],L[-1]
t("histdata 2015",lambda:hd(2015)); t("histdata 2024",lambda:hd(2024)); t("histdata 2026/11",lambda:hd(2026,11))
def op(s,n):
    k=yf.Ticker(s); e=k.options; print(s,len(e),e[:14])
    for x in e[:n]:
        c=k.option_chain(x); 
        for nm,d in (("C",c.calls),("P",c.puts)):
            print(x,nm,len(d),"OI",int(d.openInterest.fillna(0).sum()),"vol",int(d.volume.fillna(0).sum()),"bid>0",int((d.bid>0).sum()),"iv>.02",int((d.impliedVolatility>.02).sum()),"ivmed",round(float(d.impliedVolatility.median()),4),str(d.lastTradeDate.max()))
    print(c.calls.iloc[len(c.calls)//2].to_dict()); return "ok"
t("QQQ",lambda:op("QQQ",8)); t("NDX",lambda:op("^NDX",5))
