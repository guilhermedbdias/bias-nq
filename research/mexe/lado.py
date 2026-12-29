import warnings; warnings.filterwarnings('ignore')
import numpy as np,pandas as pd,json
lg=lambda p:np.log(np.clip(p,.004,.996)/(1-np.clip(p,.004,.996))); sg=lambda x:1/(1+np.exp(-x)); ll=lambda y,p:-(y*np.log(np.clip(p,1e-4,1-1e-4))+(1-y)*np.log(1-np.clip(p,1e-4,1-1e-4)))
g=pd.read_pickle('o.pkl').reset_index(drop=True); O=json.load(open('/home/user/bias-nq/model.json'))['grid']
Z=np.array([[O[str(t)]['b0'],*O[str(t)]['b']] for t in g.t]); g['rhv']=np.exp(Z[:,0]+(Z[:,1:]*g[['r20','r1_','r5_','vx','vn','sofar','mon','fri']].values).sum(1))*g.p
def par(rh):
    S=g.assign(rh=g[rh],u=g.hs-g.p,q=g.p-g.ls,f=g.f_on,k='S'); P=g.assign(rh=g[rh],u=g.ph-g.p,q=g.p-g.pl,f=g.f_pd,k='P'); A=pd.concat([S,P]); A=A[A.f.notna()&(A.u>.08*A.rh)&(A.q>.08*A.rh)].copy(); A['l']=lg(A.q/(A.u+A.q)); A['dz']=((A.q-A.u)/A.rh).clip(-4,4); return A
def fit(x,ti,n,lam=40):
    y,l,z=x.f.values,x.l.values,x.dz.values; b=np.r_[np.full(n,.6),np.full(n,1.4)]; D2=np.diff(np.eye(n),2,axis=0); o=np.zeros((n,n)); Pn=np.block([[D2.T@D2*lam,o],[o,D2.T@D2*lam]])
    for _ in range(30):
        p=sg(b[ti]*l+b[n+ti]*z); w=p*(1-p); r=y-p; G=np.r_[np.bincount(ti,r*l,n),np.bincount(ti,r*z,n)]-Pn@b; c=np.diag(np.bincount(ti,w*l*z,n)); H=np.block([[np.diag(np.bincount(ti,w*l*l,n)),c],[c,np.diag(np.bincount(ti,w*z*z,n))]])+Pn+1e-6*np.eye(2*n); s=np.linalg.solve(H,G); b+=s
        if abs(s).max()<1e-7: break
    return b
R={}
for nm in('rhv','rhf'):
    A=par(nm); TT=np.array(sorted(A.t.unique())); ti=np.searchsorted(TT,A.t.values); n=len(TT); p=np.full(len(A),np.nan); yr=A.yr.values
    for a in range(2016,2027):
        tr,te=yr<a,yr==a; b=fit(A[tr],ti[tr],n); p[te]=sg(b[ti[te]]*A.l.values[te]+b[n+ti[te]]*A.dz.values[te])
    v=A.assign(p=p)[~np.isnan(p)]; R[nm]=v
    for q,m in(('pre',v.t<930),('sessao',v.t>=930),('dias da Fed',(v.fomc==1)&(v.t>=930)&(v.t<=1200))):
        w=v[m]; m2=np.maximum(w.p,1-w.p); h=(w.p>.5)==w.f; c=m2>=.6; print(nm,q,'ll %.4f'%ll(w.f,w.p).mean(),'>=60: %.1f%% certo em %.0f%% dos casos, dizia %.1f%%'%(h[c].mean()*100,c.mean()*100,m2[c].mean()*100),len(w))
b=fit(A,ti,n); json.dump({int(t):[round(float(b[i]),3),round(float(b[n+i]),3)] for i,t in enumerate(TT)},open('fs.json','w')); v[['d','t','k','p','f']].to_pickle('dia2.pkl')
