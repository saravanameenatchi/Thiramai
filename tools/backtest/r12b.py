# Round 12b: robustness of A+G (neighbouring parameters), run after r12 passed. Information, not a new adoption test.
import sys,json,numpy as np,pandas as pd,pickle
import r12
from r12 import *
def ftd_p(corr_=0.07,gain=0.0125,dmin=4):
    r=json.load(open('data/SPY.json'))['chart']['result'][0];q=r['indicators']['quote'][0]
    df=pd.DataFrame(q,index=pd.to_datetime(r['timestamp'],unit='s').normalize()).dropna();df=df[~df.index.duplicated(keep='last')]
    c=df.close.values;v=df.volume.values;hi=df.close.rolling(252,min_periods=1).max().values
    on=False;low=np.inf;d=-1;corr=False;out=[]
    for i in range(len(c)):
        if c[i]<=(1-corr_)*hi[i]: corr=True
        if corr:
            if c[i]<low: low=c[i];d=0;on=False
            elif d>=0:
                if c[i]>c[i-1] and d==0: d=1
                elif d>=1: d+=1
                if d>=dmin and c[i]/c[i-1]-1>=gain and v[i]>v[i-1]: on=True
        if c[i]>=hi[i]: corr=False;low=np.inf;d=-1;on=False
        out.append(on)
    return pd.Series(out,index=df.index)
VAR={'AG':(0.07,0.0125,4,'me'),'AG_g1.0':(0.07,0.010,4,'me'),'AG_g1.5':(0.07,0.015,4,'me'),'AG_g1.7':(0.07,0.017,4,'me'),
     'AG_c5':(0.05,0.0125,4,'me'),'AG_c10':(0.10,0.0125,4,'me'),'AG_d3':(0.07,0.0125,3,'me'),'AG_d5':(0.07,0.0125,5,'me'),'AG_fri':(0.07,0.0125,4,'fri')}
F={k:ftd_p(*v[:3]) for k,v in VAR.items()}
orig=r12.runq
def runq2(D,P,log=False):
    k=P.get('k')
    if k is None: return orig(D,P,log)
    D=dict(D);D['regftd']=D['reg']|F[k].reindex(D['idx']).ffill().fillna(False).values
    if VAR[k][3]=='fri':
        w=pd.Series(D['idx'].isocalendar().week.values,index=D['idx']);f=(w!=w.shift(-1)).values.copy();f[-1]=False;D['me']=f
    return orig(D,P,log)
r12.runq=runq2
r12.V={'CUR':{},**{k:dict(me=True,ftd=True,k=k) for k in VAR}}
if __name__=='__main__':
    pd.set_option('display.width',250);out={}
    for u in ['U40','U330','U3','U4']:
        U=load_u(u);add_extra(U);t,_=r12.evalu(U,list(r12.V));out[u]=t
        print(f'\n== {u}');print(t[['variant','cagr','dd','sharpe','h1','h2','c2022']].round(2).to_string(index=False),flush=True)
    pickle.dump(out,open('r12b_out.pkl','wb'))
