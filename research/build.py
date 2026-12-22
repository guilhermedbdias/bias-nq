from data import *
import yfinance as yf
rng=np.random.default_rng(7)
t0=time.time(); D=days(minutes()); keys=sorted(D); print("dias",len(keys),round(time.time()-t0),"s",flush=True)
def yh(s):
    x=yf.download(s,start="2010-01-01",progress=False,auto_adjust=True); 
    if isinstance(x.columns,pd.MultiIndex): x.columns=x.columns.get_level_values(0)
    x.index=pd.to_datetime(x.index).tz_localize(None); return x["Close"]
VX={k:yh(s) for k,s in (("vix","^VIX"),("vxn","^VXN"),("vix3m","^VIX3M"),("tnx","^TNX"))}
def seg(a,m0,m1): return a[(a[:,0]>=m0)&(a[:,0]<m1)]
def tpo(x,nb=60):
    lo,hi=x[:,3].min(),x[:,2].max(); st=(hi-lo)/nb
    if st<=0: return None
    v=np.zeros(nb+1); i0=((x[:,3]-lo)/st).astype(int); i1=((x[:,2]-lo)/st).astype(int)
    for a,b in zip(i0,i1): v[a:b+1]+=1
    v=v[:nb]; p=int(v.argmax()); a=b=p; acc=v[p]; T=v.sum()*.7
    while acc<T:
        u=v[b+1] if b+1<nb else -1; w=v[a-1] if a>0 else -1
        if u<0 and w<0: break
        if u>=w: b+=1; acc+=u
        else: a-=1; acc+=w
    return lo+(p+.5)*st, lo+(b+1)*st, lo+a*st
