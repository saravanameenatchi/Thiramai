# T2: event studies and group tables. Usage: python3 t2.py [dev val | test]
# Excess return = stock's forward return minus the average forward return of all members on the same day.
# t-statistic: events are averaged by calendar month first, then tested across months (events in one month are not independent).
import sys, os, pickle, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from t1 import SPLIT, nw_t
F = pickle.load(open('px.pkl', 'rb')); mask = F['mask']; cal = mask.index; sp = pickle.load(open('sigpx.pkl', 'rb')); FW = sp['FW']; E = sp['E']
ci = {k: i for i, k in enumerate(mask.columns)}; di = {d: i for i, d in enumerate(cal)}
X = {}; 
for k in (21, 63, 126, 252):
    f = FW[k]; X[k] = (f.sub(f.where(mask).mean(axis=1), axis=0)).values
DN = (FW['dn252'].values < -0.20)          # fell more than 20% below the signal-day close within 12 months
ev = []
for name, M in E.items():
    r, c = np.where((M & mask).values); ev.append(pd.DataFrame(dict(r=r, c=c, type=name)))
I = pickle.load(open('ins.pkl', 'rb'))['ev']; I['r'] = I.day.map(di); I['c'] = I.key.map(ci); ev.append(I[['r', 'c', 'type']])
EV = pd.concat(ev, ignore_index=True); EV['day'] = cal[EV.r.values]
base_dn = pd.Series(np.nanmean(np.where(mask.values, DN, np.nan), axis=1), index=cal)
def study(EVs, lo, hi):
    out = []
    for name, g in EVs.groupby('type', sort=False):
        row = [name]
        for k in (21, 63, 126, 252):
            end = min(pd.Timestamp(hi), cal[-1]) - pd.Timedelta(days=int(k * 1.47) + 5)
            h = g[(g.day >= lo) & (g.day <= end)]
            x = X[k][h.r.values, h.c.values]; ok = ~np.isnan(x); x = x[ok]
            if len(x) < 30: row += [len(x), np.nan, np.nan, np.nan]; continue
            mo = pd.Series(x).groupby(h.day.values[ok].astype('datetime64[M]')).mean()
            row += [len(x), x.mean() * 100, (x > 0).mean() * 100, nw_t(mo.values, 0 if k == 21 else int(k / 21) - 1)]
            if k == 252: row += [DN[h.r.values, h.c.values][ok].mean() * 100, base_dn.reindex(h.day.values[ok]).mean() * 100]
        out.append(row)
    cols = ['event'] + [f'{a}{m}' for m in (1, 3, 6, 12) for a in ('n', 'x', 'win', 't')] + ['dd20', 'dd20_all']
    return pd.DataFrame(out, columns=cols)
if __name__ == '__main__':
    which = sys.argv[1:] or ['dev', 'val']; pd.set_option('display.width', 250); pd.set_option('display.float_format', lambda x: f'{x:.1f}')
    for s in which:
        T = study(EV, *SPLIT[s]); T.to_csv(f't2_{s}.csv', index=False)
        print(f'\n== {s.upper()} events: x = average excess return % over all members, win = % that beat, t = by month; dd20 = % that fell > 20% below the signal close within 12 months (all members: dd20_all)')
        print(T.drop(columns=['n1', 'n3', 'n6']).to_string(index=False))
    # group tables for yes/no and phase signals (monthly panel)
    P = pd.read_pickle('panel.pkl').reset_index()
    for s in which:
        lo, hi = SPLIT[s]; Q = P[(P.date >= lo) & (P.date <= pd.Timestamp(hi) - pd.DateOffset(months=12))].dropna(subset=['f12']).copy()
        Q['x12'] = Q.f12 - Q.groupby('date').f12.transform('mean'); Q['x1'] = Q.f1 - Q.groupby('date').f1.transform('mean')
        Q['phase'] = Q.wy.map({4: '2 Markup', 3: '1 Accumulation', 2: '3 Distribution', 1: '4 Markdown'})
        for col in ('phase', 'gcross'):
            g = Q.groupby(col).agg(n=('x12', 'size'), x1m=('x1', lambda v: v.mean() * 1200), x12m=('x12', lambda v: v.mean() * 100), win12=('x12', lambda v: (v > 0).mean() * 100), loss20=('f12', lambda v: (v < -0.2).mean() * 100))
            print(f'\n{s.upper()} by {col} (x1m = excess % a year at 1 month, x12m = excess % over 12 months, loss20 = % losing > 20%)'); print(g.to_string())
