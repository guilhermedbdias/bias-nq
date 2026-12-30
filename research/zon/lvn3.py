import sys,os; sys.path[:0]=[os.path.dirname(os.path.dirname(os.path.abspath(__file__))),os.path.dirname(os.path.abspath(__file__))]
import numpy as np,pandas as pd,yfinance as yf; np.set_printoptions(legacy='1.25')
from lvn import lv
for tk in("NQ=F","NQH27.CME","MNQ=F"):
    try:
        d=yf.Ticker(tk).history(period="7d",interval="1m",prepost=True,auto_adjust=False); print(tk,len(d))
        if not len(d): continue
        d=d.tz_convert("America/New_York"); q=d.index+pd.Timedelta(hours=6); A=np.column_stack([d.Open,d.High,d.Low,d.Close,d.Volume]).astype(float); m=(q.hour*60+q.minute).values
        for k in q.normalize().unique():
            i=q.normalize()==k; x=A[i]; mm=m[i]
            if len(x)<600: print(" ",k.date(),"só",len(x)); continue
            lo,hi=x[:,2].min(),x[:,1].max(); st=(hi-lo)/240; g=lambda y,p:lv(y,(1,2,4),4.8,p,lo,hi)[0]; T=g(x,.4); a=g(x[mm%2==0],.24); b=g(x[mm%2==1],.24)
            print(" ",k.strftime("%a %d"),len(x),"volume",int(x[:,4].sum()),"min/max",lo,hi,"LVN (preço, fundura, confirmado):",[(round(z[0]*4)/4,round(100*z[1]),all(any(abs(z[0]-r[0])<=3.01*st for r in h) for h in(a,b))) for z in T])
    except Exception as e: print(tk,repr(e)[:200])
