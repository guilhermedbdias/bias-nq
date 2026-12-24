"""Passa a tabela dos ciclos para docs/data/ciclos.json. Uso: python site_ciclos.py ciclos.csv.gz real.pkl saida.json"""
import sys,json,numpy as np,pandas as pd
x=pd.read_csv(sys.argv[1],parse_dates=["d"]); x["real"]=0
if sys.argv[2]!="-": x=pd.concat([x,pd.read_pickle(sys.argv[2]).assign(real=1)],ignore_index=True)
C=["nada","lrl","ob","rebenta"]; A="0123456789abcdefghijklmnopqrstuvwxyz"; x=x.sort_values(["d","s"]); p=x[x.prot].copy()
# uma linha = 5 letras: ano, dia da semana e lado, contexto (4H a favor, OB 4H, varreu PDH/PWH, chain 3+, OB antes das 09:30), o que fez e o que fez o espelho, aguentou e aguentou o espelho
r="".join(A[a.year-2011]+A[int(w)*2+(s>0)]+A[int(t4)+2*int(z4)+4*int(lq)+8*int(ch>=3)+16*int(pr=="ob")]+A[C.index(c)*4+C.index(m)]+A[int(h)*2+int(hm)] for a,w,s,t4,z4,lq,ch,pr,c,m,h,hm in zip(p.d,p.dow,p.s,p.t4,p.z4,p.liq,p.ch,p.pre,p.cls,p.clsm,p.hold,p.holdm))
q=x[x.swA]; pct=lambda v:round(float(v)*100,1); g=p[p.cls=="ob"]; b=[0,.1,.2,.3,.45,.7,9]; k=pd.cut(p.dP,b,labels=False)
tr=lambda c:dict(n=int(p[c].notna().sum()),g=pct((p[c].dropna()>0).mean()),r=round(float(p[c].mean()),2))
n=x.groupby("d").prot.sum(); sw=x.groupby("d").swA.sum(); nd=p[p.cls=="nada"].mae
o=dict(de=str(x.d.min().date()),ate=str(x.d.max().date()),dias=int(x.d.nunique()),niveis=len(p),r=r,
 lados=[pct((n==i).mean()) for i in(0,1,2)],asia=[pct((sw==i).mean()) for i in(0,1,2)],
 rbos=dict(antes=pct(q.prot.mean()),depois=pct((~q.prot&q.trb2.notna()).mean()),nunca=pct((~q.prot&q.trb2.isna()).mean()),n=len(q),dia=[pct(q[q.dow==i].prot.mean()) for i in range(5)]),
 toque=[int(g.tO.quantile(i)) for i in(.5,.75,.9)],
 dist=[dict(a=b[i],b=b[i+1],n=int((k==i).sum()),h=pct(p[k==i].hold.mean()),m=pct(p[k==i].holdm.mean())) for i in range(6)],
 contra=[round(float(nd.quantile(i)),3) for i in(.5,.8,.9)],
 ent=dict(m3=tr("v3R2"),m5=tr("v5R2"),ob=tr("obR2")),
 ult=[dict(d=str(a.date()),s=int(s),p=round(float(P),2),h=int(tP),rb=None if t!=t else int(t),c=C.index(c),pre=pr,ok=bool(h)) for a,s,P,tP,t,c,pr,h in zip(*[p[p.d>=p.d.max()-pd.Timedelta(days=21)][i] for i in("d","s","P","tP","trb","cls","pre","hold")])][::-1])
json.dump(o,open(sys.argv[3],"w"),separators=(",",":")); print({k:v for k,v in o.items() if k not in("r","ult")},len(json.dumps(o)),len(o["ult"]))
