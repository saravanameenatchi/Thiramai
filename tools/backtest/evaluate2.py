"""Usage: python3 -I evaluate2.py <data_dir_with_SYMBOL.json> <out.csv> <SECTOR>
Round-3 pre-registered variants (dividend-adjusted prices). One row per stock: buy&hold + each variant's cagr/dd/exp/ntr/win."""
import sys,os,glob,numpy as np,pandas as pd
here=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,here)
from sysim import load,prep,run
from variants import BASE,V
dd,out,sector=sys.argv[1:4]
rows=[]
for p in sorted(glob.glob(os.path.join(dd,'*.json'))):
    sym=os.path.basename(p)[:-5]
    try:
        b=load(p)
        if len(b)<800: print('short',sym,len(b)); continue
        D=prep(b); c=D['c'][260:]; yrs=len(c)/252
        r=dict(sector=sector,sym=sym,start=str(D['idx'][260].date()),years=round(yrs,1),bh=(c[-1]/c[0])**(1/yrs)-1,bhdd=(c/np.maximum.accumulate(c)-1).min())
        for k,v in V.items():
            x=run(D,dict(BASE,**v))
            if x: r.update({f'{k}_{m}':x[m] for m in ['cagr','dd','exp','ntr','win']})
        rows.append(r)
    except Exception as e: print('skip',sym,e)
pd.DataFrame(rows).to_csv(out,index=False); print('wrote',out,len(rows),'stocks')
