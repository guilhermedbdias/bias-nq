import json,pandas as pd
from folha import d
T=lambda s:pd.Timestamp('2026-'+s,tz='Europe/Lisbon')
def j(g,n): return g.groupby(g.index.floor(n)).agg(o=('o','first'),h=('h','max'),l=('l','min'),c=('c','last'))
LO,NY,FE=('07:00','09:00','7–9'),('13:00','15:00','13–15'),('16:00','18:00','16–18')
def wins(day,L): return [[f'{day} {a}',f'{day} {b}',t] for a,b,t in L]
# tipos: l linha, z zona, m marca. s: âncora do texto. v: 1 texto por cima, -1 por baixo
A={
'dia':dict(de='12-11 00:00',ate='12-11 20:45',tf='15min',w=[['12-11 00:00','12-11 07:00','Ásia']]+wins('12-11',(LO,NY,FE)),g=[2,'%H'],a=[
 dict(k='l',a='12-11 01:45',b='12-11 08:15',p=25724.75,t='Mínimo da Ásia',s='start',v=-1,c=0),
 dict(k='m',a='12-11 08:15',p=25638.25,v=-1,t='Inducement 8:25',c=1),
 dict(k='m',a='12-11 15:00',p=25961,v=-1,t='NY Trap',c=1),
 dict(k='m',a='12-11 16:30',p=26521,v=1,t='Máximo do dia 16:30',tn='Máximo 16:30',c=1)]),
'londres':dict(de='12-11 06:00',ate='12-11 10:40',tf='5min',w=wins('12-11',(LO,)),g=[1,'%H:%M'],a=[
 dict(k='l',a='12-11 06:00',b='12-11 08:25',p=25724.75,t='Mínimo da Ásia',s='start',v=-1,c=0),
 dict(k='m',a='12-11 08:25',p=25638.25,v=-1,t='1  Inducement',c=1),
 dict(k='l',a='12-11 08:10',b='12-11 08:55',p=25745,t='2  RBOS',s='middle',v=1,c=1,d=1,dy=-46,n=dict(dy=-34)),
 dict(k='z',a='12-11 08:15',b='12-11 10:40',p1=25664,p2=25728,t='3  Mitigação',s='end',c=1),
 dict(k='l',a='12-11 08:25',b='12-11 10:40',p=25638.25,t='Stop abaixo daqui',tn='Stop',s='end',v=-1,c=0),
 dict(k='l',a='12-11 06:00',b='12-11 10:40',p=25933.25,t='4  Alvo: máximo da Ásia',s='start',v=1,c=1)]),
'trap':dict(de='11-24 10:45',ate='11-24 16:45',tf='5min',w=wins('11-24',(NY,('16:00','16:45',''))),g=[1,'%H:%M'],a=[
 dict(k='l',a='11-24 12:00',b='11-24 14:50',p=26472,t='1  Máximo pequeno das 12:00',tn='1  Máximo das 12:00',s='start',v=1,c=0),
 dict(k='m',a='11-24 15:00',p=26510,v=1,t='2  Passa e falha',c=1),
 dict(k='l',a='11-24 13:15',b='11-24 16:45',p=26142.25,t='3  Draw ainda aberto',s='start',v=-1,c=1),
 dict(k='m',a='11-24 16:10',p=25998,v=-1,t='4  Saída',c=1,s='end')]),
'fecho':dict(de='12-22 15:30',ate='12-22 19:30',tf='5min',w=wins('12-22',(FE,)),g=[1,'%H:%M'],a=[
 dict(k='l',a='12-22 16:20',b='12-22 17:25',p=27627,t='1  Último mínimo',tn='1  Mínimo',s='antes',v=-1,c=0),
 dict(k='m',a='12-22 17:30',p=27578,v=-1,t='2  Varre às 17:30',c=1),
 dict(k='l',a='12-22 17:10',b='12-22 17:50',p=27653,t='3  RBOS',s='start',v=1,c=1,d=1,n=dict(dx=-6)),
 dict(k='l',a='12-22 16:50',b='12-22 19:30',p=27731,t='4  Alvo: a estrutura seguinte',tn='4  Alvo',s='start',v=1,c=1)]),
'poi':dict(de='12-09 23:00',ate='12-10 16:45',tf='15min',w=[],g=[3,'%H:%M'],a=[
 dict(k='z',a='12-10 01:00',b='12-10 14:30',p1=26780,p2=26824,t='1  SMT, a armadilha',tn='1  SMT',s='middle',c=0),
 dict(k='z',a='12-10 00:00',b='12-10 15:00',p1=26974,p2=27024,t='2  POI',s='middle',c=1),
 dict(k='m',a='12-10 13:30',p=26840,v=1,t='Toca e reage',c=0,s='end',dx=-6),
 dict(k='m',a='12-10 14:45',p=27031,v=1,t='3  Entrada',c=1,s='middle')]),
'cont':dict(de='11-03 04:00',ate='11-03 13:55',tf='5min',w=[],g=[2,'%H:%M'],a=[
 dict(k='m',a='11-03 07:20',p=28038,v=-1,t='1  Inducement',c=1),
 dict(k='z',a='11-03 04:25',b='11-03 09:05',p1=28146,p2=28198,t='2  SMT que quebra',tn='2  SMT quebrado',s='middle',c=0),
 dict(k='z',a='11-03 08:40',b='11-03 13:55',p1=28104,p2=28130,t='3  POI de continuação',tn='3  POI',s='end',c=1),
 dict(k='m',a='11-03 12:00',p=28114,v=-1,t='Entrada 12:00',c=1),
 dict(k='l',a='11-03 10:15',b='11-03 13:55',p=28276,t='4  Primeira saída',s='start',v=1,c=0)]),
'asia':dict(de='12-15 23:00',ate='12-16 09:25',tf='5min',w=[['12-16 00:00','12-16 07:00','Ásia']]+wins('12-16',(LO,)),g=[2,'%H:%M'],a=[
 dict(k='l',a='12-16 00:10',b='12-16 01:40',p=25854,t='1  Mínimo',tn='1',s='antes',v=-1,c=0),
 dict(k='m',a='12-16 01:40',p=25812,v=-1,t='2  Inducement 1:40',c=1),
 dict(k='m',a='12-16 05:25',p=26363,v=1,t='3  O movimento já foi feito',tn='3  Já foi feito',c=1),
 dict(k='m',a='12-16 08:00',p=26232,v=-1,t='4  Londres parada',tn='4  Parada',c=0)]),
'semana':dict(de='10-18 23:00',ate='10-23 21:00',tf='60min',w=[],g='dia',a=[
 dict(k='l',a='10-19 16:00',b='10-21 01:00',p=29984,t='1  Máximo de segunda',tn='1  Máx. de segunda',s='start',v=1,c=0),
 dict(k='m',a='10-21 18:00',p=30113,v=1,t='2  Inducement da semana',tn='2  Inducement',c=1),
 dict(k='l',a='10-20 14:00',b='10-22 15:00',p=29392,t='3  Alvo: mínimo de terça',tn='3  Mínimo de terça',s='start',v=-1,c=1),
 dict(k='m',a='10-23 14:00',p=28987,v=-1,t='4  Sexta de lado',s='middle',c=0)]),
'reac':dict(de='12-15 23:00',ate='12-17 03:00',tf='15min',w=[],g=[6,'%H:%M'],a=[
 dict(k='m',a='12-16 01:30',p=25812,v=-1,t='1  Inducement',c=1,s='start',dx=-8),
 dict(k='z',a='12-16 04:45',b='12-16 14:45',p1=26210,p2=26424,t='2  Range',s='cima',c=0),
 dict(k='m',a='12-16 16:00',p=26062,v=-1,t='3  Varre o range',c=1),
 dict(k='l',a='12-16 14:30',b='12-16 18:45',p=26424,t='4  Quebra',s='middle',v=1,c=1,d=1)]),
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
            if t.date()!=seen and t.hour<21 : q['x'].append([i,['seg.','ter.','qua.','qui.','sex.'][t.weekday()],1]); seen=t.date()
        elif t.minute==0 and t.hour%s['g'][0]==0: q['x'].append([i,(f'{t.hour}' if s['g'][1]=='%H' else f'{t.hour}:00'),0])
    # confirma que as marcas caem mesmo no extremo da vela
    for a in q['a']:
        if a['k']=='m':
            r=q['k'][a['i']]; e=r[1] if a['v']>0 else r[2]
            if abs(e-a['p'])>3: print('AVISO',k,a['t'],a['p'],'vela',r)
    out[k]=q
json.dump(out,open('spec.json','w'))
print({k:len(v['k']) for k,v in out.items()})
