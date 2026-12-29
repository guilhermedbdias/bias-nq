import re, requests, json
from concurrent.futures import ThreadPoolExecutor
H={"User-Agent":"Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/126 Safari/537.36","Accept":"text/html","Accept-Language":"en-US,en"}
def g(u):
    try: r=requests.get(u,headers=H,timeout=20); return r.status_code,r.text
    except Exception as e: return 0,repr(e)[:80]
U={"cpi":"https://www.bls.gov/bls/news-release/cpi.htm","nfp":"https://www.bls.gov/bls/news-release/empsit.htm","ppi":"https://www.bls.gov/bls/news-release/ppi.htm"}
F=["https://www.federalreserve.gov/monetarypolicy/fomccalendars.htm"]+[f"https://www.federalreserve.gov/monetarypolicy/fomchistorical{y}.htm" for y in range(2011,2021)]
with ThreadPoolExecutor(6) as ex: A=list(ex.map(g,list(U.values())+F))
out={}
for (k,u),(s,t) in zip(U.items(),A):
    D=sorted({f"{y}-{m}-{d}" for m,d,y in re.findall(r"archives/[a-z]+_(\d\d)(\d\d)(\d{4})\.",t)}); D=[x for x in D if x>="2010"]; print(k,s,len(t),len(D),D[:2],D[-2:]); out[k]=D
D=set()
for u,(s,t) in zip(F,A[3:]):
    q={f"{y}-{m}-{d}" for y,m,d in re.findall(r"(?:monetary|fomcprojtabl|fomcpresconf|fomcminutes)(\d{4})(\d\d)(\d\d)",t)}; D|=q; print(u[-26:],s,len(t),len(q))
out["fomc"]=sorted(D); print("fomc",len(D),sorted(D)[-12:]); json.dump(out,open("eventos.json","w"))
