import sys,os,json; sys.path[:0]=[os.path.dirname(os.path.dirname(os.path.abspath(__file__))),os.path.dirname(os.path.abspath(__file__))]
import numpy as np,pandas as pd
from lvn import lv
G=[(s,p) for s in(.6,.8,1,1.25) for p in(.08,.12,.2)]
def filtro(dias,nome,tol=.0084):
    print("##",nome,len(dias),"dias | por dia confirmados (dias com menos de 3) | no terço de fora: confirmados, não confirmados, ao acaso")
    for s,pf in G:
        C=[];X=[];A_=[];n=[]
        for x in dias:
            lo,hi=x[:,2].min(),x[:,1].max(); L=lambda y,p:[z[0] for z in lv(y,(1,2,4),s*2.4,p,lo,hi)[0]]; m=np.arange(len(x))%3; near=lambda p,q:min([abs(p-r) for r in q],default=9e9)/(hi-lo)<=tol
            fo=L(x[m==2],pf*.6); a,b=L(x[m==0],pf*.6),L(x[m==1],pf*.6)
            for p in L(x[m<2],pf): (C if near(p,a) and near(p,b) else X).append(near(p,fo))
            A_.append(np.mean([near(p,fo) for p in np.linspace(lo,hi,200)])); a,b=L(x[::2],pf*.6),L(x[1::2],pf*.6); n.append(sum(near(p,a) and near(p,b) for p in L(x,pf)))
        print(f"  {s:4} {pf:4} | {np.mean(n):.1f} ({100*np.mean(np.array(n)<3):.0f}%) | {100*np.mean(C):.0f}% {100*np.mean(X) if X else 0:.0f}% {100*np.mean(A_):.0f}%")
import yfinance as yf
d=yf.Ticker("NQ=F").history(period="7d",interval="1m",prepost=True,auto_adjust=False).tz_convert("America/New_York"); q=d.index+pd.Timedelta(hours=6); A=np.column_stack([d.Open,d.High,d.Low,d.Close,d.Volume]).astype(float)
Y={k:A[q.normalize()==k] for k in q.normalize().unique()}; Y={k:x for k,x in Y.items() if len(x)>1300}
for k,x in Y.items():
    lo,hi=x[:,2].min(),x[:,1].max()
    for s,pf in((.8,.12),(1,.12),(1,.2)):
        L=lambda y,p:[(round(z[0]*4)/4,round(100*z[1])) for z in lv(y,(1,2,4),s*2.4,p,lo,hi)[0]]; a,b=L(x[::2],pf*.6),L(x[1::2],pf*.6); print(k.strftime("%d"),lo,hi,s,pf,[z for z in L(x,pf) if all(any(abs(z[0]-r[0])<=.0084*(hi-lo) for r in h) for h in(a,b))])
from data import minutes,days
D=days(minutes()); K=[k for k in sorted(D) if len(D[k])>1200][::12]; filtro([np.column_stack([D[k][:,1:5],np.ones(len(D[k]))]) for k in K],"15 anos, tempo por preço")
