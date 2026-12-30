import sys,os; sys.path[:0]=[os.path.dirname(os.path.dirname(os.path.abspath(__file__))),os.path.dirname(os.path.abspath(__file__))]
import numpy as np,pandas as pd
from lvn import perfil,suave,vales
from data import minutes,days
rng=np.random.default_rng(3); D=days(minutes()); K=[k for k in sorted(D) if len(D[k])>900]
def niveis(x,mx=6):
    v=np.ones(len(x)); lo,hi=x[:,3].min(),x[:,2].max(); st=(hi-lo)/240; g=lambda i,p:[((a+b)/2,f,a,b) for c,f,a,b in vales(suave(perfil(x[i,2],x[i,3],v[i],lo,hi),2.4),p)]; m=np.arange(len(x)); a,b=g(m%2==0,.06),g(m%2==1,.06); R=[]
    for z in sorted(g(m>=0,.1),key=lambda z:-z[1]):
        if len(R)<mx and all(any(abs(z[0]-r[0])<=2.01 or z[2]-1<=r[0]<=z[3]+1 for r in h) for h in(a,b)) and not any(k[2]<=z[0]<=k[3] for k in R): R.append(z)
    return [lo+(z[0]+.5)*st for z in R],lo,hi
L={}; R=[]; rg={}
for j,k in enumerate(K):
    x=D[k]; n=x[(x[:,0]>=930)&(x[:,0]<1320)]
    if len(n)>300: rg[k]=n[:,2].max()-n[:,3].min()
    if j>21 and len(n)>300:
        Rm=np.mean([rg[q] for q in K[j-20:j] if q in rg]); o=n[0,1]
        for atras in(1,2):
            q=K[j-atras]; lv,lo,hi=L[q]; Ls=[("LVN",p) for p in lv]; Ls+=[("acaso",o+(p-o)*rng.uniform(.6,1.4)) for p in lv for _ in range(3)]
            for nm,p in Ls:
                if abs(p-o)<.03*Rm: continue
                s=1 if p>o else -1; h=s*(n[:,2] if s>0 else n[:,3]); l=s*(n[:,3] if s>0 else n[:,2]); i=np.flatnonzero(h>=s*p)
                if not len(i) or i[0]>len(n)-5: continue
                i=i[0]; r=[k,atras,nm]
                for b in(.08,.15,.25):
                    u=np.flatnonzero(h[i:]>=s*p+b*Rm); w=np.flatnonzero(l[i+1:]<=s*p-b*Rm); u=u[0] if len(u) else 9999; w=w[0]+1 if len(w) else 9999; r.append(np.nan if u==w==9999 else float(w<u))
                R.append(r)
    L[k]=niveis(x)
print("dias",len(K),"linhas por dia",round(np.mean([len(v[0]) for v in L.values()]),1)); R=pd.DataFrame(R,columns="d atras n b8 b15 b25".split())
for (a,n),g in R.groupby(["atras","n"]): print(a,"dia(s) antes",n,len(g),"toques | virou antes de atravessar:",[f"{100*g[b].mean():.1f}%" for b in("b8","b15","b25")],"±",round(100*.5/len(g)**.5,1))
for n,g in R.groupby("n"): print("os dois",n,len(g),[f"{100*g[b].mean():.1f}%" for b in("b8","b15","b25")])
