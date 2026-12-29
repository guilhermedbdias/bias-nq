import json,pandas as pd,numpy as np
from sklearn.metrics import roc_auc_score
from base import EV
P='/home/user/bias-nq/model.json'; M=json.load(open(P)); N=json.load(open('grid_novo.json')); fs=json.load(open('fs.json')); V=json.load(open('rth.json')); med=json.load(open('medias.json'))
assert set(N)==set(M['grid'])==set(fs)
for k,g in N.items(): g.pop('qe'); g['fs']=fs[k]
M['grid']=N; M['feats']=['r20','r1','r5','vix','vxn','sofar','mon','fri','v9','v3','ret','fomc','fomc1','nfp']
o=pd.read_pickle('o.pkl'); v=o[o.rh_novo.notna()]; r2=lambda y,p:1-((y-p)**2).sum()/((y-y.mean())**2).sum()
def cal(p,h):
    m=p.notna(); p,h=p[m],h[m]; b=pd.cut(p,np.arange(0,1.01,.1)); return [[round(a,3),round(c,3),float(n)] for a,c,n in zip(p.groupby(b).mean(),h.groupby(b).mean(),p.groupby(b).size())]
M['cal']['touch']=cal(pd.concat([v.th_novo,v.tl_novo]),pd.concat([(v.hr>=v.ph)*1.,(v.lr<=v.pl)*1.]))
s=pd.read_pickle('dia2.pkl'); M['cal']['first']=cal(s.p,s.f)
def ac(k,t): x=s[(s.k==k)&(s.t==t)]; m=np.maximum(x.p,1-x.p)>=.6; return dict(acc=round(float((((x.p>.5)==x.f)[m]).mean()*100),1),n=int(m.sum()))
T=M['tests']; x=v[v.t==925]; T['range_r2']=round(r2(x.y,np.log(x.rh_novo/x.p)),2); print('antes',T['first_on'],T['first_pd'],T['horas'],T['sessao']['agora'])
T['first_on'],T['first_pd']=ac('S',925),ac('P',925); T['horas']={h:ac('S',t)['acc'] for h,t in(('08:00',840),('09:25',925),('10:30',990),('11:30',1050),('12:30',1110))}
z=s[s.t>=930]; m2=np.maximum(z.p,1-z.p); T['sessao']['agora']=[[lo,round(float(m2[m].mean()*100)),round(float(((z.p>.5)==z.f)[m].mean()*100))] for lo in(60,70,80,90) for m in[(m2>=lo/100)&(m2<lo/100+.1)]]; print('agora',T['first_on'],T['first_pd'],T['horas'],T['sessao']['agora'],T['range_r2'])
d=pd.read_pickle('dia.pkl'); d=d[d.t==925]; big,cl=d.k>1.3,d.k<.7; mx,pr=d.pg>=.35,d.pp>=.35; pc=lambda a:round(float(a.mean()*100)); no=~mx&~pr
fed=lambda t,n:(lambda q:round(float(((q.hr-q.lr)/q['q50_'+n]).median()),1))(v[(v.t==t)&(v.fomc==1)])
T['mexe']=dict(n=len(d),r2=round(r2(np.log(d.rng/d.p),np.log(d.md/d.p)),2),dentro=pc((d.rng>=d.lo)&(d.rng<=d.hi)),grande=pc(big),parado=pc(cl),mexido=[int(mx.sum()),pc(big[mx]),pc(cl[mx])],calmo=[int(pr.sum()),pc(big[pr]),pc(cl[pr])],normal=[int(no.sum()),pc(big[no]),pc(cl[no])],fed=[fed(1200,'velho'),fed(1200,'novo')])
print(T['mexe'])
x=o[o.t==925].copy(); D=pd.read_csv('/tmp/claude-0/s/531515820985/scratchpad/res/research/days.csv.gz',parse_dates=['d']).set_index('d'); x['k']=x.d.map(D.h-D.l)/x.R; B,C=x.k>1.3,x.k<.7
def tab(q,lim):
    out=[]; e=[-1e9,*lim,1e9]
    for a,b in zip(e,e[1:]): m=(q>a)&(q<=b); out.append([int(m.sum()),round(float(x.k[m].median()),2),pc(B[m]),pc(C[m])])
    return dict(lim=lim,t=out)
S=dict(noite=tab((x.hs-x.ls)/x.R,[.4,.6,.85,1.2]),vxn=tab(x.p*x.vxn/100/252**.5/x.R,[.8,.95,1.1,1.3]),v9=tab(np.exp(x.v9),[.85,.92,1]),v3=tab(np.exp(x.v3),[.82,.88,.95]),ontem=tab(x.r1/x.R,[.7,1,1.3]),fecho=tab(np.expm1(x.ret)*100,[-1.5,-.5,.5,1.5]),vix=tab(x.vix,[14,17,21,28]))
f=lambda m:[int(m.sum()),round(float(x.k[m].median()),2),pc(B[m]),pc(C[m])]
S['noticia']=dict(fomc=f(x.fomc==1),fomc1=f(x.fomc1==1),nfp=f(x.nfp==1),cpi=f(x.cpi==1),nada=f((x.fomc+x.fomc1+x.nfp+x.cpi)==0))
M['mexe']=dict(rth=V,med=[med[c] for c in('v9','v3','ret','fomc','fomc1','nfp')],sinais=S,base=[pc(B),pc(C)],n=len(x),grande=1.3,parado=.7,ev={k:[d for d in EV['e_'+k] if d>='2026-11-01'] for k in('fomc','nfp','cpi')})
json.dump(M,open(P,'w'),ensure_ascii=False,separators=(',',':')); print({k:v for k,v in S.items()}); print(M['mexe']['ev'],M['mexe']['base'],len(json.dumps(M)))
