"""Fecho: 'arranca sem tirar nada', teste em minutos soltos, e os dias dos prints com o NQ verdadeiro. Níveis como ele os marca: 20 minutos para trás, 10 para a frente."""
import base
from base import *
import json,time,warnings; warnings.simplefilter("ignore"); t0=time.time()
from sklearn.linear_model import LogisticRegression as LR
from sklearn.metrics import roc_auc_score as auc
from multiprocessing import Pool
W=json.load(open("niv/pesos.json")); FI={0:M(11),1:M(16)}; TB={int(k):{c:np.array(v,float) for c,v in t.items()} for k,t in W["tab"].items()}
def tabs(se,T):
    t=TB[se]; f=min(1.,max(FI[se]-T,0)/15)**.5; return [np.interp(T,t["T"],t[c])*(f if c=="s" else 1) for c in("s","r60","r15","on")]
def feat(se,T,d,r60,r15,on):
    s,a,b,c=tabs(se,T); z=d/max(s,1e-6); lz=np.log(z+.05); x=np.log(r60/a+.05); y=np.log(r15/b+.05); u=(FI[se]-T)/150; return np.array([lz,z,min(z,4)**2,x,y,np.log(on/c),u,u*lz,u*min(z,4),se,u*se,x*lz,y*lz])
sg=lambda v:1/(1+np.exp(-v))
def vec(X):
    """versão rápida para muitas linhas"""
    F=np.zeros((len(X),13)); S=X.ses.values; T=X["T"].values.astype(float)
    for se in(0,1):
        g=S==se; t=TB[se]; f=np.sqrt(np.minimum(1,np.maximum(FI[se]-T[g],0)/15)); s=np.interp(T[g],t["T"],t["s"])*f; z=X.d.values[g]/np.maximum(s,1e-6); lz=np.log(z+.05); x=np.log(X.rv60.values[g]/np.interp(T[g],t["T"],t["r60"])+.05); y=np.log(X.rv15.values[g]/np.interp(T[g],t["T"],t["r15"])+.05); u=(FI[se]-T[g])/150; m=np.minimum(z,4); F[g]=np.column_stack([lz,z,m**2,x,y,np.log(X.on.values[g]/np.interp(T[g],t["T"],t["on"])),u,u*lz,u*m,np.full(g.sum(),se),u*se,x*lz,y*lz])
    return F
def cal(p,y,q=np.arange(0,1.01,.1)):
    p=pd.Series(np.asarray(p,float)); y=pd.Series(np.asarray(y,float)); z=pd.cut(p,q); w=p.groupby(z).size(); a,b=p.groupby(z).mean(),y.groupby(z).mean(); return f"erro {100*np.nansum(w/len(p)*abs(a-b)):.2f} | "+" ".join(f"{100*i:.0f}→{100*j:.0f}({n})" for i,j,n in zip(a,b,w) if n)
