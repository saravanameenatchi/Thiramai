# Insider features and events for S&P 500 members from insider_all.pkl (Form 4, open-market P and S, officers and directors only).
# A filing counts from its filing date. Writes ins.pkl = dict(month=<monthly features>, ev=<events date,key,type>, tx=<member transactions>)
import pickle, numpy as np, pandas as pd
F = pickle.load(open('px.pkl', 'rb')); C = F['close']; cal = C.index; mask = F['mask']
sp = pickle.load(open('sigpx.pkl', 'rb')); FW = sp['FW']; hi52 = sp['S']['hi52']
A = pd.read_pickle('insider_all.pkl')
A = A[(A.val < 5e9) & A.filed.notna()]
rel = A.rel.fillna(''); A = A[rel.str.contains('Officer') | rel.str.contains('Director')].copy()
A['td'] = A.td.fillna(A.filed); A = A[(A.filed - A.td).dt.days.between(-1, 400)]
# routine vs opportunistic (Cohen, Malloy, Pomorski 2012): insider traded in each of the 3 previous calendar years;
# routine = a trade in the same calendar month in all 3 of them. Uses every company in the SEC data, not only members.
ym = A[['owner']].copy(); ym['y'] = A.td.dt.year; ym['m'] = A.td.dt.month; ym = ym.drop_duplicates()
S_ym = set(zip(ym.owner, ym.y, ym.m)); S_y = set(zip(ym.owner, ym.y))
o = A.owner.values; y = A.td.dt.year.values; m = A.td.dt.month.values
hist = np.array([(a, b - 1) in S_y and (a, b - 2) in S_y and (a, b - 3) in S_y for a, b in zip(o, y)])
rout = np.array([(a, b - 1, c) in S_ym and (a, b - 2, c) in S_ym and (a, b - 3, c) in S_ym for a, b, c in zip(o, y, m)])
A['cls'] = np.where(~hist, 'new', np.where(rout, 'routine', 'opp'))
ck = {}
for k, c in F['cik'].items(): ck.setdefault(int(c), []).append(k)
T = A[A.cik.isin(ck)].copy(); T['key'] = T.cik.map(lambda c: ck[c][0])
ttl = T.title.fillna('').str.upper()
T['ceo'] = ttl.str.contains(r'CEO|CHIEF EXECUTIVE|CFO|CHIEF FINANCIAL', regex=True)
T['frac'] = T.sh / (T.own.fillna(0) + T.sh)
T['di'] = np.minimum(np.searchsorted(cal.values, T.filed.values, side='left'), len(cal) - 1); T['day'] = cal[T.di.values]
T = T[(T.filed <= cal[-1])]
ci = {k: i for i, k in enumerate(C.columns)}; T['col'] = T.key.map(ci)
T['mem'] = mask.values[T.di.values, T.col.values]
T = T[T.mem].sort_values('filed').reset_index(drop=True)
# forward excess return over all members (equal weight), from the close after the filing day
for k in (21, 63, 126, 252):
    f = FW[k]; b = f.where(mask).mean(axis=1).values
    T[f'x{k}'] = f.values[T.di.values, T.col.values] - b[T.di.values]
T['hi52'] = hi52.values[T.di.values, T.col.values]
# an insider's record known at the time: earlier purchases (in member stocks) whose 6-month result is complete
P = T[T.code == 'P'].drop_duplicates(['owner', 'key', 'day']).copy()
rec_n = np.zeros(len(P), int); rec_w = np.zeros(len(P))
for ow, g in P.groupby('owner'):
    if len(g) < 2: continue
    d = g.filed.values; x = g.x126.values
    for j in range(len(g)):
        done = (d < d[j] - np.timedelta64(190, 'D')) & ~np.isnan(x)
        rec_n[P.index.get_loc(g.index[j])] = done.sum(); rec_w[P.index.get_loc(g.index[j])] = (x[done] > 0).mean() if done.any() else np.nan
P['rec_n'] = rec_n; P['rec_w'] = rec_w
ev = []
def add(df, name): ev.append(df[['day', 'key']].drop_duplicates().assign(type=name))
add(P, 'buy_any'); add(P[P.ceo], 'buy_ceo'); add(P[P.val >= 1e6], 'buy_1m'); add(P[P.val < 1e5], 'buy_small'); add(P[P.hi52 <= 0.8], 'buy_dip'); add(P[P.hi52 > 0.95], 'buy_nearhigh')
add(P[P.cls == 'opp'], 'buy_opp'); add(P[P.cls == 'routine'], 'buy_routine'); add(P[P.cls == 'new'], 'buy_first3y')
add(P[(P.rec_n >= 3) & (P.rec_w >= 0.6)], 'buy_goodrecord'); add(P[(P.rec_n >= 3) & (P.rec_w < 0.4)], 'buy_badrecord')
Sx = T[T.code == 'S']; Sn = Sx[~Sx.plan]
add(Sn, 'sell_noplan'); add(Sx[Sx.plan], 'sell_plan'); add(Sn[(Sn.frac >= 0.25) & (Sn.val >= 1e6)], 'sell_big'); add(Sn[Sn.ceo & (Sn.val >= 1e6)], 'sell_ceo_1m')
add(Sn[Sn.cls == 'opp'], 'sell_opp')
def cluster(df, nmin, name, win=30, quiet=60):
    R = []
    for k, g in df.groupby('key'):
        d = g.filed.values; ow = g.owner.values; last = None
        for j in range(len(g)):
            w = d >= d[j] - np.timedelta64(win, 'D'); w[j + 1:] = False
            if len(set(ow[w])) >= nmin and (last is None or (d[j] - last) > np.timedelta64(quiet, 'D')):
                R.append((g.day.values[j], k)); last = d[j]
    ev.append(pd.DataFrame(R, columns=['day', 'key']).assign(type=name))
cluster(P, 3, 'buy_cluster3'); cluster(P, 2, 'buy_cluster2'); cluster(Sn, 5, 'sell_cluster5')
EV = pd.concat(ev, ignore_index=True)
# monthly features
me = pd.DatetimeIndex(pd.Series(cal, index=cal).groupby([cal.year, cal.month]).last().values); rows = []
for k, g in T.groupby('key'):
    f = g.filed.values; isP = (g.code == 'P').values; isS = ~isP; npl = isS & ~g.plan.values; ow = g.owner.values; v = g.val.values
    for t in me[me >= pd.Timestamp('2006-06-30')]:
        t6 = (f > t - pd.Timedelta(days=182)) & (f <= t)
        if not t6.any(): continue
        t3 = (f > t - pd.Timedelta(days=91)) & (f <= t)
        nb = len(set(ow[t6 & isP])); ns = len(set(ow[t6 & isS]))
        rows.append((t, k, nb, ns, (nb - ns) / (nb + ns), v[t6 & isP].sum(), v[t6 & npl].sum(), len(set(ow[t3 & npl]))))
Mo = pd.DataFrame(rows, columns=['date', 'key', 'ins_nb6', 'ins_ns6', 'ins_npr6', 'bval', 'sval', 'ins_ns3'])
pickle.dump(dict(month=Mo, ev=EV, tx=T, buys=P), open('ins.pkl', 'wb'))
print('member tx', len(T), T.code.value_counts().to_dict(), 'buy filings', len(P), 'owners', P.owner.nunique()); print(EV.type.value_counts().to_string())
print(P.groupby(P.filed.dt.year).size().to_string()); print(T.cls.value_counts().to_dict(), 'plan sells', int(Sx.plan.sum()), 'of', len(Sx))
