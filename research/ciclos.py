"""Ciclos AMD: o que o NQ faz em Nova Iorque quando a noite deixou um máximo ou mínimo protegido.
Tudo o que define o dia é conhecido às 09:30 NY. Minutos contados desde as 18:00 (09:30 = 930)."""
import numpy as np, pandas as pd
from bisect import bisect_left, bisect_right
A0,A1,LO0,LO1,NA,OP,E11,CL=120,360,480,660,870,930,1020,1320

def lado(o,h,l,c,n):
    """Um lado da estrutura, escrito para o topo (para o fundo entram os preços com sinal trocado).
    Devolve (i do fecho, extremo, i do extremo, nível quebrado, IDM varrido ou nan, perto da zona)."""
    N=len(h); ph=[];pl=[]; ev=[]; E=None; tr=np.maximum(h[1:],c[:-1])-np.minimum(l[1:],c[:-1])
    atr=pd.Series(np.r_[h[0]-l[0],tr]).ewm(alpha=1/14,adjust=False).mean().values
    H=pd.Series(h);L=pd.Series(l);w=2*n+1
    PH=(h==H.rolling(w,center=True).max().values);PL=(l==L.rolling(w,center=True).min().values)
    for i in range(N):
        b=i-n; np_=False
        if b>=n:
            if PH[b]: ph.append(b); np_=True; ph=ph[-30:]
            if PL[b]: pl.append(b); pl=pl[-30:]
        if E is None: A,Ab,E,Eb=l[i],i,h[i],i; continue
        if h[i]>E: E,Eb=h[i],i
        elif np_ and Eb<Ab and b>Ab: E,Eb=h[b],b
        B=A
        for p in reversed(pl):
            if p<Eb:
                if p>=Ab: B=l[p]
                break
        if c[i]<B and i>Eb:
            q=[h[p] for p in ph if Ab<p<Eb and h[p]<E]; I=max(q) if q else np.nan
            if E-B>=atr[i]: ev.append((i,E,Eb,B,I,zona(o,h,l,c,Eb,i)))
            A,Ab,E,Eb=l[i],i,h[i],i
        elif l[i]<A: A,Ab=l[i],i
    return ev
def zona(o,h,l,c,e,i):
    """OB do corpo ao pavio: abertura da última vela de subida antes da queda (o pavio é o extremo)."""
    a=e
    while a>0 and e-a<50 and c[a]<=o[a]: a-=1
    if c[e]>o[e]:
        while a<i and c[a+1]>o[a+1]: a+=1
    b=min(a+1,i); return o[a] if c[b]<o[a] else c[b]
def estrutura(t,o,h,l,c,n):
    r=[(i,-1,E,e,B,I,z) for i,E,e,B,I,z in lado(o,h,l,c,n)]+[(i,1,-E,e,-B,-I,-z) for i,E,e,B,I,z in lado(-o,-l,-h,-c,n)]
    return sorted(r)
def agrupa(x,freq):
    k=(x.index+pd.Timedelta(hours=6)).floor(freq)-pd.Timedelta(hours=6)
    return x.groupby(k).agg(o=("o","first"),h=("h","max"),l=("l","min"),c=("c","last"))
class HTF:
    """Zonas de um timeframe alto: nascem no fecho da vela que quebra e morrem quando uma vela fecha para lá delas."""
    def __init__(s,x,freq,n=2):
        g=agrupa(x,freq); s.t=g.index.values; d=pd.Timedelta(freq).to_timedelta64(); C=g.c.values
        ev=estrutura(s.t,g.o.values,g.h.values,g.l.values,C,n); s.ev=[(s.t[i]+d,k) for i,k,*_ in ev]; s.et=[a for a,_ in s.ev]; s.z={-1:[],1:[]}
        for i,k,E,e,B,I,z in ev:
            m=np.flatnonzero((C[i+1:]-E)*k<0); s.z[k].append((s.t[i]+d,s.t[i+1+m[0]]+d if len(m) else np.datetime64("2100-01-01"),z,E))
        s.zt={k:[a[0] for a in s.z[k]] for k in s.z}
    def lado(s,t):
        i=bisect_right(s.et,t); return s.ev[i-1][1] if i else 0
    def toca(s,t,p,k,tol):
        j=bisect_right(s.zt[k],t)
        return any(b>=t and (p-z)*k<=0 and (p-E)*k>=-tol for a,b,z,E in s.z[k][max(0,j-60):j])

