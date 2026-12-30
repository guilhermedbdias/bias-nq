import sys,os,time; sys.path[:0]=[os.path.dirname(os.path.dirname(os.path.abspath(__file__))),os.path.dirname(os.path.abspath(__file__))]
import numpy as np,pandas as pd; np.set_printoptions(legacy='1.25')
from scipy.stats import norm
import rev; from data import minutes,days
def corre(nome,D,s0,s1,mn,ny,QU,QN):
    print("\n####",nome); F,P,c,b=rev.sess(D,s0,s1,mn,ny,None); n5=(s1-s0)//5; B={}; V=[]
    for k in F.index:
        x=P[k]; i=((x[:,0]-s0)//5).astype(int); o=x[0,1]; e=F.E[k]*o; c=np.full(n5,np.nan); h=np.full(n5,-np.inf); l=np.full(n5,np.inf); np.maximum.at(h,i,x[:,2]); np.minimum.at(l,i,x[:,3]); c[i]=x[:,4]; c=pd.Series(c).ffill().fillna(o).values; h=np.where(np.isfinite(h),h,c); l=np.where(np.isfinite(l),l,c); B[k]=((h-o)/e,(l-o)/e,(c-o)/e)
        if k<pd.Timestamp("2019"): V.append(np.diff(np.r_[0,B[k][2]])**2)
    v=np.mean(V,0); vr=np.r_[np.cumsum(v[::-1])[::-1],0]     # vr[i] = variância que falta no início da vela i
    st=6; print("  falta no início de cada meia hora:",[round(float(q),4) for q in vr[::st]]); vi=np.interp(np.arange(n5+1),np.arange(0,n5+1,st),vr[::st]); print("  erro da interpolação",round(float(np.abs(np.sqrt(vi)-np.sqrt(vr)).max()),4), "primeira hora",[round(float(q),3) for q in vr[:13]],"última",[round(float(q),4) for q in vr[-13:]])
    K=.9; R=[]; Q=[]
    for k in F.index:
        h,l,c=B[k]
        for s,H,C,qz in((1,h,c,QU),(-1,-l,-c,QN)):
            M=np.maximum.accumulate(H); fin=M[-1]; sg=K*np.sqrt(vi[1:]); p=np.where(sg>0,2*norm.cdf((M-C)/np.maximum(sg,1e-6))-1,1)
            for zi,z in enumerate(qz):
                t=np.flatnonzero(M>=z)
                if not len(t): continue
                for lim in(.6,.7,.8,.9):
                    w=np.flatnonzero(p[t[0]:n5-6]>=lim)
                    if len(w):
                        j=t[0]+w[0]; R.append((k,s,zi,lim,j,M[j]>=fin-1e-9,(C[j]-C[-1]),M[j]-C[j],(C[j]-C[j:].min()),max(0,fin-C[j])))
            for j in range(5,n5-3,6):
                for a in(.5,.2,.1): x=C[j]+sg[j]*norm.ppf(1-a/2); Q.append((k,j,a,fin>max(x,M[j]), x>M[j]))
    R=pd.DataFrame(R,columns="d s z lim j ok fecho dist favor contra".split())
    for z in range(len(QU)):
        for lim in(.6,.7,.8,.9):
            g=R[(R.z==z)&(R.lim==lim)]; t=g[g.d>="2019"]; print(f"  depois de chegar à zona {z}, 1ª vez que P>={lim}: n{len(g)} aguentou {100*g.ok.mean():.0f}% (2019+ {100*t.ok.mean():.0f}%, n{len(t)}; cima {100*t[t.s>0].ok.mean():.0f} baixo {100*t[t.s<0].ok.mean():.0f}) | até ao fecho a favor {g.fecho.mean():+.3f}E±{g.fecho.std()/len(g)**.5:.3f} (2019+ {t.fecho.mean():+.3f}) | já devolveu {g.dist.median():.2f}E | ainda dá {g.favor.median():.2f}E")
    Q=pd.DataFrame(Q,columns="d j a passou acima".split()); t=Q[(Q.d>="2019")&Q.acima]; print("  até onde ainda pode ir (dito -> passou):",[(a,round(100*g.passou.mean(),1),len(g)) for a,g in t.groupby("a")]); print("   por hora, 20%:",[(int(j),round(100*g.passou.mean())) for j,g in t[t.a==.2].groupby("j")])
if __name__=="__main__":
    D=days(minutes()); corre("NY",D,930,1320,300,True,[.651,.806,1.027],[.704,.913,1.292]); corre("DIA",D,0,1380,900,False,[.670,.849,1.103],[.678,.897,1.294])
