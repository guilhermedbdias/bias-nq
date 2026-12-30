"""Sweep das 08:30 às 09:30 que só dá ET depois das 09:30 (e antes das 11:00, sem novo sweep do mesmo lado)."""
import sys,os; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from etbase import *
import et,warnings; warnings.simplefilter("ignore")
def dia(j):
    k=K[j]; rng=np.random.default_rng(j); O=[]; et.JAN=JAN; N={(r["lado"],r["tf"]) for r in eventos(D[k],("vela",)) if r["tf"] and r["w"]==0}; S1={r["lado"]:r["ts"] for r in eventos(D[k],("vela",)) if not r["tf"] and r["w"]==1}
    et.JAN=((M(8,30),M(11)),); E=eventos(D[k],("vela",)); et.JAN=JAN
    for r in E:
        if not r["tf"] or r["ts"]>=M(9,30) or (r["lado"],r["tf"]) in N or r["te"]<=M(9,30) or S1.get(r["lado"],9999)<r["te"]: continue
        r["d"]=k; r["rm"]=RM[k]; Z=Pa if r["lado"]<0 else Pb; r.update(zip(COL,mede(Z[k],r["te"],1.,r))); q=[]
        for _ in range(12):
            g=j
            while g==j: g=int(np.clip(j+rng.integers(-120,121),0,len(K)-1))
            q.append(mede(Z[K[g]],r["te"],RM[K[g]]/RM[k],r))
        r.update(zip(["x"+c for c in COL],np.nanmean(np.array(q,float),0))); O.append(r)
    return O
if __name__=="__main__":
    with Pool() as p: R=pd.DataFrame([r for L in p.imap(dia,range(len(K)),chunksize=40) for r in L])
    pc=lambda x:f"{100*np.nanmean(x):5.1f}"
    for n in TF:
        g=R[R.tf==n]; print(n,"casos",len(g),*[f"{c} {pc(g['v'+c])}/{pc(g['xv'+c])} {np.nanmean(g['g'+c]):+.2f}/{np.nanmean(g['xg'+c]):+.2f}" for c in("c2","s2","so","sn")],"ep",round(50/len(g)**.5,1))
