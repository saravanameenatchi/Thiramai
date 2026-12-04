# Round 29: can the "buy high, sell low" trades be avoided? Entry filters, exits, sizing, two Wyckoff entries.
# Usage: python3 r29.py AU_DIR PHASE   (PHASE = dev | val | test | u5)     Plan: PREREG.md "Round 29"
import sys, os, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, eng, port
from multiprocessing import Pool
AU, PH = sys.argv[1], sys.argv[2]; ONLY = sys.argv[3].split(',') if len(sys.argv) > 3 else None
SETS = dict(dev=[('DEV', ['U40', 'U330'])], val=[('VAL', ['U3', 'U4'])], test=[(u, [u]) for u in ('U40', 'U330', 'U3', 'U4')], u5=[('U5', ['U5'])])[PH]
A, B = dict(dev=('2012-01-01', '2018-12-31'), val=('2012-01-01', '2018-12-31'), test=('2019-01-01', '2026-11-25'), u5=('2012-01-01', '2026-11-25'))[PH]
NS = int(os.environ.get('SEEDS', 9 if PH in ('dev', 'val') else 15))
S = eng.Spy(); cal = S.df.index; pd.set_option('display.width', 250)
V = {'CUR': {}, 'F1 vol cap': dict(veto='v_vol'), 'F2 extension cap': dict(veto='v_ext'), 'F3 volatile+extended': dict(veto='v_ve'),
     'F4 climax veto': dict(veto='v_clx'), 'F5 no starter': dict(nostarter=True), 'F6 no ADD': dict(noadd=True),
     'F7 wait for demand': dict(trigkey='t_conf'), 'G1 time stop 20': dict(tstop=20), 'G2 tight stop': dict(init=2.0, maxinit=0.10),
     'G3 breakeven': dict(be=3.0), 'W1 spring': dict(trigkey='t_spring', nostarter=True), 'W2 backup after SOS': dict(trigkey='t_lps', nostarter=True)}
if ONLY: V = {k: v for k, v in V.items() if k == 'CUR' or k.split()[0] in ONLY}
def extra(D):
    c, h, l, o, v, n = D['c'], D['h'], D['l'], D['o'], D['v'], D['n']; s = pd.Series
    with np.errstate(invalid='ignore', divide='ignore'):
        atrp = D['atr'] / c; ext = c / D['s200'] - 1
        D['atrp'] = atrp
        D['v_vol'] = atrp > 0.027; D['v_ext'] = ext > 0.19; D['v_ve'] = (atrp > 0.022) & (ext > 0.15)
        cl = (v > 2.5 * D['va']) & ((h - l) > 2 * D['atr']) & (c > o)
        D['v_clx'] = s(cl.astype(float)).rolling(10).max().fillna(0).values > 0
        trig = D['trig']; ph = np.roll(h, 1); conf = np.zeros(n, bool); pend = -99
        for i in range(1, n):
            if pend >= 0 and 1 <= i - pend <= 5 and c[i] > ph[i]: conf[i] = True; pend = -99
            if trig[i]: pend = i
        D['t_conf'] = conf
        rl = s(l).rolling(40).min().shift(1).values; rh = s(h).rolling(40).max().shift(1).values
        D['t_spring'] = (l < rl) & (c > rl) & (D['ibs'] >= 0.5)
        sos = (c > rh) & (v > 1.5 * D['va']); lvl = np.nan; sb = -99; lps = np.zeros(n, bool)
        v3 = s(v).rolling(3).mean().values
        for i in range(n):
            if sos[i]: lvl = rh[i]; sb = i
            elif 2 <= i - sb <= 30 and trig[i] and v3[i] < D['va'][i] and c[i] > lvl: lps[i] = True
        D['t_lps'] = lps
def work(D):
    extra(D); out = dict(atrp=D['atrp'])
    for k, p in V.items():
        P = dict(eng.DEF, **p)
        if D['u'] == 'U5': P.update(gate=False, sx=False, liqmin=5e6)
        out['pos_' + k], out['ev_' + k] = eng.lti(D, P)
    return D['sym'], out
def legs(U, k):
    R = []; a, b = pd.Timestamp(A), pd.Timestamp(B)
    for sym, D in U.items():
        n = D['n']; adjf = D['adj'] / D['c']; o = D['o']; L = []
        for i, kk, why in D['ev_' + k]:
            if i + 1 >= n: break
            if kk != 'SELL': L.append(i); continue
            px = o[i + 1] * adjf[i + 1]
            R += [(px / (o[j + 1] * adjf[j + 1]) - 1, i - j) for j in L if a <= D['idx'][j] <= b]; L = []
    R = np.array(R) if R else np.zeros((0, 2)); r = R[:, 0]
    return dict(legs=len(r), win=(r > 0).mean() * 100, avg=r.mean() * 100, med=np.median(r) * 100, lose10=(r <= -0.10).mean() * 100, worst=r.min() * 100) if len(r) else dict(legs=0)
liq = lambda D, i: D['c'][i] >= 5 and D['va'][i] * D['c'][i] >= 5e6
vsz = lambda D, i: min(1.0, 0.02 / D['atrp'][i]) if D['atrp'][i] > 0 else 1.0
for name, us in SETS:
    U = {}
    for u in us: U.update(pickle.load(open(f'{AU}/{u}.pkl', 'rb')))
    with Pool(4) as pl:
        for s, o in pl.imap_unordered(work, list(U.values()), chunksize=8): U[s].update(o)
    ss = port.stats(S.df.adj.pct_change().loc[A:B])
    print(f'\n===== {name}: {len(U)} stocks, {A} .. {B}   SPY: CAGR {ss["cagr"]:.1f}%  maxDD {ss["dd"]:.1f}%  Sharpe {ss["sharpe"]:.2f}', flush=True)
    rows = []
    for k in list(V) + ['Z1 volatility sizing']:
        z = k.startswith('Z1'); kk = 'CUR' if z else k
        p = port.stats(port.pooled(U, cal, A, poskey='pos_' + kk)[0].loc[:B]) if not z else dict(cagr=np.nan, dd=np.nan, sharpe=np.nan)
        R = [port.slots(U, cal, A, K=10, evkey='ev_' + kk, seed=sd, liq=liq, end=B, size=vsz if z else None)[0] for sd in range(NS)]
        st = pd.DataFrame([port.stats(x) for x in R]).median()
        rows.append(dict(variant=k, **legs(U, kk), pool_cagr=p['cagr'], pool_dd=p['dd'], pool_sh=p['sharpe'], s10_cagr=st.cagr, s10_dd=st.dd, s10_sh=st.sharpe))
        print(pd.DataFrame(rows[-1:]).round(2).to_string(index=False, header=len(rows) == 1), flush=True)
    t = pd.DataFrame(rows).set_index('variant')
    for c_ in ('pool_cagr', 'pool_sh', 's10_cagr', 's10_dd', 's10_sh', 'lose10'): t['d_' + c_] = t[c_] - t[c_]['CUR']
    print('\ndifference to CUR'); print(t[[c for c in t if c.startswith('d_')]].round(2).to_string(), flush=True)
