"""Rede pequena que aprende até onde o NQ ainda anda: para cada lado, a probabilidade de tocar a uma distância d
(em ADR) na próxima hora e até às 16:00 de Nova Iorque. Só guarda pesos e resultados, nada de preços."""
import sys, json, time, numpy as np, pandas as pd
from math import sqrt, pi
from scipy.special import erfc
NB=264; OP=186; T0=168; T1=262   # velas de 5m desde as 18:00: 09:30=186, 08:00=168, 15:50=262, 16:00=264
NOM=["hora","resta","rv30","rv120","amp18","ampNY","adr5","abriu","gap","pos","perto","movNY","idade","lado"]

def matriz(x):
    """x com índice em hora de NY sem fuso -> dias x 264 x (o,h,l,c)"""
    s=x.index+pd.Timedelta(hours=6); dia=s.normalize(); b=((s-dia).total_seconds()//300).astype(int).values
    k,u=pd.factorize(dia); A=np.full((len(u),NB,4),np.nan); ok=b<NB; A[k[ok],b[ok]]=x[["o","h","l","c"]].values[ok]
    return pd.DatetimeIndex(u),A

def amostras(D,A):
    out=[]; q=[]
    n5=np.isfinite(A[:,OP:,3]).sum(1); bom=n5>=74
    D,A=D[bom],A[bom]; amp=np.nanmax(A[:,OP:,1],1)-np.nanmin(A[:,OP:,2],1); fecho=np.array([a[np.flatnonzero(np.isfinite(a))[-1]] for a in A[:,:,3]])
    X=[];Y=[];K=[]
    for i in range(20,len(D)):
        a=A[i]
        if np.isfinite(a[:OP,3]).sum()<150: continue
        # buracos: vela sem negócio fica no último fecho
        c=pd.Series(a[:,3]).ffill().bfill().values; o,h,l=(np.where(np.isfinite(a[:,j]),a[:,j],c) for j in(0,1,2))
        adr=amp[i-20:i].mean(); adr5=amp[i-5:i].mean(); pc=fecho[i-1]; tr=np.maximum(h,np.r_[c[0],c[:-1]])-np.minimum(l,np.r_[c[0],c[:-1]])
        H=np.maximum.accumulate(h); L=np.minimum.accumulate(l); ih=np.array([0]*NB); il=ih.copy()
        for j in range(1,NB): ih[j]=j if h[j]>=H[j-1] else ih[j-1]; il[j]=j if l[j]<=L[j-1] else il[j-1]
        HN=np.maximum.accumulate(h[OP:]); LN=np.minimum.accumulate(l[OP:])
        FH=np.maximum.accumulate(h[::-1])[::-1]; FL=np.minimum.accumulate(l[::-1])[::-1]; ct=np.cumsum(tr)
        for j in range(T0,T1+1):   # j = velas já fechadas; preço = fecho da vela j-1
            p=c[j-1]; e=j-1; ny=j>OP; r30=(ct[e]-ct[e-6])/6; r120=(ct[e]-ct[e-24])/24; rg=max(H[e]-L[e],1e-9)
            am=(HN[e-OP]-LN[e-OP])/adr if ny else 0.; mv=(p-o[OP])/adr if ny else 0.; f=min(j+12,NB)
            for s in(1,-1):
                ext=(H[e]-p) if s>0 else (p-L[e]); id_=(e-(ih[e] if s>0 else il[e]))/78
                X.append((j-OP,NB-j,r30/adr,r120/adr,rg/adr,am,adr5/adr,float(j>=OP),s*(p-pc)/adr,ext/rg,np.exp(-abs(j-OP)/6),s*mv,id_,s))
                m1=max(h[j:f].max()-p if s>0 else p-l[j:f].min(),0)/adr; m2=max(FH[j]-p if s>0 else p-FL[j],0)/adr
                Y.append((m1,m2,ext/adr)); K.append((i,j,adr/p))
    return D,np.array(X,np.float32),np.array(Y,np.float32),np.array(K)

def pre(X):
    """transformações que se repetem iguais no Pine e na página"""
    Z=X.astype(np.float64).copy(); lg=lambda v:np.log(np.maximum(v,1e-4))
    Z[:,0]=X[:,0]/78.; Z[:,1]=np.sqrt(X[:,1]/78.)
    for k in(2,3,4,6): Z[:,k]=lg(X[:,k])
    Z[:,8]=np.clip(X[:,8],-2,2); Z[:,10]=np.clip(X[:,10],-1,1); Z[:,11]=np.clip(X[:,11],-2,2); Z[:,12]=X[:,12]; return Z

class Rede:
    def __init__(s,n,h=(24,16),seed=1):
        r=np.random.default_rng(seed); k=[n,*h,4]; s.W=[r.normal(0,1/sqrt(a),(a,b)) for a,b in zip(k,k[1:])]; s.b=[np.zeros(b) for b in k[1:]]
        s.W[-1]*=.1; s.b[-1][:]=[np.log(.25),0,np.log(.45),0]
    def fwd(s,X):
        a=[X]
        for i,(W,b) in enumerate(zip(s.W,s.b)): z=a[-1]@W+b; a.append(np.tanh(z) if i<len(s.W)-1 else z)
        return a
def prob(O,ld,k):
    """O=[ln a1,ln b1,ln a2,ln b2]; ld=ln da distância; k=0 próxima hora, 1 até às 16:00"""
    la=O[:,2*k][:,None]; lb=np.clip(O[:,2*k+1],-1,1)[:,None]; z=np.exp(np.clip(np.exp(lb)*(ld-la),-30,4)); return erfc(z/sqrt(2)),z,lb,la
def treina(X,M,Xv,Mv,ep=30,bs=4096,h=(24,16),seed=1,lr=3e-3,wd=1e-5,log=True):
    r=np.random.default_rng(seed); R=Rede(X.shape[1],h,seed); P=R.W+R.b; m=[np.zeros_like(p) for p in P]; v=[np.zeros_like(p) for p in P]; t=0; best=(9,None); N=len(X); sem=0
    ldv=np.log(np.random.default_rng(5).uniform(.02,1.2,(len(Xv),4)))
    for e in range(ep):
        ix=r.permutation(N); 
        for q in range(0,N-bs+1,bs):
            I=ix[q:q+bs]; a=R.fwd(X[I]); O=a[-1]; G=np.zeros_like(O)
            for k in(0,1):
                d=np.exp(r.uniform(np.log(.01),np.log(1.5),(bs,4))) if k else np.exp(r.uniform(np.log(.005),np.log(.8),(bs,4)))
                ld=np.log(d); y=(M[I,k][:,None]>=d); p,z,lb,la=prob(O,ld,k); p=np.clip(p,1e-6,1-1e-6)
                gz=(p-y)/(p*(1-p))*(-sqrt(2/pi)*np.exp(-z*z/2)); b=np.exp(lb); G[:,2*k]=(gz*(-b*z)).mean(1); G[:,2*k+1]=(gz*(b*(ld-la)*z)).mean(1)
            g=np.clip(G,-5,5)/bs; gW=[];gb=[]
            for i in range(len(R.W)-1,-1,-1):
                gW.insert(0,a[i].T@g+wd*R.W[i]); gb.insert(0,g.sum(0)); 
                if i: g=(g@R.W[i].T)*(1-a[i]**2)
            t+=1; l=lr*.5*(1+np.cos(pi*t/(ep*(N//bs))))
            for p_,g_,m_,v_ in zip(P,gW+gb,m,v): m_*=.9; m_+=.1*g_; v_*=.999; v_+=.001*g_*g_; p_-=l*(m_/(1-.9**t))/(np.sqrt(v_/(1-.999**t))+1e-8)
        O=R.fwd(Xv)[-1]; L=np.mean([perda(prob(O,ldv,k)[0],Mv[:,k][:,None]>=np.exp(ldv)) for k in(0,1)])
        if log and e%5==4: print("época",e+1,"validação",round(L,5),flush=True)
        if L<best[0]: best=(L,[p.copy() for p in P])
    for p,b in zip(P,best[1]): p[...]=b
    return R,best[0]
def perda(p,y): p=np.clip(p,1e-6,1-1e-6); return float(-(np.where(y,np.log(p),np.log(1-p))).mean())
def brier(p,y): return float(((p-y)**2).mean())
def auc(p,y):
    r=pd.Series(p).rank().values; n=y.sum(); m=len(y)-n; return float((r[y].sum()-n*(n+1)/2)/(n*m)) if n and m else np.nan
def calib(p,y,c=(0,.05,.1,.2,.3,.4,.5,.6,.7,.8,.9,.95,1.001)):
    k=np.digitize(p,c)-1; return [(round(float(p[k==i].mean()),3),round(float(y[k==i].mean()),3),int((k==i).sum())) for i in range(len(c)-1) if (k==i).sum()>50]

def tudo(x,fora=None,v0=2019,te0=2022,ep=40,saida="ia.json",sementes=(1,2,3,4)):
    t=time.time(); D,A=matriz(x); 
    if fora is not None: q=~fora(D); D,A=D[q],A[q]
    D,X,Y,K=amostras(D,A); ano=D.year.values[K[:,0].astype(int)]; print("dias",len(D),"amostras",len(X),round(time.time()-t),"s",flush=True)
    Z=pre(X); tr=ano<v0; va=(ano>=v0)&(ano<te0); te=ano>=te0; mu,sd=Z[tr].mean(0),Z[tr].std(0)+1e-9; S=(Z-mu)/sd; M=Y[:,:2]; res={}
    def mede(R,E,nome):
        O=R.fwd(E[te])[-1]; m=M[te]; r={}; g=np.random.default_rng(9)
        for k,nm in((0,"1h"),(1,"16h")):
            d=g.uniform(.02,1.0 if k else .5,len(m)); p=prob(O,np.log(d)[:,None],k)[0][:,0]; y=m[:,k]>=d; r[nm]=dict(perda=perda(p,y),brier=brier(p,y),auc=auc(p,y),cal=calib(p,y))
        # o máximo/mínimo do dia (desde as 18:00) já está feito?
        dx=np.maximum(Y[te,2],1e-4); p=1-prob(O,np.log(dx)[:,None],1)[0][:,0]; y=m[:,1]<=dx; ny=X[te,0]>=0
        r["extremo"]=dict(perda=perda(p[ny],y[ny]),brier=brier(p[ny],y[ny]),auc=auc(p[ny],y[ny]),cal=calib(p[ny],y[ny]))
        for a,b in((0,6),(6,12),(12,18),(18,30),(30,48),(48,66),(66,77)):
            w=(X[te,0]>=a)&(X[te,0]<b); r["extremo"][f"{a}-{b}"]=dict(n=int(w.sum()),certo=round(float(((p[w]>.5)==y[w]).mean()),3),base=round(float(max(y[w].mean(),1-y[w].mean())),3),auc=round(auc(p[w],y[w]),3),forte=round(float((np.maximum(p[w],1-p[w])>=.8).mean()),3),forte_certo=round(float(((p[w]>.5)==y[w])[np.maximum(p[w],1-p[w])>=.8].mean()),3))
        # vai andar? amplitude da próxima hora: soma das duas medianas contra a real
        res[nome]=r; print("==",nome); print(json.dumps(r)); return O
    # comparação a sério: a tabela do que aconteceu a cada hora do dia nos anos de treino, sem rede nenhuma
    jj=X[:,0].astype(int)+OP-T0; TB=[[np.sort(M[tr&(jj==q),k]) for q in range(T1-T0+1)] for k in(0,1)]
    def tabela(k,q,d): t_=TB[k][q]; return 1-np.searchsorted(t_,d)/len(t_)
    g=np.random.default_rng(9); jt=jj[te]; mt=M[te]; rb={}
    for k,nm in((0,"1h"),(1,"16h")):
        dd=g.uniform(.02,1.0 if k else .5,len(mt)); p=np.empty(len(mt))
        for q in range(T1-T0+1): w=jt==q; p[w]=tabela(k,q,dd[w])
        y=mt[:,k]>=dd; rb[nm]=dict(perda=perda(p,y),brier=brier(p,y),auc=auc(p,y))
    dx=np.maximum(Y[te,2],1e-4); p=np.empty(len(mt))
    for q in range(T1-T0+1): w=jt==q; p[w]=1-tabela(1,q,dx[w])
    y=mt[:,1]<=dx; ny=X[te,0]>=0; rb["extremo"]=dict(perda=perda(p[ny],y[ny]),brier=brier(p[ny],y[ny]),auc=auc(p[ny],y[ny]),certo=float(((p[ny]>.5)==y[ny]).mean())); res["tabela"]=rb; print("== tabela por hora",json.dumps(rb))
    best=None
    for h in((16,8),):
        for sm in sementes:
            R,l=treina(S[tr],M[tr],S[va],M[va],ep=ep,h=h,seed=sm,log=False); print("rede",h,sm,"validação",round(l,5),round(time.time()-t),"s",flush=True)
            if h!=(40,24) and (best is None or l<best[0]-2e-5): best=(l,R,h)
            if h==(40,24): mede(R,S,"rede grande")
    R=best[1]; O=mede(R,S,"rede"); Otr=R.fwd(S[tr])[-1]; BA=np.array([Otr[jj[tr]==q,0].mean() for q in range(T1-T0+1)])
    mr=np.array([[np.median(mt[jt==q,k]) for k in(0,1)] for q in range(T1-T0+1)]); mp=np.array([[np.median(np.exp(O[jt==q,2*k]+np.log(.6745)/np.exp(O[jt==q,2*k+1]))) for k in(0,1)] for q in range(T1-T0+1)])
    print("mediana real e prevista por hora"); [print("%02d:%02d"%divmod((18*60+(q+T0)*5)%1440,60),mr[q].round(3),mp[q].round(3)) for q in range(0,95,6)]
    # quanto pesa cada entrada: baralhar e ver quanto piora
    L0=res["rede"]["16h"]["perda"]; g=np.random.default_rng(3); imp={}
    for k,nm in enumerate(NOM):
        E=S[te].copy(); E[:,k]=g.permutation(E[:,k]); o=R.fwd(E)[-1]; d=np.random.default_rng(9).uniform(.02,1.,len(E)); imp[nm]=round(perda(prob(o,np.log(d)[:,None],1)[0][:,0],M[te,1]>=d)-L0,5)
    print("peso",imp)
    # "vai andar": escala prevista a 1h contra a normal dessa hora, e o que aconteceu
    rt=np.exp((O[::2,0]+O[1::2,0])/2-BA[jt[::2]]); mv=(M[te,0][::2]+M[te,0][1::2]); hr=X[te,0][::2]; nm=pd.Series(mv).groupby(hr).transform("median").values; q=np.digitize(rt,np.quantile(rt,[.2,.4,.6,.8]))
    print("vai andar (quintil previsto -> amplitude real/normal da hora):",[round(float(np.mean(mv[q==i]/nm[q==i])),2) for i in range(5)],"correlação",round(float(np.corrcoef(np.log(rt),np.log(np.maximum(mv,1e-3)/nm))[0,1]),3),"limites",np.quantile(rt,[.05,.2,.4,.6,.8,.95]).round(2).tolist())
    # há direção? acertar para que lado anda mais até às 16:00 pela diferença entre os dois lados
    up,dn=O[::2,2],O[1::2,2]; mu_,md=M[te,1][::2],M[te,1][1::2]; f=np.abs(up-dn); w=f>=np.quantile(f,.8); print("direção: acerto",round(float(((up>dn)==(mu_>md)).mean()),3),"| 20% mais fortes",round(float(((up>dn)==(mu_>md))[w].mean()),3),"| sempre para cima",round(float((mu_>md).mean()),3))
    json.dump(dict(nomes=NOM,mu=mu.round(6).tolist(),sd=sd.round(6).tolist(),W=[w.round(5).tolist() for w in R.W],b=[b.round(5).tolist() for b in R.b],base=BA.round(4).tolist(),res=res,peso=imp,dias=len(D),teste=[str(D[K[te,0].astype(int)].min())[:10],str(D[-1])[:10]],h=best[2]),open(saida,"w"))
    print("feito",round(time.time()-t),"s"); return D,X,Y,K,R,S
if __name__=="__main__":
    from data import minutes,transicao
    x=minutes(); x.index=x.index.tz_localize(None); x=x[~x.index.duplicated()].sort_index(); g=x.groupby(x.index.floor("5min")); x5=g.agg(o=("o","first"),h=("h","max"),l=("l","min"),c=("c","last")); print("5m",len(x5),x5.index[-1],flush=True)
    tudo(x5,fora=transicao)
