import requests,time,os,json,pandas as pd
from concurrent.futures import ThreadPoolExecutor
os.makedirs("cache",exist_ok=True); H={"User-Agent":"Mozilla/5.0"}
def cboe(s):
    try:
        r=requests.get(f"https://cdn.cboe.com/api/global/delayed_quotes/options/{s}.json",headers=H,timeout=30); print(s,r.status_code,len(r.content),r.headers.get("last-modified"))
        j=r.json(); d=j["data"]; o=pd.DataFrame(d["options"]); print(s,{k:v for k,v in d.items() if k!="options"},j.get("timestamp")); print(o.columns.tolist()); print(o[o.open_interest>0].sort_values("volume",ascending=False).head(4).to_string())
        x=o.option.str.extract(r"^([A-Z]+)(\d{6})([CP])(\d+)$"); print(s,"raízes",x[0].value_counts().to_dict(),"oi",o.open_interest.sum(),"iv>0",(o.iv>0).mean(),"gamma>0",(o.gamma>0).mean())
    except Exception as e: print(s,"erro",repr(e)[:200])
def quad():
    t=time.time()
    for n in("underlying","options"):
        f=f"cache/qqq_{n}.parquet"
        if not os.path.exists(f):
            r=requests.get(f"https://static.philippdubach.com/data/options/qqq/{n}.parquet",headers=H,timeout=300,stream=True); print(n,r.status_code,r.headers.get("content-length"))
            if r.status_code!=200: continue
            with open(f,"wb") as w:
                for c in r.iter_content(1<<20): w.write(c)
        import pyarrow.parquet as pq
        p=pq.ParquetFile(f); print(n,p.metadata.num_rows,round(time.time()-t),"s"); print(p.schema_arrow)
    d=pd.read_parquet("cache/qqq_options.parquet",filters=[("date",">=",pd.Timestamp("2025-12-10"))]) if True else None
    print(d.head(3).to_string()); print(d.groupby("date").size().tail())
with ThreadPoolExecutor(3) as ex:
    F=[ex.submit(cboe,"_NDX"),ex.submit(cboe,"QQQ"),ex.submit(quad)]
    for f in F:
        try: f.result()
        except Exception as e: print("ERRO",repr(e)[:400])
