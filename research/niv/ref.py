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
def dia(A,V,maxn=3,junta=.01,ate9=True):
    """o que o indicador deve mostrar: {(ses,lado,minuto): (preço, minuto da conta, antes, fim, sem, minuto em que foi tirado)}"""
    N=[x for x in niveis(A) if x[4]>=20 and x[0]>=660]; O={}; m=A[:,0]
    for se in(0,1):
        VS={}
        for T in range(IN[se],FI[se]):
            i=np.searchsorted(m,T-1)
            if i>=len(m) or m[i]!=T-1 or i+1<=200: continue
            k=comum(A,T,se,V); al=[]
            for t,s,p,q,f,ti in N:
                if t>=DE[se] and np.searchsorted(m,t)+R<=i and q>=T: al.append((t,s,p,q,max(0,s*(p-k["P"]))/V))
            if not al: continue
            nn=sem(k,[(s,som(W["tk"],k,d)) for t,s,p,q,d in al]); cont=lambda x:(x[2],T,float(sg(som(W["volta"],k,x[4]))),float(sg(som(W["tk"],k,x[4]))),nn,x[3] if x[3]<FI[se] else None); vivos={(x[1],int(x[0])):x for x in al}
            for s in(1,-1):
                g=[]
                for x in sorted([a for a in al if a[1]==s and (se==1 or a[0]<=930 or not ate9)],key=lambda a:s*a[2]):
                    if len(g)<maxn and (not g or s*(x[2]-g[-1][2])>junta*V): g.append(x)
                for x in g:
                    if not any(c[0]==s and c in vivos and abs(o[0]-x[2])<=junta*V for c,o in VS.items()): VS[(s,int(x[0]))]=cont(x)
            if T==FX[se]:
                for c in VS:
                    if c in vivos: VS[c]=cont(vivos[c])
        O.update({(se,*c):o for c,o in VS.items()})
    return O
