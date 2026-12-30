import sys,os; sys.path[:0]=[os.path.dirname(os.path.dirname(os.path.abspath(__file__))),os.path.dirname(os.path.abspath(__file__))]
import numpy as np,pandas as pd; np.set_printoptions(legacy='1.25')
from scipy.stats import norm
import rev; from data import minutes,days
def corre(nome,D,s0,s1,mn,ny,QU,QN):
    print("\n####",nome); F,P,c,b=rev.sess(D,s0,s1,mn,ny,None); n5=(s1-s0)//5; B={}; V={1:[],-1:[]}
    for k in F.index:
        x=P[k]; i=((x[:,0]-s0)//5).astype(int); o=x[0,1]; e=F.E[k]*o; c=np.full(n5,np.nan); h=np.full(n5,-np.inf); l=np.full(n5,np.inf); np.maximum.at(h,i,x[:,2]); np.minimum.at(l,i,x[:,3]); c[i]=x[:,4]; c=pd.Series(c).ffill().fillna(o).values; h=np.where(np.isfinite(h),h,c); l=np.where(np.isfinite(l),l,c); B[k]=((h-o)/e,(l-o)/e,(c-o)/e)
        if k<pd.Timestamp("2019"): V[1].append(np.diff(np.r_[0,B[k][2]])**2)
    v=np.mean(V[1],0); vr=np.r_[np.cumsum(v[::-1])[::-1],0]; no=np.arange(0,n5+1,3); print("  nós de 15 min (variância que falta):",[round(float(q),4) for q in vr[no]]); vi=np.interp(np.arange(n5+1),no,vr[no]); print("  erro interpolação",round(float(np.abs(np.sqrt(vi)-np.sqrt(vr)).max()),4))
    R=[]
    for k in F.index:
        h,l,c=B[k]
        for s,H,C in((1,h,c),(-1,-l,-c)):
            M=np.maximum.accumulate(H); j=np.arange(5,n5-3,3 if ny else 6); R.append(pd.DataFrame(dict(d=k,s=s,j=j,x=M[j]-C[j],C=C[j],vr=vi[j+1],y=(M[j]>=M[-1]-1e-9)*1.,fin=M[-1],M=M[j])))
    R=pd.concat(R); tr=R[R.d<"2019"]; te=R[R.d>="2019"]; p=lambda g,k:(2*norm.cdf(g.x/(k*np.sqrt(g.vr)))-1).clip(.005,.995); ll=lambda p,y:-(y*np.log(p)+(1-y)*np.log(1-p)).mean(); KS={}
    for s in(1,-1):
        g=tr[tr.s==s]; ks=np.arange(.7,1.2,.025); KS[s]=float(ks[np.argmin([ll(p(g,k),g.y) for k in ks])]); t=te[te.s==s]; q=np.asarray(p(t,KS[s])); w=np.digitize(q,[.1,.3,.5,.7,.8,.9]); print(f"  lado {s:+d}: k={KS[s]:.3f} calibração 2019+",[(round(100*q[w==a].mean()),round(100*t.y.values[w==a].mean())) for a in range(7) if (w==a).any()])
        for a in(.5,.2,.1):
            x=t.C+KS[s]*np.sqrt(t.vr)*norm.ppf(1-a/2); u=x>t.M; print(f"    ainda pode passar de x com {a}: aconteceu {100*(t.fin[u]>x[u]).mean():.1f}%",end="")
        print()
    A=[]
    for k in F.index:
        h,l,c=B[k]
        for s,H,C,qz in((1,h,c,QU),(-1,-l,-c,QN)):
            M=np.maximum.accumulate(H); fin=M[-1]; sg=KS[s]*np.sqrt(vi[1:]); P_=np.where(sg>0,2*norm.cdf((M-C)/np.maximum(sg,1e-6))-1,1)
            for zi,z in enumerate(qz):
                t=np.flatnonzero(M>=z)
                if not len(t): continue
                for lim in(.7,.8,.9):
                    w=np.flatnonzero(P_[t[0]:n5-6]>=lim)
                    if len(w): j=t[0]+w[0]; A.append((k,s,zi,lim,j,M[j]>=fin-1e-9,M[j]-C[j]))
    A=pd.DataFrame(A,columns="d s z lim j ok dist".split())
    for lim in(.7,.8,.9):
        print(f"  aviso {lim}:",[(f"zona{z} {'cima' if s>0 else 'baixo'}",len(g),f"{100*g.ok.mean():.0f}%",f"2019+ {100*g[g.d>='2019'].ok.mean():.0f}% (n{(g.d>='2019').sum()})",f"hora med {int(g.j.median()*5)}min") for (z,s),g in A[A.lim==lim].groupby(["z","s"])]); print("    dias com aviso por ano",round(A[(A.lim==lim)&(A.z==0)].groupby("d").size().shape[0]/len(F)*250))
D=days(minutes()); corre("NY",D,930,1320,300,True,[.651,.806,1.027],[.704,.913,1.292]); corre("DIA",D,0,1380,900,False,[.670,.849,1.103],[.678,.897,1.294])
