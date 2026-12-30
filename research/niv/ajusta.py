"""Probabilidade de um nível ser tirado: modelos treinados só com o passado e medidos nos anos seguintes."""
from base import *
import time,warnings; warnings.simplefilter("ignore"); t0=time.time()
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import HistGradientBoostingClassifier as GB
from sklearn.metrics import roc_auc_score as auc
from joblib import Parallel,delayed
X=pd.read_pickle("cache/niv.pkl"); X=X[((X.ses==0)&(X.t>=M(5))|(X.ses==1)&(X.t>=M(9,30)))&(X["T"]>=np.where(X.ses==0,M(8,30),0))].reset_index(drop=True); X["ano"]=pd.DatetimeIndex(X.dia).year
BL=[(2014,2016),(2017,2019),(2020,2022),(2023,2024),(2025,2026)]
ll=lambda y,p:-np.mean(y*np.log(p)+(1-y)*np.log(1-p)); cl=lambda p:np.clip(p,1e-4,1-1e-4)
def prep(tr,Z):
    """tabelas só com o treino: quanto falta andar a cada hora, e volatilidade normal de cada hora"""
    a=tr.groupby(["ses","T"]); s0=a.d.median()  # só para arranque
    e=tr[tr.d<1]; esc={}
    for k,g in e.groupby(["ses","T"]):
        o=np.argsort(g.d.values); d=g.d.values[o]; y=g.tk.values[o].astype(float); n=max(len(y)//25,50); b=[(d[i:i+n].mean(),y[i:i+n].mean()) for i in range(0,len(y)-n//2,n)]; b=np.array(b); u=np.flatnonzero(b[:,1]<.5); esc[k]=b[u[0],0] if len(u) else b[-1,0]
    r1=a.rv60.median(); r2=a.rv15.median(); on=a.on.median(); ix=pd.MultiIndex.from_arrays([Z.ses,Z["T"]])
    F=pd.DataFrame(index=Z.index); z=Z.d.values/pd.Series(esc).reindex(ix).values; F["lz"]=np.log(z+.05); F["z"]=z; F["z2"]=np.minimum(z,4)**2
    F["r60"]=np.log(Z.rv60.values/r1.reindex(ix).values+.05); F["r15"]=np.log(Z.rv15.values/r2.reindex(ix).values+.05); F["on"]=np.log(Z.on.values/on.reindex(ix).values); F["va"]=np.log(Z.Va/Z.V)
    s=Z.lado; F["m830"]=s*Z.mov830; F["m30"]=s*Z.mov30; F["m5"]=s*Z.mov5; F["pos"]=s*(Z.pos5-.5); F["lado"]=s
    F["idade"]=np.log((Z["T"]-Z.t)/60+.2); F["forca"]=np.log(Z.forca); F["tirou"]=np.minimum(Z.tirou,4); F["prot"]=(Z.tirou>0).astype(int); F["reac"]=np.log(Z.reac+.02); F["antes"]=np.minimum(Z.n_antes,5); F["prim"]=(Z.n_antes==0).astype(int)
    F["op"]=np.log(Z.d_op.fillna(1.5)+.02); F["eq"]=np.minimum(Z["eq"],3); F["ext5"]=Z.ext5; F["ext18"]=Z.ext18; F["pm"]=Z.ses
    for q in range(5): F[f"w{q}"]=(Z.dow==q).astype(int)
    return F
D1=["lz","z","z2"]; G={"distância":D1,"+volatilidade":D1+["r60","r15","on","va"],"+movimento":D1+["r60","r15","on","va","m830","m30","m5","pos","lado"],
 "+nível":D1+["r60","r15","on","va","idade","forca","tirou","prot","reac","antes","prim","op","eq","ext5","ext18"]}
TD=[c for c in dict.fromkeys(sum(G.values(),[]))]+["pm"]+[f"w{q}" for q in range(5)]; G["tudo"]=TD
def bloco(a,b,alvo,rec=0):
    tr=X[(X.ano<a)&(X.ano>=a-rec if rec else True)]; te=X[(X.ano>=a)&(X.ano<=b)]; Ft,Fe=prep(tr,tr),prep(tr,te); O=dict(y=te[alvo].values,i=te.index.values,base=te.groupby(["ses","T"])[alvo].transform("size").values*0+tr.groupby(["ses","T"])[alvo].mean().reindex(pd.MultiIndex.from_arrays([te.ses,te["T"]])).values); mu,sd=Ft.mean(),Ft.std()+1e-9
    for n,c in G.items(): O[n]=cl(LogisticRegression(C=1,max_iter=300).fit(((Ft-mu)/sd)[c],tr[alvo]).predict_proba(((Fe-mu)/sd)[c])[:,1])
    if not rec: O["árvores"]=cl(GB(max_iter=250,learning_rate=.05,max_leaf_nodes=15,min_samples_leaf=400,l2_regularization=5).fit(Ft[TD],tr[alvo]).predict_proba(Fe[TD])[:,1])
    return pd.DataFrame(O)
def mostra(R,tit):
    print("\n"+tit,"| n",len(R),"| acontece",round(100*R.y.mean(),1),"%"); d=X.dia.values[R.i]; u,ix=np.unique(d,return_inverse=True); rng=np.random.default_rng(0)
    b=ll(R.y,cl(R.base)); per=lambda p:np.bincount(ix,-(R.y*np.log(p)+(1-R.y)*np.log(1-p)),len(u)); ref=per(R["distância"]); nn=np.bincount(ix,minlength=len(u))
    for c in [c for c in R.columns if c not in("y","i")]:
        p=cl(R[c]); dl=ref-per(p); bs=[(lambda q:dl[q].sum()/nn[q].sum())(rng.integers(0,len(u),len(u))) for _ in range(300)]; q=pd.cut(p,np.arange(0,1.01,.1)); cal=R.y.groupby(q).mean(); m=p.groupby(q).mean(); w=p.groupby(q).size()/len(p)
        print(f"  {c:14} AUC {auc(R.y,p):.3f} Brier {np.mean((p-R.y)**2):.4f} logloss {ll(R.y,p):.4f} melhor que a base {100*(1-ll(R.y,p)/b):5.1f}% | ganho sobre a distância {1e4*np.mean(bs):+6.1f} ± {1e4*np.std(bs):.1f} | erro de calibração {100*np.nansum(w*abs(cal-m)):.1f} pontos | acerta {100*np.mean((p>.5)==R.y):.1f}%")
def corre(alvo):
    P=Parallel(4)([delayed(bloco)(a,b,alvo,r) for r in(0,3) for a,b in BL]); return pd.concat(P[:len(BL)],ignore_index=True),pd.concat(P[len(BL):],ignore_index=True)
if __name__=="__main__":
    print("linhas",len(X),"dias",X.dia.nunique())
    for alvo,nome in(("tk","SER TIRADO até ao fim da janela"),("pre","SER TIRADO ANTES DO MAIN MOVE")):
        R,Q=corre(alvo); mostra(R,nome+", treino com todos os anos anteriores"); mostra(Q,nome+", treino só com os 3 anos anteriores"); Z=X.loc[R.i.values]
        for c in("tudo","árvores"):
            for se in(0,1):
                g=(Z.ses.values==se); p=R[c][g]; q=pd.cut(p,np.arange(0,1.01,.1)); print("  calibração",c,["AM","PM"][se]," ".join(f"{100*a:.0f}→{100*b:.0f}({n})" for a,b,n in zip(p.groupby(q).mean(),R.y[g].groupby(q).mean(),p.groupby(q).size())))
        print("  por bloco, AUC tudo:",{a:round(auc(R.y[(Z.ano.values>=a)&(Z.ano.values<=b)],R["tudo"][(Z.ano.values>=a)&(Z.ano.values<=b)]),3) for a,b in BL}); print(round(time.time()-t0),"s",flush=True)
        F=prep(X,X); mu,sd=F.mean(),F.std()+1e-9; m=LogisticRegression(C=1,max_iter=400).fit(((F-mu)/sd)[TD],X[alvo]); print("  peso de cada coisa (por desvio-padrão):",", ".join(f"{a} {b:+.2f}" for a,b in sorted(zip(TD,m.coef_[0]),key=lambda x:-abs(x[1]))))
    print(round(time.time()-t0),"s")
