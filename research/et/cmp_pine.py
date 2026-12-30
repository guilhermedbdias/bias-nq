import json,sys,numpy as np,pandas as pd
S=sys.argv[1]; sys.path.insert(0,S+"/res/research/et"); sys.path.insert(0,S+"/res/research"); import simples as s
from data import days
d=pd.DataFrame(json.load(open('vel.json'))['NQ']['60']); d['t']=pd.to_datetime(d.openTime,unit='ms',utc=True).dt.tz_convert('America/New_York'); d=d.set_index('t')[['open','high','low','close']].astype(float); d.columns=list("ohlc"); D=days(d)
Q=[]
for k,A in sorted(D.items()):
    for n in s.TF:
        L=s.ets(A,n); p=False
        for r in L:
            dep=r["ts"]+n>s.M(9,30); t=int((k.tz_localize("America/New_York")+pd.Timedelta(minutes=int(r["te"])-360)).timestamp()*1000); Q.append((t,abs(r["ent"]),f"m{n}",dep and not p,dep)); p=p or dep
for f in sys.argv[2:]:
    J=json.load(open(f)); lab=J["e"]; lin=J["l"]; pri="p" in f; dep="d" in f.split(".")[0]
    P=set()
    import re
    X={}
    for x in lin:
        if x["y1"]==x["y2"]: X.setdefault((x["x2"],x["y1"]),[]).append(x["x1"])
    for e in lab:
        x1=[q for q in X.get((e["x"],e["y"]),[])]
        for i,nm in enumerate(re.findall(r"m\d",e["text"])):
            if i==0: t0=e["x"]-max(720000,5*int(re.findall(r"\d+",f)[0])*60000)
            P.add((t0,e["y"],nm))
    a=min(x[0] for x in P); q={x[:3] for x in Q if x[0]>=a and (not pri or x[3]) and (not dep or x[4])}
    # o último dia pode estar a meio e com menos de 30 velas à frente
    print(f,"indicador",len(P),"contagem",len(q),"iguais",len(P&q),"só indicador",sorted(P-q)[:4],"só contagem",sorted(q-P)[:4],"desde",pd.Timestamp(a,unit="ms"))
