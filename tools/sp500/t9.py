# T9 (round 33, PREREG.md): effect of the STRICT missing-data rule (no assumed values) on the LTI quality gate.
#   python3 t9.py build legacy|strict   -> t9_<mode>.pkl  (QLEGACY=1 is set for legacy before qscore is imported)
#   python3 t9.py report                -> Q_LEGACY vs Q_STRICT on S&P 500 members (while members) and on U5 non-members
# Both modes read the same Dec 2026 SEC download (facts3/), so only the rule differs. 10 positions, next-open fills,
# 0.10% per side, median of 15 seeds. Pass: Sharpe >= LEGACY, CAGR >= LEGACY - 0.5, max DD no more than 3 pts worse.
import sys, os, pickle, numpy as np, pandas as pd
if len(sys.argv) > 2 and sys.argv[1] == 'build': os.environ['QLEGACY'] = '1' if sys.argv[2] == 'legacy' else '0'
from multiprocessing import Pool
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import eng, port, qscore
F = pickle.load(open('px.pkl', 'rb')); cal = F['close'].index; Sp = eng.Spy('px/SPY.json')
L5 = pd.read_csv('u5/u5_cik.csv')
def fund(sym, cik, close):
    p = f'facts3/{cik}.pkl'
    if not cik or not os.path.exists(p): return None
    R = {k: [tuple(x) + ('',) for x in v] for k, v in pickle.load(open(p, 'rb')).items()}
    try: d = qscore.fy_table(R, sym)
    except Exception: return None
    return tuple(np.asarray(x, float) for x in qscore.daily(d, pd.DataFrame({'close': close}), close))
def mem(s):
    df = pd.DataFrame({k: F[k][s] for k in ('open', 'high', 'low', 'close', 'volume', 'adj')}).dropna()
    if len(df) < 300: return None
    D = eng.indicators(df, Sp, fund(s, F['cik'].get(s), df.close))
    return s, dict(ev=eng.lti(D, eng.DEF)[1], idx=D['idx'], o=D['o'], c=D['c'], adj=D['adj'], n=D['n'], mem=F['mask'][s].reindex(df.index).fillna(False).values)
def u5(tc):
    t, c = tc; p = f'u5px/{t}.json'
    if not os.path.exists(p): return None
    df = eng.load(p)
    if df is None or len(df) < 300 or df.attrs.get('type') not in (None, 'EQUITY'): return None
    df = df[df.index >= cal[0]]
    if len(df) < 300: return None
    D = eng.indicators(df, Sp, fund(t, c, df.close))
    return t, dict(ev=eng.lti(D, eng.DEF)[1], idx=D['idx'], o=D['o'], c=D['c'], adj=D['adj'], n=D['n'], dv=(df.close * df.volume).rolling(50).mean().values)
if __name__ == '__main__':
    if sys.argv[1] == 'build':
        with Pool(4) as pool:
            M = dict(x for x in pool.map(mem, list(F['close'].columns), chunksize=8) if x)
            U = dict(x for x in pool.map(u5, list(zip(L5.ticker, L5.cik)), chunksize=8) if x)
        pickle.dump(dict(M=M, U=U), open(f't9_{sys.argv[2]}.pkl', 'wb')); print(sys.argv[2], len(M), len(U)); sys.exit()
    A = {m: pickle.load(open(f't9_{m}.pkl', 'rb')) for m in ('legacy', 'strict')}
    liqM = lambda D, i: bool(D['mem'][i]) and D['c'][i] >= 5
    liqU = lambda D, i: D['c'][i] >= 5 and D['dv'][i] >= 5e6
    res = {}
    for uni, liq in (('M', liqM), ('U', liqU)):
        for lo, hi, nm in (('2011-02-01', '2021-12-31', 'DEV+VAL'), ('2022-01-01', None, 'TEST')):
            for m in ('legacy', 'strict'):
                U = {s: dict(D, ev_Q=D['ev']) for s, D in A[m][uni].items()}
                runs = []
                for sd in range(15):
                    r, log, _ = port.slots(U, cal, lo, K=10, cost=0.001, evkey='ev_Q', seed=sd, liq=liq, end=hi)
                    a = port.stats(r); a['trades'] = len(log); runs.append(a)
                x = pd.DataFrame(runs).median(); res[(uni, nm, m)] = x
                lab = 'S&P 500 members' if uni == 'M' else 'U5 non-members '
                print(f"{lab} {nm:8s} Q_{m.upper():6s} CAGR {x.cagr:5.1f}%  maxDD {x.dd:6.1f}%  Sharpe {x.sharpe:.2f}  trades {x.trades:.0f}", flush=True)
    print('\nPass rule (Q_STRICT vs Q_LEGACY):')
    for uni in ('M', 'U'):
        ok = [res[(uni, nm, 'strict')].sharpe >= res[(uni, nm, 'legacy')].sharpe and res[(uni, nm, 'strict')].cagr >= res[(uni, nm, 'legacy')].cagr - 0.5
              and res[(uni, nm, 'strict')].dd >= res[(uni, nm, 'legacy')].dd - 3 for nm in ('DEV+VAL', 'TEST')]
        print('members' if uni == 'M' else 'U5', 'DEV+VAL', 'pass' if ok[0] else 'FAIL', '| TEST', 'pass' if ok[1] else 'FAIL')
    # how often the gate decision differs (BUY / BUY 1/2 / ADD events, 2011+)
    for uni in ('M', 'U'):
        e = {m: {(s, int(i), k) for s, D in A[m][uni].items() for i, k, _ in D['ev'] if k in ('BUY', 'HALF', 'ADD') and D['idx'][i] >= pd.Timestamp('2011-02-01')} for m in A}
        print(f"{'members' if uni == 'M' else 'U5'}: buy events legacy {len(e['legacy'])}, strict {len(e['strict'])}, only legacy {len(e['legacy'] - e['strict'])}, only strict {len(e['strict'] - e['legacy'])}")
