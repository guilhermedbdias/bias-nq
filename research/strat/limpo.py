from folha import d,pd
import numpy as np
d=d.tz_convert('America/New_York'); dia=(d.index+pd.Timedelta(hours=6)).normalize(); D={k:g for k,g in d.groupby(dia) if len(g)>200}; K=sorted(D); R=[]
for n,k in enumerate(K):
    g=D[k]; m=(g.index.hour*60+g.index.minute).values; q=((m-1080)%1440); f=lambda a,b:g[(q>=(a-1080)%1440)&(q<(b-1080)%1440)]
    N={'Asia':f(1200,1080+359),'Lon':f(120,300),'Pre':f(300,570),'Noite':g[q<930]}
    if n: y=D[K[n-1]]; my=y.index.hour*60+y.index.minute; N['Ontem']=y[(my>=570)&(my<960)]
    v=g[['o','h','l','c']].values
    for s in(1,-1):
        w=v if s>0 else -v[:,[0,2,1,3]]; o,h,l,c=w.T
        lv={a:(x.l.min() if s>0 else -x.h.max()) for a,x in N.items() if len(x)}; op={a:(x.h.max() if s>0 else -x.l.min()) for a,x in N.items() if len(x)}
        for i in range(1,len(g)-3):
            if not(930<=q[i]<1050 or 1170<=q[i]<1290): continue       # 09:30-11:30 e 13:30-15:30
            var=[a for a,p in lv.items() if l[i]<p<=c[i-1] and l[max(0,i-24):i].min()>=p]
            if not var: continue
            for j in range(i+1,min(len(g),i+16)):
                e=i-1+int(np.argmin(l[i-1:j+1])) if False else i+int(np.argmin(l[i:j+1]))
                kk=e-1
                while kk>1 and not(h[kk]>=h[kk-1] and h[kk]>=h[kk+1]): kk-=1
                if j>e and c[j]>h[kk]: break
            else: continue
            z=e
            while z>0 and c[z]>=o[z]: z-=1
            if e-z>2: continue
            topo=max(o[z],o[e]); st=l[e]; r=topo-st
            for a,t in sorted(op.items(),key=lambda x:x[1]):
                if t<c[j]+.5*r: continue
                x=np.arange(j+1,len(g)); x=x[q[x]<1320]; hit=x[h[x]>=t]; back=x[l[x]<=topo]; 
                if not len(hit) or not len(back) or back[0]>=hit[0]: continue
                b=back[0]
                if l[b:hit[0]+1].min()<st: continue
                R.append((str(k.date()),'C' if s>0 else 'V',var,g.index[i].strftime('%H:%M'),g.index[e].strftime('%H:%M'),round(abs(st)),g.index[j].strftime('%H:%M'),round(abs(topo)),g.index[b].strftime('%H:%M'),a,round(abs(t)),g.index[hit[0]].strftime('%H:%M'),round((t-topo)/r,1),'EXT' if l.min()>=st else ''))
for r in R: print(*r)
