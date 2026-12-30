"""Última afinação: separa antes e depois da abertura das 9:30. Compara com a versão anterior nos anos que não viu (2021-26) e guarda os pesos."""
from base import *
import fecho; from fecho import vec,FI,cal,sg,W
import json,time,warnings; warnings.simplefilter("ignore"); t0=time.time()
from sklearn.linear_model import LogisticRegression as LR
from sklearn.metrics import roc_auc_score as auc
X=pd.read_pickle("cache/niv2.pkl"); X=X[X.forca>=20].reset_index(drop=True); ano=pd.DatetimeIndex(X.dia).year.values; F=vec(X); S=X.ses.values; T=X["T"].values
ab=np.where(S==0,np.clip((M(9,35)-T)/5,0,1),0.); F2=np.column_stack([F,ab,ab*F[:,0],ab*np.minimum(F[:,1],4),ab*F[:,6]]); OUT=dict(tab=W["tab"]); tr0,te0=ano<2021,ano>=2021; L=lambda y,p:-np.mean(np.where(y>0,np.log(np.clip(p,1e-5,1)),np.log(np.clip(1-p,1e-5,1))))
def fit(A,y): mu,sd=A.mean(0),A.std(0)+1e-9; m=LR(C=1,max_iter=300).fit((A-mu)/sd,y); w=m.coef_[0]/sd; return w,float(m.intercept_[0]-(mu*w).sum())
HS=((0,(M(8,30),M(9),M(9,15),M(9,25),M(9,30),M(9,45),M(10),M(10,30))),(1,(M(13,30),M(14),M(14,30),M(15)))); lt={}
for alvo in("tk","volta"):
    q=np.ones(len(X),bool) if alvo=="tk" else (X.dirp==-X.lado).values; y=X["tk" if alvo=="tk" else "pre"].values.astype(int); g=q&te0
    for n,A in(("antes",F),("agora",F2)):
        w,b=fit(A[q&tr0],y[q&tr0]); p=sg(A[g]@w+b); print(f"\n{alvo} {n}: AUC {auc(y[g],p):.4f} logloss {L(y[g],p):.5f} {cal(p,y[g])}"); lt[alvo,n]=A@w+b
        for se,hs in HS:
            for h in hs: k=(S[g]==se)&(T[g]==h); print("    ",hh(h),"dito",round(100*p[k].mean(),1),"real",round(100*y[g][k].mean(),1),"AUC",round(auc(y[g][k],p[k]),3),"logloss",round(L(y[g][k],p[k]),4),cal(p[k],y[g][k],np.arange(0,1.01,.2)))
    w,b=fit(F2[q],y[q]); OUT[alvo]=dict(w=[round(float(a),5) for a in w],b=round(b,5)); lt[alvo,"fim"]=F2@w+b
def dia(c):
    Z=X.assign(l=lt["tk",c]); g=Z.groupby(["dia","ses","T"]); a=Z[Z.lado>0].groupby(["dia","ses","T"]).l.max(); b=Z[Z.lado<0].groupby(["dia","ses","T"]).l.max(); q=pd.DataFrame(dict(a=a,b=b)); q["y"]=(g.pre.max()==0).astype(int); q["dirp"]=g.dirp.first(); q=q[q.dirp!=0].reset_index(); q["a"]=q.a.fillna(-5).clip(-5,5); q["b"]=q.b.fillna(-5).clip(-5,5); q["u"]=(q.ses.map(FI)-q["T"])/150; return q
def H(q,n):
    m1,m2=np.maximum(q.a,q.b),np.minimum(q.a,q.b); B=[m1,m2,q.u,q.ses,q.u*q.ses,np.log(sg(-q.a)*sg(-q.b)+1e-4)]; e=np.where(q.ses==0,np.clip((M(9,35)-q["T"])/5,0,1),0.); return np.column_stack(B+([e,e*q.u,e*m1] if n!="antes" else [])+([ab3(q),ab3(q)*m1] if n in("agora3","fim3") else []))
ab3=lambda q:np.where(q.ses==0,np.clip((M(9,35)-q["T"])/5,0,1)*np.clip((q["T"]-M(9,15))/15,0,1),0.)
for n in("agora","agora3"):
    q=dia("agora"); te=pd.DatetimeIndex(q.dia).year.values>=2021; A=H(q,n); w,b=fit(A[~te],q.y.values[~te]); p=sg(A[te]@w+b); y=q.y.values[te]; print(f"\nsem tirar nada {n}: AUC {auc(y,p):.4f} logloss {L(y,p):.5f} {cal(p,y)}")
    for se,hs in HS:
        for h in hs: k=(q.ses.values[te]==se)&(q["T"].values[te]==h); print("    ",hh(h),"dito",round(100*p[k].mean(),1),"real",round(100*y[k].mean(),1),"n",k.sum(),"AUC",round(auc(y[k],p[k]),3),cal(p[k],y[k],np.arange(0,1.01,.2)))
q=dia("fim"); w,b=fit(H(q,"fim3"),q.y.values); OUT["nada"]=dict(w=[round(float(a),5) for a in w],b=round(b,5)); json.dump(OUT,open("niv/final2.json","w"),separators=(",",":"))
# um caso resolvido à mão para comparar com o Pine
i=np.random.default_rng(1).choice(len(X),12,replace=False); print("\nCASOS",json.dumps([[int(S[k]),int(T[k]),*(round(float(X[c].values[k]),6) for c in("d","rv60","rv15","on")),round(float(sg(lt["tk","fim"][k])),5),round(float(sg(lt["volta","fim"][k])),5)] for k in i])); print(round(time.time()-t0),"s")
