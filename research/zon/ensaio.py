import sys,types,numpy as np,pandas as pd; R='/tmp/claude-0/s/531515820985/scratchpad/res/research'; sys.path[:0]=[R,R+'/zon']; import data
rng=np.random.default_rng(1); ix=pd.date_range('2017-06-01','2020-06-01',freq='1min',tz='America/New_York'); ix=ix[(ix.hour!=17)&~((ix.weekday==5)|((ix.weekday==6)&(ix.hour<18))|((ix.weekday==4)&(ix.hour>=17)))]
c=20000*np.exp(np.cumsum(rng.normal(0,1.6e-4,len(ix)))); o=np.r_[c[0],c[:-1]]; w=np.abs(rng.normal(0,1e-4,(2,len(ix))))*c
data.minutes=lambda:pd.DataFrame(dict(o=o,h=np.maximum(o,c)+w[0],l=np.minimum(o,c)-w[1],c=c),index=ix)
import runpy; runpy.run_path(R+'/zon/'+sys.argv[1],run_name='__main__')
