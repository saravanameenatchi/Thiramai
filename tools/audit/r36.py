# Round 36: Komar's selling rules on a momentum sleeve (A) and rule 1 inside the long-term system on fresh U5 (B).
# Plan: PREREG.md "Round 36" (committed before any run). Needs round 35's AU_DIR (build.py output incl. U5.pkl) and earn.json.
# Usage (cwd = backtest data folder, LTI_BT set):  python3 r36.py AU_DIR run | devval | test
import sys, os, pickle, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
AU, PH = sys.argv[1], sys.argv[2]
sys.argv = [sys.argv[0], AU, 'x']          # r35 reads argv at import; its __main__ block does not run
import numpy as np, pandas as pd, eng, port, r35
from multiprocessing import Pool
SPL, START, SPYDF, EARN = r35.SPL, r35.START, r35.SPYDF, r35.EARN
PH_ARG = PH
SLEEVE = ['M0', 'K21S', 'K21T', 'K8S', 'K8T', 'TR10', 'TR20', 'C1', 'C2']
LT = ['CUR', 'K15A', 'K15B']
pd.set_option('display.width', 250); pd.set_option('display.max_columns', 40)


def ema(x, n): return pd.Series(x).ewm(span=n, adjust=False).mean().values


def run_len(cond):
    out = np.zeros(len(cond), int); k = 0
    for i, f in enumerate(cond):
        k = k + 1 if f else 0; out[i] = k
    return out


def arrays(D):
    """Komar rule signals (causal) for one stock"""
    n = D['n']; c, l = D['c'], D['l']; pc = np.r_[np.nan, c[:-1]]; idx = D['idx']
    ed = EARN.get(D['sym']) or []
    near = np.zeros(n, bool)
    if ed:
        eb = np.searchsorted(idx.values, pd.to_datetime(ed).values); eb = eb[eb < n]
        for b in eb: near[max(b - 1, 0):b + 2] = True
    with np.errstate(invalid='ignore'):
        D['k15'] = (c / pc - 1 >= 0.10) & ~near
        e21, e8 = ema(c, 21), ema(c, 8)
        a21 = run_len(c > e21); D['k21'] = (c < e21) & (np.r_[0, a21[:-1]] >= 35)
        a8 = run_len(c > e8); tc = np.zeros(n, int); k = 0
        for i in range(n):
            k = k + int((l[i] <= e8[i]) and (c[i] > e8[i])) if c[i] > e8[i] else 0; tc[i] = k
        D['k8'] = (c < e8) & (np.r_[0, a8[:-1]] >= 35) & (np.r_[0, tc[:-1]] >= 3)
        D['kboth'] = D['k21'] | D['k8']
        D['mom'] = np.r_[np.full(126, np.nan), c[105:n - 21] / c[:n - 126] - 1] if n > 126 else np.full(n, np.nan)


def work(D):
    arrays(D); out = dict(sym=D['sym'], u=D['u'], idx=D['idx'], o=D['o'], c=D['c'], adj=D['adj'], n=D['n'])
    base = dict(gate=False, sx=False, liqmin=5e6)
    if D.get('mrank') is not None:
        sig = (D['mrank'] >= 0.90) & (D['c'] >= 0.85 * D['hi52']); D['xb'] = sig
        V = {'M0': {}, 'K21S': dict(xsell='k21'), 'K21T': dict(stopkey='k21'), 'K8S': dict(xsell='k8'), 'K8T': dict(stopkey='k8'),
             'TR10': dict(trimkey='k15', trimfrac=0.10), 'TR20': dict(trimkey='k15', trimfrac=0.20),
             'C1': dict(trimkey='k15', trimfrac=0.10, stopkey='kboth'), 'C2': dict(trimkey='k15', trimfrac=0.10, xsell='kboth')}
        for k, p in V.items():
            pos, ev = eng.lti(D, dict(eng.DEF, xbuy='xb', xfree=True, xonly=True, **base, **p))
            out['s_' + k] = pos.astype(np.float32)
            if k in ('M0', 'K21S', 'K21T', 'K8S', 'K8T'): out['str_' + k] = eng.trades_from(D, pos, ev, cost=0.0007)
    if D['u'] == 'U5':     # long-term system, price rules only (gate off as in round 35 for U5)
        for k, p in {'CUR': {}, 'K15A': dict(trimkey='k15', trimfrac=0.10), 'K15B': dict(trimkey='k15', trimfrac=0.20)}.items():
            out['l_' + k] = eng.lti(D, dict(eng.DEF, **base, **p))[0].astype(np.float32)
    return out


