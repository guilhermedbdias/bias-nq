"""Os dias dos prints, com o NQ verdadeiro (Yahoo, futuro NQ=F ao minuto)."""
from base import *
import yfinance as yf
from data import days
L=[]; e=pd.Timestamp.now(tz="UTC").normalize()+pd.Timedelta(days=1)
for _ in range(4):
    try: L.append(yf.Ticker("NQ=F").history(start=(e-pd.Timedelta(days=7)).strftime("%Y-%m-%d"),end=e.strftime("%Y-%m-%d"),interval="1m",prepost=True,auto_adjust=False))
    except Exception as x: print(repr(x)[:90])
    e-=pd.Timedelta(days=7)
y=pd.concat([x for x in L if len(x)]); y=y[~y.index.duplicated()].sort_index().tz_convert("America/New_York").rename(columns=dict(Open="o",High="h",Low="l",Close="c"))[["o","h","l","c"]]; os.makedirs("cache",exist_ok=True); y.to_pickle("cache/nq1m.pkl")
D=days(y); print("NQ verdadeiro ao minuto:",len(y),"velas",y.index[0],y.index[-1],"dias",len(D))
if __name__=="__main__":
    for dia,se in(("2026-12-29","am"),("2026-12-30","am"),("2026-12-24","am"),("2026-12-28","pm"),("2026-12-23","pm")):
        A=D.get(pd.Timestamp(dia))
        if A is None: print(dia,"sem dados"); continue
        w0,w1,f0,_=SES[se]; p=perna(A,w0,w1); print(f"\n{dia} {se} main move {'sobe' if p[0]>0 else 'desce'} {p[1]:.2f} pontos, das {hh(p[2])} às {hh(p[3])}")
        for t,s,q,k,f,ti in sorted(niveis(A)):
            if f0<=t<w1 and k>=w0: print(f"   {'high' if s>0 else 'low '} das {hh(t)} {q:9.2f}",("tirado às "+hh(k)+(" antes do main move" if k<=p[2] else " pelo main move ou depois")) if k<w1 else "não foi tirado","| força",int(f),"| tirou",ti)
