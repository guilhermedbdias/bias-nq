import json,pandas as pd
from folha import d
Z='America/New_York'; d=d.tz_convert(Z)
T=lambda s:pd.Timestamp('2026-'+s,tz=Z)
def j(g,n): return g.groupby(g.index.floor(n)).agg(o=('o','first'),h=('h','max'),l=('l','min'),c=('c','last'))
AS,LO,PR,AB,TA=('20:00','23:59','Ásia'),('02:00','05:00','Londres'),('05:00','09:30','Pre market'),('09:30','11:00','Abertura'),('13:30','16:00','Tarde')
def wins(day,L): return [[f'{day} {a}',f'{day} {b}',t] for a,b,t in L]
# tipos: l linha, z zona, m marca. s: âncora do texto. v: 1 texto por cima, -1 por baixo
A={
'dia':dict(de='11-24 18:00',ate='11-25 16:00',tf='15min',w=[['11-24 20:00','11-25 00:00','Ásia']]+wins('11-25',(LO,AB,TA)),g=[2,'%H'],a=[
 dict(k='l',a='11-24 22:00',b='11-25 02:15',p=25904.5,t='Low da Ásia',tn='Ásia',s='antes',v=-1,c=0),
 dict(k='m',a='11-25 04:45',p=25580,v=-1,t='Low de Londres',tn='Londres',c=0,dx=-14,n=dict(dx=-8)),
 dict(k='m',a='11-25 09:45',p=25027.5,v=-1,t='Mínimo do dia 09:45',c=1),
 dict(k='m',a='11-25 14:30',p=26146.25,v=1,t='Máximo 14:30',c=1)]),
'abertura':dict(de='11-25 05:00',ate='11-25 13:10',tf='5min',w=wins('11-25',(PR,AB)),g=[1,'%H:%M'],a=[
 dict(k='l',a='11-25 05:00',b='11-25 09:35',p=25393.75,t='Low do pre market',s='start',v=-1,c=0),
 dict(k='m',a='11-25 09:45',p=25027.5,v=-1,t='1  Varre às 09:45',c=1),
 dict(k='l',a='11-25 09:25',b='11-25 09:55',p=25457,t='2  RBOS',s='start',v=1,c=1,d=1,dy=-14),
 dict(k='z',a='11-25 09:40',b='11-25 13:10',p1=25027.5,p2=25185,t='3  Volta à zona',tn='3  Volta',s='end',c=1),
 dict(k='l',a='11-25 09:45',b='11-25 13:10',p=25027.5,t='Stop abaixo daqui',tn='Stop',s='end',v=-1,c=0),
 dict(k='l',a='11-25 05:00',b='11-25 13:10',p=25710.75,t='4  Alvo: high do pre market',s='start',v=1,c=1,dx=30)]),
'trap':dict(de='11-24 05:45',ate='11-24 11:45',tf='5min',w=[['11-24 05:45','11-24 09:30','Pre market']]+wins('11-24',(AB,)),g=[1,'%H:%M'],a=[
 dict(k='l',a='11-24 07:00',b='11-24 09:50',p=26472,t='1  Máximo pequeno das 07:00',tn='1  Máximo das 07:00',s='start',v=1,c=0),
 dict(k='m',a='11-24 10:00',p=26510,v=1,t='2  Passa e falha',c=1),
 dict(k='l',a='11-24 08:15',b='11-24 11:45',p=26142.25,t='3  Draw: low do pre market',tn='3  Draw',s='start',v=-1,c=1),
 dict(k='m',a='11-24 11:10',p=25998,v=-1,t='4  Saída',c=1,s='end')]),
'tarde':dict(de='12-22 10:30',ate='12-22 15:55',tf='5min',w=[['12-22 11:00','12-22 13:30','Almoço']]+wins('12-22',(TA,)),g=[1,'%H:%M'],a=[
 dict(k='l',a='12-22 11:20',b='12-22 12:25',p=27627,t='1  Último mínimo',tn='1',s='antes',v=-1,c=0),
 dict(k='m',a='12-22 12:30',p=27578,v=-1,t='2  Varre às 12:30',c=1),
 dict(k='l',a='12-22 12:10',b='12-22 12:45',p=27653,t='3  RBOS',s='start',v=1,c=1,d=1,n=dict(dx=-6)),
 dict(k='l',a='12-22 11:50',b='12-22 15:55',p=27731,t='4  Alvo: a estrutura seguinte',tn='4  Alvo',s='start',v=1,c=1)]),
'noite':dict(de='12-15 18:00',ate='12-16 05:00',tf='5min',w=[['12-15 20:00','12-16 00:00','Ásia']]+wins('12-16',(LO,)),g=[2,'%H:%M'],a=[
 dict(k='l',a='12-15 19:10',b='12-15 20:40',p=25854,t='1  Mínimo',tn='1',s='antes',v=-1,c=0),
 dict(k='m',a='12-15 20:40',p=25812,v=-1,t='2  Inducement 20:40',c=1),
 dict(k='m',a='12-16 00:25',p=26363,v=1,t='3  O movimento já foi feito',tn='3  Já foi feito',c=1),
 dict(k='m',a='12-16 03:00',p=26232,v=-1,t='4  Londres parada',tn='4  Parada',c=0)]),
'poi':dict(de='12-09 18:00',ate='12-10 11:45',tf='15min',w=wins('12-10',(AB,)),g=[3,'%H:%M'],a=[
 dict(k='z',a='12-09 20:00',b='12-10 09:30',p1=26780,p2=26824,t='1  SMT, a armadilha',tn='1  SMT',s='middle',c=0),
 dict(k='z',a='12-09 19:00',b='12-10 10:00',p1=26974,p2=27024,t='2  POI',s='middle',c=1),
 dict(k='m',a='12-10 08:30',p=26840,v=1,t='Toca e reage',c=0,s='end',dx=-6),
 dict(k='m',a='12-10 09:45',p=27031,v=1,t='3  Entrada',c=1,s='middle')]),
'cont':dict(de='12-18 06:30',ate='12-18 12:15',tf='5min',w=[['12-18 06:30','12-18 09:30','Pre market']]+wins('12-18',(AB,)),g=[1,'%H:%M'],a=[
 dict(k='m',a='12-18 08:50',p=27477,v=-1,t='1  Inducement',c=1),
 dict(k='z',a='12-18 07:25',b='12-18 09:35',p1=27586,p2=27609,t='2  SMT que quebra',tn='2  SMT quebrado',s='cima',c=0),
 dict(k='z',a='12-18 09:30',b='12-18 12:15',p1=27519.25,p2=27585,t='3  POI de continuação',tn='3  POI',s='end',c=1),
 dict(k='m',a='12-18 10:05',p=27566,v=-1,t='Entrada 10:05',c=1,dy=22,n=dict(dy=20)),
 dict(k='l',a='12-18 09:50',b='12-18 12:15',p=27760,t='4  Primeira saída',tn='4  Saída',s='end',v=-1,c=0)]),
'semana':dict(de='10-18 18:00',ate='10-23 16:00',tf='60min',w=[],g='dia',a=[
 dict(k='l',a='10-19 11:00',b='10-20 20:00',p=29984,t='1  Máximo de segunda',tn='1  Máx. de segunda',s='start',v=1,c=0),
 dict(k='m',a='10-21 13:00',p=30113,v=1,t='2  Inducement da semana',tn='2  Inducement',c=1),
 dict(k='l',a='10-20 09:00',b='10-22 10:00',p=29392,t='3  Alvo: mínimo de terça',tn='3  Mínimo de terça',s='start',v=-1,c=1),
 dict(k='m',a='10-23 09:00',p=28987,v=-1,t='4  Sexta de lado',s='middle',c=0)]),
'reac':dict(de='12-15 18:00',ate='12-16 22:00',tf='15min',w=wins('12-16',(AB,TA)),g=[4,'%H:%M'],a=[
 dict(k='m',a='12-15 20:30',p=25812,v=-1,t='1  Inducement',c=1,s='start',dx=-8),
 dict(k='z',a='12-15 23:45',b='12-16 09:45',p1=26210,p2=26424,t='2  Range',s='cima',c=0),
 dict(k='m',a='12-16 11:00',p=26062,v=-1,t='3  Varre o range',c=1),
 dict(k='l',a='12-16 09:30',b='12-16 13:45',p=26424,t='4  Quebra',s='middle',v=1,c=1,d=1)]),
}
out={}
for k,s in A.items():
    g=j(d[(d.index>=T(s['de']))&(d.index<=T(s['ate'])+pd.Timedelta(minutes=14 if s['tf']=='15min' else 0))],s['tf']); ts=list(g.index)
    ix=lambda t:min(range(len(ts)),key=lambda i:(abs((ts[i]-T(t)).total_seconds())))
    ixe=lambda t:max(i for i in range(len(ts)) if ts[i]<=T(t))
    q=dict(k=[[round(float(x),2) for x in r] for r in g.values],w=[[ixe(a) if T(a)>ts[0] else 0,min(len(ts),next((i for i in range(len(ts)) if ts[i]>=T(b)),len(ts))),t] for a,b,t in s['w']],a=[],x=[])
    for a in s['a']:
        a=dict(a); a['i']=ixe(a['a']); 
        if 'b' in a: a['e']=ixe(a['b'])
        a.pop('a');a.pop('b',None); q['a'].append(a)
    seen=None
    for i,t in enumerate(ts):
        if s['g']=='dia':
            u=(t+pd.Timedelta(hours=6)).date()
            if u!=seen: q['x'].append([i,['seg.','ter.','qua.','qui.','sex.'][u.weekday()],1]); seen=u
        elif i and ts[i-1].hour!=t.hour and t.hour%s['g'][0]==0: q['x'].append([i,t.floor('h').strftime(s['g'][1]),0])
    # confirma que as marcas caem mesmo no extremo da vela
    for a in q['a']:
        if a['k']=='m':
            r=q['k'][a['i']]; e=r[1] if a['v']>0 else r[2]
            if abs(e-a['p'])>3: print('AVISO',k,a['t'],a['p'],'vela',r)
    out[k]=q
json.dump(out,open('spec.json','w'))
print({k:len(v['k']) for k,v in out.items()})
