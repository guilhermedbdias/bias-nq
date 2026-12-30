"""ET: varre o high/low das 05:00 em diante na NY AM e a vela de 2, 3 ou 5 minutos fecha de volta para lá da última vela do sweep."""
import sys,os; sys.path[:0]=[os.path.dirname(os.path.dirname(os.path.abspath(__file__))),os.path.dirname(os.path.abspath(__file__))]
import numpy as np,pandas as pd
M=lambda h,m=0:((h-18)%24)*60+m
JAN=((M(8,30),M(9,30)),(M(9,30),M(11))); TF=(2,3,5); MODO=("vela","seguidas","pavio"); FIM=M(16)
def velas(A,n):
    g=A[:,0]//n; i=np.r_[0,np.flatnonzero(np.diff(g))+1]; j=np.r_[i[1:],len(A)]-1
    return g[i]*n,A[i,1],np.maximum.reduceat(A[:,2],i),np.minimum.reduceat(A[:,3],i),A[j,4]
def espelho(A): return np.column_stack([A[:,0],-A[:,1],-A[:,3],-A[:,2],-A[:,4]])
def gatilho(B,k0,lvl,t1,n,modo):
    s,o,h,l,c=B; e=k0
    for k in range(k0,len(s)):
        if s[k]+n>t1: return None
        if h[k]>=h[e]: e=k
        j=e
        while j>=0 and c[j]<=o[j]: j-=1
        if j<0: continue
        i=j
        if modo=="seguidas":
            while i>0 and c[i-1]>o[i-1]: i-=1
        ref=l[j] if modo=="pavio" else o[i]
        if k>j and c[k]<ref and c[k]<lvl: return k,e,j
    return None
def saida(P,i,ent,stop,alvo):
    """1 alvo, 0 stop, nan nenhum; e o resultado em pontos (short)"""
    h=P[i:,2]; l=P[i:,3]; a=h>=stop; b=l<=alvo; x=a.argmax() if a.any() else 1<<30; y=b.argmax() if b.any() else 1<<30
    if y<x: return 1.,ent-alvo
    if x<1<<30: return 0.,ent-stop
    return np.nan,ent-P[-1,4]
def eventos(A,modos=MODO,tfs=TF,q=1):
    """todos os ET de um dia, já em sentido short (os de compra vêm espelhados)"""
    R=[]
    for lado in(-1,1):
        X=A if lado<0 else espelho(A); P=X[X[:,0]<FIM]; m=P[:,0]; B={n:velas(P[m>=M(4)],n) for n in tfs}
        for w,(t0,t1) in enumerate(JAN):
            p=P[(m>=M(5))&(m<t0)]; f=P[(m>=t0)&(m<t1)]
            if len(p)<120/q or len(f)<40/q: continue
            H,L=p[:,2].max(),p[:,3].min(); v=np.flatnonzero(f[:,2]>H)
            if not len(v): continue
            ts=f[v[0],0]; noite=P[m<ts][:,3].min(); topo=P[m<t0][:,2].max(); R.append(dict(lado=lado,w=w,ts=ts,tf=0,modo="sweep"))
            for n in tfs:
                k0=np.searchsorted(B[n][0],ts,"right")-1
                for md in modos:
                    g=gatilho(B[n],k0,H,t1,n,md)
                    if g is None: continue
                    k,e,j=g; s,o,h,l,c=B[n]; te=s[k]+n; i=np.searchsorted(m,te)
                    if i>=len(P)-5: continue
                    ent=P[i,1]; q=slice(min(j,k0),k+1); s1=h[k0:k+1].max()+.25; s2=max(o[j:k+1].max(),c[j:k+1].max())+.25
                    R.append(dict(lado=lado,w=w,ts=ts,tf=n,modo=md,te=te,ent=ent,ds=s1-ent,dc=s2-ent,do=ent-L,dn=ent-noite,corpo=o[k]-c[k],fundo=s1-H,ext=s1-.25,H=H,topo=topo))
    return R
MED=[("s",r) for r in(1,2,3)]+[("c",r) for r in(1,2,3)]+[("s","o"),("c","o"),("s","n"),("c","n")]
def mede(P,te,esc,r):
    """r: linha com as distâncias; esc muda a escala para o dia de controlo"""
    i=np.searchsorted(P[:,0],te)
    if i>=len(P)-5: return [np.nan]*(2*len(MED))
    ent=P[i,1]; O=[]
    for a,b in MED:
        d=r["d"+a]*esc; t=(r["d"+a]*b if b in(1,2,3) else r["d"+b])*esc
        if d<=0.5*esc or t<=0: O+=[np.nan,np.nan]; continue
        v,g=saida(P,i,ent,ent+d,ent-t); O+=[v,(g-1.0*esc)/d]
    return O
COL=[f"{x}{a}{b}" for a,b in MED for x in("v","g")]
