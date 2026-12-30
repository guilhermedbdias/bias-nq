"""ET simples, como o Guilherme o marca: a vela de 2, 3 ou 5 minutos que fecha para lá da abertura da última vela contrária.
liq=True: só depois de tirar um high/low recente (o mais alto de 15 minutos, feito desde as 05:00) e com fecho de volta para dentro.
Tudo em sentido short; os de compra vêm espelhados."""
import sys,os; sys.path[:0]=[os.path.dirname(os.path.dirname(os.path.abspath(__file__))),os.path.dirname(os.path.abspath(__file__))]
import numpy as np,pandas as pd
from et import velas,espelho,M,FIM,TF
A0,A1=M(8,30),M(11)
PV=7
def pivots(P,z=None):
    """high de 15 minutos: nenhum minuto dos 7 antes nem dos 7 depois é mais alto. Só conta depois de confirmado."""
    z=z or PV; P=P[P[:,0]>=M(4,30)]; m,h=P[:,0],P[:,2]; N=len(h)
    if N<2*z+1: return []
    W=np.lib.stride_tricks.sliding_window_view(h,2*z+1); c=h[z:N-z]; ok=(c>=W[:,:z].max(1))&(c>W[:,z+1:].max(1))&(m[z:N-z]>=M(5))
    return [(m[i+2*z]+1,h[i+z],m[i+z]) for i in np.flatnonzero(ok)]
def ets(A,n,liq=True):
    R=[]
    for lado in(-1,1):
        P=A if lado<0 else espelho(A); P=P[P[:,0]<FIM]; m=P[:,0]
        if ((m>=M(5))&(m<A0)).sum()<120 or ((m>=A0)&(m<A1)).sum()<90: continue
        s,o,h,l,c=velas(P[m>=M(4)],n); pv=pivots(P); vivo=[True]*len(pv); arm=False; e=-1; lvl=np.nan; ts=0; feito=-1; op=P[np.searchsorted(m,A0),1]
        for k in range(1,len(s)):
            if s[k]+n>A1: break
            fora=s[k]<A0; tirou=[]
            for i,(t,p,_) in enumerate(pv):
                if vivo[i] and t<=s[k] and h[k]>p: vivo[i]=False; tirou.append(p)
            if fora: continue
            if tirou:
                if not arm: arm=True; e=k; ts=s[k]
                lvl=max(tirou) if not e<k or np.isnan(lvl) else max(lvl,*tirou)
            if not liq: e=k; arm=True; lvl=np.inf
            if not arm: continue
            if h[k]>=h[e]: e=k
            j=e
            while j>=0 and not(c[j]>o[j] and j<k): j-=1
            if j<0 or j==feito: continue
            if c[k]<o[j] and c[k]<o[k] and c[k]<lvl:
                te=s[k]+n; i=np.searchsorted(m,te)
                if i>=len(P)-30: break
                x=max(h[j:k+1].max(),h[e]); d=P[(m>=M(5))&(m<s[e])]; b=max(o[j:k+1].max(),c[j:k+1].max())
                R.append(dict(lado=lado,tf=n,ts=s[e],te=te,ent=P[i,1],lvl=lvl,ext=x,dp=x+.25-P[i,1],dc=b+.25-P[i,1],corpo=o[k]-c[k],fora=bool(h[e]>d[:,2].max()),favor=bool(P[i,1]<op),abre=bool(s[e]+n>M(9,30))))
                feito=j; arm=False; lvl=np.nan
    return sorted(R,key=lambda r:r["te"])
ALV=(1,2,3,5)
def mede(P,te,s25,dp,u):
    """P em sentido short. s25: 25 pontos de hoje na escala do dia; dp: até ao pavio; u: 1 ponto de hoje. Devolve tudo em pontos de hoje."""
    i=np.searchsorted(P[:,0],te)
    if i>=len(P)-30: return [np.nan]*NC
    ent=P[i,1]; H=P[i:,2]; L=P[i:,3]; O=[]; N=len(H); mf=ent-np.minimum.accumulate(L)
    for d in(s25,dp):
        if d<=0: O+=[np.nan]*(2*len(ALV)+1); continue
        a=np.flatnonzero(H>=ent+d); x=a[0] if len(a) else N
        for r in ALV:
            b=np.flatnonzero(L<=ent-r*d); y=b[0] if len(b) else N
            O+=[1.,r-u/d] if y<x else [0.,-1-u/d] if x<N else [0.,(ent-P[-1,4]-u)/d]
        O.append((mf[x-1] if x>0 else 0.)/u)
    for q in(30,60):
        z=min(q,N); O+=[mf[z-1]/u,(np.maximum.accumulate(H)[z-1]-ent)/u,(ent-P[i+z-1,4])/u]
    return O
COL=[f"{x}{a}{r}" for a in("f","p") for r in ALV for x in("v","g")]; COL=COL[:8]+["mf"]+COL[8:]+["mp"]+[f"{x}{q}" for q in(30,60) for x in("fav","con","fim")]; NC=len(COL)
hh=lambda t:f"{int((t+1080)//60%24):02d}:{int((t+1080)%60):02d}"
if __name__=="__main__":
    for f in sys.argv[1:]:
        A=np.load(f); A=A[A[:,0]<FIM]; print(f)
        for n in TF:
            print(" todas as velas contrárias",n,"m:",len(ets(A,n,False)))
            for r in ets(A,n):
                q=dict(zip(COL,mede(A if r["lado"]<0 else espelho(A),r["te"],25.,r["dp"],1.))); print("  ET",n,"short" if r["lado"]<0 else "long ","tirou na vela das",hh(r["ts"]),"entra",hh(r["te"]),abs(r["ent"]),"nível",abs(r["lvl"]),"pavio",round(r["dp"],2),"extremo" if r["fora"] else "interno","a favor" if r["favor"] else "contra","| 25pts: 1R 2R 3R 5R",[int(q[f"vf{z}"]) for z in ALV],"andou",q["mf"],"| pavio",[int(q[f"vp{z}"]) for z in ALV] if r["dp"]>0 else "","andou",q["mp"])
