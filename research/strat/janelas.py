"""O setup das notas (varre, RBOS, volta ao OB) no NQ, por janela de Nova Iorque. Minutos desde as 18:00."""
import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np,pandas as pd
from data import minutes,transicao,days
M=lambda h,m=0:((h-18)%24)*60+m
J={"Londres 02-05":(M(2),M(5)),"Pre 08-09:30":(M(8),M(9,30)),"Abertura 09:30-11":(M(9,30),M(11)),"Almoco 11-13:30":(M(11),M(13,30)),"Tarde 13:30-15:30":(M(13,30),M(15,30))}
FIM=M(16)
def m5(A):
    k=A[:,0]//5; c=np.flatnonzero(np.diff(k))+1; a=np.r_[0,c]; b=np.r_[c,len(A)]
    return np.column_stack([k[a]*5,A[a,1],np.maximum.reduceat(A[:,2],a),np.minimum.reduceat(A[:,3],a),A[b-1,4]])
def niveis(A,ini,pd_):
    f=lambda a,b:A[(A[:,0]>=a)&(A[:,0]<b)]
    L=[("PD",*pd_)] if pd_ else []
    for n,a,b in(("Asia",M(20),M(24)),("Lon",M(2),M(5)),("Pre",M(5),M(9,30)),("Man",M(9,30),M(11,30))):
        if b<=ini:
            x=f(a,b)
            if len(x)>30: L.append((n,x[:,2].max(),x[:,3].min()))
    return L
def setups(A,B,ini,fim,pd_,ext):
    """devolve o primeiro setup de cada lado na janela: (lado,t rbos,entrada,stop,alvo oposto)"""
    t,o,h,l,c=B.T; out=[]; L=niveis(A,ini,pd_)
    for s in(1,-1):               # 1 compra: varre um mínimo
        X=-h if s<0 else l; Hh=-l if s<0 else h; C=s*c; O=s*o; N=len(t)
        lv=[(-q[1] if s<0 else q[2]) for q in L]; op=[(-q[2] if s<0 else q[1]) for q in L]
        i0=np.searchsorted(t,ini); i1=np.searchsorted(t,fim); feito=False
        for i in range(max(i0,6),i1):
            pre=X[:i].min() if ext else None
            v=[z for z in lv if X[i]<z<=C[max(0,i-1)]+0 and X[max(0,i-12):i].min()>=z]   # nível ainda por varrer na última hora
            if not v: continue
            if ext and X[i]>pre: continue
            j=i; e=i; ok=None      # extremo da varridela
            while j<min(N-1,i+18):
                if X[j]<X[e]: e=j
                # último topo antes do extremo
                k=e-1
                while k>1 and not(Hh[k]>=Hh[k-1] and Hh[k]>=Hh[k+1]): k-=1
                if j>e and C[j]>Hh[k] and C[j]>max(v): ok=j; break
                j+=1
            if ok is None: continue
            q=e
            while q>0 and not C[q]<O[q]: q-=1   # última vela contrária
            if e-q>3: continue
            out.append((s,int(t[ok])+5,s*O[q],s*X[e],s*max([z for z in op if z>C[ok]],default=np.nan) if False else s*(min([z for z in op if z>C[ok]]) if any(z>C[ok] for z in op) else np.nan),float(t[e]),min(v)*s)); break
    return out
def trade(A,s,t0,en,st,alvo,R=2,espera=120,custo=6e-5):
    x=A[(A[:,0]>=t0)&(A[:,0]<FIM)]; r=s*(en-st)+en*3e-5
    if r<=0 or not len(x): return None
    st=en-s*r; tg=alvo if alvo is not None else en+s*R*r
    hi,lo=(x[:,2],x[:,3]) if s>0 else (-x[:,3],-x[:,2]); E,S,T=s*en,s*st,s*tg
    a=np.flatnonzero(lo<=E); b=np.flatnonzero(hi>=T)
    if not len(a) or x[a[0],0]>t0+espera: return ("nao",0)
    if len(b) and b[0]<a[0]: return ("nao",0)
    y=slice(a[0],None); k=np.flatnonzero(lo[y]<=S); g=np.flatnonzero(hi[y]>=T)
    kk=k[0] if len(k) else 10**9; gg=g[0] if len(g) else 10**9
    if gg==0: gg=g[1] if len(g)>1 and g[1]==1 else (10**9 if len(g)<2 else g[1])   # no minuto da entrada não conta ganho
    res=-1 if kk<=gg and kk<10**9 else (T-E)/r if gg<10**9 else (s*x[-1,4]-E)/r
    return ("sim",res-custo*en/r)
