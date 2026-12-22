import warnings; warnings.filterwarnings('ignore')
import pandas as pd,numpy as np,json
from sklearn.linear_model import LogisticRegression,LinearRegression
from sklearn.metrics import roc_auc_score
g=pd.read_csv('grid.csv.gz',parse_dates=['d']); wd=g.d.dt.weekday; yr=g.d.dt.year
def feats(g): 
    w=g.d.dt.weekday
    return np.column_stack([np.log(g.R/g.p),np.log(g.r1/g.p),np.log(g.r5/g.p),np.log(g.vix/100),np.log(g.vxn/100),np.log((g.hs-g.ls)/g.p),(w==0)*1.,(w==4)*1.])
FN=['r20','r1','r5','vix','vxn','sofar','mon','fri']; Q=np.linspace(0,1,101)
g['y']=np.log((g.hr-g.lr)/g.p); M={}; OUT=[]
for t,x in g.groupby('t'):
    X=feats(x); y=x.y.values; Y=x.d.dt.year.values; P=np.full(len(x),np.nan); N=np.full(len(x),np.nan)
    pu={k:np.full(len(x),np.nan) for k in('ph','pl')}
    def fitall(tr):
        m=LinearRegression().fit(X[tr],y[tr]); rh=np.exp(m.predict(X))*x.p.values
        return m,rh,np.quantile(((x.hr-x.p).values/rh)[tr],Q),np.quantile(((x.p-x.lr).values/rh)[tr],Q)
    for a in range(2016,2027):
        tr,te=Y<a,Y==a; m,rh,qu,qd=fitall(tr); P[te]=np.log(rh/x.p.values)[te]; N[te]=np.log(x.R/x.p)[te]+(y[tr]-np.log(x.R/x.p)[tr]).mean()
        for k,s in(('ph',1),('pl',-1)):
            z=s*(x[k]-x.p).values/rh; q=qu if s>0 else qd; v=1-np.interp(z,q,Q); v[z<=0]=np.nan; pu[k][te]=v[te]
    o=x.assign(P=P,N=N,tph=pu['ph'],tpl=pu['pl'],hph=(x.hr>=x.ph)*1.,hpl=(x.lr<=x.pl)*1.); OUT.append(o)
    m,rh,qu,qd=fitall(np.ones(len(x),bool)); res=y-np.log(rh/x.p.values)
    M[int(t)]=dict(b0=float(m.intercept_),b=[round(float(v),4) for v in m.coef_],qu=np.round(qu,3).tolist(),qd=np.round(qd,3).tolist(),qr=np.round(np.exp(np.quantile(res,[.1,.25,.5,.75,.9])),3).tolist())
o=pd.concat(OUT); o=o[o.P.notna()]
r2=lambda y,p:1-((y-p)**2).sum()/((y-y.mean())**2).sum()
def cal(p,h):
    m=p.notna(); p,h=p[m],h[m]; b=pd.cut(p,[0,.1,.2,.3,.4,.5,.6,.7,.8,.9,1]); return pd.DataFrame({'p':p.groupby(b).mean(),'r':h.groupby(b).mean(),'n':p.groupby(b).size()})
for t,x in o.groupby('t'):
    s=x.hs-x.p; q=x.p-x.ls; ok=(s>0)&(q>0)&x.f_on.notna(); rw=(q/(s+q))[ok]; f=x.f_on[ok]; ok2=x.f_pd.notna(); rw2=((x.p-x.pl)/(x.ph-x.pl))[ok2]; f2=x.f_pd[ok2]
    p=pd.concat([x.tph,x.tpl]); h=pd.concat([x.hph,x.hpl]); m=p.notna()
    H=18+t//60; print(f'{int(H%24):02d}:{int(t%60):02d} R2 {r2(x.y,x.P):.2f} (20d {r2(x.y,x.N):.2f}) | toque PDH/PDL auc {roc_auc_score(h[m],p[m]):.3f} prev {p[m].mean():.3f} real {h[m].mean():.3f} | extremos do dia: acerto {((rw>.5)==f).mean():.3f} n{len(f)} | PDH vs PDL {((rw2>.5)==f2).mean():.3f} n{len(f2)}')
print(cal(pd.concat([o.tph,o.tpl]),pd.concat([o.hph,o.hpl])).round(3).to_string())
S=(o.hs-o.p).clip(lower=1e-6); L=(o.p-o.ls).clip(lower=1e-6); rr=pd.concat([L/(S+L),((o.p-o.pl)/(o.ph-o.pl)).where(o.f_pd.notna())]); ff=pd.concat([o.f_on,o.f_pd]); ff=ff.where(rr.notna()); rr=rr.where(ff.notna()); print('lado primeiro (dist)'); print(cal(rr,ff).round(3).to_string())
json.dump(M,open('/tmp/claude-0/s/531515820985/scratchpad/grid_model.json','w'))
c=cal(pd.concat([o.tph,o.tpl]),pd.concat([o.hph,o.hpl])); c2=cal(rr,ff); json.dump({'touch':c.round(3).values.tolist(),'first':c2.round(3).values.tolist()},open('/tmp/claude-0/s/531515820985/scratchpad/cal.json','w'))
print('--- sem casos triviais'); rh=np.exp(o.P)*o.p
for th in (0,.08,.12,.2):
    for t in (480,780,925,990):
        r=[]
        for u,dn,f in((o.hs,o.ls,o.f_on),(o.ph,o.pl,o.f_pd)):
            S=(u-o.p);L=(o.p-dn); ok=(o.t==t)&(S>th*rh)&(L>th*rh)&f.notna(); q=(L/(S+L))[ok]; ff=f[ok]; c=((q-.5).abs()>.1); r+=[f'{((q>.5)==ff).mean():.3f} n{len(q)} | fora 40-60: {((q>.5)==ff)[c].mean():.3f} n{c.sum()}']
        allp=((o.t==t)&((o.hs-o.p)>th*rh)&((o.p-o.ls)>th*rh)); print(th,t,'sessão',r[0],'  PD',r[1],' nenhum tomado %.2f'%(1-((o.hr>=o.hs)|(o.lr<=o.ls))[allp].mean()))