if __name__=="__main__":
    X=pd.read_pickle("cache/niv2.pkl"); X=X[X.forca>=20].reset_index(drop=True); X["ano"]=pd.DatetimeIndex(X.dia).year; F=vec(X); C=["lz","z","z2","r60","r15","on","u","ulz","uz","pm","upm","r60lz","r15lz"]; assert W["tk"]["c"]==C
    # pesos finais só com os níveis de 20/10: 'tk' e 'volta' com as mesmas 13 contas; fora da amostra: treino <2021, teste 2021-26
    OUT=dict(tab=W["tab"]); R={}
    for alvo in("tk","volta"):
        q=np.ones(len(X),bool) if alvo=="tk" else (X.dirp==-X.lado).values; y=X["tk" if alvo=="tk" else "pre"].values
        for nome,tr in(("teste",q&(X.ano<2021).values),("final",q)):
            mu,sd=F[tr].mean(0),F[tr].std(0)+1e-9; m=LR(C=1,max_iter=300).fit((F[tr]-mu)/sd,y[tr]); w=m.coef_[0]/sd; b=m.intercept_[0]-(mu*w).sum()
            if nome=="teste":
                te=q&(X.ano>=2021).values; p=sg(F[te]@w+b); print(alvo,"2021-26 fora da amostra: AUC",round(auc(y[te],p),3),cal(p,y[te])); R[alvo]=(w,b)
                for se,hs in((0,(M(8,30),M(9),M(9,30),M(10))),(1,(M(13,30),M(14,30)))):
                    for h in hs: g=te&(X.ses==se).values&(X["T"]==h).values; pp=sg(F[g]@w+b); print("    ",hh(h),"AUC",round(auc(y[g],pp),3),cal(pp,y[g],np.arange(0,1.01,.2)))
            else: OUT[alvo]=dict(w=[round(float(a),5) for a in w],b=round(float(b),5))
    # arranca sem tirar nada: só precisa da probabilidade do high e do low mais perto
    lt=F@R["tk"][0]+R["tk"][1]; X["lt"]=lt; X["ltf"]=F@np.array(OUT["tk"]["w"])+OUT["tk"]["b"]
    def dia(c):
        a=X[X.lado>0].groupby(["dia","ses","T"])[c].max(); b=X[X.lado<0].groupby(["dia","ses","T"])[c].max(); g=X.groupby(["dia","ses","T"]); q=pd.DataFrame(dict(a=a,b=b)); q["y"]=(g.pre.max()==0).astype(int); q["dirp"]=g.dirp.first(); q["ano"]=g.ano.first(); q=q[q.dirp!=0].reset_index(); q["a"]=q.a.fillna(-5).clip(-5,5); q["b"]=q.b.fillna(-5).clip(-5,5); q["u"]=(q.ses.map(FI)-q["T"])/150; return q
    H=lambda q:np.column_stack([np.maximum(q.a,q.b),np.minimum(q.a,q.b),q.u,q.ses,q.u*q.ses,np.log(sg(-q.a)*sg(-q.b)+1e-4)]); q=dia("lt"); tr=q.ano<2021; te=~tr; m=LR(C=1,max_iter=500).fit(H(q[tr]),q.y[tr]); p=m.predict_proba(H(q[te]))[:,1]; print("\nARRANCA SEM TIRAR NADA 2021-26: AUC",round(auc(q.y[te],p),3),cal(p,q.y[te]))
    for se,hs in((0,(M(8,30),M(9),M(9,30),M(9,45))),(1,(M(13,30),M(14,30)))):
        for h in hs: g=(q.ses[te]==se).values&(q["T"][te]==h).values; print("    ",hh(h),"acontece",round(100*q.y[te][g].mean(),1),"AUC",round(auc(q.y[te][g],p[g]),3),cal(p[g],q.y[te][g],np.arange(0,1.01,.2)))
    q=dia("ltf"); m=LR(C=1,max_iter=500).fit(H(q),q.y); OUT["nada"]=dict(w=[round(float(a),5) for a in m.coef_[0]],b=round(float(m.intercept_[0]),5)); json.dump(OUT,open("niv/final.json","w"),separators=(",",":")); print(round(time.time()-t0),"s",flush=True)
    # minutos soltos, fora da grelha de 5 em 5
    from estudo import D,V,Va,G
    G=[k for k in G if k.year>=2021]; SO={"am":[M(8,33),M(9,22),M(9,31),M(9,32),M(9,33),M(9,37),M(10,8),M(10,48),M(10,53),M(10,57)],"pm":[M(13,47),M(14,3),M(15,48),M(15,54)]}
    for k in SO: base.SES[k]=(*base.SES[k][:3],SO[k])
    Z=pd.DataFrame([r for k in G for r in linhas(D[k],V[k],Va[k],0)],columns=CO); Z=Z[Z.forca>=20]; p=sg(vec(Z)@R["tk"][0]+R["tk"][1]); print("\nminutos soltos 2021-26: AUC",round(auc(Z.tk,p),3),cal(p,Z.tk))
    for t,g in pd.Series(p,index=Z.index).groupby(Z["T"]): print("    ",hh(t),"dito",round(100*g.mean(),1),"real",round(100*Z.tk[g.index].mean(),1),"n",len(g))
    print(round(time.time()-t0),"s",flush=True)
    # dias dos prints, NQ verdadeiro
    from data import days
    y5=days(pd.read_pickle("cache/nq5m.pkl")); y1=days(pd.read_pickle("cache/nq1m.pkl")); R5={k:a[:,2].max()-a[:,3].min() for k,a in y5.items() if len(a)>200}; KK=sorted(R5); wt,wv,wn=OUT["tk"],OUT["volta"],OUT["nada"]
    for dd,se,TT in(("2026-12-29","am",[M(9),M(9,15),M(9,25),M(9,30)]),("2026-12-30","am",[M(9),M(9,15),M(9,20),M(9,30)]),("2026-12-24","am",[M(8,30),M(9,15),M(9,30)]),("2026-12-28","pm",[M(14,30),M(15),M(15,45)]),("2026-12-23","pm",[M(14,30),M(15),M(15,45)])):
        k=pd.Timestamp(dd); A=y1.get(k)
        if A is None: print(dd,"sem dados"); continue
        pv=[R5[q] for q in KK if q<k][-10:]; v=np.mean(pv); si=0 if se=="am" else 1; w0,w1,f0,_=SES[se]; base.SES={se:(w0,w1,f0,TT)}; N=[x for x in niveis(A) if x[0]>=f0 and x[4]>=20]; m=A[:,0]; dc=np.r_[0,np.diff(A[:,4])]; q2=np.cumsum(dc**2); print(f"\n{dd} {se} range médio dos 10 dias antes {v:.1f} ({len(pv)} dias) minutos do dia {len(A)}, primeiro {hh(m[0])}")
        for T in TT:
            i=np.searchsorted(m,T); P=A[i-1,4]; jj=lambda z:max(np.searchsorted(m,T-z)-1,0); r60=np.sqrt(q2[i-1]-q2[jj(60)])/v; r15=np.sqrt(q2[i-1]-q2[jj(15)])/v; on=(A[:i,2].max()-A[:i,3].min())/v; L=[]; best={1:-5,-1:-5}
            for t,s,pr,qq,f,ti in sorted(N,key=lambda x:-x[2]):
                if t+base.R<T and qq>=T and s*(pr-P)>=0: ff=feat(si,T,s*(pr-P)/v,r60,r15,on); a=ff@np.array(wt["w"])+wt["b"]; best[s]=max(best[s],a); L.append(f"{'high' if s>0 else 'low'} {hh(t)} {pr:.2f}: {100*sg(a):.0f}% (antes, se o main move for ao contrário {100*sg(ff@np.array(wv['w'])+wv['b']):.0f}%) {'tirado '+hh(qq) if qq<w1 else 'ficou'}")
            a,b=[np.clip(best[s],-5,5) for s in(1,-1)]; u=(FI[si]-T)/150; h=np.array([max(a,b),min(a,b),u,si,u*si,np.log(sg(-a)*sg(-b)+1e-4)]); print(f"  às {hh(T)} preço {P:.2f} | sem tirar nada {100*sg(h@np.array(wn['w'])+wn['b']):.0f}%"); [print("      ",l) for l in L]
    print(round(time.time()-t0),"s")
