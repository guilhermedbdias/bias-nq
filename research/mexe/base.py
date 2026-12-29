import warnings; warnings.filterwarnings('ignore')
import numpy as np,pandas as pd,json
from sklearn.linear_model import LinearRegression
R='/tmp/claude-0/s/531515820985/scratchpad/res/research/'
EV=json.load(open('ev.json')); f=pd.read_csv(R+'volf.csv.gz',parse_dates=['d']).set_index('d'); g=pd.read_csv(R+'grid.csv.gz',parse_dates=['d'])
pv=f.shift(1); pv.index=f.index; iso=f.index.strftime('%Y-%m-%d')
E=pd.DataFrame(index=f.index); E['v9']=np.log(pv.v9/pv.vix); E['v3']=np.log(pv.vix/pv.v3); E['ret']=pv.ret; E['fomc']=iso.isin(EV['e_fomc'])*1.; E['nfp']=iso.isin(EV['e_nfp'])*1.; E['cpi']=iso.isin(EV['e_cpi'])*1.
m,d=f.index.month,f.index.day; E['natal']=((m==12)&(d>=23))*1.; E['opex']=((f.index.weekday==4)&(d>=15)&(d<=21))*1.
E['fomc1']=E.fomc.shift(-1).fillna(0); E['pos']=E.fomc.shift(1).fillna(0)
g=g.merge(E,left_on='d',right_index=True,how='left'); assert g[['v9','v3','ret']].isna().mean().max()<.01; g[E.columns]=g[E.columns].fillna(0)
wd=g.d.dt.weekday; g['yr']=g.d.dt.year; g['y']=np.log((g.hr-g.lr)/g.p)
B=['r20','r1_','r5_','vx','vn','sofar','mon','fri']
g['r20']=np.log(g.R/g.p); g['r1_']=np.log(g.r1/g.p); g['r5_']=np.log(g.r5/g.p); g['vx']=np.log(g.vix/100); g['vn']=np.log(g.vxn/100); g['sofar']=np.log(np.maximum(g.hs-g.ls,g.p*5e-4)/g.p); g['mon']=(wd==0)*1.; g['fri']=(wd==4)*1.
r2=lambda y,p:1-((y-p)**2).sum()/((y-y.mean())**2).sum()
def wf(x,cols):
    P=np.full(len(x),np.nan); X=x[cols].values; y=x.y.values; Y=x.yr.values
    for a in range(2016,2027):
        tr,te=Y<a,Y==a
        if te.any(): P[te]=LinearRegression().fit(X[tr],y[tr]).predict(X[te])
    return P
