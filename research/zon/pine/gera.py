import numpy as np,pandas as pd,json,sys
rng=np.random.default_rng(5); fim=pd.Timestamp("2026-12-30 13:40",tz="America/New_York"); dias=pd.bdate_range(end="2026-12-30",periods=int(sys.argv[1])); p=25500.; out=[]
var=np.array([.1/930*3]*930+[.49]*0); 
for d in dias:
    if d.strftime("%m-%d")=="12-25": continue
    t0=(d-pd.Timedelta(hours=6)).tz_localize("America/New_York"); E=.011*np.exp(rng.normal(0,.35)); m=np.arange(1380); s=np.where(m<930,.35/np.sqrt(930),np.where(m<960,1.6/np.sqrt(390),.85/np.sqrt(390)))*E*.6; s=np.where(m>=1320,s*.3,s)
    vv=np.where(m<930,200,np.where(m<1320,2200,500))
    for i in m:
        t=t0+pd.Timedelta(minutes=int(i))
        if t>=fim: break
        o=p; x=o*np.exp(np.cumsum(rng.normal(0,s[i]/2,4))); c=x[-1]; q=lambda v:round(v*4)/4
        out.append(dict(openTime=int(t.timestamp()*1000),open=q(o),high=q(max(o,x.max())),low=q(min(o,x.min())),close=q(c),volume=float(int(vv[i]*rng.lognormal(0,.5))))); p=c
for b in out: b["closeTime"]=b["openTime"]+60000
json.dump({"NQ":{"60":out}},open("vel.json","w")); print(len(out))
