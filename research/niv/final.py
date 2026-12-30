"""Modelo final, simples o suficiente para o TradingView. Treina no passado, mede nos anos seguintes, e guarda os pesos."""
from base import *
import time,json,warnings; warnings.simplefilter("ignore"); t0=time.time()
from sklearn.linear_model import LogisticRegression as LR
from sklearn.ensemble import HistGradientBoostingClassifier as GB
from sklearn.metrics import roc_auc_score as auc
from joblib import Parallel,delayed
X=pd.read_pickle("cache/niv2.pkl"); X["ano"]=pd.DatetimeIndex(X.dia).year.astype("int16"); X=X.reset_index(drop=True); FI={0:M(11),1:M(16)}
BL=[(2014,2016),(2017,2019),(2020,2022),(2023,2024),(2025,2026)]; cl=lambda p:np.clip(p,1e-4,1-1e-4); ll=lambda y,p:-np.mean(y*np.log(p)+(1-y)*np.log(1-p))
def tab(tr):
    """por sessão e hora (de 5 em 5 minutos): distância em que metade é tirada e valores normais da volatilidade"""
    O={}
    for (se,T),g in tr.groupby(["ses","T"]):
        y=g.tk.values.astype(float); d=g.d.values; lo,hi=.01,1.
        a=LR(C=100,max_iter=200).fit(np.column_stack([np.log(d+.01),d]),y); q=np.linspace(.005,1,400); p=a.predict_proba(np.column_stack([np.log(q+.01),q]))[:,1]; u=np.flatnonzero(p<.5); u1=g.drop_duplicates("dia"); O[(se,T)]=(q[u[0]] if len(u) else 1.,u1.rv60.median(),u1.rv15.median(),u1.on.median())
    K=pd.DataFrame(O,index=["s","r60","r15","on"]).T
    for se in(0,1): # alisa só o que é ruído, sem passar por cima da abertura
        a=K.loc[se]; ab=M(9,30) if se==0 else 0
        for q in(a.index<=ab,a.index>ab):
            if q.sum()>3: K.loc[[(se,z) for z in a.index[q]],"s"]=a.s[q].rolling(3,center=True,min_periods=1).mean().values
    return K
def feats(K,Z):
    k=K.reindex(pd.MultiIndex.from_arrays([Z.ses,Z["T"]])); F=pd.DataFrame(index=Z.index); z=Z.d.values/k.s.values; F["lz"]=np.log(z+.05); F["z"]=z; F["z2"]=np.minimum(z,4)**2; F["r60"]=np.log(Z.rv60.values/k.r60.values+.05); F["r15"]=np.log(Z.rv15.values/k.r15.values+.05); F["on"]=np.log(Z.on.values/k.on.values)
    u=(Z.ses.map(FI)-Z["T"])/150; F["u"]=u; F["ulz"]=u*F.lz; F["uz"]=u*np.minimum(z,4); F["r60lz"]=F.r60*F.lz; F["r15lz"]=F.r15*F.lz; s=Z.lado; F["pos"]=s*(Z.pos5-.5); F["m30"]=s*Z.mov30; F["m5"]=s*Z.mov5; F["reac"]=np.log(Z.reac+.02); F["idade"]=np.log((Z["T"]-Z.t)/60+.2); F["pm"]=Z.ses; F["upm"]=u*Z.ses; F["lado"]=s; F["prot"]=(Z.tirou>0).astype(int); F["eq"]=np.minimum(Z["eq"],3); F["antes"]=np.minimum(Z.n_antes,5); F["op"]=np.log(Z.d_op.fillna(1.5)+.02); F["forca"]=np.log(Z.forca); return F
B0=["lz","z","z2"]; V0=B0+["r60","r15","on"]; G={"distância":B0,"simples":V0,"simples+hora":V0+["u","ulz","uz","pm","upm"],"simples+hora+cruz":V0+["u","ulz","uz","pm","upm","r60lz","r15lz"],"+movimento":V0+["u","ulz","uz","pm","upm","r60lz","r15lz","pos","m30","m5"]}
TD=G["+movimento"]+["reac","idade","lado","prot","eq","antes","op","forca"]; G["tudo"]=TD
ALVO={"tk":("tirado até ao fim da janela",lambda X:np.ones(len(X),bool)),"pre":("tirado antes do main move",lambda X:X.dirp!=0),"volta":("tirado antes, quando o main move foi para o lado contrário",lambda X:X.dirp==-X.lado)}
def ajusta(F,y,c):
    mu,sd=F[c].mean(),F[c].std()+1e-9; m=LR(C=1,max_iter=300).fit((F[c]-mu)/sd,y); return m.coef_[0]/sd.values,m.intercept_[0]-float((mu*m.coef_[0]/sd).sum())
pr=lambda F,c,w:cl(1/(1+np.exp(-(F[c].values@w[0]+w[1]))))
def bloco(a,b,alvo):
    q=ALVO[alvo][1](X); tr=X[q&(X.ano<a)]; te=X[q&(X.ano>=a)&(X.ano<=b)]; K=tab(X[X.ano<a]); Ft,Fe=feats(K,tr),feats(K,te); y=tr[alvo if alvo!="volta" else "pre"].values; O=dict(y=te[alvo if alvo!="volta" else "pre"].values,i=te.index.values)
    for n,c in G.items(): O[n]=pr(Fe,c,ajusta(Ft,y,c))
    O["árvores"]=cl(GB(max_iter=200,learning_rate=.06,max_leaf_nodes=15,min_samples_leaf=1500,l2_regularization=5).fit(Ft[TD],y).predict_proba(Fe[TD])[:,1]); return pd.DataFrame(O)
