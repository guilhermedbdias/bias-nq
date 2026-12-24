# onde está a abertura das 09:30, mês a mês, na hora original do ficheiro e depois de convertida
from data import *
d=minutes(); r=(d.h-d.l)/d.c*1e4; loc=d.index.tz_localize(None); raw=d.index.tz_convert("Etc/GMT+5").tz_localize(None)
def pico(ix):
    m=ix.hour*60+ix.minute; q=pd.DataFrame(dict(y=ix.year,mo=ix.month,q=ix.day>15,m=m,r=r.values)); q=q[q.m.between(480,660)]
    g=q.groupby(["y","mo","q","m"]).r.mean().unstack(); a=(g.sub(g.rolling(15,axis=1).mean().shift(1,axis=1)) if False else g); return a[[510,570,600,630]].idxmax(axis=1).map(lambda v:"%02d:%02d"%(v//60,v%60))
for nm,ix in(("ficheiro",raw),("convertido",loc)):
    p=pico(ix).unstack(["mo","q"]).sort_index(axis=1); p.columns=[f"{a}{'b' if b else 'a'}" for a,b in p.columns]; print(nm); print(p.to_string())
# buraco da manutenção (17:00-18:00 NY) no ficheiro
h=pd.DataFrame(dict(y=raw.year,mo=raw.month,h=raw.hour)).groupby(["y","mo","h"]).size().unstack().fillna(0); print("hora do ficheiro com menos velas"); print(h.loc[[2015,2019,2022,2024,2025,2026]].iloc[:,14:20].astype(int).to_string())
x=d[(d.index>="2026-10-12")]; x5=x.groupby(x.index.floor("5min")).agg(h=("h","max"),l=("l","min")).round(1); x5["2026-10-19 09:00":"2026-10-19 10:50"].to_csv("horas_amostra.csv"); x5["2026-11-04 09:00":"2026-11-04 10:50"].to_csv("horas_amostra2.csv")
