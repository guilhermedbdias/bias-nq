import json,sys,numpy as np,pandas as pd; from scipy.stats import norm
S=sys.argv[1]; sys.path[:0]=[S+"/res/research",S+"/res/research/zon"]
import lvn
A=np.array([[b["openTime"],b["open"],b["high"],b["low"],b["close"],b["volume"]] for b in json.load(open("vel.json"))["NQ"]["60"]])[-62000:]
t=pd.to_datetime(A[:,0],unit="ms",utc=True).tz_convert("America/New_York"); q=t+pd.Timedelta(hours=6); dia=q.normalize(); m=((q.hour*60+q.minute)).values; D={d:np.column_stack([m[dia==d],A[dia==d][:,1:6],A[dia==d][:,0]]) for d in dia.unique()}
C={True:([-0.4811,.1384,.2744,.1076,.3397],(.651,.913,1.226),(.704,1.065,1.633),(.85,.90)),False:([-.6087,.1946,.449,.2169],(.670,.952,1.345),(.678,1.050,1.627),(.925,.875))}
import re; src=open("reversal_nq.pine").read(); Fs=[list(map(float,x.split(","))) for x in re.findall(r"array\.from\(([\d., ]+)\)",src)]; assert [len(x) for x in Fs]==[27,93],[len(x) for x in Fs]
for ny,f in((True,"r1.json"),(False,"r2.json")):
    s0,s1=(930,1320) if ny else (0,1380); c,U,N,K=C[ny]; F=Fs[0 if ny else 1]; Z=[]; lr=[]; mk=[]; J=json.load(open(f))
    for d,x in D.items():
        w=x[(x[:,0]>=s0)&(x[:,0]<s1)]; 
        if not len(w): continue
        o=w[0,1]; on=x[x[:,0]<930]
        if len(lr)>=20:
            v=[lr[-1],np.mean(lr[-5:]),np.mean(lr[-20:])]+([np.log((on[:,2].max()-on[:,3].min())/o)] if ny else []); e=np.exp(c[0]+np.dot(c[1:],v))*o; Z.append((w[0,6],o,e)); 
            feito={1:0,-1:0}
            for j in range(4,len(w),5):
                M=w[:j+1,2].max(); L=w[:j+1,3].min(); P=w[j,4]; el=w[j,0]+1-s0; vr=np.interp(el/15,np.arange(len(F)),F)
                if s1-el-s0<30: break
                for s,ex,q30,k in((1,M,U[0],K[0]),(-1,L,N[0],K[1])):
                    if not feito[s] and s*(ex-o)>=q30*e:
                        p=2*norm.cdf(abs(ex-P)/(k*e*np.sqrt(vr)))-1
                        if p>=.8: feito[s]=1; mk.append((w[j,6]+60000,ex,round(100*p)))
        if len(w)>=(300 if ny else 900): lr.append(np.log((w[:,2].max()-w[:,3].min())/o))
    B=sorted([(b["left"],b["top"],b["bottom"]) for b in J["b"]]); er=0; n=0
    for a,o,e in Z[-10:]:
        mine=sorted([v for v in((o+U[1]*e,o+U[0]*e),(o+U[2]*e,o+U[1]*e),(o-N[0]*e,o-N[1]*e),(o-N[1]*e,o-N[2]*e))]); his=sorted([(b[1],b[2]) for b in B if b[0]==a]); assert len(his)==4,(a,len(his)); er=max(er,np.abs(np.array(mine)-np.array(his)).max()); n+=1
    H=sorted([(l["x"],l["y"]) for l in J["e"] if ("provável" in l["text"] or l["text"]=="Furado")]); I=sorted([(a,b) for a,b,_ in mk]); print("NY" if ny else "DIA","zonas iguais em",n,"dias, maior diferença",round(er,3),"pontos | marcas Python",len(I),"Pine",len(H),"iguais",len(set(I)&set(H)),"| texto",[(l["text"]) for l in J["e"] if "prov" in l["text"]][-3:],[x[2] for x in mk][-3:])
J=json.load(open("r3.json")); ks=[d for d in sorted(D) if len(D[d])>=600][:]; ks=[d for d in ks if d!=max(D)][-5:]; mine=[]
for d in ks:
    x=D[d]; lo,hi=x[:,3].min(),x[:,2].max(); g=lambda y,p:[z for z in lvn.lv(y,(2,3,5),4.8,p,lo,hi)[0]]; T=g(x,.3); a=g(x[::2],.18); b=g(x[1::2],.18); st=(hi-lo)/240
    for z in T:
        ok=all(any(abs(z[0]-r[0])<=3.01*st for r in h) for h in(a,b))
        if ok: mine.append((round(z[0]*4)/4,round(z[2],2),round(z[3],2),d.strftime("%d"),round(z[1]*100)))
print("LVN Python",sorted(mine)); print("LVN Pine  ",sorted((l["y1"]) for l in J["l"]),sorted((round(b["bottom"],2),round(b["top"],2)) for b in J["b"]))