if __name__=="__main__":
    print("linhas",len(X),"dias",X.dia.nunique()); T1=[(a,b,z) for z in ALVO for a,b in BL]; P=Parallel(4)(delayed(bloco)(*x) for x in T1); print(round(time.time()-t0),"s",flush=True); OUT={}
    for k,(alvo,(nome,q)) in enumerate(ALVO.items()):
        R=pd.concat(P[5*k:5*k+5],ignore_index=True); Z=X.loc[R.i.values]; print(f"\n{nome.upper()} | n {len(R)} | acontece {100*R.y.mean():.1f}%"); d=Z.dia.values; u,ix=np.unique(d,return_inverse=True); nn=np.bincount(ix); rng=np.random.default_rng(0); per=lambda p:np.bincount(ix,-(R.y*np.log(p)+(1-R.y)*np.log(1-p)),len(u)); ref=per(R["simples+hora"]); base=R.y.mean(); BB=[rng.integers(0,len(u),len(u)) for _ in range(200)]
        for c in list(G)+["árvores"]:
            p=R[c]; dl=ref-per(p); bs=[dl[g].sum()/nn[g].sum() for g in BB]; z=pd.cut(p,np.arange(0,1.01,.1)); w=p.groupby(z).size()/len(p); print(f"  {c:18} AUC {auc(R.y,p):.4f} logloss {ll(R.y,p):.5f} | contra 'simples+hora' {1e4*np.mean(bs):+6.1f} ± {1e4*np.std(bs):.1f} | calibração {100*np.nansum(w*abs(R.y.groupby(z).mean()-p.groupby(z).mean())):.2f} | acerta {100*np.mean((p>.5)==R.y):.1f}% (sempre o mesmo {100*max(base,1-base):.1f}%)")
        esc={"tk":"simples+hora+cruz","pre":"+movimento","volta":"+movimento"}[alvo]; p=R[esc]; z=pd.cut(p,np.arange(0,1.01,.1)); print("  calibração",esc," ".join(f"{100*a:.0f}→{100*b:.0f}({n})" for a,b,n in zip(p.groupby(z).mean(),R.y.groupby(z).mean(),p.groupby(z).size())))
        print("  por bloco AUC",[round(auc(R.y[(Z.ano.values>=a)&(Z.ano.values<=b)],p[(Z.ano.values>=a)&(Z.ano.values<=b)]),3) for a,b in BL]," média dita/real por bloco",[(round(100*p[(Z.ano.values>=a)&(Z.ano.values<=b)].mean(),1),round(100*R.y[(Z.ano.values>=a)&(Z.ano.values<=b)].mean(),1)) for a,b in BL])
        for se in(0,1):
            g=Z.ses.values==se; h=Z["T"].values//30*30; print("  ",["AM","PM"][se],"dito/real por hora",{hh(a):(round(100*p[g&(h==a)].mean()),round(100*R.y[g&(h==a)].mean()),round(auc(R.y[g&(h==a)],p[g&(h==a)]),3)) for a in sorted(set(h[g]))},"| força<20",(round(100*p[g&(Z.forca.values<20)].mean(),1),round(100*R.y[g&(Z.forca.values<20)].mean(),1)),"protegido",(round(100*p[g&(Z.tirou.values>0)].mean(),1),round(100*R.y[g&(Z.tirou.values>0)].mean(),1)),"equal",(round(100*p[g&(Z["eq"].values>0)].mean(),1),round(100*R.y[g&(Z["eq"].values>0)].mean(),1)),"dias calmos/mexidos",[(round(100*p[g&v].mean(),1),round(100*R.y[g&v].mean(),1)) for v in(Z.on.values<Z.on.median(),Z.on.values>=Z.on.median())])
            z9=g&(Z["T"].values==(M(9,30) if se==0 else M(13,30))); z=pd.cut(p[z9],np.arange(0,1.01,.2)); print("     só às",["9:30","13:30"][se],"AUC",round(auc(R.y[z9],p[z9]),3)," ".join(f"{100*a:.0f}→{100*b:.0f}({n})" for a,b,n in zip(p[z9].groupby(z).mean(),R.y[z9].groupby(z).mean(),p[z9].groupby(z).size())))
        K=tab(X); xx=X[q(X)]; w=ajusta(feats(K,xx),xx[alvo if alvo!="volta" else "pre"].values,G[esc]); OUT[alvo]=dict(c=G[esc],w=[round(float(a),5) for a in w[0]],b=round(float(w[1]),5)); print("  pesos",OUT[alvo])
    OUT["tab"]={str(se):dict(T=[int(a) for a in K.loc[se].index],**{c:[round(float(v),4) for v in K.loc[se][c]] for c in K.columns}) for se in(0,1)}; json.dump(OUT,open("niv/pesos.json","w"),separators=(",",":")); print(round(time.time()-t0),"s")
