from base import *
import sys; from sklearn.metrics import roc_auc_score
X_=['v9','v3','ret','fomc','fomc1','nfp']; Q=np.linspace(0,1,101); C=B+X_; M={}; out=[]
lg=lambda p:np.log(np.clip(p,.004,.996)/(1-np.clip(p,.004,.996))); sg=lambda x:1/(1+np.exp(-x)); ll=lambda y,p:-(y*np.log(np.clip(p,1e-4,1-1e-4))+(1-y)*np.log(1-np.clip(p,1e-4,1-1e-4)))
for t,x in g.groupby('t'):
    y=x.y.values; Y=x.yr.values; o=x.copy()
    for nm,cols in(('velho',B),('novo',C)):
        X=x[cols].values; rh=np.full(len(x),np.nan); th=np.full((len(x),2),np.nan); q5=np.full((len(x),5),np.nan); pg=np.full(len(x),np.nan); pp=pg.copy()
        def fit(tr):
            m=LinearRegression().fit(X[tr],y[tr]); r=np.exp(m.predict(X))*x.p.values; return m,r,np.quantile(((x.hr-x.p).values/r)[tr],Q),np.quantile(((x.p-x.lr).values/r)[tr],Q),np.quantile((y-np.log(r/x.p.values))[tr],Q)
        for a in range(2016,2027):
            tr,te=Y<a,Y==a
            if not te.any(): continue
            m,r,qu,qd,qe=fit(tr); rh[te]=r[te]
            for j,(k,s,q) in enumerate((('ph',1,qu),('pl',-1,qd))):
                z=s*(x[k]-x.p).values/r; v=1-np.interp(z,q,Q); v[z<=0]=np.nan; th[te,j]=v[te]
            q5[te]=np.exp(np.quantile(qe,[.1,.25,.5,.75,.9]))*r[te][:,None]; pg[te]=(1-np.interp(np.log(1.3*x.R.values/r),qe,Q))[te]; pp[te]=np.interp(np.log(.7*x.R.values/r),qe,Q)[te]
        o['rh_'+nm]=rh; o['th_'+nm],o['tl_'+nm]=th[:,0],th[:,1]; o['pg_'+nm],o['pp_'+nm]=pg,pp
        for i,n in enumerate(('q10','q25','q50','q75','q90')): o[n+'_'+nm]=q5[:,i]
        m,r,qu,qd,qe=fit(np.ones(len(x),bool))
        if nm=='novo': M[int(t)]=dict(b0=float(m.intercept_),b=[round(float(v),4) for v in m.coef_[:8]],e=[round(float(v),4) for v in m.coef_[8:]],qu=np.round(qu,3).tolist(),qd=np.round(qd,3).tolist(),qr=np.round(np.exp(np.quantile(qe,[.1,.25,.5,.75,.9])),3).tolist(),qe=np.round(np.exp(qe),3).tolist()); o['rhf']=r
    out.append(o)
o=pd.concat(out); v=o[o.rh_novo.notna()]; o.to_pickle('o.pkl')
a=v.hr-v.lr
for t in(480,840,925,960,1050,1110,1200,1260):
    x=v[v.t==t]; z=x.hr-x.lr; s=f'{(18+t//60)%24:02d}:{t%60:02d}'
    for nm in('velho','novo'):
        T=pd.concat([x['th_'+nm],x['tl_'+nm]]); H=pd.concat([(x.hr>=x.ph)*1.,(x.lr<=x.pl)*1.]); m=T.notna(); P=np.log(x['rh_'+nm]/x.p); fd=x[x.fomc==1]; zf=fd.hr-fd.lr
        s+=f' | {nm} R2 {r2(x.y,P):.3f} toque ll {ll(H[m],T[m]).mean():.4f} dentro 10-90 {((z>=x["q10_"+nm])&(z<=x["q90_"+nm])).mean()*100:.0f}% Fed: dentro {((zf>=fd["q10_"+nm])&(zf<=fd["q90_"+nm])).mean()*100:.0f}% real/previsto {(zf/fd["q50_"+nm]).median():.2f}'
    print(s)
x=v[v.t==925]; k=(x.hr-x.lr)/x.R
for nm in('velho','novo'):
    for c,h in(('pg_',k>1.3),('pp_',k<.7)):
        p=x[c+nm]; b=pd.cut(p,[0,.1,.2,.3,.4,.6,1]); print(nm,c,'AUC %.3f'%roc_auc_score(h,p),' '.join(f'{a*100:.0f}->{q*100:.0f}(n{n})' for a,q,n in zip(p.groupby(b).mean(),h.groupby(b).mean(),p.groupby(b).size())))
json.dump(M,open('grid_novo.json','w'))
json.dump({c:round(float(E.loc['2011-09-01':,c].mean()),4) for c in X_},open('medias.json','w'))
