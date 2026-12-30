"""Contagem do ET simples: quantos, quantas vezes ganha com 25 pontos de stop e quantos pontos anda, contra o acaso."""
import sys,os; sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),os.path.dirname(os.path.dirname(os.path.abspath(__file__)))]
from etbase import *
import simples as s,json,warnings; warnings.simplefilter("ignore")
HOJE=500.; NA=10; TF=(1,2,3,5)
def dia(a):
    j,liq,pv,na=a[:4]; real=len(a)>4; s.PV=pv; k=K[j]; rng=np.random.default_rng(j); O=[]; u=1. if real else RM[k]/HOJE
    for n in (2,3,5,1) if liq else (2,3,5):   # o de 1 no fim para o acaso dos outros ficar igual
        for r in s.ets(D[k],n,liq):
            Z=Pa if r["lado"]<0 else Pb; r["d"]=k; r["u"]=u; r.update(zip(s.COL,s.mede(Z[k],r["te"],25*u,r["dp"],u))); q=[]
            for _ in range(na):
                g=j
                while g==j: g=int(np.clip(j+rng.integers(-120,121),0,len(K)-1))
                v=1. if real else RM[K[g]]/HOJE; q.append(s.mede(Z[K[g]],r["te"],25*v,r["dp"]/u*v,v))
            if na: r.update(zip(["x"+c for c in s.COL],np.nanmean(np.array(q,float),0)))
            O.append(r)
    return O
def faz(p,liq,pv,na,*x): return pd.DataFrame([r for L in p.imap(dia,[(j,liq,pv,na,*x) for j in range(len(K)-250 if x else 0,len(K))],chunksize=30) for r in L])
P1=lambda x:round(100*float(np.nanmean(x)),1); P2=lambda x:round(float(np.nanmean(x)),2)
def res(g):
    o=dict(n=len(g),dias=int(g.d.nunique()))
    for a in "fp": o[a]=[[P1(g[f"v{a}{r}"]),P1(g[f"xv{a}{r}"]),P2(g[f"g{a}{r}"]),P2(g[f"xg{a}{r}"])] for r in s.ALV]
    o["mf"]=[round(float(np.nanquantile(g.mf,z)),1) for z in(.25,.5,.75,.9)]+[P2(g.mf),P2(g.xmf)]; o["mp"]=[round(float(np.nanquantile(g.mp,z)),1) for z in(.25,.5,.75,.9)]+[P2(g.mp),P2(g.xmp)]
    for q in(30,60): o[f"m{q}"]=[round(float(g[f"fav{q}"].median()),1),round(float(g[f"con{q}"].median()),1),P2(g[f"fav{q}"]),P2(g[f"con{q}"]),P2(g[f"fim{q}"]),P2(g[f"xfav{q}"]),P2(g[f"xcon{q}"]),P1(g[f"fim{q}"]>0)]
    o["pavio"]=round(float((g.dp/g.u).median()),1); o["ep2"]=round(100*(.21/len(g))**.5,1); return o
def linha(t,o): print(f"  {t:22} n{o['n']:6} dias{o['dias']:5} | 25pts "+" ".join(f"{r}R {a[0]}/{a[1]} {a[2]:+.2f}/{a[3]:+.2f}" for r,a in zip(s.ALV,o["f"]))+" | pavio "+" ".join(f"{r}R {a[0]}/{a[1]} {a[2]:+.2f}/{a[3]:+.2f}" for r,a in zip(s.ALV,o["p"]))+f" | anda antes do stop25 {o['mf']} pavio {o['mp']} | 30m {o['m30']} 60m {o['m60']} | stop pavio {o['pavio']} | ep {o['ep2']}")
def casos(R):
    dep=R.ts+R.tf>M(9,30); pri=pd.Series(False,index=R.index); pri[R[dep].sort_values("te").groupby(["d","tf"]).head(1).index]=True; ini=pri&(R.te<=M(9,50)); f=R.corpo/R.u; gr=f>R.tf.map({n:f[R.tf==n].quantile(2/3) for n in TF})
    return dict(tudo=R.n0>=0,antes=~dep,depois=dep,primeiro=pri,abertura=ini,interno=dep&~R.fora&R.favor,extremo=dep&R.fora,resto=dep&~R.fora&~R.favor,forte=gr,short=R.lado<0,long=R.lado>0),f
