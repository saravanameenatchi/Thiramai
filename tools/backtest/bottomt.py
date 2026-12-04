# Round 5: is waiting for the 50/200 SMA the best bottom trigger? (pre-registered, Nov 2026)
# Episodes: first SC? (Markdown, vol >2.5x avg, low <= 52w low) after >=60 bars without one.
# Triggers (first occurrence within 250 bars after the SC?, while the base holds is NOT required):
#  SC    close of the SC? day
#  EMA20 first close above the 20 EMA after the SC?
#  SCHI  first close above the SC? bar high
#  AR    first close above the bounce high (highest high of the 10 bars after the SC?), after bar +10,
#        with no close below the SC? low in between (Wyckoff AR/ST -> SOS-lite)
#  SMA50 first close above the 50 SMA (ignores the 200)
#  CUR   current EARLY BUY 1/3 (Markdown -> Accumulation: above SMA50, and above SMA200 after a death cross with falling 200)
# Adoption rule (fixed before running): an earlier trigger is added to WATCH as a starter only if, on ALL THREE
# universes, vs CUR: median 12m return >= CUR - 2 pts, % up after 12m >= CUR - 5 pts, and
# "fell 20%+ below entry within 6m" <= CUR + 10 pts.
import glob,numpy as np,pandas as pd
from multiprocessing import Pool
from sysim import load,prep
U={'U40':'data/*.json','U330':'sectors/*/*.json','U3':'r3/[A-Z]*/*.json'}
K=['SC','EMA20','SCHI','AR','SMA50','CUR']
def one(a):
    u,p=a
    if 'SPY' in p: return []
    try:
        b=load(p)
        if len(b)<800: return []
        D=prep(b)
    except Exception: return []
    c=D['c'];n=len(c);W=D['wy'];vr=D['vr'];h=b.high.values;l=b.low.values
    lo52=b.low.rolling(252).min().values; e20=b.close.ewm(span=20,adjust=False).mean().values; s50=D['s50']
    sc=(W==4)&(vr>2.5)&(l<=lo52); R=[]; last=-999
    for j in range(260,n-1):
        if not sc[j]: continue
        if j-last<60: last=j; continue
        last=j; scl=l[j]; sch=h[j]; ar=h[j:j+11].max(); broke=False
        got={'SC':j}
        for k in range(j+1,min(n,j+251)):
            if 'EMA20' not in got and c[k]>e20[k]: got['EMA20']=k
            if 'SCHI' not in got and c[k]>sch: got['SCHI']=k
            if c[k]<scl: broke=True
            if 'AR' not in got and k>j+10 and not broke and c[k]>ar: got['AR']=k
            if 'SMA50' not in got and c[k]>s50[k]: got['SMA50']=k
            if 'CUR' not in got and W[k]==1 and W[k-1]==4: got['CUR']=k
        cur=got.get('CUR')
        for t,k in got.items():
            P=c[k]
            R.append(dict(u=u,sym=p.split('/')[-1][:-5],ep=j,t=t,lag=k-j,
              r252=c[k+252]/P-1 if k+252<n else np.nan,
              fell20=(l[k+1:k+127].min()/P-1<=-0.20) if k+126<n else np.nan,
              vsCur=(P/c[cur]-1) if cur is not None else np.nan,
              stopSC=(c[k+1:k+253]<scl).any() if k+252<n else np.nan))
    return R
if __name__=='__main__':
    jobs=[(u,p) for u,g in U.items() for p in glob.glob(g)]
    with Pool(4) as pl: R=sum(pl.map(one,jobs),[])
    d=pd.DataFrame(R); d.to_pickle('bottomt.pkl')
    x=d.dropna(subset=['r252'])
    g=x.groupby(['u','t']).agg(n=('r252','size'),lagDays=('lag','median'),
        up=('r252',lambda s:(s>0).mean()*100),med12m=('r252',lambda s:s.median()*100),
        fell20=('fell20',lambda s:s.astype(float).mean()*100),closeBelowSCLow=('stopSC',lambda s:s.astype(float).mean()*100),
        pxVsCur=('vsCur',lambda s:s.median()*100)).round(1)
    print(g.reindex(K,level='t').to_string())
    print('\nepisodes per universe:',d[d.t=='SC'].groupby('u').size().to_dict(),' CUR fired:',d[d.t=='CUR'].groupby('u').size().to_dict())
