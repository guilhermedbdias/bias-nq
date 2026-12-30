import sys,os; sys.path[:0]=[os.path.dirname(os.path.dirname(os.path.abspath(__file__))),os.path.dirname(os.path.abspath(__file__))]
from etbase import *
import json,warnings; warnings.simplefilter("ignore")
def dia(j):
    k=K[j]; rng=np.random.default_rng(j); O=[]
    for r in eventos(D[k],("vela",)):
        r["d"]=k; r["rm"]=RM[k]
        if r["tf"]:
            Z=Pa if r["lado"]<0 else Pb; r.update(zip(COL,mede(Z[k],r["te"],1.,r))); q=[]
            for _ in range(12):
                g=j
                while g==j: g=int(np.clip(j+rng.integers(-120,121),0,len(K)-1))
                q.append(mede(Z[K[g]],r["te"],RM[K[g]]/RM[k],r))
            q=np.array(q,float); v=q[:,::2]; g=q[:,1::2]; r.update({f"x{c}":x for c,x in zip(COL[::2],np.where(np.isnan(g),np.nan,v==1).mean(0) if False else np.nanmean(np.where(np.isnan(g),np.nan,v==1),0))}); r.update({f"x{c}":x for c,x in zip(COL[1::2],np.nanmean(g,0))})
            for a in COL[::2]: r[a]=np.nan if np.isnan(r["g"+a[1:]]) else float(r[a]==1)   # % de todos os trades, não só dos que fecharam
        O.append(r)
    return O
def yh(iv,per=None):
    import yfinance as yf; L=[]
    if per: L=[yf.download("NQ=F",period=per,interval=iv,prepost=True,progress=False,auto_adjust=False)]
    else:
        e=pd.Timestamp.now(tz="UTC").normalize()+pd.Timedelta(days=1)
        for _ in range(4): L.append(yf.download("NQ=F",start=(e-pd.Timedelta(days=7)).strftime("%Y-%m-%d"),end=e.strftime("%Y-%m-%d"),interval=iv,prepost=True,progress=False,auto_adjust=False)); e-=pd.Timedelta(days=7)
        if not any(map(len,L)): L=[yf.download("NQ=F",period="7d",interval=iv,prepost=True,progress=False,auto_adjust=False)]
    y=pd.concat([x for x in L if len(x)]); y.columns=[c[0] if isinstance(c,tuple) else c for c in y.columns]; y=y[~y.index.duplicated()].sort_index().tz_convert("America/New_York").rename(columns=dict(Open="o",High="h",Low="l",Close="c"))[["o","h","l","c"]].dropna(); return days(y)
