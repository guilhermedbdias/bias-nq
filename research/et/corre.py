import sys,os; sys.path[:0]=[os.path.dirname(os.path.dirname(os.path.abspath(__file__))),os.path.dirname(os.path.abspath(__file__))]
import numpy as np,pandas as pd,time
from multiprocessing import Pool
from et import *
from data import minutes,days,transicao
D=days(minutes()); K=[k for k in sorted(D) if len(D[k])>900]; tr=set(pd.DatetimeIndex(K)[transicao(K)]); rg={}
for k in K:
    x=D[k]; x=x[(x[:,0]>=M(9,30))&(x[:,0]<FIM)]
    if len(x)>300: rg[k]=x[:,2].max()-x[:,3].min()
K=[k for k in K if k in rg and k not in tr]; RM={k:np.mean([rg[q] for q in K[max(0,j-20):j]]) for j,k in enumerate(K) if j>=20}; K=[k for k in K if k in RM]
Pa={k:D[k][D[k][:,0]<FIM] for k in K}; Pb={k:espelho(Pa[k]) for k in K}
def dia(j):
    k=K[j]; rng=np.random.default_rng(j); O=[]
    for r in eventos(D[k]):
        r["d"]=k; r["rm"]=RM[k]
        if r["tf"]:
            Z=Pa if r["lado"]<0 else Pb; r.update(zip(COL,mede(Z[k],r["te"],1.,r)))
            if r["modo"]=="vela" :
                q=[]
                for _ in range(6):
                    g=j
                    while g==j: g=int(np.clip(j+rng.integers(-120,121),0,len(K)-1))
                    q.append(mede(Z[K[g]],r["te"],RM[K[g]]/RM[k],r))
                r.update(zip(["x"+c for c in COL],np.nanmean(np.array(q,float),0) if True else 0))
        O.append(r)
    return O
