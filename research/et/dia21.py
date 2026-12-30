import json,sys,numpy as np
S=sys.argv[1]; sys.path.insert(0,S+"/res/research/et")
from et import *
T="/root/.claude/projects/-home-user/ffe4b4d0-e0a7-5f8c-8c09-1c9d23c9e00b.jsonl"; B={"1m":{},"15m":{}}
def anda(x):
    if isinstance(x,dict):
        for v in x.values(): yield from anda(v)
    elif isinstance(x,list):
        for v in x: yield from anda(v)
    elif isinstance(x,str) and x.startswith('{"bars"') and "MNQ1!" in x: yield x
for l in open(T):
    if "MNQ1!" not in l or '\\"bars\\"' not in l: continue
    for x in anda(json.loads(l)):
        try: d=json.loads(x)
        except Exception: continue
        if d.get("interval") not in B: continue
        b=d["bars"]; rows=[(q["t"],q["o"],q["h"],q["l"],q["c"]) for q in b] if isinstance(b,list) else list(zip(b["t"],b["o"],b["h"],b["l"],b["c"]))
        for q in rows:
            if 1797807600<=q[0]<=1797890400: B[d["interval"]][q[0]]=q[1:]
print({k:len(v) for k,v in B.items()}); t0=1797807600; A=[]
for t,(o,h,l,c) in sorted(B["15m"].items()):
    for i in range(15):
        u=t+60*i
        if u in B["1m"]: A.append([(u-t0)//60,*B["1m"][u]])
        else: A.append([(u-t0)//60,o if i==0 else (o+c)/2,h if i==7 else max(o,c),l if i==7 else min(o,c),c if i==14 else (o+c)/2])
A=np.array(A,float); np.save(S+"/etp/dia21.npy",A); f=lambda t:f"{int((t+1080)//60%24):02d}:{int((t+1080)%60):02d}"
P=A[A[:,0]<FIM]
for r in eventos(A,("vela","seguidas")):
    if not r["tf"]: print("sweep","high" if r["lado"]<0 else "low",f(r["ts"])); continue
    m=dict(zip(COL,mede(P if r["lado"]<0 else espelho(P),r["te"],1.,r))); e=abs(r["ent"]); s=-r["lado"]
    print(r["modo"],"short" if r["lado"]<0 else "long",f"ET{r['tf']}m",f(r["te"]),"entrada",e,"nivel",abs(r["H"]),"stop sweep",e+s*r["ds"],"stop corpo",e+s*r["dc"],"outro lado",e-s*r["do"],"noite",e-s*r["dn"],"extremo da noite por tirar",r["ext"]<r["topo"],{k:m[k] for k in("vs2","vc2","vso","vco","vsn","vcn")},"R",round(m["gcn"],1))
