import sys; sys.path.insert(0,'hubt')
import hub, pandas as pd
n5=hub.yf_bars("^NDX","60d","5m"); d5,_=hub.limpa(hub.yf_bars("NQ=F","60d","5m"),n5); d5,_,_=hub.unroll(hub.tag(d5),n5); y=hub.yf_bars("NQ=F","60d","1d")
for k,x in d5.groupby("day"):
    if k in y.index:
        r=y.loc[k]; a,b=x.High.max()/r.High,x.Low.min()/r.Low; f=x.Open.iloc[0]
        if abs(a/b-1)>=.001 or k.weekday()==0: print(k.date(),k.day_name()[:3],x.m.iloc[0],'5m O',round(f,2),'H',round(x.High.max(),2),'L',round(x.Low.min(),2),'| 1d',r[["Open","High","Low"]].round(2).tolist(),'razões',round(a,5),round(b,5))
