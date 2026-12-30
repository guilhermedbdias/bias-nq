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
    f=X.select_dtypes("float64").columns; X[f]=X[f].astype("float32"); X["T"]=X["T"].astype(int)
    X.to_pickle("cache/niv2.pkl"); print("dias",len(G),G[0].date(),G[-1].date(),"linhas",len(X),round(time.time()-t0),"s")
