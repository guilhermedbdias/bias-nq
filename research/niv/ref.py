"""O mesmo que o indicador faz, em Python: que níveis mostra e com que %."""
import sys,json,os,warnings; warnings.simplefilter("ignore")
from base import *
W=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"final2.json"))); TB={int(k):{c:np.array(v,float) for c,v in t.items()} for k,t in W["tab"].items()}; FI={0:1020,1:1320}; sg=lambda v:1/(1+np.exp(-v)); IN={0:870,1:1170}; FX={0:930,1:1170}; DE={0:660,1:930}
def comum(A,T,se,V):
    m,o,H,L,C=A.T; i=np.searchsorted(m,T); dc=np.r_[0,np.diff(C)]; r=lambda z:np.sqrt((dc[max(np.searchsorted(m,T-z),1):i]**2).sum())/V; t=TB[se]; f=min(1,(FI[se]-T)/15)**.5; it=lambda c:np.interp(T,t["T"],t[c]); ab=float(np.clip((935-T)/5,0,1)) if se==0 else 0.
    return dict(P=C[i-1],s=it("s")*f,x=np.log(r(60)/it("r60")+.05),y=np.log(r(15)/it("r15")+.05),on=np.log((H[:i].max()-L[:i].min())/V/it("on")),u=(FI[se]-T)/150,ab=ab,a3=ab*float(np.clip((T-915)/15,0,1)),se=se)
def som(w,k,d):
    z=d/k["s"]; lz=np.log(z+.05); m=min(z,4); u,x,y,ab=k["u"],k["x"],k["y"],k["ab"]; return float(np.dot([lz,z,m*m,x,y,k["on"],u,u*lz,u*m,k["se"],u*k["se"],x*lz,y*lz,ab,ab*lz,ab*m,ab*u],w["w"])+w["b"])
def sem(k,ls):
    a=max([np.clip(x,-5,5) for s,x in ls if s>0],default=-5); b=max([np.clip(x,-5,5) for s,x in ls if s<0],default=-5); m1=max(a,b); u,se,ab,a3=k["u"],k["se"],k["ab"],k["a3"]; h=[m1,min(a,b),u,se,u*se,np.log(sg(-a)*sg(-b)+1e-4),ab,ab*u,ab*m1,a3,a3*m1]; return float(sg(np.dot(h,W["nada"]["w"])+W["nada"]["b"]))
def dia(A,V,maxn=6,junta=0.):
    """o que o indicador deve mostrar: {(ses,lado,minuto): (preço, minuto da conta, antes, fim, sem, minuto em que foi tirado)}"""
    N=[x for x in niveis(A) if x[4]>=20 and x[0]>=660]; O={}
    for se in(0,1):
        for T in range(IN[se],FI[se]):
            m=A[:,0]; i=np.searchsorted(m,T-1)
            if i>=len(m) or m[i]!=T-1 or i+1<=200: continue
            k=comum(A,T,se,V); al=[]
            for t,s,p,q,f,ti in N:
                j=np.searchsorted(m,t)
                if t>=DE[se] and j+R<=i and q>=T: al.append((t,s,p,q,max(0,s*(p-k["P"]))/V))
            if not al: continue
            nn=sem(k,[(s,som(W["tk"],k,d)) for t,s,p,q,d in al])
            for s in(1,-1):
                g=[]
                for x in sorted([a for a in al if a[1]==s],key=lambda a:s*a[2]):
                    if not g or s*(x[2]-g[-1][2])>junta*V: g.append(x)
                for t,_,p,q,d in g[:maxn]:
                    c=(se,s,int(t))
                    if c not in O or T==FX[se]: O[c]=(p,T,float(sg(som(W["volta"],k,d))),float(sg(som(W["tk"],k,d))),nn,q if q<FI[se] else None)
    return O