rows=[]; T=[]; hist=[]  # hist: sessões RTH anteriores
wk={}; mo={}
for k in keys:
    a=D[k]; r=seg(a,OPEN,CLOSE)
    if len(r)<380 or k.weekday()>4: 
        if len(r)<200: continue
        short=True
    else: short=False
    on=seg(a,0,OPEN); asia=seg(a,60,480); lon=seg(a,480,840)
    O,Hh,Ll,C=r[0,1],r[:,2].max(),r[:,3].min(),r[-1,4]
    rec=dict(d=k,o=O,h=Hh,l=Ll,c=C)
    if len(hist)>=200 and not short and len(on)>600 and len(asia)>200 and len(lon)>200:
        P=hist[-1]; R=np.mean([x["h"]-x["l"] for x in hist[-20:]]); cl=np.array([x["c"] for x in hist])
        rec.update(R=R,pc=P["c"],po=P["o"],ph=P["h"],pl=P["l"],onh=on[:,2].max(),onl=on[:,3].min(),ah=asia[:,2].max(),al=asia[:,3].min(),lh=lon[:,2].max(),ll=lon[:,3].min(),
          dop=on[0,1],p0800=seg(a,0,840)[-1,4],p0900=seg(a,0,900)[-1,4],p0925=seg(a,0,925)[-1,4],asc=asia[-1,4],
          s20=cl[-20:].mean(),s50=cl[-50:].mean(),s200=cl[-200:].mean(),r5=cl[-1]/cl[-6]-1,r20=cl[-1]/cl[-21]-1,
          c1000=seg(a,OPEN,960)[-1,4],c1030=seg(a,OPEN,990)[-1,4],c1200=seg(a,OPEN,1080)[-1,4],c1530=seg(a,OPEN,1290)[-1,4],
          tH=int(r[r[:,2].argmax(),0]-OPEN),tL=int(r[r[:,3].argmin(),0]-OPEN),h30=r[:30,2].max(),l30=r[:30,3].min())
        mid=on[on[:,0]>=360]; rec["mop"]=mid[0,1] if len(mid) else np.nan
        yest=k-pd.Timedelta(days=1)
        for n,s in VX.items():
            s=s[:yest]; rec[n]=float(s.iloc[-1]); rec[n+"_5"]=float(s.iloc[-6])
        sig=P["c"]*rec["vxn"]/100/252**.5; rec["sig"]=sig
        wkk=k.to_period("W"); pw=wk.get(wkk-1); pm=mo.get(k.to_period("M")-1)
        L=dict(PDH=P["h"],PDL=P["l"],PDC=P["c"],PDMID=(P["h"]+P["l"])/2,ONH=rec["onh"],ONL=rec["onl"],ONMID=(rec["onh"]+rec["onl"])/2,ASH=rec["ah"],ASL=rec["al"],LOH=rec["lh"],LOL=rec["ll"],
          DOPEN=rec["dop"],MOPEN=rec["mop"],POC=P["poc"],VAH=P["vah"],VAL=P["val"],P2H=hist[-2]["h"],P2L=hist[-2]["l"],H5=max(x["h"] for x in hist[-5:]),L5=min(x["l"] for x in hist[-5:]),
          H20=max(x["h"] for x in hist[-20:]),L20=min(x["l"] for x in hist[-20:]),S20=rec["s20"],S50=rec["s50"],S200=rec["s200"],EMU=P["c"]+sig,EMD=P["c"]-sig,PONH=P["onh"],PONL=P["onl"],PO=P["o"])
        if pw: L.update(PWH=pw[0],PWL=pw[1],PWC=pw[2])
        if wkk in wk and len(wk[wkk])>3: L["WOPEN"]=wk[wkk][3]
        if pm: L.update(PMH=pm[0],PML=pm[1])
        for st in (100,500,1000):
            if O>10000: L[f"R{st}U"]=np.ceil(O/st)*st; L[f"R{st}D"]=np.floor(O/st)*st
        cand=[(n,v,0) for n,v in L.items() if v==v and v]
        cand+=[(n,v+rng.choice([-1,1])*rng.uniform(.08,.30)*R,1) for n,v,_ in cand for _ in range(2)]
        h,l,m=r[:,2],r[:,3],r[:,0]
        for n,v,ct in cand:
            dist=(v-O)/R
            if abs(dist)<.05 or abs(dist)>3: continue
            up=dist>0; hit=np.flatnonzero(h>=v if up else l<=v)
            if not len(hit): T.append((k,n,ct,v,dist,0,-1)+(np.nan,)*5); continue
            i=hit[0]; hh,lw=h[i:],l[i:]
            adv=(hh-v if up else v-lw)/R; fav=(v-lw if up else hh-v)/R; fav=fav.copy(); fav[0]=0
            out=[]
            for b in (.10,.15,.25):
                x=np.flatnonzero(adv>=b); y=np.flatnonzero(fav>=b); x=x[0] if len(x) else 9999; y=y[0] if len(y) else 9999
                out.append(np.nan if x==y==9999 else float(y<x))
            x=np.flatnonzero(adv>=.08); e=x[0] if len(x) else len(adv); mfe=fav[:e].max() if e>0 else 0.
            T.append((k,n,ct,v,dist,1,int(m[i]-OPEN),*out,mfe,float((r[-1,4]-v)/R*(-1 if up else 1))))
    p=tpo(r); rec.update(poc=p[0],vah=p[1],val=p[2]); rec.setdefault("onh",on[:,2].max() if len(on) else np.nan); rec.setdefault("onl",on[:,3].min() if len(on) else np.nan)
    hist.append(rec); rows.append(rec)
    w=k.to_period("W"); x=wk.get(w); wo=a[0,1]
    wk[w]=(max(x[0],a[:,2].max()),min(x[1],a[:,3].min()),C,x[3]) if x else (a[:,2].max(),a[:,3].min(),C,wo)
    w=k.to_period("M"); x=mo.get(w); mo[w]=(max(x[0],Hh),min(x[1],Ll)) if x else (Hh,Ll)
df=pd.DataFrame(rows); df=df[df.R.notna()]; tt=pd.DataFrame(T,columns="d n ct v dist hit tm b10 b15 b25 mfe fin".split())
df.round(5).to_csv("days.csv.gz",index=False); tt.round(4).to_csv("touch.csv.gz",index=False)
print(len(df),df.d.min(),df.d.max(),len(tt),round(time.time()-t0),"s")
