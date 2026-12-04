# Round 29 step 1 (DEV only): what did the "buy high, sell low" entries have in common on the signal day?
# Usage: python3 r29_diag.py AU_DIR
import sys, os, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np, pandas as pd, eng
AU = sys.argv[1]; A, B = pd.Timestamp('2012-01-01'), pd.Timestamp('2018-12-31')
pd.set_option('display.width', 250)
def feats(D):
    c, h, l, o, v = D['c'], D['h'], D['l'], D['o'], D['v']; n = D['n']; s = pd.Series
    F = dict(ext200=c / D['s200'] - 1, ext50=(c - D['s50']) / D['atr'], atrp=D['atr'] / c,
             run60=c / s(l).rolling(60).min().values - 1, run120=c / s(l).rolling(120).min().values - 1,
             off_hi=c / s(h).rolling(20).max().values - 1, off52=c / D['hi52'] - 1,
             vol1=v / D['va'], vol3=s(v).rolling(3).mean().values / D['va'],
             dist60=s((D['W'] == 3).astype(float)).rolling(60).max().values,
             dnup=(s(v * (c < np.roll(c, 1))).rolling(20).sum() / s(v * (c > np.roll(c, 1))).rolling(20).sum()).values,
             base=s((h >= D['hi52'] * 0.999).astype(float)).rolling(60).sum().values)   # new-high days in last 60 bars
    # climax: wide-range, very high volume up day in the last 10 bars
    tr = h - l; cl = (v > 2.5 * D['va']) & (tr > 2 * D['atr']) & (c > o)
    F['climax10'] = s(cl.astype(float)).rolling(10).max().values
    return F
rows = []; stops = []
for u in ('U40', 'U330'):
    U = pickle.load(open(f'{AU}/{u}.pkl', 'rb'))
    for sym, D in U.items():
        F = feats(D); n = D['n']; adjf = D['adj'] / D['c']; o = D['o']; legs = []
        for i, k, why in D['ev']:
            if i + 1 >= n: break
            if k != 'SELL': legs.append((i, k)); continue
            px = o[i + 1] * adjf[i + 1]
            for j, kk in legs:
                if A <= D['idx'][j] <= B:
                    pe = o[j + 1] * adjf[j + 1]
                    r = dict(sym=sym, d=D['idx'][j], kind=kk, why=why, ret=px / pe - 1, bars=i - j, gapout=o[i + 1] / D['c'][i] - 1,
                             daygap=D['c'][i] / D['c'][i - 1] - 1)
                    r.update({f: F[f][j] for f in F}); rows.append(r)
            if why == 'STOP' and A <= D['idx'][i] <= B and i + 61 < n:
                stops.append(dict(f20=D['adj'][i + 21] / px - 1, f60=D['adj'][i + 61] / px - 1))
            legs = []
T = pd.DataFrame(rows); T['bad'] = T.ret <= -0.10; T['quick'] = (T.ret <= -0.08) & (T.bars <= 40)
print('legs', len(T), 'win %.1f' % ((T.ret > 0).mean() * 100), 'avg %.2f' % (T.ret.mean() * 100), 'median %.2f' % (T.ret.median() * 100),
      'lose>=10%% share %.1f' % (T.bad.mean() * 100), 'quick loss share %.1f' % (T.quick.mean() * 100))
print(T.groupby('kind').agg(n=('ret', 'size'), win=('ret', lambda x: (x > 0).mean() * 100), avg=('ret', lambda x: x.mean() * 100),
                            med=('ret', lambda x: x.median() * 100), bad=('bad', lambda x: x.mean() * 100)).round(2))
print(T.groupby('why').agg(n=('ret', 'size'), avg=('ret', lambda x: x.mean() * 100), med=('ret', lambda x: x.median() * 100), bars=('bars', 'median')).round(2))
L = T[T.bad]; print('of the legs losing >=10%%: exit-day close-to-close move <= -5%%: %.1f%%, next-open gap <= -3%%: %.1f%%' % ((L.daygap <= -0.05).mean() * 100, (L.gapout <= -0.03).mean() * 100))
S = pd.DataFrame(stops); print('after a STOP sell (n=%d): stock +20 bars avg %.2f%% median %.2f%%, +60 bars avg %.2f%% median %.2f%%, higher after 60 bars: %.1f%%' % (
    len(S), S.f20.mean() * 100, S.f20.median() * 100, S.f60.mean() * 100, S.f60.median() * 100, (S.f60 > 0).mean() * 100))
for f in ('ext200', 'ext50', 'atrp', 'run60', 'run120', 'off_hi', 'off52', 'vol1', 'vol3', 'dnup', 'base'):
    q = pd.qcut(T[f], 5, duplicates='drop')
    g = T.groupby(q, observed=True).agg(n=('ret', 'size'), win=('ret', lambda x: (x > 0).mean() * 100), avg=('ret', lambda x: x.mean() * 100),
                                         med=('ret', lambda x: x.median() * 100), bad=('bad', lambda x: x.mean() * 100), quick=('quick', lambda x: x.mean() * 100))
    print('\n' + f); print(g.round(2).to_string())
for f in ('dist60', 'climax10'):
    g = T.groupby(f).agg(n=('ret', 'size'), win=('ret', lambda x: (x > 0).mean() * 100), avg=('ret', lambda x: x.mean() * 100),
                         med=('ret', lambda x: x.median() * 100), bad=('bad', lambda x: x.mean() * 100), quick=('quick', lambda x: x.mean() * 100))
    print('\n' + f); print(g.round(2).to_string())
T.to_pickle(f'{AU}/r29_legs_dev.pkl')
