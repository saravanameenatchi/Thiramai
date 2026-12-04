# T3 verdict per signal from t1_dev_val.csv (PREREG.md). Horizon used = the one (1 or 12 months) with the higher DEV t-statistic.
#   Works (weight 1)  : DEV t >= 2 and DEV best fifth beats all members; VAL IC same sign and VAL best fifth beats all members
#   Weak  (weight 0.5): direction-adjusted IC positive in DEV and in VAL, but not "Works"
#   Noise (weight 0)  : everything else (wrong direction in DEV, or the sign flips in VAL)
import pandas as pd, numpy as np
T = pd.read_csv('t1_dev_val.csv'); D = T[T.split == 'dev'].set_index('signal'); V = T[T.split == 'val'].set_index('signal'); R = []
for s in D.index:
    h = '1' if np.nan_to_num(D.loc[s, 't1'], nan=-9) >= np.nan_to_num(D.loc[s, 't12'], nan=-9) else '12'
    dic, dt, dtop = D.loc[s, 'ic' + h], D.loc[s, 't' + h], D.loc[s, 'top' + h]; vic, vtop = V.loc[s, 'ic' + h], V.loc[s, 'top' + h]
    if s in ('wy', 'gcross'): dtop = vtop = 1 if dic > 0 else -1      # yes/no signals: no meaningful "best fifth", IC decides
    if dt >= 2 and dtop > 0 and vic > 0 and vtop > 0: v, w = 'Works', 1.0
    elif dic > 0 and vic > 0: v, w = 'Weak', 0.5
    else: v, w = 'Noise', 0.0
    R.append((D.loc[s, 'family'], s, int(D.loc[s, 'dir']), h + 'm', round(dic * 100, 2), round(dt, 2), round(dtop, 2), round(vic * 100, 2), round(vtop, 2),
              round(D.loc[s, 'loss_all'] - D.loc[s, 'loss_top'], 1), round(V.loc[s, 'loss_all'] - V.loc[s, 'loss_top'], 1), v, w))
O = pd.DataFrame(R, columns=['family', 'signal', 'dir', 'hz', 'dev_ic', 'dev_t', 'dev_top', 'val_ic', 'val_top', 'dev_fewer_losers', 'val_fewer_losers', 'verdict', 'weight'])
O.to_csv('verdicts.csv', index=False); pd.set_option('display.width', 220); print(O.to_string(index=False)); print(O.verdict.value_counts().to_dict())