def prepara(x1,x5,xh=None):
    """x1: velas mais finas. x5: 5 minutos. xh: histórico para 1H/4H (se não vier, usa x5)."""
    xh=x5 if xh is None else xh; f=lambda x:(x.index+pd.Timedelta(hours=6))
    d={}
    for nm,x in(("b",x1),("m5",x5)):
        s=f(x); k=s.normalize().values; mi=((s-s.normalize()).total_seconds()//60).values.astype(int); cut=np.flatnonzero(k[1:]!=k[:-1])+1
        d[nm]={pd.Timestamp(k[a]):(a,b,mi[a:b]) for a,b in zip(np.r_[0,cut],np.r_[cut,len(k)])}
    return dict(d=d,x1=x1,x5=x5,h4=HTF(xh,"4h"),h1=HTF(xh,"1h"),ev=estrutura(None,*[x5[q].values for q in "ohlc"],2))

def corpo(o,h,l,c,m,passo,s,ini,fim):
    """Gatilho: uma vela a favor de s fecha o corpo para lá da abertura da vela contrária anterior. Entra-se no fecho. (minuto, stop)"""
    k=np.arange(1,len(m)); f=m[k]+passo
    q=k[(f>=ini)&(f<=fim)&((c[k]-o[k])*s>0)&((c[k-1]-o[k-1])*s<0)&((c[k]-o[k-1])*s>0)]
    return [(m[i]+passo,min(l[i-1],l[i]) if s>0 else max(h[i-1],h[i])) for i in q]
def trade(B,s,t0,ent,stp,alvo,espera=30,merc=False):
    """Ordem limite em ent a partir de t0. Na mesma vela conta sempre primeiro o stop. Sai às 16:00. Devolve R já com custo, ou None."""
    q=np.searchsorted(B[0],CL); m,o,h,l,c=[z[:q] for z in B]; rk=(ent-stp)*s
    if rk<=0: return None
    j=np.flatnonzero((m>=t0)&(m<t0+espera)&(((l<=ent) if s>0 else (h>=ent))|merc))
    if not len(j): return None
    if merc: j=j[:1]
    j=j[0]; H,L,C=h[j:],l[j:],c[j:]; mau,bom=(L,H) if s>0 else (H,L)
    x=np.flatnonzero((mau-stp)*s<=0); g=np.flatnonzero((bom-alvo)*s>=0); g=g[g>0] if len(g) and not merc else g
    x=x[0] if len(x) else 9999; g=g[0] if len(g) else 9999; cst=5e-5*ent/rk
    if x==g==9999: return (C[-1]-ent)*s/rk-cst
    return -1-cst if x<=g else (alvo-ent)*s/rk-cst

def dias(P,passos=(5,),k_d=.2,ini=None,fim=None):
    x1,x5,d=P["x1"],P["x5"],P["d"]; O5,H5,L5,C5=[x5[q].values for q in "ohlc"]; T5=x5.index.values
    Ob,Hb,Lb,Cb=[x1[q].values for q in "ohlc"]; ev=P["ev"]; ei=[e[0] for e in ev]; K=sorted(d["m5"]); out=[]; hist=[]; ses={}; sem={}
    for D in K:
        a,b,m=d["m5"][D]; ses[D]=(H5[a:b].max(),L5[a:b].min()); w=tuple(D.isocalendar())[:2]; q=sem.get(w,(-1e9,1e9)); sem[w]=(max(q[0],ses[D][0]),min(q[1],ses[D][1]))
    W=sorted(sem); W={w:W[i-1] for i,w in enumerate(W) if i}
    ant=None
    for D in K:
        a,b,m=d["m5"][D]; pv=ant
        if len(m)<200 or D.dayofweek>4: continue
        if fim is not None and D>fim: break
        ant=D; ry=(m>=OP)&(m<CL)
        if ry.sum()<70 or (m<A1).sum()<40 or ((m>=A0)&(m<OP)).sum()<145 or ((m>=NA)&(m<OP)).sum()<11: continue
        h,l,c,o=H5[a:b],L5[a:b],C5[a:b],O5[a:b]; rg=h[ry].max()-l[ry].min(); adr=np.mean(hist[-20:]) if len(hist)>=10 else np.nan; hist.append(rg)
        if not adr==adr or pv is None or D not in d["b"] or (ini and D<ini): continue
        ba,bb,bm=d["b"][D]; B=[bm]+[q[ba:bb] for q in(Ob,Hb,Lb,Cb)]
        px=o[ry][0]; as_=(m>=A0)&(m<A1); Ah,Al=h[as_].max(),l[as_].min(); i930=a+np.flatnonzero(m>=OP)[0]; i20=a+np.flatnonzero(m>=A0)[0]; i830=a+np.flatnonzero(m>=NA)[0]
        nt=(m>=A0)&(m<OP); ph,pl=ses[pv]; w=W.get(tuple(D.isocalendar())[:2]); pw=sem[w] if w else (np.nan,np.nan); t930=T5[i930]
        E=ev[bisect_left(ei,i20):bisect_left(ei,i930)]; base=dict(d=D,dow=D.dayofweek,adr=adr,px=px,Ah=Ah,Al=Al,rg=rg)
        t4,t1=P["h4"].lado(t930),P["h1"].lado(t930)
        for s in(1,-1):
            X,Y=(l,h) if s>0 else (h,l); f=np.argmin if s>0 else np.argmax; e=a+np.flatnonzero(nt)[f(X[nt])]; p=X[e-a]
            r=dict(base,s=s,P=p,tP=m[e-a]); prot=[q for q in E if q[1]==s and q[3]==e]; r["prot"]=bool(prot); r["trb"]=m[prot[0][0]-a]+5 if prot else np.nan
            r["rb"]=prot[0][4] if prot else np.nan
            r["z4"]=P["h4"].toca(T5[e],p,s,.1*adr); r["z1"]=P["h1"].toca(T5[e],p,s,.1*adr); r["t4"]=t4==s; r["t1"]=t1==s
            r["liq"]=bool((p<=pl or p<=pw[1]) if s>0 else (p>=ph or p>=pw[0])); r["swA"]=bool((p<Al) if s>0 else (p>Ah)); r["dP"]=(px-p)*s/adr
            # liquidez do mercado que o extremo tirou: 1 IDM, 2 Ásia, 4 fim do dia (15:00-20:00), 8 PDH/PDL, 16 PWH/PWL, 32 Londres
            a0,b0,m0=d["m5"][pv]; Z=L5 if s>0 else H5; me=m[e-a]; fl=np.r_[Z[a0:b0][m0>=1260],X[m<A0]]; g_=np.min if s>0 else np.max; ps=lambda v:v==v and (p-v)*s<0
            lo=X[(m>=LO0)&(m<LO1)]
            r["tir"]=int(bool(prot) and prot[0][5]==prot[0][5])+2*r["swA"]*int(me>=A1)+4*int(len(fl)>0 and ps(g_(fl)))+8*int(ps(pl if s>0 else ph))+16*int(ps(pw[1] if s>0 else pw[0]))+32*int(me>=LO1 and len(lo)>0 and ps(g_(lo)))
            # RBOS depois das 09:30, quando ainda não havia
            if not prot:
                q=[z for z in ev[bisect_left(ei,i930):bisect_left(ei,a+len(m))] if z[1]==s and z[3]>=e and m[z[0]-a]<CL]; r["trb2"]=m[q[0][0]-a]+5 if q else np.nan
            def niveis(i,pc):
                zs=[(q[6],q[2],q[3]) for q in E if q[1]==s and q[0]<i and q[3]>=e and (pc-q[6])*s>0 and not ((C5[q[0]:i]-q[2])*s<0).any() and not ((X[q[0]-a:i-a]-q[6])*s<=0).any()]
                zt=[(q[6],q[2],q[3]) for q in E if q[1]==s and q[0]<i and q[3]>=e and not ((C5[q[0]:i]-q[2])*s<0).any()]
                pv_=[X[j-a] for j in range(e+1,i-2) if X[j-a]==f_(X[j-a-2:j-a+3]) and (X[j-a+1:i-a]-X[j-a]).min()*1>0] if s>0 else [X[j-a] for j in range(e+1,i-2) if X[j-a]==f_(X[j-a-2:j-a+3]) and (X[j-a+1:i-a]-X[j-a]).max()<0]
                pv_=[q for q in pv_ if (pc-q)*s>0]
                return (max(z[0]*s for z in zs)*s if zs else np.nan,max(q*s for q in pv_)*s if pv_ else np.nan,len({z[2] for z in zt}),sorted({round(float(q),4) for q in pv_},key=lambda q:-q*s))
            f_=np.min if s>0 else np.max
            M,_,BH,BL,_=B
            if ((M>=OP)&(M<CL)).sum()<70 or ((M>=NA)&(M<OP)).sum()<11: break
            X1=BL if s>0 else BH; Y1=BH if s>0 else BL; j0=np.flatnonzero(M>=OP)[0]; j2=np.searchsorted(M,CL); x,y,mm=X1[j0:j2],Y1[j0:j2],M[j0:j2]
            fs=lambda k:mm[k[0]] if len(k) else 9999
            th=lambda v:fs(np.flatnonzero((y-v)*s>=0)); tP=fs(np.flatnonzero((x-p)*s<0)); op=((h if s>0 else l)[:i930-a]*s).max()*s
            # DOL: a liquidez mais perto do outro lado, ainda por tirar às 09:30
            cand=[q for q in((Ah,op,ph,pw[0]) if s>0 else (Al,op,pl,pw[1])) if q==q and (q-px)*s>=.15*adr and (q-op)*s>=0]
            dol=min(q*s for q in cand)*s if cand else px+s*.5*adr
            oa=Ah if s>0 else Al; r.update(tX=tP,hold=tP==9999,hold11=tP>=E11,dol=dol,dD=(dol-px)*s/adr,okD=th(dol)<tP,tD=th(dol),fec=(B[4][j2-1]-px)*s/adr,meio=th(px+s*.5*adr)<tP,okA=(th(oa)<tP) if (oa-op)*s>=0 else np.nan)
            for nm,q0,q1 in(("as",A0,A1),("lo",LO0,LO1),("pr",LO1,OP)):
                v=g_(X[(m>=q0)&(m<q1)]) if ((m>=q0)&(m<q1)).any() else np.nan; dp=X[(m>=q1)&(m<OP)]
                if v==v and (px-v)*s>0 and not (len(dp) and ((dp-v)*s<0).any()): r["d_"+nm]=(px-v)*s/adr; r["t_"+nm]=fs(np.flatnonzero((x-v)*s<0)); r["m_"+nm]=fs(np.flatnonzero((2*px-y-v)*s<0)); r["p_"+nm]=v==p
            v=pl if s>0 else ph
            if (p-v)*s>=0 and (px-v)*s>0: r["d_pd"]=(px-v)*s/adr; r["t_pd"]=fs(np.flatnonzero((x-v)*s<0)); r["m_pd"]=fs(np.flatnonzero((2*px-y-v)*s<0)); r["p_pd"]=v==p
            xm,ym=2*px-y,2*px-x; tPm=fs(np.flatnonzero((xm-p)*s<0)); r.update(holdm=tPm==9999,okDm=fs(np.flatnonzero((ym-dol)*s>=0))<tPm)
            if prot:
                ob,lrl,ch,LQ=niveis(i930,px); r.update(ob=ob,lrl=lrl,ch=ch,nl=len(LQ),eq=any(abs(u-w)<=.02*adr for u,w in zip(LQ,LQ[1:]))); 
                # antes da abertura, 08:30 às 09:30
                if prot[0][0]<i830:
                    pc=o[i830-a]; ob8,lr8,_,_=niveis(i830,pc); z=(M>=NA)&(M<OP); mn=(X1[z]*s).min()*s
                    r["pre"]="ob" if ob8==ob8 and (mn-ob8)*s<=0 else "lrl" if lr8==lr8 and (mn-lr8)*s<0 else "nada"
                else: r["pre"]="extremo"
                tO=fs(np.flatnonzero((x-ob)*s<=0)) if ob==ob else tP; tL=fs(np.flatnonzero((x-lrl)*s<0)) if lrl==lrl else 9999
                td=fs(np.flatnonzero((y-px)*s>=k_d*adr)); lim=min(td,E11)
                # na mesma vela conta primeiro a ida contra
                r["cls"]="rebenta" if tP<=lim and tP<9999 and tP<E11 else "ob" if tO<=lim and tO<E11 else "lrl" if tL<=lim and tL<E11 else "nada"
                tOm=fs(np.flatnonzero((xm-ob)*s<=0)) if ob==ob else tPm; tLm=fs(np.flatnonzero((xm-lrl)*s<0)) if lrl==lrl else 9999; lm=min(fs(np.flatnonzero((ym-px)*s>=k_d*adr)),E11)
                r["clsm"]="rebenta" if tPm<=lm and tPm<E11 else "ob" if tOm<=lm and tOm<E11 else "lrl" if tLm<=lm and tLm<E11 else "nada"
                r["tman"]=mm[np.argmin(x[:max(1,np.searchsorted(mm,lim)+1)]*s)]
                xs=(x[:max(1,np.searchsorted(mm,lim)+1)]*s).min()*s; r["nv"]=sum((xs-q)*s<0 for q in LQ)
                r.update(tO=tO,tL=tL,td=td,mae=((px-(x[:max(1,np.searchsorted(mm,lim)+1)]*s).min()*s)*s)/adr)
                hl=[q for q in((ph,pw[0]) if s>0 else (pl,pw[1])) if q==q and (q-op)*s>=0 and (q-px)*s>0]; hl=min(q*s for q in hl)*s if hl else np.nan
                r.update(hl=hl,okH=(th(hl)<tP) if hl==hl else np.nan)
                # trades
                r["obR2"]=r["obD"]=np.nan
                if ob==ob and tO<E11:
                    st=p-s*.01*adr; rk=(ob-st)*s; v=trade(B,s,tO,ob,st,ob+2*rk*s); r["obR2"]=np.nan if v is None else v; v=trade(B,s,tO,ob,st,dol); r["obD"]=np.nan if v is None else v
                for ps in passos:
                    if ps==1: continue
                    q5=(m,o,h,l,c) if ps==5 else P["m%d"%ps][D]; V=corpo(q5[1],q5[2],q5[3],q5[4],q5[0],ps,s,OP,E11); r["n%d"%ps]=len(V)
                    if V:
                        t,st=V[0]; pe=B[1][np.searchsorted(M,t)]; rk=max((pe-st)*s+.005*adr,.04*adr); st=pe-rk*s
                        r["g%d"%ps]="ob" if tO<t else "lrl" if tL<t else "nada"; r["tg%d"%ps]=t; r["rk%d"%ps]=rk/adr
                        for nm,al in(("R1",pe+rk*s),("R2",pe+2*rk*s),("R3",pe+3*rk*s),("D",dol)):
                            v=trade(B,-s,t,pe,pe+rk*s,2*pe-al,merc=True) if (al-pe)*s>0 else None; r[f"v{ps}{nm}m"]=np.nan if v is None else v
                            v=trade(B,s,t,pe,st,al,merc=True) if (al-pe)*s>0 else None; r[f"v{ps}{nm}"]=np.nan if v is None else v
            out.append(r)
    return pd.DataFrame(out)
def escolhe(x):
    """O lado do dia: máximo ou mínimo protegido e a favor do HTF. Se os dois lados servem, manda o que tem mais apoio; empate, o RBOS mais recente."""
    x=x.copy(); x["al"]=x.z4.astype(int)*2+x.t4.astype(int); y=x[x.prot].copy(); y["k"]=y.al*10000+y.trb
    return y.sort_values(["d","k"]).groupby("d").tail(1).set_index("d")
