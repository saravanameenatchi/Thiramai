# T5 cycle zones and T6 monthly portfolio. Usage: python3 t5.py dev val   |   python3 t5.py test
import sys, os, pickle, numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from t1 import SPLIT
import eng, port
ORDER = ['BOTTOM', 'EARLY', 'MIDDLE', 'LATE', 'TOP', 'DECLINE', 'OTHER']
def zones(P, lo, hi):
    Q = P[(P.date >= lo) & (P.date <= pd.Timestamp(hi) - pd.DateOffset(months=12)) & (P.zone != 'NA')].dropna(subset=['f12']).copy()
    Q['x12'] = Q.f12 - Q.groupby('date').f12.transform('mean'); Q['x3'] = Q.f3 - Q.groupby('date').f3.transform('mean')
    Q['half'] = np.where(Q.comp_pct.isna(), 'n/a', np.where(Q.comp_pct >= 0.5, 'top half', 'bottom half'))
    f = dict(n=('x12', 'size'), x3=('x3', lambda v: v.mean() * 100), x12=('x12', lambda v: v.mean() * 100), med12=('f12', lambda v: v.median() * 100), win=('x12', lambda v: (v > 0).mean() * 100),
             loss20=('f12', lambda v: (v < -0.2).mean() * 100), up24=('up24', lambda v: v.mean() * 100), dn12=('dn12', lambda v: v.mean() * 100))
    A = Q.groupby('zone').agg(**f).reindex(ORDER); A.insert(1, 'share', A.n / A.n.sum() * 100)
    B = Q[Q.half != 'n/a'].groupby(['zone', 'half']).agg(**f).reindex(ORDER, level=0)
    S = Q.assign(sq=pd.cut(Q.safe_pct, [0, .2, .4, .6, .8, 1], labels=['riskiest 5th', '2', '3', '4', 'safest 5th'])).groupby('sq', observed=True).agg(**f)
    C = Q.dropna(subset=['comp_pct']).assign(cq=lambda d: pd.cut(d.comp_pct, [0, .2, .4, .6, .8, 1], labels=['worst 5th', '2', '3', '4', 'best 5th'])).groupby('cq', observed=True).agg(**f)
    return A, B, S, C
def portfolio(P, lo, hi, variant='comp'):
    F = pickle.load(open('px.pkl', 'rb')); A = F['adj']; mask = F['mask']; cal = A.index; r = A.pct_change(fill_method=None)
    dates = sorted(d for d in P.date.unique() if lo <= str(pd.Timestamp(d).date()) <= hi)
    held = set(); w = pd.DataFrame(0.0, index=cal, columns=A.columns); cost = pd.Series(0.0, index=cal); nh = []
    for i, d in enumerate(dates):
        g = P[(P.date == d)].dropna(subset=['comp'])
        if variant == 'comp_safe': g = g[g.safe_pct > 0.2]
        if variant == 'safe': g = g.assign(comp=g.safe)
        if len(g) < 100: continue
        g = g.sort_values('comp', ascending=False); keep_zone = set(g.key.iloc[:int(len(g) * 0.4)])
        new = [k for k in held if k in keep_zone]
        for k in g.key:
            if len(new) >= 30: break
            if k not in new: new.append(k)
        turn = len(set(new) - held) / 30 + len(held - set(new)) / 30; held = set(new)
        i0 = cal.get_loc(d) + 1; i1 = cal.get_loc(dates[i + 1]) + 1 if i + 1 < len(dates) else min(cal.searchsorted(pd.Timestamp(hi)), len(cal) - 1)
        if i0 >= len(cal): break
        w.iloc[i0 + 1:i1 + 1, [A.columns.get_loc(k) for k in held]] = 1 / 30; cost.iloc[min(i0 + 1, len(cal) - 1)] += 0.001 * turn; nh.append(turn / 2)
    pr = (w * r.fillna(0)).sum(axis=1) - cost; act = w.sum(axis=1) > 0
    ew = r.where(mask.shift(1).fillna(False)).mean(axis=1)
    return pr[act], ew[act], np.mean(nh) * 12 if nh else np.nan
if __name__ == '__main__':
    which = sys.argv[1:] or ['dev', 'val']; P = pd.read_pickle('panel2.pkl').reset_index()
    pd.set_option('display.width', 250); pd.set_option('display.float_format', lambda x: f'{x:.1f}')
    for s in which:
        A, B, S, C = zones(P, *SPLIT[s])
        print(f'\n===== {s.upper()} zones: x3 / x12 = average return over all members after 3 / 12 months (%), med12 = median 12-month return, win = % beating, loss20 = % losing > 20%,\n      up24 = average highest close in the next 24 months, dn12 = average lowest close in the next 12 months (vs today)')
        print(A.to_string()); print('\nby composite half'); print(B.to_string()); print('\nby loss-risk score (A1)'); print(S.to_string()); print('\nby composite fifth'); print(C.to_string())
    spy = eng.load('px/SPY.json').adj.pct_change(); rsp = eng.load('px/RSP.json').adj.pct_change()
    per = [('2011-01-01', '2021-12-31', 'DEV+VAL 2011-21')] if 'dev' in which else [('2022-01-01', '2026-12-31', 'TEST 2022-26')]
    for lo, hi, nm in per:
        print(f'\n===== T6 portfolio, {nm}: 30 stocks, monthly, 0.10% per side')
        for v, lab in (('comp', 'Composite top 30'), ('comp_safe', 'Composite top 30 without the riskiest fifth (A2)'), ('safe', 'Safest 30 by loss-risk score (A1)')):
            pr, ew, to = portfolio(P, lo, hi, v); a = port.stats(pr)
            print(f"{lab:52s} CAGR {a['cagr']:5.1f}%  maxDD {a['dd']:6.1f}%  Sharpe {a['sharpe']:.2f}  turnover {to * 100:.0f}%/yr  ({pr.index[0].date()} to {pr.index[-1].date()})")
        for lab, x in (('All covered members, equal weight', ew), ('RSP', rsp.reindex(pr.index)), ('SPY', spy.reindex(pr.index))):
            a = port.stats(x); print(f"{lab:52s} CAGR {a['cagr']:5.1f}%  maxDD {a['dd']:6.1f}%  Sharpe {a['sharpe']:.2f}")
