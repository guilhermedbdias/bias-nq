"""PO3 da semana e do dia, OHLC da semana anterior, varrimentos, SMT com o S&P: o que se sabia a cada hora e o que aconteceu depois.
Tudo em amplitudes (R = média de 20 sessões), sem preços."""
import time, numpy as np, pandas as pd, data
from data import minutes, OPEN, CLOSE
import requests, io, os, re, zipfile
from concurrent.futures import ThreadPoolExecutor
T=[180,480,600,720,840,925,960,990,1050,1110,1170,1230,1290,1320]

def spx():
    """S&P da mesma fonte, para a divergência (SMT)"""
    f0=data.hd
    def hd(y,m=None):
        f=f"cache/spx{y}{m or ''}.pkl"
        if os.path.exists(f): return pd.read_pickle(f)
        u=f"https://www.histdata.com/download-free-forex-historical-data/?/ascii/1-minute-bar-quotes/spxusd/{y}"+(f"/{m}" if m else ""); err=None
        for a in range(3):
            try:
                r=requests.get(u,headers=data.H,timeout=40); tk=re.search(r'id="tk" value="([^"]+)"',r.text)
                p=requests.post("https://www.histdata.com/get.php",headers={**data.H,"Referer":u},data={"tk":tk[1],"date":str(y),"datemonth":f"{y}{m:02d}" if m else str(y),"platform":"ASCII","timeframe":"M1","fxpair":"SPXUSD"},timeout=180)
                z=zipfile.ZipFile(io.BytesIO(p.content)); n=[x for x in z.namelist() if x.endswith(".csv")][0]
                d=pd.read_csv(z.open(n),sep=";",header=None,names=["t","o","h","l","c","v"]); d["t"]=pd.to_datetime(d["t"],format="%Y%m%d %H%M%S"); d=d.drop(columns="v")
                if not m or m<12: d.to_pickle(f)
                return d
            except Exception as e: err=e; time.sleep(2)
        print("falhou spx",y,m,repr(err)[:100]); return None
    data.hd=hd
    try: return minutes()
    finally: data.hd=f0

