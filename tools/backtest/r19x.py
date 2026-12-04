# Round 19 follow-up (user request, 29 Nov 2026): does VOL35 / VOL35F still help when the sample starts in 2008 (includes the 2008-09 crash)?
# Not part of the adoption rule; a robustness check on the passing rule. Same code as r19.py, only START changes to 2008-01-01.
# Caveat: SEC fundamentals start about 2009, so the quality score in 2008 falls back to price-only rules; universes are survivors.
import sys,pandas as pd,r12,r10,r19
from r10 import load_u
if __name__=='__main__':
    rv=r19.spy_rv(); r19.RV=rv
    r12.START=r10.START='2008-01-01'
    on=rv>0.35; ep=on&~on.shift(1,fill_value=False)
    print('SPY vol>35% days since 2008:',int(on.loc['2008':].sum()),'of',len(on.loc['2008':]),'| episode starts:',[str(d.date()) for d in ep[ep].index if d>=pd.Timestamp('2008-01-01')],flush=True)
    names=['CUR','VOL35','VOL35F']; r12.V={k:r19.V[k] for k in names}
    for u in sys.argv[1:]:
        U=load_u(u);r12.add_extra(U);t,PP=r12.evalu(U,names)
        print(f'\n== {u} from 2008-01 ({len(U)} stocks)');print(t[['variant','cagr','dd','sharpe','h1','h2','win','inv']].round(2).to_string(index=False),flush=True)
