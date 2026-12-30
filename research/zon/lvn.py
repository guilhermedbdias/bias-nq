"""LVN: que cálculo dá sempre os mesmos níveis, e se o preço reage neles."""
import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import numpy as np,pandas as pd
np.set_printoptions(legacy='1.25'); T0=time.time(); N=240
def perfil(h,l,v,lo,hi,n=N):
    """volume de cada vela espalhado por igual do seu mínimo ao seu máximo"""
    st=(hi-lo)/n; a=np.clip((l-lo)/st,0,n); b=np.clip((h-lo)/st,0,n); b=np.maximum(b,np.minimum(a+1e-6,n)); a=np.minimum(a,b-1e-9); w=v/(b-a); C=np.zeros(n+2); ia=np.floor(a).astype(int); ib=np.minimum(np.floor(b).astype(int),n-1); ia=np.minimum(ia,n-1)
    # integral acumulada: densidade w entre a e b
    d=np.zeros(n+1); np.add.at(d,ia,w); np.add.at(d,ib,-w) ; base=np.cumsum(d)[:n]     # linhas completas
    p=base.copy(); np.add.at(p,ia,-w*(a-ia)); np.add.at(p,ib,w*(b-ib)); return p
def suave(p,s):
    if s<=0: return p
    r=int(np.ceil(3*s)); k=np.exp(-.5*(np.arange(-r,r+1)/s)**2); k/=k.sum(); q=np.pad(p,r,mode="edge"); return np.convolve(q,k,"valid")
def vales(q,prof):
    """mínimos locais com pico dos dois lados; fundura = 1 - vale / pico mais baixo dos dois lados"""
    out=[]; n=len(q); i=1
    while i<n-1:
        if q[i]<q[i-1]:
            j=i
            while j<n-1 and q[j+1]==q[i]: j+=1
            if j<n-1 and q[j+1]>q[i]:
                c=(i+j)//2; x=q[c]
                L=c; pl=x
                while L>0 and q[L-1]>=x: L-=1; pl=max(pl,q[L])
                R=c; pr=x
                while R<n-1 and q[R+1]>=x: R+=1; pr=max(pr,q[R])
                f=1-x/min(pl,pr)
                if f>=prof:
                    lim=x+.25*(min(pl,pr)-x); a=c; b=c
                    while a>0 and q[a-1]<=lim: a-=1
                    while b<n-1 and q[b+1]<=lim: b+=1
                    out.append((c,f,a,b))
            i=j+1
        else: i+=1
    return out
def lv(x,cols,s,prof,lo=None,hi=None):
    h,l,v=x[:,cols[0]],x[:,cols[1]],x[:,cols[2]]; lo=l.min() if lo is None else lo; hi=h.max() if hi is None else hi; q=suave(perfil(h,l,v,lo,hi),s); st=(hi-lo)/N; return [(lo+(c+.5)*st,f,lo+a*st,lo+(b+1)*st) for c,f,a,b in vales(q,prof)],q,lo,hi
def repete(dias,cols,grid):
    """divide os minutos do dia em pares e ímpares: um LVN verdadeiro aparece nas duas metades"""
    print("  s(% range) fundura | LVN por dia | aparece na outra metade a <=1% do range | desvio mediano %")
    for s,pf in grid:
        n=ok=t=0; dv=[]
        for x in dias:
            lo,hi=x[:,cols[1]].min(),x[:,cols[0]].max(); A=lv(x[::2],cols,s*N/100,pf,lo,hi)[0]; B=lv(x[1::2],cols,s*N/100,pf*.7,lo,hi)[0]; n+=1; t+=len(lv(x,cols,s*N/100,pf,lo,hi)[0])
            for a in A:
                d=min([abs(a[0]-b[0]) for b in B],default=9e9)/(hi-lo); ok+=d<=.01; dv.append(min(d,1))
        print(f"  {s:4} {pf:4} | {t/n:4.1f} | {100*ok/max(1,len(dv)):5.1f}% | {100*np.median(dv) if dv else 9:.2f}")