def sess(x):
    s=x.index.tz_localize(None)+pd.Timedelta(hours=6); x=x.copy(); x["d"]=s.normalize(); x["m"]=((s-s.normalize()).total_seconds()//60).astype(int); return x
def yh(s):
    import yfinance as yf
    x=yf.download(s,start="2010-01-01",progress=False,auto_adjust=True)
    if isinstance(x.columns,pd.MultiIndex): x.columns=x.columns.get_level_values(0)
    x.index=pd.to_datetime(x.index).tz_localize(None); return x["Close"].dropna()
def first(h,l,u,d):
    a=h>=u; b=l<=d; i=int(a.argmax()) if a.any() else 10**9; j=int(b.argmax()) if b.any() else 10**9
    return np.nan if i==j else float(i<j)

if __name__=="__main__":
    t0=time.time(); X=sess(minutes()); X=X[X.d.dt.weekday<5]; print("nq",len(X),X.d.max(),round(time.time()-t0),"s",flush=True)
    S=spx(); S=S.reindex(X.index,method="ffill",tolerance=pd.Timedelta(minutes=10)); print("spx",S.c.notna().mean().round(3),round(time.time()-t0),"s",flush=True)
    V={k:yh(s) for k,s in dict(vix="^VIX",vxn="^VXN",v3="^VIX3M",tnx="^TNX",dxy="DX-Y.NYB").items()}
    o,h,l,c=(X[k].values for k in "ohlc"); so,sh,sl,sc=(S[k].values for k in "ohlc"); m=X.m.values; dd=X.d.values
    cut=np.r_[0,np.flatnonzero(dd[1:]!=dd[:-1])+1,len(dd)]; days=[(pd.Timestamp(dd[a]),a,b) for a,b in zip(cut,cut[1:])]
    hist=[]; W=[]; rows=[]
    per=lambda k:k.to_period("W"); weeks={}
    for i,(k,a,b) in enumerate(days): weeks.setdefault(per(k),[]).append(i)
    info={}
    for i,(k,a,b) in enumerate(days):
        r=(m[a:b]>=OPEN)&(m[a:b]<CLOSE); info[i]=(r.sum(),h[a:b][r].max() if r.any() else np.nan,l[a:b][r].min() if r.any() else np.nan,o[a:b][r][0] if r.any() else np.nan,c[a:b][r][-1] if r.any() else np.nan,h[a:b].max(),l[a:b].min(),np.nanmax(sh[a:b][r]) if r.any() and np.isfinite(sh[a:b][r]).any() else np.nan,np.nanmin(sl[a:b][r]) if r.any() and np.isfinite(sl[a:b][r]).any() else np.nan,sc[a:b][r][-1] if r.any() else np.nan)
    wk=sorted(weeks); WI={}
    for w in wk:
        ii=weeks[w]; a,b=days[ii[0]][1],days[ii[-1]][2]; full=[j for j in ii if info[j][0]>=200]
        e=days[full[-1]][1]+np.flatnonzero(m[days[full[-1]][1]:days[full[-1]][2]]<CLOSE)[-1]+1 if full else b
        WI[w]=dict(a=a,e=e,o=o[a],h=h[a:b].max(),l=l[a:b].min(),c=c[e-1],n=len(full),sh=np.nanmax(sh[a:b]) if np.isfinite(sh[a:b]).any() else np.nan,sl=np.nanmin(sl[a:b]) if np.isfinite(sl[a:b]).any() else np.nan,ii=ii,full=full)
    mes={}
    for wn,w in enumerate(wk):
        Q=WI[w]
        for q,i in enumerate(Q["ii"]):
            k,a,b=days[i]; n=info[i][0]; good=[j for j in range(max(0,i-60),i) if info[j][0]>=380]
            mk=k.to_period("M"); M=mes.setdefault(mk,[o[a],-1e18,1e18])
            if n>=380 and len(good)>=40 and wn>=12 and WI[wk[wn-1]]["n"]>=3 and Q["n"]>=3 and m[a]<60:
                g20=good[-20:]; R=np.mean([info[j][1]-info[j][2] for j in g20]); r1=info[good[-1]][1]-info[good[-1]][2]; r5=np.mean([info[j][1]-info[j][2] for j in good[-5:]])
                P=info[good[-1]]; P2=info[good[-2]]; pw=WI[wk[wn-1]]; p2=WI[wk[wn-2]]; WR=np.mean([WI[x]["h"]-WI[x]["l"] for x in wk[wn-10:wn]]); cl=np.array([info[j][4] for j in good])
                y=k-pd.Timedelta(days=1); v={n_:float(s[:y].iloc[-1]) for n_,s in V.items()}; v5={n_:float(s[:y].iloc[-6]) for n_,s in V.items()}
                wa,we=Q["a"],Q["e"]; mm=m[a:b]; mid=np.flatnonzero(mm>=360); mo=o[a+mid[0]]; rem=[j for j in Q["full"] if j>i]
                H20=max(info[j][5] for j in g20); L20=min(info[j][6] for j in g20); de=a+np.flatnonzero(mm<CLOSE)[-1]+1
                spd=(sc[a:b]/P[9]) # S&P contra o fecho anterior
                for t in T:
                    z=a+int(np.searchsorted(mm,t)); 
                    if z<=a+20 or z>=we+1: continue
                    p=c[z-1]; WH,WL=h[wa:z].max(),l[wa:z].min(); iH=wa+int(h[wa:z].argmax()); iL=wa+int(l[wa:z].argmin()); HS,LS=h[a:z].max(),l[a:z].min(); jH=a+int(h[a:z].argmax()); jL=a+int(l[a:z].argmin())
                    f=(p,)
                    rec=dict(d=k,t=t,dow=q,resta=len(rem),nw=Q["n"],R=1.,pR=p/R,WR=WR/R,r1=r1/R,r5=r5/R,**{n_:round(x,3) for n_,x in v.items()},vix5=v["vix"]-v5["vix"],tnx5=v["tnx"]-v5["tnx"],dxy5=v["dxy"]/v5["dxy"]-1,
                        wo=(p-Q["o"])/R,wh=(WH-p)/R,wl=(p-WL)/R,ageH=(z-iH)/1380,ageL=(z-iL)/1380,pwh=(pw["h"]-p)/R,pwl=(p-pw["l"])/R,pwc=(p-pw["c"])/R,pwd=(pw["c"]-pw["o"])/R,pwloc=(pw["c"]-pw["l"])/(pw["h"]-pw["l"]),p2h=(p2["h"]-p)/R,p2l=(p-p2["l"])/R,p2d=(p2["c"]-p2["o"])/R,
                        tpwh=WH>=pw["h"],tpwl=WL<=pw["l"],
                        do=(p-o[a])/R,mo=(p-mo)/R if t>360 else np.nan,hs=(HS-p)/R,ls=(p-LS)/R,agh=(z-jH)/1380,agl=(z-jL)/1380,pdh=(P[1]-p)/R,pdl=(p-P[2])/R,pdc=(p-P[4])/R,pdd=(P[4]-P[3])/R,pdloc=(P[4]-P[2])/(P[1]-P[2]),p2dh=(P2[1]-p)/R,p2dl=(p-P2[2])/R,
                        tpdh=HS>=P[1],tpdl=LS<=P[2],s5=(p-cl[-5:].mean())/R,s20=(p-cl[-20:].mean())/R,s50=(p-cl[-50:].mean() if len(cl)>=50 else p-cl.mean())/R,h20=(H20-p)/R,l20=(p-L20)/R,mes=(p-M[0])/R,dom=k.day)
                    # Ásia, Londres, pre-market (05:00-09:30) e abertura
                    for nm,x0,x1 in(("as",60,480),("lo",480,840),("pr",660,OPEN),("or",OPEN,OPEN+15)):
                        u=a+int(np.searchsorted(mm,x0)); w1=a+int(np.searchsorted(mm,x1))
                        if t>=x1 and w1>u: rec[nm+"h"]=(h[u:w1].max()-p)/R; rec[nm+"l"]=(p-l[u:w1].min())/R
                        else: rec[nm+"h"]=rec[nm+"l"]=np.nan
                    # S&P: força relativa e divergência
                    zs=sc[z-1]; rec["rsd"]=((p/P[4])-(zs/P[9]))*100 if zs==zs else np.nan; rec["rsw"]=((p/Q["o"])-(zs/so[wa]))*100 if zs==zs and so[wa]==so[wa] else np.nan
                    if zs==zs:
                        eH,eL=np.nanmax(sh[a:z]),np.nanmin(sl[a:z]); wH,wL=np.nanmax(sh[wa:z]),np.nanmin(sl[wa:z])
                        rec.update(smtdh=float(HS>=P[1])-float(eH>=P[7]),smtdl=float(LS<=P[2])-float(eL<=P[8]),smtwh=float(WH>=pw["h"])-float(wH>=pw["sh"]),smtwl=float(WL<=pw["l"])-float(wL<=pw["sl"]))
                    # o que aconteceu
                    hd_,ld_=h[z:de],l[z:de]; hw,lw=h[z:we],l[z:we]
                    if len(hd_)>=5: rec.update(fS=first(hd_,ld_,HS,LS),fPD=first(hd_,ld_,P[1],P[2]) if P[2]<p<P[1] else np.nan,hD=(max(hd_.max()-p,0))/R,lD=(max(p-ld_.min(),0))/R,cD=(c[de-1]-p)/R,cDo=float(c[de-1]>o[a]),cDm=float(c[de-1]>mo))
                    if len(hw)>=5: rec.update(fW=first(hw,lw,WH,WL),fPW=first(hw,lw,pw["h"],pw["l"]) if pw["l"]<p<pw["h"] else np.nan,hW=(max(hw.max()-p,0))/R,lW=(max(p-lw.min(),0))/R,cW=(c[we-1]-p)/R,cWo=float(c[we-1]>Q["o"]))
                    rows.append(rec)
            M[1]=max(M[1],h[a:b].max()); M[2]=min(M[2],l[a:b].min())
    D=pd.DataFrame(rows); D["pR"]=D.pR.round(1)
    for k_ in ("tpwh","tpwl","tpdh","tpdl"): D[k_]=D[k_].astype(int)
    D.drop(columns="R").round(3).to_csv("semana.csv.gz",index=False); print(D.shape,D.d.min(),D.d.max(),round(time.time()-t0),"s"); print(D.groupby("t")[["fS","fPD","fW","fPW","cWo","cDo"]].mean().round(3).to_string()); print(D.isna().mean()[lambda x:x>.02].round(3).to_dict())
