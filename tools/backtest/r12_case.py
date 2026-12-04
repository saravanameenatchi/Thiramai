import sys,numpy as np,pandas as pd
import r12
from r12 import *
U=load_u('U40');add_extra(U)
for t in ['TSM','AVGO','GOOGL']:
    D=U[f'data/{t}.json'];c=pd.Series(D['c'],index=D['idx']);r=c.pct_change()
    print(f'\n===== {t}')
    for k,v in [('CUR',{}),('AG',dict(me=True,ftd=True))]:
        P,ev=runq(D,dict(BASE,**v),log=True);p=P.shift(1).fillna(0)
        m=(r.reindex(p.index)*p-p.diff().abs().fillna(0)*0.0007)
        for st in ['2012-01-01','2021-11-26']:
            mm=m[st:];e=(1+mm).cumprod();h=(1+r[st:]).cumprod();y=len(mm)/252
            print(f'{k:4} from {st[:4]}: model {e.iloc[-1]**(1/y)*100-100:5.1f}%/yr DD {(e/e.cummax()-1).min()*100:4.0f}% | hold {h.iloc[-1]**(1/y)*100-100:5.1f}%/yr DD {(h/h.cummax()-1).min()*100:4.0f}%')
        if k=='AG': print('  AG events since 2024:',[(str(a[0].date()),a[1],round(a[2],1)) for a in ev if a[0]>=pd.Timestamp('2024-01-01')])
        if k=='CUR': print('  CUR events since 2024:',[(str(a[0].date()),a[1],round(a[2],1)) for a in ev if a[0]>=pd.Timestamp('2024-01-01')])