if __name__=="__main__":
    t=time.time(); N=len(K); J=dict(n_dias=N,de=str(K[0].date()),ate=str(K[-1].date()),hoje=HOJE)
    with Pool() as p:
        R=faz(p,True,7,NA); print("dias",N,K[0].date(),K[-1].date(),round(time.time()-t),"s",flush=True)
        T0=faz(p,False,7,2); print(round(time.time()-t),"s",flush=True); V={}; G=faz(p,True,7,20,1)
    R["n0"]=0; C,f=casos(R); per={"2010":R.d>="2010","2019":R.d>="2019","2023":R.d>="2023","ano":R.d>=K[-250]}; J["t"]={}
    for c,m in C.items():
        for y,z in per.items():
            print(c,y); J["t"][c+y]=[]
            for n in TF:
                g=R[m&z&(R.tf==n)]; o=res(g); J["t"][c+y].append(o); linha(f"{n}m",o)
    print("\nTODAS as velas contrárias, sem liquidez"); J["todas"]=[]
    for n in (2,3,5): o=res(T0[T0.tf==n]); J["todas"].append(o); linha(f"{n}m",o)
    for z,X in V.items():
        print("\noutro tamanho de low/high:",z,"minutos para cada lado")
        for n in TF: linha(f"{n}m",res(X[X.tf==n]))
    print("\nÚLTIMOS 250 DIAS, pontos reais"); J["real"]={}; G["n0"]=0; CG,_=casos(G); print("dia médio",np.mean([rg[k] for k in K[-250:]]),"últimos 20 do índice",np.mean([rg[k] for k in K[-20:]]))
    for c in("tudo","depois","primeiro","interno","extremo","forte","short","long"):
        print(c); J["real"][c]=[]
        for n in TF: o=res(G[CG[c]&(G.tf==n)]); J["real"][c].append(o); linha(f"{n}m",o)
    J["corpo"]={n:[round(float(f[R.tf==n].quantile(q)),1) for q in(1/3,.5,2/3)] for n in TF}; print("corpo",J["corpo"])
    print("\npor hora"); hb=pd.cut(R.te,[0,M(9),M(9,30),M(9,45),M(10),M(10,30),M(11,1)],right=False,labels=["8:30","9:00","9:30","9:45","10:00","10:30"])
    for n in TF:
        for h in hb.cat.categories: linha(f"{n}m {h}",res(R[(R.tf==n)&(hb==h)]))
    print("\npor dia da semana"); dw=pd.DatetimeIndex(R.d).dayofweek
    for n in TF: print(" ",n,[(int(x),int((dw[R.tf==n]==x).sum()),P1(R[(R.tf==n)&(dw==x)].vf2)) for x in range(5)])
    try:
        import yfinance as yf; y=yf.Ticker("NQ=F").history(period="7d",interval="1m",prepost=True,auto_adjust=False); y=y[~y.index.duplicated()].sort_index().tz_convert("America/New_York").rename(columns=dict(Open="o",High="h",Low="l",Close="c"))[["o","h","l","c"]]; J["ult"]=[]
        for d,A in sorted(days(y).items()):
            A=A[A[:,0]<FIM]
            if len(A)<900 or A[-1,0]<M(12): continue
            for n in TF:
                for r in s.ets(A,n):
                    q=dict(zip(s.COL,s.mede(A if r["lado"]<0 else espelho(A),r["te"],25.,r["dp"],1.))); L=[str(d.date()),n,r["lado"],s.hh(r["te"]),abs(r["ent"]),int(r["ts"]+n>M(9,30)),int(r["fora"]),q["mf"],q["mp"],round(r["dp"],2)]; J["ult"].append(L); print(L)
    except Exception as e: print(repr(e)[:200])
    json.dump(J,open("et/simples.json","w"),separators=(",",":")); print(round(time.time()-t),"s")
