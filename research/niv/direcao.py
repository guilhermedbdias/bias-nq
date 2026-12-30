"""1) o main move arranca sem tirar nada? 2) dá para saber para que lado? 3) depois de tirado, vira ou continua?"""
from base import *
import time,warnings; warnings.simplefilter("ignore"); t0=time.time()
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier as GB
from sklearn.metrics import roc_auc_score as auc
X=pd.read_pickle("cache/niv.pkl"); X["ano"]=pd.DatetimeIndex(X.dia).year; X=X[(X.ses==0)&(X.t>=M(5))|(X.ses==1)&(X.t>=M(9,30))]; BL=[(2014,2016),(2017,2019),(2020,2022),(2023,2024),(2025,2026)]
for se,TT in((0,[M(8,30),M(9),M(9,15),M(9,30)]),(1,[M(13,30),M(13,45),M(14)])):
    for T in TT:
        Y=X[(X.ses==se)&(X["T"]==T)]; g=Y.groupby("dia"); d=g.first()[["ano","dirp","tp","rv15","rv60","on","pos5","mov830","mov30","mov5","dow","V","Va"]]; d["alto"]=Y[Y.lado>0].groupby("dia").d.min().reindex(d.index); d["baixo"]=Y[Y.lado<0].groupby("dia").d.min().reindex(d.index)
        d["qa"]=Y[(Y.lado>0)&(Y.pre==1)].groupby("dia").size().reindex(d.index).fillna(0); d["qb"]=Y[(Y.lado<0)&(Y.pre==1)].groupby("dia").size().reindex(d.index).fillna(0); d=d[d.tp>=T]; n=len(d); nada=(d.qa+d.qb==0); so=lambda a:round(100*a.mean(),1)
        contra=np.where(d.dirp>0,d.qb>0,d.qa>0); print(f"\n{['AM','PM'][se]} {hh(T)}: dias em que o main move ainda não começou {n} | arranca sem tirar nada {so(nada)}% | tira do lado contrário antes de arrancar {so(contra)}% | tira os dois lados {so((d.qa>0)&(d.qb>0))}%")
        mi=d[["alto","baixo"]].min(axis=1); print("   sem tirar nada, por distância ao nível mais perto (fração do range diário):",{str(k):(so(nada[v]),len(v)) for k,v in d.groupby(pd.cut(mi,[-1,.02,.05,.1,.2,3])).groups.items()},"por ano",{a:so(nada[(d.ano>=a)&(d.ano<=b)]) for a,b in BL})
        F=d[["rv15","rv60","on","pos5","mov830","mov30","mov5"]].copy(); F["alto"]=d.alto.fillna(1); F["baixo"]=d.baixo.fillna(1); F["dif"]=F.baixo-F.alto; F["va"]=d.Va/d.V
        for q in range(5): F[f"w{q}"]=(d.dow==q).astype(int)
        for nome,y in(("lado do main move",(d.dirp>0).astype(int)),("arranca sem tirar nada",nada.astype(int))):
            L,Z,W=[],[],[]
            for a,b in BL:
                tr=d.ano<a; te=(d.ano>=a)&(d.ano<=b); mu,sd=F[tr].mean(),F[tr].std()+1e-9; L.append(LogisticRegression(C=.3,max_iter=500).fit((F[tr]-mu)/sd,y[tr]).predict_proba((F[te]-mu)/sd)[:,1]); Z.append(GB(max_iter=80,learning_rate=.04,max_leaf_nodes=6,min_samples_leaf=60).fit(F[tr],y[tr]).predict_proba(F[te])[:,1]); W.append(y[te].values)
            w=np.concatenate(W); l=np.concatenate(L); z=np.concatenate(Z); print(f"   {nome}: AUC fora da amostra {auc(w,l):.3f} (árvores {auc(w,z):.3f}), por bloco {[round(auc(a,b),3) for a,b in zip(W,L)]}, acerta {100*np.mean((l>.5)==w):.1f}% contra {100*max(w.mean(),1-w.mean()):.1f}% a dizer sempre o mesmo; com certeza acima de 60%: {100*np.mean(((l>.5)==w)[abs(l-.5)>.1]) if (abs(l-.5)>.1).any() else 0:.1f}% em {int((abs(l-.5)>.1).sum())} dias")
print(round(time.time()-t0),"s",flush=True)
from estudo import D,V,G
ev=[]
for k in G:
    A=D[k]; m,H,L,C=A[:,0],A[:,2],A[:,3],A[:,4]
    for se,(w0,w1,f0,_) in SES.items():
        for t,s,p,q,f,ti in niveis(A):
            if not(f0<=t and t+R<q and w0<=q<w1): continue
            i=np.searchsorted(m,q); Hs,Ls=(H[i+1:],L[i+1:]) if s>0 else (-L[i+1:],-H[i+1:]); pp=s*p; e=np.searchsorted(m,M(16))-i-1; Hs,Ls=Hs[:e],Ls[:e]; o=[k,se,s,q,f,ti]
            for z in(.05,.1,.2):
                a=np.flatnonzero(Hs>=pp+z*V[k]); b=np.flatnonzero(Ls<=pp-z*V[k]); x=a[0] if len(a) else 9999; y=b[0] if len(b) else 9999; o.append(np.nan if x==y else float(y<x))
            ev.append(o)
E=pd.DataFrame(ev,columns=["d","se","s","q","f","ti","v05","v10","v20"]); E["ano"]=pd.DatetimeIndex(E.d).year
for se in(0,1):
    e=E[E.se==se]; print("\ndepois de tirado",["AM","PM"][se],len(e),"| vira antes de continuar 5%, 10% e 20% do range diário:",[round(100*e[c].mean(),1) for c in("v05","v10","v20")],"por hora",{hh(a):(round(100*g.v10.mean(),1),len(g)) for a,g in e.groupby(e.q//30*30)},"| força",{str(a):round(100*g.v10.mean(),1) for a,g in e.groupby(pd.cut(e.f,[0,20,60,200,2000]))},"| por ano",{a:round(100*e.v10[(e.ano>=a)&(e.ano<=b)].mean(),1) for a,b in BL})
print(round(time.time()-t0),"s")
