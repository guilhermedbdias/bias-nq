import json,sys,numpy as np,pandas as pd
S=sys.argv[1]; nd=int(sys.argv[2]); mx=int(sys.argv[3]); f=sys.argv[4]; sys.path[:0]=[S+"/res/research",S+"/res/research/zon"]
from lvn import perfil,suave,vales
A=np.array([[b["openTime"],b["open"],b["high"],b["low"],b["close"],b["volume"]] for b in json.load(open("vel.json"))["NQ"]["60"]]); t=pd.to_datetime(A[:,0],unit="ms",utc=True).tz_convert("America/New_York"); dia=(t+pd.Timedelta(hours=6)).normalize(); D={d:A[dia==d] for d in dia.unique()}
ks=[d for d in sorted(D) if len(D[d])>=600 and d!=max(D)][-nd:]; R=[]
for d in ks:
    x=D[d]; lo,hi=x[:,3].min(),x[:,2].max(); st=(hi-lo)/240; g=lambda y,p:[((a+b)/2,f,a,b) for c,f,a,b in vales(suave(perfil(y[:,2],y[:,3],y[:,5],lo,hi),2.4),p)]; a,b=g(x[::2],.06),g(x[1::2],.06); K=[]
    for z in sorted(g(x,.1),key=lambda z:-z[1]):
        if len(K)<mx and all(any(abs(z[0]-r[0])<=2.01 or z[2]-1<=r[0]<=z[3]+1 for r in h) for h in(a,b)) and not any(k[2]<=z[0]<=k[3] for k in K): K.append(z)
    R+=[round((lo+(z[0]+.5)*st)*4)/4 for z in K]
P=sorted(l["y1"] for l in json.load(open(f))["l"]); print(f,"Python",len(R),"Pine",len(P),"iguais",sorted(R)==P,P)
