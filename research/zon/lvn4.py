import sys,os,json; sys.path[:0]=[os.path.dirname(os.path.dirname(os.path.abspath(__file__))),os.path.dirname(os.path.abspath(__file__))]
import numpy as np,pandas as pd,yfinance as yf
from lvn import lv
d=yf.Ticker("NQ=F").history(period="7d",interval="1m",prepost=True,auto_adjust=False).tz_convert("America/New_York"); q=d.index+pd.Timedelta(hours=6); A=np.column_stack([d.Open,d.High,d.Low,d.Close,d.Volume]).astype(float); m=(q.hour*60+q.minute).values; R=[]
for k in q.normalize().unique():
    i=q.normalize()==k; x=A[i]; mm=m[i]
    if len(x)<1300: continue
    lo,hi=float(x[:,2].min()),float(x[:,1].max()); st=(hi-lo)/240; T,s,_,_=lv(x,(1,2,4),4.8,.3,lo,hi); a,b=[lv(x[mm%2==r],(1,2,4),4.8,.18,lo,hi)[0] for r in(0,1)]
    R.append(dict(dia=k.strftime("%d"),lo=lo,hi=hi,q=[round(float(v/s.max()),3) for v in s[::2]],z=[[round(float(z[0])*4)/4,round(float(z[1]),2),round(float(z[2]),1),round(float(z[3]),1)] for z in T if all(any(abs(z[0]-r[0])<=3.01*st for r in h) for h in(a,b))]))
print(json.dumps(R))
