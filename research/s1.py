from data import *
t=time.time(); d=minutes(); print(len(d),d.index[0],d.index[-1],round(time.time()-t),"s")
D=days(d); print(len(D),"dias")
# confirmar o fuso: minuto de maior range médio no verão e no inverno
for nm,ms in (("verão",(6,7,8)),("inverno",(12,1,2))):
    x=d[d.index.month.isin(ms)]; r=((x.h-x.l)/x.c).groupby(x.index.strftime("%H:%M")).mean().sort_values(ascending=False); print(nm,list(r.index[:4]))
n=pd.Series({k:((v[:,0]>=OPEN)&(v[:,0]<CLOSE)).sum() for k,v in D.items()}); print(n.groupby(n.index.year).agg(["size",lambda x:(x>380).sum(),"median"]))
