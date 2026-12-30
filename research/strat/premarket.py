"""Partição do dia em janelas de Nova Iorque e o que a abertura faz ao high/low das 05:00 às 09:30."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np,pandas as pd
from data import minutes,transicao,days
M=lambda h,m=0:((h-18)%24)*60+m
W=[("18-20",0,M(20)),("Asia 20-00",M(20),M(0)),("00-02",M(0),M(2)),("Londres 02-05",M(2),M(5)),("Pre 05-09:30",M(5),M(9,30)),("Abertura",M(9,30),M(11)),("11-13:30",M(11),M(13,30)),("Tarde",M(13,30),M(16)),("16-17",M(16),M(17))]
D=days(minutes()); K=[k for k in sorted(D) if len(D[k])>900]; tr=set(pd.DatetimeIndex(K)[transicao(K)]); R=[]
for k in K:
    if k in tr: continue
    A=D[k]; f=lambda a,b:A[(A[:,0]>=a)&(A[:,0]<b)]; p,o,t,l,a=f(M(5),M(9,30)),f(M(9,30),M(11)),f(M(9,30),M(16)),f(M(2),M(5)),f(M(20),M(0))
    if min(map(len,(p,o,l,a)))<60 or len(t)<300: continue
    H,L=p[:,2].max(),p[:,3].min(); u=t[t[:,2]>H]; v=t[t[:,3]<L]; tu=u[0,0] if len(u) else 9999; tv=v[0,0] if len(v) else 9999; hi,lo=A[:,2].max(),A[:,3].min()
    r=dict(d=k,hi=int(A[A[:,2].argmax(),0]),lo=int(A[A[:,3].argmin(),0]),tu=tu,tv=tv,rg=(H-L)/A[0,1]*1e4,lonH=l[:,2].max()>a[:,2].max(),lonL=l[:,3].min()<a[:,3].min())
    # varreu primeiro um lado na abertura; fechou uma vela de 5 min de volta dentro do range até às 11:30?
    r["s"]=1 if tv<tu and tv<M(11) else -1 if tu<tv and tu<M(11) else 0; r["dentro"]=np.nan
    if r["s"]:
        t0=min(tu,tv); x=t[(t[:,0]>=t0)&(t[:,0]%5==4)]; c=x[x[:,4]>L] if r["s"]>0 else x[x[:,4]<H]; r["dentro"]=c[0,0]-t0 if len(c) else 9999
        ext=t[(t[:,0]>=t0)&(t[:,0]<M(11)+0)]; e=ext[:,3].min() if r["s"]>0 else ext[:,2].max(); r["ficou"]=(e<=lo) if r["s"]>0 else (e>=hi)
    R.append(r)
R=pd.DataFrame(R)
for ini in("2011","2018-10","2023"):
    h=R[R.d>=ini]; print("\n==",ini,len(h)); 
    for n,a,b in W: print(f"{n:14} {100*(((h.hi>=a)&(h.hi<b))|((h.lo>=a)&(h.lo<b))).mean():5.1f} acaso {100*(1-(1-(b-a)/1380)**2):4.1f}")
    u,v=h.tu<M(11),h.tv<M(11); print("abertura varre pre: algum",round(100*(u|v).mean(),1),"so um",round(100*(u^v).mean(),1),"dois",round(100*(u&v).mean(),1))
    q=h[h.s!=0]; ot=np.where(q.s>0,q.tu,q.tv); print("depois de varrer um, chega ao outro ate 16:00",round(100*(ot<9999).mean(),1),"n",len(q),"| low primeiro",round(100*(ot[q.s>0]<9999).mean(),1),"high primeiro",round(100*(ot[q.s<0]<9999).mean(),1))
    for lim in(15,30,60): g=q.dentro<=lim; print(f"  voltou a fechar dentro em {lim}min: {100*g.mean():.1f}% dos casos, chega ao outro {100*(ot[g]<9999).mean():.1f}%, sem voltar {100*(ot[~g]<9999).mean():.1f}%")
    print("extremo da abertura ficou o do dia",round(100*q.ficou.astype(float).mean(),1)); print("Londres passa a Asia",round(100*(h.lonH|h.lonL).mean(),1))
    print("range pre mediano pb",round(h.rg.median(),1))