if __name__=="__main__":
    t=time.time()
    with Pool() as p: R=pd.DataFrame([r for L in p.imap(dia,range(len(K)),chunksize=40) for r in L])
    C=pd.read_csv("ciclos.csv.gz",parse_dates=["d"]); C["lado"]=C.s; q=R[R.tf>0].merge(C[["d","lado","P","prot","rb","z4","t4","hold"]],on=["d","lado"],how="left"); N=len(K); ini=max(K[0],C.d.min()); print("dias",N,K[0].date(),K[-1].date(),"ciclos",C.d.min().date(),C.d.max().date(),round(time.time()-t),"s")
    sg=-q.lado; Pp=q.P*sg   # preço do protegido no sentido short
    q["livre"]=(q.w==1)&(q.ext<q.topo-1e-9); q["tirou"]=(q.w==1)&~q.livre; q["igual"]=(q.w==1)&(q.prot.astype(str)=="True")&(q.H<Pp-1e-9)&(q.ext<Pp-1e-9); q["ob"]=q.igual&(q.z4.astype(str)=="True"); q["tend"]=q.igual&(q.t4.astype(str)=="True")
    pc=lambda x:f"{100*np.nanmean(x):5.1f}"; S=R[R.tf==0]
    CS=("s1","s2","s3","c1","c2","c3","so","co","sn","cn")
    for nm,m in(("todos",q.w>=0),("depois 9:30",q.w==1),("9:30, extremo da noite por tirar",q.livre),("9:30, já tirou o extremo da noite",(q.w==1)&~q.livre),("  tirou 2011-14",q.tirou&(q.d<"2015")),("  tirou 2015-18",q.tirou&(q.d>="2015")&(q.d<"2019")),("  tirou 2019-22",q.tirou&(q.d>="2019")&(q.d<"2023")),("  tirou 2023+",q.tirou&(q.d>="2023")),("  tirou short",q.tirou&(q.lado<0)),("  tirou long",q.tirou&(q.lado>0)),("COMO O EXEMPLO (protegido)",q.igual),("  2011-18",q.igual&(q.d<"2019")),("  2019+",q.igual&(q.d>="2019")),("  2023+",q.igual&(q.d>="2023")),("exemplo + OB 4H",q.ob),("exemplo + 4H a favor",q.tend),("exemplo short",q.igual&(q.lado<0)),("exemplo long",q.igual&(q.lado>0))):
        print("\n--",nm)
        for n in TF:
            g=q[m&(q.tf==n)]
            if len(g)<20: print("  ",n,len(g)); continue
            print(f"  {n}m n {len(g):5}",*[f"{c} {pc(g['v'+c])}/{pc(g['xv'+c])} {np.nanmean(g['g'+c]):+.2f}/{np.nanmean(g['xg'+c]):+.2f} |" for c in("s2","c2","c3","so","sn","cn")],"ep",round(100*.5/len(g)**.5,1))
    J={"n_dias":N,"de":str(K[0].date()),"ate":str(K[-1].date()),"sweeps":{},"t":{},"stop":{}}
    for w in(0,1,2): s=S if w==2 else S[S.w==w]; J["sweeps"][w]=[len(s),int(s.d.nunique())]
    q["fv"]=q.corpo/q.rm; q["forte"]=q.fv>q.tf.map({n:q[q.tf==n].fv.quantile(2/3) for n in TF})
    CASO={"tudo":q.w>=0,"forte":q.forte,"antes":q.w==0,"depois":q.w==1,"tirou":q.tirou,"igual":q.igual}
    for cn_,m in CASO.items():
        for y in("2010","2019","2023"):
            g=q[m&(q.d>=y)]; L=[]
            for n in TF:
                h=g[g.tf==n]; L.append([len(h),int(h.d.nunique())]+[[round(100*np.nanmean(h["v"+c]),1),round(100*np.nanmean(h["xv"+c]),1),round(float(np.nanmean(h["g"+c])),2),round(float(np.nanmean(h["xg"+c])),2)] for c in CS])
            J["t"][cn_+y]=L
    J["cs"]=CS; J["lado"]={ld:[[len(h),round(100*np.nanmean(h.vc2),1),round(100*np.nanmean(h.vso),1)] for n in TF for h in[q[(q.tf==n)&(q.lado==(-1 if ld=="short" else 1))]]] for ld in("short","long")}
    q["fv"]=q.corpo/q.rm; J["forca"]={}; hj=np.mean([RM[k] for k in K[-20:]]); print("\ndia médio agora",round(hj))
    for n in TF:
        h=q[q.tf==n]; a,b=h.fv.quantile([1/3,2/3]); J["forca"][n]=[round(a,3),round(b,3),round(a*hj),round(b*hj)]
        for y0,y1 in(("2010","2027"),("2010","2015"),("2015","2019"),("2019","2023"),("2023","2027")):
            L=[]
            for nm,m in(("fraca",h.fv<=a),("média",(h.fv>a)&(h.fv<=b)),("forte",h.fv>b)):
                g=h[m&(h.d>=y0)&(h.d<y1)]; L.append(f"{nm} n{len(g)} "+" ".join(f"{c} {pc(g['v'+c])}/{pc(g['xv'+c])} {np.nanmean(g['g'+c]):+.2f}" for c in("c2","s2","so")))
                if y0=="2010" and y1=="2027": J["forca"][n].append([len(g)]+[round(100*np.nanmean(g[p+c]),1) for c in("c2","so") for p in("v","xv")]+[round(float(np.nanmean(g["gc2"])),2)])
            print(f"  {n}m {y0}-{y1} corte {a:.3f} {b:.3f} = {a*hj:.0f} e {b*hj:.0f} pts |"," | ".join(L))
    for y0,y1 in(("2010","2019"),("2019","2027")):
        for nm,m in(("tirou+forte",q.tirou),("por tirar+forte",q.livre)):
            for n in TF: g=q[m&(q.tf==n)&(q.fv>J["forca"][n][1])&(q.d>=y0)&(q.d<y1)]; print("  ",y0,nm,n,len(g),*[f"{c} {pc(g['v'+c])}/{pc(g['xv'+c])} {np.nanmean(g['g'+c]):+.2f}" for c in("c2","s2","so")])
    u=q[q.d>=K[-250]]
    for n in TF: h=u[(u.tf==n)&(u.w==1)]; J["stop"][n]=[round(h.ds.median()),round(h.dc.median()),len(h)]; h=u[u.tf==n]; print("últimos 250 dias",n,"ET",len(h),"dias",h.d.nunique(),"stop",J["stop"][n])
    a=q.groupby([q.d.dt.year,"tf"]).size().unstack(); print(a.to_string()); J["ano"]={int(i):[int(v) for v in r] for i,r in zip(a.index,a.values)}
    # primeiro a dar entrada e o que custa esperar
    z=q.pivot_table(index=["d","lado","w"],columns="tf",values=["te","ent","gs2","vso"]); al=len(z); tr3=z.te.notna().all(axis=1); J["tres"]=[int(tr3.sum()),al]; y=z[tr3]; J["espera"]=[round((y.te[n]-y.te[2]).mean(),1) for n in(3,5)]; print("três",J["tres"],"espera",J["espera"],"primeiro:",{n:round(100*(z.te[n]==z.te.min(axis=1)).mean(),1) for n in TF},"só 2m",int((z.te[2].notna()&z.te[3].isna()&z.te[5].isna()).sum()))
    f=lambda t:f"{int((t+1080)//60%24):02d}:{int((t+1080)%60):02d}"
    try:
        Y=yh("1m"); print("Yahoo 1m",min(Y).date(),max(Y).date()); U=[]
        for d,A in sorted(Y.items()):
            if len(A)<900: continue
            Z=A[A[:,0]<FIM]
            for r in eventos(A,("vela",)):
                if not r["tf"]: U.append([str(d.date()),r["lado"],f(r["ts"]),["","",""],["","",""],r["w"]]); continue
                m=dict(zip(COL,mede(Z if r["lado"]<0 else espelho(Z),r["te"],1.,r))); i=TF.index(r["tf"]); U[-1][3][i]=f(r["te"]); U[-1][4][i]=1 if m["vso"]==1 else 0 if m["vso"]==0 else 2
                if str(d.date()) in("2026-12-21","2026-12-29"): print(d.date(),"short" if r["lado"]<0 else "long","sweep",f(r["ts"]),"nivel",abs(r["H"]),f"ET{r['tf']}m",f(r["te"]),"ent",abs(r["ent"]),"stop sweep +",round(r["ds"],2),"corpo +",round(r["dc"],2),"outro lado",round(r["do"],2),"noite",round(r["dn"],2),"so",m["vso"],"c2",m["vc2"],"cn",m["vcn"])
        J["ult"]=U
        for u in U[-24:]: print(u)
    except Exception as x: print("Yahoo 1m",repr(x)[:200])
    for iv,n in(("2m",2),("5m",5)):
        try:
            Y=yh(iv,"60d"); ig=[0,0,0]
            for d in sorted(Y):
                if d not in RM or len(Y[d])<900/n: continue
                a={(r["lado"],r["w"]):r["te"] for r in eventos(Y[d],("vela",),(n,),n) if r["tf"]}; h=q[(q.d==d)&(q.tf==n)]; b={(x.lado,x.w):x.te for x in h.itertuples()}; ig[0]+=len(set(a)|set(b)); ig[1]+=len(set(a)&set(b)); ig[2]+=sum(a[v]==b[v] for v in set(a)&set(b))
            print("NQ futuro contra CFD",iv,"casos",ig[0],"nos dois",ig[1],"à mesma hora",ig[2])
        except Exception as x: print(iv,repr(x)[:200])
    J["dias_igual"]=int(q[q.igual].d.nunique()); json.dump(J,open("et/et.json","w"),separators=(",",":")); print(round(time.time()-t),"s")
