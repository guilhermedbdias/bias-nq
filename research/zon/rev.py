"""Zonas de reversão: até onde o dia estica (em unidades do range esperado), e P(o high/low já está feito)."""
import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np,pandas as pd
from scipy.stats import norm
from data import minutes,days
np.set_printoptions(legacy='1.25'); T0=time.time(); D=days(minutes()) if __name__=="__main__" else None
def vix():
    try:
        import yfinance as yf; v=yf.download("^VIX",start="2010-06-01",progress=False,auto_adjust=False)["Close"]; v=v.iloc[:,0] if v.ndim>1 else v; v.index=pd.DatetimeIndex(v.index).tz_localize(None).normalize(); return v
    except Exception as e: print("sem VIX",repr(e)[:80]); return None
def ols(X,y): return np.linalg.lstsq(np.column_stack([np.ones(len(X)),X]),y,rcond=None)[0]
def pr(b,X): return np.column_stack([np.ones(len(X)),X])@b
def sess(D,s0,s1,mn,ny,V):
    R=[]; P={}
    for k in sorted(D):
        a=D[k]; x=a[(a[:,0]>=s0)&(a[:,0]<s1)]
        if len(x)<mn: continue
        O=x[0,1]; H,L=x[:,2].max(),x[:,3].min(); on=a[a[:,0]<930]
        r=dict(d=k,O=O,H=H,L=L,C=x[-1,4],R=(H-L)/O,ON=(on[:,2].max()-on[:,3].min())/O if len(on)>300 else np.nan); R.append(r); P[k]=x
    F=pd.DataFrame(R).set_index("d"); lr=np.log(F.R); F["l1"]=lr.shift(1); F["l5"]=lr.shift(1).rolling(5).mean(); F["l20"]=lr.shift(1).rolling(20).mean(); F["lon"]=np.log(F.ON)
    if V is not None: F["lv"]=np.log(V.shift(1).reindex(F.index,method="ffill"))
    cols=["l1","l5","l20"]+(["lon"] if ny else []); F["y"]=lr; best=None
    for c in(cols,cols+["lv"] if "lv" in F else None):
        if c is None: continue
        G=F.dropna(subset=c+["y"]); 
        if len(G)<500: continue
        tr=G[G.index<"2019"]; te=G[G.index>="2019"]; b=ols(tr[c].values,tr.y.values); e=te.y-pr(b,te[c].values); e0=te.y-te.l20
        print(f"  range esperado {c}: coef {np.round(b,4).tolist()} R2 teste {1-e.var()/te.y.var():.3f} (só média 20 dias {1-e0.var()/te.y.var():.3f}) erro médio {np.expm1(e.abs()).mean()*100:.0f}% viés {e.mean():+.3f}")
        if np.isfinite(b).all() and (best is None or c==cols): best=(c,b)
    c,b=best; F=F.dropna(subset=c+["y"]); F["E"]=np.exp(pr(b,F[c].values)); return F,{k:P[k] for k in F.index},c,b
