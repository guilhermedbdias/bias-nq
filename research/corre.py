import time,numpy as np,pandas as pd
from multiprocessing import Pool
from data import minutes,transicao
import ciclos as K
def junta(x,n): 
    g=x.groupby(x.index.floor(f"{n}min")); return g.agg(o=("o","first"),h=("h","max"),l=("l","min"),c=("c","last"))
def um(a): return K.dias(P,passos=(3,5),k_d=a[2],ini=a[0],fim=a[1]).assign(kd=a[2])
if __name__=="__main__":
    t=time.time(); x=minutes(); x.index=x.index.tz_localize(None); x=x[~x.index.duplicated()].sort_index(); print("minutos",len(x),x.index[0],x.index[-1],round(time.time()-t),"s",flush=True)
    x5=junta(x,5); P=K.prepara(x,x5); x3=junta(x,3); s=x3.index+pd.Timedelta(hours=6); k=s.normalize().values; mi=((s-s.normalize()).total_seconds()//60).values.astype(int); cut=np.flatnonzero(k[1:]!=k[:-1])+1
    P["m3"]={pd.Timestamp(k[a]):(mi[a:b],*[x3[q].values[a:b] for q in "ohlc"]) for a,b in zip(np.r_[0,cut],np.r_[cut,len(k)])}; print("estrutura",round(time.time()-t),"s",flush=True)
    Y=[(pd.Timestamp(y,1,1),pd.Timestamp(y,12,31),q) for q in(.2,.15,.3) for y in range(2011,2027)]
    with Pool(4) as p: r=pd.concat(p.map(um,Y,chunksize=1),ignore_index=True)
    r=r[~transicao(r.d)]
    r[r.kd==.2].drop(columns="kd").to_csv("ciclos.csv.gz",index=False,float_format="%.4f"); r[(r.kd!=.2)&r.prot][["d","s","kd","cls"]].to_csv("ciclos_kd.csv.gz",index=False)
    print(len(r),r.d.max(),round(time.time()-t),"s"); print(r[r.kd==.2].groupby(r.d.dt.year).d.nunique().to_dict()); print(r[(r.kd==.2)&r.prot].cls.value_counts(normalize=True).round(3).to_dict())