def reage(pares,cols,s,pf,nome,rng,fund=None):
    """pares: (dia anterior, sessão de hoje). Primeiro toque: volta b antes de atravessar b? Controlo: níveis ao calhas à mesma distância."""
    R=[]
    for ant,hoje,Rm in pares:
        Z,q,lo,hi=lv(ant,cols,s*N/100,pf); st=(hi-lo)/N; pk=[i for i in range(1,N-1) if q[i]>=q[i-1] and q[i]>q[i+1]]; pk=sorted(pk,key=lambda i:-q[i])[:3]
        o=hoje[0,1]; h,l,c=hoje[:,2],hoje[:,3],hoje[:,4]
        L=[("LVN",z[0],z[1]) for z in Z]+[("HVN",lo+(i+.5)*st,0) for i in pk]+[("acaso",o+rng.choice([-1,1])*abs(z[0]-o)*rng.uniform(.7,1.3),0) for z in Z for _ in range(3) if lo<=o<=hi]
        for n,p,f in L:
            if abs(p-o)<.03*Rm: continue
            s_=1 if p>o else -1; i=np.flatnonzero((h if s_>0 else -l)>=s_*p)
            if not len(i) or i[0]>len(hoje)-5: continue
            i=i[0]; r=[n,f]
            for b in(.08,.15,.25):
                u=np.flatnonzero((h[i:] if s_>0 else -l[i:])>=s_*p+b*Rm); w=np.flatnonzero((l[i+1:] if s_>0 else -h[i+1:])*1<=s_*p-b*Rm); u=u[0] if len(u) else 9999; w=w[0]+1 if len(w) else 9999; r.append(np.nan if u==w else float(w<u))
            j=min(len(c)-1,i+30); r.append(np.mean((h[i:j]>=p-.02*Rm)&(l[i:j]<=p+.02*Rm))); R.append(r)
    R=pd.DataFrame(R,columns="n f b08 b15 b25 perto".split()); print(f"  {nome} s={s} f={pf}")
    for n,g in R.groupby("n"): print(f"    {n:5} n{len(g):6} volta antes de atravessar: 0.08R {100*g.b08.mean():.1f}  0.15R {100*g.b15.mean():.1f}  0.25R {100*g.b25.mean():.1f} (ep {50/len(g)**.5:.1f}) | tempo ao pé na meia hora seguinte {100*g.perto.mean():.1f}%")
    g=R[R.n=="LVN"]; t=pd.qcut(g.f,3,duplicates="drop"); print("    por fundura",[(str(w),round(100*g.b15[t==w].mean(),1),int((t==w).sum())) for w in t.cat.categories]); return R
