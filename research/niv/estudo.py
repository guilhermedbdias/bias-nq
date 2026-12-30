from base import *
import time,warnings; warnings.simplefilter("ignore"); t0=time.time()
from multiprocessing import Pool
from data import minutes,days,transicao
D=days(minutes()); K=[k for k in sorted(D) if len(D[k])>900]; tr=set(pd.DatetimeIndex(K)[transicao(K)]); V,Va=medidas(D,K); G=[k for k in K if k not in tr and np.isfinite(V[k])]
def um(k): return [(k,*x) for x in linhas(D[k],V[k],Va[k],k.dayofweek)]
if __name__=="__main__":
    print("preço por ano",{y:round(float(np.median([D[k][-1,4] for k in K if k.year==y]))) for y in sorted({k.year for k in K})})
    with Pool() as p: X=pd.DataFrame([r for L in p.imap(um,G,chunksize=40) for r in L],columns=["dia"]+CO)
    for c in("tk","pre","volta","ext5","ext18"): X[c]=X[c].astype("int8")
    X.to_pickle("cache/niv.pkl"); print("dias",len(G),G[0].date(),G[-1].date(),"linhas",len(X),round(time.time()-t0),"s")
    for se,n in((0,"NY AM"),(1,"NY PM")):
        Y=X[(X.ses==se)&(X.t>=SES[["am","pm"][se]][2])]; q=Y.drop_duplicates(["dia","T"]); print("\n",n,"| níveis por tirar em cada momento",round(Y.groupby(["dia","T"]).size().mean(),1))
        for T,g in Y.groupby("T"): print("  ",hh(T),"n",len(g),f"tirado {100*g.tk.mean():.0f}% antes do main move {100*g.pre.mean():.0f}% e vira {100*g.volta.mean():.0f}% | distância mediana {g.d.median():.3f} do range diário | por distância (tirado):"," ".join(f"{a:.2f}:{100*v:.0f}%" for a,v in g.groupby(pd.cut(g.d,[0,.02,.05,.1,.15,.2,.3,.5,1.5],labels=[.02,.05,.1,.15,.2,.3,.5,1.5]),observed=True).tk.mean().items()))
        d=q[q["T"]==(M(9,30) if se==0 else M(13,30))]; print("  main move para cima",round(100*(d.dirp>0).mean(),1),"% | começa: ",{hh(a):round(100*((d.tp>=a)&(d.tp<a+15)).mean()) for a in range(SES[["am","pm"][se]][0],SES[["am","pm"][se]][1],15)})
