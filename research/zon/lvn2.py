import sys,os,time; sys.path[:0]=[os.path.dirname(os.path.dirname(os.path.abspath(__file__))),os.path.dirname(os.path.abspath(__file__))]
import numpy as np,pandas as pd; np.set_printoptions(legacy='1.25')
from lvn import lv,N
def filtro(dias,cols,nome):
    """confirma nas duas metades (minutos 0 e 1 de cada 3) e vê se está no terço que ficou de fora"""
    print("\n##",nome,len(dias),"dias | s, fundura | por dia todos/confirmados | no terço de fora: todos, confirmados, não confirmados | desvio mediano em pontos % do range")
    for s in(1,1.5,2,2.5):
        for pf in(.25,.4):
            a=b=0;T=[];C=[];X=[];dv=[]
            for x in dias:
                lo,hi=x[:,cols[1]].min(),x[:,cols[0]].max(); L=lambda y,p:[z[0] for z in lv(y,cols,s*N/100,p,lo,hi)[0]]; m=np.arange(len(x))%3; f=np.concatenate([[0]]); A=L(x[m<2],pf); h1=L(x[m==0],pf*.6); h2=L(x[m==1],pf*.6); fo=L(x[m==2],pf*.6); near=lambda p,q:min([abs(p-r) for r in q],default=9e9)/(hi-lo)
                for p in A:
                    ok=near(p,fo)<=.0125; T.append(ok); cf=near(p,h1)<=.0125 and near(p,h2)<=.0125; (C if cf else X).append(ok)
                    if cf: dv.append(min(near(p,fo),1))
                a+=len(A)
            print(f"  {s:3} {pf} | {a/len(dias):.1f}/{len(C)/len(dias):.1f} | {100*np.mean(T):.0f}% {100*np.mean(C):.0f}% {100*np.mean(X) if X else 0:.0f}% | {100*np.median(dv) if dv else 9:.2f}")
if __name__=="__main__":
    import yfinance as yf; t=yf.Ticker("NQ=F"); L=[]
    for kw in(dict(period="7d"),dict(period="5d"),*[dict(start=(pd.Timestamp.now(tz="America/New_York").normalize()-pd.Timedelta(days=q)).strftime("%Y-%m-%d"),end=(pd.Timestamp.now(tz="America/New_York").normalize()-pd.Timedelta(days=q-5)).strftime("%Y-%m-%d")) for q in(10,15,20,25,28)]):
        try: x=t.history(interval="1m",prepost=True,auto_adjust=False,**kw); print(kw,len(x)); L.append(x)
        except Exception as e: print(kw,repr(e)[:150])
    L=[x for x in L if len(x)]
    if L:
        d=pd.concat(L); d=d[~d.index.duplicated()].sort_index().tz_convert("America/New_York"); q=d.index+pd.Timedelta(hours=6); m=((q-q.normalize()).total_seconds()//60).astype(int); A=np.column_stack([m,d.Open,d.High,d.Low,d.Close,d.Volume]).astype(float); Y=[A[np.flatnonzero(q.normalize()==k)] for k in q.normalize().unique()]; Y=[x for x in Y if len(x)>1200]; print("dias 1m",len(Y),"volume zero",[round(100*np.mean(x[:,5]==0),1) for x in Y]); filtro(Y,(2,3,5),"NQ 1m com volume, dia todo"); filtro([x[(x[:,0]>=930)&(x[:,0]<1320)] for x in Y],(2,3,5),"NQ 1m com volume, NY")
    from data import minutes,days
    D=days(minutes()); K=[k for k in sorted(D) if len(D[k])>1200][::15]; filtro([np.column_stack([D[k],np.ones(len(D[k]))]) for k in K],(2,3,5),"15 anos, tempo por preço")
