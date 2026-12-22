# varrimento e regresso: o preço passa o nível e fecha (vela 5m) de volta. Entrada no fecho, stop no extremo, alvos 1R/2R/3R
from data import *
rng=np.random.default_rng(3); D=days(minutes()); df=pd.read_csv("days.csv.gz",parse_dates=["d"]).set_index("d"); out=[]
for k,x in df.iterrows():
    a=D[k]; r=a[(a[:,0]>=OPEN)&(a[:,0]<CLOSE)]; m,o,h,l,c=r.T; m=m-OPEN; R=x.R; O=o[0]; n5=len(r)//5
    L=dict(ONH=x.onh,ONL=x.onl,ASH=x.ah,ASL=x.al,LOH=x.lh,LOL=x.ll,PDH=x.ph,PDL=x.pl,POC=np.nan,h30=x.h30,l30=x.l30)
    C=[(n,v,0) for n,v in L.items()]+[(n,v+rng.choice([-1,1])*rng.uniform(.08,.3)*R,1) for n,v in L.items() for _ in range(2)]
    for n,v,ct in C:
        if not v==v: continue
        st=30 if n in("h30","l30") else 0; up=n in("ONH","ASH","LOH","PDH","h30"); s=1 if up else -1
        ref=O if st==0 else c[st-1]
        if (v-ref)*s<=0: continue
        ext=h if up else l; hit=np.flatnonzero((ext[st:]-v)*s>0)
        if not len(hit): continue
        i=hit[0]+st
        for j in range(i,min(i+60,len(r)-30)):
            if (j+1)%5: continue
            if (c[j]-v)*s<0:
                e=c[j]; stp=(ext[i:j+1]*s).max()*s; rk=(stp-e)*s
                if rk<.02*R or rk>.5*R: break
                H,Lw=h[j+1:],l[j+1:]; bad=H if up else Lw; good=Lw if up else H
                xs=np.flatnonzero((bad-stp)*s>=0); xs=xs[0] if len(xs) else 9999; res=[]
                for q in(1,2,3):
                    tg=np.flatnonzero((e-s*q*rk-good)*s>=0); tg=tg[0] if len(tg) else 9999
                    res.append(q if tg<xs else -1 if xs<9999 else (e-c[-1])*s/rk)
                out.append((k,n,ct,m[i],m[j],rk/R,rk,*res)); break
s=pd.DataFrame(out,columns="d n ct tm te rk pts r1 r2 r3".split()); s["net2"]=s.r2-2/s.pts
print("controlo",s[s.ct==1][["r1","r2","r3"]].mean().round(3).tolist(),(s.ct==1).sum())
def ln(g,q): 
    se=lambda x:x.std()/len(x)**.5
    e=[round(g[g.d.dt.year.between(a,b)].r2.mean(),3) for a,b in((2011,2016),(2017,2021),(2022,2026))]
    return f"n={len(g):4d} 1R {g.r1.mean():+.3f} (t {g.r1.mean()/se(g.r1):+.1f}) 2R {g.r2.mean():+.3f} (t {g.r2.mean()/se(g.r2):+.1f}) 3R {g.r3.mean():+.3f} | ctl 1R {q.r1.mean():+.3f} 2R {q.r2.mean():+.3f} | eras 2R {e} | após custos 2R {g.net2.mean():+.3f}"
for n in L:
    g=s[(s.n==n)&(s.ct==0)]
    if len(g): print(f"{n:4s}",ln(g,s[(s.n==n)&(s.ct==1)]))
print("primeiros 90 min"); w=s[s.tm<90]
for n in L:
    g=w[(w.n==n)&(w.ct==0)]
    if len(g): print(f"{n:4s}",ln(g,w[(w.n==n)&(w.ct==1)]))