if __name__=="__main__":
    import warnings; warnings.simplefilter("ignore"); t=time.time()
    with Pool() as p: R=pd.DataFrame([r for L in p.imap(dia,range(len(K)),chunksize=40) for r in L])
    R.to_pickle("et/et.pkl"); print("dias",len(K),K[0].date(),K[-1].date(),"linhas",len(R),round(time.time()-t),"s")
    N=len(K); pc=lambda x:f"{100*np.nanmean(x):5.1f}" if len(x) else "  -  "
    SW=R[R.tf==0]; print("\nsweeps",len(SW),"| 08:30-09:30",(SW.w==0).sum(),"| 09:30-11:00",(SW.w==1).sum(),"| dias com sweep",SW.d.nunique(),pc(np.array([SW.d.nunique()/N])))
    for w in(0,1,None):
        for md in MODO:
            for n in TF:
                g=R[(R.tf==n)&(R.modo==md)]; g=g if w is None else g[g.w==w]; s=SW if w is None else SW[SW.w==w]
                L=f"w={w} {md:8} {n}m ET {len(g):5} ({100*len(g)/len(s):4.1f}% dos sweeps) dias {100*g.d.nunique()/N:4.1f}% risco sweep {np.median(g.ds/g.rm):.3f} corpo {np.median(g.dc/g.rm):.3f} |"
                for c in("s1","s2","s3","c1","c2","c3","so","co","sn","cn"): L+=f" {c} {pc(g['v'+c])}"+(f"/{pc(g['xv'+c])}" if md=="vela" else "")
                print(L)
                if md=="vela": print("      média em R, com 1 ponto de custo:",*[f"{c} {np.nanmean(g['g'+c]):+.3f}/{np.nanmean(g['xg'+c]):+.3f}" for c in("s1","s2","s3","c1","c2","c3","so","co","sn","cn")],"| ep",round(np.nanstd(g.gc2)/len(g)**.5,3))
    V=R[(R.tf>0)&(R.modo=="vela")]
    def corte(nome,f):
        print("\n--",nome)
        for v,g in V.groupby(f):
            for n in TF:
                q=g[g.tf==n]
                if len(q)>30: print(f"  {str(v):14} {n}m n{len(q):5} so {pc(q.vso)}/{pc(q.xvso)} s2 {pc(q.vs2)}/{pc(q.xvs2)} c2 {pc(q.vc2)}/{pc(q.xvc2)} c3 {pc(q.vc3)}/{pc(q.xvc3)} gs2 {np.nanmean(q.gs2):+.2f} gc2 {np.nanmean(q.gc2):+.2f}")
    corte("lado",V.lado); corte("período",np.where(V.d<"2015","2010-14",np.where(V.d<"2019","2015-18",np.where(V.d<"2023","2019-22","2023+")))); corte("dia da semana",pd.DatetimeIndex(V.d).dayofweek)
    corte("hora do ET",pd.cut(V.te,[0,M(9,30),M(9,45),M(10),M(10,30),M(11)],right=False).astype(str)); corte("minutos do sweep ao ET",pd.cut(V.te-V.ts,[0,5,10,20,45,200]).astype(str)); corte("força da vela",pd.qcut(V.corpo/V.rm,3,labels=[0,1,2]).astype(str)); corte("fundo do sweep",pd.qcut(V.fundo/V.rm,3,labels=[0,1,2]).astype(str)); corte("também era o extremo da noite",np.nan_to_num(V.dn/V.do,nan=0)>1.0001)
    k=["d","lado","w"]; q=V.pivot_table(index=k,columns="tf",values=["te","ent","gs2","gc2","vso","gso"]); c=q.dropna(subset=[("te",2),("te",3),("te",5)]); print("\nos três no mesmo sweep",len(c),"de",len(q),"| hora média ET-2m: 3m",(c.te[3]-c.te[2]).mean(),"5m",(c.te[5]-c.te[2]).mean())
    for x in("gs2","gc2","vso","gso"): print("  ",x,[round(c[x][n].mean(),3) for n in TF])
    # confirma com o NQ (futuro) no Yahoo
    import yfinance as yf; L=[]; e=pd.Timestamp.now(tz="UTC").normalize()+pd.Timedelta(days=1)
    for _ in range(4):
        try: L.append(yf.Ticker("NQ=F").history(start=(e-pd.Timedelta(days=7)).strftime("%Y-%m-%d"),end=e.strftime("%Y-%m-%d"),interval="1m",prepost=True,auto_adjust=False))
        except Exception as x: print(repr(x)[:90])
        e-=pd.Timedelta(days=7)
    y=pd.concat([x for x in L if len(x)]); y=y[~y.index.duplicated()].sort_index().tz_convert("America/New_York"); y=y.rename(columns=dict(Open="o",High="h",Low="l",Close="c"))[["o","h","l","c"]]; Y=days(y); f=lambda t:f"{int((t+1080)//60%24):02d}:{int((t+1080)%60):02d}"; ig=[0,0,0]
    for d,A in sorted(Y.items()):
        E=[r for r in eventos(A,("vela",)) ]; Z=A[A[:,0]<FIM]
        for r in E:
            if not r["tf"]: continue
            m=dict(zip(COL,mede(Z if r["lado"]<0 else espelho(Z),r["te"],1.,r))); 
            if d>=pd.Timestamp("2026-12-14"): print(d.date(),"short" if r["lado"]<0 else "long",r["w"],"sweep",f(r["ts"]),f"ET{r['tf']}m",f(r["te"]),"ent",abs(r["ent"]),"stop sweep",round(r["ds"],2),"corpo",round(r["dc"],2),"alvo",round(r["do"],2),"noite",round(r["dn"],2),"so",m["vso"],"c2",m["vc2"],"cn",m["vcn"])
            if d in D and d in RM:
                h=[z for z in R[(R.d==d)&(R.modo=="vela")&(R.tf==r["tf"])&(R.lado==r["lado"])&(R.w==r["w"])].te]; ig[0]+=1; ig[1]+=bool(h) ; ig[2]+=bool(h) and h[0]==r["te"]
    print("NQ futuro contra CFD:",ig,"(ET no futuro, também no CFD, à mesma hora)"); print(round(time.time()-t),"s")
