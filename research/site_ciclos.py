"""Passa a tabela dos ciclos para docs/data/ciclos.json. Uso: python site_ciclos.py ciclos.csv.gz real.pkl saida.json"""
import sys,json,numpy as np,pandas as pd
x=pd.read_csv(sys.argv[1],parse_dates=["d"]); x["real"]=0
if sys.argv[2]!="-": x=pd.concat([x,pd.read_pickle(sys.argv[2]).assign(real=1)],ignore_index=True)
C=["nada","lrl","ob","rebenta"]; A="0123456789abcdefghijklmnopqrstuvwxyz"; x=x.sort_values(["d","s"]); p=x[x.prot&(x.tir>0)].copy()   # protegido = varreu liquidez e fez RBOS
key=p.set_index(["d","s"]).index; q0=p[p.cls!="rebenta"]; lq=q0[q0.nl>0]
# uma linha = 5 letras: ano, dia da semana e lado, contexto (4H a favor, OB 4H, varreu PDH/PWH, chain 3+, OB antes das 09:30), o que fez e o que fez o espelho, aguentou e aguentou o espelho
r="".join(A[a.year-2011]+A[int(w)*2+(s>0)]+A[int(t4)+2*int(z4)+4*int(lq)+8*int(ch>=3)+16*int(pr=="ob")]+A[C.index(c)*4+C.index(m)]+A[int(h)*2+int(hm)] for a,w,s,t4,z4,lq,ch,pr,c,m,h,hm in zip(p.d,p.dow,p.s,p.t4,p.z4,p.liq,p.ch,p.pre,p.cls,p.clsm,p.hold,p.holdm))
q=x[x.swA]; pct=lambda v:round(float(v)*100,1); g=p[p.cls=="ob"]; b=[0,.1,.2,.3,.45,.7,9]; k=pd.cut(p.dP,b,labels=False)
tr=lambda c:dict(n=int(p[c].notna().sum()),g=pct((p[c].dropna()>0).mean()),r=round(float(p[c].mean()),2))
n=x.groupby("d").prot.sum(); sw=x.groupby("d").swA.sum(); nd=p[p.cls=="nada"].mae
L=[]
for z in("as","lo","pr"):
    h=x[x["d_"+z].notna()][["d","s","d_"+z,"t_"+z,"p_"+z]].set_axis(["d","s","D","t","ext"],axis=1); h["pr"]=(h.ext==True)&pd.MultiIndex.from_frame(h[["d","s"]]).isin(key); L.append(h)
L=pd.concat(L).sort_values("pr").drop_duplicates(["d","s","D"],keep="last"); L["b"]=pd.cut(L.D,b,labels=False)
CMP=[dict(a=b[i],b=b[i+1],p=[pct((g.t<z).mean()) for z in(1020,1320)],o=[pct((h.t<z).mean()) for z in(1020,1320)],np=len(g),no=len(h)) for i in range(6) for g,h in[(L[(L.b==i)&L.pr],L[(L.b==i)&~L.pr])]]
o=dict(de=str(x.d.min().date()),ate=str(x.d.max().date()),dias=int(x.d.nunique()),niveis=len(p),r=r,
 lados=[pct((n==i).mean()) for i in(0,1,2)],asia=[pct((sw==i).mean()) for i in(0,1,2)],
 rbos=dict(antes=pct(q.prot.mean()),depois=pct((~q.prot&q.trb2.notna()).mean()),nunca=pct((~q.prot&q.trb2.isna()).mean()),n=len(q),dia=[pct(q[q.dow==i].prot.mean()) for i in range(5)]),
 toque=[int(g.tO.quantile(i)) for i in(.5,.75,.9)],
 liq=[dict(k=k,s=s,n=len(h),dd=round(float(h["d_"+k].median()),3),a=pct((h["t_"+k]<1020).mean()),b=pct((h["t_"+k]<1320).mean()),dia=[pct((h[h.dow==w]["t_"+k]<1020).mean()) for w in range(5)])
  for k in("pr","lo","as","pd") for s in(-1,1) for h in[x[x["d_"+k].notna()&(x.s==s)&~((x["p_"+k]==True)&pd.MultiIndex.from_frame(x[["d","s"]]).isin(key))]]],
 lrl=dict(ha=pct((q0.nl>0).mean()),um=pct((lq.nv>0).mean()),todos=pct((lq.nv>=lq.nl).mean()),ig=pct((lq[(lq.nl>1)&(lq["eq"]==True)].nv>0).mean()),nig=pct((lq[(lq.nl>1)&(lq["eq"]!=True)].nv>0).mean()),cam=pct((lq[lq.cls=="ob"].nv>0).mean())),
 cmp=CMP,
 dist=[dict(a=b[i],b=b[i+1],n=int((k==i).sum()),h=pct(p[k==i].hold.mean()),m=pct(p[k==i].holdm.mean())) for i in range(6)],
 contra=[round(float(nd.quantile(i)),3) for i in(.5,.8,.9)],
 ent=dict(m3=tr("v3R2"),m5=tr("v5R2"),ob=tr("obR2")),
 ult=[dict(d=str(a.date()),s=int(s),p=round(float(P),2),h=int(tP),rb=None if t!=t else int(t),c=C.index(c),pre=pr,ok=bool(h)) for a,s,P,tP,t,c,pr,h in zip(*[p[p.d>=p.d.max()-pd.Timedelta(days=21)][i] for i in("d","s","P","tP","trb","cls","pre","hold")])][::-1])
json.dump(o,open(sys.argv[3],"w"),separators=(",",":")); print({k:v for k,v in o.items() if k not in("r","ult","rbos","asia","lados")},len(json.dumps(o)),len(o["ult"]))