if __name__=="__main__":
    t0=time.time(); d=minutes(); d.index=d.index; D=days(d); K=[k for k in sorted(D) if len(D[k])>900]; tr=set(pd.DatetimeIndex(K)[transicao(K)]); print(len(K),"dias",round(time.time()-t0),"s",flush=True)
    H=[];T=[];pd_=None;LA=[];W=[]
    for k in K:
        A=D[k]; hi,lo=A[:,2].max(),A[:,3].min(); r=dict(d=k); r["hi"]=int(A[A[:,2].argmax(),0]); r["lo"]=int(A[A[:,3].argmin(),0]); W.append((k,hi,lo,r["hi"],r["lo"]))
        if k not in tr:
            H.append(r); B=m5(A)
            f=lambda a,b:A[(A[:,0]>=a)&(A[:,0]<b)]
            a,b,n=f(M(20),M(24)),f(M(2),M(5)),f(M(9,30),M(16)); w9=f(M(9,30),M(11)); on=f(0,M(9,30))
            if min(len(a),len(b),len(n),len(w9))>30:
                sh,sl=b[:,2].max()>a[:,2].max(),b[:,3].min()<a[:,3].min()
                LA.append(dict(d=k,sh=sh,sl=sl,dh=b[:,2].max()>=hi,dl=b[:,3].min()<=lo,onh=w9[:,2].max()>on[:,2].max(),onl=w9[:,3].min()<on[:,3].min(),lh=w9[:,2].max()>b[:,2].max(),ll=w9[:,3].min()<b[:,3].min(),dh9=w9[:,2].max()>=hi,dl9=w9[:,3].min()<=lo))
            for n,(i,j) in J.items():
                for q in setups(A,B,i,j,pd_,False):
                    s,t1,en,st,op,te,_=q
                    for nome,al in(("2R",None),("lado",op)):
                        if nome=="lado" and not(np.isfinite(op) and s*(op-en)>=1.5*s*(en-st)): continue
                        z=trade(A,s,t1,en,st,al)
                        if z: T.append((k,n,s,nome,z[0],z[1],(lo>=st-1e-9 if s>0 else hi<=st+1e-9),abs(en-st)/en*1e4))
        pd_=(f2(A)[:,2].max(),f2(A)[:,3].min()) if (f2:=lambda A:A[(A[:,0]>=M(9,30))&(A[:,0]<M(16))]) and len(f2(A))>100 else pd_
    H=pd.DataFrame(H); T=pd.DataFrame(T,columns="d j s alvo ent r dia risco".split()); LA=pd.DataFrame(LA)
    print("setups",len(T),round(time.time()-t0),"s",flush=True)
    for ini in("2011","2018-10"):
        h=H[H.d>=ini]; print("\n== extremos do dia desde",ini,len(h))
        for n,a,b in(("Asia 20-00",M(20),M(24)),("Londres 02-05",M(2),M(5)),("05-08",M(5),M(8)),("08-09:30",M(8),M(9,30)),("09:30-11",M(9,30),M(11)),("09:30-10:30",M(9,30),M(10,30)),("11-13:30",M(11),M(13,30)),("13:30-15",M(13,30),M(15)),("15-16",M(15),M(16)),("13:30-16",M(13,30),M(16)),("16-17",M(16),M(17)),("18-20",0,M(20))):
            u=(h.hi>=a)&(h.hi<b); v=(h.lo>=a)&(h.lo<b); p=(b-a)/1380; print(f"{n:14} um dos dois {100*(u|v).mean():5.1f}  high {100*u.mean():5.1f} low {100*v.mean():5.1f}  acaso {100*(1-(1-p)**2):5.1f}")
        q=LA[LA.d>=ini]; um=q[q.sh!=q.sl]; print("Londres varre a Asia: um lado",round(100*len(um)/len(q),1),"dois",round(100*(q.sh&q.sl).mean(),1),"nenhum",round(100*(~q.sh&~q.sl).mean(),1)); print(" varreu so um: extremo de Londres foi o do dia",round(100*np.where(um.sh,um.dh,um.dl).mean(),1))
        print("09:30-11 passa o high/low da noite: um",round(100*(q.onh!=q.onl).mean(),1),"dois",round(100*(q.onh&q.onl).mean(),1),"nenhum",round(100*(~q.onh&~q.onl).mean(),1)); u=q[q.onh!=q.onl]; print(" passou so um e esse extremo ficou o do dia",round(100*np.where(u.onh,u.dh9,u.dl9).mean(),1)); print("09:30-11 passa o high ou low de Londres",round(100*(q.lh|q.ll).mean(),1))
    print("\n== setup por janela (entrada na zona, stop atras da varridela)")
    T["m"]=np.where(T.d<"2019","2011-18","2019-26")
    for alvo in("2R","lado"):
        for n in J:
            x=T[(T.j==n)&(T.alvo==alvo)]; e=x[x.ent=="sim"]; l=f"{alvo:5}{n:18} setups {len(x):5} entrou {100*len(e)/max(1,len(x)):4.0f}%  ganha {100*(e.r>0).mean():4.1f}%  R {e.r.mean():+.3f} ep {e.r.std()/max(1,len(e))**.5:.3f} risco {np.median(e.risco):.1f}pb  extremo ficou o do dia {100*x.dia.mean():4.1f}%"
            print(l," | "," ".join(f"{m} n{len(g)} {g.r.mean():+.3f}" for m,g in e.groupby("m")))
    w=pd.DataFrame(W,columns="d h l th tl".split()); w=w[w.d>="2011"]; w["s"]=w.d-pd.to_timedelta(w.d.dt.weekday,unit="D"); g=w.groupby("s"); ok=g.d.transform("size")==5; w=w[ok]; g=w.groupby("s"); a=w.loc[g.h.idxmax()].d.dt.weekday.value_counts(normalize=True).sort_index(); b=w.loc[g.l.idxmin()].d.dt.weekday.value_counts(normalize=True).sort_index()
    print("\nsemanas",g.ngroups,"high por dia",(100*a).round(1).to_dict(),"low",(100*b).round(1).to_dict()); print(round(time.time()-t0),"s")
