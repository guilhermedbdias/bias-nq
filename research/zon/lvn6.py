import sys,os,json; sys.path[:0]=[os.path.dirname(os.path.dirname(os.path.abspath(__file__))),os.path.dirname(os.path.abspath(__file__))]
import numpy as np,pandas as pd
from lvn import lv,suave,perfil,vales,N
T=2.01
def V(x,s,p,lo,hi,modo):
    q=suave(perfil(x[:,1],x[:,2],x[:,4],lo,hi),s*2.4); return [((c if modo=="min" else (a+b)/2),f,a,b) for c,f,a,b in vales(q,p)]
def igual(z,h,zona): return any((abs(z[0]-r[0])<=T) or (zona and z[2]-1<=r[0]<=z[3]+1) for r in h)
def filtro(dias):
    print("s fundura modo filtro | por dia (dias <3) | terço de fora a <=0,8%: confirmados, não confirmados, acaso | desvio médio pontos % | dias em que falta o mais fundo")
    for s in(.8,1,1.25):
        for pf in(.1,.15):
            for modo in("min","meio"):
                for zona in(False,True):
                    C=[];X=[];AC=[];n=[];dv=[];fal=[]
                    for x in dias:
                        lo,hi=x[:,2].min(),x[:,1].max(); L=lambda y,p:V(y,s,p,lo,hi,modo); m=np.arange(len(x))%3; fo=L(x[m==2],pf*.6); a,b=L(x[m==0],pf*.6),L(x[m==1],pf*.6); near=lambda c:min([abs(c-r[0]) for r in fo],default=240)
                        for z in L(x[m<2],pf):
                            ok=igual(z,a,zona) and igual(z,b,zona); (C if ok else X).append(near(z[0])<=T); 
                            if ok: dv.append(min(near(z[0]),12)/2.4)
                        AC.append(np.mean([near(c)<=T for c in range(240)])); a,b=L(x[::2],pf*.6),L(x[1::2],pf*.6); W=L(x,pf); k=[igual(z,a,zona) and igual(z,b,zona) for z in W]; n.append(sum(k)); fal.append(bool(W) and not k[int(np.argmax([z[1] for z in W]))])
                    print(f"  {s:4} {pf:4} {modo:4} {'zona ' if zona else 'ponto'} | {np.mean(n):.1f} ({100*np.mean(np.array(n)<3):.0f}%) | {100*np.mean(C):.0f}% {100*np.mean(X) if X else 0:.0f}% {100*np.mean(AC):.0f}% | {np.mean(dv):.2f} | {100*np.mean(fal):.0f}%",flush=True)
import yfinance as yf
d=yf.Ticker("NQ=F").history(period="7d",interval="1m",prepost=True,auto_adjust=False).tz_convert("America/New_York"); q=d.index+pd.Timedelta(hours=6); A=np.column_stack([d.Open,d.High,d.Low,d.Close,d.Volume]).astype(float)
Y={k:A[q.normalize()==k] for k in q.normalize().unique()}
for k,x in Y.items():
    if len(x)<1300: continue
    lo,hi=x[:,2].min(),x[:,1].max(); st=(hi-lo)/240
    for s in(.8,1,1.25):
        for modo in("min","meio"):
            L=lambda y,p:V(y,s,p,lo,hi,modo); a,b=L(x[::2],.06),L(x[1::2],.06); print(k.strftime("%d"),s,modo,[(round((lo+(z[0]+.5)*st)*4)/4,round(100*z[1])) for z in L(x,.1) if igual(z,a,1) and igual(z,b,1)])
from data import minutes,days
D=days(minutes()); K=[k for k in sorted(D) if len(D[k])>1200][::20]; filtro([np.column_stack([D[k][:,1:5],np.ones(len(D[k]))]) for k in K])
