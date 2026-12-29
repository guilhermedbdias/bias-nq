import sys,json,pandas as pd
d=pd.read_pickle('../gam/nq5.pkl'); d.columns=[c[0].lower() for c in d.columns]; d.index=d.index.tz_convert('Europe/Lisbon'); d=d[['o','h','l','c']]
def svg(g,W=900,H=520,tit=''):
    n=len(g); lo,hi=g.l.min(),g.h.max(); x=lambda i:20+i/n*(W-90); y=lambda p:30+(hi-p)/(hi-lo)*(H-60); s=''
    m=[t.hour*60+t.minute for t in g.index]
    for a,b,f in ((0,420,'#f1f1f1'),(420,540,'#dde6f7'),(780,900,'#dde6f7'),(960,1080,'#dde6f7')):
        k=[i for i,q in enumerate(m) if a<=q<b]
        if k: s+=f'<rect x="{x(k[0])}" y="20" width="{x(k[-1]+1)-x(k[0])}" height="{H-40}" fill="{f}"/>'
    w=(W-90)/n
    for i,(o,h,l,c) in enumerate(g.values):
        q=x(i)+w/2; s+=f'<path d="M{q:.1f} {y(h):.1f}V{y(l):.1f}" stroke="#333" stroke-width=".7"/><rect x="{x(i)+w*.15:.1f}" y="{min(y(o),y(c)):.1f}" width="{w*.7:.1f}" height="{max(.7,abs(y(o)-y(c))):.1f}" fill="{"#fff" if c>=o else "#333"}" stroke="#333" stroke-width=".6"/>'
        if g.index[i].minute==0: s+=f'<text x="{q:.1f}" y="{H-4}" font-size="11" text-anchor="middle">{g.index[i].hour}</text>'
    for k in range(6):
        p=lo+(hi-lo)*k/5; s+=f'<text x="{W-62}" y="{y(p)+4:.1f}" font-size="11">{p:.0f}</text>'
    return f'<svg width="{W}" height="{H}" style="border:1px solid #ccc;background:#fff"><text x="24" y="16" font-size="14" font-weight="700">{tit}</text>{s}</svg>'
if __name__=='__main__':
    L=sys.argv[2:]; S=''
    for q in L:
        day=pd.Timestamp(q,tz='Europe/Lisbon'); g=d[(d.index>=day)&(d.index<day+pd.Timedelta(hours=21))]; S+=svg(g,tit=q)
    open(sys.argv[1]+'.html','w').write('<body style="margin:0;width:1820px;font-family:Arial">'+S)
