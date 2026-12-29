"""O que muda mesmo o resultado do AMD da manhã de Nova Iorque: onde entrar, onde pôr o stop, quando sair.
Minutos contados desde as 18:00 (09:30 = 930). Distâncias em ADR (amplitude média de 20 sessões). R já com custo."""
import sys, time, numpy as np, pandas as pd
from multiprocessing import Pool
from ciclos import estrutura
A0,A1,LO0,LO1,P0,OP,FIM,CL=120,360,480,660,660,930,1050,1320
PTS=(5,10,15,20,30,40,60,80); ADRH=float(sys.argv[1]) if len(sys.argv)>1 else 482.; CST=5e-5

def sim(B,j,s,ent,stp,alvo,be=None,ate=CL,lim=False,mk=False):
    """Entrada na barra j em ent. Na mesma barra conta primeiro o stop. be = preço que leva o stop à entrada. Devolve (R, pior ida contra)."""
    m,o,h,l,c=B; q=np.searchsorted(m,ate); H,L,C=h[j:q],l[j:q],c[j:q]
    if not len(C): return np.nan,np.nan
    rk=(ent-stp)*s; mau,bom=(L,H) if s>0 else (H,L); cst=CST*ent/rk
    x=(mau-stp)*s<=0; g=(bom-alvo)*s>=0
    if lim: g=g.copy(); g[0]=False
    ix=int(np.argmax(x)) if x.any() else 10**6; ig=int(np.argmax(g)) if g.any() else 10**6; r=None
    if be is not None:
        b=(bom-be)*s>=0
        if lim: b=b.copy(); b[0]=False
        if b.any():
            ib=int(np.argmax(b))
            if ib<ix and ib<ig:
                y=(mau[ib+1:]-ent)*s<=0
                if y.any():
                    iy=ib+1+int(np.argmax(y))
                    if iy<=ig: return -cst,np.nan
    if ix==ig==10**6: return (C[-1]-ent)*s/rk-cst,np.nan
    if ix<=ig: return -1-cst,np.nan
    return (alvo-ent)*s/rk-cst,max(0,((ent-mau[:ig+1])*s).max())

def saida(B,j,s,ent,d,a):
    m,o,h,l,c=B; q=np.searchsorted(m,CL); mau,bom=(l,h) if s>0 else (h,l); x=((mau[j:q]-ent)*s<=-d)|((bom[j:q]-ent)*s>=a)
    return m[j+int(np.argmax(x))] if x.any() else CL
def dois(B,j,s,ent,d,a,**k):
    """o trade e o seu espelho: mesma hora, mesmas distâncias, lado contrário"""
    be=k.pop("be",None); u=sim(B,j,s,ent,ent-s*d,ent+s*a,be=None if be is None else ent+s*be,**k); v=sim(B,j,-s,ent,ent+s*d,ent-s*a,be=None if be is None else ent-s*be,**k)
    return u[0],v[0],u[1]