QS=[.5,.6,.7,.8,.85,.9,.95]
def analisa(nome,D,s0,s1,mn,ny,V):
    print(f"\n######## {nome}"); F,P,cols,b=sess(D,s0,s1,mn,ny,V); F["U"]=(F.H/F.O-1)/F.E; F["N"]=(1-F.L/F.O)/F.E; tr=F[F.index<"2019"]; te=F[F.index>="2019"]; print("  dias treino",len(tr),"teste",len(te))
    qu=tr.U.quantile(QS).values; qn=tr.N.quantile(QS).values; print("  quantis cima ",dict(zip(QS,qu.round(3)))); print("  quantis baixo",dict(zip(QS,qn.round(3))))
    for er,g in(("teste",te),("19-21",te[te.index<"2022"]),("22-24",te[(te.index>="2022")&(te.index<"2025")]),("25-26",te[te.index>="2025"])): print(f"  passou o quantil {er:6} n{len(g):4} cima",[round(100*(g.U>q).mean(),1) for q in qu],"baixo",[round(100*(g.N>q).mean(),1) for q in qn])
    for w in range(5): g=F[F.index.weekday==w]; print("  dia",w,len(g),"cima P50/70/85/95",g.U.quantile([.5,.7,.85,.95]).round(2).tolist(),"baixo",g.N.quantile([.5,.7,.85,.95]).round(2).tolist(),"range/E",round((g.R/g.E).median(),2))
    # onde o high e o low realmente ficam
    # curva de variância que falta
    n5=(s1-s0)//5; V2=np.zeros(n5); cnt=0; B={}
    for k in F.index:
        x=P[k]; i=((x[:,0]-s0)//5).astype(int); o=x[0,1]; e=F.E[k]*o; c=np.full(n5,np.nan); h=np.full(n5,-np.inf); l=np.full(n5,np.inf); np.maximum.at(h,i,x[:,2]); np.minimum.at(l,i,x[:,3]); c[i]=x[:,4]; c=pd.Series(c).ffill().values; h=np.where(np.isfinite(h),h,c); l=np.where(np.isfinite(l),l,c)
        B[k]=((h-o)/e,(l-o)/e,(c-o)/e)
        if k<pd.Timestamp("2019"): V2+=np.diff(np.r_[0,B[k][2]])**2; cnt+=1
    v=V2/cnt; vr=np.r_[np.cumsum(v[::-1])[::-1][1:],0]; print("  variância que falta por meia hora",[round(float(q),4) for q in vr[5::6 if ny else 12]],"total",round(float(v.sum()),4))
    # P(high já feito) = 2Φ(d/(k·sqrt(var que falta)·ρ^a))-1
    rows=[]
    for k in F.index:
        h,l,c=B[k]; mh=np.maximum.accumulate(h); ml=np.minimum.accumulate(l); rv=np.cumsum(np.diff(np.r_[0,c])**2); ev=np.cumsum(v)
        for i in range(5,n5-3,6 if ny else 12): rows.append((k,i,mh[i]-c[i],c[i]-ml[i],mh[-1]<=mh[i]+1e-9,ml[-1]>=ml[i]-1e-9,vr[i],np.sqrt(rv[i]/ev[i])))
    q=pd.DataFrame(rows,columns="d i du dn hu hn vr rho".split()); q=pd.concat([q[["d","i","vr","rho"]].assign(x=q.du,y=q.hu),q[["d","i","vr","rho"]].assign(x=q.dn,y=q.hn)]); q["y"]=q.y.astype(float); t=q[q.d<"2019"]; z=q[q.d>="2019"]
    f=lambda g,kk,a:(2*norm.cdf(g.x/(kk*np.sqrt(g.vr)*g.rho.clip(.3,3)**a))-1).clip(.005,.995); ll=lambda p,y:-(y*np.log(p)+(1-y)*np.log(1-p)).mean()
    kk,a=min(((kk,a) for kk in np.arange(.7,1.35,.05) for a in(0,.25,.5,.75,1)),key=lambda w:ll(f(t,*w),t.y)); p=f(z,kk,a); base=z.i.map(t.groupby("i").y.mean()); print(f"  P(extremo feito): k={kk:.2f} a={a} logloss teste {ll(p,z.y):.4f} contra só a hora {ll(base.clip(.005,.995),z.y):.4f}")
    p=np.asarray(p); yy=z.y.values; g=pd.Series(pd.cut(p,np.r_[0,.1,.2,.3,.4,.5,.6,.7,.8,.9,1])); print("  calibração (dito -> aconteceu, n)",[(round(100*p[g==w].mean()),round(100*yy[g==w].mean()),int((g==w).sum())) for w in g.cat.categories if (g==w).sum()>30])
    # reversão ao chegar à zona: reverte b antes de seguir b? e entradas com rejeição
    ev=[];tr2=[]
    for k in F.index:
        x=P[k]; o=x[0,1]; e=F.E[k]*o; m=x[:,0]; tw=np.cumsum(x[:,4])/np.arange(1,len(x)+1)
        for s in(1,-1):
            hh=s*(x[:,2] if s>0 else x[:,3]); lw=s*(x[:,3] if s>0 else x[:,2]); cl=s*x[:,4]; O=s*o
            for j,qq in enumerate(QS):
                Z=O+(qu if s>0 else qn)[j]*e; i=np.flatnonzero(hh>=Z)
                if not len(i): continue
                i=i[0]; r=dict(d=k,s=s,q=qq,m=m[i]-s0)
                for bb in(.1,.2,.3):
                    u=np.flatnonzero(hh[i:]>=Z+bb*e); w=np.flatnonzero(lw[i+1:]<=Z-bb*e); u=u[0] if len(u) else 9999; w=w[0]+1 if len(w) else 9999; r[f"b{bb}"]=np.nan if u==w==9999 else float(w<u)
                ev.append(r)
                for n in range(i,len(x)-20):
                    if (m[n]+1)%5: continue
                    ex=hh[i:n+1].max(); en=cl[n]
                    if ex>Z+.35*e: break
                    if en<Z-.03*e:
                        rk=ex-en+.005*e; Hh,Ll=hh[n+1:],lw[n+1:]; st=np.flatnonzero(Hh>=en+rk); st=st[0] if len(st) else 9999; o2=[]
                        for tg in(rk,2*rk,3*rk,en-s*tw[n] if en-s*tw[n]>.5*rk else np.nan):
                            if tg!=tg: o2.append(np.nan); continue
                            w=np.flatnonzero(Ll<=en-tg); w=w[0] if len(w) else 9999; o2.append((tg/rk if w<st else -1 if st<9999 else (en-cl[-1])/rk)-5e-5*o/rk)
                        tr2.append((k,s,qq,m[n]-s0,rk/e,*o2)); break
    ev=pd.DataFrame(ev); tr2=pd.DataFrame(tr2,columns="d s q m rk r1 r2 r3 rt".split())
    for qq in QS:
        g=ev[ev.q==qq]; te_=g[g.d>="2019"]; w=tr2[tr2.q==qq]; print(f"  zona {qq}: n{len(g)} reverte antes de seguir "+" ".join(f"{bb}E {100*g[f'b{bb}'].mean():.1f}/{100*te_[f'b{bb}'].mean():.1f}%" for bb in(.1,.2,.3))+f" (ep {50/len(g)**.5:.1f}) | rejeição n{len(w)} "+" ".join(f"{c} {w[c].mean():+.3f}±{w[c].std()/max(1,w[c].notna().sum())**.5:.3f} (19+ {w[w.d>='2019'][c].mean():+.3f})" for c in("r1","r2","r3","rt")))
    ev["h"]=ev.m//(60 if ny else 180); print("  por hora, zonas .7-.9, 0.2E:",{int(h):(round(100*g["b0.2"].mean(),1),len(g)) for h,g in ev[ev.q.isin([.7,.8,.9])].groupby("h")}); print("  lado:",{int(h):(round(100*g["b0.2"].mean(),1),len(g)) for h,g in ev[ev.q.isin([.7,.8,.9])].groupby("s")})
    return F,P
def modelo(F,P,D):
    """a cada novo extremo do dia: há alguma característica que diga quando vira?"""
    from sklearn.ensemble import HistGradientBoostingClassifier as G; from sklearn.linear_model import LogisticRegression as L; from sklearn.preprocessing import StandardScaler as SS; from sklearn.pipeline import make_pipeline as mp; from sklearn.metrics import roc_auc_score as auc
    R=[];pv=None; K=list(F.index)
    for k in K:
        x=P[k]; o=x[0,1]; e=F.E[k]*o; a=D[k]; on=a[a[:,0]<930]; pm=a[(a[:,0]>=660)&(a[:,0]<930)]
        if pv is not None and len(pm)>60:
            c=x[:,4]; tw=np.cumsum(c)/np.arange(1,len(c)+1); sd=np.sqrt(np.maximum(np.cumsum(c**2)/np.arange(1,len(c)+1)-tw**2,1e-9))
            for s in(1,-1):
                hh=s*(x[:,2] if s>0 else x[:,3]); lw=s*(x[:,3] if s>0 else x[:,2]); cl=s*c; lv=s*np.array([pv[0],pv[1],pv[2],on[:,2].max(),on[:,3].min(),pm[:,2].max(),pm[:,3].min()]); last=.0
                mx=np.maximum.accumulate(hh); mi=np.minimum.accumulate(lw)
                for n in range(14,len(x)-30):
                    if (x[n,0]+1)%5: continue
                    u=(mx[n]-s*o)/e
                    if u<last+.1 or mx[n]>hh[max(0,n-4):n+1].max(): continue
                    last=u; Z=cl[n]; f=lambda q:(cl[n]-cl[max(0,n-q)])/e
                    y=[]
                    for bb in(.15,.25):
                        p=np.flatnonzero(hh[n+1:]>=Z+bb*e); w=np.flatnonzero(lw[n+1:]<=Z-bb*e); p=p[0] if len(p) else 9999; w=w[0] if len(w) else 9999; y.append(float(w<p) if p!=w else float(cl[-1]<Z))
                    d=(lv-mx[n])/e; R.append((k,s,u,(s*o-mi[n])/e,x[n,0]-930,f(5),f(15),f(60),(cl[n]-s*tw[n])/e,(cl[n]-s*tw[n])/max(sd[n],1e-9),(mx[n]-cl[n])/e,(np.abs(d)<.04).sum(),(d<0).sum(),d[d>0].min() if (d>0).any() else 2,s*(o-pv[2])/e,k.weekday(),np.log(F.E[k]),*y))
        pv=(x[:,2].max(),x[:,3].min(),x[-1,4])
    c="d s u opp t m5 m15 m60 dtw ztw rej conf acima prox gap dow logE y15 y25".split(); R=pd.DataFrame(R,columns=c); X=c[1:-2]; tr=R[R.d<"2019"]; te=R[R.d>="2019"]; print("\n######## o que diz quando vira? eventos",len(R),"base",R.y15.mean().round(3),R.y25.mean().round(3))
    for y in("y15","y25"):
        for n,m in(("logística",mp(SS(),L(C=.1))),("árvores",G(max_depth=3,max_iter=80,learning_rate=.05,min_samples_leaf=200))):
            m.fit(tr[X],tr[y]); p=m.predict_proba(te[X])[:,1]; q=pd.qcut(p,10,duplicates="drop"); print(f"  {y} {n}: AUC treino {auc(tr[y],m.predict_proba(tr[X])[:,1]):.3f} teste {auc(te[y],p):.3f} decis",[(round(100*p[q==w].mean(),1),round(100*te[y][q==w].mean(),1)) for w in q.categories][::3])
    for f,cut in(("u",[0,.3,.5,.7,.9,1.2,9]),("ztw",[-9,1,1.5,2,2.5,3,99]),("m15",[-9,.05,.1,.15,.2,.3,9]),("conf",[-1,0,1,2,9]),("t",[0,30,60,120,210,300,390]),("rej",[-1,.01,.03,.06,.1,9]),("dow",[-1,0,1,2,3,4])):
        g=pd.cut(R[f],cut); print("  ",f,[(str(w),round(100*R.y25[g==w].mean(),1),round(100*R.y25[(g==w)&(R.d>="2019")].mean(),1),int((g==w).sum())) for w in g.cat.categories])
if __name__=="__main__":
    print(len(D),"dias",round(time.time()-T0),"s"); V=vix(); F,P=analisa("NY 09:30-16:00",D,930,1320,300,True,V); print(round(time.time()-T0),"s",flush=True)
    analisa("DIA 18:00-17:00",D,0,1380,900,False,V); print(round(time.time()-T0),"s",flush=True); modelo(F,P,D); print(round(time.time()-T0),"s")
