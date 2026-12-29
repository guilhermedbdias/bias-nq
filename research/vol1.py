# Séries diárias para o estudo da volatilidade: só razões, variações e percentis, sem preços
import numpy as np, pandas as pd, requests, yfinance as yf, re, warnings; warnings.filterwarnings("ignore")
T="^VIX ^VXN ^VIX3M ^VIX9D ^VVIX ^SKEW ^MOVE ^VIX6M ^NDX ^GSPC HYG LQD IEF TLT ^TNX CL=F DX-Y.NYB RSP SPY QQQ QQQE SMH IWM GC=F".split()
d=yf.download(T,start="2009-06-01",interval="1d",auto_adjust=True,progress=False,threads=4)
C,H,L,O=d["Close"],d["High"],d["Low"],d["Open"]
print({t:(str(C[t].first_valid_index())[:10],str(C[t].last_valid_index())[:10],int(C[t].notna().sum())) for t in T})
i=C["^NDX"].dropna().index; C,H,L,O=(x.reindex(i) for x in (C,H,L,O))
f=pd.DataFrame(index=i); ln=np.log
for k,t in dict(vix="^VIX",vxn="^VXN",v3="^VIX3M",v9="^VIX9D",v6="^VIX6M",vvix="^VVIX",skew="^SKEW",move="^MOVE",tnx="^TNX").items(): f[k]=C[t].ffill(limit=3).round(3)
n=C["^NDX"]
f["ret"]=ln(n/n.shift()); f["oc"]=ln(n/O["^NDX"]); f["gap"]=ln(O["^NDX"]/n.shift()); f["tr"]=ln(H["^NDX"]/L["^NDX"]); f["up"]=ln(H["^NDX"]/O["^NDX"]); f["dn"]=ln(L["^NDX"]/O["^NDX"])
for k,w in (("s20",20),("s50",50),("s200",200)): f[k]=ln(n/n.rolling(w).mean())
rel=lambda a,b:ln(C[a]/C[b])
for k,x in dict(larg=rel("QQQE","QQQ"),larg2=rel("RSP","SPY"),semi=rel("SMH","QQQ"),cred=rel("HYG","IEF"),cred2=rel("HYG","LQD"),dol=ln(C["DX-Y.NYB"]),oil=ln(C["CL=F"].where(C["CL=F"]>5)),small=rel("IWM","SPY"),ouro=ln(C["GC=F"]),obr=ln(C["TLT"])).items():
    x=x.ffill(limit=3)
    for w in (1,5,20): f[f"{k}_{w}"]=x-x.shift(w)
    f[f"{k}_s50"]=x-x.rolling(50).mean()
H_={"User-Agent":"Mozilla/5.0"}
for k,r in dict(cpi=10,nfp=50,fomc=101,ppi=46,pce=54,retail=9).items():
    try:
        x=requests.get(f"https://alfred.stlouisfed.org/release/downloaddates?rid={r}&ff=txt",headers=H_,timeout=40); D=sorted(set(re.findall(r"^\s*(\d{4}-\d\d-\d\d)\s*$",x.text,re.M))); print(k,x.status_code,len(D),D[-3:],repr(x.text[:80]))
        f["e_"+k]=[int(str(z)[:10] in set(D)) for z in i]
    except Exception as e: print(k,repr(e)[:120])
f=f[f.index>="2010-06-01"].round(5); f.index=[str(x)[:10] for x in f.index]; f.to_csv("volf.csv.gz",index_label="d",compression="gzip"); print(f.shape); print(f.tail(3).T.to_string())
