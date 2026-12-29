# amplitude da sessão de NY (09:30-16:00) prevista a cada hora antes da abertura
from base import *
from sklearn.metrics import roc_auc_score
X_=['v9','v3','ret','fomc','fomc1','nfp']; C=B+X_; Q=np.linspace(0,1,101)
D=pd.read_csv(R+'days.csv.gz',parse_dates=['d']).set_index('d'); g['rng']=g.d.map(D.h-D.l); V={}; L=[]
for t in [k for k in sorted(g.t.unique()) if k<=925]:
    x=g[g.t==t].copy(); y=np.log(x.rng/x.p).values; X=x[C].values; Y=x.yr.values; q=np.full((len(x),5),np.nan); pg=np.full(len(x),np.nan); pp=pg.copy()
    for a in range(2016,2027):
        tr,te=Y<a,Y==a; m=LinearRegression().fit(X[tr],y[tr]); P=m.predict(X); qe=np.quantile(y[tr]-P[tr],Q); r=np.exp(P)*x.p.values
        q[te]=np.exp(np.quantile(qe,[.1,.25,.5,.75,.9]))*r[te][:,None]; pg[te]=(1-np.interp(np.log(1.3*x.R.values/r),qe,Q))[te]; pp[te]=np.interp(np.log(.7*x.R.values/r),qe,Q)[te]
    x['pg'],x['pp'],x['md'],x['lo'],x['hi']=pg,pp,q[:,2],q[:,0],q[:,4]; L.append(x[x.pg.notna()]); m=LinearRegression().fit(X,y); qe=np.quantile(y-m.predict(X),Q)
    V[int(t)]=dict(b0=round(float(m.intercept_),5),b=[round(float(v),4) for v in m.coef_],qe=np.round(np.exp(qe),3).tolist())
v=pd.concat(L); v['k']=v.rng/v.R; v.to_pickle('dia.pkl')
for t in(480,720,840,900,925):
    x=v[v.t==t]
    if not len(x): continue
    big,cal=x.k>1.3,x.k<.7; mx=x.pg>=.35; pr=x.pp>=.35; no=~mx&~pr
    print(f'{(18+t//60)%24:02d}:{t%60:02d} R2 {r2(np.log(x.rng/x.p),np.log(x.md/x.p)):.3f} (so media20 {r2(np.log(x.rng/x.p),np.log(x.R*.94/x.p)):.3f}) dentro {((x.rng>=x.lo)&(x.rng<=x.hi)).mean()*100:.0f}% AUC grande {roc_auc_score(big,x.pg):.3f} parado {roc_auc_score(cal,x.pp):.3f}',
      f'| mexido n{mx.sum()} grande {big[mx].mean()*100:.0f}% parado {cal[mx].mean()*100:.0f}% | parado n{pr.sum()} grande {big[pr].mean()*100:.0f}% parado {cal[pr].mean()*100:.0f}% | normal n{no.sum()} {big[no].mean()*100:.0f}/{cal[no].mean()*100:.0f}','ambos',int((mx&pr).sum()))
x=v[v.t==925]; e=(np.log(x.rng)-np.log(x.md)).abs(); e2=(np.log(x.rng)-np.log(x.R*.94)).abs(); print('erro tipico: modelo %.0f%%, media de 20 dias %.0f%%'%((np.exp(e.median())-1)*100,(np.exp(e2.median())-1)*100),'| erro em pontos',round((x.rng-x.md).abs().median()/x.R.median(),3),round((x.rng-x.R*.94).abs().median()/x.R.median(),3))
json.dump(V,open('rth.json','w'))
