"""Níveis (high/low de 1 minuto, o mais alto/baixo de R minutos para cada lado) por tirar, e o que lhes acontece até ao fim da NY AM ou NY PM."""
import sys,os; sys.path[:0]=[os.path.dirname(os.path.dirname(os.path.abspath(__file__))),os.path.dirname(os.path.abspath(__file__))]
import numpy as np,pandas as pd
M=lambda h,m=0:((h-18)%24)*60+m
hh=lambda t:f"{int((t+1080)//60%24):02d}:{int((t+1080)%60):02d}"
SES={"am":(M(8,30),M(11),M(5),list(range(M(8),M(10,46),5))),
     "pm":(M(13,30),M(16),M(9,30),list(range(M(13),M(15,46),5)))}
R=10
def niveis(A,r=R):
    """lista de (minuto, lado, preço, minuto em que foi tirado ou 9999, força até 30 min, quantos níveis mais antigos ele próprio tirou)"""
    m,H,L=A[:,0],A[:,2],A[:,3]; n=len(m); O=[]
    if n<2*r+1: return O
    for s,X in((1,H),(-1,-L)):
        W=np.lib.stride_tricks.sliding_window_view(X,2*r+1); c=X[r:n-r]; ok=np.flatnonzero((c>=W[:,:r].max(1))&(c>W[:,r+1:].max(1)))+r; V=[]
        for i in ok:
            k=np.flatnonzero(X[i+1:]>X[i]); q=i+1+k[0] if len(k) else -1; b=np.flatnonzero(X[:i]>X[i]); a=b[-1] if len(b) else -1
            f=min(i-a if a>=0 else 999,999)
            tirou=sum(1 for v in V if (v[4]<0 or v[4]>i-r) and v[2]<X[i] and v[0]<i-r) ; V.append((i,s,X[i],0,q))
            O.append((m[i],s,s*X[i],m[q] if q>=0 else 9999.,m[i]-m[a] if a>=0 else 999.,tirou))
    return O
def perna(A,a,b):
    X=A[(A[:,0]>=a)&(A[:,0]<b)]
    if len(X)<10: return None
    H,L,t=X[:,2],X[:,3],X[:,0]; mn=np.minimum.accumulate(L); mx=np.maximum.accumulate(H); iu=np.argmax(H-mn); id=np.argmax(mx-L)
    su=np.flatnonzero(L[:iu+1]==mn[iu])[-1]; sd=np.flatnonzero(H[:id+1]==mx[id])[-1]
    return (1,H[iu]-mn[iu],t[su],t[iu]) if H[iu]-mn[iu]>=mx[id]-L[id] else (-1,mx[id]-L[id],t[sd],t[id])
CO=["ses","T","lado","t","d","tk","pre","volta","dirp","tp","forca","tirou","reac","n_antes","n_lado","d_op","rv15","rv60","on","pos5","mov830","mov30","mov5","eq","dow","ext5","ext18","V","Va"]
def linhas(A,V,Va,dow,so=None):
    """V: média do range diário dos 10 dias anteriores; Va: média do range da própria janela nos 20 dias anteriores (dict por sessão)"""
    m,o,H,L,C=A.T; N=niveis(A); O=[]; dc=np.r_[0,np.diff(C)]; q2=np.cumsum(dc**2)
    for se,(w0,w1,f0,TT) in SES.items():
        if perna(A,w0,w1) is None or m[-1]<w1-5 or not np.isfinite(Va.get(se,np.nan)): continue
        for T in TT:
            i=np.searchsorted(m,T)
            if i<200 or m[i-1]<T-3: continue
            pe=perna(A,T,w1) if w1-T>=30 else None   # main move: a maior perna daqui até ao fim da janela
            if pe is None: pe=(0,0.,-1.,-1.)
            P=C[i-1]; c=[x for x in N if x[0]+R<T and x[3]>=T and x[0]>=f0]
            hi18,lo18=H[:i].max(),L[:i].min(); j5=np.searchsorted(m,f0); hi5,lo5=H[j5:i].max(),L[j5:i].min(); j8=min(np.searchsorted(m,w0),i-1); jj=lambda z:max(np.searchsorted(m,T-z),0)
            rv=lambda z:np.sqrt(max(q2[i-1]-q2[max(jj(z)-1,0)],0))
            r15,r60=rv(15),rv(60)
            for s in(1,-1):
                g=sorted([x for x in c if x[1]==s and s*(x[2]-P)>=0],key=lambda x:s*x[2]); op=[abs(x[2]-P) for x in c if x[1]==-s and s*(P-x[2])>=0 and x[0]>=f0]; k5=0
                g5=[x for x in g if x[0]>=f0]
                for x in g:
                    t,_,p,q,f,ti=x; d=s*(p-P); z=np.searchsorted(m,t); reac=(p-L[z:i].min()) if s>0 else (H[z:i].max()-p); tk=q<w1; pre=tk and q<=pe[2]
                    na=sum(1 for y in g5 if s*y[2]<s*p)
                    O.append((0 if se=="am" else 1,T,s,t,d/V,tk,pre,tk and pre and pe[0]==-s,pe[0],pe[2],f,ti,reac/V,na,len(g5),(min(op)/V if op else np.nan),r15/V,r60/V,(hi18-lo18)/V,(P-lo5)/max(hi5-lo5,1e-9),(P-o[j8])/V,(P-C[max(jj(30)-1,0)])/V,(P-C[max(jj(5)-1,0)])/V,sum(1 for y in g if y is not x and abs(y[2]-p)<.02*V),dow,(p>=hi5) if s>0 else (p<=lo5),(p>=hi18) if s>0 else (p<=lo18),V,Va[se]))
    return O
def medidas(D,K):
    """range diário e das janelas, e médias só com dias anteriores"""
    r={k:(D[k][:,2].max()-D[k][:,3].min()) for k in K}; w={}
    for k in K:
        A=D[k]; w[k]={}
        for se,(a,b,_,_) in SES.items():
            X=A[(A[:,0]>=a)&(A[:,0]<b)]; w[k][se]=X[:,2].max()-X[:,3].min() if len(X)>100 else np.nan
    V={k:np.mean([r[q] for q in K[max(0,j-10):j]]) if j>=10 else np.nan for j,k in enumerate(K)}
    Va={k:{se:np.nanmean([w[q][se] for q in K[max(0,j-20):j]]) if j>=20 else np.nan for se in SES} for j,k in enumerate(K)}
    return V,Va
