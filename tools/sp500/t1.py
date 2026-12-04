# T1: one signal at a time (PREREG.md). Usage: python3 t1.py [dev val | test]
# For each signal and split: rank correlation with the next 1- and 12-month return (sign-adjusted to the pre-stated
# direction), t-statistics, best fifth minus all members, best minus worst fifth, and the share losing > 20% in 12 months.
import sys, pickle, numpy as np, pandas as pd
DIR = dict(mom12_1=1, mom6_1=1, rev1m=-1, hi52=1, lo52=-1, dd3y=-1, rng3y=1, ext200=1, slope200=1, ltrev=-1, vol252=-1, beta=-1, maxret=-1,
           wy=1, udvol=1, cmf=1, obvdiv=1, voldry=-1, rsi14=1, macdh=1, gcross=1, bbpct=-1, adx=1,
           ey=1, fcfy=1, ebitev=1, bp=1, sp=1, valz=-1, gpa=1, roic=1, opm_chg=1, accr=-1, fscore=1, agr=-1, nsi=-1, lev=-1, altz=1, revg=1, epsacc=1, magic=1, lti_q=1,
           ins_nb6=1, ins_npr6=1, ins_bval=1, ins_sval=-1, ins_ns3=-1, inst_dn=1, inst_dsh=1, inst_own=1)
FAM = dict(price=['mom12_1', 'mom6_1', 'rev1m', 'hi52', 'lo52', 'dd3y', 'rng3y', 'ext200', 'slope200', 'ltrev', 'vol252', 'beta', 'maxret'],
           wyckoff_ind=['wy', 'udvol', 'cmf', 'obvdiv', 'voldry', 'rsi14', 'macdh', 'gcross', 'bbpct', 'adx'],
           value=['ey', 'fcfy', 'ebitev', 'bp', 'sp', 'valz', 'magic'], quality=['gpa', 'roic', 'opm_chg', 'accr', 'fscore', 'agr', 'nsi', 'lev', 'altz', 'revg', 'epsacc', 'lti_q'],
           insider=['ins_nb6', 'ins_npr6', 'ins_bval', 'ins_sval', 'ins_ns3'], inst=['inst_dn', 'inst_dsh', 'inst_own'])
SPLIT = dict(dev=('2006-01-01', '2017-12-31'), val=('2018-01-01', '2021-12-31'), test=('2022-01-01', '2026-12-31'))
def nw_t(x, lags):
    x = np.asarray(x, float); x = x[~np.isnan(x)]; n = len(x)
    if n < 8: return np.nan
    m = x.mean(); e = x - m; v = (e @ e) / n
    for l in range(1, min(lags, n - 1) + 1): v += 2 * (1 - l / (lags + 1)) * (e[l:] @ e[:-l]) / n
    return m / np.sqrt(v / n) if v > 0 else np.nan
def one(P, sig, d, lo, hi, last):
    R = []
    for hz, lag, cut in (('f1', 0, 1), ('f12', 12, 12)):
        # a signal month is used only if its forward window ends inside the split (and inside the data)
        end = min(pd.Timestamp(hi), last) - pd.DateOffset(months=cut)
        X = P.loc[(P.date >= lo) & (P.date <= end), list(dict.fromkeys(['date', sig, hz, 'f12']))].dropna(subset=[sig, hz])
        ic = []; tq = []; ls = []; lt = []; la = []
        for dt, g in X.groupby('date'):
            if len(g) < 40 or g[sig].nunique() < 2: continue
            s = g[sig].values * d; f = g[hz].values
            ic.append(pd.Series(s).corr(pd.Series(f), method='spearman'))
            q80 = np.quantile(s, 0.8); q20 = np.quantile(s, 0.2); top = s >= q80
            if top.mean() > 0.4: top = s > q80                      # many ties (e.g. zero insider buys): strictly above
            bot = s <= q20
            if bot.mean() > 0.4: bot = s < q20
            if top.sum() < 5: continue
            tq.append(f[top].mean() - f.mean()); ls.append(f[top].mean() - f[bot].mean() if bot.sum() >= 5 else np.nan)
            if hz == 'f12': lt.append((f[top] < -0.2).mean()); la.append((f < -0.2).mean())
        k = 12 if hz == 'f1' else 1
        R += [np.nanmean(ic) if ic else np.nan, nw_t(ic, lag), (np.nanmean(tq) * k * 100) if tq else np.nan, nw_t(tq, lag), (np.nanmean(ls) * k * 100) if ls else np.nan, len(ic)]
        if hz == 'f12': R += [np.mean(lt) * 100 if lt else np.nan, np.mean(la) * 100 if la else np.nan]
    return R
if __name__ == '__main__':
    P = pd.read_pickle('panel.pkl').reset_index(); last = P.date.max(); which = sys.argv[1:] or ['dev', 'val']
    cols = ['ic1', 't1', 'top1', 'ttop1', 'ls1', 'n1', 'ic12', 't12', 'top12', 'ttop12', 'ls12', 'n12', 'loss_top', 'loss_all']
    out = []
    for fam, L in FAM.items():
        for s in L:
            for sp in which:
                out.append([fam, s, DIR[s], sp] + one(P, s, DIR[s], *SPLIT[sp], last))
    T = pd.DataFrame(out, columns=['family', 'signal', 'dir', 'split'] + cols); T.to_csv('t1_' + '_'.join(which) + '.csv', index=False)
    pd.set_option('display.width', 250); pd.set_option('display.float_format', lambda x: f'{x:.2f}')
    T['ic1'] *= 100; T['ic12'] *= 100
    for sp in which: print('\n==', sp.upper(), '== IC in %, top = best fifth minus all members in % a year, ls = best minus worst fifth, loss = % of stocks losing > 20% in 12 months'); print(T[T.split == sp].drop(columns=['split', 'n1']).to_string(index=False))
