from data import *
D=days(minutes()); df=pd.read_csv("days.csv.gz",parse_dates=["d"]).set_index("d"); rg=(df.h-df.l)
G=[480+30*i for i in range(28)]+[925]   # 02:00 ... 15:30 NY e 09:25
rows=[]
def first(h,l,U,Dn):
    a=np.flatnonzero(h>=U); b=np.flatnonzero(l<=Dn); a=a[0] if len(a) else 9999; b=b[0] if len(b) else 9999
    return np.nan if a==b else float(a<b)
for i,(k,x) in enumerate(df.iterrows()):
    if i<5: continue
    a=D[k]; m,h,l,c=a[:,0],a[:,2],a[:,3],a[:,4]; e=np.searchsorted(m,CLOSE); r1=rg.iloc[i-1]; r5=rg.iloc[i-5:i].mean()
    for t in G:
        j=np.searchsorted(m,t)
        if j<30 or e-j<20: continue
        p=c[j-1]; hs,ls=h[:j].max(),l[:j].min(); hr,lr=h[j:e],l[j:e]
        rows.append((k,t,p,hs,ls,hr.max(),lr.min(),x.R,r1,r5,x.vix,x.vxn,first(hr,lr,hs,ls),first(hr,lr,x.ph,x.pl) if x.pl<p<x.ph else np.nan,x.ph,x.pl,x.poc if 0 else np.nan))
g=pd.DataFrame(rows,columns="d t p hs ls hr lr R r1 r5 vix vxn f_on f_pd ph pl x".split()).drop(columns="x")
g.round(3).to_csv("grid.csv.gz",index=False); print(len(g))