def load_set(names):
    U = {}
    for u in names: U.update(pickle.load(open(f'{AU}/{u}.pkl', 'rb')))
    return U


def add_rank(U):
    cols = {}
    for s, D in U.items():
        arrays(D); cols[s] = pd.Series(D['mom'], index=D['idx'])
    M = pd.DataFrame(cols); R = M.rank(axis=1, pct=True)
    for s, D in U.items(): D['mrank'] = R[s].reindex(D['idx']).values


def pooled(O, key, cost=0.0007):
    U = {s: dict(idx=x['idx'], o=x['o'], c=x['c'], adj=x['adj'], pos=x[key]) for s, x in O.items() if key in x}
    return port.pooled(U, SPYDF.index, START, cost=cost)[0]


def table(Rs, splits, base):
    rows = []
    for k, r in Rs.items():
        row = dict(variant=k)
        for sp in splits:
            a, b = SPL[sp]; x = r35.st(r, a, b); y = r35.st(Rs[base], a, b)
            row.update({f'{sp}_cagr': x['cagr'], f'{sp}_sh': x['sh'], f'{sp}_dd': x['dd'],
                        f'{sp}_ok': bool((x['sh'] >= y['sh'] - 1e-9) and (x['cagr'] >= y['cagr'] - 0.5) and (x['dd'] >= y['dd'] - 3)),
                        f'{sp}_better': bool((x['sh'] > y['sh'] + 1e-9) or (x['dd'] > y['dd'] + 0.1))})
        rows.append(row)
    return pd.DataFrame(rows).set_index('variant')


if __name__ == '__main__':
    fn = f'{AU}/r36_out.pkl'
    if PH_ARG == 'run':
        O = {'old': {}, 'u5': {}}
        for tag, names in (('old', ['U40', 'U330', 'U3', 'U4']), ('u5', ['U5'])):
            U = load_set(names); add_rank(U)
            with Pool(4) as pl:
                for x in pl.imap_unordered(work, list(U.values()), chunksize=4): O[tag][x['sym']] = x
            print(tag, len(U), flush=True)
        pickle.dump(O, open(fn, 'wb')); print('saved')
    else:
        O = pickle.load(open(fn, 'rb')); splits = ['DEV', 'VAL'] if PH_ARG == 'devval' else ['TEST']
        for tag, label in (('old', '1,124 stocks (U40+U330+U3+U4)'), ('u5', 'U5, fresh')):
            Rs = {k: pooled(O[tag], 's_' + k) for k in SLEEVE}
            print(f'\n===== A: momentum sleeve on {label}: pooled CAGR / Sharpe / maxDD; ok = rule 1 vs M0; better = higher Sharpe or smaller DD =====')
            t = table(Rs, splits, 'M0'); print(t.round(2).to_string())
            held = (pd.DataFrame({s: x['s_M0'] for s, x in O[tag].items() if False}) if False else None)
            for sp in splits:
                a, b = SPL[sp]
                print(f'{sp} trades: ' + ' | '.join(f'{k} ' + str({kk: round(vv, 2) if isinstance(vv, float) else vv for kk, vv in r35.trade_stats(pd.DataFrame([tr for x in O[tag].values() for tr in x.get("str_" + k, []) if a <= str(tr["ein"].date()) <= b])).items()}) for k in ('M0', 'K21S', 'K8S')))
            for nm, (a, b) in r35.SLICE.items():
                if (PH_ARG == 'devval') == (nm != '2022'): print(f'slice {nm}: ' + ', '.join(f'{k} {port.stats(Rs[k].loc[a:b])["cagr"]:+.1f}%/{port.stats(Rs[k].loc[a:b])["dd"]:.0f}' for k in SLEEVE))
            if tag == 'old' and PH_ARG == 'test':
                print('\n--- 0.40% a side, TEST ---')
                R4 = {k: pooled(O[tag], 's_' + k, cost=0.004) for k in SLEEVE}; print(table(R4, ['TEST'], 'M0').round(2).to_string())
                r35.gates({'CUR': Rs['M0'], **{k: Rs[k] for k in SLEEVE[1:]}}, SLEEVE[1:], 'round 36 sleeve (1,124 stocks)')
        Rl = {k: pooled(O['u5'], 'l_' + k) for k in LT}
        print('\n===== B: long-term system on fresh U5 (price rules only) =====')
        print(table(Rl, splits, 'CUR').round(2).to_string())
        if PH_ARG == 'test':
            r35.gates({k: Rl[k] for k in LT}, ['K15A', 'K15B'], 'rule 1 on U5')