def um(D):
    B,ant,adr,tf=D["B"],D["ant"],D["adr"],D["tf"]; m,o,h,l,c=B; out=[]
    if not((m>=OP)&(m<CL)).sum()>330 or not((m>=A0)&(m<OP)).sum()>600: return out
    cut=lambda a,b:(m>=a)&(m<b); px=o[np.searchsorted(m,OP)]; w=cut(LO0,FIM+tf)
    # velas do timeframe do gatilho
    q=(m[w]//tf); X=[y[w] for y in(o,h,l,c)]; k=np.r_[0,np.flatnonzero(q[1:]!=q[:-1])+1]; e_=np.r_[k[1:],len(q)]-1
    T=q[k]*tf; O,H,L,C=X[0][k],np.maximum.reduceat(X[1],k),np.minimum.reduceat(X[2],k),X[3][e_]
    EV=estrutura(T,O,H,L,C,2)
    for s in(1,-1):
        Y=l if s>0 else h; Z=h if s>0 else l; f=(np.min if s>0 else np.max); F=(np.max if s>0 else np.min)
        lv=dict(as_=f(Y[cut(A0,A1)]) if cut(A0,A1).any() else np.nan,lo=f(Y[cut(LO0,LO1)]) if cut(LO0,LO1).any() else np.nan,pr=f(Y[cut(P0,OP)]),pd=ant[0] if s>0 else ant[1])
        fim=dict(as_=A1,lo=LO1,pr=OP,pd=0); viva={a:v==v and not ((Y[cut(fim[a],OP)]-v)*s<0).any() for a,v in lv.items()}
        # alvo: liquidez mais perto do outro lado, por tirar às 09:30
        op=F(Z[cut(0,OP)]); cand=[x for x in(F(Z[cut(A0,A1)]),F(Z[cut(LO0,LO1)]),F(Z[cut(P0,OP)]),op,ant[1] if s>0 else ant[0]) if x==x and (x-px)*s>.05*adr]
        on=(np.max(h[cut(0,OP)])-np.min(l[cut(0,OP)]))/adr; asr=(np.max(h[cut(A0,A1)])-np.min(l[cut(A0,A1)]))/adr if cut(A0,A1).any() else np.nan
        on_=cut(A0,OP); ie=np.flatnonzero(on_)[np.argmin(Y[on_]*s)]; no=Y[ie]; te=m[ie]
        noite=dict(te=te,no_as=bool(te>=A1 and lv["as_"]==lv["as_"] and (no-lv["as_"])*s<0),no_pd=bool((no-lv["pd"])*s<0),pos=(px-no)*s/max(1e-9,np.max(h[on_])-np.min(l[on_])))
        base=dict(noite,d=D["d"],dow=D["d"].dayofweek,s=s,tf=tf,on=on,asr=asr,t4=D["t4"]==s,gap=(px-D["pc"])*s/adr,adr=adr/px)
        # cedo: primeiro fecho de volta para dentro depois de varrer
        if tf==1:
            for nm,v in(("on",f(Y[cut(0,OP)])),("pr",lv["pr"])):
                a=np.flatnonzero(cut(OP,FIM)&((Y-v)*s<0))
                if len(a):
                    b=np.flatnonzero(cut(m[a[0]],FIM)&((c-v)*s>0))
                    if len(b) and b[0]+1<len(m):
                        j=b[0]+1; E=f(Y[cut(OP,m[j])]); ent=o[j]; d=max((ent-E)*s+.01*adr,.02*adr); r=dict(base,tipo="cedo_"+nm,t=m[j],rk=d/adr,n=1)
                        for R in(1,2,3): r[f"M{R}"],r[f"M{R}m"],_=dois(B,j,s,ent,d,R*d)
                        out.append(r)
        n=0
        for i,k_,E,eb,Bk,I,z in EV:
            t=T[i]+tf
            if k_!=s or not OP<t<=FIM or T[eb]<OP: continue
            var=[a for a,v in lv.items() if viva[a] and (E-v)*s<0]
            n+=1; j=np.searchsorted(m,t)
            if j>=len(m) or m[j]>=CL-60: continue
            ent=o[j]; d=(ent-E)*s+.01*adr
            if d<=0.005*adr: continue
            leg=(c[j-1]-E)*s
            dl=[x for x in cand if (x-ent)*s>.05*adr and not ((Z[cut(OP,t)]-x)*s>=0).any()]; dol=min(x*s for x in dl)*s if dl else np.nan
            r=dict(base,tipo="bos",t=t,n=n,rk=d/adr,sw=len(var),**{"v_"+a.strip("_"):a in var for a in lv},prof=max([(v-E)*s for a,v in lv.items() if a in var],default=np.nan)/adr,idm=I==I,
                   dist=(E-no)*s/adr,ab=(ent-px)*s/adr,pc=(ent-D["pc"])*s/adr,
                   dur=t-T[eb],desl=abs(C[i]-O[i])/max(1e-9,(H[max(0,i-20):i+1]-L[max(0,i-20):i+1]).mean()),dol=(dol-ent)*s/adr if dol==dol else np.nan,outro=bool(((Z[cut(OP,t)]-op)*s>0).any()))
            # saídas, com o stop atrás do extremo
            for R in(1,2,3,5):
                r[f"M{R}"],r[f"M{R}m"],mae=dois(B,j,s,ent,d,R*d)
                if R==2: r["mae"]=mae/adr; r["x2"]=saida(B,j,s,ent,d,2*d)
                if R==3: r["x3"]=saida(B,j,s,ent,d,3*d)
            for R in(2,3,5): r[f"B{R}"],r[f"B{R}m"],_=dois(B,j,s,ent,d,R*d,be=d)
            r["Bm3"],r["Bm3m"],_=dois(B,j,s,ent,d,3*d,be=.5*d)
            r["F16"],r["F16m"],_=dois(B,j,s,ent,d,99*d); r["F12"],r["F12m"],_=dois(B,j,s,ent,d,99*d,ate=1080)
            if dol==dol: r["Dol"],r["Dolm"],_=dois(B,j,s,ent,d,(dol-ent)*s)
            # stop fixo em pontos de hoje: mesmo alvo em preço (2x o risco de trás do extremo) e alvo a 2x o próprio stop
            for p in PTS:
                u=p/ADRH*adr; r[f"S{p}"],r[f"S{p}m"],_=dois(B,j,s,ent,u,2*d); r[f"Q{p}"],r[f"Q{p}m"],_=dois(B,j,s,ent,u,2*u)
            # esperar pelo recuo: ordem limite a 50%, 70,5% da perna e no OB; não executada = nan
            for nm,e in(("L50",c[j-1]-s*.5*leg),("L70",c[j-1]-s*.705*leg),("Lob",z)):
                dd=(e-E)*s+.01*adr
                if dd<=.005*adr or (e-c[j-1])*s>=0: continue
                w_=np.flatnonzero((m>=t)&(m<t+45)&((Y-e)*s<=0)); r[nm+"rk"]=dd/adr
                if not len(w_): r[nm+"f"]=0; continue
                r[nm+"f"]=1; r[nm],r[nm+"m"],_=dois(B,w_[0],s,e,dd,2*dd,lim=True); r[nm+"x"],r[nm+"xm"],_=dois(B,w_[0],s,e,dd,2*d,lim=True)
            out.append(r)
            if n==3: break
    return out

def prepara(x,h4=None):
    f=x.index+pd.Timedelta(hours=6); k=f.normalize().values; mi=((f-f.normalize()).total_seconds()//60).values.astype(int); V=[x[q].values for q in "ohlc"]
    cut=np.flatnonzero(k[1:]!=k[:-1])+1; J=[]; hist=[]; ant=None
    for a,b in zip(np.r_[0,cut],np.r_[cut,len(k)]):
        D=pd.Timestamp(k[a]); m=mi[a:b]
        if len(m)<900 or D.dayofweek>4: continue
        B=(m,*[v[a:b] for v in V]); ry=(m>=OP)&(m<CL)
        if ry.sum()<330: continue
        if len(hist)>=20 and ant is not None:
            for tf in(1,3,5): J.append(dict(d=D,B=B,ant=ant[:2],pc=ant[2],adr=float(np.mean(hist[-20:])),tf=tf,t4=h4.lado((D-pd.Timedelta(hours=6)+pd.Timedelta(minutes=OP)).to_datetime64()) if h4 else 0))
        hist.append(B[2][ry].max()-B[3][ry].min()); ant=(B[3].min(),B[2].max(),B[4][ry][-1])
    return J
if __name__=="__main__":
    t=time.time()
    from data import minutes,transicao
    from ciclos import HTF
    x=minutes(); x.index=x.index.tz_localize(None); x=x[~x.index.duplicated()].sort_index()
    g=x.groupby(x.index.floor("5min")).agg(o=("o","first"),h=("h","max"),l=("l","min"),c=("c","last")); J=prepara(x,HTF(g,"4h")); print("dias",len(J)//3,round(time.time()-t),"s",flush=True)
    with Pool(4) as p: R=[r for y in p.imap_unordered(um,J,chunksize=40) for r in y]
    r=pd.DataFrame(R); r=r[~transicao(r.d)].sort_values(["d","tf","s","t"]); r.to_csv("amdteste.csv.gz",index=False,float_format="%.3f"); print(len(r),r.d.min(),r.d.max(),r.groupby(["tipo","tf"]).size().to_dict(),round(time.time()-t),"s")