if __name__=="__main__":
    rng=np.random.default_rng(1); G=[(s,p) for s in(.5,1,1.5,2,3) for p in(.15,.3,.5)]
    import yfinance as yf
    def yh(iv,per):
        L=[]
        if iv=="1m":
            e=pd.Timestamp.now(tz="UTC").normalize()+pd.Timedelta(days=1)
            for k in range(4):
                a=yf.download("NQ=F",start=(e-pd.Timedelta(days=7)).strftime("%Y-%m-%d"),end=e.strftime("%Y-%m-%d"),interval="1m",progress=False,auto_adjust=False); L.append(a); e-=pd.Timedelta(days=7)
        else: L=[yf.download("NQ=F",period=per,interval=iv,progress=False,auto_adjust=False)]
        d=pd.concat([x for x in L if len(x)]); d.columns=[c[0] if isinstance(c,tuple) else c for c in d.columns]; d=d[~d.index.duplicated()].sort_index().tz_convert("America/New_York"); q=(d.index+pd.Timedelta(hours=6)); m=((q-q.normalize()).total_seconds()//60).astype(int); A=np.column_stack([m,d.Open,d.High,d.Low,d.Close,d.Volume]).astype(float); return {k:A[np.flatnonzero(q.normalize()==k)] for k in q.normalize().unique()}
    for iv,per in(("1m",None),("5m","60d")):
        try: Y=yh(iv,per)
        except Exception as e: print("Yahoo",iv,repr(e)[:200]); continue
        mn=900 if iv=="1m" else 200; K=[k for k in sorted(Y) if len(Y[k])>=mn]; print(f"\n######## Yahoo {iv} com volume: {len(K)} dias {K[0].date() if K else ''} a {K[-1].date() if K else ''}; velas sem volume {100*np.mean([np.mean(Y[k][:,5]==0) for k in K]):.1f}%")
        if iv=="1m":
            Y1=Y; print(" dia todo"); repete([Y[k] for k in K],(2,3,5),G); ny=[Y[k][(Y[k][:,0]>=930)&(Y[k][:,0]<1320)] for k in K]; ny=[x for x in ny if len(x)>350]; print(" só NY"); repete(ny,(2,3,5),G)
            print(" 1m contra 5m e contra só o fecho (dia todo, s=1.5 f=.3): distância mediana e % a menos de 1% do range")
            for nome,fn in(("5m",lambda x:np.array([[g[:,2].max(),g[:,3].min(),g[:,5].sum()] for g in np.split(x,np.flatnonzero(np.diff(x[:,0]//5))+1)])),("15m",lambda x:np.array([[g[:,2].max(),g[:,3].min(),g[:,5].sum()] for g in np.split(x,np.flatnonzero(np.diff(x[:,0]//15))+1)])),("fecho",lambda x:np.column_stack([x[:,4],x[:,4],x[:,5]])),("tempo",lambda x:np.column_stack([x[:,2],x[:,3],np.ones(len(x))]))):
                d=[]
                for k in K:
                    x=Y[k]; lo,hi=x[:,3].min(),x[:,2].max(); A=lv(x,(2,3,5),1.5*N/100,.3,lo,hi)[0]; B=lv(fn(x),(0,1,2),1.5*N/100,.2,lo,hi)[0]; d+=[min([abs(a[0]-b[0]) for b in B],default=9e9)/(hi-lo) for a in A]
                print(f"   {nome:6} mediana {100*np.median(d):.2f}%  iguais {100*np.mean(np.array(d)<=.01):.0f}%  n {len(d)}")
        P=[]
        for a,b in zip(K,K[1:]):
            t=Y[b]; t=t[(t[:,0]>=930)&(t[:,0]<1320)]; 
            if len(t)>(350 if iv=="1m" else 70): P.append((Y[a],t,Y[a][:,2].max()-Y[a][:,3].min()))
        reage(P,(2,3,5),1.5,.3,"dia todo -> NY",rng)
    print(round(time.time()-T0),"s",flush=True)
    from data import minutes,days
    D=days(minutes()); K=[k for k in sorted(D) if len(D[k])>900]; D={k:np.column_stack([D[k],np.ones(len(D[k]))]) for k in K}; print("\n######## 15 anos, tempo por preço",len(K)); repete([D[k] for k in K[::12]],(2,3,5),[(s,p) for s in(1,1.5,2) for p in(.3,.5)])
    rg=pd.Series({k:D[k][:,2].max()-D[k][:,3].min() for k in K}).rolling(10).mean()
    for nome,f in(("dia todo -> NY",lambda x:x),("só NY -> NY",lambda x:x[(x[:,0]>=930)&(x[:,0]<1320)])):
        P=[]
        for a,b in zip(K[10:],K[11:]):
            t=f(D[a]); h=D[b][(D[b][:,0]>=930)&(D[b][:,0]<1320)]
            if len(t)>300 and len(h)>300: P.append((t,h,rg[a]))
        for s,pf in((1.5,.3),(1.5,.5)): reage(P,(2,3,5),s,pf,nome,rng)
    print(round(time.time()-T0),"s")
