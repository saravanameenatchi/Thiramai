# T4 composite and T5 zone label, added to the panel (-> panel2.pkl). Weights come from verdicts.csv (DEV + VAL only).
# Each signal is turned into a percentile rank within the month (0..1, in its pre-stated direction); a leg is the weighted
# average of its signals; the composite is the plain average of the legs that have data.
import pandas as pd, numpy as np
LEG = dict(value=['ey', 'fcfy', 'ebitev', 'bp', 'sp', 'valz', 'magic'],
           quality=['gpa', 'roic', 'opm_chg', 'accr', 'fscore', 'agr', 'nsi', 'lev', 'altz', 'revg', 'epsacc', 'lti_q'],
           trend=['mom12_1', 'mom6_1', 'rev1m', 'hi52', 'lo52', 'dd3y', 'rng3y', 'ext200', 'slope200', 'ltrev', 'vol252', 'beta', 'maxret', 'wy', 'udvol', 'cmf', 'obvdiv', 'voldry', 'rsi14', 'macdh', 'gcross', 'bbpct', 'adx'],
           smart=['ins_nb6', 'ins_npr6', 'ins_bval', 'ins_sval', 'ins_ns3', 'inst_dn', 'inst_dsh', 'inst_own'])
SAFE = dict(vol252=-1, beta=-1, maxret=-1, hi52=1, rng3y=1)      # amendment A1: the five signals with >= 2 pts fewer big losers in DEV and VAL
def build(P):
    V = pd.read_csv('verdicts.csv').set_index('signal'); g = P.groupby(level='date')
    rk = {s: (g[s].rank(pct=True) if V.loc[s, 'dir'] > 0 else 1 - g[s].rank(pct=True) + 1 / g[s].transform('count')) for s in V.index[V.weight > 0]}
    legs = {}
    for leg, L in LEG.items():
        L = [s for s in L if s in rk]
        if not L: continue
        w = np.array([V.loc[s, 'weight'] for s in L]); X = pd.concat([rk[s] for s in L], axis=1)
        legs[leg] = (X * w).sum(axis=1, min_count=1) / (X.notna() * w).sum(axis=1).replace(0, np.nan)
        P['leg_' + leg] = legs[leg]
    P['comp'] = pd.concat(legs, axis=1).mean(axis=1).where(P['leg_quality'].notna())     # needs fundamentals
    P['comp_pct'] = P.groupby(level='date').comp.rank(pct=True)
    S = pd.concat([(g[s].rank(pct=True) if d > 0 else 1 - g[s].rank(pct=True)) for s, d in SAFE.items()], axis=1).mean(axis=1)
    P['safe'] = S; P['safe_pct'] = P.groupby(level='date').safe.rank(pct=True)
    vz = P.groupby(level='date').valz.rank(pct=True)
    below = P._below.astype(bool); nl = P._nl63.astype(bool); up = P._up200.astype(bool)
    z = np.full(len(P), 'OTHER', dtype=object)
    z[(~below & up & (P._x200 <= 1.25)).values] = 'MIDDLE'
    z[(~below & up & (P._since <= 252)).values] = 'EARLY'
    z[((P._x200 > 1.25) | ((vz > 0.8) & (P._h52 >= 0.95))).values] = 'LATE'
    z[(P._b50.astype(bool) & ~below & (P._h52 >= 0.85) & (P._udr > 1.3)).values] = 'TOP'
    z[(below & (P._dd3 <= 0.75) & ~nl).values] = 'BOTTOM'
    z[(below & nl).values] = 'DECLINE'
    z[P._x200.isna().values] = 'NA'
    P['zone'] = z
    return P
if __name__ == '__main__':
    P = build(pd.read_pickle('panel.pkl')); P.to_pickle('panel2.pkl')
    print(P.zone.value_counts(normalize=True).round(3).to_dict()); print(P.groupby(P.index.get_level_values('date').year).comp.count().to_string())
