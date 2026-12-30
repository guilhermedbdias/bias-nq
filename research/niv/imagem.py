"""Dois dias dele com o NQ verdadeiro, desenhados como o indicador os mostra."""
import sys,os; sys.path[:0]=[os.path.dirname(os.path.dirname(os.path.abspath(__file__))),os.path.dirname(os.path.abspath(__file__))]
from ref import *; from data import days
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
plt.rcParams.update({"font.family":"DejaVu Sans","font.size":11}); y5=days(pd.read_pickle("cache/nq5m.pkl")); y1=days(pd.read_pickle("cache/nq1m.pkl")); Rg={k:a[:,2].max()-a[:,3].min() for k,a in y5.items() if len(a)>=180}
f=lambda p:"<1%" if p<.005 else ">99%" if p>.995 else f"{int(np.floor(100*p+.5))}%"
def painel(ax,dd,se,a,b,tit):
    k=pd.Timestamp(dd); A=y1[k]; V=np.mean([Rg[q] for q in sorted(Rg) if q<k][-10:]); O={c:o for c,o in dia(A,V,3,.01).items() if c[0]==se}; F=FI[se]; X=A[(A[:,0]>=a)&(A[:,0]<b)]; g=(X[:,0]//5).astype(int); pr=[]
    for q in np.unique(g):
        z=X[g==q]; o,h,l,c=z[0,1],z[:,2].max(),z[:,3].min(),z[-1,4]; pr+=[h,l]; x=q*5+2.5; up=c>=o; ax.plot([x,x],[l,h],color="#6b7280",lw=.9,zorder=2); ax.add_patch(plt.Rectangle((x-1.8,min(o,c)),3.6,max(abs(c-o),.6),fc="#ffffff" if up else "#3f4652",ec="#6b7280" if up else "#3f4652",lw=.9,zorder=3))
    lo,hi=min(pr),max(pr); L=[]
    print(dd,"range médio",round(V,1),"maior perna das 9:30",perna(A,930 if se==0 else 1170,F))
    for (s_,s,t),(p,T,an,fi,nn,q) in sorted(O.items(),key=lambda z:z[1][0]):
        x2=(q if q else F); print("  ","high" if s>0 else "low",hh(t),p,"conta das",hh(T),"antes",f(an),"fim",f(fi),"sem",f(nn),"tirado "+hh(q) if q else "ficou")
        if lo-40<p<hi+40: ax.plot([max(t,a),x2],[p,p],color="#000",lw=1,zorder=4,solid_capstyle="butt"); ax.text(x2+1.5,p,f(an),fontsize=12,fontweight="bold",fontstyle="italic",va="center",ha="left",color="#000",zorder=6,bbox=dict(fc="#fff",ec="none",pad=.6,alpha=.75)); pr.append(p)
    ax.axvline(930 if se==0 else 1170,color="#c7cbd1",lw=.8,ls=(0,(3,3)),zorder=1); ax.set_xlim(a-2,b+4); m=(max(pr)-min(pr))*.05; ax.set_ylim(min(pr)-m,max(pr)+m); tk=np.arange(np.ceil(a/30)*30,b+1,30); ax.set_xticks(tk); ax.set_xticklabels([hh(t).lstrip("0") for t in tk]); ax.yaxis.tick_right(); ax.yaxis.set_major_formatter(lambda v,_:f"{v:,.0f}".replace(","," ")); ax.tick_params(length=0,colors="#6b7280",labelsize=10); [sp.set_visible(False) for sp in ax.spines.values()]; ax.set_title(tit,loc="left",fontsize=13,fontweight="bold",color="#111",pad=10)
fig,ax=plt.subplots(1,2,figsize=(15,7.4),dpi=150,facecolor="#fff"); painel(ax[0],"2026-12-29",0,M(6,30),M(11,25),"29 dez, NY AM"); painel(ax[1],"2026-12-30",0,M(4,55),M(11,25),"30 dez, NY AM")
fig.text(.012,.018,"NQ, 5 minutos, horas de Nova Iorque. Cada %: hipótese de ser tirado antes, se o main move for para o outro lado. A linha acaba onde foi tirado, ou às 11:00 se ficou.",fontsize=10.5,color="#6b7280"); plt.tight_layout(rect=(0,.04,1,1),w_pad=3); plt.savefig("niv/exemplo.png",facecolor="#fff")
