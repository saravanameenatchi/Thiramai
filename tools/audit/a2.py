# Audit steps B, C, D. Usage: python3 a2.py AU_DIR PHASE   (PHASE = dev | val | test | u5)
import sys, os, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, eng, port
from swing import swing_events
from multiprocessing import Pool
AU, PH = sys.argv[1], sys.argv[2]; what = sys.argv[3] if len(sys.argv) > 3 else 'BCD'
SETS = dict(dev=[('DEV', ['U40', 'U330'])], val=[('VAL', ['U3', 'U4'])], test=[(u, [u]) for u in ('U40', 'U330', 'U3', 'U4')], u5=[('U5', ['U5'])])[PH]
A, B = dict(dev=('2008-01-01', '2018-12-31'), val=('2008-01-01', '2018-12-31'), test=('2019-01-01', '2026-11-25'), u5=('2008-01-01', '2026-11-25'))[PH]
AL = A if PH in ('test', 'u5') else '2012-01-01'       # long-term rules need SEC data (2012+); U5 is price-only so it may start 2008
S = eng.Spy(); cal = S.df.index; spr = S.df.adj.pct_change(); pd.set_option('display.width', 250)
SW = os.environ.get('SW_SET', 'SW1,SW2,SW3,SW4,SW5').split(',') + [x for x in os.environ.get('SW_EXTRA', '').split(',') if x]
XV = {'CUR': {}, 'X2': dict(trail=6.0), 'X3': dict(x3=True), 'X4': dict(x4=True), 'X5': dict(init=5.0, maxinit=0.20), 'E1': dict(e1=True)}
def work(D):
    out = {}
    for k in SW:
        r, st = (k.split('+') + [None])[:2]; out[k], out[k + '_px'] = swing_events(D, r, float(st) if st else None)
    if 'C' in what:
        gate = D['hasfund'] or D['u'] != 'U5'
        for k, p in XV.items():
            P = dict(eng.DEF, **p)
            if D['u'] == 'U5': P.update(gate=False, sx=False, liqmin=5e6)
            out['pos_' + k], out['ev_' + k] = eng.lti(D, P)
    return D['sym'], out
def tstat(T):
    g = T.ret; w = g[g > 0]; l = g[g <= 0]
    lo, hi = port.boot_ci(g.values, T.eout.dt.to_period('M').astype(str).values) if len(g) > 30 else (np.nan, np.nan)
    return dict(trades=len(g), win=(g > 0).mean() * 100, avg=g.mean() * 100, ci_lo=lo * 100, ci_hi=hi * 100, med=g.median() * 100, pf=w.sum() / -l.sum() if len(l) else np.nan,
                t=g.mean() / g.std() * np.sqrt(len(g)), bars=T.bars.median(), worst=g.min() * 100)
for name, us in SETS:
    U = {}
    for u in us: U.update(pickle.load(open(f'{AU}/{u}.pkl', 'rb')))
    with Pool(4) as pl:
        for s, o in pl.imap_unordered(work, list(U.values()), chunksize=8): U[s].update(o)
    sp = spr.loc[A:B]; ss = port.stats(sp)
    print(f'\n===== {name}: {len(U)} stocks, {A} .. {B}   SPY: CAGR {ss["cagr"]:.1f}%  maxDD {ss["dd"]:.1f}%  Sharpe {ss["sharpe"]:.2f}', flush=True)
    if 'B' in what:
        rows = []
        for k in SW:
            T = []
            for s, D in U.items():
                for x in eng.trades_from(D, None, D[k], px=D[k + '_px']):
                    if pd.Timestamp(A) <= x['ein'] <= pd.Timestamp(B): T.append(x)
            T = pd.DataFrame(T); r = tstat(T)
            R = [port.slots(U, cal, A, K=10, evkey=k, seed=sd, end=B)[0] for sd in range(25 if PH != 'dev' else 9)]
            st = pd.DataFrame([port.stats(x) for x in R]).median()
            yr = pd.DataFrame([(1 + x).groupby(x.index.year).prod() - 1 for x in R]).median()
            rows.append(dict(rule=k, **r, cagr10=st.cagr, dd10=st.dd, sharpe10=st.sharpe, neg_years=int((yr < 0).sum()), worst_year=yr.min() * 100))
        print(pd.DataFrame(rows).round(2).to_string(index=False), flush=True)
    if 'C' in what:
        rows = []
        for k in list(XV) + ['X1']:
            if k == 'X1':
                for s, D in U.items(): D['pos_X1'] = np.where(D['rv21'] > 0.35, 0.0, D['pos_CUR'])
            r = port.pooled(U, cal, AL, poskey='pos_' + k)[0].loc[:B]; s_ = port.stats(r)
            rows.append(dict(variant=k, **s_, c2022=port.stats(r['2022':'2022'])['cagr'] if PH in ('test', 'u5') else np.nan))
        t = pd.DataFrame(rows).set_index('variant'); t['dCAGR'] = t.cagr - t.cagr['CUR']; t['dSharpe'] = t.sharpe - t.sharpe['CUR']; t['dDD'] = t.dd - t.dd['CUR']
        print('long-term variants (repo portfolio model, next open), from', AL); print(t.round(2).to_string(), flush=True)
    if 'D' in what:
        liq = lambda D, i: D['c'][i] >= 5 and D['va'][i] * D['c'][i] >= 5e6
        rk = lambda D, i: (D['c'][i] / D['c'][i - 126] - 1) if i >= 126 else -9
        late = {}
        for s, D in U.items():
            ent = np.full(D['n'], np.nan); eb = np.zeros(D['n']); cur = np.nan; cb = 0; pos = D['pos_CUR'] if 'pos_CUR' in D else D['pos']
            evd = {i: k for i, k, w in (D['ev_CUR'] if 'ev_CUR' in D else D['ev'])}
            for i in range(D['n']):
                k = evd.get(i)
                if k in ('BUY', 'HALF'): cur = D['c'][i]; cb = i
                ent[i] = cur; eb[i] = cb
            m = (pos > 0) & (D['idx'] >= pd.Timestamp(AL)) & (D['idx'] <= pd.Timestamp(B))
            late[s] = dict(pos={D['idx'][i]: (pos[i], ent[i], D['c'][i], eb[i] + i * 0) for i in np.nonzero(m)[0]})
        ek = 'ev_CUR' if 'ev_CUR' in next(iter(U.values())) else 'ev'; rows = []
        for nm, kw in (('P0 random pick', {}), ('P1 highest 6-month return', dict(rank=rk)), ('P2 random + fill free slots', dict(late=late))):
            R = [port.slots(U, cal, AL, K=10, evkey=ek, seed=sd, liq=liq, end=B, **kw)[0] for sd in range(1 if nm.startswith('P1') else 15)]
            st = pd.DataFrame([port.stats(x) for x in R]); rows.append(dict(rule=nm, **st.median().to_dict(), cagr_p10=st.cagr.quantile(.1), cagr_p90=st.cagr.quantile(.9)))
        print('10-slot use of the long-term signals, from', AL); print(pd.DataFrame(rows).round(2).to_string(index=False), flush=True)
